#!/usr/bin/env bash
# مثبت لغة عرب لـ Linux وmacOS
set -e
echo "مرحباً بك في مثبت لغة عرب"
DEST="$HOME/.local/share/arab-lang"
mkdir -p "$DEST"
cp -r "$(dirname "$0")/.."/* "$DEST/"
mkdir -p "$HOME/.local/bin"
ln -sf "$DEST/bin/عرب" "$HOME/.local/bin/عرب"
ln -sf "$DEST/bin/عرب" "$HOME/.local/bin/arab"
grep -q '.local/bin' ~/.bashrc 2>/dev/null || echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
echo "تم التثبيت — أعد فتح الطرفية ثم اكتب: عرب ساعدني"
