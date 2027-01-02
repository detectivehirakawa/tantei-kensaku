"""都道府県ページに、その都道府県だけの情報を書き足す（2026-11-22 案。運営者の確認待ち）。

  python tantei-portal-tools/render_pref_extra.py --preview tokyo <出力先.html>   # 公開ファイルは変えず、確認用のHTMLを作る
  python tantei-portal-tools/render_pref_extra.py                                   # ENABLED の都道府県に書き込む（今は空＝何もしない）

書き足す内容（all.json・pref_population.json・family_courts.json から作る。APIは呼ばない）
  1. 要点（件数・全国順位・全国に占める割合・人口10万人あたり）
  2. 届出業者が多い市区町村（上位10・各ページへのリンク）
  3. 届出をした時期
  4. 管轄の家庭裁判所
  5. よくある質問（画面と FAQPage）
  6. 離婚件数・離婚率（pref_divorce.json：厚生労働省 人口動態統計。2026-12-11 追加）
  7. 探偵とのトラブルの相談先＝都道府県の消費生活センター（pref_consumer.json。2026-12-11 追加）
  8. 当サイトに掲載している探偵事務所の紹介（biz_extra.json の事務所みずからの記入。2027-01-03 追加）
  9. 扱う調査の種類の件数（biz_web.json＝ホームページで確認できた事務所の集計。事務所名は出さない。2027-01-03 追加）
<!--pref-extra-->〜<!--/pref-extra--> の間を毎回作り直すので、何度実行しても同じ結果になる。
"""
import json
import os
import re
import sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tantei-portal-data")
ENABLED = "ALL"      # 2026-11-22 運営者指示「全都道府県で公開」
A, B = "<!--pref-extra-->", "<!--/pref-extra-->"
STYLE = ("<style>.pref-extra p{line-height:1.9;margin:.4em 0 .9em}.pref-extra h3{font-size:1rem;margin:1.5em 0 .5em;color:#0f4fa8}"
         ".pref-extra .px-kpi{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:.6em 0 1em}"
         ".pref-extra .px-kpi div{background:#f4f8fd;border:1px solid #d6e2f0;border-radius:8px;padding:10px 12px}"
         ".pref-extra .px-kpi small{display:block;font-size:.78rem;color:#4a5665;line-height:1.4;margin-bottom:4px}.pref-extra .px-kpi b{display:block;font-size:1.25rem;line-height:1.3;color:#0f4fa8}"
         ".pref-extra .cx-bar{display:flex;align-items:center;gap:10px;margin:6px 0;font-size:.9rem}.pref-extra .cx-k{width:8.5em;flex:none}"
         ".pref-extra .cx-k a{text-decoration:none}.pref-extra .cx-t{flex:1;height:12px;background:#e8eef6;border-radius:6px;overflow:hidden}"
         ".pref-extra .cx-t i{display:block;height:100%;background:#1668d8}.pref-extra .cx-v{width:4em;text-align:right;font-weight:700}"
         ".pref-extra .cx-court{background:#f4f8fd;border-left:3px solid #1668d8;padding:10px 14px;margin:.6em 0;line-height:1.8}"
         ".pref-extra .px-note{font-size:.82rem;color:#4a5665}.pref-extra details{border-top:1px solid #d6e2f0;padding:10px 0}"
         ".pref-extra details:last-of-type{border-bottom:1px solid #d6e2f0}.pref-extra summary{cursor:pointer;font-weight:700;line-height:1.7}"
         ".pref-extra details p{margin:.5em 0 0}</style>")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def city_name(slug_path):
    """tokyo/minato → 港区（市区町村ページの <title> から）。"""
    p = os.path.join(ROOT, slug_path + ".html")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        m = re.search(r"<title>(.*?)の探偵事務所", f.read(4000))
    return m.group(1) if m else None


def bar(label, n, top, unit="件"):
    return (f'<div class="cx-bar"><span class="cx-k">{label}</span><span class="cx-t"><i style="width:{max(1, round(n * 100 / top))}%"></i></span>'
            f'<span class="cx-v">{n:,}{unit}</span></div>')


