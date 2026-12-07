"""全国調査業連盟（全調連）の加盟業者に「全国調査業連盟 加盟」のバッジを付ける（2026-12-07 運営者指示）。

データ: tantei-portal-data/zenchoren.json
  { "url": "https://zenchoren.or.jp/members/",   … バッジのリンク先（加盟団体一覧）
    "members": { "<ページの届出番号>": "加盟団体名", ... } }

- 表示するのは「加盟している」という事実だけ。検索や一覧の並び順は変えない（運営者指示）。
- 当サイトの運営者は全調連の監事なので、そのことを about.html と業者ページの注記に書く。
- 書き込む位置（何度実行しても同じ結果。前回の分は消してから入れ直す）:
  1) 業者ページ biz/<番号>.html … 掲載済みはカード <div class="biz-card"> の先頭（<!--listed-v2--> の後）、未掲載は <!--biz-facts--> の直前に <!--zcr-->〜<!--/zcr-->
  2) 都道府県・市区町村ページ … 一覧の業者名リンクの直後に <!--zcr-->〜<!--/zcr-->
  3) about.html … 「運営者」の節の後に <!--zcr-about-->〜<!--/zcr-about-->
- 加盟をやめた業者は members から消して実行すれば、全ページから消える。

  python tantei-portal-tools/render_zenchoren.py
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "tantei-portal-data", "zenchoren.json")
OPEN, CLOSE = "<!--zcr-->", "<!--/zcr-->"
BLOCK_RE = re.compile(re.escape(OPEN) + r".*?" + re.escape(CLOSE), re.S)
A_OPEN, A_CLOSE = "<!--zcr-about-->", "<!--/zcr-about-->"
A_RE = re.compile(re.escape(A_OPEN) + r".*?" + re.escape(A_CLOSE), re.S)

NAVY, GOLD = "#17307a", "#c9981f"
PILL = ("display:inline-flex;align-items:center;gap:5px;padding:4px 12px;border-radius:999px;font-size:.78rem;"
        f"font-weight:700;line-height:1.4;background:{NAVY};color:#fff;border:1px solid {NAVY};text-decoration:none")
MARK = f'<span aria-hidden="true" style="color:{GOLD}">◆</span>'
ROW = ("color:#fff;background:" + NAVY + ";border-color:" + NAVY)


def load():
    if not os.path.exists(DATA):
        return "", {}
    d = json.load(open(DATA, encoding="utf-8"))
    return d.get("url", "https://zenchoren.or.jp/members/"), {str(k): v for k, v in d.get("members", {}).items()}


def biz_block(url):
    return (f'{OPEN}<div class="zcr" style="margin:0 0 10px">'
            f'<a href="{url}" target="_blank" rel="noopener" style="{PILL}">{MARK}全国調査業連盟 加盟</a>'
            '<p style="margin:6px 0 0;font-size:.75rem;color:#666;line-height:1.6">'
            '一般社団法人 全国調査業連盟の加盟業者です。当サイトの運営者は同連盟の監事です。'
            f'加盟の有無で検索結果や一覧の並び順は変わりません。</p></div>{CLOSE}')


def row_block():
    return f'{OPEN} <span class="mosaic-note" style="{ROW}">全調連加盟</span>{CLOSE}'


def about_block(url):
    return (f'{A_OPEN}<section class="t-box"><h2 class="t-sub-h">全国調査業連盟の加盟表示</h2>'
            '<p>当サイトの運営者（合同会社EXE RESEARCH 代表 佐藤 良太）は、一般社団法人 全国調査業連盟の監事を務めています。</p>'
            '<p>同連盟に加盟している業者には「全国調査業連盟 加盟」の表示を付けています。表示は加盟しているという事実を示すもので、'
            '<strong>検索結果や一覧の並び順は加盟の有無で変わりません</strong>。加盟していない業者も、これまでどおり同じ条件で掲載しています。</p>'
            f'<p><a href="{url}" target="_blank" rel="noopener">全国調査業連盟の加盟団体一覧</a></p></section>{A_CLOSE}')


def write_if_changed(path, s, new):
    if new != s:
        open(path, "w", encoding="utf-8", newline="").write(new)
        return 1
    return 0


def main():
    url, members = load()
    changed = 0
    # 1) 業者ページ（前回バッジを付けたページ＋今回の加盟業者のページだけ見る）
    # 加盟をやめた業者の掃除は、前回付けたページだけ見る（7,500件を毎回開かないよう、記録から判断）
    targets = set(members)
    prev = os.path.join(ROOT, "tantei-portal-data", "zenchoren_applied.json")
    applied = set(json.load(open(prev, encoding="utf-8"))) if os.path.exists(prev) else set()
    for n in sorted(targets | applied):
        p = os.path.join(ROOT, "biz", f"{n}.html")
        if not os.path.exists(p):
            continue
        s = open(p, encoding="utf-8").read()
        new = BLOCK_RE.sub("", s)
        if n in members:
            m = re.search(r'<div class="biz-card">(<!--listed-v2-->)?', new)
            if m:
                new = new[:m.end()] + biz_block(url) + new[m.end():]
            elif "<!--biz-facts-->" in new:   # 未掲載のページ（届出情報の表示）は注意書きの後・業者の特徴の前に入れる
                new = new.replace("<!--biz-facts-->", biz_block(url) + "<!--biz-facts-->", 1)
        changed += write_if_changed(p, s, new)
    json.dump(sorted(members), open(prev, "w", encoding="utf-8"), ensure_ascii=False)

    # 2) 都道府県・市区町村ページの一覧の行
    link_re = re.compile(r'(href="(?:\./|\.\./)?biz/(\d+)\.html">[^<]*</a>)')
    for p in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "*", "*.html")):
        if os.sep + "biz" + os.sep in p or os.sep + "column" + os.sep in p:
            continue
        s = open(p, encoding="utf-8").read()
        if OPEN not in s and not any(f"biz/{n}.html" in s for n in members):
            continue
        new = BLOCK_RE.sub("", s)
        new = link_re.sub(lambda m: m.group(1) + (row_block() if m.group(2) in members else ""), new)
        changed += write_if_changed(p, s, new)

    # 3) about.html
    p = os.path.join(ROOT, "about.html")
    if os.path.exists(p):
        s = open(p, encoding="utf-8").read()
        new = A_RE.sub("", s)
        if members:
            i = new.find('<h2 class="t-sub-h">運営者</h2>')
            j = new.find("</section>", i) if i >= 0 else -1
            if j >= 0:
                j += len("</section>")
                new = new[:j] + about_block(url) + new[j:]
        changed += write_if_changed(p, s, new)
    print(f"render_zenchoren: {len(members)}社 / 更新 {changed}ページ")


if __name__ == "__main__":
    main()
