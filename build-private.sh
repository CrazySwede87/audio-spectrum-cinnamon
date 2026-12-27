#!/usr/bin/env bash
# Called only after the user opts in. Build unprivileged from the CAVA 1.0.0 commit.
set -euo pipefail
(( EUID != 0 )) || exit 1
dest="$HOME/.local/lib/audio-spectrum"
if [[ -e "$dest/cava" || -L "$dest/cava" ]]; then
    echo 'Existing private CAVA left unchanged.' >&2
    exit 1
fi
deps=(build-essential autoconf automake libtool pkgconf libfftw3-dev libiniparser-dev libasound2-dev libpulse-dev libpipewire-0.3-dev curl ca-certificates)
missing=()
for pkg in "${deps[@]}"; do
    if [[ "$(dpkg-query -W -f='${db:Status-Status}' "$pkg" 2>/dev/null || true)" != installed ]]; then
        missing+=("$pkg")
    fi
done
if (( ${#missing[@]} )); then
    /usr/bin/pkexec /usr/bin/apt-get --no-remove install -y "${missing[@]}"
fi
work=$(mktemp -d)
stage=''
trap 'rm -rf -- "$work"; if [[ -n "$stage" ]]; then rm -f -- "$stage"; fi' EXIT
cd "$work"
rev=15f89867908fa66baaaec8d4b9a2d684a329a0fb
curl --proto '=https' --proto-redir '=https' -fL --retry 2 --connect-timeout 20 --max-time 240 "https://github.com/karlstav/cava/archive/$rev.tar.gz" -o source.tar.gz
tar -xzf source.tar.gz --no-same-owner
cd "cava-$rev"
./autogen.sh
./configure --disable-input-portaudio --disable-input-coreaudio --disable-input-coreaudio-tap \
    --disable-input-sndio --disable-input-oss --disable-input-jack --disable-output-sdl \
    --disable-output-sdl-glsl --disable-output-ncurses --disable-cava-font
make -j2
./cava -v 2>&1 | grep -Ei '(^|[[:space:]])v?1\.0\.0([^0-9]|$)'
mkdir -p "$dest"
stage=$(mktemp "$dest/.cava.XXXXXXXX")
install -m 755 cava "$stage"
ln -- "$stage" "$dest/cava"
echo 'Private CAVA 1.0.0 installed.'
