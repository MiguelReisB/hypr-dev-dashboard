#!/usr/bin/env bash

# shortcut: coordinates assume a 1920x1080 layout
# Position the developer widget window at a specific location on the screen (using my specs - MiguelReisB)
for ((i = 0; i < 40; i++)); do
    address=$(hyprctl clients -j | jq -r '.[] | select(.class == "developer-widget" and .mapped == true) | .address' | head -n 1)
    if [[ $address =~ ^0x[[:xdigit:]]+$ ]]; then
        hyprctl dispatch "hl.dsp.window.move({ window = 'address:$address', x = 970, y = 330,  relative = false })" # Moves to x = 970, y = 330
        exit $?
    fi
    sleep 0.25
done
echo "Developer widget window not found" >&2
exit 1
