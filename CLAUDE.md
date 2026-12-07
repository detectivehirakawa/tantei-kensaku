# 全国探偵無料検索サービス（tantei-kensaku.jp）引き継ぎメモ

Claude 向けの引き継ぎメモです。このリポジトリは公開されているので、秘密の値（キー・トークン・個人の連絡先）はここに書かないでください。

## ★ GAS をデプロイする前に必ず確認すること

Apps Script「探偵ポータル問い合わせ受付」の Code.gs は、2026-11-13 に **Web エディタで直接変更** し、同じデプロイ ID のままバージョン 56 として反映しました（`VERSION = '2026-11-13d'`）。

手元（PC）の Code.gs には、この変更が入っていない可能性があります。**gas.py などで手元からデプロイする前に、Web 上の最新版を取り込む（または下の変更を手元にも入れる）こと。** 入れずにデプロイすると、掲載フォームのプロフィール項目が保存されなくなります（フォームには欄が出たままなので、気づきにくい不具合になります）。

変更点（追加したキー: `corpName, founded, staff, payment, successFee, expenses, estimate, lawyer, groups, awards`）

1. `sanitizeFields_` の戻り値に 10 個のキーを追加
2. `doApprove_` の `extraEntry` に 10 個のキーを追加
3. `editDiffText_` の `labels` に 10 個のキーを追加（編集依頼メールの「変更点」に出すため）
4. `VERSION` を `'2026-11-13d'` に変更

取り込みが済んだら、この節に「手元へ取り込み済み（日付）」と追記してください。

- 2026-11-13 手元へ取り込み済み。続けて、以前の構成（_legacy の4社）の掲載ページでも10項目が表示されるよう、Code.gs の EXTRA_FIELDS_ と build_site.py の EXTRA_FIELDS に追加し、バージョン57（VERSION 2026-11-13e）としてデプロイ済み。

## 掲載ページ（biz/<届出番号>.html）の構成

- 掲載済み業者のページは「ひと目でわかる表 → 紹介文 → プロフィール表」の構成です（2026-11-13 から）。
- GAS の承認処理と手元の build_site.py は、以前の構成（サービス内容・強み ＋ 項目の表）で書き出します。そのあと GitHub Actions（`.github/workflows/listed-hero.yml`）が `tantei-portal-tools/render_listed.py` を実行し、新しい構成に自動で組み直します。**GAS と build_site.py の出力形式は変えなくて構いません。**
- ただし、カードの外枠 `<div class="biz-card">` と、その直後の注記 `<div class="note">この情報は都道府県公安委員会への届出情報…` は置き換え位置の目印です。この2つは変えないでください。
- 掲載内容を直すときは、HTML ではなくデータを直します。HTML だけを直すと、次の承認や再生成で元に戻ります。
  - 紹介文 … `tantei-portal-data/biz_extra.json` の `service`（`【見出し】` だけの行が見出しになる）
  - 表 … `biz_extra.json` の各項目、または `tantei-portal-data/biz_profile.json`

## tantei-portal-data/biz_profile.json

このリポジトリだけで管理する追加情報です（GAS は触りません）。書式は `render_listed.py` の冒頭に説明があります。

- `_legacy` … 以前の構成のまま残す届出番号。現在は既存の掲載済み 4 社が入っています。運営者から指示があるまで外さないでください（外すと、その業者のページが新しい構成になります）。
- `43230060`（ラクーン探偵社）… 要約の表とプロフィール表を丸ごと指定しています。

## 掲載フォーム（edit.html）

- 紹介文は 4 つの欄（どんな探偵社？／調査内容と料金の目安／注目ポイント／相談を考えている方へ）です。送信時に `【見出し】` つきの 1 つの本文にまとめ、これまでと同じ `service` として送ります（合計 2000 字まで。GAS 側の上限と同じ）。
- プロフィール項目は上の 10 個のキーで送ります。上限の文字数は GAS の `sanitizeFields_` と同じにしてあります。

