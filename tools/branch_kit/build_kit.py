"""영남지사 저장소(git HEAD, 웹 배포본) → 다른 지사용 키트(template/)로 변환. 지역 관련 부분은 {{...}} 자리표시자로.

  python tools/branch_kit/build_kit.py <만들 폴더>     # 예: %TEMP%/halla-branch-kit → 압축해서 전달
화면 문구가 바뀌어 rep()/sub1() 검사가 실패하면 그 줄의 찾을 문구를 현재 파일에 맞게 고친다.
"""
import io, re, shutil, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
REPO = Path(__file__).resolve().parents[2]          # 영남지사 저장소(웹 배포본 = git HEAD에서 읽음)
KIT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent / 'halla-branch-kit'   # 만들 곳(저장소 밖 임시 폴더 권장)
T = KIT / 'template'

FILES = ['index.html', 'manifest.json', 'sw.js', 'news-data.js', 'news/index.html',
         'construction/index.html', 'construction/soc.html', 'construction/trend.html', 'construction/quality.html',
         'construction/tools/update_trend.py', 'construction/tools/import_seumter.py',
         'construction/tools/auto_update.py', 'construction/tools/applyhome_check.py',
         'construction/tools/start_dates.py', 'construction/tools/.gitignore',
         '.github/scripts/update_news.py', '.github/scripts/update_weather.py',
         '.github/workflows/news.yml', '.github/workflows/trend.yml', '.github/workflows/applyhome.yml',
         '.github/workflows/weather.yml', '.github/workflows/startdates.yml', '.github/workflows/quality.yml',
         'weather/index.html', 'weather/tools/build_regions.py',
         'assets/brand.css', 'assets/ios.css', 'assets/halla_ci.png', 'assets/halla_logo.png', 'assets/icon-192.png',
         'assets/icon-512.png', 'assets/app-icon.ico']
# 폴더째 복사(git에 올라간 파일 전부): 품질 점검 엔진, 전국 날씨 자료(공공 기상 자료 — 지사와 무관하게 같음)
DIRS = ['quality', 'weather/data']


def head(path):
    return subprocess.run(['git', 'show', f'HEAD:{path}'], cwd=REPO, capture_output=True, check=True).stdout


def rep(s, old, new, count=1, path=''):
    n = s.count(old)
    assert n == count, f'{path}: "{old[:50]}" {n}회 (기대 {count})'
    return s.replace(old, new)


def sub1(s, pat, new, path='', flags=re.S):
    out, n = re.subn(pat, lambda _: new, s, count=1, flags=flags)
    assert n == 1, f'{path}: 패턴 못 찾음 {pat[:50]}'
    return out


if KIT.exists():
    shutil.rmtree(KIT)
for d in DIRS:
    FILES += [x for x in subprocess.run(['git', 'ls-files', '-z', d], cwd=REPO, capture_output=True, check=True)
              .stdout.decode('utf-8').split('\0') if x and '__pycache__' not in x]
for f in FILES:
    p = T / f
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(head(f))
# 첫 화면: 영남지사는 2026-12-22부터 영남 지도 날씨 화면 — 다른 지사용은 지도 대신 영업소 칸+날씨 줄 화면(개편 전 판)을 씀
(T / 'index.html').write_bytes(head('tools/branch_kit/src/index_home.html'))

read = lambda f: (T / f).read_text(encoding='utf-8').replace('\r\n', '\n')
write = lambda f, s: (T / f).write_text(s, encoding='utf-8', newline='\n')

# ── 첫 화면 ──
f = 'index.html'; s = read(f)
s = rep(s, 'content="영남지사"', 'content="{{BRANCH}}"', path=f)
s = rep(s, '<title>영남지사</title>', '<title>{{BRANCH}}</title>', path=f)
s = rep(s, '<div class="hero-title">영남지사 정보 조회 시스템</div>', '<div class="hero-title">{{BRANCH}} 정보 조회 시스템</div>', path=f)
s = sub1(s, r'    <div class="office-chips">\n.*?\n    </div>\n', '    <div class="office-chips">\n{{OFFICE_CHIPS}}\n    </div>\n', f)
s = rep(s, '.office-chips{display:grid;grid-template-columns:repeat(6,1fr);', '.office-chips{display:grid;grid-template-columns:repeat({{OFFICE_COUNT}},1fr);', path=f)
# 좁은 화면: 영업소 칸 아래 그 영업소 날씨 — 영업소 수에 맞는 자리 배치는 setup_branch.py가 채움
s = rep(s, """      .office-chips{grid-template-columns:repeat(3,1fr)}
      .weather-row{grid-template-columns:repeat(3,1fr)}""", """      .office-chips{grid-template-columns:repeat({{OFFICE_COLS_MID}},1fr)}
      .weather-row{grid-template-columns:repeat({{OFFICE_COLS_MID}},1fr)}""", path=f)
