#!/bin/bash
set -e

# Ensure NM leaves the Alfa adapter alone permanently
if [ ! -f /etc/NetworkManager/conf.d/99-unmanage-alfa.conf ]; then
    echo "=== Writing NM unmanage config (was missing) ==="
    printf '[keyfile]\nunmanaged-devices=mac:00:c0:ca:97:d3:2f\n' | sudo tee /etc/NetworkManager/conf.d/99-unmanage-alfa.conf
fi

echo "=== Stopping hostapd ==="
sudo pkill -9 hostapd 2>/dev/null || true
sleep 1

echo "=== Releasing adapter from NetworkManager (no NM restart) ==="
# Reload config so NM reads the unmanage file, then force unmanaged at runtime.
# We deliberately do NOT restart NM — restarting NM causes wlo1 to deauth/reauth
# which fires an nl80211 regulatory domain event that kills ath9k_htc beacon state.
sudo nmcli general reload 2>/dev/null || true
sleep 1
sudo nmcli device set wlx00c0ca97d32f managed no 2>/dev/null || true
sleep 1

NM_STATE=$(nmcli -t -f GENERAL.STATE device show wlx00c0ca97d32f 2>/dev/null | cut -d: -f2)
echo "NM state: $NM_STATE"

echo "=== Unloading and reloading ath9k_htc driver (clears stuck firmware) ==="
sudo rmmod ath9k_htc 2>/dev/null || true
sleep 3
sudo modprobe ath9k_htc
sleep 4

echo "=== Starting hostapd ==="
sudo hostapd /etc/hostapd/hostapd.conf -B
sleep 7

echo "=== Triggering beacon (disable/enable cycle) ==="
sudo hostapd_cli -i wlx00c0ca97d32f disable || true
sleep 2
sudo hostapd_cli -i wlx00c0ca97d32f enable || true
sleep 3

echo "=== Setting AP IP ==="
sudo ip addr add 192.168.4.1/24 dev wlx00c0ca97d32f 2>/dev/null || true

echo "=== Verifying AP visible (waiting 6s for beacons) ==="
sleep 6
sudo iw dev wlo1 scan 2>/dev/null | grep "SSID: myssid" && echo "✅ myssid is broadcasting" || echo "❌ NOT broadcasting"

echo ""
echo "=== Starting beacon keeper (keeps AP alive for 30 min, refreshes when no client) ==="
# Kill any stale beacon keeper from a previous run
sudo pkill -f "beacon-keeper-loop" 2>/dev/null || true
sleep 1
(
    # beacon-keeper-loop: run for the entire experiment (120 x 15s = 30 min).
    # Refresh beacons every 15s when no client is connected.
    # When a client IS connected, skip refresh but keep the loop going.
    # Do NOT use rmmod — only hostapd_cli so Kea's socket stays alive.
    for i in $(seq 1 120); do
        sleep 15
        CLIENT=$(sudo hostapd_cli -i wlx00c0ca97d32f all_sta 2>/dev/null | grep "^[0-9a-f]" | wc -l)
        if [ "$CLIENT" -gt 0 ]; then
            echo "[beacon-keeper-loop] Tick $i/60: client connected, skipping refresh."
            continue
        fi
        echo "[beacon-keeper-loop] Tick $i/60 (~$((i*15))s): no client, refreshing beacons…"
        sudo hostapd_cli -i wlx00c0ca97d32f disable >/dev/null 2>&1 || break
        sleep 2
        sudo hostapd_cli -i wlx00c0ca97d32f enable >/dev/null 2>&1 || break
    done
    echo "[beacon-keeper-loop] Done (ran for ~$((120*15))s)."
) >/tmp/beacon-keeper.log 2>&1 &
disown $!
echo "Beacon keeper running in background (tail /tmp/beacon-keeper.log to watch)"
echo ""
echo "=== AP setup complete ==="
