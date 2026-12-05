#!/bin/bash
# Set up, or update, the app on one Google Cloud VM (Ubuntu 24.04), as Prosit 2 did (its decision 0047).
# Run on the server by someone with sudo:  bash setup_server.sh <host> [branch]
#   <host>: the public name, e.g. 34-78-38-126.sslip.io (sslip.io turns the VM's IP into a name, so Caddy can get HTTPS)
# The Claude key is not here: put one line, LLM_API_KEY=..., in /home/mpapp/repo/.env (chmod 600).
# The corpus is CC BY-NC-ND: it is downloaded onto the server by the pipeline, never committed.
set -euo pipefail
HOST=${1:?usage: bash setup_server.sh <host> [branch]}
BRANCH=${2:-main}
export DEBIAN_FRONTEND=noninteractive
sudo apt-get -qq update
sudo apt-get -qq install -y caddy git curl >/dev/null
sudo useradd --system --create-home --shell /bin/bash mpapp 2>/dev/null || true
sudo -u mpapp -H bash -lc "
  set -e
  test -x ~/.local/bin/uv || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1
  cd ~ && (test -d repo || git clone -q https://github.com/ASU-MICS-2028/nlp-group-1-capstone repo)
  cd repo && git fetch -q && git switch -q $BRANCH && git pull -q
  ~/.local/bin/uv sync -q
  for i in 1 2 3; do ~/.local/bin/uv run python -m pipeline.data.download_corpus && break; test \$i = 3 && exit 1; sleep 30; done  # Hugging Face sometimes answers 502
  ~/.local/bin/uv run python -m pipeline.data.build_corpus
  ~/.local/bin/uv run python -m pipeline.retrieval.bm25"
sudo tee /etc/caddy/Caddyfile >/dev/null <<CADDY
$HOST {
	encode gzip
	reverse_proxy 127.0.0.1:8501
}
CADDY
sudo tee /etc/systemd/system/mpapp.service >/dev/null <<SERVICE
[Unit]
Description=What Did My MP Say?
After=network-online.target

[Service]
User=mpapp
WorkingDirectory=/home/mpapp/repo
ExecStart=/home/mpapp/.local/bin/uv run streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
SERVICE
sudo systemctl daemon-reload
sudo systemctl enable -q mpapp
sudo systemctl restart mpapp
sudo systemctl reload-or-restart caddy
echo "Up at https://$HOST (first page load takes a few seconds while the speeches load)"