## 事務所名の変更（2026-11-13、GAS バージョン58・VERSION 2026-11-13f）

- edit.html に「事務所名」「事務所名のふりがな」欄（キー `dispName` / `dispKana`）。今の表示名を all.json から入れておき、業者が書き換えられる。
- 承認時（doApprove_）に、名前が今と違えば all.json の n/k、掲載ページ内の名前（タイトル・構造化データ含む）、都道府県一覧・市区町村ページの行と構造化データを差し替える。biz_extra.json にも dispName/dispKana を保存。
- build_site.py も biz_extra.json の dispName/dispKana を data/name_override.json の後に優先して使う（ビルドし直しても戻らない）。

## 確認バッジと調査の種類の絞り込み（2026-11-14、GAS バージョン59・VERSION 2026-11-14a）

- 掲載済みページのカード先頭に `<div class="biz-badges">`（届出確認済み・事務所が入力・所在地公開・代表者名公開・掲載料0円）。GAS の bizBadgesHtml_ と build_site.py の biz_badges_html が同じものを出し、render_listed.py はそのまま先頭に置く。
- トップの検索に「調査の種類」（#typeFilter）。biz_extra.json の types を実行時に読み、掲載済みの事務所だけを絞り込む（承認されれば自動で対象になる）。

## ホームページで確認した調査項目・Googleマップの★評価（2026-11-14）

- `tantei-portal-data/biz_web.json` … 未掲載の業者の「ホームページで確認できた調査項目」。サイトに届出番号が載っていて本人と確かめられたものだけ（大分県で試行：51件中12件）。`render_hp_types.py` が業者ページの `<!--/biz-facts-->` の後に書き込み、トップの「調査の種類」の絞り込みにも使う（「HPで確認」表示）。
- `tantei-portal-data/gbp.json` … 掲載済み業者の Googleマップの★・件数。`google_rating.py render` が「〇〇を利用したことがあるユーザーの感想」として書き込む（本文は課金のため出さない）。`gbp-rating.yml` が週1回取り直す（Secrets の PLACES_API_KEY が必要）。新しく掲載された業者は名前と市区町村が一致すれば自動で place_id を登録。
- どちらも listed-hero.yml の中で毎回実行（APIは呼ばない）。

## 届出番号と管理番号（2026-11-14、GAS バージョン61・VERSION 2026-11-14c）

- 公安委員会の一覧は「届出証明書番号」「管理番号」の2欄。当サイトのページ番号は1欄目。約2,600件は値が違い、業者が管理番号を名乗ることがある（例: 総合探偵社insight 10249010 / 10240018）。
- all.json の `j` に管理番号（違うものだけ）。トップの番号検索・edit.html の名前の自動入力・GAS の申込/承認/リンク確認/マイページのログインは、どちらの番号でも同じ業者になる（GAS の resolveBizId_）。
- 表示する番号の差し替えは `tantei-portal-data/display_no.json`（ページ番号→表示番号）を `render_display_no.py` が反映（listed-hero.yml 内）。管理番号で申し込まれた業者は、承認時に GAS が自動で display_no.json に入れる（運営者指示: 事業者の要望を優先）。

## セキュリティ点検（2026-11-14、GAS バージョン63・VERSION 2026-11-14e）

- マイページのログインコード・アプリの相談メールの送り先は、承認済みの申込（掲載充実/掲載内容の編集で「承認済み」欄あり）のメールだけ（Mypage.gs の mypageContact_）。
- 業者が入力した値を JS で HTML に入れるときは esc（& < > " ' を無害化）を通す。構造化データ（ld+json）は </ をエスケープする。
- なりすまし（リンク確認からの自動承認）は運営者が目視で確認する方針（運営者指示）。

## 掲載ページ上部の帯の背景（2026-11-14、運営者指示・全社共通ルール）

