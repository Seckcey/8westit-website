#!/usr/bin/env bash
# Deploy 8westit.com. This is the one deploy path; README_DEPLOYMENT.md explains it.
#
#   bash deploy/deploy.sh               ship the newest merged code (origin/main)
#   bash deploy/deploy.sh <commit>      ship a commit that is already on main
#   bash deploy/deploy.sh --check       show what would change on the server; change nothing
#   bash deploy/deploy.sh --rollback    switch back to the release that was live before the last deploy
#
# Run it from Git Bash in a clone of this repo. It reaches the server through the `milepost-ec2` SSH
# alias; DEPLOY_HOST picks another host and DEPLOY_SSH_CONFIG points ssh/scp at another config file.
# The server always runs origin/main's copy of this script (DEPLOY_LOCAL_SCRIPT=1 runs this checkout's).
#
# The public files in PUBLIC_PATHS ship into a new release folder that starts as a copy of the live one,
# so server-only files (metrics_history.php, the private inquiry code) carry over. Changed files keep the
# owner and permissions of the files they replace; new ones copy their neighbours. The site switches to
# the new folder in one step, the contact form's PHP runtime reloads, and the real HTTPS pages are
# checked. If a check fails, the site switches straight back. Nothing is ever deleted from a release.
# A commit that contains deploy/PUBLICATION_HOLD is refused: read that file.
set -euo pipefail
umask 077
export LC_ALL=C

SITE=8westit.com
SITE_ROOT=/srv/8west/www/8westit.com
RUNTIME_UNIT=8west-php-website.service   # runs api/inquiries.php; reloaded after the switch
READER=www-data                          # Apache serves the files, so it must be able to read them
PHP_USER=eightwest-website               # the runtime's user, which must be able to read the PHP files
CHECK_PAGES=(/ /8-west-it-365/ /pricing.html /blog/)
CHECK_TEXT='8 West IT'
# Everything that ships, from the repo root into the release's public/ folder. Nothing else ever does.
PUBLIC_PATHS=(
  .htaccess 404.html index.html robots.txt sitemap.xml site.webmanifest site-365.webmanifest
  pricing.html privacy.html service-area.html services.html signin.html
  business-it.html thank-you.html business-it.css business-it.js
  styles.css site.css script.js analytics.js westy.css westy.js signup.css app-pages.css central.css plenipo.css
  automation.css automation-theme.css automation.js automation-data.js api/inquiries.php
  start-here/index.html business-signup/index.html family-signup/index.html central/index.html
  plenipo/index.html 8-west-id/index.html milepost/index.html coastmark/index.html safeharbor/index.html
  logbook/index.html cloudline/index.html control-panel/index.html 8-west-it-365/index.html trail/index.html
  assets blog/index.html blog/blog.js blog/posts.json blog/rss.xml blog/posts
)

die() { printf 'deploy: %s\n' "$*" >&2; exit 1; }

