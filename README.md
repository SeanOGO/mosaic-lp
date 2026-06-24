# Happy Note Mosaic — Landing Page

静的 HTML のランディングページ（本番: https://mosaic-lp.vercel.app/）。

## 構成

- `index.html` / `en/index.html` — トップ（JA/EN）
- `style.css` — 共通スタイル
- `assets/` — モザイク画像・凡例・ファビコン等
- `corporate.html`, `history.html`, `faq.html` 等 — サブページ

## デプロイ

```bash
cd mosaic-lp
npx vercel@48.0.0 --prod --yes
```

Vercel プロジェクトは `seanogos-projects/mosaic-lp`（CLI 連携済み）。

## 正本の位置

DevLab 内: `10_Projects/260519_ハッピーノート_モザイク/mosaic-lp/`  
生成スクリプト・凡例 PNG は親フォルダ（`260519_凡例生成.py` 等）を参照。