- 掲載済みの事務所は、ページ上部の帯（t-pagehero）に、その事務所の公式サイトの画像を背景として敷く。`tantei-portal-tools/listed_bg.py` が listed-hero.yml の中で毎回実行（承認されれば自動）。
- 画像は `img/listed/<届出番号>-bg.webp`、取得元は `img/listed/bg.json`。ロゴ・文字だけのバナー・og画像は使わず、良い画像がなければホームページの画面（`<届出番号>.webp`）をぼかして使う。
- 紹介文（biz-svc）は biz_extra.json を直しても再生成されない。紹介文を直すときは「掲載内容の編集」として GAS に送り、承認する（keepPhotos に今の写真URLを入れること）。

## 市区町村ページの「データで見る〇〇の探偵事務所」（2026-11-16、運営者指示「〇〇市 探偵」対策）

- `tantei-portal-tools/render_city_extra.py` が全676の市区町村ページに書き足す：届出をした時期（番号の3〜4桁目）、近くの市区町村（業者の位置から距離。位置が食い違う市区町村は使わない）、管轄の家庭裁判所、よくある質問2問（画面とFAQPage）。
- 家庭裁判所は `tantei-portal-data/family_courts.json`（裁判所サイトの管轄区域表から作成）。
- `<!--city-extra-->`〜`<!--/city-extra-->` を毎回作り直す。listed-hero.yml の中で毎回実行（フルビルドで消えても戻る）。

## 掲載フォームの公式LINE欄・掲載時の探偵社名（2026-11-16）

- edit.html の「公式LINEのURL」（id=lineUrl）は GAS に別キーでは送らない。送信時に URL 欄の最後へ `LINE https://lin.ee/...` としてまとめる（urlWithLine）。掲載ページ（GAS・build_site）とトップの近くのカードは、URL欄の line.me / lin.ee を「LINEで相談する」ボタンにするので、GASの変更は不要。編集時は URL 欄から LINE を取り出して欄に戻す（splitLine）。
- 「事務所名」欄は「掲載時の探偵社名（屋号）」に改名し、下に今の掲載名（all.json）を表示。キーは従来どおり dispName/dispKana。

## 申込者あてメール（2026-11-16、GAS バージョン64・VERSION 2026-11-16a）

- 承認時：approvedMailSubject_/approvedMailBody_。掲載充実は「掲載ページを公開しました」（掲載ページ・マイページ・リンクの貼り付けコード・紹介のお願い）、掲載内容の編集は短い版。リンク確認から自動承認したときはリンクの段が「確認しました」になる（doApprove_ の opts.linkVerified）。
- リンク設置確認フォーム：linkCheckApplicantMail_ が、その届出番号の申込メールあてに「確認できました／確認できませんでした」を送る（同じ番号へは10分に1通）。自動で掲載まで済んだときは承認メールだけ。
- GAS の手元の正本は C:\Users\racoo\detective-portal\gas\Code.gs（Web上と一致を確認してから反映した）。
- リンクの自動確認（GAS v65・VERSION 2026-11-16b）：autoLinkCheck が毎日6時（トリガー）に、未承認の「掲載充実」申込（90日以内）のホームページを見に行く。リンク＋届出番号（管理番号）があれば自動承認、リンクだけなら運営者にワンクリック承認リンクを送り申込者に「確認しました」。確認済みは Script Properties の alc:<submitId>。手動実行は <exec>?mode=linkauto&key=<BOOTSTRAP_KEY>&do=run（do=install でトリガー作り直し）。

- 表示番号を事業者が選ぶ（2026-11-20、GAS バージョン74・VERSION 2026-11-20c、運営者指示）：`disp-no.js`（contact.html / edit.html）が、all.json の j がある業者にだけ届出番号欄の下へ2つの番号の選択肢を出し、`payload.dispNo` で送る。GAS は「ページ番号か、その業者の管理番号」だけ受け付けて fields.inputNo に入れ、承認時に display_no.json へ。ページ番号へ戻す希望は自動では戻らない（ご要望内容の先頭に出るので、display_no.json から手で外す）。

## 管理番号でも検索に出るように（2026-11-16、運営者指示「あくまで検索にヒットさせるだけ」）

