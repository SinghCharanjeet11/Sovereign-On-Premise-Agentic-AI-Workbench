#!/usr/bin/env bash
# Publish the committed tree to a Hugging Face Docker Space.
#
#   deploy/hf-space/push.sh <user>/<space-name>
#
# Needs `hf auth login` with a write token. The Space is created on first run.
set -euo pipefail

SPACE="${1:?usage: $0 <user>/<space-name>}"
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT

# Only committed files: nothing local (.env, databases, node_modules) can leak.
git -C "$ROOT" archive HEAD | tar -x -C "$STAGE"
cp "$ROOT/deploy/hf-space/Dockerfile" "$STAGE/Dockerfile"
cp "$ROOT/deploy/hf-space/SPACE_README.md" "$STAGE/README.md"

hf repos create "$SPACE" --repo-type space --space-sdk docker --public --exist-ok
hf upload "$SPACE" "$STAGE" . --repo-type space --delete "*" --commit-message "Deploy $(git -C "$ROOT" rev-parse --short HEAD)"

echo "https://huggingface.co/spaces/$SPACE"
