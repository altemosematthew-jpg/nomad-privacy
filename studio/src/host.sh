#!/bin/bash
# Puts finished files on this month's media branch and prints their public links.   usage: bash studio/src/host.sh file1 [file2 ...]
set -e; F=(); for f in "$@"; do F+=("$(realpath "$f")"); done; cd "$(dirname "$0")/../.."; B=gilded-ticker-media-$(TZ=America/Chicago date +%Y-%m); D=$(TZ=America/Chicago date +%d)
export GIT_INDEX_FILE=$(mktemp -u); P=""; if git ls-remote --exit-code --heads origin $B >/dev/null 2>&1; then git fetch -q --depth 1 --filter=blob:none origin $B; P=$(git rev-parse FETCH_HEAD); git read-tree $P; else git read-tree --empty; fi; export GIT_AUTHOR_NAME=Claude GIT_AUTHOR_EMAIL=noreply@anthropic.com GIT_COMMITTER_NAME=Claude GIT_COMMITTER_EMAIL=noreply@anthropic.com
N=(); for f in "${F[@]}"; do n="$D/$(basename "$f" | tr ' ' '-')"; git update-index --add --cacheinfo 100644,$(git hash-object -w "$f"),"$n"; N+=("$n"); done
C=$(git commit-tree $(git write-tree) ${P:+-p $P} -m "Media for $(TZ=America/Chicago date +%F)"); rm -f "$GIT_INDEX_FILE"; git push -q origin $C:refs/heads/$B
R=$(git remote get-url origin | sed -E 's#.*github.com[:/]##; s#\.git$##; s#.*/git/##'); for n in "${N[@]}"; do u="https://raw.githubusercontent.com/$R/$C/$n"; echo "$u  ($(curl -s -o /dev/null -w '%{http_code}' -r 0-99 "$u"))"; done