s = rep(s, ".office-wx{display:grid;grid-template-columns:repeat(3,1fr);", ".office-wx{display:grid;grid-template-columns:repeat({{OFFICE_COLS_MID}},1fr);", path=f)
s = sub1(s, r"      \.office-wx \.office-chip:nth-child\(-n\+3\)\{order:1\}\n.*?\.weather-row>:nth-child\(n\+4\)\{order:4\}\n", "{{OFFICE_WX_MID}}\n", f)
s = sub1(s, r"      \.office-wx \.office-chip:nth-child\(1\)\{grid-area:1/1;margin-top:0px\}\n.*?\.weather-row>:nth-child\(6\)\{grid-area:12/1\}\n", "{{OFFICE_WX_SMALL}}\n", f)
s = rep(s, '.weather-row{display:grid;grid-template-columns:repeat(6,1fr);', '.weather-row{display:grid;grid-template-columns:repeat({{OFFICE_COUNT}},1fr);', path=f)
s = rep(s, '<div class="nav-card-title">영남지역 착공현황</div>', '<div class="nav-card-title">{{REGION}} 착공현황</div>', path=f)
s = rep(s, '<div class="nav-card-desc">영남 5개 시도 아파트·SOC 착공 현장', '<div class="nav-card-desc">{{REGION}} 아파트·SOC 착공 현장', path=f)
s = rep(s, '<div class="nav-card-desc">영남 건설·레미콘·시멘트 업계 기사', '<div class="nav-card-desc">{{REGION}} 건설·레미콘·시멘트 업계 기사', path=f)
s = rep(s, '<div class="nav-card-title">영남권 착공·인허가 통계</div>', '<div class="nav-card-title">{{REGION}} 착공·인허가 통계</div>', path=f)
s = rep(s, '기준 영남 5개 시도 건축 착공', '기준 {{REGION}} 건축 착공', path=f)
# 건설 동향 리포트(영남지사 월간 보고서)는 키트에서 제외
s = sub1(s, r'    <a class="nav-card" href="\./report/index\.html">.*?</a>\n', '', f)
assert '영남' not in s, f
write(f, s)

f = 'manifest.json'; s = read(f)
s = s.replace('"영남지사"', '"{{BRANCH}}"').replace('한라시멘트 영남지사 — 영남지역 아파트 착공현황 조회', '한라시멘트 {{BRANCH}} — {{REGION}} 착공·인허가·업계 정보 조회')
assert '영남' not in s, f
write(f, s)

f = 'sw.js'; s = read(f)
s = sub1(s, r"const CACHE = '[^']*';", "const CACHE = '{{SLUG}}-v1';", f)
write(f, s)

# ── 착공현황 (아파트·SOC) ──
f = 'construction/index.html'; s = read(f)
s = rep(s, '<div class="site-sub">부산 · 울산 · 경남 · 경북 · 대구 — 아파트 · SOC·공공시설</div>', '<div class="site-sub">{{SIDO_DOTS}} — 아파트 · SOC·공공시설</div>', path=f)
s = sub1(s, r'기준일 [^<]*<br>', '기준일 {{TODAY}} (초기 구축)<br>', f)
s = sub1(s, r'  <div class="kpi-bar">\n    <div class="kpi busan">.*?\n  </div>\n\n  <!-- 필터 패널 -->',
         '  <div class="kpi-bar kpi-apt">\n{{KPI_CARDS}}\n  </div>\n\n  <!-- 필터 패널 -->', f)
s = sub1(s, r'  \.kpi\.busan::after  \{[^}]*\}\n.*?  \.kpi\.daegu::after  \{[^}]*\}\n', '{{KPI_CSS}}\n', f)
s = rep(s, '    grid-template-columns: repeat(6, 1fr);\n    gap: 10px;\n    margin-bottom: 20px;\n  }\n',
        '    grid-template-columns: repeat(6, 1fr);\n    gap: 10px;\n    margin-bottom: 20px;\n  }\n  .kpi-bar.kpi-apt { grid-template-columns: repeat({{KPI_COLS}}, 1fr); }\n', path=f)
