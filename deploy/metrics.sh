#!/usr/bin/env bash
set -euo pipefail
[[ $1 == abcatlas && $# -le 2 && ( -z ${2:-} || ${2:-} == --aplicar ) ]] || exit 2
base=/srv/abcatlas
unit=abcatlas-counter.service
test -d "$base/config"
runuser -u abcatlas -- test -w "$base/dados"
python3 -I -c 'import sqlite3,http.server; compile(open("counter.py").read(),"counter.py","exec")'
if ! systemctl is-active --quiet "$unit"; then
  python3 -I -c 'import socket; socket.socket().bind(("127.0.0.1",3600))'
fi
sha256sum counter.py "$unit"
if [[ ${2:-} != --aplicar ]]; then echo "Prévia abcatlas 127.0.0.1:3600"; exit 0; fi
save=$PWD
for file in "$base/config/counter.py" "/etc/systemd/system/$unit"; do
  if [[ -f "$file" ]]; then cp -p "$file" "$save/$(basename "$file").previous"; fi
done
install -o root -g abcatlas -m 0640 counter.py "$base/config/counter.py"
install -m 0644 "$unit" "/etc/systemd/system/$unit"
systemctl daemon-reload
systemctl enable "$unit"
systemctl restart "$unit"
for i in {1..10}; do
  if [[ $(curl --max-time 2 -s -o /dev/null -w '%{http_code}' -X POST http://127.0.0.1:3600/events/check) == 400 ]]; then echo OK; exit 0; fi
  sleep 1
done
systemctl disable --now "$unit"
if [[ -f "$unit.previous" ]]; then
  cp -p "$unit.previous" "/etc/systemd/system/$unit"
  cp -p counter.py.previous "$base/config/counter.py"
  systemctl daemon-reload
  systemctl enable --now "$unit"
else
  rm -f "/etc/systemd/system/$unit" "$base/config/counter.py"
  systemctl daemon-reload
fi
exit 1
