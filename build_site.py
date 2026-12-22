#!/usr/bin/env python3
"""Build interactive walkthrough site for Afifi & Brown (ICCV 2019):
'What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance'
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
PUB = ROOT / "public"
BASE = "https://researchnote.org/wb-fool-dl/"
REPO_URL = "https://github.com/hikaru0706/wb-fool-dl"
TITLE = "What Else Can Fool Deep Learning? 徹底解説｜ホワイトバランス誤差がディープラーニングを騙す仕組みと多項式データ拡張（ICCV 2019）"
DESC = "Mahmoud Afifi & Michael S. Brown (ICCV 2019, arXiv:1912.06960)『What Else Can Fool Deep Learning?』を徹底解説。カメラ ISP の非線形ホワイトバランス誤差が画像分類・セグメンテーションを破壊する理由、従来の線形 ColorJitter が効かない理由、3×11 多項式 WB データ拡張と前処理をインタラクティブ体験付きで解説。"

E = html.escape

FAQS = [
    (
        "なぜホワイトバランス（色恒常性）のミスだけでディープラーニングの精度が落ちるのですか？",
        "ImageNet や ADE20K のような標準データセットの大半は「正しくホワイトバランス補正された sRGB 画像」で構成されています。ところが実世界のカメラでは自動ホワイトバランス（AWB）が白熱電球（2850K）や日陰（7500K）などで外れると、カメラ ISP の非線形トーンカーブやガンマ補正を通過して画像全体に強い色被りと階調歪みが生じます。人間は色恒常性で容易に補正できますが、DNN は学習分布から大きく外れた色特徴に引きずられ、意図しない敵対的攻撃のように誤分類を起こします。",
    ),
    (
        "PyTorch の標準的な ColorJitter（色調データ拡張）では不十分なのですか？",
        "はい。論文が指摘する核心の一つがここです。一般的な ColorJitter や単純な RGB チャンネルの線形スケーリングは sRGB 空間で対角的な乗算を行うだけですが、実際のカメラのホワイトバランス誤差は『RAW 空間で誤ったゲインを掛けた後に、非線形な色変換行列・トーンカーブ・ガンマ補正・クリッピングを通過した結果』として sRGB に現れます。そのため線形拡張では実カメラの非線形な色歪みを再現できず、WB 誤差に対する耐性が十分に育ちません。",
    ),
    (
        "論文が提案した WB データ拡張（WB Emulator）と前処理はどう違うのですか？",
        "WB データ拡張（WB Color Augmenter）は、実カメラの RAW→sRGB レンダリング対から学習した多項式写像行列（[R, G, B, RG, RB, GB, R², G², B², RGB, 1] の 11 項基底による 3×11 行列）を使い、学習画像を 2850K〜7500K のリアルな誤 WB 状態へ変換してモデル自体を頑健化します。一方、前処理アプローチは推論・学習の前に専用の sRGB ホワイトバランス補正アルゴリズムを通して色被りを中和します。両者は相補的であり、学習可能な状況では多項式 WB 拡張が非常に高い効果を示します。",
    ),
    (
        "2026 年現在の実務（監視カメラ・車載・店舗・産業検査 AI）でも重要な知見ですか？",
        "極めて重要です。近年の Vision Transformer や基盤モデルでも、照明が白熱電球・蛍光灯・LED・太陽光・夜間ナトリウム灯と激しく変わる現場カメラでは、AWB 揺らぎによるドメインシフトが依然として誤検出の主因になります。標準の ColorJitter に加えてカメラ ISP 物理に即した WB 拡張（公式実装 WB_color_augmenter 等）を入れるだけで、追加のアノテーションコストなしに実運用時の精度低下を大きく抑えられます。",
    ),
]


def build():
    PUB.mkdir(parents=True, exist_ok=True)
    og_cand = pathlib.Path.home() / "personal/researchnote/hub/og.png"
    if og_cand.exists():
        shutil.copy2(og_cand, PUB / "og.png")

    ld_article = {
        "@context": "https://schema.org",
        "@type": "TechArticle",
        "headline": TITLE,
        "description": DESC,
        "url": BASE,
        "inLanguage": "ja",
        "datePublished": "2026-12-22",
        "dateModified": "2026-12-22",
        "author": {"@type": "Person", "name": "Hikaru Miyashita", "alternateName": "宮下 晃", "url": "https://researchnote.org/about/"},
        "about": [
            {"@type": "Thing", "name": "Color Constancy"},
            {"@type": "Thing", "name": "White Balance"},
            {"@type": "Thing", "name": "Deep Learning Robustness"},
            {"@type": "Thing", "name": "Computer Vision"},
        ],
    }
    ld_faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in FAQS
        ],
    }

    faq_html = "".join(f"<dt>{E(q)}</dt><dd>{E(a)}</dd>" for q, a in FAQS)

    page = f'''<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(TITLE)}</title>
<meta name="description" content="{E(DESC)}">
<link rel="canonical" href="{BASE}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Research Note">
<meta property="og:title" content="{E(TITLE)}">
<meta property="og:description" content="{E(DESC)}">
<meta property="og:url" content="{BASE}">
<meta property="og:image" content="{BASE}og.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld_article, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(ld_faq, ensure_ascii=False)}</script>
<style>
:root{{
  color-scheme: light;
  --bg:#f4f3ef; --paper:#ffffff; --ink:#1d1d1b; --sub:#5a5852; --line:#dcd9d0;
  --hero-bg:#141821; --accent:#2563eb; --accent-soft:#e6effd;
  --warm:#d97706; --teal:#0f766e; --red:#dc2626;
}}
@media (prefers-color-scheme: dark){{
  :root{{
    color-scheme: dark;
    --bg:#121316; --paper:#1b1d22; --ink:#ecebe7; --sub:#a3a6ad; --line:#2e313a;
    --hero-bg:#0d1017; --accent:#60a5fa; --accent-soft:#1c2940;
    --warm:#fbbf24; --teal:#2dd4bf; --red:#f87171;
  }}
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font-family:"Hiragino Sans","Noto Sans JP","Yu Gothic",system-ui,sans-serif;line-height:1.84;font-size:16px}}
a{{color:var(--accent)}}
code,pre{{font-family:"SFMono-Regular",Menlo,Consolas,"Noto Sans Mono CJK JP",monospace}}
:not(pre)>code{{background:var(--accent-soft);padding:1px 6px;border-radius:4px;font-size:.88em}}
.wrap{{max-width:960px;margin:0 auto;padding:0 20px}}
header.hero{{background:var(--hero-bg);color:#f3f4f6;padding:46px 0 40px;border-bottom:4px solid var(--warm)}}
.eyebrow{{font-size:12.5px;letter-spacing:.11em;color:#fbbf24;margin:0 0 10px;text-transform:uppercase}}
.hero h1{{font-size:clamp(24px,4.5vw,38px);line-height:1.35;margin:0 0 14px}}
.hero .lead{{font-size:16px;max-width:50em;margin:0 0 18px;color:#d1d5db}}
.meta-pills{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}}
.meta-pills span{{font-size:12.5px;padding:3px 10px;border-radius:999px;background:#1f2937;border:1px solid #374151;color:#e5e7eb}}
.hero-links{{display:flex;flex-wrap:wrap;gap:10px}}
.btn{{display:inline-block;padding:8px 16px;border-radius:999px;font-size:14px;font-weight:700;text-decoration:none;border:1px solid #475569;color:#f3f4f6;cursor:pointer;background:transparent}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#fff}}
main{{padding:12px 0 68px}}
section{{margin:46px 0}}
h2{{font-size:22px;line-height:1.45;margin:0 0 14px;padding-top:10px;border-top:3px solid var(--ink)}}
h2 .no{{color:var(--accent);margin-right:.4em}}
h3{{font-size:18px;margin:0 0 8px}}
p{{margin:0 0 .95em}}
ul,ol{{margin:0 0 1em;padding-left:1.35em}}
li{{margin:.35em 0}}
.note{{font-size:13.5px;color:var(--sub)}}
.card{{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:16px 0}}
.callout{{background:var(--paper);border-left:5px solid var(--warm);padding:14px 18px;border-radius:0 10px 10px 0;margin:16px 0}}
.grid2{{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}}
.grid3{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
.svgwrap{{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:16px;overflow-x:auto;margin:16px 0}}
.svgwrap svg{{width:100%;min-width:680px;height:auto;display:block}}
.tblwrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px;margin:16px 0}}
table{{width:100%;border-collapse:collapse;font-size:14px;background:var(--paper)}}
th,td{{border-bottom:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top}}
th{{font-size:12.5px;color:var(--sub);font-weight:700;background:var(--bg)}}
pre.code{{background:#161b22;color:#e6edf3;padding:15px 16px;border-radius:10px;overflow-x:auto;font-size:13px;line-height:1.65;margin:12px 0}}
.mathbox{{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:14px 16px;font-family:"SFMono-Regular",Menlo,Consolas,monospace;font-size:13.5px;overflow-x:auto;margin:12px 0}}
/* Interactive Simulator */
.sim-panel{{background:var(--paper);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:16px 0}}
.sim-controls{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px;align-items:center}}
.sim-controls .lbl{{font-size:13px;font-weight:700;color:var(--sub);margin-right:4px}}
.pillbtn{{border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:999px;padding:6px 13px;font-size:13px;font-weight:700;cursor:pointer;transition:.12s}}
.pillbtn:hover{{border-color:var(--accent)}}
.pillbtn.active{{background:var(--accent);border-color:var(--accent);color:#fff}}
.pillbtn.warm.active{{background:var(--warm);border-color:var(--warm);color:#fff}}
.sim-canvases{{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:12px}}
.sim-box{{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:10px}}
.sim-box h4{{margin:0 0 6px;font-size:13.5px;display:flex;justify-content:space-between;align-items:center;gap:6px}}
.sim-box canvas{{width:100%;height:auto;border-radius:6px;display:block;border:1px solid var(--line)}}
.hist-wrap{{margin-top:8px}}
.sim-metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;margin-top:12px}}
.metric{{background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:9px 12px;font-size:13px}}
.metric b{{display:block;font-size:16px;font-variant-numeric:tabular-nums}}
.cbox{{background:var(--paper);border:1px solid var(--line);border-top:4px solid var(--accent);border-radius:10px;padding:16px 18px}}
.cbox.warm{{border-top-color:var(--warm)}}.cbox.teal{{border-top-color:var(--teal)}}.cbox.red{{border-top-color:var(--red)}}
dl.faq{{margin:0}}dl.faq dt{{font-weight:700;margin-top:16px}}dl.faq dd{{margin:4px 0 0;color:var(--sub)}}
@media(max-width:700px){{.sim-canvases{{grid-template-columns:1fr}}}}
</style>
</head>
<body>
<header class="hero">
  <div class="wrap">
    <p class="eyebrow">ICCV 2019 Paper Walkthrough · Color Constancy &amp; DNN Robustness</p>
    <h1>What Else Can Fool Deep Learning?<br>ホワイトバランス誤差がディープラーニングを騙す仕組みと対策</h1>
    <p class="lead">Mahmoud Afifi &amp; Michael S. Brown（ICCV 2019 / arXiv:1912.06960）の重要論文を徹底解説。悪意ある敵対的ノイズ（Adversarial Perturbation）ではなく、<strong>日常のカメラで普通に起きる「ホワイトバランス（色恒常性）のミス」</strong>だけで、最新 CNN の画像分類・セマンティックセグメンテーションが大きく崩壊する現象と、その物理的原因・多項式データ拡張による解決策をインタラクティブに紐解きます。</p>
    <div class="meta-pills">
      <span>著者：Mahmoud Afifi, Michael S. Brown</span>
      <span>発表：ICCV 2019</span>
      <span>arXiv:1912.06960</span>
      <span>公式実装：WB_color_augmenter</span>
    </div>
    <div class="hero-links">
      <a class="btn primary" href="#sim">WB誤差インタラクティブ体験</a>
      <a class="btn" href="#isp">カメラ ISP の非線形性</a>
      <a class="btn" href="#method">3×11 多項式データ拡張</a>
      <a class="btn" href="#results">実験結果と実務チェックリスト</a>
    </div>
  </div>
</header>

<main class="wrap">

<section id="problem">
  <h2><span class="no">01</span>論文の問い：敵対的ノイズ以外に「何が」DNN を騙すのか？</h2>
  <p>ディープニューラルネットワーク（DNN）の脆弱性研究といえば、人間の目には見えない微小なピクセル摂動を加える <strong>局所的な敵対的攻撃（Local Adversarial Attacks）</strong> や敵対的パッチが主役でした。これに対して Afifi &amp; Brown（ICCV 2019）が突きつけた問いは極めてシンプルかつ実務的です。</p>
  <div class="callout">
    <strong>核心の発見：</strong> 攻撃者がわざわざ細工しなくても、<strong>デジタルカメラの自動ホワイトバランス（AWB / 計算色恒常性）の失敗によって生じる「画像全体の色被り（Global Color Cast）」</strong>だけで、画像分類やセマンティックセグメンテーションの精度が劇的に低下する——いわば<strong>「意図しない自然発生的な敵対的攻撃」</strong>として振る舞う。
  </div>
  <div class="grid2">
    <div class="cbox red">
      <h3>従来の脆弱性研究：局所・悪意ある摂動</h3>
      <ul style="font-size:14.5px">
        <li>画素単位の微小ノイズ（FGSM / PGD）や専用ステッカー</li>
        <li>攻撃者がモデル勾配やクエリを使って意図的に生成</li>
        <li>日常の自然な写真撮影では基本的に発生しない</li>
      </ul>
    </div>
    <div class="cbox warm">
      <h3>本論文の焦点：大域・自然な WB 誤差</h3>
      <ul style="font-size:14.5px">
        <li>照明推定ミス（2850K 白熱電球〜7500K 日陰など）による色被り</li>
        <li>悪意ゼロでも実世界のカメラ撮影で日常的に発生する</li>
        <li>人間は色恒常性で普通に認識できるのに、DNN だけ大きく誤認識する</li>
      </ul>
    </div>
  </div>
</section>

<section id="isp">
  <h2><span class="no">02</span>なぜ「ただの線形色調補正」では説明できないのか？（カメラ ISP の罠）</h2>
  <p>一見すると「ホワイトバランスのズレなら、PyTorch の <code>ColorJitter</code> や RGB チャンネルの定数倍（線形スケーリング）でデータ拡張すれば防げるのでは？」と思えます。しかし論文は、<strong>それがカメラ ISP（Image Signal Processor）の物理構造上、根本的に誤りである</strong>ことを明らかにしました。</p>

  <div class="svgwrap">
    <svg viewBox="0 0 860 225" role="img" aria-label="カメラ ISP パイプラインにおけるホワイトバランス誤差と非線形歪みの発生構造">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L9 5L0 9z" fill="#64748b"/></marker>
        <marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L9 5L0 9z" fill="#dc2626"/></marker>
      </defs>
      <!-- Linear RAW zone -->
      <rect x="10" y="16" width="320" height="148" rx="10" fill="var(--bg)" stroke="#2563eb" stroke-dasharray="5 4" stroke-width="1.5"/>
      <text x="24" y="36" font-size="12" font-weight="700" fill="#2563eb">線形空間（Sensor RAW）</text>
      <!-- Nonlinear ISP zone -->
      <rect x="348" y="16" width="350" height="148" rx="10" fill="var(--bg)" stroke="#d97706" stroke-dasharray="5 4" stroke-width="1.5"/>
      <text x="362" y="36" font-size="12" font-weight="700" fill="#d97706">非線形レンダリング（Camera ISP）</text>

      <!-- Boxes -->
      <rect x="24" y="60" width="122" height="62" rx="8" fill="#1e293b"/>
      <text x="85" y="86" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">センサー RAW</text>
      <text x="85" y="106" text-anchor="middle" font-size="11" fill="#93c5fd">光量に線形比例</text>

      <line x1="146" y1="91" x2="178" y2="91" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

      <rect x="184" y="60" width="132" height="62" rx="8" fill="#dc2626"/>
      <text x="250" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">AWB ゲイン乗算</text>
      <text x="250" y="104" text-anchor="middle" font-size="11" fill="#fecaca">★ここで色温度ミス</text>

      <line x1="316" y1="91" x2="358" y2="91" stroke="#dc2626" stroke-width="2.2" marker-end="url(#arrR)"/>

      <rect x="364" y="60" width="138" height="62" rx="8" fill="#b45309"/>
      <text x="433" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">色変換行列 CCM</text>
      <text x="433" y="104" text-anchor="middle" font-size="11" fill="#fde68a">R・G・B が相互混合</text>

      <line x1="502" y1="91" x2="532" y2="91" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

      <rect x="538" y="60" width="146" height="62" rx="8" fill="#9a3412"/>
      <text x="611" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">トーンカーブ＋ガンマ</text>
      <text x="611" y="104" text-anchor="middle" font-size="11" fill="#fed7aa">非線形圧縮＆クリップ</text>

      <line x1="684" y1="91" x2="718" y2="91" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

      <rect x="724" y="60" width="122" height="62" rx="8" fill="#0f766e"/>
      <text x="785" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">最終 sRGB 画像</text>
      <text x="785" y="104" text-anchor="middle" font-size="11" fill="#99f6e4">DNN への入力</text>

      <!-- Bottom explanation -->
      <text x="430" y="196" text-anchor="middle" font-size="12.5" font-weight="700" fill="#dc2626">AWB ミスが「非線形トーンカーブ＋ガンマ＋飽和クリップ」を通過するため、最終 sRGB 上では線形スケーリングで再現も逆変換もできない！</text>
    </svg>
  </div>
  <p class="note">RAW 段階でのホワイトバランス補正自体は 3×3 対角行列（R/G/B 各チャンネルへのゲイン乗算）ですが、その後にカメラ固有の <strong>Color Correction Matrix（チャンネル間クロストーク）</strong>、<strong>S字トーンマッピング</strong>、<strong>ガンマ符号化（sRGB 曲線）</strong>、<strong>0〜255 クリッピング</strong> が適用されます。その結果、sRGB 画像に焼き付いた WB 誤差は「暗い領域と明るい領域で色ズレの仕方が異なる、チャンネル間が絡み合った非線形歪み」になります。</p>
</section>

<section id="sim">
  <h2><span class="no">03</span>インタラクティブ体験：線形 ColorJitter vs 非線形カメラ ISP（5 色温度プリセット）</h2>
  <p>論文で標準色温度プリセットとして使われる <strong>2850K（白熱電球）・3800K（蛍光灯）・5500K（太陽光・基準）・6500K（曇天）・7500K（日陰）</strong> を切り替え、<strong>「単純な sRGB 線形スケーリング（従来拡張）」</strong> と <strong>「RAW 誤 WB → CCM → 非線形トーンカーブ＆ガンマ（実カメラ ISP 誤差）」</strong> の色歪み・RGB ヒストグラムの違いをリアルタイムで比較できます。</p>

  <div class="sim-panel">
    <div class="sim-controls" id="tempBtns">
      <span class="lbl">誤 WB プリセット：</span>
      <button class="pillbtn warm active" data-k="2850">2850K 白熱電球（青被り）</button>
      <button class="pillbtn warm" data-k="3800">3800K 蛍光灯</button>
      <button class="pillbtn warm" data-k="5500">5500K 太陽光（基準）</button>
      <button class="pillbtn warm" data-k="6500">6500K 曇天（暖色）</button>
      <button class="pillbtn warm" data-k="7500">7500K 日陰（強い橙被り）</button>
    </div>
    <div class="sim-controls" id="modeBtns">
      <span class="lbl">右側の処理方式：</span>
      <button class="pillbtn active" data-mode="isp">実カメラ ISP 非線形 WB 誤差（論文が再現する対象）</button>
      <button class="pillbtn" data-mode="linear">従来の線形 ColorJitter（sRGB 単純乗算）</button>
      <button class="pillbtn" data-mode="polyfix">論文の 3×11 多項式 WB 補正前処理（近似復元）</button>
    </div>

    <div class="sim-canvases">
      <div class="sim-box">
        <h4><span>左：基準 sRGB（5500K 正確な WB）</span><span class="note">DNN 学習分布</span></h4>
        <canvas id="cvBase" width="420" height="250"></canvas>
        <div class="hist-wrap"><canvas id="histBase" width="420" height="68"></canvas></div>
      </div>
      <div class="sim-box">
        <h4><span id="rightTitle">右：実カメラ ISP 非線形 WB 誤差</span><span class="note" id="rightTag">2850K</span></h4>
        <canvas id="cvOut" width="420" height="250"></canvas>
        <div class="hist-wrap"><canvas id="histOut" width="420" height="68"></canvas></div>
      </div>
    </div>

    <div class="sim-metrics" id="simMetrics"></div>
    <p class="note" style="margin:10px 0 0">※左の基準シーンを、内部で逆ガンマ（疑似 RAW）→ 誤 WB ゲイン → CCM クロストーク → S字トーンカーブ＆ガンマ符号化で変換したのが「実カメラ ISP モード」、sRGB 画素値にそのまま線形係数を掛けたのが「線形 ColorJitter モード」です。ヒストグラムのピーク形状と飽和率（0/255 クリップ）の違いに注目してください。</p>
  </div>
</section>

<section id="method">
  <h2><span class="no">04</span>論文が提案した 2 つの解決策：多項式 WB データ拡張 ＆ 前処理</h2>
  <p>Afifi &amp; Brown は、既存の sRGB 画像（RAW データを持たない ImageNet / CIFAR / ADE20K など）のまま DNN に実カメラ並みの WB 耐性を持たせるため、次の 2 つのアプローチを提案・検証しました。</p>

  <div class="card">
    <h3>解決策 ①：物理に即した「多項式 WB データ拡張（WB Color Augmenter）」</h3>
    <p style="font-size:14.5px">カメラ RAW データセットから「正しい WB で現像した sRGB 画像」と「誤った色温度設定（2850K / 3800K / 5500K / 6500K / 7500K 等）やピクチャースタイルで現像した sRGB 画像」の大量ペアを用意し、sRGB 空間上で非線形な変換を近似する <strong>3×11 多項式写像行列 M</strong> を事前学習（最小二乗回帰）しておきます。</p>
    <div class="mathbox">
      φ([R, G, B]) = [R, G, B, R·G, R·B, G·B, R², G², B², R·G·B, 1]ᵀ  ∈ ℝ¹¹<br>
      I_wb = clip( M · φ(I_srgb), 0, 1 )   （M ∈ ℝ³ˣ¹¹：事前計算された写像行列ライブラリからサンプリング）
    </div>
    <ul style="font-size:14.5px">
      <li><strong>2 次項・交差項（RG, RB, GB, R², G², B², RGB）と定数項</strong> により、CCM のチャンネル間クロストークとトーンカーブ／ガンマの非線形歪みを sRGB 画像だけで高速・高精度にエミュレートできる。</li>
      <li>推論時の計算コストは <strong>ゼロ</strong>。学習時のデータ拡張（Data Augmentation）として差し込むだけで、あらゆる CNN / ViT アーキテクチャに適用可能。</li>
      <li>公式実装：<a href="https://github.com/mahmoudnafifi/WB_color_augmenter" target="_blank" rel="noopener">github.com/mahmoudnafifi/WB_color_augmenter</a>（Python / PyTorch・MATLAB 対応）。</li>
    </ul>
  </div>

  <div class="card">
    <h3>解決策 ②：推論・学習前の「sRGB ホワイトバランス補正（前処理）」</h3>
    <p style="font-size:14.5px">学習済みの重みを再学習できないケース（ブラックボックス API や巨大な凍結モデル）では、入力画像を DNN に渡す前に <strong>専用の sRGB ホワイトバランス補正アルゴリズム</strong>（Afifi ら自身の CVPR 2019 手法：入力ヒストグラムから近傍の多項式補正行列を推定して色被りを中和）で前処理します。</p>
    <p class="note" style="margin:0">前処理単体でも大きな回復効果がありますが、誤補正のわずかな残留や推論レイテンシ増があるため、<strong>「再学習できるなら多項式 WB データ拡張、凍結モデルなら WB 補正前処理（または併用）」</strong> が実務上の最適解になります。</p>
  </div>

  <pre class="code"># 概念コード：3×11 多項式基底 φ(I) による WB 写像（Afifi &amp; Brown, ICCV 2019）
import numpy as np

def poly11_features(rgb: np.ndarray) -> np.ndarray:
    """rgb: shape (N, 3) in [0, 1] -> returns (N, 11) polynomial kernel."""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    ones = np.ones_like(r)
    return np.stack([r, g, b, r*g, r*b, g*b, r*r, g*g, b*b, r*g*b, ones], axis=1)

def apply_wb_mapping(img_srgb: np.ndarray, M_3x11: np.ndarray) -> np.ndarray:
    """Apply precomputed camera WB polynomial mapping matrix M (3x11)."""
    h, w, _ = img_srgb.shape
    phi = poly11_features(img_srgb.reshape(-1, 3))
    out = phi @ M_3x11.T
    return np.clip(out, 0.0, 1.0).reshape(h, w, 3)</pre>
</section>

<section id="results">
  <h2><span class="no">05</span>実験設定と評価結果の整理（分類 ＆ セマンティックセグメンテーション）</h2>
  <p>論文では、画像分類（ImageNet・CIFAR-10・CIFAR-100）とセマンティックセグメンテーション（ADE20K）の両タスクで、複数の代表的アーキテクチャ（AlexNet・VGG・GoogLeNet・ResNet 等）に対し、誤った WB レンダリングを施した評価セットで系統的な検証を行いました。</p>

  <div class="tblwrap">
    <table>
      <thead><tr><th>比較軸</th><th>従来の線形 ColorJitter</th><th>WB 補正前処理</th><th>提案：多項式 WB データ拡張</th></tr></thead>
      <tbody>
        <tr><td><b>カメラ ISP 非線形性の再現</b></td><td>×（sRGB 対角スケーリングのみ）</td><td>○（sRGB 非線形補正で中和）</td><td><b>◎（実カメラ対から学習した 3×11 行列）</b></td></tr>
        <tr><td><b>推論時の追加レイテンシ</b></td><td>ゼロ</td><td>あり（補正アルゴリズム分）</td><td><b>ゼロ（学習時のみ適用）</b></td></tr>
        <tr><td><b>凍結モデルへの適用</b></td><td>不可（再学習が必要）</td><td><b>◎（そのまま前段に挿せる）</b></td><td>不可（微調整・再学習が必要）</td></tr>
        <tr><td><b>標準 WB 画像での精度維持</b></td><td>やや低下することあり</td><td>良好</td><td><b>◎（元の正確 WB 精度も維持・向上）</b></td></tr>
        <tr><td><b>論文での主な効果</b></td><td>誤 WB 耐性が不十分</td><td>誤 WB 下での大幅回復</td><td><b>CIFAR-10/100・ADE20K で大幅改善、ImageNet で最大 +6.8% 向上</b></td></tr>
      </tbody>
    </table>
  </div>

  <div class="grid3">
    <div class="cbox">
      <h3>画像分類（ImageNet / CIFAR）</h3>
      <p style="font-size:14.5px">標準データで学習した高精度モデルほど、2850K や 7500K の強い色被りで Top-1 精度が大幅に落ち込む。提案する多項式 WB 拡張を入れて学習・微調整することで、標準データ精度を保ったまま誤 WB テストセットで大きな頑健性を獲得（ImageNet 評価で最大 <strong>+6.8%</strong> 改善）。</p>
    </div>
    <div class="cbox teal">
      <h3>セグメンテーション（ADE20K）</h3>
      <p style="font-size:14.5px">画素単位の分類（Semantic Segmentation）は色手がかりへの依存がさらに強く、誤 WB によって空・床・壁・物体の境界やクラスが広範囲に崩壊する。多項式 WB 拡張と前処理により、シーン解析の mIoU・画素精度が大きく回復。</p>
    </div>
    <div class="cbox warm">
      <h3>なぜ重要だったのか？</h3>
      <p style="font-size:14.5px">「AI の精度を上げる＝より深いネットワークにする」だけでなく、<strong>カメラの光学・ISP 物理を理解して学習データ分布の盲点を埋める</strong>ことが、実世界の精度を劇的に押し上げることを示した象徴的な論文。</p>
    </div>
  </div>
</section>

<section id="practice">
  <h2><span class="no">06</span>2026 年の現場エンジニア向け：実戦チェックリスト</h2>
  <p>監視カメラ・店舗カメラ・車載・ロボティクス・医療／産業検査など「実カメラ映像を DNN に入れる現場」では、本論文の教訓がそのまま効きます。</p>
  <div class="card">
    <ol style="margin:0;padding-left:20px;font-size:14.5px">
      <li style="margin-bottom:7px"><strong>テストセットに「意図的な誤 WB ケース」を混ぜて脆弱性を測る：</strong> 屋内の白熱灯・蛍光灯・LED・窓際の太陽光が混在する現場では、まず検証画像に <code>WB_color_augmenter</code> を掛けて「色温度ズレで精度が何ポイント落ちるか」を測る。</li>
      <li style="margin-bottom:7px"><strong>データ拡張は標準 <code>ColorJitter</code> 任せにしない：</strong> 学習パイプラインに 3×11 多項式 WB 拡張（または RAW 空間での物理的 WB 摂動）を確率的に組み込む。推論コストゼロで耐性が上がる。</li>
      <li style="margin-bottom:7px"><strong>固定カメラ現場なら「カメラ側の AWB 暴走」自体を止める：</strong> 工場検査や卓上監視など照明が制御できる現場では、カメラの AWB を手動固定し、グレーカード校正＋固定色温度で撮る方がモデル学習より安くて確実。</li>
      <li><strong>再学習できない外部モデル（VLM / 凍結検出器）には前処理を挟む：</strong> 強い色被り画像（夜間照明・水中・特殊ライト下）を投げる前に、軽量な sRGB ホワイトバランス補正を前処理として適用する。</li>
    </ol>
  </div>
</section>

<section id="faq">
  <h2><span class="no">07</span>よくある質問 ＆ 原論文・公式リソース</h2>
  <dl class="faq">{faq_html}</dl>
  <div class="card" style="margin-top:20px">
    <h3>一次資料・公式リンク</h3>
    <ul style="font-size:14.5px;margin-bottom:0">
      <li><b>原論文（arXiv）</b>：<a href="https://arxiv.org/abs/1912.06960" target="_blank" rel="noopener">What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance (arXiv:1912.06960)</a></li>
      <li><b>ICCV 2019 Open Access</b>：<a href="https://openaccess.thecvf.com/content_ICCV_2019/html/Afifi_What_Else_Can_Fool_Deep_Learning_Addressing_Color_Constancy_Errors_ICCV_2019_paper.html" target="_blank" rel="noopener">CVF Open Access（ICCV 2019）</a></li>
      <li><b>公式データ拡張コード</b>：<a href="https://github.com/mahmoudnafifi/WB_color_augmenter" target="_blank" rel="noopener">mahmoudnafifi/WB_color_augmenter（GitHub）</a></li>
      <li><b>本解説サイトのソース</b>：<a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL}</a></li>
    </ul>
  </div>
</section>

</main>

<script>
// Interactive Camera ISP vs Linear ColorJitter Simulator (Afifi & Brown ICCV 2019)
const cvBase = document.getElementById('cvBase');
const cvOut = document.getElementById('cvOut');
const histBase = document.getElementById('histBase');
const histOut = document.getElementById('histOut');
const rightTitle = document.getElementById('rightTitle');
const rightTag = document.getElementById('rightTag');
const metricsEl = document.getElementById('simMetrics');

// 5 standard WB preset gain shifts relative to 5500K Daylight (illustrative physical camera gains)
const PRESETS = {{
  2850: {{ label: '2850K 白熱電球（青被り）', gains: [0.64, 0.94, 1.58], ccm: [[1.08,-0.06,-0.02],[-0.04,1.06,-0.02],[0.03,-0.12,1.09]] }},
  3800: {{ label: '3800K 蛍光灯（青緑寄り）', gains: [0.80, 1.03, 1.28], ccm: [[1.04,-0.03,-0.01],[-0.02,1.04,-0.02],[0.01,-0.06,1.05]] }},
  5500: {{ label: '5500K 太陽光（基準）',     gains: [1.00, 1.00, 1.00], ccm: [[1,0,0],[0,1,0],[0,0,1]] }},
  6500: {{ label: '6500K 曇天（やや暖色）',   gains: [1.22, 1.00, 0.80], ccm: [[1.05,-0.03,-0.02],[-0.03,1.04,-0.01],[-0.01,-0.04,1.05]] }},
  7500: {{ label: '7500K 日陰（強い橙被り）', gains: [1.48, 0.98, 0.60], ccm: [[1.10,-0.07,-0.03],[-0.05,1.06,-0.01],[-0.02,-0.08,1.10]] }},
}};

let curK = 2850;
let curMode = 'isp';

function drawScene(ctx, w, h) {{
  // Sky gradient
  const sky = ctx.createLinearGradient(0, 0, 0, h * 0.56);
  sky.addColorStop(0, '#3b82f6');
  sky.addColorStop(1, '#bfdbfe');
  ctx.fillStyle = sky;
  ctx.fillRect(0, 0, w, h * 0.56);
  // White clouds (neutral reference!)
  ctx.fillStyle = '#f8fafc';
  [[82,42,26],[106,38,22],[128,44,18],[292,36,24],[318,34,28],[344,40,20]].forEach(([x,y,r]) => {{
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }});
  // Distant buildings
  ctx.fillStyle = '#cbd5e1'; ctx.fillRect(18, 72, 58, 68);
  ctx.fillStyle = '#94a3b8'; ctx.fillRect(82, 86, 48, 54);
  ctx.fillStyle = '#e2e8f0'; ctx.fillRect(320, 66, 72, 74);
  // Windows
  ctx.fillStyle = '#475569';
  for (let gx = 26; gx < 68; gx += 14) for (let gy = 82; gy < 130; gy += 16) ctx.fillRect(gx, gy, 8, 10);
  for (let gx = 330; gx < 384; gx += 16) for (let gy = 76; gy < 130; gy += 16) ctx.fillRect(gx, gy, 9, 10);
  // Green trees
  ctx.fillStyle = '#78350f'; ctx.fillRect(156, 108, 12, 34); ctx.fillRect(274, 106, 12, 36);
  ctx.fillStyle = '#16a34a'; ctx.beginPath(); ctx.arc(162, 92, 26, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#15803d'; ctx.beginPath(); ctx.arc(280, 90, 28, 0, Math.PI * 2); ctx.fill();
  // Asphalt road + white crosswalk
  ctx.fillStyle = '#334155'; ctx.fillRect(0, 140, w, 110);
  ctx.fillStyle = '#f1f5f9';
  for (let x = 18; x < w; x += 58) ctx.fillRect(x, 212, 34, 12);
  // Yellow taxi
  ctx.fillStyle = '#eab308'; ctx.fillRect(46, 152, 112, 36);
  ctx.fillStyle = '#facc15'; ctx.fillRect(66, 134, 68, 22);
  ctx.fillStyle = '#1e293b'; ctx.fillRect(74, 138, 24, 14); ctx.fillRect(104, 138, 24, 14);
  ctx.fillStyle = '#0f172a';
  ctx.beginPath(); ctx.arc(72, 190, 13, 0, Math.PI * 2); ctx.arc(134, 190, 13, 0, Math.PI * 2); ctx.fill();
  // Red stop sign + Traffic light
  ctx.fillStyle = '#64748b'; ctx.fillRect(204, 108, 6, 76);
  ctx.fillStyle = '#dc2626';
  ctx.beginPath();
  for (let i = 0; i < 8; i++) {{
    const a = (Math.PI / 8) + i * (Math.PI / 4);
    const px = 207 + Math.cos(a) * 20, py = 102 + Math.sin(a) * 20;
    i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
  }}
  ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#ffffff'; ctx.font = 'bold 10px sans-serif'; ctx.textAlign = 'center'; ctx.fillText('STOP', 207, 106);
  // Fruit stand / color checker patches (R, G, B, Y, White, Gray)
  ctx.fillStyle = '#7c2d12'; ctx.fillRect(256, 158, 140, 44);
  const swatches = ['#ef4444','#22c55e','#3b82f6','#facc15','#f8fafc','#94a3b8'];
  swatches.forEach((c, idx) => {{
    ctx.fillStyle = c; ctx.fillRect(264 + idx * 21, 166, 17, 26);
  }});
}}

function srgbToLin(v) {{ return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }}
function linToSrgb(v) {{
  v = Math.max(0, Math.min(1, v));
  return v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;
}}
function sCurve(v) {{
  // Smooth camera S-curve tone mapping in [0, 1]
  v = Math.max(0, Math.min(1, v));
  return 0.18 * v + 0.82 * (v * v * (3 - 2 * v));
}}

function transformPixel(r8, g8, b8, preset, mode) {{
  const r = r8 / 255, g = g8 / 255, b = b8 / 255;
  const [gr, gg, gb] = preset.gains;
  if (mode === 'linear') {{
    return [
      Math.max(0, Math.min(255, Math.round(r * gr * 255))),
      Math.max(0, Math.min(255, Math.round(g * gg * 255))),
      Math.max(0, Math.min(255, Math.round(b * gb * 255))),
    ];
  }}
  // Camera ISP: inverse gamma -> RAW wrong WB gain -> CCM crosstalk -> S-curve -> sRGB gamma
  let lr = srgbToLin(r) * gr;
  let lg = srgbToLin(g) * gg;
  let lb = srgbToLin(b) * gb;
  const m = preset.ccm;
  const cr = m[0][0]*lr + m[0][1]*lg + m[0][2]*lb;
  const cg = m[1][0]*lr + m[1][1]*lg + m[1][2]*lb;
  const cb = m[2][0]*lr + m[2][1]*lg + m[2][2]*lb;
  let or = linToSrgb(sCurve(cr));
  let og = linToSrgb(sCurve(cg));
  let ob = linToSrgb(sCurve(cb));
  if (mode === 'polyfix') {{
    // Approximate polynomial WB neutralization (illustrates recovery minus highlight clip loss)
    const ir = srgbToLin(or) / gr;
    const ig = srgbToLin(og) / gg;
    const ib = srgbToLin(ob) / gb;
    or = linToSrgb(Math.min(1, ir * 0.96 + 0.02));
    og = linToSrgb(Math.min(1, ig * 0.96 + 0.02));
    ob = linToSrgb(Math.min(1, ib * 0.96 + 0.02));
  }}
  return [
    Math.max(0, Math.min(255, Math.round(or * 255))),
    Math.max(0, Math.min(255, Math.round(og * 255))),
    Math.max(0, Math.min(255, Math.round(ob * 255))),
  ];
}}

function drawHist(cv, data) {{
  const ctx = cv.getContext('2d');
  const w = cv.width, h = cv.height;
  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = '#0f172a'; ctx.fillRect(0, 0, w, h);
  const bins = 64;
  const hr = new Uint32Array(bins), hg = new Uint32Array(bins), hb = new Uint32Array(bins);
  for (let i = 0; i < data.length; i += 4) {{
    hr[data[i] >> 2]++; hg[data[i+1] >> 2]++; hb[data[i+2] >> 2]++;
  }}
  let mx = 1;
  for (let i = 1; i < bins - 1; i++) mx = Math.max(mx, hr[i], hg[i], hb[i]);
  [[hr, 'rgba(239,68,68,0.75)'], [hg, 'rgba(34,197,94,0.75)'], [hb, 'rgba(96,165,250,0.8)']].forEach(([arr, col]) => {{
    ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i < bins; i++) {{
      const x = (i / (bins - 1)) * w;
      const y = h - 4 - Math.min(1, arr[i] / mx) * (h - 10);
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }}
    ctx.stroke();
  }});
}}

function renderSim() {{
  const w = cvBase.width, h = cvBase.height;
  const ctxB = cvBase.getContext('2d');
  drawScene(ctxB, w, h);
  const src = ctxB.getImageData(0, 0, w, h);
  drawHist(histBase, src.data);

  const preset = PRESETS[curK];
  const ctxO = cvOut.getContext('2d');
  const dst = ctxO.createImageData(w, h);
  let sumR = 0, sumG = 0, sumB = 0, clipped = 0, mae = 0;
  const nPx = w * h;
  for (let i = 0; i < src.data.length; i += 4) {{
    const [nr, ng, nb] = transformPixel(src.data[i], src.data[i+1], src.data[i+2], preset, curMode);
    dst.data[i] = nr; dst.data[i+1] = ng; dst.data[i+2] = nb; dst.data[i+3] = 255;
    sumR += nr; sumG += ng; sumB += nb;
    if (nr >= 254 || ng >= 254 || nb >= 254) clipped++;
    mae += (Math.abs(nr - src.data[i]) + Math.abs(ng - src.data[i+1]) + Math.abs(nb - src.data[i+2])) / 3;
  }}
  ctxO.putImageData(dst, 0, 0);
  drawHist(histOut, dst.data);

  const modeNames = {{
    isp: '右：実カメラ ISP 非線形 WB 誤差',
    linear: '右：従来の線形 ColorJitter（sRGB 単純乗算）',
    polyfix: '右：論文の WB 補正前処理（近似復元）',
  }};
  rightTitle.textContent = modeNames[curMode];
  rightTag.textContent = preset.label;
  metricsEl.innerHTML = `
    <div class="metric">平均 RGB ズレ（MAE）<b>${{(mae / nPx).toFixed(1)}} / 255</b></div>
    <div class="metric">ハイライト飽和（255 クリップ）<b>${{(100 * clipped / nPx).toFixed(1)}}%</b></div>
    <div class="metric">平均 R / G / B 値<b>${{Math.round(sumR/nPx)}} / ${{Math.round(sumG/nPx)}} / ${{Math.round(sumB/nPx)}}</b></div>
    <div class="metric">適用モード<b>${{curMode === 'isp' ? '非線形 ISP' : (curMode === 'linear' ? '線形乗算' : 'WB 前処理復元')}}</b></div>
  `;
}}

document.querySelectorAll('#tempBtns button').forEach(b => b.onclick = () => {{
  curK = Number(b.dataset.k);
  document.querySelectorAll('#tempBtns button').forEach(x => x.classList.toggle('active', x === b));
  renderSim();
}});
document.querySelectorAll('#modeBtns button').forEach(b => b.onclick = () => {{
  curMode = b.dataset.mode;
  document.querySelectorAll('#modeBtns button').forEach(x => x.classList.toggle('active', x === b));
  renderSim();
}});
renderSim();
</script>
<script async src="https://unei-dash.web.app/pv.js" data-site="researchnote"></script>
</body>
</html>
'''
    (PUB / "index.html").write_text(page, encoding="utf-8")
    print(f"Built {PUB / 'index.html'} ({len(page):,} bytes)")


if __name__ == "__main__":
    build()
