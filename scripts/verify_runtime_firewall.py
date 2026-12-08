"""Verify local runtime firewall traffic restrictions."""

import argparse
import errno
import socket
import subprocess
from pathlib import Path

RUNTIME_USERS = ("scl-vuln", "scl-secure")

SERVER_CODE = """
import socket
import sys
from contextlib import ExitStack

with ExitStack() as stack:
    for port in (5000, 5002):
        server = stack.enter_context(
            socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM,
            )
        )
        server.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1,
        )
        server.bind(("127.0.0.1", port))
        server.listen(4)

    print("READY", flush=True)
    sys.stdin.read()
"""

CLIENT_CODE = """
import errno
import socket

try:
    with socket.create_connection(
        ("127.0.0.1", 5003),
        timeout=2,
    ):
        print("ALLOWED")

except TimeoutError:
    print("BLOCKED")

except OSError as error:
    if error.errno in (errno.EPERM, errno.EACCES):
        print("BLOCKED")
    else:
        raise
"""


def connection_allowed(port):
    """Check whether a local TCP connection succeeds."""

    try:
        with socket.create_connection(
            ("127.0.0.1", port),
            timeout=2,
        ):
            return True

    except TimeoutError:
        return False

    except OSError as error:
        if error.errno in (errno.EACCES, errno.EPERM):
            return False
        raise


def verify_user(user, restricted):
    """Compare expected and observed TCP reachability."""

    print(f"\n===== {user} =====", flush=True)

    results = []

    def check(name, actual, expected):
        passed = actual == expected
        results.append(passed)

        status = "PASS" if passed else "FAIL"
        outcome = "ALLOWED" if actual else "BLOCKED"

        print(f"[{status}] {name}: {outcome}")

    with subprocess.Popen(
        [
            "sudo",
            "-n",
            "-u",
            user,
            "/usr/bin/python3",
            "-I",
            "-B",
            "-u",
            "-c",
            SERVER_CODE,
        ],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as server:
        try:
            ready = server.stdout.readline().strip()

            assert ready == "READY", ready

            check(
                "Application TCP port 5000",
                connection_allowed(5000),
                True,
            )

            check(
                "Alternative TCP port 5002",
                connection_allowed(5002),
                not restricted,
            )

        finally:
            server.stdin.close()
            server.wait(timeout=10)

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM,
    ) as trusted_server:
        trusted_server.setsockopt(
            socket.SOL_SOCKET,
            socket.SO_REUSEADDR,
            1,
        )
        trusted_server.bind(("127.0.0.1", 5003))
        trusted_server.listen(4)

        result = subprocess.run(
            [
                "sudo",
                "-n",
                "-u",
                user,
                "/usr/bin/python3",
                "-I",
                "-B",
                "-c",
                CLIENT_CODE,
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )

        outcome = result.stdout.strip()

        assert outcome in ("ALLOWED", "BLOCKED")

        check(
            "Runtime-initiated TCP connection",
            outcome == "ALLOWED",
            not restricted,
        )

    print(f"Summary: {sum(results)}/{len(results)} PASS")

    return results


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "mode",
        choices=("before", "after"),
    )

    args = parser.parse_args()

    # Require an isolated guest network.
    for interface in Path("/sys/class/net").iterdir():
        if interface.name == "lo":
            continue

        flags = int(
            (interface / "flags").read_text().strip(),
            16,
        )

        assert not flags & 1, interface.name

    results = []

    for user in RUNTIME_USERS:
        results.extend(
            verify_user(
                user,
                restricted=args.mode == "after",
            )
        )

    print(f"\nTotal: {sum(results)}/{len(results)} PASS")

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
