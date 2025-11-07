#!/bin/bash

set -euo pipefail

# Run the testing server directly (no daemonization)
# This script is used by both testing-daemon-ctl.sh and can be run directly

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$(dirname "$SCRIPT_DIR")"

echo $BACKEND_DIR

# Change to backend directory
cd "$BACKEND_DIR" || {
    echo "Error: Could not change to backend directory: $BACKEND_DIR" >&2
    exit 1
}

# Default server configuration
HOST="0.0.0.0"
PORT="5101"

print_usage() {
    cat <<'EOF'
Usage: testing-server.sh [--host HOST] [--port PORT]
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --host)
            if [[ -z "${2:-}" ]]; then
                echo "Error: --host requires a value." >&2
                print_usage
                exit 1
            fi
            HOST="$2"
            shift 2
            ;;
        --port)
            if [[ -z "${2:-}" ]]; then
                echo "Error: --port requires a value." >&2
                print_usage
                exit 1
            fi
            PORT="$2"
            shift 2
            ;;
        --help|-h)
            print_usage
            exit 0
            ;;
        *)
            echo "Error: Unknown argument: $1" >&2
            print_usage
            exit 1
            ;;
    esac
done

# Mark the process as running in testing mode
export FLASK_ENV=testing

# Run the Flask server
echo
echo "Starting Pandoc Generator backend in testing mode..."
echo "Server will run on http://$HOST:$PORT"
echo "Press Ctrl+C to stop"
echo

exec poetry run python -m flask run --host="$HOST" --port="$PORT"
