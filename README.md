# What Else Can Fool Deep Learning? — 徹底解説サイト

Mahmoud Afifi & Michael S. Brown（ICCV 2019 / `arXiv:1912.06960`）の論文
**"What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance"**
を、カメラ ISP パイプライン図解とインタラクティブなホワイトバランス誤差シミュレータ付きで解説する静的技術解説サイトです。

- **公開ページ**: https://researchnote.org/wb-fool-dl/
- **原論文**: https://arxiv.org/abs/1912.06960
- **公式データ拡張実装**: https://github.com/mahmoudnafifi/WB_color_augmenter

## ビルド方法

```bash
python3 build_site.py
```

`public/index.html` が生成されます。
