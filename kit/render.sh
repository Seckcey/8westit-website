#!/usr/bin/env bash
# Render the website worktree on Coastline through Apache (with .htaccess) and fetch the results.
#   render.sh <label> [page,page,...] [shots|measure|both]   (default: both)
# Ships the worktree as git would store it (LF, committed + uncommitted + untracked) to site-work on Coastline,
# serves it from httpd:2.4 in a loopback-only container, runs shoot.cjs and/or measure.cjs from the Playwright
# image inside the same network namespace, then copies shots and metrics to scratchpad/website-shots/<label>.
set -euo pipefail
LABEL=${1:?label}; ONLY=${2:-}; MODE=${3:-both}
WT=/d/projects/_worktrees/claude/website-signup-layout/8westit-website
K=/srv/8west/testing/claude-website-render-20261031
SP="/c/Users/FRANKG~1/AppData/Local/Temp/claude/C--Users-FrankGonzalez--claude-spares-spare-M42igL/172962e0-37a2-4589-8529-221c02877dd2/scratchpad"
cd "$WT"
idx=$(mktemp -u); GIT_INDEX_FILE="$idx" git read-tree HEAD; GIT_INDEX_FILE="$idx" git add -A; tree=$(GIT_INDEX_FILE="$idx" git write-tree); rm -f "$idx"
# The render copy drops only the force-HTTPS redirect (no TLS on the loopback server); every other .htaccess rule applies.
git -c core.autocrlf=false archive --format=tar "$tree" | ssh coastline "rm -rf $K/site-work && mkdir -p $K/site-work && tar -xf - -C $K/site-work && sed -i '/# Force HTTPS/,+2d' $K/site-work/.htaccess"
ssh coastline "set -e; cd $K; name=sf-web-$$; rm -rf shots/$LABEL; mkdir -p shots/$LABEL
docker run -d --rm --name \$name --network none -v $K/site-work:/usr/local/apache2/htdocs:ro -v $K/httpd.conf:/usr/local/apache2/conf/httpd.conf:ro httpd:2.4 >/dev/null
trap 'docker rm -f \$name >/dev/null 2>&1 || true' EXIT
run() { docker run --rm --network container:\$name --user \$(id -u):\$(id -g) -e HOME=/tmp -e BASE=http://127.0.0.1 -e OUT=/shots/$LABEL -e ONLY='$ONLY' \
  -v $K/fonts:/fonts:ro -v $K/shots:/shots -v $K/kit:/kit:ro --entrypoint node claude-pw-php:1.62.0 \"\$1\" < /dev/null; }
sleep 1
[ '$MODE' = measure ] || run /kit/shoot.cjs
[ '$MODE' = shots ] || run /kit/measure.cjs"
mkdir -p "$SP/website-shots"; rm -rf "$SP/website-shots/$LABEL"
ssh coastline "cd $K/shots && tar -c $LABEL" | tar -x -C "$SP/website-shots"
echo "rendered tree $tree -> $SP/website-shots/$LABEL ($(ls "$SP/website-shots/$LABEL" | wc -l) files)"
