#!/usr/bin/env bash
set -euo pipefail
cd /srv/abcatlas/dados
runuser -u abcatlas -- python3 -I /srv/abcatlas/config/counter.py report
