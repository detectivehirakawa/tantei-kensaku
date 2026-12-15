"""全ページのフッターに無断転載禁止の文言、掲載基準・編集方針(policy.html)に「10. 無断転載の禁止」を入れる（2026-12-15 19:30 公開・運営者指示）。
何度実行しても同じ結果になる。GAS の承認やコラム公開で戻っても、ワークフローの中で毎回実行して入れ直す。
  python tantei-portal-tools/render_norepro.py [ファイル ...]   （ファイル省略で全ページ）
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = ("当サイトの掲載情報（届出情報・事業者データ・文章・画像・データの構成を含む）の無断転載・複製・データの抽出・再配布を禁止します。"
        "無断転載を確認した場合は、予告なく、さいたま地方裁判所に訴訟を提起します。")
FOOT_HTML = ('<!--norepro--><div class="norepro" style="border-top:1px solid #2a4060;padding:12px 16px 0;font-size:.74rem;'
             'line-height:1.7;color:#c9d6e6;text-align:center;max-width:960px;margin:0 auto">' + TEXT + '</div><!--/norepro-->')
POLICY_HTML = ('<!--norepro-policy--><section class="t-box"><h2 class="t-sub-h">10. 無断転載の禁止</h2>'
               '<p>当サイトの掲載情報（届出情報・事業者データ・文章・画像・データの構成を含む）は、当社が独自に収集・整理したものです。'
               '無断での転載・複製・データの抽出（自動取得を含む）・再配布を禁止します。</p>'
               '<p>無断転載を確認した場合は、予告なく、さいたま地方裁判所に訴訟を提起します。</p>'
               '<p>制定日：2026年12月15日</p></section><!--/norepro-policy-->')
COPY = re.compile(r'(<footer class="t-foot">(?:(?!</footer>).)*?)(<div class="copy">)', re.S)
POL = re.compile(r'(9\. コラムの編集方針</h2>(?:(?!</section>).)*</section>)', re.S)


def fix(s, name):
    if '<!--norepro-->' not in s:
        s = COPY.sub(lambda m: m.group(1) + FOOT_HTML + m.group(2), s, count=1)
    if name == 'policy.html' and '<!--norepro-policy-->' not in s:
        s = POL.sub(lambda m: m.group(1) + POLICY_HTML, s, count=1)
    return s


def main():
    files = sys.argv[1:] or [p for pat in ("*.html", "*/*.html", "*/*/*.html") for p in glob.glob(os.path.join(ROOT, pat))]
    n = 0
    for p in files:
        try:
            s = open(p, encoding="utf-8", newline="").read()
        except (OSError, UnicodeDecodeError):
            continue
        t = fix(s, os.path.relpath(p, ROOT).replace(os.sep, '/'))
        if t != s:
            open(p, "w", encoding="utf-8", newline="").write(t); n += 1
    print(f"norepro: {n} pages")


if __name__ == "__main__":
    main()
