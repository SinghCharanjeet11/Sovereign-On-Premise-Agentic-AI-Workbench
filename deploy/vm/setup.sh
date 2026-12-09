#!/usr/bin/env bash
# Run the public demo on a single Ubuntu VM (tested on Oracle Cloud Always Free,
# Ampere A1, Ubuntu 24.04 aarch64) with HTTPS from Caddy.
#
#   sudo bash setup.sh <public-ip> [hostname]
#
# Without a hostname the site is served at <ip-with-dashes>.sslip.io, a free
# wildcard DNS name that resolves to the IP, so Let's Encrypt can issue a cert.
# Re-running the script pulls the latest code and rebuilds.
set -euo pipefail

IP="${1:?usage: sudo bash setup.sh <public-ip> [hostname]}"
HOST="${2:-${IP//./-}.sslip.io}"
REPO="https://github.com/SinghCharanjeet11/Sovereign-On-Premise-Agentic-AI-Workbench.git"
DIR=/opt/workbench

# Docker.
if ! command -v docker >/dev/null; then
  apt-get update
  apt-get install -y docker.io git
  systemctl enable --now docker
fi

# Oracle's Ubuntu images reject everything but SSH in iptables, on top of the
# VCN security list. Open 80/443 here and keep the rule across reboots.
for port in 80 443; do
  iptables -C INPUT -p tcp --dport "$port" -m state --state NEW -j ACCEPT 2>/dev/null \
    || iptables -I INPUT 1 -p tcp --dport "$port" -m state --state NEW -j ACCEPT
done
if command -v netfilter-persistent >/dev/null; then netfilter-persistent save; fi

# Code.
mkdir -p "$DIR"
if [ -d "$DIR/src/.git" ]; then git -C "$DIR/src" pull --ff-only; else git clone "$REPO" "$DIR/src"; fi

# A stable signing key, so a restart does not sign everyone out.
[ -f "$DIR/jwt.key" ] || { head -c 48 /dev/urandom | base64 | tr -d '\n/+=' > "$DIR/jwt.key"; chmod 600 "$DIR/jwt.key"; }

docker build -f "$DIR/src/deploy/hf-space/Dockerfile" -t workbench-demo "$DIR/src"
docker network inspect workbench >/dev/null 2>&1 || docker network create workbench

docker rm -f workbench caddy >/dev/null 2>&1 || true
docker run -d --name workbench --network workbench --restart unless-stopped \
  -e JWT_SECRET_KEY="$(cat "$DIR/jwt.key")" \
  workbench-demo

docker volume create caddy-data >/dev/null
docker run -d --name caddy --network workbench --restart unless-stopped \
  -p 80:80 -p 443:443 -v caddy-data:/data \
  caddy:2 caddy reverse-proxy --from "$HOST" --to workbench:7860

echo "https://$HOST"