opts = '        <option value="부산">부산</option>\n        <option value="울산">울산</option>\n        <option value="경남">경남</option>\n        <option value="경북">경북</option>\n        <option value="대구">대구</option>\n'
s = rep(s, opts, '{{REGION_OPTIONS}}\n', path=f)
s = rep(s, "const SIDO_ORDER = ['부산','울산','경남','경북','대구'];", 'const SIDO_ORDER = REGIONS;', path=f)
s = sub1(s, r'const START_SRC = \{.*?\};\n', 'const START_SRC = {"기준":{},"r":{}};\n', f)
s = sub1(s, r'  \.badge-busan  \{[^}]*\}\n.*?  \.badge-daegu  \{[^}]*\}\n', '{{BADGE_CSS}}\n', f)
s = sub1(s, r'const regionClass = \{.*?\};', 'const REGIONS = {{REGIONS_JSON}};\nconst regionClass = {{REGION_CLASS_JSON}};', f)
s = sub1(s, r'function updateKPI\(data\) \{.*?\n\}', """function updateKPI(data) {
  const counts = Object.fromEntries(REGIONS.map(r => [r, 0]));
  data.forEach(r => { if (counts[r[2]] !== undefined) counts[r[2]]++; });
  REGIONS.forEach((r, i) => { document.getElementById('kpi-r' + i).textContent = counts[r]; });
  document.getElementById('kpi-total').textContent = data.length;
}""", f)
s = sub1(s, r'const RAW = \[\n.*?\n\];\n', 'const RAW = [\n];\n', f)
s = sub1(s, r'const RAW_SOC = \[\n.*?\n\];\n', 'const RAW_SOC = [\n];\n', f)
s = sub1(s, r'현재 \d+건이며 지속 보완됩니다\. ', '', f)
s = s.replace('한라시멘트 영남지사', '한라시멘트 {{BRANCH}}').replace('← 영남지사', '← {{BRANCH}}')
s = s.replace('영남권', '{{REGION}}').replace('영남지역', '{{REGION}}')
write(f, s)
left = [l for l in s.splitlines() if re.search('영남|부산|울산|경남|경북|대구', l)]
print('construction/index.html 남은 지역어:', len(left)); [print('   ', l.strip()[:120]) for l in left]

f = 'construction/soc.html'; s = read(f)
write(f, s.replace('영남지사 착공현황 조회', '착공현황 조회'))

# ── 착공·인허가 통계 ──
f = 'construction/trend.html'; s = read(f)
s = rep(s, '<h2>영남권 5개 시도 합계</h2>', '<h2>{{REGION_SUM_TITLE}}</h2>', path=f)
s = rep(s, '<div class="site-sub">부산 · 울산 · 대구 · 경남 · 경북 — 국토교통부 통계 기반</div>', '<div class="site-sub">{{SIDO_DOTS}} — 국토교통부 통계 기반</div>', path=f)
s = sub1(s, r"    <br>「월간 지역별 조회」·「18개월 누적 면적」의 시·군·구 값:.*?    <br>「18개월 누적 면적」",
         """    <br>「월간 지역별 조회」·「18개월 누적 면적」의 시·군·구 값: 세움터 「인허가정보집계」의 「시군구별 용도별 건축허가·착공·준공 현황」 총계 연면적입니다. 연도별 확정치가 공표된 해는 확정치, 그 뒤는 익월 초 기준 잠정치이며, 잠정치는 확정치로 정정된 시도 통계와 다를 수 있습니다.
    시·도가 직접 처리해 구·군이 비어 있는 물량은 「시·도 직접」, 일반구가 있는 시는 시 단위로 합쳤고, 군위군은 대구로 표시했습니다. 시·군·구는 동수를 제공하지 않습니다.
    <br>시도는 전국 현재 행정구역 16곳 기준입니다. 2026.7 통합된 광주·전남은 기간 전체를 「전남광주」로 합산했고(통계누리 2026-06 이전 광주광역시+전라남도), 2026.7 개편된 인천 옛 중구·동구(제물포구·영종구)와 옛 서구(서해구·검단구)는 권역으로 묶었습니다. 세종은 구·군이 없어 「세종시 전체」 한 항목입니다.
    <br>「18개월 누적 면적」""", f)
