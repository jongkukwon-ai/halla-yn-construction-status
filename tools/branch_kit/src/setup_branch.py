"""한라시멘트 지사 정보 조회 시스템 — 지사별 사이트 만들기

키트의 template/ 폴더를 복사해 지사명·권역(시도)·영업소에 맞게 채운 새 사이트 폴더를 만듭니다.
Python 3.9 이상, 추가 설치 없음.

  python setup_branch.py                       # 질문에 답하며 만들기
  python setup_branch.py --branch 호남지사 --preset 호남 --offices 광주,전주,순천 --out ../honam-site

만든 뒤 할 일(사이트 폴더에서): README.md의 「2. 데이터 채우기」 참고
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
TEMPLATE = KIT / 'template'

# 현재 행정구역 16개 시도(2026.7 광주·전남 통합 반영). 약칭은 국토부 통계·세움터·청약홈 대조에 쓰는 이름
SIDO = {
    '서울': ['서울특별시', ['강남', '서초', '송파', '용산', '성수', '마포', '영등포', '강동', '노원', '은평']],
    '부산': ['부산광역시', ['해운대', '동래', '수영', '사하', '금정', '연제', '사상', '기장', '부산진', '명지']],
    '대구': ['대구광역시', ['수성', '달서', '달성', '군위', '동대구', '범어']],
    '인천': ['인천광역시', ['송도', '청라', '검단', '부평', '계양', '연수', '미추홀', '영종']],
    '대전': ['대전광역시', ['유성', '대덕', '도안', '둔산']],
    '울산': ['울산광역시', ['울주', '태화강', '문수로', '무거', '야음']],
    '세종': ['세종특별자치시', ['행복도시', '행정중심복합도시']],
    '경기': ['경기도', ['수원', '성남', '용인', '고양', '화성', '평택', '김포', '파주', '남양주', '하남', '광명', '안양', '의정부', '시흥', '이천']],
    '강원': ['강원특별자치도', ['춘천', '원주', '강릉', '속초', '동해', '삼척', '홍천']],
    '충북': ['충청북도', ['청주', '충주', '제천', '음성', '진천', '오송']],
    '충남': ['충청남도', ['천안', '아산', '당진', '서산', '논산', '공주', '홍성', '내포']],
    '전북': ['전북특별자치도', ['전주', '익산', '군산', '정읍', '남원', '완주']],
    '전남광주': ['전남광주통합특별시', ['광주', '전남', '순천', '여수', '목포', '광양', '나주', '무안', '화순']],
    '경북': ['경상북도', ['포항', '구미', '경산', '경주', '김천', '안동', '영주', '상주', '칠곡']],
    '경남': ['경상남도', ['창원', '김해', '양산', '거제', '진주', '통영', '사천', '밀양']],
    '제주': ['제주특별자치도', ['제주', '서귀포']],
}
ORDER = list(SIDO)
PRESETS = {                     # 권역 이름: (화면 표시명, 시도)
    '수도권': ('수도권', ['서울', '인천', '경기']),
    '강원': ('강원권', ['강원']),
    '충청': ('충청권', ['대전', '세종', '충북', '충남']),
    '호남': ('호남권', ['전북', '전남광주']),
    '영남': ('영남권', ['부산', '대구', '울산', '경북', '경남']),
    '부울경': ('부울경', ['부산', '울산', '경남']),
    '대경': ('대구경북', ['대구', '경북']),
    '제주': ('제주', ['제주']),
}
KPI_COLORS = ['#1E2761', '#0B7285', '#2D6A4F', '#7D6608', '#6E2F1A', '#6D28D9', '#B45309', '#0369A1',
              '#9D174D', '#3F6212', '#7C2D12', '#1E40AF', '#065F46', '#86198F', '#854D0E', '#334155']
BADGES = [('#E8EBF8', '#1E2761'), ('#D4EFDF', '#0B7285'), ('#D5F5E3', '#2D6A4F'), ('#FEF9E7', '#7D6608'),
          ('#FDEDEC', '#6E2F1A'), ('#EDE9FE', '#6D28D9'), ('#FEF3C7', '#B45309'), ('#E0F2FE', '#0369A1'),
          ('#FCE7F3', '#9D174D'), ('#ECFCCB', '#3F6212'), ('#FFEDD5', '#7C2D12'), ('#DBEAFE', '#1E40AF'),
          ('#D1FAE5', '#065F46'), ('#FAE8FF', '#86198F'), ('#FEF9C3', '#854D0E'), ('#F1F5F9', '#334155')]


def ask(prompt, default=None):
    v = input(f'{prompt}{f" [{default}]" if default else ""}: ').strip()
    return v or default


def choose_regions():
    print('\n권역을 고르세요')
    keys = list(PRESETS)
    for i, k in enumerate(keys, 1):
        print(f'  {i}. {k:4} — {", ".join(PRESETS[k][1])}')
    print(f'  {len(keys) + 1}. 직접 고르기(시도 여러 개)')
    c = int(ask('번호', '1'))
    if c <= len(keys):
        name, regions = PRESETS[keys[c - 1]]
        return ask('화면에 쓸 권역 이름', name), regions
    for i, sd in enumerate(ORDER, 1):
        print(f'  {i:2}. {sd}')
    picks = ask('시도 번호(쉼표로 여러 개, 예: 1,4,8)')
    regions = [ORDER[int(x) - 1] for x in picks.split(',') if x.strip()]
    return ask('화면에 쓸 권역 이름(예: 수도권)', regions[0]), regions


def news_config(region_name, regions):
    """뉴스 검색어: 권역 시도·주요 도시 / 그 외 시도. 지역어 정규식은 제목 분류용"""
    names = []
    for sd in regions:
        names += ['광주', '전남'] if sd == '전남광주' else [sd]
    cities = [c for sd in regions for c in SIDO[sd][1]]
    q = []
    for n in names:
        q += [f'{n} 재개발', f'{n} 재건축', f'{n} 분양', f'{n} 착공']
    for c in cities:
        if len(q) >= 24:
            break
        if c not in names:
            q.append(f'{c} 아파트 분양')
    others = [sd for sd in ORDER if sd not in regions]
    o = []
    for sd in others:
        for n in (['광주', '전남'] if sd == '전남광주' else [sd]):
            o.append(f'{n} 아파트 분양')
    stem = region_name.replace('권', '')
    words = sorted(set(names + cities + [stem]), key=len, reverse=True)
    return {'region_queries': q, 'other_queries': o[:14], 'region_regex': '|'.join(re.escape(w) for w in words)}


def weather_points(offices, regions, given):
    """영업소 → [영업소, 대표 도시, 격자 nx, ny, ASOS 지점] (기상청 격자표 weather/data/regions.json)
    영업소 이름이 시·군·구나 시도 이름이면 자동으로 찾고, 못 찾으면 대표 도시를 묻는다(--office-cities 로도 지정)"""
    d = json.loads((TEMPLATE / 'weather' / 'data' / 'regions.json').read_text(encoding='utf-8'))
    full = {SIDO[sd][0]: sd for sd in regions}
    rows = d['regions']

    def find(name):
        name = re.sub(r'\s*(영업소|지점|사무소|공장|센터)$', '', name).strip()
        if name in SIDO:                                              # 시도 이름(부산·울산…) → 시도청 위치
            return next((r for r in rows if r[1] == SIDO[name][0] and not r[2]), None)
        if name == '광주' and '전남광주' in regions:                     # 옛 광주광역시 → 시청이 있는 서구
            return next((r for r in rows if r[1] == SIDO['전남광주'][0] and r[2] == '서구'), None)
        for inside in (True, False):                                  # 권역 안을 먼저
            c = [r for r in rows if (r[1] in full) == inside and r[2] in (name, name + '시', name + '군', name + '구')]
            if c:
                return sorted(c, key=lambda r: (r[3] != '', r[0]))[0]
        return None

    out = []
    for o in offices:
        city = given.get(o)
        r = find(city or o)
        while r is None:
            if not sys.stdin.isatty():
                sys.exit(f'영업소 「{o}」의 날씨 대표 도시를 찾지 못했습니다. --office-cities "{o}=도시이름" 으로 지정하세요.')
            city = ask(f'영업소 「{o}」의 날씨 대표 도시(예: 창원)')
            r = find(city or '')
        name = re.sub(r'\s*영업소$', '', o).strip()                    # 첫 화면 영업소 칸 글자(「영업소」 뺀 것)와 같게
        out.append([name, re.sub(r'\s*(영업소|지점|사무소|공장|센터)$', '', city or o).strip(), r[4], r[5], r[8]])
    return out


def wx_place(count, cols):
    """좁은 화면(1500px 이하 OFFICE_COLS_MID칸, 휴대폰 1칸): 영업소 칸 줄과 그 아래 날씨 줄을 번갈아(cols칸씩) — 칸마다 자리를 직접 지정"""
    out = []
    for i in range(count):
        r, c = 2 * (i // cols) + 1, i % cols + 1
        out.append(f'      .office-wx .office-chip:nth-child({i + 1}){{grid-area:{r}/{c};margin-top:{8 if r > 1 else 0}px}}')
        out.append(f'      .office-wx .weather-row>:nth-child({i + 1}){{grid-area:{r + 1}/{c}}}')
    return '\n'.join(out)


def render(text, ctx):
    for k, v in ctx.items():
        text = text.replace('{{' + k + '}}', v)
    return text


def main():
    ap = argparse.ArgumentParser(description='지사별 사이트 만들기')
    ap.add_argument('--branch', help='지사명 (예: 호남지사)')
    ap.add_argument('--preset', choices=list(PRESETS), help='권역 (직접 고를 때는 --sido)')
    ap.add_argument('--sido', help=f'시도 약칭 쉼표 목록. 가능한 값: {",".join(ORDER)}')
    ap.add_argument('--region-name', help='화면에 쓸 권역 이름 (예: 호남권)')
    ap.add_argument('--offices', help='영업소 이름 쉼표 목록 (예: 광주,전주,순천)')
    ap.add_argument('--office-cities', help='영업소별 날씨 대표 도시 (예: "경남동부=창원,경남서부=진주"). 영업소 이름이 도시 이름이면 생략')
    ap.add_argument('--slug', help='영문 짧은 이름(앱 캐시·현장 ID용, 예: honam)')
    ap.add_argument('--repo', default='', help='GitHub 저장소 「계정/저장소」(나중에 branch.json에 적어도 됨)')
    ap.add_argument('--out', help='만들 폴더')
    a = ap.parse_args()

    branch = a.branch or ask('지사명(예: 호남지사)')
    if a.preset:
        region_name, regions = PRESETS[a.preset]
    elif a.sido:
        regions = [x.strip() for x in a.sido.split(',') if x.strip()]
        region_name = regions[0]
    else:
        region_name, regions = choose_regions()
    region_name = a.region_name or region_name
    bad = [r for r in regions if r not in SIDO]
    if bad or not regions:
        sys.exit(f'알 수 없는 시도: {bad} — 가능한 값: {", ".join(ORDER)}')
    regions = [sd for sd in ORDER if sd in regions]                      # 표준 순서
    offices_raw = a.offices or ask('영업소(쉼표로 구분, 예: 광주,전주,순천)', ','.join(regions))
    offices = [o.strip() for o in offices_raw.split(',') if o.strip()]
    slug = a.slug or ask('영문 짧은 이름(앱 캐시용)', 'halla-branch')
    slug = re.sub(r'[^a-z0-9-]', '', slug.lower()) or 'halla-branch'
    given = dict(x.split('=', 1) for x in (a.office_cities or '').split(',') if '=' in x)
    weather = weather_points(offices, regions, {k.strip(): v.strip() for k, v in given.items()})
    out = Path(a.out or ask('만들 폴더', str(KIT.parent / f'{slug}-site'))).resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f'{out} 폴더가 비어 있지 않습니다. 다른 폴더를 지정하세요.')

    n = len(regions)
    mid_cols = 2 if len(offices) in (2, 4) else min(3, len(offices))   # 좁은 화면 한 줄 영업소 수
    chip = lambda o: o if re.search(r'(영업소|지점|사무소|공장|센터)$', o) else f'{o} 영업소'
    ctx = {
        'BRANCH': branch,
        'REGION': region_name,
        'SLUG': slug,
        'TODAY': dt.date.today().strftime('%Y.%m.%d'),
        'FIRST_SIDO_FULL': SIDO[regions[0]][0],
        'GITHUB_REPO': a.repo or '계정/저장소',
        'SIDO_DOTS': ' · '.join(regions),
        'REGION_SUM_TITLE': f'{region_name} {n}개 시도 합계' if n > 1 else f'{region_name} 합계',
        'OFFICE_COUNT': str(min(len(offices), 6)),
        'OFFICE_CHIPS': '\n'.join(f'      <span class="office-chip">{chip(o)}</span>' for o in offices),
        'OFFICE_COLS_MID': str(mid_cols),
        'OFFICE_WX_MID': wx_place(len(offices), mid_cols),
        'OFFICE_WX_SMALL': wx_place(len(offices), 1),   # 휴대폰: 한 줄에 영업소 하나(1주일 날씨가 들어가게)
        'KPI_COLS': str(min(n + 1, 6)),
        'KPI_CARDS': '\n'.join(
            [f'    <div class="kpi r{i}">\n      <div class="kpi-label">{sd}</div>\n      <div class="kpi-val" id="kpi-r{i}">—</div>\n      <div class="kpi-sub">개 현장</div>\n    </div>'
             for i, sd in enumerate(regions)]
            + ['    <div class="kpi total">\n      <div class="kpi-label">전체</div>\n      <div class="kpi-val" id="kpi-total">—</div>\n      <div class="kpi-sub">개 현장</div>\n    </div>']),
        'KPI_CSS': '\n'.join(f'  .kpi.r{i}::after {{ background: {KPI_COLORS[i % 16]}; }}' for i in range(n)),
        'BADGE_CSS': '\n'.join(f'  .badge-r{i} {{ background: {BADGES[i % 16][0]}; color: {BADGES[i % 16][1]}; }}' for i in range(n)),
        'REGION_OPTIONS': '\n'.join(f'        <option value="{sd}">{sd}</option>' for sd in regions),
        'REGIONS_JSON': json.dumps(regions, ensure_ascii=False),
        'REGION_CLASS_JSON': json.dumps({sd: f'badge-r{i}' for i, sd in enumerate(regions)}, ensure_ascii=False),
    }

    shutil.copytree(TEMPLATE, out, dirs_exist_ok=True)
    for p in out.rglob('*'):
        if p.is_file() and p.suffix in ('.html', '.js', '.json', '.md', '.py', '.yml', '.css', '.txt'):
            t = p.read_text(encoding='utf-8')
            if '{{' in t:
                p.write_text(render(t, ctx), encoding='utf-8', newline='\n')
    branch_json = {'branch': branch, 'region': region_name, 'regions': regions, 'offices': offices, 'slug': slug,
                   'id_prefix': slug.upper().replace('-', '')[:8], 'repo': a.repo,
                   'weather': weather, 'news': news_config(region_name, regions)}
    (out / 'branch.json').write_text(json.dumps(branch_json, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    shutil.copy(KIT / 'README.md', out / 'README.md')
    left = [str(p.relative_to(out)) for p in out.rglob('*') if p.is_file() and p.suffix in ('.html', '.js', '.json', '.py')
            and re.search(r'\{\{[A-Z_]+\}\}', p.read_text(encoding='utf-8'))]
    if left:
        print('주의: 채우지 못한 자리표시자가 남은 파일', left)
    print(f'\n완료: {out}')
    print(f'  지사 {branch} · 권역 {region_name} ({", ".join(regions)}) · 영업소 {", ".join(offices)}')
    print('  영업소 날씨 대표 도시: ' + ', '.join(f'{w[0]}→{w[1]}' for w in weather))
    print('\n다음 단계 (만든 폴더에서 실행, README.md 「2. 데이터 채우기」 참고)')
    print('  python construction/tools/applyhome_check.py --seed      # 아파트 착공현황 첫 목록(청약홈 분양공고 기준)')
    print('  python construction/tools/auto_update.py --force         # 착공·인허가 통계(세움터 파일 약 50MB 내려받음)')
    print('  python .github/scripts/update_news.py                    # 업종 뉴스')
    print('  python construction/tools/start_dates.py --auto --force  # 착공 월(건축HUB·세움터, 약 450MB 내려받음, 선택)')
    print('  python -m quality.build --no-github                      # 데이터 품질 점검 결과(data/)')


if __name__ == '__main__':
    main()
