#!/usr/bin/env python3
# Modified by Rohit Badetia from the original in anthropics/skills (Apache License 2.0). See UPGRADE_NOTES.md.
"""
Start one or more servers, wait for them to be ready, run a command, then clean up.

Usage:
    # Single server
    python scripts/with_server.py --server "npm run dev" --port 5173 -- python automation.py
    python scripts/with_server.py --server "npm start" --port 3000 -- python test.py

    # Multiple servers
    python scripts/with_server.py \
      --server "cd backend && python server.py" --port 3000 \
      --server "cd frontend && npm run dev" --port 5173 \
      -- python test.py
"""

import argparse
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time

def is_server_ready(port, timeout=30, process=None):
    """Wait for server to be ready by polling the port. Gives up early if the process has exited."""
    start_time = time.time()
    while time.time() - start_time < timeout:
        if process is not None and process.poll() is not None:
            return False
        try:
            with socket.create_connection(('localhost', port), timeout=1):
                return True
        except (socket.error, ConnectionRefusedError):
            time.sleep(0.5)
    return False


def stop_process_tree(process, grace=5):
    """Stop a server and everything it spawned.

    A command like "cd app && npm run dev" runs under a shell and starts children of its own. Terminating
    only the shell leaves the real server running, so we signal the whole process group.
    """
    if process.poll() is not None:
        return
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(process.pid)], capture_output=True)
        else:
            os.killpg(process.pid, signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        return
    try:
        process.wait(timeout=grace)
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        process.wait()


def tail(path, lines=15):
    try:
        with open(path, errors="replace") as fh:
            return "".join(fh.readlines()[-lines:])
    except OSError:
        return ""


def main():
    parser = argparse.ArgumentParser(description='Run command with one or more servers')
    parser.add_argument('--server', action='append', dest='servers', required=True, help='Server command (can be repeated)')
    parser.add_argument('--port', action='append', dest='ports', type=int, required=True, help='Port for each server (must match --server count)')
    parser.add_argument('--timeout', type=int, default=30, help='Timeout in seconds per server (default: 30)')
    parser.add_argument('command', nargs=argparse.REMAINDER, help='Command to run after server(s) ready')

    args = parser.parse_args()

    # Remove the '--' separator if present
    if args.command and args.command[0] == '--':
        args.command = args.command[1:]

    if not args.command:
        print("Error: No command specified to run")
        sys.exit(1)

    # Parse server configurations
    if len(args.servers) != len(args.ports):
        print("Error: Number of --server and --port arguments must match")
        sys.exit(1)

    servers = []
    for cmd, port in zip(args.servers, args.ports):
        servers.append({'cmd': cmd, 'port': port})

    server_processes = []
    log_files = []
    # Run the cleanup in `finally` on SIGTERM too, not only on Ctrl-C
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))

    try:
        # Start all servers
        for i, server in enumerate(servers):
            print(f"Starting server {i+1}/{len(servers)}: {server['cmd']}")

            # shell=True supports commands with cd and &&. Output goes to a log file, not a pipe:
            # a chatty dev server fills an unread pipe and then blocks forever.
            log = tempfile.NamedTemporaryFile(prefix=f"server{i+1}-", suffix=".log", delete=False)
            log_files.append(log.name)
            process = subprocess.Popen(
                server['cmd'],
                shell=True,
                stdout=log,
                stderr=subprocess.STDOUT,
                start_new_session=(os.name != "nt"),  # own process group, so cleanup reaches the children
            )
            server_processes.append(process)

            # Wait for this server to be ready, but notice early if it died
            print(f"Waiting for server on port {server['port']}...")
            if not is_server_ready(server['port'], timeout=args.timeout, process=process):
                code = process.poll()
                reason = f"exited with code {code}" if code is not None else f"did not open the port within {args.timeout}s"
                raise RuntimeError(f"Server {i+1} {reason}. Last output:\n{tail(log.name)}")

            print(f"Server ready on port {server['port']}")

        print(f"\nAll {len(servers)} server(s) ready")

        # Run the command
        print(f"Running: {' '.join(args.command)}\n")
        result = subprocess.run(args.command)
        sys.exit(result.returncode)

    except RuntimeError as exc:
        print(f"Error: {exc}")
        sys.exit(1)

    finally:
        # Clean up all servers
        print(f"\nStopping {len(server_processes)} server(s)...")
        for i, process in enumerate(server_processes):
            stop_process_tree(process)
            print(f"Server {i+1} stopped (log: {log_files[i]})")
        print("All servers stopped")


if __name__ == '__main__':
    main()