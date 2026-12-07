"""Offline podsync lifecycle + API-contract tests: real Git fixtures only.

No network, yarn, pod, native, or actual home. Installed inputs are created
by the fake yarn step (never preinstalled tracked fixtures). A real quiet
Python parent+grandchild proves group cancellation/deadline behavior.
"""
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from openmainty import batches, m2, paths, runner, sched  # noqa: E402
from openmainty import native_prep as np  # noqa: E402
from openmainty.batches import IntegrationError  # noqa: E402
from openmainty.util import write_json  # noqa: E402
try:
    from tests._home import use_temp_home  # noqa: E402
except ImportError:  # discover top-level mode
    from _home import use_temp_home  # noqa: E402


def git(*args, cwd):
    proc = subprocess.run(["git", "-C", str(cwd)] + list(args),
                          capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr[-300:]}")
    return proc.stdout


LOCK_GOOD = """PODS:
  - ReactNativeDependencies (0.88.0):
    - React-Core (0.88.0)
  - React-Core-prebuilt (0.88.0)
  - hermes-engine (376.0.0):
    - SomeDep
    - NoVersionDep

DEPENDENCIES:
  - React-Core (from `../node_modules/react-native`)

SPEC CHECKSUMS:
  dummy: abc123
"""

NEW_LOCK = """PODS:
  - ReactNativeDependencies (0.88.0)
  - React-Core-prebuilt (0.88.0)
  - hermes-engine (376.0.0)

DEPENDENCIES:
  - React-Core (from `../node_modules/react-native`)
"""

GITIGNORE = "node_modules/\nPods/\ndist/\n"


def write_tree(root, lock_text=LOCK_GOOD):
    (root / "package.json").write_text(json.dumps({
        "dependencies": {"react-native": "0.88.0",
                         "react-native-nitro-modules": "0.36.5"}}),
        encoding="utf-8")
    ex = root / "example"
    ex.mkdir(parents=True, exist_ok=True)
    (ex / "package.json").write_text(json.dumps({
        "devDependencies": {"react-native": "0.88.0"},
        "dependencies": {"react-native-nitro-modules": "0.36.5"}}),
        encoding="utf-8")
    ios = ex / "ios"
    ios.mkdir(parents=True, exist_ok=True)
    (ios / "Podfile").write_text(
        "require_relative '../node_modules/react-native/scripts/"
        "react_native_pods'\n", encoding="utf-8")
    (ios / "Podfile.lock").write_text(lock_text, encoding="utf-8")
    (root / ".gitignore").write_text(GITIGNORE, encoding="utf-8")


def make_installed(root):
    """Fake yarn output: installed trees + helper (scripts enabled off)."""
    for base in (root / "node_modules", root / "example" / "node_modules"):
        for pkg, ver in (("react-native", "0.88.0"),
                         ("react-native-nitro-modules", "0.36.5")):
            d = base / pkg
            d.mkdir(parents=True, exist_ok=True)
            (d / "package.json").write_text(
                json.dumps({"name": pkg, "version": ver}), encoding="utf-8")
    helper = (root / "example" / "node_modules" / "react-native"
              / "scripts" / "react_native_pods.rb")
    helper.parent.mkdir(parents=True, exist_ok=True)
    helper.write_text("# fake helper\n", encoding="utf-8")
    return root


def write_podspec(root, version="376.0.0"):
    d = root / "example" / "ios" / "Pods" / "Local Podspecs"
    d.mkdir(parents=True, exist_ok=True)
    (d / "hermes-engine.podspec.json").write_text(
        json.dumps({"name": "hermes-engine", "version": version}),
        encoding="utf-8")


def fake_run_factory(lock_after=None, yarn_rc=0, pod_rc=0,
                      spec_ver="376.0.0", mutate=None):
    def _fake(argv, cwd, log_path, env_extra=None, cancel_event=None,
              timeout=1800):
        if cancel_event is not None and cancel_event.is_set():
            raise np._Cancelled("cancelled by operator")
        if env_extra is not None and "YARN_ENABLE_SCRIPTS" in env_extra:
            assert env_extra["YARN_ENABLE_SCRIPTS"] == "false", \
                "scripts must stay disabled"
            assert list(argv)[:3] == ["node",
                                      ".yarn/releases/yarn-4.18.0.cjs",
                                      "install"], "fixed bootstrap argv"
        Path(log_path).write_text("fake log\n", encoding="utf-8")
        if argv[0] == "node" and yarn_rc == 0:
            make_installed(Path(str(cwd)))
        if argv[0] == "pod" and pod_rc == 0:
            if lock_after is not None:
                (Path(str(cwd)) / "Podfile.lock").write_text(lock_after,
                                                             encoding="utf-8")
            write_podspec(Path(str(cwd)).parent.parent, spec_ver)
        if mutate is not None:
            mutate(argv, cwd)
        rc = pod_rc if argv[0] == "pod" else yarn_rc
        return rc, "ok" if rc == 0 else "bad", "tail"
    return _fake


class PodsyncCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        use_temp_home(self, str(self.root / "home"))
        self.origin = self.root / "origin"
        self.origin.mkdir()
        git("init", "-b", "main", cwd=self.origin)
        git("config", "user.email", "t@t", cwd=self.origin)
        git("config", "user.name", "t", cwd=self.origin)
        write_tree(self.origin)
        git("add", "-A", cwd=self.origin)
        git("commit", "-qm", "base", cwd=self.origin)
        git("checkout", "-qb", "op-branch", cwd=self.origin)
        (self.origin / "a.txt").write_text("integrated\n", encoding="utf-8")
        git("add", "-A", cwd=self.origin)
        git("commit", "-qam", "prepared", cwd=self.origin)
        git("checkout", "-q", "main", cwd=self.origin)
        self._n = 0
        self.prep_op, self.head, self.fp, self.wt = self.make_parent("p1")

    def make_parent(self, suffix, joint=False, runs=None):
        self._n += 1
        wt = paths.home() / "reviews" / f"prep-wt-{suffix}-{self._n}"
        wt.parent.mkdir(parents=True, exist_ok=True)
        git("worktree", "add", "-b", f"op-wt-{suffix}", str(wt),
            git("rev-parse", "HEAD", cwd=self.origin).strip(),
            cwd=self.origin)
        # A real tracked fixture file the child inherits (renamable).
        (wt / "tracked.txt").write_text("tracked\n", encoding="utf-8")
        git("add", "-A", cwd=wt)
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm",
            "tracked", cwd=wt)
        snap = runner.source_snapshot(wt)
        op = f"prep-run-{suffix}"
        rec = {"schema": 1, "op": "prepare", "op_id": op,
               "repo": "fakerepo", "run_id": f"run-{suffix}",
               "batch_id": "nitro-next-eslint-pair-20261019",
               "result": {"path": str(wt), "branch": f"op-wt-{suffix}",
                          "head": snap["head"],
                          "fingerprint": snap["fingerprint"]},
               "status": "done", "created_at": "t", "updated_at": "t"}
        if joint:
            rec.update({"op": "reresolve", "kind": "joint", "op_id": op,
                        "derived_from": f"prep-run-{suffix}-base",
                        "runs": runs or [f"run-{suffix}"]})
            write_json(batches.op_file(f"prep-run-{suffix}-base"), {
                "op": "prepare", "op_id": f"prep-run-{suffix}-base",
                "repo": "fakerepo", "run_id": f"run-{suffix}",
                "result": rec["result"], "status": "done"})
        write_json(batches.op_file(op), rec)
        bid = m2.batch_id_for_op(op)
        write_json(batches.batch_file(bid), {
            "batch_id": bid, "repo": "fakerepo",
            "origin_m2": rec.get("derived_from", op)})
        return op, snap["head"], snap["fingerprint"], wt

    def test_digest_stable_and_distinct(self):
        a = np.child_digest("b", "h" * 40, "f" * 64)
        self.assertEqual(a, np.child_digest("b", "h" * 40, "f" * 64))
        self.assertNotEqual(a, np.child_digest("b", "h" * 39 + "0", "f" * 64))

    def test_admission_rejects_arbitrary_ops(self):
        write_json(batches.op_file("rollup-x"), {
            "op": "rollup", "status": "done", "repo": "fakerepo",
            "result": {}})
        with self.assertRaises(IntegrationError):
            np.request_podsync("rollup-x", "h", "f")
        blocked = dict(json.loads(batches.op_file(self.prep_op).read_text()))
        blocked["status"] = "blocked"
        blocked["op_id"] = "prep-blocked"
        write_json(batches.op_file("prep-blocked"), blocked)
        bid = m2.batch_id_for_op("prep-blocked")
        write_json(batches.batch_file(bid), {
            "batch_id": bid, "repo": "fakerepo",
            "origin_m2": "prep-blocked"})
        with self.assertRaises(IntegrationError):
            np.request_podsync("prep-blocked", "h", "f")

    def test_admission_accepts_joint_reresolve(self):
        op, head, fp, _wt = self.make_parent("j1", joint=True,
                                             runs=["run-j1", "run-j2"])
        child, cid, created = np.request_podsync(op, head, fp)
        self.assertTrue(created)
        self.assertEqual(child["parent"]["runs"], ["run-j1", "run-j2"])
        self.assertEqual(child["parent"]["recorded_batch_id"],
                         "nitro-next-eslint-pair-20261019")

    def test_stale_expect_and_missing_expect(self):
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, "0" * 40, self.fp)
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, "", "")

    def test_unregistered_and_mismatched_batch(self):
        (batches.batch_file(m2.batch_id_for_op(self.prep_op))).unlink()
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        bid = m2.batch_id_for_op(self.prep_op)
        write_json(batches.batch_file(bid), {
            "batch_id": bid, "repo": "otherrepo",
            "origin_m2": self.prep_op})
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        write_json(batches.batch_file(bid), {
            "batch_id": "wrong-id", "repo": "fakerepo",
            "origin_m2": self.prep_op})
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)

    def test_parent_outside_reviews_or_root_refused(self):
        other = self.root / "elsewhere"
        other.mkdir()
        git("init", "-b", "main", cwd=other)
        git("config", "user.email", "t@t", cwd=other)
        git("config", "user.name", "t", cwd=other)
        (other / "x").write_text("x\n", encoding="utf-8")
        git("add", "-A", cwd=other)
        git("commit", "-qm", "x", cwd=other)
        snap = runner.source_snapshot(other)
        for pid in ("prep-out", "prep-out2"):
            write_json(batches.op_file(pid), {
                "op": "prepare", "op_id": pid, "repo": "fakerepo",
                "run_id": "run-o", "batch_id": "b",
                "result": {"path": str(other), "branch": "main",
                           "head": snap["head"],
                           "fingerprint": snap["fingerprint"]},
                "status": "done"})
            bid = m2.batch_id_for_op(pid)
            write_json(batches.batch_file(bid), {
                "batch_id": bid, "repo": "fakerepo", "origin_m2": pid})
            with self.assertRaises(IntegrationError):
                np.request_podsync(pid, snap["head"], snap["fingerprint"])

    def test_request_ok_and_parent_bytes_untouched(self):
        before = batches.op_file(self.prep_op).read_bytes()
        child, cid, created = np.request_podsync(
            self.prep_op, self.head, self.fp)
        self.assertTrue(created and cid.startswith("podsync-"))
        self.assertEqual(child["status"], "reserved")
        self.assertEqual(child["result"]["head"], self.head)
        out = git("branch", "--show-current",
                  cwd=Path(child["result"]["path"])).strip()
        self.assertEqual(out, child["result"]["branch"])
        self.assertEqual(batches.op_file(self.prep_op).read_bytes(), before)

    def test_duplicate_returns_pointer_no_second_create(self):
        child, cid, created = np.request_podsync(
            self.prep_op, self.head, self.fp)
        self.assertTrue(created)
        before = batches.op_file(cid).read_bytes()
        child2, cid2, created2 = np.request_podsync(
            self.prep_op, self.head, self.fp)
        self.assertFalse(created2)
        self.assertEqual(cid2, cid)
        self.assertEqual(batches.op_file(cid).read_bytes(), before)

    def test_corrupt_wrongkind_unknownstatus_refuse_bytes_kept(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        opf = batches.op_file(cid)
        good = opf.read_bytes()
        opf.write_bytes(b"{not json")
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        self.assertEqual(opf.read_bytes(), b"{not json")
        opf.write_bytes(b'{"op": "prepare", "status": "done"}')
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        bad = dict(json.loads(good))
        bad["status"] = "weird"
        opf.write_text(json.dumps(bad), encoding="utf-8")
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        opf.write_bytes(good)

    def test_same_cid_different_key_and_tampered_id_refuse(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        opf = batches.op_file(cid)
        good = opf.read_bytes()
        tampered = dict(json.loads(good))
        tampered["parent"]["head"] = "0" * 40
        opf.write_text(json.dumps(tampered), encoding="utf-8")
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)
        self.assertEqual(json.loads(opf.read_text())["parent"]["head"],
                         "0" * 40)
        opf.write_bytes(good)
        other = dict(json.loads(good))
        other["op_id"] = "podsync-deadbeef1234"
        write_json(batches.op_file("podsync-deadbeef1234"), other)
        with self.assertRaises(IntegrationError):
            np.request_podsync(self.prep_op, self.head, self.fp)

    def test_crash_reserved_returns_pointer_without_completing(self):
        child, cid, created = np.request_podsync(
            self.prep_op, self.head, self.fp)
        self.assertTrue(created)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["result"] = {"path": rec["result"]["path"],
                         "branch": rec["result"]["branch"],
                         "head": "", "fingerprint": ""}
        rec["status"] = "reserved"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        before = batches.op_file(cid).read_bytes()
        child2, cid2, created2 = np.request_podsync(
            self.prep_op, self.head, self.fp)
        self.assertFalse(created2)
        self.assertEqual(cid2, cid)
        self.assertEqual(batches.op_file(cid).read_bytes(), before)

    def test_orphan_rules(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": True, "owner": "owner-A",
                                             "pid": 1}):
            out = np.status_podsync(cid)
            self.assertEqual(out["status"], "running")
        # Live other owner: never mark a live execution.
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": True, "owner": "owner-B",
                                             "pid": 2}):
            out = np.status_podsync(cid)
            self.assertEqual(out["status"], "running")
        # Malformed status (live not a bool) is unknown.
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": "yes", "owner": ""}):
            out = np.status_podsync(cid)
            self.assertEqual(out["status"], "running")
        # Read error is unknown.
        with mock.patch.object(sched, "global_lock_status",
                               side_effect=OSError("lock gone")):
            out = np.status_podsync(cid)
            self.assertEqual(out["status"], "running")

    def test_orphan_free_lease_with_proof(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": False, "owner": ""}):
            with mock.patch.object(sched, "acquire_worker_lease",
                                   side_effect=lambda owner: owner) as acq, \
                 mock.patch.object(sched, "release_worker_lease") as rel:
                out = np.status_podsync(cid)
                self.assertEqual(out["status"], "orphaned")
                acq.assert_called_once()
                rel.assert_called_once()
                saved = json.loads(batches.op_file(cid).read_text())
                self.assertEqual(saved["status"], "orphaned")
        # Busy probe proves nothing.
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": False, "owner": ""}):
            with mock.patch.object(sched, "acquire_worker_lease",
                                   return_value=None):
                out = np.status_podsync(cid)
                self.assertEqual(out["status"], "running")

    def test_orphan_self_held_lease_never_proves_free(self):
        # Real isolated lease nesting: this thread holds the worker lease,
        # so status must return unchanged and the nesting level must be
        # byte-identical afterwards (no leaked acquisition).
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        token = sched.acquire_worker_lease("test-self-owner")
        self.assertTrue(token)
        self.assertTrue(sched.worker_lease_held())
        try:
            with mock.patch.object(sched, "global_lock_status",
                                   return_value={"live": False,
                                                 "owner": ""}):
                out = np.status_podsync(cid)
                self.assertEqual(out["status"], "running")
            self.assertTrue(sched.worker_lease_held())
        finally:
            sched.release_worker_lease(token)
        self.assertFalse(sched.worker_lease_held())

    def test_orphan_write_failure_returns_saved_state(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        saved = batches.op_file(cid).read_bytes()
        with mock.patch.object(sched, "global_lock_status",
                               return_value={"live": False, "owner": ""}):
            with mock.patch.object(sched, "acquire_worker_lease",
                                   side_effect=lambda owner: owner):
                with mock.patch.object(sched, "release_worker_lease"):
                    with mock.patch.object(np, "write_json",
                                           side_effect=OSError("disk full")):
                        out = np.status_podsync(cid)
                        self.assertEqual(out["status"], "running")
        self.assertEqual(batches.op_file(cid).read_bytes(), saved)

    def test_status_busy_lock_returns_unchanged(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "running"
        rec["lease_owner"] = "owner-A"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with mock.patch.object(m2, "op_locked",
                               side_effect=m2.OpBusy("podsync-x")):
            with mock.patch.object(sched, "global_lock_status",
                                   return_value={"live": False, "owner": ""}):
                with mock.patch.object(sched, "acquire_worker_lease",
                                       side_effect=lambda owner: owner):
                    with mock.patch.object(sched,
                                           "release_worker_lease") as rel:
                        out = np.status_podsync(cid)
                        self.assertEqual(out["status"], "running")
                        rel.assert_called()

    def test_reconcile_needs_proof_and_copies(self):
        rec = {"op": "podsync", "op_id": "podsync-x", "status": "running",
               "lease_owner": "owner-A"}
        out = np.reconcile_orphan(dict(rec))
        self.assertEqual(out["status"], "running")
        src = dict(rec)
        out = np.reconcile_orphan(src, _lease_proof=True)
        self.assertEqual(out["status"], "orphaned")
        self.assertEqual(src["status"], "running")

    def test_lexical_symlinks_refused(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        cpath = Path(child["result"]["path"])
        real = cpath / "real.txt"
        real.write_text("x\n", encoding="utf-8")
        (cpath / "link-inside").symlink_to(real)
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, "link-inside")
        (cpath / "link-out").symlink_to("/etc/hostname")
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, "link-out")
        (cpath / "broken").symlink_to(cpath / "nope")
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, "broken")
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, "missing.txt")
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, ".")
        with self.assertRaises(IntegrationError):
            np._must_inside(cpath, "../x")

    def test_bootstrap_inputs(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        cpath = Path(child["result"]["path"])
        ok, info, err = np.verify_bootstrap(cpath)
        self.assertFalse(ok)  # nothing installed yet: not proven
        make_installed(cpath)
        ok, info, err = np.verify_bootstrap(cpath)
        self.assertTrue(ok, err)
        (cpath / "example/node_modules/react-native/package.json").write_text(
            json.dumps({"name": "react-native", "version": "0.86.2"}),
            encoding="utf-8")
        ok, info, err = np.verify_bootstrap(cpath)
        self.assertFalse(ok)
        self.assertIn("0.86.2", err)

    def test_lock_grammar(self):
        pins, err = np._lock_section_pins(LOCK_GOOD)
        self.assertIsNotNone(pins, err)
        self.assertEqual(pins["React-Core-prebuilt"], "0.88.0")
        self.assertEqual(pins["hermes-engine"], "376.0.0")
        bad, err = np._lock_section_pins("DEPENDENCIES:\n  - x\n")
        self.assertIsNone(bad)
        dup = LOCK_GOOD + "PODS:\n  - foo (1.0)\n"
        bad, err = np._lock_section_pins(dup)
        self.assertIsNone(bad)
        self.assertIn("duplicate PODS", err)
        dup2 = LOCK_GOOD.replace("  - hermes-engine (376.0.0):",
                                 "  - hermes-engine (376.0.0):\n"
                                 "  - hermes-engine (999):")
        bad, err = np._lock_section_pins(dup2)
        self.assertIsNone(bad)
        self.assertIn("uplicate", err)
        malformed = LOCK_GOOD.replace("  - React-Core-prebuilt (0.88.0)",
                                      "  - React-Core-prebuilt nope")
        bad, err = np._lock_section_pins(malformed)
        self.assertIsNone(bad)

class ExecuteCase(PodsyncCase):
    def test_execute_success_commits_only_lock(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        self.assertEqual(rec["status"], "done")
        self.assertTrue(rec["commit"]["committed"])
        self.assertTrue(rec["log_files"].get("yarn", "").endswith(
            f"{cid}.podsync.yarn.log.txt"))
        self.assertTrue(rec["log_files"].get("pod", "").endswith(
            f"{cid}.podsync.pod.log.txt"))
        cpath = Path(child["result"]["path"])
        shown = git("show", "--pretty=format:", "--name-only", "-z", "HEAD",
                    cwd=cpath).split("\0")
        self.assertEqual([s for s in shown if s],
                         ["example/ios/Podfile.lock"])
        self.assertEqual(
            json.loads(batches.op_file(self.prep_op).read_text())["status"],
            "done")

    def test_execute_noop_when_already_synced(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        out = np.execute_podsync(cid, _run=fake_run_factory(None))
        self.assertEqual(out["status"], "done")
        self.assertIn("noop", out.get("note", ""))
        self.assertFalse(out["commit"]["committed"])

    def test_execute_yarn_failure_retained(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = np.execute_podsync(cid, _run=fake_run_factory(yarn_rc=3))
        self.assertEqual(rec["status"], "failed")
        self.assertIn("yarn", rec["error"])

    def test_execute_pod_failure_and_bad_lock_retained(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = np.execute_podsync(cid, _run=fake_run_factory(pod_rc=2))
        self.assertEqual(rec["status"], "failed")
        op2, _h2, _f2, _w2 = self.make_parent("p9")
        child2, cid2, _ = np.request_podsync(
            op2, _h2, _f2)
        rec3 = np.execute_podsync(
            cid2, _run=fake_run_factory("PODS:\n  - nope\n"))
        self.assertEqual(rec3["status"], "failed")
        self.assertIn("verification failed", rec3["error"])

    def test_execute_unexpected_change_blocked_and_retained(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        cpath = Path(child["result"]["path"])

        invoked = []

        def _sneaky(argv, cwd, log_path, env_extra=None, cancel_event=None,
                    timeout=1800):
            if argv[0] == "node":
                make_installed(Path(str(cwd)))
                # Real tracked mutation: bump the example manifest.
                mf = Path(str(cwd)) / "example" / "package.json"
                data = json.loads(mf.read_text())
                data["devDependencies"]["react-native"] = "9.9.9"
                mf.write_text(json.dumps(data), encoding="utf-8")
            else:
                invoked.append(list(argv))
            Path(log_path).write_text("sneak log\n", encoding="utf-8")
            return 0, "ok", "tail"
        rec = np.execute_podsync(cid, _run=_sneaky)
        self.assertEqual(rec["status"], "failed")
        self.assertIn("unexpected", rec["error"])
        # Pod was never invoked after the bootstrap mutation; the
        # unexpected manifest is retained, nothing committed.
        self.assertEqual(invoked, [])
        self.assertNotIn("podsync", git("log", "--oneline", cwd=cpath))
        self.assertTrue((cpath / "package.json").is_file())

    def test_execute_rename_to_lock_refused_both_ends(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        cpath = Path(child["result"]["path"])
        # Reach inventory with valid inputs: pre-create the podspec.
        write_podspec(cpath)

        def _renamer(argv, cwd, log_path, env_extra=None, cancel_event=None,
                     timeout=1800):
            if argv[0] == "node":
                make_installed(Path(str(cwd)))
            else:
                (Path(str(cwd)) / "Podfile.lock").write_text(
                    NEW_LOCK, encoding="utf-8")
                subprocess.run(
                    ["git", "-C", str(cwd), "mv", "tracked.txt",
                     "renamed.txt"],
                    check=True, capture_output=True, timeout=60)
            Path(log_path).write_text("rename log\n", encoding="utf-8")
            return 0, "ok", "tail"
        rec = np.execute_podsync(cid, _run=_renamer)
        self.assertEqual(rec["status"], "failed")
        blob = json.dumps(rec.get("commit", {})) + rec.get("error", "")
        self.assertIn("renamed", blob)
        self.assertIn("tracked.txt", blob)
        self.assertTrue((cpath / "renamed.txt").is_file())
        # Nothing was committed.
        log = git("log", "--oneline", cwd=cpath)
        self.assertNotIn("podsync", log)

    def test_execute_cancel_before_commit_no_commit(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        ev = threading.Event()
        ev.set()
        rec = np.execute_podsync(cid, cancel_event=ev,
                                 _run=fake_run_factory(NEW_LOCK))
        self.assertEqual(rec["status"], "cancelled")
        cpath = Path(child["result"]["path"])
        log = git("log", "--oneline", cwd=cpath)
        self.assertNotIn("podsync", log)

    def test_execute_parent_drift_fails_retained(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        (self.wt / "drift.txt").write_text("drift\n", encoding="utf-8")
        git("add", "-A", cwd=self.wt)
        git("-c", "user.email=t@t", "-c", "user.name=t", "commit", "-qm",
            "drift", cwd=self.wt)
        rec = np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        self.assertEqual(rec["status"], "failed")
        self.assertIn("moved", rec["error"])

    def test_execute_parent_commit_midrun_refuses_commit(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)

        def _drift_parent(argv, cwd, log_path, env_extra=None,
                          cancel_event=None, timeout=1800):
            if argv[0] == "node":
                make_installed(Path(str(cwd)))
            else:
                (Path(str(cwd)) / "Podfile.lock").write_text(
                    NEW_LOCK, encoding="utf-8")
                (self.wt / "mid.txt").write_text("mid\n", encoding="utf-8")
                git("add", "-A", cwd=self.wt)
                git("-c", "user.email=t@t", "-c", "user.name=t", "commit",
                    "-qm", "mid", cwd=self.wt)
            Path(log_path).write_text("x\n", encoding="utf-8")
            return 0, "ok", "tail"
        rec = np.execute_podsync(cid, _run=_drift_parent)
        self.assertEqual(rec["status"], "failed")
        self.assertIn("parent", rec["error"])

    def test_execute_refuses_terminal_and_running(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "done"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with self.assertRaises(IntegrationError):
            np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        rec["status"] = "running"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        with self.assertRaises(IntegrationError):
            np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))


class RunnerCase(PodsyncCase):
    PARENT_SCRIPT = (
        "import os, signal, subprocess, sys, time\n"
        "g = subprocess.Popen([sys.executable, '-c',\n"
        "  'import signal, time\\n'\n"
        "  'signal.signal(signal.SIGTERM, signal.SIG_IGN)\\n'\n"
        "  'time.sleep(120)'], start_new_session=False)\n"
        "print('grandchild', g.pid, flush=True)\n"
        "time.sleep(120)\n")

    def _write_parent(self, name):
        p = self.root / name
        p.write_text(self.PARENT_SCRIPT, encoding="utf-8")
        return p

    def _grandchild_pid(self, log):
        for line in Path(log).read_text().splitlines():
            if line.startswith("grandchild "):
                return int(line.split()[1])
        return None

    def _alive(self, pid):
        try:
            os.kill(pid, 0)
            return True
        except (OSError, ProcessLookupError):
            return False

    def _cleanup_only_mine(self, pids):
        for pid in pids:
            if pid and self._alive(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except (OSError, ProcessLookupError):
                    pass

    def test_timeout_kills_term_ignoring_grandchild(self):
        script = self._write_parent("quiet_parent.py")
        log = self.root / "t.log"
        outcome = elapsed = None
        try:
            start = time.monotonic()
            rc, outcome, tail = np._run_step(
                [sys.executable, str(script)], str(self.root), log,
                timeout=4)
            elapsed = time.monotonic() - start
        finally:
            # Recover THIS test's grandchild from its own log even when
            # the runner or an assertion above throws; only an alive
            # listed PID is ever signalled.
            gpid = None
            try:
                gpid = self._grandchild_pid(log)
            except (OSError, ValueError):
                gpid = None
            self._cleanup_only_mine([gpid])
        self.assertEqual(outcome, "timeout")
        self.assertLess(elapsed, 60)
        gpid = self._grandchild_pid(log)
        self.assertIsNotNone(gpid)
        self.assertFalse(self._alive(gpid))
        body = Path(log).read_text()
        self.assertIn("grandchild", body)
        self.assertIn("deadline exceeded", body)

    def test_cancel_kills_group_mid_run(self):
        script = self._write_parent("quiet_parent2.py")
        log = self.root / "c.log"
        ev = threading.Event()
        outcome = None
        th = threading.Thread(
            target=lambda: (time.sleep(1.0), ev.set()), daemon=True)
        try:
            th.start()
            rc, outcome, tail = np._run_step(
                [sys.executable, str(script)], str(self.root), log,
                cancel_event=ev, timeout=120)
            th.join(timeout=10)
        finally:
            # Recover THIS test's grandchild from its own log even when
            # the runner or an assertion above throws; only an alive
            # listed PID is ever signalled.
            gpid = None
            try:
                gpid = self._grandchild_pid(log)
            except (OSError, ValueError):
                gpid = None
            self._cleanup_only_mine([gpid])
            ev.set()
        self.assertEqual(outcome, "cancelled")
        gpid = self._grandchild_pid(log)
        self.assertIsNotNone(gpid)
        self.assertFalse(self._alive(gpid))
        self.assertIn("cancelled by operator", Path(log).read_text())


class BindingCase(PodsyncCase):
    def test_fastcheck_validator_and_binding(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        self.assertTrue(np.validate_child_for_fastcheck(rec))
        bad = dict(rec)
        bad["status"] = "failed"
        with self.assertRaises(IntegrationError):
            np.validate_child_for_fastcheck(bad)
        bad2 = dict(rec)
        bad2["after"] = {"head": "0" * 40, "fingerprint": "f" * 64,
                         "clean": True}
        with self.assertRaises(IntegrationError):
            np.validate_child_for_fastcheck(bad2)
        (Path(child["result"]["path"]) / "dirty.txt").write_text(
            "x\n", encoding="utf-8")
        with self.assertRaises(IntegrationError):
            np.validate_child_for_fastcheck(
                json.loads(batches.op_file(cid).read_text()))
        (Path(child["result"]["path"]) / "dirty.txt").unlink()

    def test_run_fastcheck_for_op_refuses_non_done_child(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        with self.assertRaises(IntegrationError):
            batches.run_fastcheck_for_op(cid, origin="ui")

    def test_discovery_ignores_podsync_children(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "blocked"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        latest = batches.latest_integration_op("run-p1")
        self.assertIsNotNone(latest)
        self.assertEqual(latest.get("op"), "prepare")
        marked = batches.mark_train_superseded(["run-p1"], "family-x", "")
        self.assertNotIn(cid, marked)
        after = json.loads(batches.op_file(cid).read_text())
        self.assertNotIn("superseded_by", after)

    def test_child_summary_shape(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        s = np.child_summary(rec)
        self.assertEqual(s["op_id"], cid)
        self.assertIn("fastcheck", s)
        self.assertFalse(s["fastcheck"]["eligible"])
        self.assertIn("steps", s)
        self.assertIn("log_files", s)


class ServeContractCase(PodsyncCase):
    def setUp(self):
        super().setUp()
        import openmainty.serve as serve  # noqa: E402
        self.serve = serve
        self._patcher = mock.patch.object(serve, "_require_gate",
                                          lambda: None)
        self._patcher.start()
        self.addCleanup(self._patcher.stop)

    def tearDown(self):
        for job in list(self.serve._JOBS.values()):
            if job.get("status") == "running":
                with self.serve._JOBS_LOCK:
                    job["status"] = "done"
                    job["rc"] = 1
                    job["note"] = "test cleanup"

    def _lease_free(self):
        st = sched.global_lock_status()
        return not (isinstance(st, dict) and st.get("live"))

    def test_confirm_required_before_resources(self):
        before = list(batches.integration_ops_dir().glob("podsync-*.json"))
        with self.assertRaises(self.serve.ApiError) as ctx:
            self.serve.api_native_prep_podsync({"parent_op": self.prep_op,
                                                "expect_head": self.head,
                                                "expect_fingerprint":
                                                self.fp})
        self.assertEqual(ctx.exception.status, 400)
        after = list(batches.integration_ops_dir().glob("podsync-*.json"))
        self.assertEqual(len(after), len(before))
        self.assertTrue(self._lease_free())

    def test_duplicate_returns_pointer_no_job_no_rewrite(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        rec = json.loads(batches.op_file(cid).read_text())
        rec["status"] = "failed"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        before_bytes = batches.op_file(cid).read_bytes()
        jobs_before = set(self.serve._JOBS.keys())
        out = self.serve.api_native_prep_podsync(
            {"parent_op": self.prep_op, "expect_head": self.head,
             "expect_fingerprint": self.fp, "confirm": True})
        self.assertFalse(out["created"])
        self.assertFalse(out["started"])
        self.assertEqual(batches.op_file(cid).read_bytes(), before_bytes)
        self.assertEqual(set(self.serve._JOBS.keys()), jobs_before)
        self.assertTrue(self._lease_free())

    def test_no_slot_marks_not_executed_and_releases(self):
        op2, h2, f2, _w2 = self.make_parent("slot")
        probe = self.serve._job_new("probe", "x")
        self.assertIsNotNone(probe)
        try:
            with self.assertRaises(self.serve.ApiError) as ctx:
                self.serve.api_native_prep_podsync(
                    {"parent_op": op2, "expect_head": h2,
                     "expect_fingerprint": f2, "confirm": True})
            self.assertEqual(ctx.exception.status, 409)
            cid = np.child_op_id(
                m2.batch_id_for_op(op2), h2, f2)
            rec = json.loads(batches.op_file(cid).read_text())
            self.assertEqual(rec["status"], "reserved")
            self.assertTrue(rec.get("not_executed"))
        finally:
            with self.serve._JOBS_LOCK:
                probe["status"] = "done"
                probe["rc"] = 1
        self.assertTrue(self._lease_free())

    def test_job_start_error_releases_lease(self):
        op2, h2, f2, _w2 = self.make_parent("boom")
        with mock.patch.object(self.serve, "_job_run",
                               side_effect=RuntimeError("thread gone")):
            with self.assertRaises(RuntimeError):
                self.serve.api_native_prep_podsync(
                    {"parent_op": op2, "expect_head": h2,
                     "expect_fingerprint": f2, "confirm": True})
        self.assertTrue(self._lease_free())

    def test_job_new_raises_releases_lease_no_job(self):
        op2, h2, f2, _w2 = self.make_parent("nojobs")
        with mock.patch.object(self.serve, "_job_new",
                               side_effect=RuntimeError("no slot")):
            with self.assertRaises(RuntimeError):
                self.serve.api_native_prep_podsync(
                    {"parent_op": op2, "expect_head": h2,
                     "expect_fingerprint": f2, "confirm": True})
        self.assertTrue(self._lease_free())
        running = [j for j in self.serve._JOBS.values()
                   if j.get("status") == "running"]
        self.assertEqual(running, [])

    def test_job_run_startup_marks_job_failed_with_end(self):
        op2, h2, f2, _w2 = self.make_parent("boom2")
        seen = {}
        real_new = self.serve._job_new

        def _spy_new(kind, label):
            job = real_new(kind, label)
            seen["job"] = job
            return job

        with mock.patch.object(self.serve, "_job_new", _spy_new):
            with mock.patch.object(self.serve, "_job_run",
                                   side_effect=RuntimeError("gone")):
                with self.assertRaises(RuntimeError):
                    self.serve.api_native_prep_podsync(
                        {"parent_op": op2, "expect_head": h2,
                         "expect_fingerprint": f2, "confirm": True})
        job = seen.get("job", {})
        self.assertEqual(job.get("status"), "done")
        self.assertEqual(job.get("rc"), 1)
        self.assertIn("ended_at", job)
        self.assertTrue(self._lease_free())
        running = [j for j in self.serve._JOBS.values()
                   if j.get("status") == "running"]
        self.assertEqual(running, [])

    def test_fastcheck_no_slot_never_calls_executor(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        probe = self.serve._job_new("probe", "x")
        self.assertIsNotNone(probe)
        try:
            with mock.patch.object(
                    batches, "run_fastcheck_for_op",
                    side_effect=AssertionError("executor called")):
                with self.assertRaises(self.serve.ApiError) as ctx:
                    self.serve.api_native_prep_fastcheck(
                        {"op": cid, "confirm": True})
                self.assertEqual(ctx.exception.status, 409)
        finally:
            with self.serve._JOBS_LOCK:
                probe["status"] = "done"
                probe["rc"] = 1
        self.assertTrue(self._lease_free())

    def test_fastcheck_validation_failure_no_job(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        jobs_before = set(self.serve._JOBS.keys())
        with self.assertRaises(self.serve.ApiError):
            self.serve.api_native_prep_fastcheck(
                {"op": cid, "confirm": True})
        self.assertEqual(set(self.serve._JOBS.keys()), jobs_before)
        self.assertTrue(self._lease_free())

    def test_status_and_log_reads(self):
        child, cid, _ = np.request_podsync(self.prep_op, self.head, self.fp)
        np.execute_podsync(cid, _run=fake_run_factory(NEW_LOCK))
        out = self.serve.api_native_prep_status({"op": cid})
        self.assertEqual(out["child"]["status"], "done")
        self.assertIn("fastcheck", out["child"])
        dest = self.serve.api_native_prep_log_file(cid, "yarn")
        self.assertIsNotNone(dest)
        self.assertIn("fake log", dest.read_text())
        self.assertIsNone(self.serve.api_native_prep_log_file(cid, "nope"))
        self.assertIsNone(self.serve.api_native_prep_log_file("podsync-" +
                                                              "0" * 12,
                                                              "yarn"))
        rec = json.loads(batches.op_file(cid).read_text())
        rec["log_files"]["yarn"] = "../../evil.txt"
        batches.op_file(cid).write_text(json.dumps(rec), encoding="utf-8")
        self.assertIsNone(self.serve.api_native_prep_log_file(cid, "yarn"))


if __name__ == "__main__":
    unittest.main()
