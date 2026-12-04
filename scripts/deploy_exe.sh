#!/usr/bin/env bash
set -euo pipefail

# Deploy the EML Mathematical Atlas website onto an exe.dev VM on port 8000.
VM_NAME="${1:-eml-atlas}"
TAR_TMP="/tmp/eml_exe_sync.tar.gz"
SSH_OPTS=(-o BatchMode=yes -o StrictHostKeyChecking=accept-new -o ConnectTimeout=15)

echo "=== Checking exe.dev authentication ==="
VM_EXISTS="$(ssh "${SSH_OPTS[@]}" exe.dev ls --json | python3 -c "import sys,json; data=json.load(sys.stdin); vms=data if isinstance(data,list) else data.get('vms',[]); print('1' if any(v.get('vm_name')=='$VM_NAME' or v.get('name')=='$VM_NAME' for v in vms) else '0')")"

if [ "$VM_EXISTS" = "0" ]; then
  echo "=== Creating exe.dev VM: $VM_NAME ==="
  ssh "${SSH_OPTS[@]}" exe.dev new --name="$VM_NAME" --no-email \
    || ssh "${SSH_OPTS[@]}" exe.dev new --name="$VM_NAME"
fi

echo "=== Packaging workspace (excluding .env, corpus, .venv, registry.db) ==="
tar --exclude=.git --exclude=.venv --exclude=.env --exclude=registry.db --exclude=registry.db-shm \
    --exclude=registry.db-wal --exclude=__pycache__ --exclude=lean/.lake --exclude=corpus \
    --exclude=experiments/exp13_runpod_outputs/identities_stream.jsonl \
    --exclude=experiments/exp13_runpod_outputs/exp13_runpod_summary.json \
    -czf "$TAR_TMP" .

echo "=== Uploading workspace & installing Python deps into ~/eml-atlas/.venv ==="
cat "$TAR_TMP" | ssh "${SSH_OPTS[@]}" "${VM_NAME}.exe.xyz" 'mkdir -p ~/eml-atlas && tar -xzf - -C ~/eml-atlas'
ssh "${SSH_OPTS[@]}" "${VM_NAME}.exe.xyz" 'cd ~/eml-atlas && (command -v curl >/dev/null && command -v zstd >/dev/null && command -v git >/dev/null && python3 -m venv .venv || (sudo apt-get update -qq && sudo apt-get install -y -qq python3-venv python3-pip curl zstd git && python3 -m venv .venv)) && .venv/bin/pip install -q --upgrade pip && .venv/bin/pip install -q -e . mpmath "python-flint>=0.9" numpy && .venv/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu'

echo "=== Installing Lean v4.19.0 (elan) & building lean/ verifier ==="
ssh "${SSH_OPTS[@]}" "${VM_NAME}.exe.xyz" 'if [ ! -x "$HOME/.elan/bin/lake" ]; then curl -sSfL https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --no-modify-path --default-toolchain leanprover/lean4:v4.19.0; fi && export PATH="$HOME/.elan/bin:$PATH" && if [ ! -d ~/eml-atlas/lean/.lake/build ]; then cd ~/eml-atlas/lean && (lake exe cache get || true) && lake build; fi'

echo "=== Starting Atlas server on 0.0.0.0:8000 ==="
ssh "${SSH_OPTS[@]}" "${VM_NAME}.exe.xyz" 'pkill -f "[p]ython -m [e]ml\.atlas_server" || true'
ssh "${SSH_OPTS[@]}" "${VM_NAME}.exe.xyz" 'sleep 1; cd ~/eml-atlas && export EML_LAKE="$HOME/.elan/bin/lake" ELAN_HOME="$HOME/.elan" && setsid -f .venv/bin/python -m eml.atlas_server --host 0.0.0.0 --port 8000 > ~/eml-atlas.log 2>&1 < /dev/null && sleep 4 && curl -sf http://127.0.0.1:8000/healthz'

ssh "${SSH_OPTS[@]}" exe.dev share port "$VM_NAME" 8000 || true
ssh "${SSH_OPTS[@]}" exe.dev share set-public "$VM_NAME" || true
echo "=== Live at: https://${VM_NAME}.exe.xyz ==="
