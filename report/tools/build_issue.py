"""건설 동향 리포트 워드 파일 만들기 — 지난 호 report.docx의 서식(문단·표·그림·링크 XML)을 그대로 본떠 새 호를 만든다.

  python report/tools/build_issue.py <본문.json> <출력.docx> [--template report/issues/<지난 호>/report.docx]

본문.json = {"id": "2026-12", "header": "영남권 건설 동향 리포트 · 2026년 12월",
             "blocks": [ content.js와 같은 블록 목록 ]}
  블록 종류(t): kicker title subtitle h1 h2 li(runs=[[글자, 굵게], ...]) p ntitle source note label caption
               table(head, rows) img(src=PNG 경로) link(label, url)
다 만든 뒤 `python report/tools/docx_to_issue.py <출력.docx> <호수>`로 웹 화면 자료를 만든다.
표준 라이브러리만 사용한다.
"""
import argparse
import json
import re
import zipfile
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import sys  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from docx_to_issue import classify, text_of  # noqa: E402  같은 판별 규칙으로 견본 문단을 고름


def top_blocks(body):
    out, i = [], 0
    pat = re.compile(r'<w:(p|tbl|sectPr)[ >]')
    while True:
        m = pat.search(body, i)
        if not m:
            return out
        tag, s = m.group(1), m.start()
        if tag == 'p':
            e = body.index('</w:p>', s) + 6
        elif tag == 'tbl':
            depth = 0
            for mm in re.finditer(r'<w:tbl>|</w:tbl>', body[s:]):
                depth += -1 if mm.group(0) == '</w:tbl>' else 1
                if depth == 0:
                    e = s + mm.end()
                    break
        else:
            e = body.index('</w:sectPr>', s) + 11
        out.append((tag, body[s:e]))
        i = e


def t(text):
    return f'<w:t xml:space="preserve">{escape(text, quote=False)}</w:t>'


def ppr(p):
    m = re.search(r'<w:pPr>.*?</w:pPr>', p, re.S)
    return m.group(0) if m else ''


def rprs(p):
    return re.findall(r'<w:r><w:rPr>(.*?)</w:rPr>', p, re.S)


def bold(rpr, on):
    rpr = re.sub(r'<w:b/>|<w:bCs/>', '', rpr)
    return re.sub(r'(<w:rFonts[^>]*/>)', r'\1<w:b/><w:bCs/>', rpr, count=1) if on else rpr


def para(tpl, runs):
    """견본 문단의 문단 서식·글자 서식으로 새 문단. runs = [[글자, 굵게|None], ...] (None = 견본 그대로)"""
    base = rprs(tpl)
    plain = next((r for r in base if '<w:b/>' not in r), base[0])
    body = ''
    for text, b in runs:
        r = base[0] if b is None else bold(plain, b)
        body += f'<w:r><w:rPr>{r}</w:rPr>{t(text)}</w:r>'
    return f'<w:p>{ppr(tpl)}{body}</w:p>'


def cell(tc, text):
    head = tc[:tc.index('<w:p>')]
    p = re.search(r'<w:p>.*?</w:p>', tc, re.S).group(0)
    return f'{head}{para(p, [[text, None]])}</w:tc>'


def table(tpl, head, rows):
    pre = tpl[:tpl.index('<w:tr')]
    trs = re.findall(r'<w:tr\b.*?</w:tr>', tpl, re.S)
    t_head, t_body, t_total = trs[0], trs[1], trs[-1]

    def row(tr, vals):
        tcs = re.findall(r'<w:tc>.*?</w:tc>', tr, re.S)
        tr_head = tr[:tr.index('<w:tc>')]
        assert len(tcs) == len(vals), f'표 칸 수가 지난 호({len(tcs)})와 다름: {vals}'
        return tr_head + ''.join(cell(tc, v) for tc, v in zip(tcs, vals)) + '</w:tr>'

    out = row(t_head, head)
    for vals in rows:
        out += row(t_total if vals[0] == '합계' else t_body, vals)
    return pre + out + '</w:tbl>'


