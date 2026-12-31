#!/usr/bin/env bash

# Launcher script for the developer widget
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" # Get the directory of the script

LOCK_FILE="${XDG_RUNTIME_DIR:?}/developer-widget.lock"

# Used to ensure that only one instance of the widget is running at a time
exec flock --nonblock --conflict-exit-code 0 --close "$LOCK_FILE" \
    /usr/bin/kitty \
    --class developer-widget \
    --title "Developer Dashboard" \
    -o 'symbol_map=U+F841,U+F09B Font Awesome 7 Brands' \
    -o font_size=10 \
    /usr/bin/python "$SCRIPT_DIR/widget.py"
