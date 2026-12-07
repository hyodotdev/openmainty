"""Isolated child CocoaPods lock sync (kind "podsync") for a prepared integration.

Deterministic backend action: fixed argv, no model, no prompt, no source-only
prompt bypass. The parent prepared worktree/operation/batch/evidence stay
untouched; a new app-owned child operation with an isolated ``codex/`` branch
and worktree is pinned to the exact parent HEAD. Old gates stay bound to the
old source; no approval/import/hold change happens here.

External commands run through a bounded pollable process-group runner with
live file-backed logs, enforced deadlines and owner-only cancellation.
"""

import hashlib
import json
import os
import re
import signal
import subprocess
import threading
import time
from pathlib import Path, PurePosixPath

from . import batches as _b
from . import m2 as _m2
from . import paths, runner, sched
from .batches import IntegrationError
from .util import utcnow, write_json

try:
    from .util import Cancelled as _UtilCancelled
except Exception:  # noqa: BLE001 - util always present; strict fallback
    _UtilCancelled = None


class _Cancelled(_UtilCancelled if _UtilCancelled is not None
                 else Exception):
    """Local cancellation signal (subclasses util.Cancelled when present)."""


KIND = "podsync"
OP_PREFIX = "podsync-"
TERMINAL_STATUSES = ("done", "failed", "cancelled", "orphaned")
#: every recorded child refuses a same-key duplicate without new review
REFUSE_STATUSES = ("reserved", "running") + TERMINAL_STATUSES

PODS = ("ReactNativeDependencies", "React-Core-prebuilt", "hermes-engine")
POD_UPDATE_ARGV = ["pod", "update", *PODS, "--no-repo-update"]
YARN_ARGV = ["node", ".yarn/releases/yarn-4.18.0.cjs", "install",
             "--immutable"]
YARN_EXTRA_ENV = {"YARN_ENABLE_SCRIPTS": "false"}
CHILD_BRANCH_PREFIX = "codex/podsync-"
ALLOWED_COMMIT = ("example/ios/Podfile.lock",)
EXPECTED_RN = "0.88.0"
EXPECTED_NITRO = "0.36.5"
POD_SCRIPT_REL = ("example/node_modules/react-native/scripts/"
                  "react_native_pods.rb")
HERMES_SPEC_REL = ("example/ios/Pods/Local Podspecs/"
                   "hermes-engine.podspec.json")
STEP_TIMEOUT_S = 1800
TAIL_KEEP = 8000
LOG_TAIL_READ = 1 << 20

# Top-level PODS pins sit at exactly two spaces, e.g.
#   "  - React-Core-prebuilt (0.88.0):" (trailing colon = has subspecs).
# Nested dependency lines sit deeper and may omit versions; they are never
# pins. Anything else at depth 2 is malformed; a second PODS section or a
# duplicate/ambiguous required pin fails closed.
_PIN_RE = re.compile(r"^-\s+([A-Za-z0-9_.+/-]+)\s+\(([^)]+)\)\s*:?\s*$")
# Hermes versions are numeric dotted releases (e.g. 376.0.0).
_HERMES_VER_RE = re.compile(r"^\d+(\.\d+)*$")


def _batches():
    return _b


def _m2mod():
    return _m2


def child_digest(parent_batch, parent_head, parent_fp):
    """Stable 12-hex digest binding parent batch + HEAD + fingerprint + kind."""
    raw = "\x00".join([str(parent_batch or ""), str(parent_head or ""),
                       str(parent_fp or ""), KIND])
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]


def child_op_id(parent_batch, parent_head, parent_fp):
    return OP_PREFIX + child_digest(parent_batch, parent_head, parent_fp)


def child_branch(digest):
    return CHILD_BRANCH_PREFIX + digest


def _child_file(op_id):
    return _batches().op_file(op_id)


def _read_child(opf):
    """Read one child record; normalize storage errors to IntegrationError.

    ``read_json`` raises SystemExit on corrupt JSON (shared util
    semantics, unchanged); the boundary here converts that known storage
    error into a refusal, preserving bytes. Never catch BaseException.
    """
    from .batches import read_json as _read_json
    try:
        return _read_json(opf, default=None)
    except (Exception, SystemExit) as exc:
        raise IntegrationError(
            f"record {Path(opf).name} unreadable ({exc}); refusing "
            "without overwriting", http_status=409)


def _scan_children():
    """All podsync child records (best-effort; unreadable files skipped)."""
    from .batches import read_json as _read_json
    try:
        files = sorted(_batches().integration_ops_dir().glob("podsync-*.json"))
    except OSError:
        return []
    out = []
    for path in files:
        try:
            rec = _read_child(path)
        except IntegrationError:
            # Unreadable discovery entries never act; the exact cid path
            # check still refuses with bytes preserved.
            continue
        if isinstance(rec, dict) and rec.get("op") == KIND:
            out.append(rec)
    return out


#: sentinel: lock status unreadable — ownership unknown, never orphan
_UNKNOWN_OWNER = object()


def _lease_evidence():
    """Kernel-verified lease state: (known, live, owner).

    ``known`` is False for unreadable status, non-dict status, or a dict
    whose ``live`` field is missing or not an actual boolean — all
    unknown, never free. Only a real boolean plus an owner string counts
    as evidence; an empty owner string means verifiably free, distinct
    from unknown. ``bool(arbitrary)`` coercion is never used as proof.
    """
    try:
        status = sched.global_lock_status()
    except Exception:  # noqa: BLE001 - read error means unknown, not free
        return False, False, ""
    if not isinstance(status, dict):
        return False, False, ""
    live = status.get("live")
    if not isinstance(live, bool):
        return False, False, ""
    owner = status.get("owner") or ""
    if not isinstance(owner, str):
        return False, False, ""
    return True, live, owner


def _live_lease_owner():
    known, _live, owner = _lease_evidence()
    if not known:
        return _UNKNOWN_OWNER
    return owner


def reconcile_orphan(rec, _lease_proof=None):
    """Mark an abandoned running child; never signals any process.

    This is the in-lock decision step only: it must be called with the
    op lock held AND the global worker lease exclusively acquired by the
    caller (``_lease_proof`` truthy), after a fresh record reload. Any
    other call pattern leaves the record unchanged. Unknown evidence,
    live holders, and reentrant self-proof never orphan. Busy/unknown
    callers must return their input unchanged. Returns a NEW record;
    callers persist it and must return the unchanged input on write
    failure (never an unpersisted orphaned view).
    """
    if not _lease_proof:
        return rec
    if not isinstance(rec, dict) or rec.get("op") != KIND:
        return rec
    if rec.get("status") != "running":
        return rec
    if not (rec.get("lease_owner") or ""):
        return rec
    out = dict(rec)
    out["status"] = "orphaned"
    out["error"] = ("orphaned mid-execution: the previous worker never "
                    "reported back; lease verified free by exclusive "
                    "acquisition held across reload and write; held for "
                    "operator audit, no source claimed")
    out["updated_at"] = utcnow()
    return out


