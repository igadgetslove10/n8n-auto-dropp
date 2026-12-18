#!/usr/bin/env bash
# Backup completo de n8n (workflows + DB + encryption key + config de Docker).
#
# Uso (Git Bash):  bash scripts/security/backup-n8n.sh ["C:/ruta/destino"]
# Destino por defecto: C:/Users/ceehv/Desktop/MI AGENTE/backups (FUERA del repo).
#
# El backup CONTIENE SECRETOS: la encryption key junto con la DB descifra todas
# las credenciales. Nunca lo guardes dentro del repo ni lo subas a la nube sin cifrar.
# Este script no imprime ningun secreto.
set -euo pipefail
export MSYS_NO_PATHCONV=1

CONTAINER=${CONTAINER:-n8n}
DEST_ROOT=${1:-"C:/Users/ceehv/Desktop/MI AGENTE/backups"}
TS=$(date +%Y%m%d_%H%M)
B="$DEST_ROOT/n8n_full_$TS"
W=$(cygpath -w "$B" 2>/dev/null || echo "$B")

mkdir -p "$B"/{workflows,database,config,credentials}

docker exec "$CONTAINER" sh -c 'rm -rf /tmp/bk && mkdir -p /tmp/bk/wf &&
  n8n export:workflow --all --separate --output=/tmp/bk/wf/ >/dev/null 2>&1 &&
  n8n export:credentials --all --output=/tmp/bk/credentials_encrypted.json >/dev/null 2>&1'

# Copia consistente de SQLite (incluye lo pendiente en el WAL) con el modulo sqlite3 de n8n.
SQLITE_DIR=$(docker exec "$CONTAINER" sh -c 'dirname "$(find /usr/local/lib/node_modules/n8n/node_modules/.pnpm -maxdepth 3 -type d -name sqlite3 -path "*node_modules/sqlite3" | head -1)"')
docker exec -w "$SQLITE_DIR" "$CONTAINER" node -e "
const s=require('sqlite3');const db=new s.Database('/home/node/.n8n/database.sqlite',s.OPEN_READONLY);
db.run(\"VACUUM INTO '/tmp/bk/database.sqlite'\",e=>{if(e){console.error(e.message);process.exit(1)}
const c=new s.Database('/tmp/bk/database.sqlite',s.OPEN_READONLY);
c.get('PRAGMA integrity_check',(e,r)=>{console.log('integrity_check:',r&&r.integrity_check);c.close();db.close()})});"

docker cp "$CONTAINER:/tmp/bk/wf/." "$W/workflows"
docker cp "$CONTAINER:/tmp/bk/database.sqlite" "$W/database/database.sqlite"
docker cp "$CONTAINER:/tmp/bk/credentials_encrypted.json" "$W/credentials/credentials_encrypted.json"
docker cp "$CONTAINER:/home/node/.n8n/config" "$W/config/n8n_config_ENCRYPTION_KEY.json"
docker inspect "$CONTAINER" > "$B/config/docker_inspect_n8n.json"
docker exec "$CONTAINER" rm -rf /tmp/bk

echo "Backup en: $B"
# Verificacion: todo archivo debe tener tamano > 0
fail=0
for f in config/n8n_config_ENCRYPTION_KEY.json config/docker_inspect_n8n.json database/database.sqlite credentials/credentials_encrypted.json; do
  if [ -s "$B/$f" ]; then printf 'OK   %10s  %s\n' "$(stat -c %s "$B/$f")" "$f"; else echo "FAIL $f"; fail=1; fi
done
n=$(find "$B/workflows" -name '*.json' -size +0 | wc -l)
echo "workflows: $n archivos"
[ "$n" -gt 0 ] || fail=1
exit $fail