s = s.replace('전국(NAT·NAT_SUB + 영남 5개 시도는 DATA·SUB)', '전국(NAT·NAT_SUB + 권역 시도는 DATA·SUB)')
s = s.replace('영남 5개 시도는 DATA·SUB를 그대로 쓰므로 여기엔 나머지 시도만 둠', '이 지사 권역의 시도는 DATA·SUB를 그대로 쓰므로 여기엔 나머지 시도만 둠')
s = s.replace('영남 5개 시도는 DATA·SUB 그대로', '권역 시도는 DATA·SUB 그대로')
s = s.replace('한라시멘트 영남지사', '한라시멘트 {{BRANCH}}').replace('← 영남지사', '← {{BRANCH}}')
s = s.replace('영남권', '{{REGION}}').replace('영남지역', '{{REGION}}')
for k, v in [('DATA =', '{"months":[],"regions":[],"series":{}}'), ('SUB =', '{}'), ('SUB_SRC =', '{}'),
             ('SUB_VALID =', '{}'), ('NAT =', '{"regions":[],"series":{}}'), ('NAT_SUB =', '{}'), ('NAT_VALID =', '{}')]:
    name = k.split()[0]
    s = sub1(s, rf'const {name} ?= ?\{{.*?\}};\n', f'const {name} {"=" if name != "DATA" else "="}{"" if name == "DATA" else " "}{v};\n', f)
write(f, s)
left = [l for l in s.splitlines() if re.search('영남|부산|울산|경남|경북|대구', l)]
print('trend.html 남은 지역어:', len(left)); [print('   ', l.strip()[:120]) for l in left]

# ── 뉴스 ──
f = 'news/index.html'; s = read(f)
s = s.replace('영남지사', '{{BRANCH}}').replace('🏗️ 영남 건설·부동산', '🏗️ {{REGION}} 건설·부동산') \
     .replace('영남 건설 레미콘 시멘트', '{{REGION}} 건설 레미콘 시멘트').replace('영남지역', '{{REGION}}')
assert '영남' not in s, [l for l in s.splitlines() if '영남' in l]
write(f, s)
f = 'news-data.js'; s = read(f)
s = s.replace('영남지역', '{{REGION}}')
s = sub1(s, r'const NEWS_UPDATED = "[^"]*";', 'const NEWS_UPDATED = "";', f)
for name in ['NEWS_CONSTRUCTION', 'NEWS_CEMENT', 'NEWS_OTHER']:
    s = sub1(s, rf'const {name} = \[\n.*?\n\];', f'const {name} = [\n];', f)
write(f, s)

f = '.github/scripts/update_news.py'; s = read(f)
s = rep(s, '영남 건설 / 레미콘·시멘트 / 그 외 지역 3개 패널로 나누고,', '권역 건설 / 레미콘·시멘트 / 그 외 지역 3개 패널로 나누고(권역 검색어·지역어는 branch.json의 news),', path=f)
s = sub1(s, r"QUERIES = \{\n    'C': \[.*?\],\n    'M': (\[.*?\]),\n    'O': \[.*?\],\n\}\nYN = r'[^']*'\n",
         None, f) if False else s
m = re.search(r"QUERIES = \{\n    'C': \[.*?\],\n    'M': (\[.*?\]),\n    'O': \[.*?\],\n\}\nYN = r'[^']*'\n", s, re.S)
assert m, 'news QUERIES'
s = s[:m.start()] + ("BRANCH = json.loads((ROOT / 'branch.json').read_text(encoding='utf-8'))\n"
                     "QUERIES = {\n    'C': BRANCH['news']['region_queries'],     # 권역 건설·부동산\n"
                     f"    'M': {m.group(1)},\n"
                     "    'O': BRANCH['news']['other_queries'],      # 그 외 지역\n}\n"
                     "YN = BRANCH['news']['region_regex']            # 제목에 이 지역어가 있으면 권역 기사\n") + s[m.end():]
s = rep(s, "'// 패널 1 — 영남지역 건설·부동산 뉴스\\n", "f'// 패널 1 — {BRANCH[\"region\"]} 건설·부동산 뉴스\\n'\n            '", path=f)
s = s.replace("'halla-yn-news-bot/1.0 (+GitHub Actions)'", "'halla-branch-news-bot/1.0 (+GitHub Actions)'")
assert '영남' not in s, [l for l in s.splitlines() if '영남' in l]
write(f, s)