- `tantei-portal-tools/render_kanri_no.py`：all.json の j（管理番号）がある約2,560社の掲載ページに、届出情報の最後へ2つの番号を併記した一文（`<!--kno-->`）と、構造化データ identifier に管理番号を追加。表示番号・URL・リンクは変えない。display_no.json の業者は対象外（render_display_no.py が両方出す）。listed-hero.yml で毎回実行。

## 地図のピン（2026-11-17、運営者指示「掲載しているところは全件ピンを立てる・今後の新規も必ず」）

- `tantei-portal-tools/listed_geo.py` が掲載済み（all.json の m=0）全社の位置を国土地理院の住所検索で求め、`tantei-portal-data/listed_geo.json` に書く。住所は biz_extra.json の officeAddress（無ければ届出住所の市区町村まで。届出住所の番地は使わない）。〒・ビル名などで失敗するので、短くしながら順に試す。listed-hero.yml の中で毎回実行（承認＝biz_extra.json / all.json の更新で動く）。
- 地図（トップの地図・近くの掲載済み・map.html）の `tkOfficeGeo` はこのファイルを先に読み、まだ載っていない新しい掲載だけブラウザで検索する。index.html・map.html・build_site.py（NEAR_JS とトップのテンプレート）の3か所に同じものがある。
- listed-hero.yml の書き戻し（2026-11-17）：承認（GAS）と同時に走って rebase が競合したら、最新の main に戻し、撮影・背景画像・listed_geo.json は直前の結果を戻したうえで `tantei-portal-tools/listed_all.sh`（組み直しの全スクリプト）をやり直して再コミットする（最大6回）。GAS 側の変更は消さない。最後まで push できなければジョブが失敗表示になる。組み直しのスクリプトを足したら listed_all.sh にも足すこと。

## 「同じ市区町村のほかの届出業者」の一覧（2026-11-18、運営者指示「承認の自動処理に組み込んで」）

- 承認で屋号（dispName）が変わると、GAS は本人のページと一覧ページの名前は直すが、ほかの業者ページの「〇〇のほかの届出業者」の一覧は直さない。`tantei-portal-tools/render_neighbors.py` が all.json から全ページの一覧を作り直す（同じ市区町村を届出番号順に並べ、本人の次から8件・最後まで行ったら先頭に戻る。見出しは「8件を表示・全N件」）。変わったページだけ書き換え、「このページの更新日」を今日にする。
- listed-hero.yml（render_display_no.py の前）と listed_all.sh で毎回実行。all.json の更新でも listed-hero.yml が動くようにした。
- サイト全体の整合性点検は運営者PCの detective-portal/fix/audit.py（リポジトリ外）。

## 検索エンジン向けの設定（2026-11-18）
- noindex は contact.html と edit.html（フォーム）だけ。業者ページ・一覧・コラムは index 維持。転送ページと mypage/ は例外。
- robots.txt で noindex のページをブロックしない（Google が noindex を読めなくなる）。sitemap に noindex・転送・?付きURLを入れない。
- 構造化データの Dataset（data.html）は license 必須（data.html#cite の引用条件を指す）。
- 点検は `python tantei-portal-tools/seo_check.py`。push のたびに seo-check.yml が自動で実行し、外れたら失敗する。

## トップの「最近掲載された探偵社」（2026-11-18、運営者指示「よくある質問の上に」）
- `tantei-portal-tools/render_recent.py` が index.html の `<!--recent-listed:start-->`〜`end` を書き換える（無ければよくある質問の直前に入れる＝フルビルド後も戻る）。掲載から30日以内・新しい順に最大12件、足りなければ最新4件。
- 掲載日は `tantei-portal-data/listed_dates.json`（permitted.json に新しく入った日を自動記録。2026-11-11以前の掲載は移転日の11/11）。listed-hero.yml と listed_all.sh で毎回実行。