def _lexical_probe(home_abs, cand_abs):
    """Walk the ORIGINAL lexical chain below home; refuse any symlink.

    ``home_abs`` is the abspath anchor (its own trusted canonicalization
    such as /tmp→/private/tmp stays separate via resolve() of the root).
    Every component of the candidate below home is lstat-checked in
    lexical order, so a symlink pointing inside the child is still
    refused. Returns (canonical_root, rel_parts).
    """
    home_p = PurePosixPath(home_abs)
    cand_p = PurePosixPath(cand_abs)
    if cand_p.is_absolute() is False:
        raise IntegrationError(f"path is not absolute: {cand_abs!r}")
    try:
        rel = cand_p.relative_to(home_p)
    except ValueError:
        raise IntegrationError(f"path escapes app root: {cand_abs!r}")
    if not rel.parts or ".." in rel.parts or "." in rel.parts:
        raise IntegrationError(f"path escapes app root: {cand_abs!r}")
    try:
        root = Path(home_abs).resolve()
    except OSError as exc:
        raise IntegrationError(f"app root unresolvable ({exc})")
    probe = root
    for part in rel.parts:
        if part in ("", ".", ".."):
            raise IntegrationError(
                f"path escapes app root: {cand_abs!r}")
        probe = probe / part
        try:
            if os.path.islink(probe):
                raise IntegrationError(
                    f"symlink on lexical path refused: {cand_abs!r}")
        except IntegrationError:
            raise
        except OSError as exc:
            raise IntegrationError(f"path unreadable: {cand_abs!r} ({exc})")
    return root, rel.parts


def _inside_base(resolved_base, home_abs, cand_abs, what):
    """Strict containment: lexical-chain check first, then resolve."""
    root, rel_parts = _lexical_probe(home_abs, cand_abs)
    del root
    try:
        target = Path(home_abs).resolve().joinpath(*rel_parts)
        resolved = target.resolve()
    except OSError as exc:
        raise IntegrationError(f"{what} unresolvable: {cand_abs!r} ({exc})")
    if resolved != resolved_base and resolved_base not in resolved.parents:
        raise IntegrationError(f"{what} escapes containment: "
                               f"{cand_abs!r}")
    return resolved


def _must_inside(child_root, rel):
    """Resolve one child-relative path; refuse escapes/symlinks.

    Lexical symlink walk of the ORIGINAL chain first (a symlink pointing
    inside is still refused), then resolve and require strict containment
    under the child root. The child root itself is refused.
    Returns the resolved Path. Raises IntegrationError on any failure.
    """
    if not isinstance(rel, str) or not rel:
        raise IntegrationError("empty relative path refused")
    pure = PurePosixPath(rel)
    if pure.is_absolute() or ".." in pure.parts or "." in pure.parts:
        raise IntegrationError(f"path escapes child: {rel!r}")
    home_abs = os.path.abspath(paths.home())
    cand_abs = os.path.join(os.path.abspath(str(child_root)), rel)
    try:
        child_resolved = Path(str(child_root)).resolve()
    except OSError as exc:
        raise IntegrationError(f"child root unresolvable ({exc})")
    resolved = _inside_base(child_resolved, home_abs, cand_abs,
                            "child path")
    if resolved == child_resolved:
        raise IntegrationError(f"child root itself refused: {rel!r}")
    try:
        exists = os.path.lexists(resolved)
    except OSError as exc:
        raise IntegrationError(f"child path unreadable: {rel!r} ({exc})")
    if not exists:
        raise IntegrationError(f"child path missing: {rel!r}")
    return resolved


def _read_json_inside(child_root, rel, what):
    """Read + JSON-parse one contained child file. Fails closed."""
    target = _must_inside(child_root, rel)
    try:
        text = target.read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        raise IntegrationError(f"{what} unreadable: {rel!r} ({exc})")
    try:
        data = json.loads(text)
    except (ValueError, TypeError) as exc:
        raise IntegrationError(f"{what} malformed JSON: {rel!r} ({exc})")
    return data


def _run_step(argv, cwd, log_path, env_extra=None, cancel_event=None,
              timeout=STEP_TIMEOUT_S):
    """Bounded pollable process-group runner with live file-backed logs.

    Stdout+stderr stream straight to ``log_path`` (complete log, always
    retained). The poll loop checks cancellation and the deadline without
    depending on child output, so quiet children stay responsive. Only the
    owned process group (start_new_session) is ever signalled: SIGTERM,
    grace, SIGKILL. Returns (rc, outcome, tail) with outcome in
    ok/timeout/cancelled/error; partial output survives every outcome.
    """
    log_path = Path(log_path)
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return None, "error", f"log dir unwritable: {exc}"[:500]
    env = dict(os.environ)
    env.update(env_extra or {})
    header = (f"$ cd {cwd}\n$ {' '.join(argv)}\n"
              f"started: {utcnow()}\n----\n")
    try:
        fh = open(log_path, "w", encoding="utf-8", errors="replace")
    except OSError as exc:
        return None, "error", f"log unwritable: {exc}"[:500]
    outcome, rc = "error", None
    pgid = None
    try:
        with fh:
            fh.write(header)
            fh.flush()
            try:
                proc = subprocess.Popen(
                    list(argv), cwd=str(cwd), stdout=fh,
                    stderr=subprocess.STDOUT, text=True, env=env,
                    start_new_session=True)
            except (OSError, ValueError) as exc:
                fh.write(f"\n[spawn failed: {exc}]\n")
                return None, "error", f"spawn failed: {exc}"[:2000]
            # Own the process-group id from this exact spawn:
            # start_new_session makes the new child PID its own group id,
            # captured here at creation — never resolved later (after the
            # leader might have exited) and never stored or reused
            # elsewhere, so no recycled id can be mistaken for ours.
            try:
                pgid = proc.pid
            except AttributeError:
                pgid = None
            start = time.monotonic()
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    _kill_owned_group(proc, pgid)
                    outcome = "cancelled"
                    fh.write("\n[cancelled by operator; partial log "
                             "retained]\n")
                    break
                if time.monotonic() - start > timeout:
                    _kill_owned_group(proc, pgid)
                    outcome = "timeout"
                    fh.write(f"\n[deadline exceeded ({timeout}s); partial "
                             "log retained]\n")
                    break
                rc = proc.poll()
                if rc is not None:
                    outcome = "ok"
                    fh.write(f"\n[exit {rc}]\n")
                    break
                time.sleep(0.05)
    finally:
        try:
            if proc.poll() is None:
                _kill_owned_group(proc, pgid)
        except Exception:  # noqa: BLE001 - best-effort reaping
            pass
    tail = _tail_file(log_path)
    return rc, outcome, tail