# ── 도구: 지역을 branch.json에서 ──
f = 'construction/tools/update_trend.py'; s = read(f)
s = sub1(s, r"REGIONS = \[.*?\]\nSIDO_NAME = \{.*?\}\nCODE_PREFIX = \{.*?\}\n", """BRANCH = json.loads((Path(__file__).resolve().parents[2] / 'branch.json').read_text(encoding='utf-8'))
REGIONS = BRANCH['regions']            # 이 지사 권역의 시도(현재 행정구역 약칭)
_ALL_SIDO = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천',
             '광주광역시': '전남광주', '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종',
             '경기도': '경기', '강원도': '강원', '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남',
             '전라북도': '전북', '전북특별자치도': '전북', '전라남도': '전남광주', '전남광주통합특별시': '전남광주',
             '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주'}
SIDO_NAME = {full: short for full, short in _ALL_SIDO.items() if short in REGIONS}
_ALL_CODE = {'11': '서울', '26': '부산', '27': '대구', '28': '인천', '29': '전남광주', '30': '대전', '31': '울산',
             '36': '세종', '41': '경기', '42': '강원', '51': '강원', '43': '충북', '44': '충남', '45': '전북',
             '52': '전북', '46': '전남광주', '47': '경북', '48': '경남', '50': '제주'}
CODE_PREFIX = {c: s for c, s in _ALL_CODE.items() if s in REGIONS}
""", f)
assert '부산' not in s.replace("'부산광역시': '부산'", '').replace("'26': '부산'", ''), [l for l in s.splitlines() if '부산' in l]
write(f, s)

f = 'construction/tools/import_seumter.py'; s = read(f)
s = sub1(s, r"SIDO = \{'부산광역시'[^\n]*\}\n", "BRANCH = json.loads((Path(__file__).resolve().parents[2] / 'branch.json').read_text(encoding='utf-8'))\nREGIONS = BRANCH['regions']             # 이 지사 권역의 시도(현재 행정구역 약칭)\n", f)
s = sub1(s, r'def to_yn\(raw\):.*?\n    return out\n', '''def to_yn(raw):
    """원래 표기 → 이 지사 권역 키 {(종류, 시도, 시군구, 월): ㎡}. 이름 규칙은 전국(nat_place)과 같음"""
    out = defaultdict(float)
    for (kind, sido, name, month), v in raw.items():
        if sido not in NAT_SIDO:
            continue
        sd, d = nat_place(sido, name)
        if sd in REGIONS:
            out[(kind, sd, d, month)] += v
    return out
''', f)
s = rep(s, "INCHEON = {", "SIDO = {full: short for full, short in NAT_SIDO.items() if short in REGIONS}   # 권역 시도 원래 이름 → 약칭\nINCHEON = {", path=f)
write(f, s)

f = 'construction/tools/auto_update.py'; s = read(f)
s = rep(s, "return d['series']['부산']['start_area'][0] is not None", "return d['series'][ut.REGIONS[0]]['start_area'][0] is not None", path=f)
s = rep(s, "order = {sd: [r[0] for r in sub_old[sd]] for sd in data['regions']}", "order = {sd: [r[0] for r in sub_old.get(sd, [])] for sd in data['regions']}", path=f)
s = rep(s, "if not a.force and target <= data_old['months'][-1]", "if not a.force and data_old['months'] and target <= data_old['months'][-1]", path=f)
s = rep(s, "        if unknown:\n", "        if unknown and order[sd]:\n", path=f)
s = s.replace('반환: 영남 SUB', '반환: 권역 SUB').replace('# 전국 조회(영남 외 11개 시도)', '# 전국 조회(권역 밖 시도)')
s = rep(s, "print(f'변경 없음 (현재 {data_old[\"months\"][-1]}, 확정치 {old_final}년까지)')", "print(f'변경 없음 (현재 {data_old[\"months\"][-1] if data_old[\"months\"] else \"-\"}, 확정치 {old_final}년까지)')", path=f)
write(f, s)

f = 'construction/tools/applyhome_check.py'; s = read(f)
s = rep(s, "AREAS = ['부산', '울산', '대구', '경남', '경북']\nSIDO = {'부산광역시': '부산', '울산광역시': '울산', '대구광역시': '대구', '경상남도': '경남', '경상북도': '경북'}\n",
        "sys.path.insert(0, str(ROOT))\nimport import_seumter as seum   # noqa: E402  branch.json(권역)·시도 이름 규칙\nREGION_NAME = seum.BRANCH['region']\n"
        "AREAS = sorted({a for r in seum.REGIONS for a in {'전남광주': ['광주', '전남']}.get(r, [r])})   # 청약홈 공급지역 이름\n", path=f)