## sitemap.xml の lastmod（2026-11-18、運営者指示「日付は正しくして」）
- `tantei-portal-tools/make_sitemap.py` が作る。lastmod は「見える中身（タイトル・説明文・本文の文字）が変わった日」。リンク属性や画像の ?v= だけの変更では変わらない。前回の日付とハッシュは `tantei-portal-data/sitemap_lastmod.json`。
- listed-hero.yml と listed_all.sh で毎回実行。手元の detective-portal/make_sitemap.py もこれを呼ぶ。ページを追加・更新したら push 前にこれを実行すること（git の日付は使わない）。

## リンク設置の確認方法（2026-11-18、GAS バージョン71・VERSION 2026-11-18b、運営者指示「リンクを張ってくれているのに読めていない」）
- リンク確認フォーム（linkCheckReply_）とリンクの自動確認（autoLinkCheck）は、どちらも `findBacklink_` で探す。知らされたページになければ、そのページ・トップのリンクと sitemap.xml から、リンク集・会社概要・コラムなどらしいページを優先して同じサイト内を最大30ページ見る。届出番号（管理番号）が載っているかも同時に見る。
- 取りに行くときはブラウザと同じ User-Agent を使う（「Google-Apps-Script」を名乗ると断るサーバーがある）。
- それでも相手のサーバーが Google からの読み込みを断る場合（例: researchmiyagi-fukushima.com は 403）は「自動では読めませんでした」として、申込者には「担当者が目で確認します（再送は不要）」、運営者には承認リンク付きで知らせる。申込者に「見つかりませんでした」とは送らない。
- 試し: `<exec URL>?mode=linktest&key=<BOOTSTRAP_KEY>&url=<URL>&id=<届出番号>`（記録・メールなし）。

## 一覧の掲載済みの並び（2026-11-19、運営者指示「文字の量で掲載順位が変わるように」）
- `tantei-portal-tools/render_listed_order.py` が都道府県・市区町村ページの pref-row-featured の行を、biz_extra.json の文章項目の文字数（空白・【見出し】・URL・写真・電話は数えない）が多い順に並べ替える。同数は今の順。listed-hero.yml と listed_all.sh で毎回実行。

## 賀詞交歓会のバナー（2026-11-19、運営者指示）
- `tantei-portal-tools/render_gashi_banner.py` がトップ・都道府県・市区町村ページの `<main ...>` 直後に `<!--gashi-banner:start-->`〜`end` を入れる（背景 img/pr/gashi-banner-bg.webp、カウントダウンはJS）。2027-01-13を過ぎた実行で自動撤去。listed-hero.yml と listed_all.sh で毎回実行。

## 都道府県コラムの予約公開（2026-11-19、運営者指示「46都道府県×3本を1日3本ずつ・新着に入れない・県ページに入れる」）
- 県のコラムは `<県slug>/column/` に置く（大分県と同じ構造）。県ページには `<!--pref-col-->`〜`<!--/pref-col-->` の「〇〇県のコラム」欄、市区町村ページの「選ぶときのポイント」に県のコラムへの案内。県の記事はトップ・コラム一覧・サイドバーの新着に出さない（コラム一覧の下に「都道府県のコラム」の入口）。
- 予約分は **column-queue ブランチ** の `queue/<日付>/`（manifest.json・files/・box.html）。`publish-pref-columns.yml` が毎朝7時（JST）に `tantei-portal-tools/publish_pref_columns.py` で公開し、`tantei-portal-data/pref_columns_published.json` に記録（公開済みの日付は再適用しない）。
- 記事の原稿・生成は運営者PCの detective-portal（columns/<slug>.html、columns/pref_pack/：SPEC.md・packs.json・schedule.json・meta/・build_queue.py）。

