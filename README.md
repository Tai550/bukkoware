# bukkoware

## 洗練された
# ぶっ壊れ
デザイン。

写真一枚、
どーん。

文字は
そろえない。

大きさ、
バラバラ。
角度も、
バラバラ。

キーワードは
縦に
落とす。

背後に
漢字ひとつ、
薄く大きく。

でも、
読める。
切れない。
そこだけは
壊さない。

AIが読んで
再現できる。
決まりは
DESIGN.mdに
全部ある。

![生成例](examples/sample-output.png)

## AIに読ませるデザイン

このリポジトリは、AIが読んで再現できる形でデザインを配る実験です。

- [DESIGN.md](DESIGN.md) — デザインの決まりの正本（AI向け）。AIエージェントにこのファイルを読ませれば、同じ型の画像を作れます
- `bukkoware.py` — 設定JSONから画像を描く生成器
- `examples/sample.json` — 設定の手本（上の生成例の設定そのもの）

## 使い方

```bash
pip install pillow
python3 bukkoware.py examples/sample.json output.png
```

フォントは Noto Sans CJK などのゴシック体を自動で探します。見つからない環境では、環境変数 `BUKKOWARE_FONT_BOLD` / `BUKKOWARE_FONT_REGULAR` にフォントファイルのパスを指定してください。

設定JSONの項目:

| 項目 | 内容 |
| --- | --- |
| `bg` | 背景写真のパス（全面に敷き、1080×1920へ切り抜く） |
| `badge_lines` | 左上の赤丸バッジに入れる行 |
| `ghost` | 背後に薄く置く漢字1文字 |
| `fragments` | タイトル断片。各 `{text, size, x, y, angle, color}` |
| `vertical` | 右端の縦書きキーワード `{text, size, x, y, angle, color}` |
| `edge_text` | 左端に縦に流す短い文 `{text, size, x, y}` |
| `lines` | 下部の本文行。各 `{text, size, x, y, angle, color, bold}` |

色は `white` / `gray` / `red` / `yellow` / `navy` の色名か、`"#FF8800"` のような16進数、`[255, 136, 0]` のようなRGB配列で指定できます。バッジの色は `badge_color` / `badge_text_color`、透かしの色は `ghost_color` で変えられます。

## デザインの要点

- 土台は写真一枚を全面に敷く
- フォントはゴシック太字
- タイトルは断片に分け、いちばん言いたい断片を特大にする
- キーワードは右端に縦書き（赤）
- 背後に漢字1文字の透かし
- 左上に赤丸バッジ
- 本文は短く、例は1つ
- 誘導文は入れない
- 崩すのは配置だけ。文字の切れと、読めない重なりは作らない

詳しい決まりは [DESIGN.md](DESIGN.md) にあります。

## ライセンス

MIT License（LICENSE参照）。
サンプルの背景写真はAI生成画像です。
フォント自体は含みません（Noto Sans CJK は SIL Open Font License 1.1）。
