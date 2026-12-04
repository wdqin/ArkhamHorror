#!/usr/bin/env bash
# This helper never creates a database, changes an ECS session, or transfers relay ownership.
set -euo pipefail
source_dir=$(cd "$(dirname "$0")" && pwd)
owner_id=ccarenv_b64_Y2NhcmVudl9kZTA4YmEyODg3OWM4MTkxOGNjMjdmNTRjNjY2NDI4Mw
if [[ "${CODEX_ENVIRONMENT_ID:-}" != "$owner_id" ]]; then
    echo 'Only the designated owner can resume services.' >&2
    exit 75
fi
repo=/workspace/ArkhamHorror
run_dir=/workspace/work/arkham-relay
mkdir -p "$run_dir"
cd "$run_dir"
umask 077
exec 9>start.lock
flock -x 9
(cd "$source_dir"; printf '%s\n' '9ba66dff7129c8e57b656219af50a919a9348b172ae6c8378687a886444efe35  codex-https-relay.py' | sha256sum -c -)
check_settings() {
    curl -fsS --max-time 4 -H "Host: $2" "http://127.0.0.1:$1/api/v1/site-settings" 2>/dev/null |
      python3 -c 'import json,sys; sys.exit(not bool(json.load(sys.stdin).get("assetHost")))' 2>/dev/null
}
has_listener() { ss -H -ltn "sport = :$1" | rg -q .; }
wait_settings() {
    for _ in {1..25}; do
        if check_settings "$1" "$2"; then return; fi
        sleep 1
    done
    echo "Settings check failed on port $1 for host $2" >&2; return 1
}
if ! has_listener 5433; then
    # Starting an existing container preserves its attached volume; never call compose up or migrate.
    db=arkham-dev-db-1
    volume=$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/var/lib/postgresql/data"}}{{.Name}}{{end}}{{end}}' "$db")
    [[ -n "$volume" ]] && docker volume inspect "$volume" >/dev/null || { echo 'Existing DB volume unavailable' >&2; exit 1; }
    docker start "$db" >/dev/null
    for _ in {1..40}; do
        if docker exec "$db" pg_isready -q; then break; fi
        sleep 1
    done
    docker exec "$db" pg_isready -q
fi
if ! has_listener 3002; then
    nohup setsid bash "$repo/tmp/cloud-setup/start-api.sh" 9>&- </dev/null >>game-api.log 2>&1 &
fi
wait_settings 3002 localhost
if ! has_listener 3000; then
    (cd "$repo/frontend"; export __VITE_ADDITIONAL_SERVER_ALLOWED_HOSTS=codex-play.arkhorali.xyz
     exec nohup setsid ./node_modules/.bin/vite preview --host 0.0.0.0 --port 3000 --strictPort) 9>&- </dev/null >>game-frontend.log 2>&1 &
fi
wait_settings 3000 codex-play.arkhorali.xyz
if ! pgrep -f '^python3? (-u )?([^ ]*/)?codex-https-relay\.py($| )' >/dev/null; then
    : "${ARKHAM_RELAY_TOKEN:?missing relay token}"
    nohup setsid flock -n "$run_dir/relay.lock" python3 -u "$source_dir/codex-https-relay.py" 9>&- </dev/null >>relay-current.log 2>&1 &
fi
echo 'Local game ready for codex-play.arkhorali.xyz'
