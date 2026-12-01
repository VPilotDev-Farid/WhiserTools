#!/usr/bin/env sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
command -v cargo >/dev/null 2>&1 || { echo "Install Rust first: https://rustup.rs"; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Python 3 is required."; exit 1; }
cargo build --release --manifest-path "$ROOT/Cargo.toml"
BIN="$HOME/.local/bin"
DATA="$HOME/.local/share/whiser"
mkdir -p "$BIN" "$DATA"
cp "$ROOT/target/release/whiser" "$BIN/whiser-bin"
cp "$ROOT/python/whiser.py" "$DATA/whiser.py"
cp "$ROOT/js/check.js" "$DATA/check.js"
cat > "$BIN/whiser" <<EOF
#!/usr/bin/env sh
WHISER_HOME="$DATA" exec "$BIN/whiser-bin" "\$@"
EOF
chmod +x "$BIN/whiser" "$BIN/whiser-bin"
echo "Whiser installed. Ensure $BIN is in PATH, then run: whiser -path ./file.py"
