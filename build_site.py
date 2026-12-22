#!/usr/bin/env python3
"""Build interactive walkthrough site for Afifi & Brown (ICCV 2019):
'What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance'
Includes exact chapter-by-chapter walkthrough (Sec. 1-6 + Subsections 4.1-4.5, 5.1-5.4) & Tables 1-5.
"""
import html
import json
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent
PUB = ROOT / "public"
BASE = "https://researchnote.org/wb-fool-dl/"
REPO_URL = "https://github.com/hikaru0706/wb-fool-dl"
TITLE = "What Else Can Fool Deep Learning? 第1章〜第6章 徹底解説｜WB誤差がDNNを騙す仕組みと3×9多項式拡張（ICCV 2019）"
DESC = "Mahmoud Afifi & Michael S. Brown（ICCV 2019 / arXiv:1912.06960）『What Else Can Fool Deep Learning?』を第1章〜第6章・全サブセクション（4.1〜4.5, 5.1〜5.4）・Table 1〜5の実数値まで完全解説。カメラISP非線形WB誤差のインタラクティブ体験付き。"

E = html.escape

CHAPTERS = [
    {
        "id": "ch1",
        "no": "第1章",
        "en": "1. Introduction",
        "ja": "問題提起：なぜ「普通の写真の色被り」が DNN を騙すのか",
        "accent": "red",
        "summary": "従来の敵対的攻撃研究が「局所的な微小摂動（local adversarial attacks）」に集中しているのに対し、本論文は日常のカメラ撮影で普通に発生する「大域的な色被り（global color cast）＝計算色恒常性（ホワイトバランス / WB）の誤り」に焦点を当てる。",
        "points": [
            "<b>Web データセットの暗黙バイアス（WB-biased datasets）：</b> 人間は強く色被りした失敗写真をアップロード前に捨てるため、Web 収集の既存ベンチマークは「ほぼ正しく WB 補正された画像」ばかりに偏っている。",
            "<b>実運用では避けられない WB ミス：</b> 実際のカメラ現場では AWB が外れる場面が必ず起きる。Figure 1 では、同じ写真でも WB が狂うだけで ResNet が <code>Persian cat → carton</code>、<code>Walker Hound → snorkel</code> と誤分類し、RefineNet のセグメンテーションも崩壊する例を提示。",
            "<b>3 つの貢献：</b> ①分類・セグメンテーションへの WB 誤差の悪影響を定量化、②従来の色拡張（ColorJitter 等）が実カメラ WB 誤差を再現できないことを指摘し、新しい物理ベース WB エミュレーション拡張を提案、③WB-sRGB 前処理 [CVPR 2019] の効果も併せて検証（CIFAR-10 / CIFAR-100 / ADE20K）。",
        ],
    },
    {
        "id": "ch2",
        "no": "第2章",
        "en": "2. Related Work",
        "ja": "関連研究の整理：ISP 非線形性・敵対的攻撃・従来拡張・正規化層",
        "accent": "accent",
        "summary": "関連研究を 5 つの軸（計算色恒常性・sRGB 後処理 WB 補正・敵対的攻撃・データ拡張・正規化層）で整理し、既存手法がなぜ WB 誤差に無力なのかを明確にする。",
        "points": [
            "<b>Computational Color Constancy（計算色恒常性）：</b> カメラ ISP は RAW 画像へ WB を適用した後、色相/彩度操作・全体色変換・局所/大域トーンマッピングなど多数の <b>非線形 photo-finishing 処理</b> をかけて最終 sRGB を生成する（しかもカメラごとに複数スタイルが存在）。",
            "<b>Post-WB Correction in sRGB Images：</b> 非線形処理のせいで、sRGB 画像から WB ミスを直すのは単純な対角行列では不可能。従来は RAW 復元メタデータが必要だったが、著者らの先行研究 <b>WB-sRGB（CVPR 2019）</b> が高次多項式行列で sRGB 上の直接補正を実現。本論文はこれを「補正」から「誤差エミュレーション」へ応用する。",
            "<b>Adversarial Attacks：</b> 誤 WB は悪意ある攻撃ではないが、結果として <b>untargeted adversarial attack（非標的型敵対的攻撃）</b> と同様の急激な誤分類を引き起こす。",
            "<b>Data Augmentation の限界（Figure 2）：</b> 既存の RGB/HSV Jittering・チャンネルスワップ/ドロップは「緑の肌」「紫の草」など非現実的な色を生む一方、実カメラの誤 WB（2850K〜7500K）の見え方を再現できていない。",
            "<b>DNN Normalization Layers（BN / IN / BIN）：</b> Batch-Instance Normalization 等の特徴統計操作はアーキテクチャ変更を要し WB 誤差の検証もない。提案手法は <b>入力画像のみに作用しモデル構造を一切変えない</b>。",
        ],
    },
    {
        "id": "ch3",
        "no": "第3章",
        "en": "3. Effects of WB Errors on Pre-trained DNNs",
        "ja": "学習済み DNN への破壊的インパクト（ImageNet 6モデル & ADE20K 2モデル）",
        "accent": "warm",
        "summary": "ImageNet 学習済み分類モデル 6 種と ADE20K 学習済みセグメンテーションモデル 2 種に対し、第4章のエミュレータで生成した誤 WB 検証セットを流し、精度低下を実測した章。",
        "points": [
            "<b>注意マップ自体が崩壊（Figure 3）：</b> ResNet-50 の中間層（layer 44 ReLU）の活性化を比較すると、同じ画像でも 2850K では <code>bee</code>、7500K では <code>rapeseed（菜の花）</code> へ注目領域と予測が変化。しかも実カメラ現像と本論文の合成 WB で活性化パターンが極めてよく一致する。",
            "<b>画像分類（Table 1・ImageNet 491,010 枚生成）：</b> 検証セットからグレースケール 899 枚を除き、各画像に 5 色温度 × 2 スタイル＝10 通りの WB を生成。<b>AlexNet −11.2%、VGG-16 −10.4%、VGG-19 −10.2%、GoogLeNet −10.7%、ResNet-50 −11.1%、ResNet-101 −10.9%</b> と、世代や深さを問わず <b>全 6 モデルが一律 10〜11% 急落</b>（Figure 4 では猫が 7500K で 3 モデル全員 <code>candle</code> に誤分類）。",
            "<b>セグメンテーション（Table 2・ADE20K 20,000 枚生成）：</b> 検証 2,000 枚 × 10 通りで評価。<b>DilatedNet は IoU −2.3% / 画素精度 −2.4%</b>、<b>RefineNet は IoU −3.1% / 画素精度 −2.6%</b> と、分類よりは緩やかながら明確な劣化を確認。",
        ],
    },
    {
        "id": "ch4",
        "no": "第4章",
        "en": "4. Proposed Method to Emulate WB Errors (4.1 – 4.5)",
        "ja": "提案手法：RAW なしで sRGB 上から実カメラ WB 誤差を合成するパイプライン",
        "accent": "teal",
        "summary": "既存の Web 画像（sRGB）は元の RAW データを持たないため、カメラ ISP を再実行できない。そこで WB-sRGB（CVPR 2019）のデータ駆動フレームワークを反転し、入力 sRGB の色分布に近い学習例から 3×9 多項式変換行列を動的に合成する 5 ステップを提案する。",
        "points": [
            "<b>4.1 Dataset：</b> WB-sRGB データセットから <b>1,797 枚の基準 sRGB 画像</b> を採用。各画像に <b>5 色温度（2850K / 3800K / 5500K / 6500K / 7500K）× 2 ピクチャースタイル（Camera Standard / Adobe Standard）＝10 枚</b>、合計 <b>17,970 枚</b> の実カメラ現像ペアを用意。",
            r"<b>4.2 Color Mapping（式 1）：</b> RGB を 9 次元多項式カーネル \(\phi([R,G,B]^\top) = [R, G, B, RG, RB, GB, R^2, G^2, B^2]^\top\) へ写像し、Frobenius ノルム最小化 \(\arg\min \|M\phi(I_{t_{\text{corr}}}) - I_t\|_F\) で各ペアの <b>3×9 非線形色変換行列 \(M\)</b> を事前計算（1 枚あたり 10 行列）。",
            "<b>4.3 Color Feature：</b> 物体内容ではなく「色分布」で類似画像を探すため、各基準画像から <b>RGB-uv 投影色ヒストグラム（m×m×3）</b> を抽出し、<b>PCA で 55 次元ベクトル</b> へ圧縮して保存。",
            "<b>4.4 KNN Retrieval：</b> 新規入力 sRGB 画像 <code>I_in</code> の 55 次元色特徴 <code>v</code> と学習データ間の <b>L2 距離</b> を計算し、色分布が最も近い <b>k = 25 枚</b> とその変換行列群を取得。",
            r"<b>4.5 Transformation Matrix（式 2〜4）：</b> 距離に応じた <b>RBF カーネル重み \(\alpha_j\)（\(\sigma = 0.25\)）</b> で 25 個の行列を重み付き和 \(\hat{M} = \sum_{j=1}^{k} \alpha_j M_s^{(j)}\) し、\(\hat{I}_t = \hat{M}\,\phi(I_{\text{in}})\) でリアルな誤 WB 画像を生成。12MP 画像 10 枚生成の計算時間は <b>CPU 7.3 秒 / Titan X GPU 1.0 秒</b>。",
        ],
    },
    {
        "id": "ch5",
        "no": "第5章",
        "en": "5. Experiments (5.1 – 5.4)",
        "ja": "検証実験：3 つの頑健化戦略 × Cat-1（合成WB）・Cat-2（実RAW現像）での完全比較",
        "accent": "accent",
        "summary": "①推論時のみ WB-sRGB 補正、②学習＋推論の両方を WB-sRGB 補正、③提案の多項式 WB データ拡張（推論コストゼロ）の 3 戦略を、従来の RGB/HSV Jittering と徹底比較。さらに合成テスト（Cat-1）だけでなく、本物の RAW 画像を Adobe Camera Raw で現像した独立テスト（Cat-2）でも検証した章。",
        "points": [
            "<b>なぜ Gray-World 補正ではダメか（Figure 6）：</b> 従来の対角行列ベース WB（Gray-World）を sRGB に適用すると非線形歪みを戻せず AlexNet は犬を <code>sleeping bag / platypus / killer whale</code> 等へ誤分類したまま。一方、非線形多項式を使う WB-sRGB 補正なら <code>Chihuahua / German shepherd / Groenendael</code> へ正しく回復。",
            "<b>5.1–5.2 Setup & Training：</b> k=25。既存拡張は最良パラメータを探索（RGB/HSV とも μ_x=−0.3, μ_s=0.7, σ=0.6）。計算量とミニバッチ回数を完全一致させるため <b>固定イテレーション数（分類 ~29,000 / セグメンテーション ~550,000）</b> で SmallNet（CIFAR-10）、AlexNet（CIFAR-10/100）、SegNet（ADE20K）の 5 条件を学習。",
            "<b>5.3 Results on Cat-1（Table 3・4：合成 WB 100,000 枚 / 20,000 枚）：</b> 誤 WB テストで提案 WB 拡張が全モデル最高（SmallNet CIFAR-10: <b>0.655 → 0.786 [+13.1%]</b>、AlexNet CIFAR-10: <b>0.797 → 0.889 [+9.2%]</b>、CIFAR-100: <b>0.526 → 0.670 [+14.4%]</b>）。ADE20K SegNet でも HSV/RGB 拡張は画素精度を逆に −2.1%〜−2.3% 悪化させたのに対し、提案 WB 拡張は <b>IoU +1.9% / 画素精度 +2.4%</b> と唯一大幅に改善。",
            "<b>5.4 Results on Cat-2（Table 5：実 RAW 518 枚［HDR+ / FiveK / Raise］から Adobe Camera Raw で実 ISP 現像した 15,098 枚）：</b> 自作エミュレータを使わない完全独立の実 ISP テストでも、誤 WB による約 6% の精度低下に対し、<b>SmallNet 0.404 → 0.496（+9.2%）</b>、<b>AlexNet 0.734 → 0.788（+5.4%）</b> と提案 WB 拡張が全手法トップ（かつ標準 AWB 画像でも AlexNet 0.792 → 0.799 と向上）。",
        ],
    },
    {
        "id": "ch6",
        "no": "第6章",
        "en": "6. Conclusion",
        "ja": "結論：計算色恒常性誤差への備えを標準データ拡張へ",
        "accent": "teal",
        "summary": "計算色恒常性（ホワイトバランス）の誤りが画像分類・セマンティックセグメンテーションに与える深刻な精度劣化を実証し、sRGB 上で実カメラ ISP の WB 誤差を正確にエミュレートするデータ拡張と WB-sRGB 前処理の有効性を総括する。",
        "points": [
            "<b>どちらの対策も有効だが、再学習できるなら WB データ拡張が最もクリーン：</b> 推論時の追加前処理なしでエンドツーエンドに高い耐性を獲得でき、通常の正しい WB 画像の精度も落とさない（むしろ改善するケースが多い）。",
            "<b>凍結モデルには WB-sRGB 前処理が効く：</b> モデルの再学習ができない環境でも、推論前に非線形 WB-sRGB 補正を通すだけで実カメラ誤 WB 下の精度を大きく回復できる（Cat-2 AlexNet で 0.734 → 0.772、学習＋推論併用で 0.784）。",
            "<b>今後の展望：</b> 分類・セグメンテーションに限らず、画像データ拡張を用いるあらゆるコンピュータビジョン DNN タスクに本 WB 拡張が有用であると結論づけている。",
        ],
    },
]

