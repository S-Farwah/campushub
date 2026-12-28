#!/bin/bash
# Run on the Ubuntu VM from inside the project folder: bash setup_azure.sh
set -e
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
sudo apt-get update
sudo apt-get install -y python3-venv
python3 -m venv "$APP_DIR/.venv"
"$APP_DIR/.venv/bin/pip" install -r "$APP_DIR/requirements.txt"
sudo tee /etc/systemd/system/campushub.service > /dev/null <<UNIT
[Unit]
Description=CampusHub
After=network.target

[Service]
User=$USER
WorkingDirectory="$APP_DIR"
ExecStart="$APP_DIR/.venv/bin/gunicorn" --workers 2 --bind 0.0.0.0:80 --access-logfile - app:app
AmbientCapabilities=CAP_NET_BIND_SERVICE
Restart=always

[Install]
WantedBy=multi-user.target
UNIT
# WorkingDirectory must not be quoted in systemd
sudo sed -i 's|^WorkingDirectory="\(.*\)"$|WorkingDirectory=\1|' /etc/systemd/system/campushub.service
sudo systemctl daemon-reload
sudo systemctl enable campushub
sudo systemctl restart campushub
sudo systemctl status campushub --no-pager
