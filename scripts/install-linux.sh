#!/bin/sh
# Opt-in local installer for the official x86-64 Linux release only.
set -eu
if [ "$(uname -sm)" != "Linux x86_64" ]; then
    echo 'Choose your platform on the Blood releases page.' >&2
    exit 2
fi
mkdir -p build
target=build/blood-0.0.28
if [ -e "$target" ]; then
    echo "$target already exists. Leave the existing SDK intact." >&2
    exit 2
fi
bundle=build/blood-0.0.28-linux-x86_64.tar.gz
curl -fLsS --retry 2 -o "$bundle" https://github.com/anomalyco/blood/releases/download/v0.0.28/blood-0.0.28-linux-x86_64.tar.gz
printf '%s  %s\n' 6722f48ec0407017595c0539682077132385607710f1657e3766884a6483365b "$bundle" | sha256sum --check
mkdir "$target"
tar -xzf "$bundle" -C "$target"
"$target/blood" --version
echo 'Next run export PATH="$PWD/build/blood-0.0.28:$PATH"'