## 県コラムは3日に1本・2週間ごとの効果測定（2026-11-28 運営者指示）
- 予約は1本ずつ3日おき（2026-11-29〜2027-11-12、117本）。作り直しは detective-portal/columns/pref_pack/build_queue1.py（schedule1.json）。旧 build_queue.py（1日1県）は使わない。
- 1本ずつ出すため、build_columns.py の relink が「まだ公開日が来ていない記事」へのリンクを外して文字だけにする。後の日付のフォルダには同じ県の公開済み記事をリンクを付け直した版で入れ直している。
- 効果測定はサイト全体を2週間に1回（Windowsタスク「探偵検索_効果測定_2週ごと」、2026-12-12から9:30）: detective-portal/fix/col_measure/site_measure.py（＋県コラムは col_measure.py）。結果はデスクトップ「探偵検索_効果測定_YYYYMMDD.txt」。リライトは候補から数ページずつ。

## 更新・訂正履歴（changelog.html）の書き方（2026-11-20 運営者指示・徹底）
- 1項目1文で短く。件数・番号・地名の例などの細かい情報は書かない
- **コラム関連（追加・公開・一覧の変更など）は一切書かない**
- **個々の業者名・屋号・届出番号は書かない**
- **個々の業者ページの作業（追加・削除・屋号や電話番号の変更・整形など）は書かない**（2026-11-20 指示）。件数が変わったときは「掲載件数の表記を全国N件に更新」だけ

## 電話番号の掲載（2026-11-20 運営者指示）
- 申込・編集フォームは「代表電話番号」（id=pubphone・公開）と「担当者電話番号」（id=contact・非公開、運営からの連絡用）に分けている。
- 業者ページに出すのは代表電話番号（pubphone）だけ。担当者電話番号（シートF列）は手作業の修正でも絶対に掲載しない。

## 名簿より後に届出をした業者の申込（2026-11-20、GAS バージョン72・VERSION 2026-11-20a）
- contact.html / edit.html の届出番号欄の下に `new-reg.js` が入口（「検索しても届出番号が見つからない方」）を出す。開くと届出年月日・公安委員会・業者名・ふりがな・所在地・届出証明書の写真。`?new=1` で開いた状態。トップ検索の0件表示からもここへ案内（index.html と build_site.py の no-hit）。
- 送信は type='new'。GAS はシート種別「新規届出」で記録し、J列の fields.newReg に届出情報と証明書のDrive URL（非公開・公開リンクにしない）。運営者メールに証明書を添付。
- 掲載の手順：証明書を目で確認 → 既存の手順（detective-portal/data/batch_N.csv に1行 → build_site.py → fix/ids.txt に番号を書いて fix/splice.py → 件数表記+1 → make_sitemap.py → push）→ シートの種別を「掲載充実」に変える（リンクの自動確認に乗せるため）→ ワンクリック承認。
- 「新規届出」の行はリンク確認フォームの自動承認（findPendingUpgradeRow_）に乗らない。

## マイページからの編集は即時反映（2026-11-20、GAS バージョン73・VERSION 2026-11-20b、運営者指示）
- マイページにログイン中（localStorage `tk_mypage` のトークンの id が届出番号と同じ）に edit.html から送ると `mpToken` を付ける。GAS は verifyToken_ で本人と確かめたら、運営の承認なしにその場で doApprove_ して反映する。探偵社名・電話番号・URL も承認なし（運営者指示）。
- 運営者への通知メールは送らない（反映に失敗したときだけ送る）。業者には承認と同じ「反映しました」メール。
- 記録：シートに種別「掲載内容の編集」の行が残り、ご要望内容の先頭に「【マイページから編集・即時反映】■ 変更点」（変更前→変更後）。運営者に聞かれたらここを見る。
- マイページを通さない edit.html からの編集は、従来どおり運営者のワンクリック承認。

## 運営への通知メールの宛先（2026-11-20、GAS バージョン75・VERSION 2026-11-20d、運営者指示）
- 掲載申込・編集・リンク確認などの運営あて通知は info@exeresearch.jp に届く（Code.gs の NOTIFY_TO）。業者あてメールの差出人は従来どおりスクリプト所有者のGmail。