FAQS = [
    (
        "なぜホワイトバランス（色恒常性）のミスだけでディープラーニングの精度が落ちるのですか？",
        "ImageNet や ADE20K のような Web 収集データセットは「強く色被りした写真を人間が捨てる」せいで正しく WB 補正された画像に偏っています。実カメラの AWB が外れると、RAW の誤ゲインが ISP の非線形トーンカーブやガンマを通過して sRGB 全体に強い色被りと階調歪みが生じ、学習分布から外れた入力が untargeted adversarial attack のように DNN を誤分類させます（ImageNet 6 モデルで一律 10〜11% 低下）。",
    ),
    (
        "PyTorch の標準的な ColorJitter（RGB / HSV 拡張）では不十分なのですか？",
        "はい。論文の Figure 2 と Table 3〜5 が明確に示している通り、RGB/HSV Jittering は「緑の肌」「紫の草」など非現実的な色を生む一方、実カメラ ISP の非線形 WB 歪みを再現できません。特に ADE20K の SegNet 実験（Table 4）では、HSV/RGB 拡張を入れると誤 WB 下の画素精度がベースラインより逆に −2.1%〜−2.3% 悪化したのに対し、提案の WB 拡張は +2.4% 改善しました。",
    ),
    (
        "論文の WB エミュレータは具体的にどんな数式とアルゴリズムで動いていますか？",
        "第4章の通り、1,797 枚の基準 sRGB と各 10 枚の誤 WB 現像ペア（計 17,970 枚）から、9 次元多項式カーネル φ([R,G,B]ᵀ) = [R, G, B, RG, RB, GB, R², G², B²]ᵀ に対する 3×9 変換行列を事前計算しておきます。実行時は入力画像の RGB-uv 色ヒストグラムを PCA 55 次元へ圧縮して近傍 k=25 枚を L2 検索し、RBF 重み（σ=0.25）で 25 個の行列を合成して適用します。",
    ),
    (
        "Cat-1（合成テスト）は自作エミュレータで評価していてズルでは？という批判に論文はどう答えていますか？",
        "著者自身も第5章でその懸念を率直に認めたうえで、完全に独立した Cat-2 テストセット（HDR+・MIT-Adobe FiveK・Raise から集めた本物の RAW 画像 518 枚を Adobe Camera Raw の実 ISP で現像した 15,098 枚）を構築して検証しました。Table 5 の通り、実カメラ現像の Cat-2 でも提案 WB 拡張は SmallNet で +9.2%、AlexNet で +5.4% の改善を達成し、全手法中トップでした。",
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

    chap_nav = "".join(
        f'<a class="chap-pill" href="#{c["id"]}"><b>{E(c["no"])}</b> {E(c["en"].split(". ", 1)[1])}</a>'
        for c in CHAPTERS
    )
    chap_cards = []
    for c in CHAPTERS:
        pts = "".join(f"<li>{p}</li>" for p in c["points"])
        chap_cards.append(
            f'<article class="chap-card acc-{c["accent"]}" id="{c["id"]}">'
            f'<div class="chap-head"><span class="chap-badge">{E(c["no"])}</span>'
            f'<div><div class="chap-en">{E(c["en"])}</div><h3>{E(c["ja"])}</h3></div></div>'
            f'<p class="chap-sum">{E(c["summary"])}</p>'
            f'<ul class="chap-pts">{pts}</ul>'
            f'</article>'
        )
    chap_html = "\n".join(chap_cards)
    faq_html = "".join(f"<dt>{E(q)}</dt><dd>{E(a)}</dd>" for q, a in FAQS)

    math_gw = r'''<div class="mathbox">
      <div class="math-lbl">1. 観測モデル（各画素 \((x, y)\)・各チャンネル \(c \in \{R, G, B\}\)）</div>
      $$I_c(x, y) = \rho_c(x, y) \cdot L_c \qquad (\rho_c:\text{物体の反射率},\; L_c:\text{照明光の色})$$
      <div class="math-lbl">2. 画面全体の平均（Gray-World 仮定：\(\overline{\rho}_R \approx \overline{\rho}_G \approx \overline{\rho}_B \approx k\)）</div>
      $$\mu_R = \frac{1}{N}\sum_{x,y} I_R(x,y) \approx k L_R,\quad \mu_G = \frac{1}{N}\sum_{x,y} I_G(x,y) \approx k L_G,\quad \mu_B = \frac{1}{N}\sum_{x,y} I_B(x,y) \approx k L_B$$
      <div class="math-lbl">3. ゲイン算出と対角スケーリング補正（目標グレー \(\mu_{\text{gray}} = \frac{\mu_R + \mu_G + \mu_B}{3}\)）</div>
      $$g_R = \frac{\mu_{\text{gray}}}{\mu_R},\quad g_G = \frac{\mu_{\text{gray}}}{\mu_G},\quad g_B = \frac{\mu_{\text{gray}}}{\mu_B}$$
      $$\begin{bmatrix} R' \\ G' \\ B' \end{bmatrix} = \begin{bmatrix} g_R & 0 & 0 \\ 0 & g_G & 0 \\ 0 & 0 & g_B \end{bmatrix} \begin{bmatrix} R \\ G \\ B \end{bmatrix} = \begin{bmatrix} g_R R \\ g_G G \\ g_B B \end{bmatrix}$$
    </div>'''

    math_method = r'''<div class="mathbox">
      <div class="math-lbl">式 (1) 事前学習：3×9 非線形色変換行列 \(M_{t_{\text{corr}}\to t} \in \mathbb{R}^{3\times 9}\) の最小二乗推定</div>
      $$\arg\min_{M_{t_{\text{corr}}\to t}} \left\| M_{t_{\text{corr}}\to t}\,\phi(I_{t_{\text{corr}}}) - I_t \right\|_F$$
      $$\phi\!\left(\begin{bmatrix} R \\ G \\ B \end{bmatrix}\right) = \begin{bmatrix} R,\; G,\; B,\; RG,\; RB,\; GB,\; R^2,\; G^2,\; B^2 \end{bmatrix}^\top \in \mathbb{R}^9$$
      <div class="math-lbl">式 (2) KNN 重み（RBF カーネル：\(k = 25,\; \sigma = 0.25\)）</div>
      $$\alpha_j = \frac{\exp\!\left(-d_j^2 / 2\sigma^2\right)}{\sum_{k'=1}^{k} \exp\!\left(-d_{k'}^2 / 2\sigma^2\right)}, \qquad j \in \{1, \dots, k\}$$
      <div class="math-lbl">式 (3)・(4) 変換行列の重み付き合成と誤 WB 画像の生成</div>
      $$\hat{M}_{t_{\text{corr}}\to t} = \sum_{j=1}^{k} \alpha_j M_s^{(j)}, \qquad \hat{I}_t = \hat{M}_{t_{\text{corr}}\to t}\,\phi(I_{\text{in}})$$
    </div>'''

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
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous">
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous" onload="renderMathInElement(document.body,{{delimiters:[{{left:'$$',right:'$$',display:true}},{{left:'\\\\(',right:'\\\\)',display:false}}],throwOnError:false}});"></script>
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
td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
tr.hl td{{background:var(--accent-soft);font-weight:700}}
pre.code{{background:#161b22;color:#e6edf3;padding:15px 16px;border-radius:10px;overflow-x:auto;font-size:13px;line-height:1.65;margin:12px 0}}
.mathbox{{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:16px 18px;font-size:15px;overflow-x:auto;margin:14px 0}}
.mathbox .math-lbl{{font-size:13px;font-weight:700;color:var(--sub);margin:10px 0 4px}}
.mathbox .math-lbl:first-child{{margin-top:0}}
.mathbox .katex-display{{margin:.45em 0 .85em;overflow-x:auto;overflow-y:hidden}}
/* Chapter walkthrough */
.chap-nav{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 18px}}
.chap-pill{{display:inline-flex;align-items:center;gap:6px;padding:6px 12px;border-radius:999px;background:var(--paper);border:1px solid var(--line);text-decoration:none;color:var(--ink);font-size:13px}}
.chap-pill:hover{{border-color:var(--accent);color:var(--accent)}}
.chap-card{{background:var(--paper);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:12px;padding:18px 20px;margin:16px 0;scroll-margin-top:18px}}
.chap-card.acc-red{{border-left-color:var(--red)}}
.chap-card.acc-warm{{border-left-color:var(--warm)}}
.chap-card.acc-teal{{border-left-color:var(--teal)}}
.chap-head{{display:flex;align-items:flex-start;gap:12px;margin-bottom:10px}}
.chap-badge{{flex:none;font-size:12.5px;font-weight:800;padding:4px 10px;border-radius:8px;background:var(--bg);border:1px solid var(--line);color:var(--ink);margin-top:2px}}
.chap-en{{font-size:12.5px;font-family:ui-monospace,monospace;color:var(--sub);letter-spacing:.03em}}
.chap-sum{{font-size:14.8px;background:var(--bg);border-radius:8px;padding:10px 13px;margin:0 0 12px}}
.chap-pts{{font-size:14.5px;margin:0}}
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
    <p class="eyebrow">ICCV 2019 Paper Walkthrough · Sections 1–6 &amp; Tables 1–5 Complete Guide</p>
    <h1>What Else Can Fool Deep Learning?<br>第1章〜第6章 徹底解説 ＆ WB 誤差シミュレータ</h1>
    <p class="lead">Mahmoud Afifi &amp; Michael S. Brown（ICCV 2019 / arXiv:1912.06960）の重要論文を、<strong>第1章〜第6章・全サブセクション（4.1〜4.5, 5.1〜5.4）・Table 1〜5 の実数値</strong>まで一次論文（arXiv PDF）に基づいて完全解説。日常のカメラ撮影で起きるホワイトバランス誤差が ImageNet 6 モデルの Top-1 精度を一律 10〜11% 崩壊させる仕組みと、3×9 多項式データ拡張による解決策をインタラクティブに紐解きます。</p>
    <div class="meta-pills">
      <span>著者：Mahmoud Afifi, Michael S. Brown</span>
      <span>発表：ICCV 2019</span>
      <span>arXiv:1912.06960</span>
      <span>公式実装：WB_color_augmenter</span>
    </div>
    <div class="hero-links">
      <a class="btn primary" href="#chapters">第1章〜第6章 章別ガイド</a>
      <a class="btn" href="#feynman">超入門：用語をかみ砕く</a>
      <a class="btn" href="#sim">WB 誤差シミュレータ</a>
      <a class="btn" href="#tables">Table 1〜5 全数値</a>
      <a class="btn" href="#practice">実務チェックリスト</a>
    </div>
  </div>
</header>

<main class="wrap">

<section id="chapters">
  <h2><span class="no">01</span>原論文 第1章〜第6章 章別徹底ガイド</h2>
  <p>原論文（全 6 章・サブセクション 4.1〜4.5 および 5.1〜5.4）の構成そのままに、各章の主張・数式・図表のポイントを整理しました。下の章ボタンから該当章へジャンプできます。</p>
  <nav class="chap-nav" aria-label="章別目次">{chap_nav}</nav>
  {chap_html}
</section>

<section id="isp">
  <h2><span class="no">02</span>カメラ ISP パイプラインと非線形歪みの正体（第2章・第4章の図解）</h2>
  <p>なぜ PyTorch の <code>ColorJitter</code> や Gray-World のような単純な対角行列（RGB チャンネルの定数倍）では実カメラの WB 誤差を再現も補正もできないのか？ 答えは <strong>RAW から sRGB への非線形レンダリング順序</strong> にあります。</p>

  <div class="svgwrap">
    <svg viewBox="0 0 860 225" role="img" aria-label="カメラ ISP パイプラインにおけるホワイトバランス誤差と非線形歪みの発生構造">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L9 5L0 9z" fill="#64748b"/></marker>
        <marker id="arrR" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 1L9 5L0 9z" fill="#dc2626"/></marker>
      </defs>
      <rect x="10" y="16" width="320" height="148" rx="10" fill="var(--bg)" stroke="#2563eb" stroke-dasharray="5 4" stroke-width="1.5"/>
      <text x="24" y="36" font-size="12" font-weight="700" fill="#2563eb">線形空間（Sensor RAW）</text>
      <rect x="348" y="16" width="350" height="148" rx="10" fill="var(--bg)" stroke="#d97706" stroke-dasharray="5 4" stroke-width="1.5"/>
      <text x="362" y="36" font-size="12" font-weight="700" fill="#d97706">非線形レンダリング（Camera ISP）</text>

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
      <text x="611" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">Photo-finishing</text>
      <text x="611" y="104" text-anchor="middle" font-size="11" fill="#fed7aa">トーンカーブ＋ガンマ</text>

      <line x1="684" y1="91" x2="718" y2="91" stroke="#64748b" stroke-width="2" marker-end="url(#arr)"/>

      <rect x="724" y="60" width="122" height="62" rx="8" fill="#0f766e"/>
      <text x="785" y="84" text-anchor="middle" font-size="12.5" font-weight="700" fill="#fff">最終 sRGB 画像</text>
      <text x="785" y="104" text-anchor="middle" font-size="11" fill="#99f6e4">DNN への入力</text>

      <text x="430" y="196" text-anchor="middle" font-size="12.5" font-weight="700" fill="#dc2626">AWB ミスが「非線形 Photo-finishing（CS / AS 等）＋飽和クリップ」を通過するため、sRGB 上では線形スケーリングで再現も逆変換もできない！</text>
    </svg>
  </div>
</section>

<section id="feynman">
  <h2><span class="no">02.5</span>超入門（ファインマン・テクニック）：上の赤文字を日常の例えでかみ砕く</h2>
  <div class="callout">
    <strong>一言でいうと：</strong> 「<strong>焼く前のハンバーグのタネに塩を入れすぎた失敗</strong>は、<strong>焼き上がったハンバーグの上から水を掛けても元に戻せない</strong>（し、後から塩を振りかけても同じ味にならない）」という話です。
  </div>
  <p>カメラは写真を撮るとき、<strong>①光の計測（RAW）→ ②ホワイトバランス（AWB）→ ③見栄えよく加工して焼く（非線形トーンカーブ＋ガンマ＋飽和クリップ）→ ④完成写真（sRGB）</strong> の順で処理します。②で起きたミスが ③の「一度通ると元に戻せない曲がった加工」を全部通ってから ④ になるため、完成した sRGB 写真に単純な掛け算（線形スケーリング）をしても、再現も逆変換もできません。</p>

  <div class="grid3">
    <div class="cbox">
      <h3>① 線形スケーリング（線形色調補正）</h3>
      <p style="font-size:14px"><b>意味：</b>画像全体の色に、ただ一定の数を掛けるだけの処理（例：赤を全部 1.5 倍）。<br><b>例え：</b>ラジカセの音量ツマミ。暗い赤も明るい赤も一律 1.5 倍になり、グラフが一直線（線形）。標準の <code>ColorJitter</code> や Gray-World はこれに近い。</p>
    </div>
    <div class="cbox red">
      <h3>② AWB（自動ホワイトバランス）ミス</h3>
      <p style="font-size:14px"><b>意味：</b>カメラが照明の色を勘違いし、赤・緑・青に掛ける倍率（ゲイン）を間違えること。<br><b>例え：</b>白い紙を撮ったのに「青い光だ！」と誤解して赤を強く・青を弱く掛け、紙がオレンジ色に染まるミス。</p>
    </div>
    <div class="cbox warm">
      <h3>③ 非線形トーンカーブ</h3>
      <p style="font-size:14px"><b>意味：</b>写真をクッキリ鮮やかに見せるため、明るさごとに倍率を変える加工（グラフが S 字に曲がる＝非線形）。<br><b>例え：</b>コントラストを強める写真フィルター。暗い影と明るい空で色の変わり方がバラバラになる。</p>
    </div>
    <div class="cbox warm">
      <h3>④ ガンマ補正（sRGB 曲線）</h3>
      <p style="font-size:14px"><b>意味：</b>人間の目は暗い違いに敏感・明るい違いに鈍感なので、暗い側を伸ばし明るい側を縮めて記録するカーブ（約 \\(x^{{1/2.2}}\\)）。<br><b>例え：</b>お小遣い 100 円→200 円は大きく感じるが 100 万円→100 万 100 円は気づかないのと同じ感覚圧縮。</p>
    </div>
    <div class="cbox red">
      <h3>⑤ 飽和クリップ（白飛び・黒潰れ）</h3>
      <p style="font-size:14px"><b>意味：</b>8bit 画像は 0〜255 までしか記録できず、255 を超えた値を全部「255」で切り捨てること。<br><b>例え：</b>上限 100kg の体重計。120kg も 160kg も両方「100kg」と記録され、後から割っても二度と元の違いに戻せない。</p>
    </div>
    <div class="cbox teal">
      <h3>⑥ 最終 sRGB 画像</h3>
      <p style="font-size:14px"><b>意味：</b>③トーンカーブ＋④ガンマ＋⑤飽和クリップがすべて焼き付け終わった後の完成画像（JPEG / PNG）。<br><b>現実：</b>ImageNet など AI が普段学習・推論しているのは全部この焼き上がり後の画像。</p>
    </div>
  </div>

  <div class="card">
    <h3>たった 2 つの数字で体感する「なぜ再現も逆変換もできないか」</h3>
    <p style="font-size:14.5px">同じ写真の中に、<strong>暗い赤（光量 0.2）</strong> と <strong>明るい赤（光量 0.8）</strong> の 2 点があり、カメラが AWB ミスで <strong>「赤を 2 倍」</strong> にしてしまったとします。</p>
    <ul style="font-size:14.5px;margin-bottom:8px">
      <li><b>本物のカメラ内部（②ミス → ⑤クリップ → ④ガンマ）：</b> 暗い赤は \\(0.2 \\times 2 = 0.4\\) → ガンマ \\(0.4^{{1/2.2}} \\approx 0.66\\)（値 168）。明るい赤は \\(0.8 \\times 2 = 1.6\\) → <b>上限 1.0 でクリップ（白飛び！）</b> → ガンマ \\(1.00\\)（値 255）。さらに CCM で赤のミスが緑・青にも混ざり、S 字カーブで中間調も曲がります。</li>
      <li><b>なぜ「逆変換（割り算）」で戻せないか：</b> 255 に張り付いた明るい赤を後から <code>÷2</code> しても <code>128</code> のベタ塗りになるだけ。元々 0.6 だった場所も 0.8 だった場所も全部 255 に潰れているため、元の階調は永遠に戻りません。</li>
      <li><b>なぜ「線形スケーリング（単純な掛け算）」で再現できないか：</b> 正しく撮れた sRGB 画像（すでにガンマ適用済みの 0.48 と 0.90）へ単純に定数倍しても、S 字カーブの曲がり・CCM のチャンネル混ざり・暗部と明部でズレ比率が変わる現象が再現できず、実カメラとは別物の不自然な色になります。</li>
    </ul>
    <p style="font-size:14.5px;margin:0"><strong>→ だから論文（第4章）は：</strong> 単純な掛け算（<code>R × a</code>）の代わりに、<strong>2 乗や色同士の掛け算（R², G², B², RG, RB, GB）を含む曲がった計算式（3×9 多項式）</strong> を使い、RAW 画像がなくても完成済み sRGB の上から実カメラそっくりの WB 誤差を近似できるようにしたのです。</p>
  </div>

  <div class="grid3" style="margin-top:16px">
    <div class="cbox teal">
      <h3>そもそも ISP とは？</h3>
      <p style="font-size:14px">センサーが測った「生データ（RAW：暗くて緑っぽくモザイク状の電気信号）」を、人間が見て綺麗な「カラー写真（sRGB）」へ現像する <b>カメラ内蔵の料理人（専用チップ）</b>。デモザイク → ノイズ除去 → AWB → 色変換（CCM）→ トーンカーブ＋ガンマ＋0〜255 圧縮を一瞬で行う。</p>
    </div>
    <div class="cbox">
      <h3>なぜ WB が必要なのか？</h3>
      <p style="font-size:14px">カメラに届く色は <code>物体の本当の色 × 照明の光の色</code>。電球は強いオレンジ、日陰は強い青なので、白い紙でも電球下では物理的にオレンジ色に反射する。人間の脳は自動で割り算できる（色恒常性）が、センサーは正直すぎるため、照明の色を割り算して白を白に戻す <b>WB</b> が必須になる。</p>
    </div>
    <div class="cbox red">
      <h3>なぜ AWB は間違うのか？</h3>
      <p style="font-size:14px"><code>写った色 ＝ 物体の色 × 照明の色</code> という「掛け算の答え」だけを見て元の 2 つを当てる問題（不良設定問題）だから。画面がオレンジ色のとき、「白い壁 × オレンジ電球」か「オレンジの壁 × 白い太陽光」かを原理的に区別できず、経験則が外れると一気に色被りする。</p>
    </div>
  </div>

  <div class="card" id="gray-world">
    <h3>Gray-World 仮説（Buchsbaum, 1980）とは？ — RGB 数式と「単色背景動画」で暴走する証明</h3>
    <p style="font-size:14.5px">論文の第5章（Figure 6）でも比較対象として登場する <strong>Gray-World（グレーワールド）仮説</strong> は、最も古典的な自動ホワイトバランス手法です。「<strong>自然な写真に含まれる様々な物体の色を画面全体で平均すると、だいたい無彩色のグレー（\\(R = G = B\\)）になるはず</strong>」という仮定を置きます。</p>
    {math_gw}
    <p style="font-size:14.5px"><strong>数値例（なぜ緑の芝生・単色テーブル・ベルトコンベアの動画で暴走するか）：</strong><br>
    白い太陽光（\\(L = [1, 1, 1]\\)）の下で、画面の大部分を <strong>緑色の背景</strong> が占め、画面平均が \\((\\mu_R, \\mu_G, \\mu_B) = (70, 140, 70)\\) になったとします。このとき \\(\\mu_{{\\text{{gray}}}} = (70 + 140 + 70)/3 = 93.3\\) となり、Gray-World は \\(g_R = 1.33,\\; g_G = 0.67,\\; g_B = 1.33\\) と計算してしまいます。</p>
    <ul style="font-size:14.5px;margin-bottom:0">
      <li><b>なぜ「すでに白 (200, 200, 200)」の物体まで壊されるのか？：</b> 白い太陽光の下では、周りが緑背景であっても白い物体自体は <b>センサーに正しく無彩色の \\((200, 200, 200)\\) として届いており、本来は補正不要</b> です。しかしカメラは「画面のどこが白い物体か」も「今が白い太陽光か」も知らず、画面全体の平均 \\((70, 140, 70)\\) だけを見て「部屋全体に緑色のライトが当たっている」と誤診します。そして「照明は画面全体に一様に当たっている」という前提で <b>全ピクセルへ一律に \\((1.33, 0.67, 1.33)\\) を掛ける</b> ため、無罪の白い物体まで巻き添えを食い、\\((255, 134, 255)\\) の <b>鮮やかなマゼンタ（ピンク紫）</b> に染められてしまいます（※透明なメガネを掛けているのに、周りが緑だからと勝手にピンクのレンズを重ねられるようなもの。なお現実には周囲からの弱い間接反射による色移りも僅かに起きますが、写真全体の色を狂わせる主犯は AWB の一律誤補正です）。</li>
      <li><b>動画特有の「色揺れ（WB ドリフト）」：</b> 単色テーブルや芝生の上で人の手・ボール・小物・製品が出入りするたびに画面平均 \\((\\mu_R, \\mu_G, \\mu_B)\\) が毎秒変わり、AWB が色温度をフラフラ動かし続ける。結果、同じ照明下でもフレームごとに色被りが変わり、色手がかりを使う物体分類・検出 AI が誤認識を起こす。</li>
      <li><b>sRGB 後処理でも失敗する理由：</b> 論文の Figure 6 の通り、この 3×3 対角行列 \\(\\operatorname{{diag}}(g_R, g_G, g_B)\\) をすでに ISP 非線形処理が焼き付いた sRGB 画像に掛けても、CCM 混色やトーンカーブ・白飛びクリップを戻せないため、DNN の誤分類は解消されない。</li>
    </ul>
  </div>
</section>

<section id="sim">
  <h2><span class="no">03</span>インタラクティブ体験：5 色温度プリセット × ISP 非線形 vs 線形 ColorJitter</h2>
  <p>第4章で使われる <strong>5 つの標準色温度（2850K / 3800K / 5500K / 6500K / 7500K）</strong> を切り替え、<strong>「実カメラ ISP の非線形 WB 誤差」</strong> と <strong>「従来の線形 ColorJitter（sRGB 単純乗算）」</strong>、さらに <strong>「WB-sRGB 前処理復元」</strong> の色歪み・RGB ヒストグラムの違いを比較できます。</p>

  <div class="sim-panel">
    <div class="sim-controls" id="tempBtns">
      <span class="lbl">色温度プリセット：</span>
      <button class="pillbtn warm active" data-k="2850">2850K 白熱電球（青被り）</button>
      <button class="pillbtn warm" data-k="3800">3800K 蛍光灯</button>
      <button class="pillbtn warm" data-k="5500">5500K 太陽光（基準）</button>
      <button class="pillbtn warm" data-k="6500">6500K 曇天（暖色）</button>
      <button class="pillbtn warm" data-k="7500">7500K 日陰（強い橙被り）</button>
    </div>
    <div class="sim-controls" id="modeBtns">
      <span class="lbl">右側の処理方式：</span>
      <button class="pillbtn active" data-mode="isp">実カメラ ISP 非線形 WB 誤差</button>
      <button class="pillbtn" data-mode="linear">従来の線形 ColorJitter（sRGB 単純乗算）</button>
      <button class="pillbtn" data-mode="polyfix">WB-sRGB 前処理（近似復元）</button>
    </div>

    <div class="sim-canvases">
      <div class="sim-box">
        <h4><span>左：基準 sRGB（5500K 正確な WB）</span><span class="note">学習分布</span></h4>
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
    <p class="note" style="margin:10px 0 0">※左の基準シーンを、疑似 RAW → 誤 WB ゲイン → CCM クロストーク → S字トーンカーブ＆ガンマ符号化で変換したのが「実カメラ ISP」、sRGB 画素値にそのまま線形係数を掛けたのが「線形 ColorJitter」です。ヒストグラム形状と 255 飽和率の差を確認できます。</p>
  </div>
</section>

<section id="method">
  <h2><span class="no">04</span>第4章の数式とアルゴリズム実装（式 1〜4・3×9 多項式カーネル＋KNN）</h2>
  <p>第4章（4.1〜4.5）の核心は、<strong>「基準 sRGB 画像の色分布に近い 25 枚のカメラ現像例から、3×9 多項式変換行列を RBF 重み付き平均で合成する」</strong> 点にあります。</p>

  {math_method}

  <pre class="code"># 第4章（式1〜式4）の概念実装：3×9 多項式カーネル φ(I) ＋ KNN (k=25, σ=0.25)
import numpy as np

def poly9_features(rgb: np.ndarray) -> np.ndarray:
    """Eq. (1): phi([R, G, B]^T) = [R, G, B, RG, RB, GB, R^2, G^2, B^2]^T -> shape (N, 9)"""
    r, g, b = rgb[:, 0], rgb[:, 1], rgb[:, 2]
    return np.stack([r, g, b, r*g, r*b, g*b, r*r, g*g, b*b], axis=1)

def synthesize_wb_matrix(feat_55d: np.ndarray, db_feats: np.ndarray, db_mats: np.ndarray,
                         k: int = 25, sigma: float = 0.25) -> np.ndarray:
    """Eq. (2)-(3): Retrieve k nearest color-histogram neighbors (L2) and RBF-blend 3x9 matrices."""
    dists = np.linalg.norm(db_feats - feat_55d[None, :], axis=1)
    nn_idx = np.argpartition(dists, k)[:k]
    d = dists[nn_idx]
    w = np.exp(-(d ** 2) / (2.0 * sigma ** 2))
    alpha = w / w.sum()
    return np.tensordot(alpha, db_mats[nn_idx], axes=(0, 0))  # shape (3, 9)

def emulate_wb_error(img_srgb: np.ndarray, M_hat_3x9: np.ndarray) -> np.ndarray:
    """Eq. (4): I_hat = clip(M_hat @ phi(I_in), 0, 1)"""
    h, w, _ = img_srgb.shape
    out = poly9_features(img_srgb.reshape(-1, 3)) @ M_hat_3x9.T
    return np.clip(out, 0.0, 1.0).reshape(h, w, 3)</pre>
</section>

<section id="tables">
  <h2><span class="no">05</span>原論文 Table 1〜5 の全数値まとめ（第3章・第5章）</h2>
  <p>一次論文（arXiv:1912.06960）に掲載された定量評価テーブルをそのまま整理しました。</p>

  <div class="grid2">
    <div>
      <h3>Table 1：ImageNet 学習済み 6 モデルの精度低下（第3章）</h3>
      <p class="note">検証セット 491,010 枚（5 色温度 × 2 スタイル）での Top-1 精度変化</p>
      <div class="tblwrap">
        <table>
          <thead><tr><th>モデル</th><th class="num">Top-1 精度変化</th></tr></thead>
          <tbody>
            <tr><td>AlexNet</td><td class="num" style="color:var(--red)"><b>−11.2%</b> (−0.112)</td></tr>
            <tr><td>VGG-16</td><td class="num" style="color:var(--red)"><b>−10.4%</b> (−0.104)</td></tr>
            <tr><td>VGG-19</td><td class="num" style="color:var(--red)"><b>−10.2%</b> (−0.102)</td></tr>
            <tr><td>GoogLeNet</td><td class="num" style="color:var(--red)"><b>−10.7%</b> (−0.107)</td></tr>
            <tr><td>ResNet-50</td><td class="num" style="color:var(--red)"><b>−11.1%</b> (−0.111)</td></tr>
            <tr><td>ResNet-101</td><td class="num" style="color:var(--red)"><b>−10.9%</b> (−0.109)</td></tr>
          </tbody>
        </table>
      </div>
    </div>
    <div>
      <h3>Table 2：ADE20K 学習済み 2 モデルの劣化（第3章）</h3>
      <p class="note">検証 2,000 枚 → 20,000 枚での IoU / 画素精度変化</p>
      <div class="tblwrap">
        <table>
          <thead><tr><th>モデル</th><th class="num">IoU 変化</th><th class="num">画素精度変化</th></tr></thead>
          <tbody>
            <tr><td>DilatedNet</td><td class="num" style="color:var(--red)"><b>−2.3%</b> (−0.023)</td><td class="num" style="color:var(--red)"><b>−2.4%</b> (−0.024)</td></tr>
            <tr><td>RefineNet</td><td class="num" style="color:var(--red)"><b>−3.1%</b> (−0.031)</td><td class="num" style="color:var(--red)"><b>−2.6%</b> (−0.026)</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>

  <h3 style="margin-top:22px">Table 3 ＆ Table 4：Cat-1（合成 WB テスト：CIFAR-10 / CIFAR-100 / ADE20K）</h3>
  <div class="tblwrap">
    <table>
      <thead>
        <tr><th>モデル・データセット</th><th>学習条件</th><th class="num">元のテスト</th><th class="num">誤 WB テスト（Diff. WB）</th></tr>
      </thead>
      <tbody>
        <tr><td rowspan="5"><b>SmallNet</b><br>CIFAR-10</td><td>Original</td><td class="num">0.799</td><td class="num">0.655</td></tr>
        <tr><td>WB-sRGB 補正済み学習</td><td class="num">0.801 (+0.002)</td><td class="num">0.683 (+0.028)</td></tr>
        <tr><td>HSV Jittering</td><td class="num">0.801 (+0.002)</td><td class="num">0.747 (+0.092)</td></tr>
        <tr><td>RGB Jittering</td><td class="num">0.780 (−0.019)</td><td class="num">0.765 (+0.110)</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.809 (+0.010)</td><td class="num">0.786 (+0.131)</td></tr>

        <tr><td rowspan="3"><b>AlexNet</b><br>CIFAR-10</td><td>Original</td><td class="num">0.933</td><td class="num">0.797</td></tr>
        <tr><td>RGB / HSV Jittering</td><td class="num">0.922 / 0.923</td><td class="num">0.872 / 0.864</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.926 (−0.007)</td><td class="num">0.889 (+0.092)</td></tr>

        <tr><td rowspan="3"><b>AlexNet</b><br>CIFAR-100</td><td>Original</td><td class="num">0.768</td><td class="num">0.526</td></tr>
        <tr><td>RGB / HSV Jittering</td><td class="num">0.723 / 0.722</td><td class="num">0.645 / 0.613</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.735 (−0.033)</td><td class="num">0.670 (+0.144)</td></tr>

        <tr><td rowspan="4"><b>SegNet</b><br>ADE20K（IoU / pxl-acc）</td><td>Original</td><td class="num">0.208 / 0.603</td><td class="num">0.180 / 0.557</td></tr>
        <tr><td>WB-sRGB 補正済み学習</td><td class="num">0.210 / 0.605</td><td class="num">0.197 / 0.579</td></tr>
        <tr><td>RGB / HSV Jittering</td><td class="num">0.195 / 0.544・0.192 / 0.583</td><td class="num">0.190 / 0.534・0.185 / 0.536</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.202 / 0.597</td><td class="num">0.199 (+0.019) / 0.581 (+0.024)</td></tr>
      </tbody>
    </table>
  </div>

  <h3 style="margin-top:22px">Table 5：Cat-2（本物の RAW 518 枚を Adobe Camera Raw で実 ISP 現像した 15,098 枚）</h3>
  <div class="tblwrap">
    <table>
      <thead>
        <tr><th>モデル</th><th>学習条件</th><th class="num">In-cam AWB（基準）</th><th class="num">In-cam 誤 WB</th><th class="num">誤 WB＋WB-sRGB 前処理</th></tr>
      </thead>
      <tbody>
        <tr><td rowspan="5"><b>SmallNet</b></td><td>Original</td><td class="num">0.467</td><td class="num">0.404</td><td class="num">0.461</td></tr>
        <tr><td>WB-sRGB 補正済み学習</td><td class="num"><b>0.496</b> (+0.029)</td><td class="num">0.471 (+0.067)</td><td class="num"><b>0.492</b> (+0.031)</td></tr>
        <tr><td>HSV Jittering</td><td class="num">0.477 (+0.001)</td><td class="num">0.462 (+0.058)</td><td class="num">0.481 (+0.020)</td></tr>
        <tr><td>RGB Jittering</td><td class="num">0.474 (+0.007)</td><td class="num">0.475 (+0.071)</td><td class="num">0.470 (+0.009)</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.494 (+0.027)</td><td class="num">0.496 (+0.092)</td><td class="num">0.484 (+0.023)</td></tr>

        <tr><td rowspan="5"><b>AlexNet</b></td><td>Original</td><td class="num">0.792</td><td class="num">0.734</td><td class="num">0.772</td></tr>
        <tr><td>WB-sRGB 補正済み学習</td><td class="num">0.784 (−0.008)</td><td class="num">0.757 (+0.023)</td><td class="num">0.784 (+0.012)</td></tr>
        <tr><td>HSV Jittering</td><td class="num">0.790 (+0.002)</td><td class="num">0.771 (+0.037)</td><td class="num">0.779 (+0.007)</td></tr>
        <tr><td>RGB Jittering</td><td class="num">0.791 (−0.001)</td><td class="num">0.779 (+0.045)</td><td class="num">0.783 (+0.011)</td></tr>
        <tr class="hl"><td>WB 拡張（提案）</td><td class="num">0.799 (+0.007)</td><td class="num">0.788 (+0.054)</td><td class="num">0.787 (+0.015)</td></tr>
      </tbody>
    </table>
  </div>
</section>

<section id="practice">
  <h2><span class="no">06</span>実務・カメラベース AI 開発への教訓（チェックリスト）</h2>
  <div class="card">
    <ol style="margin:0;padding-left:20px;font-size:14.5px">
      <li style="margin-bottom:7px"><strong>検証セットに誤 WB テスト（2850K〜7500K）を混ぜて耐性を測る：</strong> 昼光・白熱灯・蛍光灯・LED が混ざる現場カメラでは、まず <code>WB_color_augmenter</code> で精度低下幅を診断する。</li>
      <li style="margin-bottom:7px"><strong>標準 <code>ColorJitter</code> だけに頼らず物理 WB 拡張を入れる：</strong> SegNet（Table 4）のように、不自然な HSV/RGB 拡張は画素精度を逆に悪化させることがある。3×9 多項式 WB 拡張なら推論コストゼロで耐性を上げられる。</li>
      <li style="margin-bottom:7px"><strong>固定カメラ現場はカメラ側の AWB を固定・校正する：</strong> 照明制御が可能な工場・卓上カメラでは AWB 暴走を止めるのが最も低コストで確実。</li>
      <li><strong>再学習できない凍結モデルには WB-sRGB 前処理を挟む：</strong> Table 5 の通り、Original の AlexNet でも推論前に WB-sRGB を通すだけで <code>0.734 → 0.772</code> まで回復できる。</li>
    </ol>
  </div>
</section>

<section id="faq">
  <h2><span class="no">07</span>よくある質問 ＆ 一次資料リンク</h2>
  <dl class="faq">{faq_html}</dl>
  <div class="card" style="margin-top:20px">
    <h3>一次資料・公式リンク</h3>
    <ul style="font-size:14.5px;margin-bottom:0">
      <li><b>原論文（arXiv PDF）</b>：<a href="https://arxiv.org/abs/1912.06960" target="_blank" rel="noopener">What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance (arXiv:1912.06960)</a></li>
      <li><b>ICCV 2019 Open Access</b>：<a href="https://openaccess.thecvf.com/content_ICCV_2019/html/Afifi_What_Else_Can_Fool_Deep_Learning_Addressing_Color_Constancy_Errors_ICCV_2019_paper.html" target="_blank" rel="noopener">CVF Open Access（ICCV 2019）</a></li>
      <li><b>公式データ拡張コード</b>：<a href="https://github.com/mahmoudnafifi/WB_color_augmenter" target="_blank" rel="noopener">mahmoudnafifi/WB_color_augmenter（GitHub）</a></li>
      <li><b>本解説サイトのソース</b>：<a href="{REPO_URL}" target="_blank" rel="noopener">{REPO_URL}</a></li>
    </ul>
  </div>
</section>

</main>

<script>
const cvBase = document.getElementById('cvBase');
const cvOut = document.getElementById('cvOut');
const histBase = document.getElementById('histBase');
const histOut = document.getElementById('histOut');
const rightTitle = document.getElementById('rightTitle');
const rightTag = document.getElementById('rightTag');
const metricsEl = document.getElementById('simMetrics');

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
  const sky = ctx.createLinearGradient(0, 0, 0, h * 0.56);
  sky.addColorStop(0, '#3b82f6');
  sky.addColorStop(1, '#bfdbfe');
  ctx.fillStyle = sky; ctx.fillRect(0, 0, w, h * 0.56);
  ctx.fillStyle = '#f8fafc';
  [[82,42,26],[106,38,22],[128,44,18],[292,36,24],[318,34,28],[344,40,20]].forEach(([x,y,r]) => {{
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
  }});
  ctx.fillStyle = '#cbd5e1'; ctx.fillRect(18, 72, 58, 68);
  ctx.fillStyle = '#94a3b8'; ctx.fillRect(82, 86, 48, 54);
  ctx.fillStyle = '#e2e8f0'; ctx.fillRect(320, 66, 72, 74);
  ctx.fillStyle = '#475569';
  for (let gx = 26; gx < 68; gx += 14) for (let gy = 82; gy < 130; gy += 16) ctx.fillRect(gx, gy, 8, 10);
  for (let gx = 330; gx < 384; gx += 16) for (let gy = 76; gy < 130; gy += 16) ctx.fillRect(gx, gy, 9, 10);
  ctx.fillStyle = '#78350f'; ctx.fillRect(156, 108, 12, 34); ctx.fillRect(274, 106, 12, 36);
  ctx.fillStyle = '#16a34a'; ctx.beginPath(); ctx.arc(162, 92, 26, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#15803d'; ctx.beginPath(); ctx.arc(280, 90, 28, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = '#334155'; ctx.fillRect(0, 140, w, 110);
  ctx.fillStyle = '#f1f5f9';
  for (let x = 18; x < w; x += 58) ctx.fillRect(x, 212, 34, 12);
  ctx.fillStyle = '#eab308'; ctx.fillRect(46, 152, 112, 36);
  ctx.fillStyle = '#facc15'; ctx.fillRect(66, 134, 68, 22);
  ctx.fillStyle = '#1e293b'; ctx.fillRect(74, 138, 24, 14); ctx.fillRect(104, 138, 24, 14);
  ctx.fillStyle = '#0f172a';
  ctx.beginPath(); ctx.arc(72, 190, 13, 0, Math.PI * 2); ctx.arc(134, 190, 13, 0, Math.PI * 2); ctx.fill();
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
  ctx.fillStyle = '#7c2d12'; ctx.fillRect(256, 158, 140, 44);
  ['#ef4444','#22c55e','#3b82f6','#facc15','#f8fafc','#94a3b8'].forEach((c, idx) => {{
    ctx.fillStyle = c; ctx.fillRect(264 + idx * 21, 166, 17, 26);
  }});
}}

function srgbToLin(v) {{ return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }}
function linToSrgb(v) {{
  v = Math.max(0, Math.min(1, v));
  return v <= 0.0031308 ? 12.92 * v : 1.055 * Math.pow(v, 1 / 2.4) - 0.055;
}}
function sCurve(v) {{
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
  let lr = srgbToLin(r) * gr, lg = srgbToLin(g) * gg, lb = srgbToLin(b) * gb;
  const m = preset.ccm;
  const cr = m[0][0]*lr + m[0][1]*lg + m[0][2]*lb;
  const cg = m[1][0]*lr + m[1][1]*lg + m[1][2]*lb;
  const cb = m[2][0]*lr + m[2][1]*lg + m[2][2]*lb;
  let or = linToSrgb(sCurve(cr)), og = linToSrgb(sCurve(cg)), ob = linToSrgb(sCurve(cb));
  if (mode === 'polyfix') {{
    or = linToSrgb(Math.min(1, (srgbToLin(or) / gr) * 0.96 + 0.02));
    og = linToSrgb(Math.min(1, (srgbToLin(og) / gg) * 0.96 + 0.02));
    ob = linToSrgb(Math.min(1, (srgbToLin(ob) / gb) * 0.96 + 0.02));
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
  for (let i = 0; i < data.length; i += 4) {{ hr[data[i] >> 2]++; hg[data[i+1] >> 2]++; hb[data[i+2] >> 2]++; }}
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
    polyfix: '右：WB-sRGB 前処理（近似復元）',
  }};
  rightTitle.textContent = modeNames[curMode];
  rightTag.textContent = preset.label;
  metricsEl.innerHTML = `
    <div class="metric">平均 RGB ズレ（MAE）<b>${{(mae / nPx).toFixed(1)}} / 255</b></div>
    <div class="metric">ハイライト飽和（255 クリップ）<b>${{(100 * clipped / nPx).toFixed(1)}}%</b></div>
    <div class="metric">平均 R / G / B 値<b>${{Math.round(sumR/nPx)}} / ${{Math.round(sumG/nPx)}} / ${{Math.round(sumB/nPx)}}</b></div>
    <div class="metric">適用モード<b>${{curMode === 'isp' ? '非線形 ISP' : (curMode === 'linear' ? '線形乗算' : 'WB-sRGB 復元')}}</b></div>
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
    print(f"Built {PUB / 'index.html'} ({len(page):,} bytes, {len(CHAPTERS)} chapters)")


if __name__ == "__main__":
    build()