s = s.replace('   영남 5개 시도의 입주자모집공고를', '   branch.json 권역 시도의 입주자모집공고를')
s = rep(s, "    L = [f'청약홈 「APT 분양정보」 영남 5개 시도 입주자모집공고 {first[:4]}.{first[4:]}~{last[:4]}.{last[4:]} '",
        "    L = [f'청약홈 「APT 분양정보」 {REGION_NAME} {len(seum.REGIONS)}개 시도 입주자모집공고 {first[:4]}.{first[4:]}~{last[:4]}.{last[4:]} '", path=f)
assert '영남' not in s and '부산' not in s, [l for l in s.splitlines() if '영남' in l or '부산' in l]
# 첫 구축용: 누락 후보를 사이트 목록(RAW)에 바로 넣는 --seed
s = rep(s, "def main():\n", '''def _short_builder(b):
    b = re.sub(r'\\(주\\)|㈜|주식회사', '', b or '').strip()
    return b.split(',')[0].strip() or '미확인'


def _sigungu(addr):
    p = (addr or '').split()
    if len(p) >= 3 and p[1].endswith('시') and p[2].endswith('구'):
        return f'{p[1][:-1]} {p[2]}'                     # 창원시 성산구 → 창원 성산구
    return p[1] if len(p) > 1 else '미확인'


def seed(miss, now):
    """누락 후보를 construction/index.html RAW 끝에 추가(🆕 표시). 착공 시점은 공고에 없어 '미확인'"""
    h = SITE.read_text(encoding='utf-8')
    start = h.index('const RAW = [')
    end = h.index('\\n];\\n', start)
    nos = [int(n) for n in re.findall(r'^  \\[(\\d+),', h[start:end], re.M)]
    no = max(nos, default=0)
    this_month = now.strftime('%Y-%m')
    lines = []
    for x in miss:
        no += 1
        ym = x['notice'][:7]
        recent = ym >= this_month
        sd = seum.NAT_SIDO.get((x['addr'] or '').split()[0], '미확인')
        addr = re.sub(r'^\\S+\\s', '', x['addr'] or '')          # 시도 이름 뺀 주소
        note = (f"{addr}. 청약홈 입주자모집공고 {x['notice']}(공급 {x['units']:,}세대), "
                f"입주예정 {x['movein']}" + (' (지역주택조합)' if x['union'] else ''))
        row = [no, x['name'], sd, _sigungu(x['addr']), _short_builder(x['builder']), '미확인', x['movein'], x['units'],
               None, '아파트', '착공임박' if recent else '공사중',
               f"{'청약진행중' if recent else '분양완료'}({ym.replace('-', '.')})", note, True]
        lines.append('  ' + json.dumps(row, ensure_ascii=False, separators=(',', ':')))
    if not lines:
        return 0
    body = h[start:end].rstrip()
    sep = '' if body.endswith('[') else ','
    h = h[:start] + body + sep + '\\n' + ',\\n'.join(lines) + h[end:]
    SITE.write_text(h, encoding='utf-8', newline='')
    return len(lines)


def main():
''', path=f)
s = rep(s, "    ap.add_argument('--json', default='applyhome_candidates.json')\n",
        "    ap.add_argument('--json', default='applyhome_candidates.json')\n"
        "    ap.add_argument('--seed', action='store_true', help='누락 후보를 사이트 목록(RAW)에 바로 추가(첫 구축용)')\n", path=f)
s = rep(s, "    sys.exit(10 if miss else 0)\n", "    if a.seed:\n        print(f'사이트 목록에 {seed(miss, now)}건 추가')\n        sys.exit(0)\n    sys.exit(10 if miss else 0)\n", path=f)
write(f, s)
s = rep(s, "    if len(rows) < 50:\n        raise RuntimeError(f'사이트 RAW를 {len(rows)}건만 읽음')\n",
        "    expected = len(re.findall(r'^  \\[\\d+,', seg, re.M))      # 빈 목록(첫 구축)도 허용, 대신 모든 행을 읽었는지 확인\n"
        "    if len(rows) != expected:\n        raise RuntimeError(f'사이트 RAW {expected}행 중 {len(rows)}행만 읽음')\n", path=f)
write(f, s)
(T / 'construction/tools/applyhome_alias.json').write_text(
    '{\n  "_설명": "청약홈 단지명(괄호 뺀 이름) → 사이트 RAW No(이미 다른 이름으로 있음) 또는 제외 사유 문자열. applyhome_check.py가 읽음"\n}\n', encoding='utf-8')