def build(slug):
    rows = load(os.path.join(ROOT, "all.json"))
    pop = load(os.path.join(DATA, "pref_population.json"))
    courts = load(os.path.join(DATA, "family_courts.json")).get(slug)
    dv_all = load(os.path.join(DATA, "pref_divorce.json")) if os.path.exists(os.path.join(DATA, "pref_divorce.json")) else None
    cs_all = load(os.path.join(DATA, "pref_consumer.json")) if os.path.exists(os.path.join(DATA, "pref_consumer.json")) else None
    mine = [r for r in rows if r["s"] == slug]
    if not mine:
        return None
    pref = mine[0]["p"]
    n, total = len(mine), len(rows)
    by_pref = Counter(r["p"] for r in rows)
    rank = [p for p, _ in by_pref.most_common()].index(pref) + 1
    ratio = {p: by_pref[p] * 100000 / pop[p] for p in by_pref if pop.get(p)}
    avg = total * 100000 / sum(pop[p] for p in ratio)
    rrank = sorted(ratio, key=lambda p: -ratio[p]).index(pref) + 1
    listed = sum(1 for r in mine if r.get("m") == 0)
    cities = Counter(r["c"] for r in mine if r.get("c")).most_common()
    named = [(city_name(c), c, k) for c, k in cities]
    named = [x for x in named if x[0]]
    top10 = named[:10]
    top3 = sum(k for _, _, k in named[:3])
    years = Counter(2000 + int(r["i"][2:4]) for r in mine)
    recent = sum(v for y, v in years.items() if y >= 2024)
    groups = [("2010年まで", sum(v for y, v in years.items() if y <= 2010)), ("2011〜2019年", sum(v for y, v in years.items() if 2011 <= y <= 2019)),
              ("2020〜2023年", sum(v for y, v in years.items() if 2020 <= y <= 2023)), ("2024年以降", recent)]
    peak = max((y for y in years if y <= 2025), key=lambda y: years[y])
    more = "多い" if ratio[pref] > avg else "少ない"
    rk = "最も" if rank == 1 else f"{rank}番目に"

    h = [A, f'<section class="t-box pref-extra" id="pref-data">{STYLE}', f'<h2 class="t-sub-h">データで見る{pref}の探偵事務所</h2>']
    h.append(f'<p>{pref}で探偵業の届出をしている探偵事務所・興信所は<b>{n:,}件</b>で、47都道府県のなかで<b>{rk}</b>多く、全国{total:,}件の{n * 100 / total:.1f}%にあたります。'
             f'人口10万人あたりでは{ratio[pref]:.2f}件で、全国平均（{avg:.2f}件）より{more}水準です（都道府県公安委員会への届出情報・令和8年5月31日時点）。</p>')
    h.append('<div class="px-kpi">'
             f'<div><small>届出業者数</small><b>{n:,}件</b></div><div><small>全国での順位</small><b>{rank}位</b></div>'
             f'<div><small>人口10万人あたり</small><b>{ratio[pref]:.2f}件</b></div><div><small>人口あたりの順位</small><b>{rrank}位</b></div>'
             f'<div><small>当サイトに掲載済み</small><b>{listed}件</b></div></div>')
    # 8. 掲載している事務所の紹介（事務所みずからの記入だけを使う）
    ex = load(os.path.join(DATA, "biz_extra.json")) if os.path.exists(os.path.join(DATA, "biz_extra.json")) else {}
    lst = [(r, ex.get(r["i"]) or {}) for r in mine if r.get("m") == 0]
    if lst:
        h.append(f'<h3>{pref}で当サイトに掲載している探偵事務所</h3>')
        h.append(f'<p>{pref}の届出業者{n:,}件のうち、事務所みずから調査の内容・料金・対応エリアを記入して掲載しているのは<b>{len(lst)}件</b>です。'
                 '事務所名を押すと、料金や相談方法までくわしく見られます。</p>')
        for r, e in lst:
            nm = (e.get("dispName") or r["n"]).strip()
            cn = city_name(r["c"]) if r.get("c") else None
            catch = re.sub(r"\s+", " ", (e.get("catch") or "")).strip()
            if len(catch) > 120:
                catch = catch[:118] + "…"
            meta = []
            ty = [t for t in (e.get("types") or []) if isinstance(t, str) and len(t) <= 16][:5]
            if ty:
                meta.append("調査の種類：" + "・".join(ty))
            ar = re.sub(r"\s+", " ", (e.get("area") or "")).strip()
            if ar:
                meta.append("対応エリア：" + (ar if len(ar) <= 40 else ar[:38] + "…"))
            h.append(f'<div class="cx-court"><b><a href="./biz/{r["i"]}.html">{esc(nm)}</a></b>' + (f'（{esc(cn)}）' if cn else "")
                     + (f'<br>{esc(catch)}' if catch else "")
                     + (f'<br><span class="px-note">{esc(" ／ ".join(meta))}</span>' if meta else "") + '</div>')
    # 9. 扱う調査の種類（ホームページで確認できた事務所の集計）
    web = load(os.path.join(DATA, "biz_web.json")) if os.path.exists(os.path.join(DATA, "biz_web.json")) else {}
    wt = [web[r["i"]]["types"] for r in mine if isinstance(web.get(r["i"]), dict) and web[r["i"]].get("types")]
    tc = Counter(t for ts in wt for t in set(ts)).most_common(7)
    if len(wt) >= 5 and tc:
        h.append(f'<h3>{pref}の探偵事務所が扱う調査の種類</h3>')
        h.append(f'<p>{pref}の届出業者のうち、ホームページで調査の内容を確認できた{len(wt):,}件について、扱っている調査の種類を数えました。'
                 f'いちばん多いのは<b>「{esc(tc[0][0])}」の{tc[0][1]:,}件（{tc[0][1] * 100 / len(wt):.1f}%）</b>です。'
                 + (f'次いで「{esc(tc[1][0])}」が{tc[1][1]:,}件、「{esc(tc[2][0])}」が{tc[2][1]:,}件です。' if len(tc) >= 3 else '') + '</p>')
        for t, k in tc:
            h.append(bar(esc(t), k, tc[0][1]))
        h.append('<p class="px-note">各事務所のホームページに書かれている内容を、当サイトが確認して数えたものです。1つの事務所が2つ以上の調査を扱う場合は、それぞれに数えています。'
                 'ホームページのない事務所は含みません。</p>')
    if top10:
        h.append(f'<h3>{pref}で探偵事務所が多い市区町村</h3>')
        h.append(f'<p>{pref}の届出業者がいちばん多いのは<b>{top10[0][0]}の{top10[0][2]}件</b>です。'
                 + (f'上位3つ（{"・".join(x[0] for x in named[:3])}）を合わせると{top3:,}件で、{pref}全体の{top3 * 100 / n:.1f}%を占めます。' if len(named) >= 3 else '')
                 + '市区町村の名前を押すと、その地域の一覧を見られます。</p>')
        for nm, c, k in top10:
            h.append(bar(f'<a href="./{c}.html">{esc(nm)}</a>', k, top10[0][2]))
        if len(named) > 10:
            h.append(f'<p class="px-note">届出業者がある市区町村は、{pref}内に{len(named)}あります。ページ上部の「市区町村から探す」からすべて選べます。</p>')
    h.append('<h3>届出をした時期</h3>')
    h.append(f'<p>{pref}の届出業者{n:,}件が、探偵業の届出をした年の内訳です（届出番号の3〜4桁目から集計）。<b>2024年以降に届出をした新しい事務所が{recent:,}件</b>あり、'
             f'全体の{recent * 100 / n:.1f}%を占めます。1年あたりでは{peak}年の{years[peak]:,}件が最多です。</p>')
    top = max(v for _, v in groups) or 1
    for k, v in groups:
        h.append(bar(k, v, top))
    h.append('<p class="px-note">届出の年が古いほど良いというわけではありません。移転や法人化で届出をし直した事務所もあります。2026年は5月31日までの数です。</p>')
    # 事務所名に使われている言葉（2026-12-24 追加。all.json の表示名を数えるだけ）
    words = [("探偵", ("探偵",)), ("興信所", ("興信所",)), ("リサーチ", ("リサーチ",)), ("調査", ("調査",)), ("便利屋", ("便利屋",)), ("行政書士", ("行政書士",))]
    wc = [(lab, sum(1 for r in mine if any(k in r["n"] for k in ks)), sum(1 for r in rows if any(k in r["n"] for k in ks))) for lab, ks in words]
    shown = [(lab, a, b) for lab, a, b in wc if a > 0]
    if shown and n >= 5:
        tan, kou = wc[0], wc[1]
        cmp2 = "高い" if tan[1] * total > tan[2] * n else ("同じ" if tan[1] * total == tan[2] * n else "低い")
        h.append(f'<h3>{pref}の事務所名に多い言葉</h3>')
        h.append(f'<p>{pref}の届出業者{n:,}件のうち、名前に<b>「探偵」が入る事務所は{tan[1]:,}件（{tan[1] * 100 / n:.1f}%）</b>です。全国では{tan[2] * 100 / total:.1f}%なので、全国より{cmp2}割合です。'
                 + (f'「興信所」が入る事務所は{kou[1]:,}件（{kou[1] * 100 / n:.1f}%）です。' if kou[1] else f'「興信所」が入る事務所は{pref}にはありません。')
                 + '探偵と興信所は呼び方の違いで、どちらも同じ探偵業の届出をしています。</p>')
        top = max(a for _, a, _ in shown)
        for lab, a, _ in shown:
            h.append(bar(f'「{lab}」が入る', a, top))
        h.append('<p class="px-note">届出の名前（屋号）に入っている言葉を数えたものです。1つの名前に2つ以上の言葉が入る場合は、それぞれに数えています。名前だけでは調査の内容は決まりません。</p>')
    dv = (dv_all or {}).get("prefs", {}).get(pref)
    if dv and dv.get("count") and dv.get("rate") is not None:
        rates = {k: v["rate"] for k, v in dv_all["prefs"].items() if v and v.get("rate") is not None}
        drank = sorted(rates, key=lambda k: -rates[k]).index(pref) + 1
        nat = dv_all["national"]["rate"]
        cmp_ = "高い" if dv["rate"] > nat else ("同じ" if dv["rate"] == nat else "低い")
        yr = dv_all["year"]
        h.append(f'<h3>{pref}の離婚件数と離婚率</h3>')
        h.append(f'<p>{yr}年に{pref}で届け出られた離婚は<b>{dv["count"]:,}件</b>で、人口千人あたりの離婚率は<b>{dv["rate"]:.2f}</b>です。'
                 f'全国の離婚率（{nat:.2f}）より{cmp_}水準で、47都道府県のなかで{drank}番目に高い率です。</p>')
        h.append('<div class="px-kpi">'
                 f'<div><small>離婚件数（{yr}年）</small><b>{dv["count"]:,}件</b></div><div><small>離婚率（人口千対）</small><b>{dv["rate"]:.2f}</b></div>'
                 f'<div><small>離婚率の順位</small><b>{drank}位</b></div></div>')
        h.append(f'<p class="px-note">出典：<a href="{esc(dv_all["source_url"])}" target="_blank" rel="noopener">{esc(dv_all["source_title"])}</a>（{esc(dv_all.get("kind", ""))}）。'
                 '離婚の理由は、この統計には含まれていません。</p>')
    faq = [
        (f'{pref}に探偵事務所は何件ありますか？',
         f'{pref}公安委員会に探偵業の届出をしている探偵事務所・興信所は{n:,}件です（令和8年5月31日時点）。全国{total:,}件のうち{n * 100 / total:.1f}%で、47都道府県のなかで{rk}多い数です。'),
    ]
    if top10:
        faq.append((f'{pref}では、どの地域に探偵事務所が多いですか？',
                    f'いちばん多いのは{top10[0][0]}の{top10[0][2]}件です。' + (f'次いで{named[1][0]}の{named[1][2]}件、{named[2][0]}の{named[2][2]}件です。' if len(named) >= 3 else '')
                    + 'ただし、探偵は事務所の所在地の外でも調査をするので、事務所の場所だけで依頼先を決める必要はありません。'))
    faq.append((f'{pref}の探偵事務所が届出をしているか、確かめる方法はありますか？',
                f'探偵業を営むには、営業所ごとに都道府県公安委員会への届出が必要です。このページの一覧には、{pref}で届出をしている業者だけを載せています。'
                '事務所から聞いた届出番号や名前を、上の「業者名・住所で絞り込む」に入れると確かめられます。'))
    if lst:
        names = "、".join((e.get("dispName") or r["n"]).strip() for r, e in lst[:5])
        faq.append((f'{pref}で、当サイトに掲載している探偵事務所はありますか？',
                    f'{pref}では{len(lst)}件の事務所が、調査の内容や料金をみずから記入して掲載しています（{names}' + ('など' if len(lst) > 5 else '') + '）。'
                    '掲載は無料で、当サイトは探偵事務所から広告費や掲載料を受け取っていません。'))
    if len(wt) >= 5 and tc:
        faq.append((f'{pref}の探偵事務所は、どんな調査を扱っていますか？',
                    f'ホームページで調査の内容を確認できた{pref}の事務所{len(wt):,}件では、「{tc[0][0]}」を扱う事務所がいちばん多く{tc[0][1]:,}件です。'
                    + (f'「{tc[1][0]}」は{tc[1][1]:,}件、「{tc[2][0]}」は{tc[2][1]:,}件です。' if len(tc) >= 3 else '')))
    if courts:
        seen, lines = [], []
        for r in courts.get("rows", []):
            k = r["court"] + (" " + r["desk"] if r.get("desk") else "")
            if k not in seen:
                seen.append(k)
                area = "・".join(r["names"][:4]) + ("など" if len(r["names"]) > 4 else "")
                lines.append(f'<b>{esc(k)}</b>（{esc(area)}）')
        if lines:
            h.append(f'<h3>{pref}を管轄する家庭裁判所</h3>')
            h.append('<div class="cx-court">' + "<br>".join(lines[:8]) + '</div>')
            h.append('<p>浮気の証拠をもとに離婚調停などを申し立てるときの窓口です。調停は原則として<b>相手方の住所地</b>を管轄する家庭裁判所に申し立てます。'
                     f'管轄は<a href="{esc(courts.get("source", "https://www.courts.go.jp/"))}" target="_blank" rel="noopener">裁判所のサイト</a>で確かめられます。</p>')
    cs = (cs_all or {}).get("prefs", {}).get(pref)
    if cs and cs.get("name") and cs.get("tel"):
        hours = f'（{esc(cs["hours"])}）' if cs.get("hours") else ""
        name_html = f'<a href="{esc(cs["url"])}" target="_blank" rel="noopener">{esc(cs["name"])}</a>' if cs.get("url") else esc(cs["name"])
        h.append(f'<h3>{pref}で探偵とトラブルになったときの相談先</h3>')
        h.append(f'<div class="cx-court"><b>{name_html}</b>' + (f'（{esc(cs["city"])}）' if cs.get("city") else "")
                 + f'<br>相談電話 <a href="tel:{re.sub(r"[^0-9]", "", cs["tel"])}">{esc(cs["tel"])}</a>{hours}</div>')
        h.append('<p>探偵業者との契約や料金のトラブルは、都道府県の消費生活センターに相談できます。全国共通の<b>消費者ホットライン188</b>からも、近くの窓口につながります。'
                 '探偵業法では、契約の前に重要事項を書面で説明すること、契約したら契約内容の書面を渡すことが、探偵業者に義務づけられています（第8条）。'
                 '書面を受け取らないまま契約しないようにしましょう。</p>')
        faq.append((f'{pref}で探偵とトラブルになったら、どこに相談できますか？',
                    f'契約や料金のトラブルは、{cs["name"]}（相談電話 {cs["tel"]}）に相談できます。消費者ホットライン188に電話すると、近くの消費生活センターにつながります。'
                    '身の危険を感じるときは、すぐに警察（110番）へ連絡してください。'))
    if dv and dv.get("count") and dv.get("rate") is not None:
        faq.append((f'{pref}の離婚件数はどのくらいですか？',
                    f'厚生労働省の人口動態統計（{dv_all["year"]}年）では、{pref}の離婚件数は{dv["count"]:,}件、人口千人あたりの離婚率は{dv["rate"]:.2f}です（全国は{dv_all["national"]["rate"]:.2f}）。'))
    h.append(f'<h3>{pref}の探偵事務所についてよくある質問</h3>')
    for q, a in faq:
        h.append(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>')
    ld = {"@context": "https://schema.org", "@type": "FAQPage",
          "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    h.append('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>')
    h.append('</section>')
    h.append(B)
    return "\n".join(h)


def apply(html, block):
    html = re.sub(r"\n?" + re.escape(A) + r".*?" + re.escape(B) + r"\n?", "", html, flags=re.S)
    # 置き場所：業者の一覧と、その注記（<div class="note">）のすぐ後
    m = re.search(r'</table></div>\s*</section>(?:\s*<div class="note">.*?</div>)?', html, re.S)
    if not m:
        return None
    return html[:m.end()] + "\n" + block + "\n" + html[m.end():]


def main():
    if len(sys.argv) >= 4 and sys.argv[1] == "--preview":
        slug, out = sys.argv[2], sys.argv[3]
        t = apply(open(os.path.join(ROOT, slug + ".html"), encoding="utf-8").read(), build(slug))
        t = t.replace("<head>", f'<head><base href="file:///{ROOT.replace(os.sep, "/")}/"><meta name="robots" content="noindex">', 1)
        open(out, "w", encoding="utf-8").write(t)
        print("preview:", out)
        return
    slugs = sorted({r["s"] for r in load(os.path.join(ROOT, "all.json"))}) if ENABLED == "ALL" else list(ENABLED)
    n = 0
    for slug in slugs:
        p = os.path.join(ROOT, slug + ".html")
        block = build(slug)
        if not block or not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8", newline="").read()
        t = apply(s, block)
        if t and t != s:
            open(p, "w", encoding="utf-8", newline="").write(t)
            n += 1
    print(f"pref-extra: {n} pages")


if __name__ == "__main__":
    main()
