#!/usr/bin/env bash
# susumu3 の mosaic-lp main 直 push を監視
set -euo pipefail
REPO="${REPO:-SeanOGO/mosaic-lp}"
AUTHOR="${AUTHOR:-susumu3}"
INTERVAL_SEC="${INTERVAL_SEC:-300}"
OUT="${OUT:-/Users/apple/Documents/DevLab/10_Projects/CIID_Desk/KB/260717_三橋main直pushログ.md}"
LAST=""
echo "Watching main commits by @$AUTHOR on $REPO"
while true; do
  sha=$(gh api "repos/${REPO}/commits?sha=main&per_page=5" --jq "[.[]|select(.author.login==\"$AUTHOR\" or .commit.author.name|test(\"三橋|Mitsuhashi|Susumu\";\"i\"))][0].sha" 2>/dev/null || true)
  if [ -n "$sha" ] && [ "$sha" != "null" ] && [ "$sha" != "$LAST" ]; then
    LAST="$sha"
    url="https://github.com/${REPO}/commit/${sha}"
    {
      echo "# 三橋 main 直 push 検知"
      echo
      echo "検知: $(date '+%Y-%m-%d %H:%M:%S %z')"
      echo "| sha | $sha |"
      echo "| url | $url |"
      echo
      echo "次: Actions hover-check / Vercel 本番を確認"
    } > "$OUT"
    osascript -e "display notification \"$sha\" with title \"mosaic-lp main push ($AUTHOR)\"" 2>/dev/null || true
    echo "DETECTED $sha"
  fi
  sleep "$INTERVAL_SEC"
done
