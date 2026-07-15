#!/usr/bin/env bash
# 三橋さん（susumu3）の mosaic-lp PR を監視し、到着時にホバー検証メモを出す
set -euo pipefail
REPO="${REPO:-SeanOGO/mosaic-lp}"
AUTHOR="${AUTHOR:-susumu3}"
INTERVAL_SEC="${INTERVAL_SEC:-300}"
OUT="${OUT:-/Users/apple/Documents/DevLab/10_Projects/CIID_Desk/KB/260715_三橋PR到着ログ.md}"

echo "Watching PRs from @$AUTHOR on $REPO (every ${INTERVAL_SEC}s)"
while true; do
  json=$(gh api "repos/${REPO}/pulls?state=open&per_page=20" 2>/dev/null || echo '[]')
  hit=$(printf '%s' "$json" | python3 -c "
import json,sys
data=json.load(sys.stdin)
for p in data:
  if p.get('user',{}).get('login')=='$AUTHOR':
    print(p['number'], p['html_url'], p['title']); break
" || true)
  if [ -n "$hit" ]; then
    num=$(echo "$hit" | awk '{print $1}')
    url=$(echo "$hit" | awk '{print $2}')
    title=$(echo "$hit" | cut -d' ' -f3-)
    {
      echo "# 三橋 PR 到着"
      echo
      echo "検知: $(date '+%Y-%m-%d %H:%M:%S %z')"
      echo
      echo "| 項目 | 値 |"
      echo "|------|-----|"
      echo "| PR | #$num |"
      echo "| URL | $url |"
      echo "| title | $title |"
      echo
      echo "次: GitHub Actions \`pr-hover-check\` の結果を確認 → Sean 判断"
    } > "$OUT"
    echo "DETECTED: $hit"
    echo "Wrote $OUT"
    # macOS 通知（任意）
    osascript -e "display notification \"mosaic-lp PR #$num from $AUTHOR\" with title \"CIID PR 待機\"" 2>/dev/null || true
    exit 0
  fi
  sleep "$INTERVAL_SEC"
done
