#!/bin/sh
# OpenMainty live runtime setup — run ONCE on the Mac, unsandboxed.
#
#   sh examples/runtime/setup-live.sh
#
# What it does (all local, all reversible):
#   1. Persists honestly-detected checks into the two live repo profiles.
#   2. Enables the persistent schedulers (30-minute scan interval).
#   3. Runs the first READ-ONLY scans (no quota spent, no update jobs).
#   4. Installs the maintenance service (dashboard stays a separate service).
#   5. Restarts the dashboard (port 8901 kept) and verifies the new APIs.
#
# Update jobs are NOT started here: review scan results in the command
# center first, then run `./openmainty sched run-due --repo X --executor muse`.
# Merge/release/publish/public posts always need an explicit release action.
set -u

OM="${OPENMAINTY_HOME:-$HOME/.openmainty}"
REPO_DIR="$(cd "$(dirname "$0")/../.." && pwd)"
FAIL=0

say() { printf '== %s\n' "$1"; }
ok() { printf 'ok: %s\n' "$1"; }
warn() { printf 'NEEDS-ATTENTION: %s\n' "$1"; FAIL=1; }

say "1/5 live profiles: honestly-detected checks (home: $OM)"
if python3 - "$OM" <<'EOF'
import json, sys
home = sys.argv[1]
nitro_checks = [
    {"name": "typecheck", "cmd": ["yarn", "typecheck"], "requires": []},
    {"name": "test", "cmd": ["yarn", "test"], "requires": []},
    {"name": "lint", "cmd": ["yarn", "lint"], "requires": []},
]
cal_checks = [
    {"name": "analyze", "cmd": ["flutter", "analyze"], "requires": []},
    {"name": "test", "cmd": ["flutter", "test"], "requires": []},
]
for name, checks in (("react-native-nitro-sound", nitro_checks),
                     ("flutter_calendar_carousel", cal_checks)):
    path = f"{home}/repos/{name}.json"
    try:
        with open(path) as fh:
            profile = json.load(fh)
    except (OSError, ValueError) as exc:
        print(f"profile unreadable: {path}: {exc}")
        sys.exit(1)
    profile["checks"] = checks
    with open(path, "w") as fh:
        json.dump(profile, fh, indent=2)
        fh.write("\n")
    print(f"profile updated: {name} ({len(checks)} checks)")
EOF
then ok "profiles persisted"; else warn "profile update failed"; fi

say "2/5 persistent schedulers, 30-minute interval"
if "$REPO_DIR/openmainty" sched enable --repo react-native-nitro-sound --interval 1800 \
  && "$REPO_DIR/openmainty" sched enable --repo flutter_calendar_carousel --interval 1800
then ok "schedulers enabled"; else warn "sched enable failed"; fi

say "3/5 first read-only scans (registry + issues, no quota, no jobs)"
if "$REPO_DIR/openmainty" sched scan --repo react-native-nitro-sound \
  && "$REPO_DIR/openmainty" sched scan --repo flutter_calendar_carousel
then ok "first scans recorded"; else warn "first scans failed"; fi

say "4/5 maintenance service (separate from dashboard)"
PLIST="$REPO_DIR/examples/launchd/dev.openmainty.maintenance.plist"
DEST="$HOME/Library/LaunchAgents/dev.openmainty.maintenance.plist"
if cp "$PLIST" "$DEST" 2>/dev/null; then
  UID_N=$(id -u)
  if launchctl bootstrap "gui/$UID_N" "$DEST" 2>/dev/null \
    || launchctl kickstart "gui/$UID_N/dev.openmainty.maintenance" 2>/dev/null; then
    ok "maintenance service installed/running"
  else
    warn "launchctl bootstrap failed; run: launchctl bootstrap gui/$(id -u) $DEST"
  fi
else
  warn "cannot write $DEST (sandbox?)"
fi

say "5/5 dashboard restart on port 8901 + API verification"
if launchctl kickstart -k "gui/$(id -u)/dev.openmainty.dashboard" 2>/dev/null; then
  ok "dashboard restarted"
  sleep 4
else
  warn "dashboard restart blocked (launchctl denied); new UI/APIs load after manual restart"
fi
CHECK=0
for url in "http://127.0.0.1:8901/api/overview" \
           "http://127.0.0.1:8901/api/sched?repo=react-native-nitro-sound" \
           "http://127.0.0.1:8901/api/graph?repo=react-native-nitro-sound" \
           "http://127.0.0.1:8901/api/events?limit=5"; do
  code=$(curl -m 10 -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null || echo "000")
  printf '%s -> %s\n' "$url" "$code"
  [ "$code" = "200" ] || CHECK=1
done
if [ "$CHECK" = "0" ]; then ok "dashboard serves command-center APIs on :8901"; else warn "dashboard API check failed (old code still serving?)"; fi

if [ "$FAIL" = "0" ]; then
  echo "LIVE SETUP COMPLETE. Next: review the command center, then run update jobs explicitly."
else
  echo "LIVE SETUP INCOMPLETE — see NEEDS-ATTENTION lines above."
fi
exit "$FAIL"