# On your computer: pack the public files straight from git and hand them to the server.
run_local() {
  local mode=deploy target='' repo host sha=none remote rc=0 p present=()
  local ssh=(ssh -o BatchMode=yes) scp=(scp -q -o BatchMode=yes)
  while (( $# )); do
    case "$1" in
      --check) mode=check ;;
      --rollback) mode=rollback ;;
      -h|--help) sed -n '2,18p' "${BASH_SOURCE[0]}"; exit 0 ;;
      -*) die "unknown option: $1 (try --help)" ;;
      *) [[ -z "$target" ]] || die 'give at most one commit'; target="$1" ;;
    esac
    shift
  done
  [[ "$mode" != rollback || -z "$target" ]] || die '--rollback takes no commit'
  repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
  host="${DEPLOY_HOST:-milepost-ec2}"
  if [[ -n "${DEPLOY_SSH_CONFIG:-}" ]]; then ssh+=(-F "$DEPLOY_SSH_CONFIG"); scp+=(-F "$DEPLOY_SSH_CONFIG"); fi
  WORK="$(mktemp -d)"
  trap 'rm -rf -- "$WORK"' EXIT

  git -C "$repo" fetch --quiet origin main
  if [[ "${DEPLOY_LOCAL_SCRIPT:-}" == 1 ]]; then
    echo "==> Using this checkout's deploy.sh, not origin/main's (DEPLOY_LOCAL_SCRIPT=1)"
    tr -d '\r' < "${BASH_SOURCE[0]}" > "$WORK/deploy.sh"   # a Windows checkout may carry CRLF endings
  else
    git -C "$repo" show origin/main:deploy/deploy.sh > "$WORK/deploy.sh" 2> /dev/null \
      || die 'origin/main has no deploy/deploy.sh'
  fi

  if [[ "$mode" != rollback ]]; then
    sha="$(git -C "$repo" rev-parse --verify --quiet "${target:-origin/main}^{commit}")" \
      || die "unknown commit: ${target:-origin/main}"
    git -C "$repo" merge-base --is-ancestor "$sha" origin/main \
      || die "${sha:0:12} is not on main; only merged code is deployed"
    if git -C "$repo" cat-file -e "$sha:deploy/PUBLICATION_HOLD" 2> /dev/null; then
      git -C "$repo" show "$sha:deploy/PUBLICATION_HOLD" >&2
      [[ "$mode" == check ]] || die "${sha:0:12} is on publication hold (deploy/PUBLICATION_HOLD); nothing was sent"
      echo '==> On publication hold: checking only'
    fi
    for p in "${PUBLIC_PATHS[@]}"; do
      if git -C "$repo" cat-file -e "$sha:$p" 2> /dev/null; then present+=("$p"); else echo "==> Not in ${sha:0:12}, skipped: $p"; fi
    done
    (( ${#present[@]} )) || die "none of the public files exist in ${sha:0:12}"
    echo "==> Packing $SITE ${sha:0:12} from git"
    git -C "$repo" -c core.autocrlf=false -c core.eol=lf archive --format=tar.gz "$sha" -- "${present[@]}" \
      > "$WORK/release.tar.gz"
  fi

  remote="$("${ssh[@]}" "$host" "mktemp -d /tmp/deploy-website.XXXXXXXX")" || die "cannot reach $host"
  "${scp[@]}" "$WORK"/* "$host:$remote/"
  "${ssh[@]}" "$host" "sudo bash $remote/deploy.sh --on-server $mode $sha $remote" || rc=$?
  if (( rc == 255 )); then
    echo "deploy: lost contact with $host before the deploy reported back; run 'bash deploy/deploy.sh --check'" >&2
    echo "deploy: in a minute to see which release is live." >&2
  fi
  exit "$rc"
}

# On the server, as root. Messages go to the screen and to $STATE_DIR/last-run.log.
STATE_DIR="$SITE_ROOT/deploy-state"
RELEASES="$SITE_ROOT/releases"
CURRENT="$SITE_ROOT/current"
say() { printf '%s\n' "$*" >> "$STATE_DIR/last-run.log"; printf '%s\n' "$*" 2> /dev/null || true; }
fail() { say "FAILED: $*"; exit 1; }
record() { printf '%s %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*" >> "$STATE_DIR/history.log"; }

run_server() {
  local mode="$1" sha="$2" upload="$3" f
  [[ $EUID -eq 0 ]] || die 'the server half must run as root'
  [[ "$upload" =~ ^/tmp/deploy-website\.[A-Za-z0-9]{8}$ && -d "$upload" && ! -L "$upload" ]] \
    || die "unexpected upload folder: $upload"
  UPLOAD="$upload"
  trap 'rm -rf -- "$UPLOAD"' EXIT
  exec 8> /run/lock/8west-deploy.lock
  flock -n 8 || die 'another deploy is running on this server; try again in a minute'
  if [[ ! -d "$STATE_DIR" ]]; then install -d -m 0700 "$STATE_DIR"; fi
  : > "$STATE_DIR/last-run.log"
  for f in /var/lib/8west-cold-window/website.active /var/lib/8west-cold-window/suite.active; do
    [[ ! -e "$f" ]] || fail "a cold-window operation is still open ($f); finish or close it first"
  done
  [[ -L "$CURRENT" ]] || fail "$CURRENT is not the release link"
  LIVE="$(readlink -f "$CURRENT")"
  [[ "$LIVE" == "$RELEASES"/* && -d "$LIVE/public" ]] || fail "$CURRENT points at $LIVE, not at a release folder"
  case "$mode" in
    check) server_check "$sha" ;;
    deploy) server_deploy "$sha" ;;
    rollback) server_rollback ;;
    *) fail "unknown mode: $mode" ;;
  esac
}

server_check() {
  say "Live release:   ${LIVE##*/} ($(live_version))"
  if [[ "$1" != none ]]; then
    say "Target version: $1"
    make_plan
    report_plan
  fi
  if healthy; then say 'Site check right now: passing'; else say 'Site check right now: FAILING'; fi
  say "Contact form endpoint answers: $(api_status)"
  say "Free space: $(df -h --output=avail "$SITE_ROOT" | tail -n 1 | tr -d ' ')"
  say 'Nothing was changed.'
}

server_deploy() {
  local sha="$1" rel next
  make_plan
  say "Deploying $SITE ${sha:0:12} (live now: ${LIVE##*/})"
  report_plan
  if [[ ! -s "$PLAN/changed" && ! -s "$PLAN/added" ]]; then
    say 'The live release already has exactly these files.'
    printf '%s\n' "$sha" > "$STATE_DIR/current.sha"
    return 0
  fi
  rel="deploy-$(date -u +%Y%m%dT%H%M%SZ)-${sha:0:12}"
  next="$RELEASES/$rel"
  [[ ! -e "$next" && ! -e "$next.partial" ]] || fail "$next already exists"
  say "Copying the live release to $rel"
  cp -a -- "$LIVE" "$next.partial"
  refresh_identity "$next.partial" "$sha"
  apply_files "$next.partial/public"
  verify_files "$next.partial/public" || { rm -rf -- "$next.partial"; fail 'the new files did not pass the read and PHP syntax check'; }
  mv -T -- "$next.partial" "$next"
  printf '%s\n' "$LIVE" > "$STATE_DIR/previous"
  switch_to "$next"
  if wait_healthy; then
    printf '%s\n' "$sha" > "$STATE_DIR/current.sha"
    record "deployed ${LIVE##*/} -> $rel"
    prune_releases "$next" "$LIVE"
    say "Live: https://$SITE (${sha:0:12}, release $rel). The previous release stays in $RELEASES."
  else
    say "The new release failed its check. Switching back to ${LIVE##*/}."
    switch_to "$LIVE"
    rm -f -- "$STATE_DIR/previous"
    record "FAILED ${LIVE##*/} -> $rel (check failed; switched back)"
    if wait_healthy; then say 'The previous release is live again.'; else say "WARNING: https://$SITE fails its check on the previous release too. Look at it now."; fi
    exit 1
  fi
}

server_rollback() {
  local prev
  [[ -f "$STATE_DIR/previous" ]] || fail 'there is no deploy to roll back'
  prev="$(cat "$STATE_DIR/previous")"
  [[ "$prev" == "$RELEASES"/* && -d "$prev/public" ]] || fail "the previous release $prev is gone"
  say "Switching $SITE back from ${LIVE##*/} to ${prev##*/}"
  switch_to "$prev"
  rm -f -- "$STATE_DIR/previous" "$STATE_DIR/current.sha"
  if wait_healthy; then
    record "rolled back ${LIVE##*/} -> ${prev##*/}"
    say "Rolled back. Live: https://$SITE (release ${prev##*/})"
  else
    record "rolled back ${LIVE##*/} -> ${prev##*/}, but the site fails its check"
    fail "rolled back, but https://$SITE fails its check. Look at it now."
  fi
}

# The copy still carries the live release's own record files; make them describe this release instead.
# Rewriting a file in place keeps its owner, mode and ACL.
refresh_identity() { # <new release folder> <sha>
  local r="$1" sha="$2" f
  if [[ -f "$r/DEPLOYED_COMMIT" ]]; then printf '%s\n' "$sha" > "$r/DEPLOYED_COMMIT"; fi
  if [[ -f "$r/REVISION" ]]; then
    if grep -qxE '[0-9a-f]{40}' "$r/REVISION"; then printf '%s\n' "$sha" > "$r/REVISION"; else rm -f -- "$r/REVISION"; fi
  fi
  if [[ -f "$r/PREVIOUS-RELEASE" ]]; then
    if [[ "$(head -c 1 "$r/PREVIOUS-RELEASE")" == / ]]; then f="$LIVE"; else f="${LIVE##*/}"; fi
    printf '%s\n' "$f" > "$r/PREVIOUS-RELEASE"
  fi
  for f in RELEASE-MANIFEST.json release-record.json; do
    if [[ -e "$r/$f" ]]; then rm -f -- "$r/$f"; say "Dropped the copied $f; it described ${LIVE##*/}"; fi
  done
}

make_plan() { # changed and added files, compared with the live release; nothing is ever deleted
  local p
  PLAN="$UPLOAD/plan" STAGE="$UPLOAD/stage"
  install -d -m 0700 "$PLAN" "$STAGE"
  tar -xzf "$UPLOAD/release.tar.gz" -C "$STAGE" --no-same-owner
  if find "$STAGE" -mindepth 1 \( \( ! -type f ! -type d \) -o -name $'*[\n\t\\\\]*' \) -print -quit | grep -q .; then
    fail 'the release holds a link, special file or unusual file name'
  fi
  : > "$PLAN/changed"; : > "$PLAN/added"
  while IFS= read -r p; do
    if [[ ! -e "$LIVE/public/$p" ]]; then
      printf '%s\n' "$p" >> "$PLAN/added"
    elif [[ ! -f "$LIVE/public/$p" || -L "$LIVE/public/$p" ]]; then
      fail "$p is not a plain file on the server; sort that out by hand first"
    elif ! cmp -s -- "$STAGE/$p" "$LIVE/public/$p"; then
      printf '%s\n' "$p" >> "$PLAN/changed"
    fi
  done < <(cd "$STAGE" && find . -type f -printf '%P\n' | sort)
}

report_plan() {
  local kind p n
  say "Files: $(wc -l < "$PLAN/changed") changed, $(wc -l < "$PLAN/added") added (nothing is removed)."
  for kind in changed added; do
    while IFS= read -r p; do say "  $kind  $p"; done < <(head -n 25 "$PLAN/$kind")
    n="$(wc -l < "$PLAN/$kind")"
    if (( n > 25 )); then say "  ... and $((n - 25)) more $kind"; fi
  done
}

copy_meta() { # <reference> <target>: same owner, group, mode and ACL as the reference
  chown --reference="$1" -- "$2"
  chmod --reference="$1" -- "$2"
  getfacl --absolute-names --omit-header -- "$1" | setfacl --set-file=- -- "$2"
}

neighbour_file() { # <dir> <top>: an existing file to copy metadata from (same folder first, then upwards)
  local d="$1" f
  while :; do
    f="$(find "$d" -maxdepth 1 -type f ! -name '*.deploy-tmp' -print -quit)"
    if [[ -n "$f" ]]; then printf '%s\n' "$f"; return 0; fi
    [[ "$d" != "$2" && "$d" == "$2"/* ]] || return 1
    d="${d%/*}"
  done
}

apply_files() { # <public folder of the new release>
  local pub="$1" p dst d ref new_dirs
  while IFS= read -r p; do
    dst="$pub/$p" d="${dst%/*}" new_dirs=()
    while [[ ! -d "$d" ]]; do new_dirs=("$d" "${new_dirs[@]}"); d="${d%/*}"; done
    for d in "${new_dirs[@]}"; do         # top down: each new folder copies the folder it sits in
      mkdir -- "$d"
      copy_meta "${d%/*}" "$d"
    done
    if [[ -f "$dst" ]]; then ref="$dst"; else ref="$(neighbour_file "${dst%/*}" "$pub")" || fail "no file to copy permissions from for $p"; fi
    cp -- "$STAGE/$p" "$dst.deploy-tmp"
    copy_meta "$ref" "$dst.deploy-tmp"
    mv -fT -- "$dst.deploy-tmp" "$dst"
  done < <(cat "$PLAN/changed" "$PLAN/added")
  say 'The changed files are in place in the new release.'
}

verify_files() { # <public folder>: Apache must read every new page, the PHP runtime every PHP file
  local p who
  while IFS= read -r p; do
    who="$READER"
    if [[ "$p" == *.php ]]; then who="$PHP_USER"; fi
    runuser -u "$who" -- test -r "$1/$p" || { say "$who cannot read $p"; return 1; }
    if [[ "$p" == *.php ]] && ! php -l "$1/$p" > /dev/null 2>&1; then say "PHP syntax error in $p"; return 1; fi
  done < <(cat "$PLAN/changed" "$PLAN/added")
}

switch_to() { # <release folder>: one atomic rename, then let the PHP runtime see the new folder
  ln -sfnT -- "$1" "$CURRENT.deploy-new"
  mv -fT -- "$CURRENT.deploy-new" "$CURRENT"
  if systemctl is-active --quiet "$RUNTIME_UNIT"; then systemctl reload "$RUNTIME_UNIT" || say "WARNING: could not reload $RUNTIME_UNIT"; fi
  say "Switched $CURRENT to ${1##*/}"
}

healthy() { # each check page over real HTTPS from this server, with the expected text
  local u page
  for u in "${CHECK_PAGES[@]}"; do
    page="$(curl -fsS --max-time 10 --resolve "$SITE:443:127.0.0.1" "https://$SITE$u" 2> /dev/null)" || return 1
    grep -qF -- "$CHECK_TEXT" <<< "$page" || return 1
  done
}

wait_healthy() {
  local _
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    if healthy; then return 0; fi
    sleep 2
  done
  return 1
}

api_status() { # the contact form endpoint's HTTP status for a plain GET (information only)
  curl -s -o /dev/null -w '%{http_code}' --max-time 10 --resolve "$SITE:443:127.0.0.1" "https://$SITE/api/inquiries.php" || true
}

live_version() {
  local v=''
  if [[ -f "$STATE_DIR/current.sha" ]]; then v="$(tr -d '\n' < "$STATE_DIR/current.sha")"; fi
  [[ "$v" =~ ^[0-9a-f]{40}$ ]] || v='commit not recorded'
  printf '%s\n' "$v"
}

prune_releases() { # keep the ten newest releases this script made; never the live or previous one
  local d
  while IFS= read -r d; do
    if [[ -n "$d" && "$d" != "$1" && "$d" != "$2" ]]; then rm -rf -- "$d"; fi
  done < <(find "$RELEASES" -mindepth 1 -maxdepth 1 -type d -name 'deploy-*-*' | sort | head -n -10)
}

if [[ "${1:-}" == --on-server ]]; then
  shift
  run_server "$@"
else
  run_local "$@"
fi