## メディア・報道関係の方へ（media.html、2026-11-22 運営者指示）
- 届出データの提供と取材の案内ページ。本文は運営者PCの detective-portal/make_media.py で作る（policy.html を型にする）。代表者名・メール・電話番号の掲載は運営者が了承済み。
- ヘッダー（「掲載のお申込み」の次）とフッターのリンクは `tantei-portal-tools/render_media_link.py` が全ページに入れる（何度実行しても同じ）。listed-hero.yml・listed_all.sh・publish-pref-columns.yml で毎回実行。手元でページを作り直したら、push 前にこれを実行すること。
- 2つの番号の案内（`<!--kno-->`）は、2026-11-22 から掲載証のすぐ下に出す（display_no.json の業者にも、欄の名前なしで出す）。
- 監修者の肩書は「探偵業界アナリスト・探偵業データ研究家／合同会社EXE RESEARCH 代表」（2026-11-22 運営者指示）。コラムは `tantei-portal-tools/render_supervisor_role.py` がそろえる（publish-pref-columns.yml で毎回実行。予約分は古い肩書で作ってあるため）。
- 都道府県ページの一覧は、全画面幅で最初の10件だけ表示し、残りはボタンで開閉する（2026-11-22 運営者指示）。部品は運営者PCの detective-portal/pref_sp.py（`<!--pref-sp--><!--fold10-->`）。絞り込み欄に入力中と、#n<届出番号> で開いたときは自動で全件表示。市区町村ページは従来どおりスマホだけ30件。

## 都道府県ページの「データで見る〇〇の探偵事務所」（2026-11-22、運営者指示「全都道府県で公開」）
- `tantei-portal-tools/render_pref_extra.py` が47都道府県ページの一覧のすぐ後に書き足す：要点（件数・全国順位・人口10万人あたり）、多い市区町村の上位10、届出をした時期、管轄の家庭裁判所、よくある質問3問（画面とFAQPage）。
- 数字は all.json と `tantei-portal-data/pref_population.json`（令和7年国勢調査の都道府県人口）から毎回計算。`<!--pref-extra-->`〜`<!--/pref-extra-->` を作り直す。listed-hero.yml と listed_all.sh で毎回実行（件数が変わっても自動で直る）。
- 料金の目安は根拠データが無いので入れていない。

## 業者ページの定型文とモザイク（2026-11-25）
- 検索表示の急落（11/20〜、登録推定2,370→523）への対策。未掲載ページの注意書き3つを短文に、モザイクは中身の文字なし `<span class="mosaic" aria-hidden="true" data-n="8"></span>`（幅は portal.css の data-n）。portal.css は ?v=20261125a。
- 書き換えは detective-portal/fix/thin_notes_1125.py、生成元は build_site.py、承認GASは v78（VERSION 2026-11-25a）で旧・新どちらの書き方でも承認できる。ダミー文字「非」を本文に戻さないこと。

## 未掲載ページを「確認できている届出情報」の表示に（2026-11-27、東京都で試行・運営者指示）
- 公開範囲は変えず、表示だけ変える。判子「確認できている届出情報」・カード下の文字も同じ・英字は Registration Record・パンくずは「届出情報」。住所は町名まで（モザイクなし）、代表者の行は出さない。注意書きは「所在地は町名までを掲載しています。」「事業者から提供された追加情報はありません。」＋「届出は、公安委員会が調査の能力や信用を保証するものではありません。」。ボタンは「事業者の方：情報を追加する（無料）」。タイトル・H1・説明文・URLは変えない。
- 今は東京都の未掲載 1,219 ページだけ。ほかの県は従来の表示のまま。効果を見てから広げる。
- 変換は運営者PCの detective-portal/fix/record_view_1127.py <repo> <都道府県名> --write。承認GASは v79（VERSION 2026-11-27a）で、従来の表示・この表示のどちらでも承認できる（承認すると掲載証の表示に戻し、上の3つ目の注意書きは消す）。
- **注意: build_site.py は従来の表示で書き出す。東京都の業者ページを作り直したら、上の変換をもう一度実行すること。** カード内の `</dd>` の後の空行（`\n\n</dl>`）は、承認時に代表者の行を差し込む目印なので消さない。