def _group_has_members(pgid):
    """True only if the owned group id still has a live member."""
    if pgid is None:
        return False
    try:
        os.killpg(pgid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def _kill_owned_group(proc, pgid):
    """TERM → grace → KILL for the owned group, even if its leader exited.

    The group id comes from this action's own spawn; signalling is
    confined to it, and each signal round first probes group membership
    so an empty (possibly recycled) group id is never signalled.
    Grandchildren that ignore SIGTERM still fall to the enforced KILL.
    """
    if pgid is None:
        # No owned group id was captured at spawn; without it there is
        # nothing this invocation may signal.
        return
    for sig in (signal.SIGTERM, signal.SIGKILL):
        if not _group_has_members(pgid):
            return
        try:
            os.killpg(pgid, sig)
        except (OSError, ProcessLookupError):
            return
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            try:
                done = proc.poll() is not None
            except Exception:  # noqa: BLE001 - treat as done
                done = True
            if done and not _group_has_members(pgid):
                return
            time.sleep(0.05)


def _tail_file(log_path, limit=LOG_TAIL_READ):
    try:
        with open(log_path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            size = fh.tell()
            fh.seek(max(0, size - limit))
            data = fh.read()
        return data.decode("utf-8", errors="replace")[-TAIL_KEEP:]
    except OSError:
        return ""

def _admit_parent(parent, parent_op_id):
    """Admit only valid prepared / qualifying joint-reresolve records.

    Uses the real pipeline rule: a done prepare, or a done reresolve that
    qualifies via ``m2._pipeline_prepare_rec`` (e.g. kind=joint with run
    membership). Arbitrary done operations are refused. The parent record
    bytes are never modified here.
    """
    if parent.get("status") != "done":
        raise IntegrationError(
            f"parent operation {parent_op_id} is not done "
            f"({parent.get('status') or 'unknown'})", http_status=409)
    if parent.get("op") == "prepare":
        return "prepare"
    if parent.get("op") == "reresolve" \
            and _m2mod()._pipeline_prepare_rec(parent) is not None:
        return "reresolve"
    raise IntegrationError(
        f"parent operation {parent_op_id} is not a valid prepared or "
        "qualifying joint-reresolve record", http_status=409)


def _derive_parent_batch(parent, parent_op_id):
    """Registered auto batch for the parent op (never the base batch).

    Derives via the existing ``m2.batch_id_for_op`` and verifies the
    manifest is actually registered AND bound to this parent: the manifest
    must name this batch id, the parent repo, and reference this parent op
    (origin_m2 is the underlying prepare op for a joint reresolve, or the
    op itself for a prepare). The joint's base batch id is kept only as
    ``recorded_batch_id`` lineage, never as the parent source. Original
    bytes stay untouched.
    """
    b = _batches()
    try:
        bid = _m2mod().batch_id_for_op(parent_op_id)
    except (ValueError, TypeError) as exc:
        raise IntegrationError(
            f"cannot derive registered batch for {parent_op_id}: {exc}",
            http_status=409)
    try:
        from .batches import read_json as _read_json
        manifest = _read_json(b.batch_file(bid), default=None)
    except Exception as exc:  # noqa: BLE001 - unregistered stays refused
        raise IntegrationError(
            f"parent batch {bid} is not registered: {exc}", http_status=409)
    if not isinstance(manifest, dict):
        raise IntegrationError(
            f"parent batch {bid} manifest unreadable; refusing",
            http_status=409)
    mid = manifest.get("batch_id", manifest.get("id"))
    if mid != bid:
        raise IntegrationError(
            f"parent batch manifest id {mid!r} != {bid}; refusing",
            http_status=409)
    if manifest.get("repo") != (parent.get("repo") or ""):
        raise IntegrationError(
            "parent batch manifest repo does not match parent operation; "
            "refusing", http_status=409)
    origin = manifest.get("origin_m2") or ""
    if parent.get("op") == "reresolve":
        want = parent.get("derived_from") or ""
    else:
        want = parent_op_id
    if not want or origin != want:
        raise IntegrationError(
            "parent batch manifest does not reference this parent "
            f"operation (origin_m2={origin!r}); refusing", http_status=409)
    return bid


def _check_parent_containment(parent_path):
    """Parent must be a registered prepared worktree under reviews root.

    Lexical symlink walk first (original chain, even pointing inside),
    then strict containment. The reviews root itself is refused: a
    worktree is never the root.
    """
    try:
        root = (paths.home() / "reviews").resolve()
    except OSError:
        raise IntegrationError("reviews root unresolvable; refusing",
                               http_status=409)
    home_abs = os.path.abspath(paths.home())
    resolved = _inside_base(root, home_abs, os.path.abspath(str(parent_path)),
                            "parent worktree")
    if resolved == root:
        raise IntegrationError("parent worktree is the reviews root "
                               "itself; refusing", http_status=409)
    if not resolved.is_dir():
        raise IntegrationError("parent worktree is not a directory; "
                               "refusing", http_status=409)


def _check_new_path(new_path):
    home_abs = os.path.abspath(paths.home())
    cand_abs = os.path.abspath(str(new_path))
    if os.path.islink(cand_abs) or os.path.exists(cand_abs) \
            or lexists_broken(cand_abs):
        raise IntegrationError("child path already exists or is a symlink; "
                               "refusing without overwriting",
                               http_status=409)
    try:
        root = (paths.home() / "reviews").resolve()
    except OSError:
        raise IntegrationError("reviews root unresolvable; refusing",
                               http_status=409)
    resolved = _inside_base(root, home_abs, cand_abs, "child path")
    if resolved == root or resolved.name != Path(new_path).name:
        raise IntegrationError("child path has unexpected components; "
                               "refusing", http_status=409)


def lexists_broken(path):
    try:
        return os.path.lexists(path) and not os.path.exists(path)
    except OSError:
        return False


def _classify_existing(opf):
    """Missing/unreadable/corrupt/wrong-kind/unknown-status classification.

    Returns (state, rec): state is "missing" or "ok" (matching KIND
    record with a known status). Anything existing-but-unusable raises
    409 — bytes preserved, never overwritten, never treated as absent.
    Unknown statuses are never silently absorbed.
    """
    if not opf.exists() and not lexists_broken(opf):
        return "missing", None
    try:
        from .batches import read_json as _read_json
        rec = _read_json(opf, default=None)
    except Exception as exc:  # noqa: BLE001 - corrupt stays refused
        raise IntegrationError(
            f"existing record {opf.name} unreadable ({exc}); refusing "
            "without overwriting", http_status=409)
    if not isinstance(rec, dict) or rec.get("op") != KIND:
        raise IntegrationError(
            f"existing record {opf.name} is corrupt or a different kind; "
            "refusing without overwriting", http_status=409)
    if rec.get("status") not in REFUSE_STATUSES:
        raise IntegrationError(
            f"existing record {opf.name} has unknown status "
            f"{rec.get('status')!r}; refusing without overwriting",
            http_status=409)
    return "ok", rec


def _require_usable_record(rec, opf):
    """Strict kind/status classifier shared by every duplicate path."""
    if not isinstance(rec, dict) or rec.get("op") != KIND:
        raise IntegrationError(
            f"existing record {opf.name} is corrupt or a different kind; "
            "refusing without overwriting", http_status=409)
    if rec.get("status") not in REFUSE_STATUSES:
        raise IntegrationError(
            f"existing record {opf.name} has unknown status "
            f"{rec.get('status')!r}; refusing without overwriting",
            http_status=409)


def _refuse_unless_missing_or_reusable(opf, full_key):
    """Pre-mutation gate: missing proceeds; reusable returns rec; else 409."""
    state, rec = _classify_existing(opf)
    if state == "missing":
        return None
    _require_usable_record(rec, opf)
    p = rec.get("parent") or {}
    if (p.get("batch_id"), p.get("head"), p.get("fingerprint")) != full_key:
        raise IntegrationError(
            "operation id collision with a different parent key; refusing "
            "without overwriting", http_status=409)
    return rec


def _main_worktree(worktree_path):
    """Main checkout owning a (possibly linked) prepared worktree."""
    b = _batches()
    listed = b._run_git(["worktree", "list", "--porcelain"], worktree_path)
    if listed.returncode == 0:
        for line in (listed.stdout or "").splitlines():
            if line.startswith("worktree "):
                cand = line[len("worktree "):].strip()
                if cand:
                    return cand
    return worktree_path


def _add_child_worktree(child, branch, new_path, live):
    """git worktree add + identity verification; failures retained."""
    b = _batches()
    cid = child["op_id"]
    parent_path = live["path"]
    main_wt = _main_worktree(parent_path)
    added = b._run_git(["worktree", "add", "-b", branch, str(new_path),
                        live["head"]], main_wt)
    if added.returncode != 0:
        child["status"] = "failed"
        child["error"] = ("child worktree add failed: "
                          + ((added.stderr or added.stdout or "")
                             .strip()[-500:]))
        child["updated_at"] = utcnow()
        write_json(_child_file(cid), child)
        raise IntegrationError(child["error"], http_status=409)
    snap = b._snapshot(str(new_path))
    if (snap is None or snap.get("head") != live["head"]
            or snap.get("fingerprint") != live["fingerprint"]):
        child["status"] = "failed"
        child["error"] = ("child worktree identity mismatch after add; "
                          "retained for audit, nothing started")
        child["updated_at"] = utcnow()
        write_json(_child_file(cid), child)
        raise IntegrationError(child["error"], http_status=409)
    live_branch = b._git_text(["branch", "--show-current"], str(new_path))
    if live_branch != branch:
        child["status"] = "failed"
        child["error"] = ("child worktree branch is "
                          f"{live_branch or 'unknown/detached'}, "
                          f"expected {branch}")
        child["updated_at"] = utcnow()
        write_json(_child_file(cid), child)
        raise IntegrationError(child["error"], http_status=409)
    child["result"]["head"] = snap["head"]
    child["result"]["fingerprint"] = snap["fingerprint"]


def request_podsync(parent_op_id, expect_head, expect_fp):
    """Reserve the podsync child for a prepared parent op.

    The caller holds the global worker lease. Order: admit parent →
    verify live source + expect match → derive/verify batch → parent
    containment → duplicate discovery (scan + disk; reusable returns the
    retained pointer, never auto-completes) → new-path check → persist
    reserved under the op lock → worktree add. Stale expects, drift,
    collisions, corrupt records and every recorded state refuse or return
    without starting, overwriting, or resuming anything.
    Returns (child_rec, child_op_id, created).
    """
    b = _batches()
    m = _m2mod()
    opf, parent = b._load_op(parent_op_id)
    del opf
    _admit_parent(parent, parent_op_id)
    live = b._check_op_source(parent)
    if not expect_head or not expect_fp:
        raise IntegrationError("expected parent HEAD/fingerprint required",
                               http_status=400)
    if (expect_head != live["head"]
            or expect_fp != live["fingerprint"]):
        raise IntegrationError(
            "displayed parent source moved since confirm; refusing to "
            f"operate (expected {str(expect_head)[:12]}/"
            f"{str(expect_fp)[:12]}, live {live['head'][:12]}/"
            f"{live['fingerprint'][:12]})", http_status=409)
    parent_batch = _derive_parent_batch(parent, parent_op_id)
    digest = child_digest(parent_batch, live["head"], live["fingerprint"])
    cid = OP_PREFIX + digest
    full_key = (parent_batch, live["head"], live["fingerprint"])
    owner = _live_lease_owner()
    lease_owner = "" if owner is _UNKNOWN_OWNER else owner
    # Containment BEFORE any git mutation — but duplicate discovery runs
    # before the new-path existence check so an existing completed child
    # path reports its retained pointer instead of an existence error.
    _check_parent_containment(live["path"])
    branch = child_branch(digest)
    new_path = paths.home() / "reviews" / cid
    for rec in _scan_children():
        p = rec.get("parent") or {}
        if (p.get("batch_id"), p.get("head"), p.get("fingerprint")) \
                != full_key:
            continue
        if rec.get("op_id") != cid:
            # Same full key, different id: only possible via id tampering.
            raise IntegrationError(
                "a podsync child already exists for this parent under a "
                f"different id ({rec.get('op_id')}); refusing duplicate",
                http_status=409)
        # Every duplicate path uses the same strict classifier: unknown
        # status or wrong kind refuses with bytes preserved (never a
        # silent reuse, never an overwrite).
        _require_usable_record(rec, _child_file(cid))
        # Any recorded state returns its retained pointer here; nothing
        # is auto-completed, resumed, or overwritten.
        return rec, cid, False
    # Same digest on disk, any shape: missing proceeds; anything else
    # (unreadable/corrupt/wrong-kind/unknown-status/different key) refuses
    # with bytes preserved — never overwritten, never treated as absent.
    disk_rec = _refuse_unless_missing_or_reusable(_child_file(cid), full_key)
    if disk_rec is not None:
        return disk_rec, cid, False
    _check_new_path(new_path)
    res = parent.get("result") or {}
    runs = parent.get("runs")
    child = {
        "schema": 1, "op": KIND, "kind": KIND, "op_id": cid,
        "repo": parent.get("repo") or "",
        "run_id": parent.get("run_id") or "",
        "batch_id": parent_batch,
        "runs": [str(r) for r in runs] if isinstance(runs, list) else [],
        "parent": {"op_id": parent_op_id, "batch_id": parent_batch,
                   "recorded_batch_id": parent.get("batch_id") or "",
                   "run_id": parent.get("run_id") or "",
                   "runs": [str(r) for r in runs]
                   if isinstance(runs, list) else [],
                   "branch": res.get("branch") or "",
                   "head": live["head"],
                   "fingerprint": live["fingerprint"]},
        "expect": {"head": expect_head, "fingerprint": expect_fp},
        "result": {"path": str(new_path), "branch": branch, "head": "",
                   "fingerprint": ""},
        "bootstrap": {}, "verify": {}, "commit": {}, "after": {},
        "steps": [], "log_files": {},
        "lease_owner": lease_owner,
        "status": "reserved", "error": "",
        "created_at": utcnow(), "updated_at": utcnow(),
    }
    with m.op_locked(cid):
        # Re-check under the op lock so two racers cannot double-create;
        # an unreadable/corrupt file here also refuses (never overwritten).
        # A reusable record is returned as-is — never ignored/overwritten.
        again = _refuse_unless_missing_or_reusable(_child_file(cid),
                                                  full_key)
        if again is not None:
            return again, cid, False
        # Persist reserved BEFORE git mutates anything, so a crash never
        # leaves an unrecorded worktree. A later crash before execute
        # leaves a retained reserved record; repeats return its pointer
        # (no automatic completion — that needs separately reviewed
        # intent, out of this call's scope).
        write_json(_child_file(cid), child)
        try:
            _add_child_worktree(child, branch, new_path, live)
        except IntegrationError:
            raise
        child["updated_at"] = utcnow()
        write_json(_child_file(cid), child)
    return child, cid, True

def _pkg_version(pkg_json):
    """Installed package version from a parsed package.json. Fails closed."""
    if not isinstance(pkg_json, dict):
        raise IntegrationError("installed package.json is not an object")
    ver = pkg_json.get("version")
    if not isinstance(ver, str) or not ver:
        raise IntegrationError("installed package.json has no version")
    return ver


def _declared_versions(manifest_json, package):
    """Declared versions across dependency fields. Empty set if absent."""
    out = set()
    if not isinstance(manifest_json, dict):
        return out
    for field in ("dependencies", "devDependencies", "peerDependencies",
                  "optionalDependencies"):
        section = manifest_json.get(field)
        if isinstance(section, dict):
            ver = section.get(package)
            if isinstance(ver, str) and ver:
                out.add(ver.strip())
    return out


def verify_bootstrap(child_path):
    """Verify child-local installed inputs. Fails closed with reasons.

    Reads (inside the child only): root + example manifests as JSON and the
    installed ``node_modules/<pkg>/package.json`` versions, plus the Podfile
    helper as a real non-empty non-symlink file. A declared lock string or
    an empty/symlinked helper is not installed proof.
    Returns (ok, info_dict, error).
    """
    problems = []
    info = {}
    manifests = {}
    for rel in ("package.json", "example/package.json"):
        try:
            manifests[rel] = _read_json_inside(child_path, rel,
                                               "manifest " + rel)
        except IntegrationError as exc:
            problems.append(str(exc))
            manifests[rel] = None
    declared_rn, declared_nitro = set(), set()
    for rel, data in manifests.items():
        if data is None:
            continue
        declared_rn |= _declared_versions(data, "react-native")
        declared_nitro |= _declared_versions(data,
                                             "react-native-nitro-modules")
    info["declared_react_native"] = sorted(declared_rn)
    info["declared_nitro_modules"] = sorted(declared_nitro)
    if EXPECTED_RN not in declared_rn:
        problems.append(f"react-native {EXPECTED_RN} not declared in "
                        "child manifests")
    if EXPECTED_NITRO not in declared_nitro:
        problems.append(f"react-native-nitro-modules {EXPECTED_NITRO} not "
                        "declared in child manifests")
    installed = {}
    for rel in ("node_modules/react-native/package.json",
                "node_modules/react-native-nitro-modules/package.json",
                "example/node_modules/react-native/package.json",
                "example/node_modules/react-native-nitro-modules/package.json"):
        try:
            data = _read_json_inside(child_path, rel, "installed " + rel)
            installed[rel] = _pkg_version(data)
        except IntegrationError as exc:
            installed[rel] = f"UNREADABLE: {exc}"
    info["installed"] = installed
    # The example tree is what `pod` consumes: it must carry both packages
    # at the exact expected versions.
    for pkg, want in (("react-native", EXPECTED_RN),
                      ("react-native-nitro-modules", EXPECTED_NITRO)):
        got = installed.get(f"example/node_modules/{pkg}/package.json", "")
        if got != want:
            problems.append(f"example installed {pkg} is {got!r}, "
                            f"expected {want!r}")
    try:
        script = _must_inside(child_path, POD_SCRIPT_REL)
    except IntegrationError as exc:
        problems.append(str(exc))
        script = None
    if script is not None:
        try:
            if script.stat().st_size == 0:
                problems.append(f"Podfile helper {POD_SCRIPT_REL} is empty")
        except OSError as exc:
            problems.append(f"Podfile helper {POD_SCRIPT_REL} unreadable "
                            f"({exc})")
    if problems:
        return False, info, "; ".join(problems)
    info["pod_script"] = POD_SCRIPT_REL
    return True, info, ""


def _lock_section_pins(lock_text):
    """Parse the Podfile.lock PODS section into {name: version}.

    Only depth-2 lines (exactly two leading spaces) define pins; deeper
    nested dependency entries (which may omit versions) are skipped, and
    any other depth ends the section. A malformed or duplicate depth-2 pin
    fails closed. Returns (pins, error).
    """
    if lock_text is None:
        return None, "Podfile.lock unreadable"
    lines = lock_text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip() == "PODS:" and not line.startswith((" ", "\t")):
            if start is not None:
                return None, "duplicate PODS section; refusing"
            start = i + 1
    if start is None:
        return None, "Podfile.lock has no PODS section"
    pins = {}
    for line in lines[start:]:
        if line.strip() == "":
            continue
        stripped = line.lstrip(" ")
        depth = len(line) - len(stripped)
        if depth < 2:
            break
        if depth > 2:
            continue  # nested dependency entry, never a pin
        m = _PIN_RE.match(stripped)
        if not m:
            return None, f"malformed PODS pin line: {stripped[:120]!r}"
        name, ver = m.group(1), m.group(2).strip()
        if name in pins:
            if pins[name] != ver:
                return None, f"conflicting duplicate pin: {name!r}"
            return None, f"duplicate pin: {name!r}"
        if not ver:
            return None, f"versionless pin: {name!r}"
        pins[name] = ver
    if not pins:
        return None, "Podfile.lock PODS section has no pins"
    return pins, ""


def _hermes_podspec_version(spec_text, rel):
    """Parse the generated Hermes podspec as JSON with exact checks.

    The pod name must be exactly ``hermes-engine`` (a substring match
    would admit ``not-hermes``) and the version a numeric dotted release.
    """
    if spec_text is None:
        raise IntegrationError(f"Hermes podspec unreadable: {rel}")
    try:
        data = json.loads(spec_text)
    except (ValueError, TypeError) as exc:
        raise IntegrationError(f"Hermes podspec malformed JSON: {rel} "
                               f"({exc})")
    if not isinstance(data, dict):
        raise IntegrationError(f"Hermes podspec is not an object: {rel}")
    name = data.get("name", "")
    if name != "hermes-engine":
        raise IntegrationError(f"Hermes podspec names {name!r}, not "
                               f"exactly 'hermes-engine': {rel}")
    ver = data.get("version")
    if not isinstance(ver, str) or not _HERMES_VER_RE.match(ver):
        raise IntegrationError(f"Hermes podspec version {ver!r} is not a "
                               f"numeric dotted release: {rel}")
    return ver


def verify_pod_lock(child_path):
    """Semantic Podfile.lock verification. FAILS CLOSED.

    Requires: both RN prebuilt pods pinned to EXPECTED_RN; hermes-engine
    pin present AND equal to the child-local generated podspec version
    (parsed as JSON, never guessed). Returns (ok, info_dict, error).
    """
    try:
        lock_target = _must_inside(child_path, "example/ios/Podfile.lock")
    except IntegrationError as exc:
        return False, {}, str(exc)
    try:
        lock_text = lock_target.read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        return False, {}, f"Podfile.lock unreadable ({exc})"
    pins, err = _lock_section_pins(lock_text)
    if pins is None:
        return False, {}, err
    problems = []
    for pod in ("ReactNativeDependencies", "React-Core-prebuilt"):
        ver = pins.get(pod, "")
        if ver != EXPECTED_RN:
            problems.append(f"{pod} pin {ver!r} (expected {EXPECTED_RN!r})")
    hermes_pin = pins.get("hermes-engine", "")
    if not hermes_pin:
        problems.append("hermes-engine pin absent")
    try:
        spec_target = _must_inside(child_path, HERMES_SPEC_REL)
    except IntegrationError as exc:
        problems.append(str(exc))
        spec_target = None
    spec_ver = ""
    if spec_target is not None:
        try:
            spec_text = spec_target.read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            problems.append(f"Hermes podspec unreadable ({exc})")
        else:
            try:
                spec_ver = _hermes_podspec_version(spec_text, HERMES_SPEC_REL)
            except IntegrationError as exc:
                problems.append(str(exc))
    if spec_ver and hermes_pin and hermes_pin != spec_ver:
        problems.append(f"hermes-engine pin {hermes_pin!r} != child-local "
                        f"podspec {spec_ver!r}")
    if problems:
        return False, {"pins": {k: pins[k] for k in PODS if k in pins},
                       "hermes_podspec": spec_ver}, "; ".join(problems)
    return True, {"pins": {k: pins[k] for k in PODS},
                  "hermes_podspec": spec_ver}, ""


def _porcelain_z(args, cwd):
    """Run git with NUL-safe output; returns list of raw entries or None."""
    b = _batches()
    proc = b._run_git(args, str(cwd))
    if proc.returncode != 0:
        return None
    out = proc.stdout or ""
    return [e for e in out.split("\0") if e != ""]


def tracked_changes(child_path):
    """Full tracked change inventory with NUL-safe parsing.

    Returns (changes, ignored): ``changes`` maps path -> status info;
    renames record BOTH ends (``old -> new`` keyed under the new path plus
    a ``renamed_from`` entry). Untracked non-ignored files are unexpected
    (never staged). Ignored/generated files are listed separately, never
    as changes. Drops nothing, skips nothing.
    """
    b = _batches()
    entries = _porcelain_z(["-c", "core.quotePath=false", "status",
                            "--porcelain=v1", "--untracked-files=all", "-z"],
                           str(child_path))
    if entries is None:
        return None, "git status unreadable"
    changes = {}
    ignored = []
    i = 0
    while i < len(entries):
        entry = entries[i]
        i += 1
        if len(entry) < 4 or entry[2] != " ":
            # Malformed/truncated NUL entry: fail closed, never drop it.
            return None, f"malformed status entry: {entry[:80]!r}"
        xy, rel = entry[:2], entry[3:]
        if not rel:
            return None, "malformed status entry with empty path"
        if "R" in xy or "C" in xy:
            # Rename/copy on either the index or worktree column: the next
            # NUL token is the other end. Both ends are recorded.
            if i >= len(entries) or not entries[i]:
                return None, ("truncated rename entry for "
                               f"{rel[:80]!r}; refusing")
            other = entries[i]
            i += 1
            changes[rel] = {"status": xy, "renamed_from": other}
            changes[other + " (renamed-away)"] = {"status": xy,
                                                  "renamed_to": rel}
            continue
        if xy.strip() == "??":
            is_ignored = b._git_text(["check-ignore", "-q", "--", rel],
                                     str(child_path)) is not None
            if is_ignored:
                ignored.append(rel)
            else:
                changes[rel] = {"status": "untracked"}
            continue
        is_ignored = b._git_text(["check-ignore", "-q", "--", rel],
                                 str(child_path)) is not None
        if is_ignored:
            ignored.append(rel)
            continue
        changes[rel] = {"status": xy.strip() or "unknown"}
    return changes, ignored


def _staged_set(child_path):
    entries = _porcelain_z(["diff", "--cached", "--name-only", "-z"],
                           str(child_path))
    if entries is None:
        return None
    return set(entries)


def _parent_bytes(opf):
    try:
        return Path(opf).read_bytes()
    except OSError:
        return None


def _commit_child(child_path, branch, child_op_id, before_head, parent_opf,
                  parent_sha):
    """Commit exactly ALLOWED_COMMIT on the child branch. Narrow by design.

    Inventory covers BOTH index and worktree (an unstaged Podfile.lock
    is a real change, never "no changes"). Only after refusing every
    unexpected path is the exact allowed lock staged; the cached set is
    rechecked, then committed, then the after-state verified.
    """
    b = _batches()
    if b._git_text(["branch", "--show-current"], str(child_path)) != branch:
        return {"committed": False,
                "reason": "branch changed during podsync; commit refused"}
    if b._git_head(str(child_path), "HEAD") != before_head:
        return {"committed": False,
                "reason": "HEAD advanced mid-action; operator review "
                          "required"}
    # Parent must be byte-identical to the recorded parent source.
    if _parent_bytes(parent_opf) != parent_sha:
        return {"committed": False,
                "reason": "parent operation changed during action; "
                          "refusing commit"}
    changes, ignored = tracked_changes(child_path)
    if changes is None:
        return {"committed": False, "reason": ignored}
    unexpected = sorted(p for p in changes if p not in ALLOWED_COMMIT)
    if unexpected:
        renames = sorted(
            f"{v.get('renamed_from')} -> {p}"
            for p, v in changes.items()
            if isinstance(v, dict) and v.get("renamed_from")
            and p in unexpected)
        detail = f"renamed [{'; '.join(renames[:5])}]; " if renames else ""
        return {"committed": False,
                "reason": "unexpected tracked changes blocked and "
                          f"retained: {detail}"
                          f"{', '.join(unexpected[:10])}",
                "unexpected": unexpected,
                "ignored": ignored}
    lock = Path(child_path) / ALLOWED_COMMIT[0]
    try:
        if not lock.is_file() or lock.is_symlink():
            return {"committed": False,
                    "reason": "Podfile.lock missing or not a real file; "
                              "refusing commit"}
    except OSError:
        return {"committed": False,
                "reason": "Podfile.lock unreadable; refusing commit"}
    if ALLOWED_COMMIT[0] not in changes:
        # Truly zero source changes — still requires the clean proof below.
        snap = b._snapshot(str(child_path))
        if snap is None or not snap.get("clean"):
            return {"committed": False,
                    "reason": "worktree not clean although no lock change; "
                              "refusing noop claim"}
        return {"committed": False, "reason": "no changes"}
    add = b._run_git(["add", "--", ALLOWED_COMMIT[0]], str(child_path))
    if add.returncode != 0:
        return {"committed": False, "reason": "git add failed"}
    staged = _staged_set(child_path)
    if staged is None:
        return {"committed": False, "reason": "staged set unreadable"}
    if set(staged) != {ALLOWED_COMMIT[0]}:
        return {"committed": False,
                "reason": "cached set is not exactly the allowed lock "
                          f"after staging: {sorted(staged)[:10]}",
                "unexpected": sorted(set(staged) - set(ALLOWED_COMMIT))}
    subject = f"chore(integration): podsync {child_op_id}"
    body = (f"pod update {' '.join(PODS)} --no-repo-update\n"
            f"before: {before_head}\nbranch: {branch}")
    proc = b._run_git(["-c", "user.name=openmainty",
                       "-c", "user.email=openmainty@localhost",
                       "commit", "-m", subject, "-m", body],
                      str(child_path))
    if proc.returncode != 0:
        detail = ((proc.stderr or "") + "\n" + (proc.stdout or "")).strip()
        return {"committed": False, "reason": "git commit failed",
                "output": detail[-2000:]}
    # After commit: exact changed paths, branch, HEAD, parent identity.
    shown = _porcelain_z(["show", "--pretty=format:", "--name-only", "-z",
                          "HEAD"], str(child_path))
    if shown is None or set(shown) != set(ALLOWED_COMMIT):
        return {"committed": False,
                "reason": "post-commit changed paths differ from the "
                          f"single allowed file: {shown}",
                "unexpected": sorted(set(shown or []) - set(ALLOWED_COMMIT))}
    if b._git_text(["branch", "--show-current"], str(child_path)) != branch:
        return {"committed": False,
                "reason": "branch changed during commit; operator review "
                          "required"}
    head = b._git_head(str(child_path), "HEAD")
    if head == before_head:
        return {"committed": False,
                "reason": "HEAD did not advance after commit"}
    if _parent_bytes(parent_opf) != parent_sha:
        return {"committed": False,
                "reason": "parent operation changed during commit"}
    snap = b._snapshot(str(child_path))
    if (snap is None or snap.get("head") != head
            or not snap.get("fingerprint") or not snap.get("clean")):
        return {"committed": False,
                "reason": "child source unreadable or dirty after commit"}
    return {"committed": True, "head": head,
            "fingerprint": snap["fingerprint"]}


def execute_podsync(child_op_id, cancel_event=None, _run=None):
    """Run a reserved podsync child to completion (caller holds the lease).

    Deterministic steps only: yarn bootstrap → input verify → unexpected
    change gate → pod update → semantic lock verify → single-file commit.
    No model, no prompt, no gate/approval/hold change. Cancellation kills
    only the owned process group; partial files and logs are retained.
    """
    b = _batches()
    m = _m2mod()
    opf = _child_file(child_op_id)
    rec = _read_child(opf)
    if not isinstance(rec, dict) or rec.get("op") != KIND:
        raise IntegrationError(f"unknown podsync operation {child_op_id!r}",
                               http_status=404)
    if rec.get("status") != "reserved":
        # Reserved/crash states refuse unsafe duplication: running means a
        # live holder (caller holds the lease, so this is reentry), and
        # every terminal state needs a separately reviewed new key.
        raise IntegrationError(
            f"podsync {child_op_id} is {rec.get('status') or 'unknown'}, "
            "not reserved — refusing duplicate execution", http_status=409)
    run = _run or _run_step
    parent = rec.get("parent") or {}
    with m.op_locked(child_op_id):
        fresh = _read_child(opf)
        if not isinstance(fresh, dict) or fresh.get("status") != "reserved":
            raise IntegrationError(
                f"podsync {child_op_id} left reserved state; refusing",
                http_status=409)
        # Re-verify the parent binding at execution start (stale-UI guard).
        try:
            popf, pop = b._load_op(parent.get("op_id") or "")
            plive = b._check_op_source(pop)
        except IntegrationError as exc:
            return _fail(rec, opf, f"parent source moved before execution: "
                                   f"{exc}")
        if (plive["head"] != parent.get("head")
                or plive["fingerprint"] != parent.get("fingerprint")):
            return _fail(rec, opf,
                         "parent HEAD/fingerprint changed since reserve; "
                         "refusing to operate on a newer source")
        parent_sha = _parent_bytes(popf)
        child_path = Path(rec["result"]["path"])
        if not _contained(child_path):
            return _fail(rec, opf, "child worktree escaped the app reviews "
                                   "root; refusing")
        branch = rec["result"]["branch"]
        before_head = parent.get("head") or ""
        # Enforce the exact recorded child snapshot at start: HEAD,
        # fingerprint, clean tree, and branch.
        start_snap = b._snapshot(str(child_path))
        if (start_snap is None
                or start_snap.get("head") != before_head
                or start_snap.get("fingerprint")
                != (rec["result"] or {}).get("fingerprint")
                or not start_snap.get("clean")):
            return _fail(rec, opf,
                         "child worktree is not the exact recorded clean "
                         "snapshot at start; refusing")
        if b._git_text(["branch", "--show-current"],
                       str(child_path)) != branch:
            return _fail(rec, opf, "child worktree branch moved since "
                                   "reserve; refusing")
        rec["status"] = "running"
        rec["updated_at"] = utcnow()
        write_json(opf, rec)
        if cancel_event is not None and cancel_event.is_set():
            rec["status"] = "cancelled"
            rec["error"] = "cancelled by operator before start"
            rec["updated_at"] = utcnow()
            write_json(opf, rec)
            return rec
        # 1. Yarn bootstrap (repo-pinned command, scripts disabled).
        ylog = _step_log_path(child_op_id, "yarn")
        rc, outcome, tail = run(list(YARN_ARGV), str(child_path), ylog,
                                env_extra=dict(YARN_EXTRA_ENV),
                                cancel_event=cancel_event)
        _record_step(rec, opf, "yarn", YARN_ARGV, child_path, rc, outcome,
                     tail, ylog.name)
        if outcome == "cancelled":
            rec["status"] = "cancelled"
            rec["error"] = "cancelled by operator during yarn bootstrap; " \
                           "partial log retained"
            rec["updated_at"] = utcnow()
            write_json(opf, rec)
            return rec
        if outcome == "timeout":
            return _fail(rec, opf, "yarn bootstrap deadline exceeded; "
                                   "partial log retained")
        if outcome != "ok" or (rc or 0) != 0:
            return _fail(rec, opf, "yarn bootstrap failed; inputs missing — "
                                   "install the toolchain and retry with a "
                                   "new review, nothing proven")
        # 2. Verify child-local installed inputs.
        try:
            ok, info, err = verify_bootstrap(child_path)
        except IntegrationError as exc:
            return _fail(rec, opf, f"child inputs unverifiable: {exc}")
        rec["bootstrap"] = {"ok": ok, "info": info, "error": err}
        rec["updated_at"] = utcnow()
        write_json(opf, rec)
        if not ok:
            return _fail(rec, opf, f"child inputs unverified: {err}")
        # 2b. Bootstrap must not touch tracked source: any tracked change
        # or unexpected untracked file fails closed here, before pod runs.
        changes, ignored = tracked_changes(child_path)
        if changes is None:
            return _fail(rec, opf, f"post-bootstrap inventory failed: "
                                   f"{ignored}")
        if changes:
            return _fail(rec, opf, "unexpected source changes after "
                                   f"bootstrap, retained: "
                                   f"{sorted(changes)[:10]}")
        # 3. Scoped pod update (fixed argv, example/ios only).
        pod_cwd = _must_inside(child_path, "example/ios")
        plog = _step_log_path(child_op_id, "pod")
        rc, outcome, tail = run(list(POD_UPDATE_ARGV), str(pod_cwd), plog,
                                cancel_event=cancel_event)
        _record_step(rec, opf, "pod", POD_UPDATE_ARGV, pod_cwd, rc, outcome,
                     tail, plog.name)
        if outcome == "cancelled":
            rec["status"] = "cancelled"
            rec["error"] = "cancelled by operator during pod update; " \
                           "partial log retained"
            rec["updated_at"] = utcnow()
            write_json(opf, rec)
            return rec
        if outcome == "timeout":
            return _fail(rec, opf, "pod update deadline exceeded; partial "
                                   "log retained")
        if outcome != "ok" or (rc or 0) != 0:
            return _fail(rec, opf, "pod update failed; lock not synchronized")
        # 4. Semantic lock verification (rc0 alone is never success).
        ok, info, err = verify_pod_lock(child_path)
        rec["verify"] = {"ok": ok, "info": info, "error": err}
        rec["updated_at"] = utcnow()
        write_json(opf, rec)
        if not ok:
            return _fail(rec, opf, f"lock verification failed: {err}")
        # 5. Re-read parent/source immediately before commit.
        try:
            _popf2, _pop2 = b._load_op(parent.get("op_id") or "")
            del _popf2
            _plive2 = b._check_op_source(_pop2)
        except IntegrationError as exc:
            return _fail(rec, opf, "parent source moved before commit; "
                                   f"refusing commit: {exc}")
        if (_plive2["head"] != parent.get("head")
                or _plive2["fingerprint"] != parent.get("fingerprint")):
            return _fail(rec, opf, "parent HEAD/fingerprint changed since "
                                   "reserve; refusing commit on drifted "
                                   "parent")
        commit = _commit_child(str(child_path), branch, child_op_id,
                               before_head, popf, parent_sha)
        rec["commit"] = commit
        after = b._snapshot(str(child_path))
        rec["after"] = {"head": (after or {}).get("head") or "",
                        "fingerprint": (after or {}).get("fingerprint")
                        or "",
                        "clean": bool((after or {}).get("clean"))}
        if commit.get("committed"):
            rec["result"]["head"] = commit["head"]
            rec["result"]["fingerprint"] = commit["fingerprint"]
            rec["status"] = "done"
            rec["error"] = ""
            rec["note"] = ("Podfile.lock synchronized on the child branch; "
                           "native validation still pending — not verified, "
                           "not ready")
        elif commit.get("reason") == "no changes":
            # No-change outcomes still carry the complete source-bound
            # verification above (lock parse + clean snapshot).
            rec["status"] = "done"
            rec["error"] = ""
            rec["note"] = ("lock already synchronized (noop); native "
                           "validation still pending — not verified, "
                           "not ready")
        else:
            return _fail(rec, opf, "commit refused: "
                                   f"{commit.get('reason') or ''}; "
                                   "unexpected changes retained, nothing "
                                   "discarded")
        rec["updated_at"] = utcnow()
        write_json(opf, rec)
        return rec


def _step_log_path(child_op_id, step):
    b = _batches()
    return b.integration_ops_dir() / f"{child_op_id}.podsync.{step}.log.txt"


def _record_step(rec, opf, name, argv, cwd, rc, outcome, tail, log_name):
    rec.setdefault("steps", []).append(
        {"name": name, "argv": list(argv), "cwd": str(cwd), "rc": rc,
         "outcome": outcome, "tail": tail or "", "log": log_name,
         "at": utcnow()})
    # Persist this child's fixed log identity so the source-owned log API
    # can serve actual command logs on every path (success, failure,
    # partial, cancel, timeout) — never only a response shape.
    rec.setdefault("log_files", {})[name] = log_name
    rec["updated_at"] = utcnow()
    write_json(opf, rec)


def _fail(rec, opf, error):
    rec["status"] = "failed"
    rec["error"] = str(error)[:1000]
    rec["updated_at"] = utcnow()
    write_json(opf, rec)
    return rec


def _contained(child_path):
    """Child worktrees live strictly under the app reviews root.

    Same lexical-first strictness as creation time: original-chain
    symlinks (even pointing inside), root itself, and missing
    directories all fail. Used on every execution path.
    """
    try:
        root = (paths.home() / "reviews").resolve()
        home_abs = os.path.abspath(paths.home())
        resolved = _inside_base(root, home_abs,
                                os.path.abspath(str(child_path)),
                                "child worktree")
    except IntegrationError:
        return False
    if resolved == root:
        return False
    try:
        return resolved.is_dir()
    except OSError:
        return False


def status_podsync(child_op_id):
    """Read-only status with ordered orphan reconciliation.

    Order: classify → (running + recorded owner only) evidence pre-check
    → non-blocking global-lease acquire → non-blocking op lock → fresh
    reload → reconcile → write → release both. A busy lease or busy op
    lock, unknown/malformed evidence, a live holder, or a reentrant
    self-acquire all return the input unchanged. The lease is held
    across reload, decision and write, and released on every path
    including OpBusy and read/write errors. No PID is ever signalled.
    """
    opf = _child_file(child_op_id)
    state, rec = _classify_existing(opf)
    if state == "missing" or not isinstance(rec, dict) \
            or rec.get("op") != KIND:
        raise IntegrationError(f"unknown podsync operation {child_op_id!r}",
                               http_status=404)
    if rec.get("status") != "running" or not (rec.get("lease_owner") or ""):
        return rec
    known, live, _cur = _lease_evidence()
    if not known or live:
        # Unknown evidence or a live holder: never mark, never prove.
        return rec
    if sched.worker_lease_held():
        # This thread already owns the worker lease: any acquisition
        # would reentrantly hand back our own lease. Never treat
        # self-ownership as proof of a free lease.
        return rec
    import secrets as _secrets
    probe = "podsync-orphan-probe-%s" % _secrets.token_hex(4)
    try:
        token = sched.acquire_worker_lease(probe)
    except Exception:  # noqa: BLE001 - acquire failure proves nothing
        return rec
    if token is None:
        # Busy: another live holder exists.
        return rec
    if token != probe:
        # Reentrant return of an already-held lease (defensive: the
        # held-check above should already exclude this). Balance only
        # this nested acquisition so the outer level is preserved, and
        # never treat it as proof.
        try:
            sched.release_worker_lease(token)
        except Exception:  # noqa: BLE001 - bookkeeping best-effort
            pass
        return rec
    # token == probe: we exclusively own the lease from here until the
    # finally release below. No other live holder can exist in between.
    try:
        m = _m2mod()
        try:
            with m.op_locked(child_op_id):
                fresh = _read_child(opf)
                if not isinstance(fresh, dict) \
                        or fresh.get("op") != KIND:
                    raise IntegrationError(
                        f"unknown podsync operation {child_op_id!r}",
                        http_status=404)
                if fresh.get("status") != "running" \
                        or (fresh.get("lease_owner") or "") \
                        != (rec.get("lease_owner") or ""):
                    return fresh
                out = reconcile_orphan(fresh, _lease_proof=True)
                if out is fresh or out.get("status") != "orphaned":
                    return out
                try:
                    write_json(opf, out)
                except OSError:
                    # Persist failed: return the unchanged saved record,
                    # never an unpersisted orphaned view.
                    return fresh
                return out
        except m.OpBusy:
            return rec
    finally:
        try:
            sched.release_worker_lease(token)
        except Exception:  # noqa: BLE001 - release even on errors
            pass


def validate_child_for_fastcheck(rec):
    """Narrow child eligibility for a later new-source-bound fastcheck.

    Requires: done child; recorded parent still a qualifying prepared /
    joint-reresolve record with live source matching the recorded parent
    binding; child after-state fingerprint bound to the committed result;
    exact live child path/branch/clean state. Never imports or passes
    gates.
    """
    b = _batches()
    if not isinstance(rec, dict) or rec.get("op") != KIND:
        raise IntegrationError("not a podsync operation — 검증 실행 거부")
    if rec.get("status") != "done":
        raise IntegrationError(
            f"podsync operation {rec.get('op_id') or ''}은 완료 상태가 아님 "
            f"({rec.get('status') or 'unknown'}) — 검증 실행 거부")
    parent = rec.get("parent") or {}
    try:
        _popf, pop = b._load_op(parent.get("op_id") or "")
        del _popf
    except IntegrationError:
        raise IntegrationError("recorded parent operation unreadable — "
                               "검증 실행 거부")
    _admit_parent(pop, parent.get("op_id") or "")
    try:
        plive = b._check_op_source(pop)
    except IntegrationError as exc:
        raise IntegrationError(f"recorded parent source unreadable — "
                               f"검증 실행 거부: {exc}")
    if (plive["head"] != parent.get("head")
            or plive["fingerprint"] != parent.get("fingerprint")):
        raise IntegrationError("recorded parent binding moved — 검증 실행 "
                               "거부")
    after = rec.get("after") or {}
    res = rec.get("result") or {}
    if not after.get("head") or not after.get("fingerprint"):
        raise IntegrationError("child after-state incomplete — 검증 실행 "
                               "거부")
    if (after.get("head") != res.get("head")
            or after.get("fingerprint") != res.get("fingerprint")):
        raise IntegrationError("child after-state does not match its "
                               "committed result — 검증 실행 거부")
    child_path = res.get("path") or ""
    if not _contained(Path(child_path)):
        raise IntegrationError("child worktree escaped reviews root — "
                               "검증 실행 거부")
    if b._git_text(["branch", "--show-current"], str(child_path)) \
            != res.get("branch"):
        raise IntegrationError("child branch moved — 검증 실행 거부")
    live = b._snapshot(str(child_path))
    if (live is None or live.get("head") != after.get("head")
            or live.get("fingerprint") != after.get("fingerprint")
            or not live.get("clean")):
        raise IntegrationError("child worktree is not the exact clean "
                               "committed snapshot — 검증 실행 거부")
    return True


def child_summary(rec):
    """Truthful source-bound child projection for API/UI reads.

    Includes parent/child identity, step outcomes with persisted log names,
    verification/commit/after evidence, and fastcheck eligibility (checked,
    never executed). No secrets, no arbitrary paths.
    """
    if not isinstance(rec, dict):
        return {}
    try:
        eligible = bool(validate_child_for_fastcheck(rec))
        elig_error = ""
    except IntegrationError as exc:
        eligible, elig_error = False, str(exc)
    steps = []
    for step in rec.get("steps") or []:
        if not isinstance(step, dict):
            continue
        steps.append({"name": step.get("name") or "",
                      "argv": list(step.get("argv") or []),
                      "cwd": str(step.get("cwd") or ""),
                      "rc": step.get("rc"),
                      "outcome": step.get("outcome") or "",
                      "tail": str(step.get("tail") or ""),
                      "log": str(step.get("log") or ""),
                      "at": step.get("at") or ""})
    return {"op_id": rec.get("op_id") or "", "op": KIND,
            "status": rec.get("status") or "",
            "error": rec.get("error") or "", "note": rec.get("note") or "",
            "parent": rec.get("parent") or {},
            "result": rec.get("result") or {},
            "after": rec.get("after") or {},
            "bootstrap": rec.get("bootstrap") or {},
            "verify": rec.get("verify") or {},
            "commit": rec.get("commit") or {},
            "steps": steps, "log_files": rec.get("log_files") or {},
            "created_at": rec.get("created_at") or "",
            "updated_at": rec.get("updated_at") or "",
            "fastcheck": {"eligible": eligible, "reason": elig_error}}
