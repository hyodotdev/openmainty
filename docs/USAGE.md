# USAGE — worked examples

## 1. Register the OpenIAP repo (portable profile + PC-local checkout)

```sh
openmainty repo add --profile examples/repos/openiap.json
openmainty repo link --name openiap --checkout ~/Github/hyodotdev/openiap
openmainty repo show --name openiap --export   # copy this JSON to another PC
```

Profile = GitHub id, base branch, knowledge pointers, check/E2E commands,
release/announce procedure. Checkout paths and capabilities stay in
`pc.json` on each PC — never in the profile.

## 2. Analyze a real issue in an isolated worktree (no checkout writes)

```sh
gh issue view 487 --json body --jq .body > /tmp/issue-487.md
openmainty run --repo openiap --issue 487 --title "..." \
  --body-file /tmp/issue-487.md --only triage,analyze
openmainty status --run <run-id>
```

Observed: run `run-39b70a92` on OpenIAP `a3ad196b` — triage + analyze done
via two subscription worker sessions; checkout `git status` clean; work in
`<home>/runs/<id>/work` (detached worktree).

## 3. Full local flow on a scratch bug (subscription, end to end)

```sh
openmainty run --repo calcbug --issue 1 --title "add() subtracts" \
  --body "add(2, 3) returns -1, expected 5."
```

Observed: run `run-135e1caa` — all 8 steps done; `calc.py` fixed
(`-` → `+`); reviewer found VALID findings and they were applied;
`python3 test_calc.py` passed; PR/release/Medium/Discord/Slack drafts
written as files; nothing posted, no PR created.

## 4. Interruption, resume, duplicates

- Quota hit → step stays pending, `waitReason=subscription-quota` saved;
  `resume --run` continues without repeating completed steps.
- Second `run` for the same repo+issue while one is active is refused
  (local lock; `--allow-duplicate` overrides).
- Code changed after a verification → that verification is invalidated
  and re-runs on resume (never reuses stale results).

## 5. External actions

```sh
openmainty external --run <run-id> --dry-run
```

Always preview first. v1 never posts/merges/deploys/sends: even an approved
call only prepares payloads. Sending channel messages or deploys requires
a future explicit policy + implementation (see COORDINATOR_NEXT.md).

## 6. Continuous care (drift + issues, daily)

```sh
openmainty watch --repo locanara --start-run   # drift runs + new/resumed issue runs
```

Per-issue rule: no local run → start; failed/blocked run → resume it;
active, quota-waiting, or completed run → skip (never duplicate).
No schedule is installed by default; to run daily, install it explicitly:

```sh
for R in nitro-sound calendar openmainty; do openmainty watch --repo $R --start-run; done
```

Progress lands in `~/.openmainty/watch.log`; the dashboard shows it live.
Quota hits pause a run (`waitReason`) for a human `resume`; sleep suspends
the schedule (cron cannot wake a sleeping Mac).

## 7. Talk inside openmainty (chat sessions, subscriber-only)

```sh
openmainty chat start --repo calendar --issue 431   # REPL; /quit ends, transcript saved
openmainty chat send --session <id> --message "..." # continue later (quota-safe)
openmainty chat list                                # saved sessions
openmainty chat export --session <id> --out /tmp/c.md
openmainty run --repo calendar --issue 431 --title "..." --body-file /tmp/c.md
openmainty chat delete --session <id>   # remove a saved session
```

Every turn runs through the subscription worker in an isolated worktree,
and the transcript lands in `~/.openmainty/sessions/<id>/` (also visible
on the dashboard). `export` + `run --body-file` is the handoff: talk first,
then let the fix loop act on the conversation. `chat` refuses API-key
billing (`META_API_KEY` set) and has no `--executor` bypass.

Honest seam: each turn is a fresh `muse exec` worker given the transcript
tail as context — not one continuous interactive session. Continuity comes
from the saved transcript, not from shared process state.

## 8. Dashboard console (conversations + jobs, loopback only)

```sh
openmainty serve --port 8901   # this shell; Ctrl-C stops it
openmainty app install         # login-persistent instead (macOS launchd)
```

Open `http://127.0.0.1:8901/`: chat first, like a maintainer's console —
replies stream live; recent sessions and repos live in the sidebar, run
history under "실행 기록". First run shows onboarding: add a repo from a
local folder or clone `owner/repo` into the workspace root (`~/openmainty`
by default). Settings change the workspace root and the worker model
(dashboard chat and jobs use it; CLI keeps its own `--model` flags). Repo view checks drift/issues and
starts maintenance or single-issue runs; chat view can launch a run for
its linked issue. One background job runs at a time; running jobs can be
cancelled (the run stays resumable from its history). Chat and jobs
enforce the subscriber gate (403 otherwise). The server binds 127.0.0.1
only — never expose it beyond loopback: its POST endpoints spend quota.
