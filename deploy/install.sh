#!/usr/bin/env bash
set -euo pipefail
[[ $1 == abcatlas && $# -le 2 && ( -z ${2:-} || ${2:-} == --aplicar ) ]] || exit 2
base=/srv/abcatlas
test -d "$base/versoes"
id abcatlas >/dev/null
python3 -I - <<'PY'
import tarfile,pathlib
with tarfile.open('site.tar.gz') as f:
    for item in f:
        p=pathlib.PurePosixPath(item.name)
        if p.is_absolute() or '..' in p.parts or not (item.isfile() or item.isdir()):
            raise ValueError(item.name)
    for name in ['index.html','support.html','privacy.html','assets/site.css','assets/quiz.js','sitemap.xml']:
        assert f.getmember(name).size > 0
PY
release="$base/versoes/$(sha256sum site.tar.gz | cut -c1-16)"
echo "Versão: $release"
if [[ ${2:-} != --aplicar ]]; then echo "Prévia, sem alteração"; exit 0; fi
if [[ ! -d $release ]]; then
    stage=$(mktemp -d "$base/versoes/.novo.XXXXXXXX")
    tar -xzf site.tar.gz --no-same-owner --no-same-permissions -C "$stage"
    chmod -R u=rwX,go=rX "$stage"
    mv -T "$stage" "$release"
fi
runuser -u caddy -- test -r "$release/index.html"
ln -s "$release" "$base/.app-$$"
mv -Tf "$base/.app-$$" "$base/app"
readlink "$base/app"
