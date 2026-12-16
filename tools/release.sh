#!/usr/bin/env bash
# Makes and publishes an RBiPlaneDE release. Run by tests/ci-arch.sh release, after the Plasma session,
# so the Global Theme and login screen previews are that session's screenshots.
#
#   tools/release.sh VERSION
#
# Needs GH_TOKEN, GITHUB_REPOSITORY and GITHUB_SHA, as GitHub Actions sets them.
set -euo pipefail
v="$1"
name="rbiplanede-$v"
out=/src/out/release
rm -rf "$out" /tmp/build
mkdir -p "$out/$name" /tmp/build

python3 tools/previews.py out/session themes
cp -r install.sh bin themes LICENSE README.md VERSION CHANGELOG.md "$out/$name/"
tar -C "$out" -czf "$out/$name.tar.gz" "$name"
rm -r "${out:?}/$name"
sum=$(sha256sum "$out/$name.tar.gz" | cut -d' ' -f1)
sed -e "s/@VERSION@/$v/" -e "s/@SHA256@/$sum/" packaging/arch/PKGBUILD > "$out/PKGBUILD"

# build the Arch package from the tarball just made, as makepkg wants: not as root
id builder >/dev/null 2>&1 || useradd -m builder
cp "$out/PKGBUILD" "$out/$name.tar.gz" /tmp/build/
chown -R builder /tmp/build
runuser -u builder -- bash -c "cd /tmp/build && makepkg --nodeps --noconfirm"
cp /tmp/build/*.pkg.tar.zst "$out/"
(cd "$out" && sha256sum ./*.tar.gz ./*.pkg.tar.zst PKGBUILD > SHA256SUMS)
ls -la "$out"

cat > /tmp/notes.md <<EOF
RBiPlaneDE $v, built from ${GITHUB_SHA::7}.

**Install:** download \`$name.tar.gz\`, unpack it and run \`./install.sh --apply auto\`.

**Arch Linux and CachyOS:** \`sudo pacman -U $name-1-any.pkg.tar.zst\`, then \`rbiplane apply auto\`.
\`PKGBUILD\` builds the same package from the tarball.

The previews System Settings shows for the Global Themes and the login screen are screenshots of this
build running in Plasma in CI. Everything else is in the [wiki](https://github.com/${GITHUB_REPOSITORY}/wiki).
EOF

gh release create "v$v" "$out"/*.tar.gz "$out"/*.pkg.tar.zst "$out/PKGBUILD" "$out/SHA256SUMS" \
    --repo "$GITHUB_REPOSITORY" --title "RBiPlaneDE $v" --notes-file /tmp/notes.md --target "$GITHUB_SHA"
