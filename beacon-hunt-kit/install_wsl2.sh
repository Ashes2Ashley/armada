#!/usr/bin/env bash
set -Eeuo pipefail
APP_NAME='Armada Beacon Hunt'
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${HOME}/.local/share/armada-beacon-hunt"
BIN_DIR="${HOME}/.local/bin"
LAUNCHER="${BIN_DIR}/armada-beacon-hunt"
YES=0
for arg in "$@"; do case "$arg" in --yes|-y) YES=1;; --help|-h) echo "Usage: ./install_wsl2.sh [--yes]"; exit 0;; esac; done
say(){ printf '\n[%s] %s\n' "$APP_NAME" "$*"; }
fail(){ echo "ERROR: $*" >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { command -v sudo >/dev/null 2>&1 || fail 'Python 3 is missing and sudo is unavailable.'; say 'Installing Python 3 and Tkinter...'; sudo apt-get update; sudo apt-get install -y python3 python3-tk; }
python3 -c 'import tkinter' >/dev/null 2>&1 || { command -v sudo >/dev/null 2>&1 || fail 'Tkinter is missing and sudo is unavailable.'; say 'Installing Tkinter...'; sudo apt-get update; sudo apt-get install -y python3-tk; }
mkdir -p "$INSTALL_DIR" "$BIN_DIR"
say 'Installing application files...'
# Copy only application files; never copy generated reports or caches.
find "$ROOT_DIR" -maxdepth 1 -type f \( -name '*.py' -o -name '*.md' -o -name '*.sh' -o -name '*.yml' -o -name '*.json' \) -exec cp -f {} "$INSTALL_DIR/" \;
cp -R "$ROOT_DIR/rules" "$INSTALL_DIR/" 2>/dev/null || true
rm -rf "$INSTALL_DIR/__pycache__" "$INSTALL_DIR/tests"
cat > "$LAUNCHER" <<EOF
#!/usr/bin/env bash
cd "$INSTALL_DIR"
exec python3 "$INSTALL_DIR/armada_dashboard.py" "\$@"
EOF
chmod +x "$LAUNCHER"
if [[ ":${PATH}:" != *":${BIN_DIR}:"* ]]; then
  mkdir -p "$HOME/.config"
  PROFILE="$HOME/.profile"
  grep -qxF 'export PATH="$HOME/.local/bin:$PATH"' "$PROFILE" 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$PROFILE"
  say "Added $BIN_DIR to PATH for future terminals."
fi
say 'Installation complete.'
echo "Launch from WSL with: $LAUNCHER"
echo 'Or open a new terminal and run: armada-beacon-hunt'
echo 'WSLg is recommended for the graphical window. Windows users can also run install_windows.ps1.'
