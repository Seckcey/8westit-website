#!/usr/bin/env bash
# Run the website's GitHub "Website checks" job on Coastline against the current worktree (committed +
# uncommitted + untracked, LF as git stores it). Prints each step and CI_EXIT.
set -euo pipefail
WT=/d/projects/_worktrees/claude/website-signup-layout/8westit-website
K=/srv/8west/testing/claude-website-render-20261031
cd "$WT"
idx=$(mktemp -u); GIT_INDEX_FILE="$idx" git read-tree HEAD; GIT_INDEX_FILE="$idx" git add -A; tree=$(GIT_INDEX_FILE="$idx" git write-tree); rm -f "$idx"
git -c core.autocrlf=false archive --format=tar "$tree" | ssh coastline "rm -rf $K/site-ci && mkdir -p $K/site-ci && tar -xf - -C $K/site-ci"
ssh coastline "cd $K && ./run-ci.sh site-ci 2>&1 | grep -E '^(==|FAILED|CI_EXIT|Ran |OK|FAIL|ERROR|Traceback)|Error' | head -60"
