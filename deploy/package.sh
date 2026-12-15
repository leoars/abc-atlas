#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 tools/build.py
COPYFILE_DISABLE=1 tar --no-xattrs -czf "${1:?informe o arquivo de destino}" --exclude=.DS_Store index.html support.html privacy.html style.css robots.txt sitemap.xml assets en de es fr ja ko it