# ── 착공 월 자동 갱신(건축HUB·세움터) ──
ALL_SIDO = ("{'서울': '서울특별시', '부산': '부산광역시', '대구': '대구광역시', '인천': '인천광역시', '대전': '대전광역시',\n"
            "        '울산': '울산광역시', '세종': '세종특별자치시', '경기': '경기도', '강원': '강원특별자치도', '충북': '충청북도',\n"
            "        '충남': '충청남도', '전북': '전북특별자치도', '전남광주': '전남광주통합특별시', '경북': '경상북도',\n"
            "        '경남': '경상남도', '제주': '제주특별자치도'}")
YN_SIDO = "SIDO = {'부산': '부산광역시', '울산': '울산광역시', '대구': '대구광역시', '경남': '경상남도', '경북': '경상북도'}\n"
f = 'construction/tools/start_dates.py'; s = read(f)
s = rep(s, YN_SIDO, f'SIDO = {ALL_SIDO}   # 시도 약칭 → weather/data/regions.json 시도 이름\n', path=f)
write(f, s)
(T / 'construction/tools/start_keys.json').write_text('{}\n', encoding='utf-8')

# ── 데이터 품질 점검 ──
f = 'quality/common.py'; s = read(f)
s = rep(s, YN_SIDO, "BRANCH = json.loads((ROOT / 'branch.json').read_text(encoding='utf-8'))\n"
        f"_ALL_SIDO = {ALL_SIDO}\n"
        "SIDO = {k: v for k, v in _ALL_SIDO.items() if k in BRANCH['regions']}   # 이 지사 권역 시도만 정상으로 봄\n", path=f)
write(f, s)
f = 'quality/build.py'; s = read(f)
s = rep(s, "WORKFLOWS = ['startdates.yml', 'trend.yml', 'applyhome.yml', 'news.yml', 'kakao.yml', 'weather.yml']\nREPO = 'jongkukwon-ai/halla-yn-construction-status'\n",
        "WORKFLOWS = ['startdates.yml', 'trend.yml', 'applyhome.yml', 'news.yml', 'weather.yml']\n"
        "REPO = os.environ.get('GITHUB_REPOSITORY') or c.BRANCH.get('repo', '')   # GitHub Actions에선 자동, PC에선 branch.json repo\n"
        "ID_PREFIX = c.BRANCH.get('id_prefix', 'BR')\n", path=f)
s = rep(s, """    return f'YN-{"APT" if kind == "A" else "SOC"}-{no:04d}'""", """    return f'{ID_PREFIX}-{"APT" if kind == "A" else "SOC"}-{no:04d}'""", path=f)
s = rep(s, "    hdr = {'Accept': 'application/vnd.github+json', 'User-Agent': 'halla-yn-quality'}\n",
        "    if not REPO:\n        return None\n    hdr = {'Accept': 'application/vnd.github+json', 'User-Agent': 'halla-branch-quality'}\n", path=f)
write(f, s)
f = 'quality/tests/test_quality.py'; s = read(f)
s = rep(s, "T = '2026-12'\n", "T = '2026-12'\nc.SIDO.setdefault('부산', '부산광역시')   # 테스트용 가상 현장은 부산 기준\n", path=f)
write(f, s)
f = 'construction/quality.html'; s = read(f)
s = rep(s, '<title>데이터 품질 관리 · 영남지사</title>', '<title>데이터 품질 관리 · {{BRANCH}}</title>', path=f)
s = rep(s, "const REVIEW_EDIT = 'https://github.com/jongkukwon-ai/halla-yn-construction-status/edit/main/data/review.json';\n"
           "const SITE_EDIT = 'https://github.com/jongkukwon-ai/halla-yn-construction-status/edit/main/construction/index.html';\n",
        "// GitHub 저장소: GitHub Pages 주소(계정.github.io/저장소)에서 자동으로 알아냄, 아니면 branch.json의 repo\n"
        "const GH_REPO = location.hostname.endsWith('.github.io')\n"
        "  ? location.hostname.split('.')[0] + '/' + (location.pathname.split('/').filter(Boolean)[0] || location.hostname)\n"
        "  : '{{GITHUB_REPO}}';\n"
        "const REVIEW_EDIT = `https://github.com/${GH_REPO}/edit/main/data/review.json`;\n"
        "const SITE_EDIT = `https://github.com/${GH_REPO}/edit/main/construction/index.html`;\n", path=f)
s = s.replace('← 영남지사', '← {{BRANCH}}').replace('영남지사', '{{BRANCH}}')
assert 'jongkukwon' not in s and '영남' not in s, [l for l in s.splitlines() if '영남' in l]
write(f, s)
(T / 'data').mkdir(exist_ok=True)
(T / 'data/review.json').write_bytes(head('data/review.json'))
import json as _json
assert _json.loads(head('data/review.json')) .get('dup') is not None

