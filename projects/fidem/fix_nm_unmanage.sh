#!/bin/bash
# Recreate the NM unmanage config for the Alfa adapter and restart the AP
set -e

echo "=== Writing NM unmanage config ==="
echo "[keyfile]
unmanaged-devices=mac:00:c0:ca:97:d3:2f" | sudo tee /etc/NetworkManager/conf.d/99-unmanage-alfa.conf

echo "=== Reloading NetworkManager ==="
sudo systemctl reload NetworkManager
sleep 3

echo "=== Starting AP ==="
sudo bash /home/seminar/seminar_project/start_ap.sh