## 都道府県の件数表記をそろえる（2026-11-27）
- `tantei-portal-tools/render_counts.py` が、都道府県・市区町村ページなどの「〇〇県 123件」（t-stat）と地方の都道府県リスト（`<small>123</small>`）を all.json の実数にそろえる。業者の追加・削除のあとに古い数字が残り、同じページの中で食い違っていた（794ページ中566ページ）。listed-hero.yml と listed_all.sh で毎回実行する。

## 種類別のサイトマップ（2026-11-28、運営者承認）
- `make_sitemap.py` が sitemap.xml（全件・今までどおり）に加えて、同じ行を3つに分けた `sitemap-main.xml`（業者ページ以外）・`sitemap-biz-rich.xml`（掲載済み＋biz_web.json に紹介文がある業者）・`sitemap-biz.xml`（それ以外の業者）を書く。robots.txt に4つとも記載し、Search Console（sc-domain:tantei-kensaku.jp）にも送信済み。
- sitemap.xml は GAS・delist.py・週次記録が読むので、分割後も全件のまま残す。種類ごとの登録率は Search Console の「ページ」でサイトマップを選ぶと見られる。

## 掲載フォームの自動送信（スパム）対策（2026-12-01、GAS バージョン80・VERSION 2026-12-01a、運営者指示）
- 12/1 に、でたらめな文字列の申込・編集・削除希望が6件届いた（承認・反映はなし。受付の自動返信が第三者のメールアドレスへ送られた）。
- contact.html / edit.html は `form-guard.js` を読み込み、送信時に `FG.guard(payload)` が `hp`（人には見えない入力欄 #fgw）・`el`（開いてから送信までのミリ秒）・`rc`（reCAPTCHA v3 のトークン、action は contact）を足す。サイトキーは form-guard.js の先頭。
- GAS の `botCheck_`（contactReply_ の先頭）が断る条件: hp に値がある／el が無い・3秒未満／お名前が英字だけ12文字以上かつ連絡先が0以外で始まる数字だけ／reCAPTCHA のトークンが無い・無効・スコア 0.3 未満（`RC_MIN_SCORE`）。断った送信はシート「自動送信ブロック」に理由つきで残し、「問い合わせ」シートにもメールにも出さない。
- マイページにログインした本人の編集（mpToken が有効）は対象外。リンク確認フォーム（linkcheck.html）には入れていない。
- reCAPTCHA の秘密キーは Script Properties の `RECAPTCHA_SECRET`（外すと reCAPTCHA の判定だけ止まり、ほかの3つは続く）。キーは Google Cloud のプロジェクト claude-google-api にある（月1万回の判定まで無料）。
- フォームから mode:'contact' を送る箇所を増やすときは、必ず FG.guard を通すこと（通さないと el が無く、すべて断られる）。

## 全国調査業連盟（全調連）の加盟バッジ（2026-12-07、運営者指示）
- `tantei-portal-tools/render_zenchoren.py` が `tantei-portal-data/zenchoren.json` の加盟業者に「全国調査業連盟加盟」（連盟の紋章 img/zenchoren-emblem.webp つき）を付ける：業者ページ（掲載済みはカード先頭、未掲載は `<!--biz-facts-->` の直前）、都道府県・市区町村一覧の行（同じ文言）、about.html の「全国調査業連盟の加盟表示」節、トップ検索欄の「全国調査業連盟加盟事業者様から探す」ボタン（押すと検索欄の中に加盟事業者の一覧が開く・届出番号順。別枠の欄は運営者指示で削除）。`<!--zcr-->` / `<!--zcr-about-->` で囲み、何度実行しても同じ。
- **表示だけで、検索・一覧の並び順は変えない**（運営者は全調連の監事。about.html とバッジの注記にその旨を明記）。加盟・脱退は zenchoren.json を直して push（listed-hero.yml が動く）。listed_all.sh にも入れてある。