# ── 날씨 ──
f = '.github/scripts/update_weather.py'; s = read(f)
s = sub1(s, r"REGIONS = \[\('부산'.*?\n.*?\n", "BRANCH = json.loads((ROOT / 'branch.json').read_text(encoding='utf-8'))\n"
         "# 영업소 → [영업소, 대표 도시, 격자 nx, ny, ASOS 지점] — setup_branch.py가 weather/data/regions.json으로 정함(branch.json weather)\n"
         "REGIONS = [tuple(x[:4]) for x in BRANCH['weather']]\n", f)
s = rep(s, "    stn_of = {'부산': 159, '울산': 152, '경남동부': 155, '경남서부': 192, '경북동부': 138, '경북서부': 143}\n",
        "    stn_of = {x[0]: x[4] for x in BRANCH['weather']}\n", path=f)
_mid = re.search(r"MID_SIDO = \{.*?\}\n", s, re.S).group(0)      # 전국 시·도 → 중기예보 지점 표(모든 지사 공통)
assert '부산' not in s.replace(_mid, ''), [l for l in s.splitlines() if '부산' in l]
write(f, s)
f = '.github/workflows/weather.yml'; s = read(f)
s = sub1(s, r"\n  # 아침 카카오 뉴스 발송 시작.*\Z", "\n", f)
s = s.replace('외부 정시 실행(cron-job.org 매시 20분, 날씨_정시실행_설정.md)', '(선택) 외부 정시 실행 — README 「날씨 정시 실행」')
assert 'kakao' not in s
write(f, s)
f = '.github/workflows/news.yml'; s = read(f)
s = sub1(s, r"  # 아침 뉴스는 카카오 발송 작업[^\n]*\n", '', f)
write(f, s)
f = 'weather/index.html'; s = read(f)
s = rep(s, '<title>날씨 조회 · 영남지사</title>', '<title>날씨 조회 · {{BRANCH}}</title>', path=f)
s = rep(s, '← 영남지사', '← {{BRANCH}}', path=f)
s = rep(s, "(부산·울산·창원·진주·포항·대구는 11-16부터)", '', path=f)
s = rep(s, "r.sido.startsWith('부산') && !r.si", "r.sido === '{{FIRST_SIDO_FULL}}' && !r.si", path=f)
assert '영남' not in s and '부산' not in s
write(f, s)
(T / 'weather-data.js').write_text('// 영업소 권역 날씨 — .github/scripts/update_weather.py가 매시간 자동 갱신 (기상청 단기예보·중기예보)\nconst WEATHER = null;\n', encoding='utf-8')

# ── 세움터 도구 주석 ──
f = 'construction/tools/import_seumter.py'; s = read(f)
s = s.replace('(영남권)', '(권역)').replace('영남 5개 시도는', '권역 시도는').replace('전국(영남 외)', '전국(권역 밖)').replace('영남 외 시도', '권역 밖 시도')
write(f, s)

f = 'assets/brand.css'; s = read(f)
write(f, s.replace('영남지사 업무 시스템', '지사 업무 시스템'))

f = 'quality/README.md'; s = read(f)
write(f, rep(s, '`YN-APT-0001`·`YN-SOC-0001`', '`(지사 약칭)-APT-0001`·`(지사 약칭)-SOC-0001`(약칭은 branch.json id_prefix)', path=f))

# ── 기타 ──
(T / '.gitignore').write_text('.DS_Store\nThumbs.db\n__pycache__/\n*.zip\n', encoding='utf-8')
(T / 'CHANGELOG.md').write_text('# CHANGELOG\n\n## {{TODAY}} — 초기 구축 ({{BRANCH}})\n- 한라시멘트 지사 정보 조회 시스템 키트로 생성. 권역: {{REGION}} ({{SIDO_DOTS}})\n', encoding='utf-8')
# ── 키트 최상위: 설정 스크립트·설명서 ──
SRC = Path(__file__).resolve().parent / 'src'
for name in ['setup_branch.py', 'README.md', 'CLAUDE.md']:
    shutil.copy(SRC / name, KIT / name)
shutil.copy(SRC / 'site_CLAUDE.md', T / 'CLAUDE.md')   # 만든 사이트용 운영 안내
shutil.copy(SRC / 'tools_README.md', T / 'construction/tools/README.md')
print('키트 완료:', KIT)
