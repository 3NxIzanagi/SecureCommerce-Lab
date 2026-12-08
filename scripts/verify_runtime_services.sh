#!/usr/bin/env bash

set -euo pipefail

cd "$HOME/SecureCommerce-Lab"

echo "===== SCL RUNTIME VERIFICATION ====="
date --iso-8601=seconds

sudo -v

# Guest network containment.
active_interfaces=$(
    ip -o link show up |
        awk -F': ' '$2 != "lo" {print $2}'
)

test -z "$active_interfaces"
test -z "$(ip route show)"
test -z "$(ip -6 route show)"

echo "[PASS] Guest network containment"

# Require both services to be stopped initially.
for variant in vulnerable secured; do
    state=$(systemctl show \
        "scl-$variant.service" \
        -p ActiveState --value)

    test "$state" = "inactive"
done

listeners() {
    ss -H -ltn \
        '( sport = :5000 or sport = :5001 )'
}

test -z "$(listeners)"

echo "[PASS] Initial service state"

cleanup() {
    sudo systemctl stop \
        scl-vulnerable.service \
        scl-secured.service
}

trap cleanup EXIT

for variant in secured vulnerable; do
    case "$variant" in
        secured)
            uid=994
            gid=981
            other=vulnerable
            ;;
        vulnerable)
            uid=995
            gid=982
            other=secured
            ;;
    esac

    unit="scl-$variant.service"

    echo
    echo "===== $variant ====="

    sudo systemctl start "$unit"

    systemctl is-active --quiet scl-runtime-guard.service
    sudo nft list table inet scl_runtime_guard >/dev/null
    echo "[PASS] Runtime firewall guard active"

    # Wait for HTTP readiness without external networking.
    /usr/bin/python3 -I -B - <<'PY'
import json
import time
from urllib.request import ProxyHandler, build_opener

opener = build_opener(ProxyHandler({}))
url = "http://127.0.0.1:5000"

for attempt in range(30):
    try:
        with opener.open(url + "/health", timeout=2) as response:
            assert response.status == 200
            assert json.load(response) == {"status": "ok"}
        break
    except Exception:
        if attempt == 29:
            raise
        time.sleep(0.5)

print("[PASS] Health endpoint")

for path in ("/", "/products", "/login"):
    with opener.open(url + path, timeout=5) as response:
        assert response.status == 200
        print(f"[PASS] GET {path}: HTTP 200")
PY

    pid=$(systemctl show "$unit" -p MainPID --value)

    test "$pid" -gt 1

    echo "Main PID: $pid"

    # Verify the actual process identity and privilege state.
    sudo awk -v uid="$uid" -v gid="$gid" '
        /^Uid:/ {
            identity = ($2 == uid && $3 == uid && $4 == uid && $5 == uid)
        }
        /^Gid:/ {
            group = ($2 == gid && $3 == gid && $4 == gid && $5 == gid)
        }
        /^NoNewPrivs:/ { nnp = ($2 == 1) }
        /^CapEff:/ { effective = ($2 ~ /^0+$/) }
        /^CapBnd:/ { bounding = ($2 ~ /^0+$/) }
        /^Seccomp:/ { seccomp = ($2 == 2) }
        END {
            exit !(identity && group && nnp &&
                   effective && bounding && seccomp)
        }
    ' "/proc/$pid/status"

    sudo grep -E \
        '^(Uid|Gid|NoNewPrivs|CapEff|CapBnd|Seccomp):' \
        "/proc/$pid/status"

    echo "[PASS] Process identity and privilege restrictions"

    # Verify the actual application listener.
    addresses=$(listeners | awk '{print $4}')

    test "$addresses" = "127.0.0.1:5000"

    echo "[PASS] Exclusive loopback listener"

    sudo ss -H -ltnp 'sport = :5000'

    # Verify mount-level filesystem protection.
    source_options=$(sudo findmnt -N "$pid" -n \
        -o VFS-OPTIONS -T "/opt/scl-lab/$variant")

    data_options=$(sudo findmnt -N "$pid" -n \
        -o VFS-OPTIONS -T "/var/lib/scl-lab/$variant")

    log_options=$(sudo findmnt -N "$pid" -n \
        -o VFS-OPTIONS -T "/var/log/scl-lab/$variant")

    case ",$source_options," in
        *,ro,*) ;;
        *) exit 1 ;;
    esac

    case ",$data_options," in
        *,rw,*) ;;
        *) exit 1 ;;
    esac

    case ",$log_options," in
        *,rw,*) ;;
        *) exit 1 ;;
    esac

    echo "[PASS] Read-only application source"
    echo "[PASS] Runtime data and log write mounts"

    # Other application must remain stopped.
    other_state=$(systemctl show \
        "scl-$other.service" \
        -p ActiveState --value)

    test "$other_state" = "inactive"

    echo "[PASS] Sequential runtime isolation"

    sudo systemctl stop "$unit"

    test -z "$(listeners)"

    echo "[PASS] Service stopped and listener released"
done

trap - EXIT

echo
echo "[PASS] Both runtime smoke tests completed"
echo "[PASS] Both applications stopped"
echo "[PASS] Ports 5000 and 5001 released"
