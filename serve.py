#!/usr/bin/env python3
"""Start the web interface of the University Orientation System.

Usage:
    python serve.py                       open http://127.0.0.1:8000
    python serve.py --port 8080           use another port
    python serve.py --export preview.html write one self-contained HTML file
                                          (no server needed to view it)

The interface runs the project's own reasoning script (classical_reasoning.py)
and displays what it produces.  Only pandas and openpyxl are required, the same
packages the script already uses.
"""

import argparse

from orientation_api.server import create_server, export_snapshot, get_state


def main():
    parser = argparse.ArgumentParser(description="University Orientation System web interface")
    parser.add_argument("--host", default="127.0.0.1", help="address to bind (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="port to listen on (default: 8000)")
    parser.add_argument("--export", metavar="FILE", help="write a self-contained HTML snapshot to FILE and exit")
    args = parser.parse_args()

    if args.export:
        # Compute the state first so a failing script is reported clearly.
        state = get_state()
        if not state.get("ok"):
            raise SystemExit(
                "Cannot export: %s failed with %s: %s"
                % (state["error"]["module"], state["error"]["type"], state["error"]["message"])
            )
        destination = export_snapshot(args.export)
        print("Snapshot written to %s" % destination)
        return

    server = create_server(args.host, args.port)

    # Run the reasoning once at start-up so problems show immediately.
    state = get_state()
    if state.get("ok"):
        overview = state["overview"]
        print(
            "Classical reasoning ready: %d students, %d assigned, %d seat(s) remaining."
            % (overview["students_total"], overview["assigned"], overview["seats_remaining"])
        )
    else:
        print(
            "WARNING: %s failed with %s: %s"
            % (state["error"]["module"], state["error"]["type"], state["error"]["message"])
        )

    host, port = server.server_address[:2]
    print("University Orientation interface: http://%s:%d  (Ctrl+C to stop)" % (host, port))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()