def build(spec, out, template):
    z = zipfile.ZipFile(template)
    files = {n: z.read(n) for n in z.namelist()}
    doc = files['word/document.xml'].decode('utf-8')
    rels = files['word/_rels/document.xml.rels'].decode('utf-8')
    head, rest = doc[:doc.index('<w:body>') + 8], doc[doc.index('<w:body>') + 8:]
    body = rest[:rest.index('</w:body>')]
    tail = rest[rest.index('</w:body>'):]
    relmap = {m.group(1): m.group(2) for m in re.finditer(r'<Relationship Id="([^"]+)"[^>]*Target="([^"]+)"', rels)}

    # 견본 고르기(종류별 첫 문단). li는 굵은 글자가 섞인 것을 우선
    tpl, sect = {}, ''
    for tag, x in top_blocks(body):
        if tag == 'sectPr':
            sect = x
            continue
        if tag == 'tbl':
            tpl.setdefault('table', x)
            continue
        b = classify(x, relmap, {m: m for m in re.findall(r'r:embed="([^"]+)"', x)})
        if not b:
            continue
        k = b['t']
        if k == 'li' and '<w:b/>' in x and len(rprs(x)) > 1:
            tpl['li'] = x
        tpl.setdefault(k, x)

    # 그림·링크 관계 새로 쓰기
    rels = re.sub(r'<Relationship Id="[^"]+" Type="[^"]+/(?:image|hyperlink)"[^>]*/>', '', rels)
    for n in [n for n in files if n.startswith('word/media/')]:
        del files[n]
    img_n = link_n = 0
    xml = []
    for b in spec['blocks']:
        k = b['t']
        if k == 'table':
            xml.append(table(tpl['table'], b['head'], b['rows']))
        elif k == 'img':
            img_n += 1
            rid, name = f'rIdImg{img_n}', f'media/fig{img_n}.png'
            files['word/' + name] = Path(b['src']).read_bytes()
            rels = rels.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{name}"/></Relationships>')
            w, h = png_size(files['word/' + name])
            p = tpl['img']
            cx = int(re.search(r'<wp:extent cx="(\d+)"', p).group(1))
            cy = round(cx * h / w)
            p = re.sub(r'r:embed="[^"]+"', f'r:embed="{rid}"', p)
            p = re.sub(r'(<wp:extent|<a:ext) cx="\d+" cy="\d+"', rf'\1 cx="{cx}" cy="{cy}"', p)
            p = re.sub(r'<wp:docPr id="\d+"', f'<wp:docPr id="{img_n}"', p)
            alt = escape(b.get('alt', f'그림 {img_n}'))
            p = re.sub(r'(<wp:docPr id="\d+") name="[^"]*" descr="[^"]*" title="[^"]*"', rf'\1 name="{alt}" descr="{alt}" title="{alt}"', p)
            xml.append(p)
        elif k == 'link':
            link_n += 1
            rid = f'rIdLink{link_n}'
            rels = rels.replace('</Relationships>', f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="{escape(b["url"])}" TargetMode="External"/></Relationships>')
            p = tpl['link']
            p = re.sub(r'(<w:t xml:space="preserve">)· [^<]*(</w:t>)', lambda m: m.group(1) + '· ' + escape(b['label'], quote=False) + '  ' + m.group(2), p, count=1)
            p = re.sub(r'r:id="[^"]+"', f'r:id="{rid}"', p)
            p = re.sub(r'(<w:hyperlink[^>]*>.*?<w:t xml:space="preserve">)[^<]*', lambda m: m.group(1) + escape(b['url'], quote=False), p, count=1, flags=re.S)
            xml.append(p)
        elif k == 'li':
            xml.append(para(tpl['li'], [[s, bool(bb)] for s, bb in b['runs']]))
        else:
            xml.append(para(tpl[k], [[b['text'], None]]))
    files['word/document.xml'] = (head + ''.join(xml) + sect + tail).encode('utf-8')
    files['word/_rels/document.xml.rels'] = rels.encode('utf-8')
    if 'header' in spec:
        hdr = files['word/header1.xml'].decode('utf-8')
        files['word/header1.xml'] = re.sub(r'(<w:t xml:space="preserve">)영남권 건설 동향 리포트 · [^<]*', lambda m: m.group(1) + escape(spec['header'], quote=False), hdr, count=1).encode('utf-8')
    core = files['docProps/core.xml'].decode('utf-8')
    core = re.sub(r'<dc:title>[^<]*', f'<dc:title>영남권 건설 동향 리포트 {spec["id"]}', core)
    core = re.sub(r'(<dcterms:(?:created|modified)[^>]*>)[^<]*', lambda m: m.group(1) + spec.get('date', '') + 'T01:00:00.000Z' if spec.get('date') else m.group(0), core)
    files['docProps/core.xml'] = core.encode('utf-8')
    ct = files['[Content_Types].xml'].decode('utf-8')
    if 'Extension="png"' not in ct:
        ct = ct.replace('<Default ', '<Default Extension="png" ContentType="image/png"/><Default ', 1)
        files['[Content_Types].xml'] = ct.encode('utf-8')
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
        for n, data in files.items():
            if not n.endswith('/'):
                zo.writestr(n, data)
    print(f'{out} — 블록 {len(spec["blocks"])}개, 그림 {img_n}, 링크 {link_n}')


def png_size(b):
    return int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('spec')
    ap.add_argument('out')
    ap.add_argument('--template', help='지난 호 report.docx (기본: 가장 최근 호)')
    a = ap.parse_args()
    spec = json.loads(Path(a.spec).read_text(encoding='utf-8'))
    template = a.template or sorted(p for p in (ROOT / 'issues').glob('*/report.docx') if p.parent.name != spec['id'])[-1]
    build(spec, Path(a.out), template)


if __name__ == '__main__':
    main()
