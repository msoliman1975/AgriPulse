#!/usr/bin/env bash
# One-time setup for the demo-video pipeline in a fresh cloud session.
# Installs the TTS client and the fonts the Arabic UI, captions and cards use
# (Inter + Noto Sans Arabic), and makes Noto Sans Arabic the Arabic fallback
# so the app's font stack (Inter, ..., Cairo, Tahoma, Arial) renders cleanly.
set -euo pipefail
pip install -q edge-tts fonttools brotli
# Full Noto Sans Arabic (the fontsource subset breaks lam-alef in captions).
apt-get install -y -qq fonts-noto-core >/dev/null
work=$(mktemp -d)
(cd "$work" && npm pack -s @fontsource/inter@5.0.18 >/dev/null \
  && for t in *.tgz; do mkdir "${t%.tgz}" && tar xzf "$t" -C "${t%.tgz}"; done)
mkdir -p ~/.fonts ~/.config/fontconfig
python3 - "$work" <<'EOF'
import glob, os, sys
from fontTools.ttLib import TTFont
work, out = sys.argv[1], os.path.expanduser("~/.fonts")
for f in glob.glob(f"{work}/*/package/files/inter-latin-[4-8]00-normal.woff2"):
    t = TTFont(f); t.flavor = None
    t.save(os.path.join(out, os.path.basename(f).replace(".woff2", ".ttf")))
EOF
cat > ~/.config/fontconfig/fonts.conf <<'EOF'
<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <alias><family>sans-serif</family><prefer><family>Inter</family><family>Noto Sans Arabic</family></prefer></alias>
  <alias><family>system-ui</family><prefer><family>Inter</family><family>Noto Sans Arabic</family></prefer></alias>
  <alias><family>Cairo</family><prefer><family>Noto Sans Arabic</family></prefer></alias>
  <alias><family>Tahoma</family><prefer><family>Noto Sans Arabic</family></prefer></alias>
  <alias><family>Arial</family><prefer><family>Inter</family><family>Noto Sans Arabic</family></prefer></alias>
</fontconfig>
EOF
fc-cache -f >/dev/null
fc-match "sans-serif:lang=ar"
rm -rf "$work"
