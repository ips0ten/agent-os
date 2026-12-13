#!/usr/bin/env bash
# تثبيت Blender للمستخدم فقط؛ لا يبدأ التنزيل دون الخيار الصريح.
set -euo pipefail
umask 077
base="$HOME/.local/share/agent-os/production"
name=blender-4.5.9-linux-x64
archive=$name.tar.xz
[[ $(uname -sm) == 'Linux x86_64' ]] || exit 2
mkdir -p "$base"; cd "$base"
exec 8>install.lock; flock -n 8 || exit 3
if [[ -x "$name/blender" ]]; then "$name/blender" --version; exit; fi
if [[ ! -e $archive && ${1:-} == --download ]]; then
  curl -fsSL --proto '=https' --max-filesize 377929956 --max-time 2700 "https://download.blender.org/release/Blender4.5/$archive" -o "$archive"
fi
echo "dcdc3eca6c9825bb35a8033b689c053f3cb5a9b0cd2a61b2eac2a49436b4ad3d  $archive" | sha256sum -c -
[[ ! -e $name ]] || exit 4
tmp=$(mktemp -d "$base/.install.XXXXXXXX")
tar -xJf "$archive" --no-same-owner -C "$tmp"
"$tmp/$name/blender" --version
mv -T "$tmp/$name" "$name"
rmdir "$tmp"
mkdir -p "$HOME/.local/bin"
if [[ ! -e "$HOME/.local/bin/blender" && ! -L "$HOME/.local/bin/blender" ]]; then ln -s "$base/$name/blender" "$HOME/.local/bin/blender"; fi
"$base/$name/blender" --background --factory-startup --disable-autoexec --python-exit-code 1 --python-expr 'import bpy; print("BLENDER_READY", bpy.app.version_string)'
