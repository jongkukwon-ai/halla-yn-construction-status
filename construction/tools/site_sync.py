"""아파트 착공현장 자동 추가 — 2026-12-14 사용자 지시(설계: docs/superpowers/specs/2026-12-14-site-sync-design.md).

  1순위 건축HUB 주택인허가 : 영남 5개 시도 100세대 이상·2019년 이후 사업승인·착공일(실제/예정) 있음·준공 전 사업 중
                            목록(construction/index.html RAW)과 짝이 없는 것을 새 줄로 바로 추가
  2순위 세움터            : 시·군·구 공동주택 착공 연면적이 목록보다 1만㎡ 이상 많은 달 → 「빠진 현장 의심」 알림만(현장 이름이 없어 추가 불가)
  3순위 청약홈            : 목록에 없는 100세대 이상·입주 전 분양 단지 추가, 짝 있는 현장의 「미확인」 건설사·분양여부 채움

  사람이 넣은 값은 덮어쓰지 않는다(「미확인」 칸 채우기만). 한 번에 30곳 넘게 추가하려 하면 아무것도 쓰지 않는다.
  자동 추가분은 확인 기록(data/review.json verify) 전까지 품질 점검에서 「확인 필요」.
  확인 기록 = 청약홈 공고의 공급위치(동·번지)가 맞으면 매주 청약홈 단계가 자동으로 씀(2026-12-21~), 공고 전 사업은 사람이 호갱노노로 확인.
  (네이버부동산은 접근 불가라 2026-12-21 검증 출처에서 뺌. 호갱노노는 robots.txt가 자동 수집을 금지해 사람이 화면에서만 확인)

  python construction/tools/site_sync.py --hub 주택인허가.zip [--seumter] [--dry-run] [--max 30] [--out report.md] [--json out.json]
  python construction/tools/site_sync.py --applyhome [--dry-run] [--max 30] [--out report.md] [--json out.json]
  종료 코드: 0 변화 없음 · 10 추가/채움/누락 의심 있음 · 2 추가 상한 초과(아무것도 안 씀) · 1 조회 실패
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import start_dates as sd   # noqa: E402

MIN_UNITS = 100
MIN_APPROVED = '2019'
MAX_ADD = 30


def yn_codes():
    """건축HUB 시군구코드(5자리) → (광역 약칭, 사이트식 시군구 이름) — 창원·포항 일반구는 「창원 성산구」처럼"""
    d = json.loads(sd.REGIONS.read_text(encoding='utf-8'))
    short = {v: k for k, v in sd.SIDO.items()}
    out = {}
    for code, sido, si, gu, *_ in d['regions']:
        if sido not in short or not si:
            continue
        if gu:
            name = f'{si[:-1]} {gu}' if si in ('창원시', '포항시') else f'{si} {gu}'
        else:
            name = si
        out[code[:5]] = (short[sido], name)
    return out


def _ok_date(s):
    s = (s or '').strip()
    return s if len(s) >= 8 and s[:2] in ('19', '20') else ''


def group_projects(housing, today):
    """주택인허가 줄을 사업 단위로 묶고(같은 대지위치·세대수 = 변경 기록) 추가 대상 조건으로 거름 → list[dict]"""
    groups = {}
    for code, recs in housing.items():
        for f in recs:
            try:
                units = int(float(f[17]))
            except ValueError:
                continue
            groups.setdefault((code, f[1].strip(), units), []).append(f)
    out = []
    for (code, addr, units), recs in groups.items():
        recs.sort(key=lambda f: f[28])
        last = recs[-1]
        approved = next((_ok_date(f[23]) for f in recs if _ok_date(f[23])), '')
        actual = next((_ok_date(f[25]) for f in reversed(recs) if _ok_date(f[25])), '')
        planned = next((_ok_date(f[24]) for f in reversed(recs) if _ok_date(f[24])), '')
        start = actual or planned
        done = _ok_date(last[26])
        if units < MIN_UNITS or approved[:4] < MIN_APPROVED or not start or (done and done[:8] <= today):
            continue
        try:
            area = round(float(last[16] or 0)) or None
        except ValueError:
            area = None
        out.append({'code': code, 'addr': addr, 'biz': last[2].strip(), 'units': units, 'area': area,
                    'approved': approved, 'start': start, 'start_actual': bool(actual), 'done': done, 'rec': last})
    out.sort(key=lambda p: (p['code'], p['addr']))
    return out


RECENT_BACK, RECENT_AHEAD = 12, 6        # 2026-12-14 사용자 결정: 착공(실제·예정)이 최근 12개월 ~ 앞으로 6개월인 사업만 추가


def _shift(ymd, months):
    y, m = divmod(int(ymd[:4]) * 12 + int(ymd[4:6]) - 1 + months, 12)
    return f'{y:04d}{m + 1:02d}{ymd[6:8]}'


def split_recent(projects, today):
    """착공일이 [오늘−12개월, 오늘+6개월] 안 → (추가 대상, 참고 목록) — 예정일이 오래 지났거나 먼 미래인 사업은 추가하지 않음"""
    t = today.replace('-', '')
    lo, hi = _shift(t, -RECENT_BACK), _shift(t, RECENT_AHEAD)
    recent = [p for p in projects if lo <= p['start'][:8] <= hi]
    return recent, [p for p in projects if not lo <= p['start'][:8] <= hi]


def split_maybe(projects, rows, ycodes):
    """짝은 못 지었지만 같은 현장일 수 있는 사업(같은 시군구에 같은 동 이름이 단지명·비고에 있거나, 세대수 ±10%·착공 ±1년인 현장)은
    추가하지 않고 「같은 현장인지 확인」 목록으로 → (추가할 것, [(사업, 비슷한 현장 No)])"""
    new, maybe = [], []
    for p in projects:
        sido, city = ycodes.get(p['code'], ('', ''))
        dong, py = _dong(p['addr']), int(p['start'][:4])
        hit = None
        for r in rows:
            if r[2] != sido or r[3] != city or str(r[1]).endswith(HUB_TAG):
                continue
            text = f'{r[1]} {r[12]}'
            m = re.match(r'(\d{4})', str(r[5] or ''))
            near_year = not m or abs(int(m.group(1)) - py) <= 1
            if (dong and dong in text) or (r[7] and 0.9 <= p['units'] / r[7] <= 1.1 and near_year):
                hit = r[0]
                break
        if hit is None:
            new.append(p)
        else:
            maybe.append((p, hit))
    return new, maybe


class TooMany(Exception):
    pass


def guard(n, limit):
    if n > limit:
        raise TooMany(f'한 번에 {n}곳을 추가하려 함(상한 {limit}) — 자료 형식이 바뀌었을 수 있어 아무것도 쓰지 않음. 확인 후 --max 로 상한 조정')


def _ym(s):
    return f'{s[:4]}.{s[4:6]}'


def _d(s):
    return f'{s[:4]}-{s[4:6]}-{s[6:8]}'


def _clean(s):
    return (s or '').replace('"', "'").replace('\n', ' ').strip()


ADDR_KEY = re.compile(r'([가-힣]+(?:동|리|가|읍|면)(?:\d+가)?\s*(?:산)?[\d-]*번지|[가-힣]+(?:동|리|가|읍|면)\s+블록)')


def _dong(addr):
    m = re.search(r'([가-힣]+(?:동|리|가|읍|면)(?:\d+가)?)(?=\s|$)', addr.split(' ', 2)[-1] if addr.count(' ') >= 2 else addr)
    return m.group(1) if m else ''


def hub_row(no, p, place, today):
    """건축HUB 사업 → RAW 14칸(No, 단지명, 광역, 시군구, 건설사, 착공, 준공, 세대수, 착공면적, 유형, 상태, 분양여부, 비고, 신규)"""
    biz = _clean(p['biz']) or f'{_dong(p["addr"])} 공동주택'.strip()
    bad_done = bool(p['done']) and p['done'][:6] <= p['start'][:6]       # 원자료 모순(준공예정 ≤ 착공) → 준공 미확인
    note = (f'[자동 추가 {today} · 건축HUB 주택인허가] 대지위치 {_clean(p["addr"])}, 사업승인 {_d(p["approved"])}, '
            f'착공 {"실제" if p["start_actual"] else "예정"} {_d(p["start"])}'
            + (f', 준공예정 {_d(p["done"])}' + ('(착공보다 빠름)' if bad_done else '') if p['done'] else '')
            + (f', 연면적 {p["area"]:,}㎡' if p['area'] else '')
            + '. 건설사·분양여부는 건축HUB에 없음(청약홈·포털 확인 전)')
    return [no, f'{biz} (자동·건축HUB)', place[0], place[1], '미확인', _ym(p['start']),
            _ym(p['done']) if p['done'] and not bad_done else '미확인', p['units'], p['area'],
            '주상복합' if '주상복합' in biz else '아파트', '공사중' if p['start_actual'] else '착공임박', '미확인', note, True]


def row_line(r):
    return '  ' + json.dumps(r, ensure_ascii=False, separators=(',', ':')) + ','


def insert_rows(html, rows):
    """RAW 배열 끝(첫 `\\n];`) 바로 앞에 새 줄을 넣음"""
    if not rows:
        return html
    start = html.index('const RAW = [')
    end = html.index('\n];', start)
    head = html[:end]
    if head.rstrip().endswith(']'):
        head = head.rstrip() + ','
    return head + '\n' + '\n'.join(row_line(r) for r in rows) + html[end:]


def next_no(rows):
    return max(rows, default=0) + 1


def add_keys(keys, no, p):
    m = ADDR_KEY.search(p['addr'])
    keys[str(no)] = {'hub': '주택인허가', 'addr': m.group(1) if m else p['addr'].split(' ', 2)[-1],
                     'biz': p['biz'][:30], 'hh': p['units'], 'auto': 'site_sync'}


# ── 2순위 세움터: 시·군·구 공동주택 착공 연면적 대비 빠진 현장 의심 ──────────────
GAP_MIN = 10000


def read_apt_starts(name, data):
    """세움터 「시군구별_용도별_건축허가_착공_준공_현황」 → {(광역, 시군구(창원시·포항시는 시), 'YYYY-MM'): 공동주택 착공 ㎡}"""
    import import_seumter as seum
    sh = seum.sheets(name, data)
    text = ' '.join(str(c) for r in sh.get('목차', []) for c in r if c)
    m = re.search(r'(\d{4})\.(\d{2})\.01\s*~', text) or re.search(r'(\d{4})년\s*(\d{2})월', Path(name).name)
    if not m:
        raise RuntimeError(f'{name}: 세움터 기준 월을 찾지 못함')
    month = f'{m.group(1)}-{m.group(2)}'
    out = {}
    for title, rows in sh.items():
        if '착공' not in title or not title.endswith('_01'):
            continue
        col = next((i for r in rows[:8] for i, c in enumerate(r or []) if isinstance(c, str) and '공동주택' in c), None)
        if col is None:
            raise RuntimeError(f'{name}: 세움터 공동주택 열 없음(화면 구조 변경?)')
        for r in rows:
            if not r or len(r) <= col or not isinstance(r[0], str) or r[0] not in seum.SIDO or r[1] == '소계':
                continue
            v = r[col]
            if not isinstance(v, (int, float)):
                continue
            sido, d = seum.SIDO[r[0]], seum.district(r[1] if r[1] not in ('', None) else None)
            if sido == '경북' and d == '군위군':
                sido = '대구'
            out[(sido, d, month)] = out.get((sido, d, month), 0.0) + float(v)
    if not out:
        raise RuntimeError(f'{name}: 세움터 착공 시트를 읽지 못함')
    return out


def _sgg_unit(city):
    return re.sub(r'^(창원|포항)\s.*$', r'\1시', city or '')


def seumter_gaps(apt, rows, months):
    """세움터 공동주택 착공(㎡) − 같은 달 착공으로 목록에 있는 현장 착공면적 합 ≥ 1만㎡ 인 시·군·구·달 → 큰 순"""
    listed = {}
    for r in rows:
        m = re.match(r'(\d{4})\.(\d{2})', str(r[5] or ''))
        if m:
            k = (r[2], _sgg_unit(r[3]), f'{m.group(1)}-{m.group(2)}')
            listed[k] = listed.get(k, 0) + (r[8] or 0)
    out = []
    for (sido, sgg, month), v in apt.items():
        if month not in months:
            continue
        gap = round(v - listed.get((sido, sgg, month), 0))
        if gap >= GAP_MIN:
            out.append({'province': sido, 'city': sgg, 'month': month, 'seumter': round(v),
                        'listed': round(listed.get((sido, sgg, month), 0)), 'gap': gap})
    return sorted(out, key=lambda g: -g['gap'])


def fetch_seumter(n=3):
    """세움터 인허가정보집계 월별 파일 최근 n개월 → (apt, months) — 네트워크(auto_update.py 함수 재사용)"""
    import auto_update as au
    monthly, _ = au.eais_list()
    months = sorted(monthly)[-n:]
    apt = {}
    for mo in months:
        f = au.eais_files(monthly[mo])[0]
        apt.update(read_apt_starts(f['orignlFileNm'], au.eais_download(f['fileId'])))
    return apt, months


# ── 3순위 청약홈 ───────────────────────────────────────────────
HUB_TAG, APPLY_TAG = ' (자동·건축HUB)', ' (자동·청약홈)'


def _city_of(addr):
    t = (addr or '').split()
    if len(t) >= 3 and t[1] in ('창원시', '포항시') and t[2].endswith('구'):
        return f'{t[1][:-1]} {t[2]}'
    return t[1] if len(t) >= 2 else ''


def _notice_ym(s):
    m = re.search(r'(\d{4})\D?(\d{2})', s or '')
    return f'{m.group(1)}.{m.group(2)}' if m else ''


def _sale_text(notice, today):
    ym = _notice_ym(notice)
    return f'분양예정({ym})' if ym > today[:7].replace('-', '.') else f'분양완료(공고 {ym})'


def _addr_row(it, rows):
    """청약홈 공급위치의 동·번지가 비고에 그대로 있는 같은 광역 현장(건축HUB 자동분 등) → No"""
    pairs = sd.ADDR.findall(it['addr'] or '')
    for r in rows:
        if r[2] == it['area'] and any(sd.bunji_hit(r[12] or '', d, b) for d, b in pairs):
            return r[0]
    return None


BLOCK = re.compile(r'(?<![A-Za-z0-9])([A-Za-z]{1,2})\s*-?\s*(\d{1,2})\s*(?:BL|블록|블럭)', re.I)


def _block_keys(text):
    """「S-4BL」「S4블록」「B-10BL」 → {'S4'}, {'B10'} — 택지지구 블록 번호(공급위치가 블록뿐인 공고 짝짓기용)"""
    return {f'{a.upper()}{int(n)}' for a, n in BLOCK.findall(text or '')}


def _block_row(it, rows):
    """청약홈 공고와 블록 번호가 같은 같은 광역·시군구 현장 → No (2026-12-21: 블록 주소 공고가 중복 추가되던 문제)"""
    keys = _block_keys(f"{it['addr']} {it['name']}")
    city = _city_of(it['addr'])
    for r in rows if keys else ():
        if r[2] == it['area'] and r[3] == city and keys & _block_keys(f'{r[1]} {r[12]}'):
            return r[0]
    return None


def applyhome_plan(items, rows, today):
    """applyhome_check.compare 결과 → (새 RAW 줄들(No는 0, 쓸 때 매김), 채우기 [(No, 칸, 값)])"""
    this_month = today[:7].replace('-', '.')
    by_no = {r[0]: r for r in rows}
    new, fills = [], []
    for it in items:
        if it.get('note') or it['movein'] <= this_month:
            continue
        no = it['site_no'] or _addr_row(it, rows) or _block_row(it, rows)
        if no in by_no:
            r = by_no[no]
            if r[1].endswith(HUB_TAG) and not r[1].startswith(it['name'] + ' '):
                fills.append((no, 1, it['name'] + HUB_TAG))
            if '미확인' in (r[4] or '') and it['builder']:
                fills.append((no, 4, _clean(it['builder'])))
            if (r[11] or '미확인') == '미확인' and _notice_ym(it['notice']):
                fills.append((no, 11, _sale_text(it['notice'], today)))
            continue
        if it['units'] < MIN_UNITS:
            continue
        note = (f'[자동 추가 {today} · 청약홈] 공급위치 {_clean(it["addr"])}, 입주자모집공고 {it["notice"]}, 입주예정 {it["movein"]}'
                + (', 주택조합' if it.get('union') else '')
                + '. 세대수는 청약홈 공급세대(일반분양분)라 실제보다 적을 수 있음. '
                  '상태 공사중은 선분양 공고가 착공 신고 뒤에 나온다는 제도에 따른 추정(착공 월 미확인)')
        name = _clean(it['name'])
        new.append([0, name + APPLY_TAG, it['area'], _city_of(it['addr']), _clean(it['builder']) or '미확인', '미확인',
                    it['movein'], it['units'], None, '주상복합' if '주상복합' in name else '아파트', '공사중',
                    _sale_text(it['notice'], today), note, True])
    return new, fills


AUTO_MARK = '[자동 추가 '


def _verify_text(it, today):
    return f'청약홈 {today} · {_clean(it["name"])} (공급위치 {_clean(it["addr"])}, 입주자모집공고 {it["notice"]})'


def applyhome_verify(items, rows, verified, today):
    """2026-12-21 사용자 결정: 자동 추가 현장(비고 「[자동 추가 」)은 청약홈 공고의 공급위치(동·번지)가 비고 대지위치와 맞으면
    「확인 완료」로 자동 기록 → {"A<No>": "청약홈 날짜 · 단지명 (공급위치…, 공고…)"} (이미 기록 있는 현장·수동 현장은 빼고)"""
    out = {}
    for it in items:
        if it.get('note'):
            continue
        pairs = sd.ADDR.findall(it['addr'] or '')
        block_no = _block_row(it, rows)
        for r in rows:
            key = f'A{r[0]}'
            if key in verified or key in out or not str(r[12] or '').startswith(AUTO_MARK) or r[2] != it['area']:
                continue
            if any(sd.bunji_hit(r[12], d, b) for d, b in pairs) or r[0] == block_no:
                out[key] = _verify_text(it, today)
    return out


def apply_fills(html, fills):
    """채우기 목록대로 해당 No 줄의 칸만 바꿈"""
    want = {}
    for no, col, val in fills:
        want.setdefault(no, []).append((col, val))
    out = []
    for line in html.split('\n'):
        m = sd.ROW.match(line)
        if m and int(m.group(2)) in want:
            r = json.loads(line.strip().rstrip(','))
            for col, val in want[int(m.group(2))]:
                r[col] = val
            line = m.group(1) + json.dumps(r, ensure_ascii=False, separators=(',', ':')) + m.group(16)
        out.append(line)
    return '\n'.join(out)


# ── 실행 ──────────────────────────────────────────────────────
PAGE = sd.PAGE
KEYS = sd.KEYS
RESULT = sd.ROOT / 'data' / 'site_sync.json'
REVIEW = sd.ROOT / 'data' / 'review.json'


def _today(today):
    if today:
        return today
    from datetime import datetime
    return datetime.now(sd.KST).strftime('%Y-%m-%d')


def raw_lists(html):
    """RAW 줄 → 14칸 리스트들"""
    out = []
    for line in html.split('\n'):
        if sd.ROW.match(line):
            out.append(json.loads(line.strip().rstrip(',')))
    return out


def _rows_by_no(html):
    return {int(m.group(2)): m for m in (sd.ROW.match(l) for l in html.split('\n')) if m}


def _brief(r):
    return {'no': r[0], 'name': r[1], 'province': r[2], 'city': r[3], 'units': r[7], 'start': r[5]}


def _save(section, res):
    data = json.loads(RESULT.read_text(encoding='utf-8')) if RESULT.exists() else {}
    data['_설명'] = '착공현장 자동 추가(construction/tools/site_sync.py) 마지막 실행 결과 — 자동으로 씀'
    data[section] = res
    RESULT.parent.mkdir(parents=True, exist_ok=True)
    RESULT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')


def hub_step(housing_zip, dry=False, limit=MAX_ADD, today=None, seumter=None):
    """1·2순위: 건축HUB 새 현장 추가 + (seumter=(apt, months) 또는 'fetch'면) 세움터 누락 의심 → 결과 dict"""
    today = _today(today)
    html = PAGE.read_text(encoding='utf-8')
    rows = _rows_by_no(html)
    keys = json.loads(KEYS.read_text(encoding='utf-8')) if KEYS.exists() else {}
    ycodes = yn_codes()
    housing = sd.read_housing(str(housing_zip), set(ycodes))
    projects = new_hub_projects(group_projects(housing, today.replace('-', '')), rows, keys, sd.code_map(), housing)
    projects, reference = split_recent(projects, today)
    projects, maybe = split_maybe(projects, raw_lists(html), ycodes)
    guard(len(projects), limit)
    no, added = next_no(rows), []
    for p in projects:
        added.append(hub_row(no, p, ycodes[p['code']], today))
        add_keys(keys, no, p)
        no += 1
    gaps, months = [], []
    if seumter is not None:
        apt, months = fetch_seumter() if seumter == 'fetch' else seumter
        gaps = seumter_gaps(apt, raw_lists(html) + added, months)
    res = {'run': today, 'source': '건축HUB 주택인허가', 'added': [_brief(r) for r in added], 'fills': [],
           'gaps': gaps, 'seumter_months': months,
           'maybe': [{'addr': p['addr'], 'biz': p['biz'], 'units': p['units'], 'start': _ym(p['start']), 'similar_no': no}
                     for p, no in maybe],
           'reference': [{'addr': p['addr'], 'biz': p['biz'], 'units': p['units'], 'start': _ym(p['start']),
                          'actual': p['start_actual'], 'province': ycodes[p['code']][0], 'city': ycodes[p['code']][1]}
                         for p in reference]}
    if not dry:
        if added:
            PAGE.write_text(insert_rows(html, added), encoding='utf-8', newline='')
            KEYS.write_text(json.dumps(dict(sorted(keys.items(), key=lambda kv: int(kv[0]))), ensure_ascii=False, indent=1) + '\n',
                            encoding='utf-8')
        _save('hub', res)
    res['added'] = added if dry else res['added']
    return res


def applyhome_step(dry=False, limit=MAX_ADD, today=None, min_rows=50):
    """3순위: 청약홈 공고 조회 → 새 현장 추가·「미확인」 칸 채우기 → 결과 dict"""
    import applyhome_check as ah
    today = _today(today)
    notices, first, last = ah.fetch()
    html = PAGE.read_text(encoding='utf-8')
    rows = raw_lists(html)
    if len(rows) < min_rows:
        raise RuntimeError(f'사이트 RAW를 {len(rows)}건만 읽음')
    alias = json.loads(ah.ALIAS.read_text(encoding='utf-8')) if ah.ALIAS.exists() else {}
    alias = {k: v for k, v in alias.items() if not k.startswith('_')}
    items = ah.compare(notices, rows, alias)
    new, fills = applyhome_plan(items, rows, today)
    guard(len(new), limit)
    no = next_no({r[0]: r for r in rows})
    for r in new:
        r[0] = no
        no += 1
    review = json.loads(REVIEW.read_text(encoding='utf-8')) if REVIEW.exists() else {'dup': {}, 'ack': {}}
    verified = review.get('verify', {})
    found = applyhome_verify(items, rows, verified, today)
    by_name = {_clean(it['name']) + APPLY_TAG: it for it in items}
    for r in new:                                   # 청약홈 공고로 새로 넣은 현장은 그 공고가 근거 → 바로 확인 완료
        if by_name.get(r[1]):
            found[f'A{r[0]}'] = _verify_text(by_name[r[1]], today)
    names = {r[0]: r[1] for r in rows + new}
    res = {'run': today, 'source': f'청약홈 입주자모집공고 {first[:4]}.{first[4:]}~{last[:4]}.{last[4:]}',
           'added': [_brief(r) for r in new], 'fills': [list(f) for f in fills], 'gaps': [],
           'verified': [{'no': int(k[1:]), 'name': names.get(int(k[1:]), ''), 'by': v} for k, v in sorted(found.items(), key=lambda kv: int(kv[0][1:]))]}
    if not dry:
        if new or fills:
            PAGE.write_text(apply_fills(insert_rows(html, new), fills), encoding='utf-8', newline='')
        if found:
            review['verify'] = dict(sorted({**verified, **found}.items(), key=lambda kv: int(kv[0][1:])))
            REVIEW.write_text(json.dumps(review, ensure_ascii=False, indent=1) + '\n', encoding='utf-8', newline='\n')
        _save('applyhome', res)
    return res


FILL_LABEL = {1: '단지명', 4: '건설사', 11: '분양여부'}


def report_md(res, label):
    L = [f'착공현장 자동 추가({label}) — {res["run"]} 실행 결과', '']
    L.append(f'### 목록에 추가한 현장 ({len(res["added"])}곳)')
    if res['added']:
        L += ['| No | 단지명 | 지역 | 세대수 | 착공 |', '|---|---|---|---|---|']
        L += [f"| No.{a['no']} | {a['name']} | {a['province']} {a['city']} | {a['units'] or '미확인'} | {a['start']} |" for a in res['added']]
        L += ['', '추가한 현장은 청약홈 공고가 나오면 매주 자동으로 「확인 완료」가 기록됩니다. 그 전에는 품질 관리 화면의 '
                  '「호갱노노에서 보기」로 확인한 뒤 「확인 완료」를 기록해 주세요(기록 전까지 「확인 필요」).']
    else:
        L.append('없음')
    if res.get('maybe'):
        L += ['', f'### 추가하지 않음 — 목록의 비슷한 현장과 같은 현장인지 확인 필요 ({len(res["maybe"])}건)',
              '같은 현장이면 construction/tools/start_keys.json 에 그 현장 No의 짝(주소·세대수)을 적어 두면 다음부터 빠지고 착공 근거도 붙습니다. '
              '다른 현장이면 목록에 직접 넣어 주세요.']
        L += [f"- {m['addr']} · {m['biz'] or '사업명 없음'} · {m['units']:,}세대 · 착공 {m['start']} ↔ 목록 No.{m['similar_no']}"
              for m in res['maybe']]
    if res.get('reference'):
        L += ['', f'### 참고 — 착공일이 최근 {RECENT_BACK}개월~앞으로 {RECENT_AHEAD}개월 밖이라 추가하지 않은 사업 ({len(res["reference"])}건)',
              '예정일이 오래 지났거나(사업 지연·기록 미갱신 가능) 먼 미래인 사업입니다. 확인 후 필요하면 목록에 직접 넣어 주세요.',
              '<details><summary>목록 펼치기</summary>', '']
        L += [f"- {m['province']} {m['city']} · {m['biz'] or m['addr']} · {m['units']:,}세대 · 착공 {'실제' if m['actual'] else '예정'} {m['start']}"
              for m in sorted(res['reference'], key=lambda m: (m['province'], m['city'], m['start']))]
        L += ['', '</details>']
    if res.get('fills'):
        L += ['', f'### 「미확인」 칸 채움 ({len(res["fills"])}건)']
        L += [f'- No.{no} {FILL_LABEL.get(col, col)} → {val}' for no, col, val in res['fills']]
    if res.get('verified'):
        L += ['', f'### 청약홈 공고로 확인 완료 기록 ({len(res["verified"])}곳)',
              '공고의 공급위치(동·번지)가 자동 추가 현장의 대지위치와 같아 data/review.json 「verify」에 자동으로 적었습니다.']
        L += [f"- No.{v['no']} {v['name']} — {v['by']}" for v in res['verified']]
    if res.get('seumter_months') or res.get('gaps'):
        L += ['', f'### 세움터 공동주택 착공 대비 빠진 현장 의심 ({", ".join(res.get("seumter_months") or [])}, 차이 {GAP_MIN:,}㎡ 이상) — {len(res["gaps"])}건']
        L += [f"- {g['province']} {g['city']} {g['month']}: 세움터 {g['seumter']:,}㎡ / 목록 {g['listed']:,}㎡ → 차이 {g['gap']:,}㎡"
              for g in res['gaps']] or ['없음']
    return '\n'.join(L) + '\n'


def main():
    import argparse
    ap = argparse.ArgumentParser(description='아파트 착공현장 자동 추가(건축HUB → 세움터 → 청약홈)')
    ap.add_argument('--hub', help='건축HUB 주택인허가 기본개요 zip')
    ap.add_argument('--seumter', action='store_true', help='--hub 와 함께: 세움터 최근 3개월 누락 의심 점검')
    ap.add_argument('--applyhome', action='store_true', help='청약홈 단계 실행')
    ap.add_argument('--summary', choices=['hub', 'applyhome'], help='data/site_sync.json 의 마지막 결과로 보고서만 만듦')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--max', type=int, default=MAX_ADD)
    ap.add_argument('--out')
    ap.add_argument('--json')
    a = ap.parse_args()
    try:
        if a.summary:
            data = json.loads(RESULT.read_text(encoding='utf-8')) if RESULT.exists() else {}
            res = data.get(a.summary)
            if not res or res.get('run') != _today(None):
                print('오늘 실행 결과 없음')
                sys.exit(0)
            label = '건축HUB·세움터' if a.summary == 'hub' else '청약홈'
        elif a.hub:
            res, label = hub_step(a.hub, a.dry_run, a.max, seumter='fetch' if a.seumter else None), '건축HUB·세움터'
            if a.dry_run:
                res['added'] = [_brief(r) for r in res['added']]
        elif a.applyhome:
            res, label = applyhome_step(a.dry_run, a.max), '청약홈'
        else:
            sys.exit(__doc__)
    except TooMany as e:
        print(f'::error::{e}')
        sys.exit(2)
    except Exception as e:
        print(f'::error::착공현장 자동 추가 실패 — {type(e).__name__}: {str(e)[:300]}')
        sys.exit(1)
    text = report_md(res, label + (' · 미리보기(파일 안 고침)' if a.dry_run else ''))
    if a.out:
        Path(a.out).write_text(text, encoding='utf-8')
    if a.json:
        Path(a.json).write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding='utf-8')
    print(text.split('\n')[0] + f' — 추가 {len(res["added"])}곳, 채움 {len(res.get("fills", []))}건, 누락 의심 {len(res.get("gaps", []))}건')
    sys.exit(10 if res["added"] or res.get("fills") or res.get("gaps") or res.get("maybe") or res.get("verified") else 0)


def _rec_id(f):
    return (f[1].strip(), int(float(f[17])))


def new_hub_projects(projects, rows, keys, cmap, housing):
    """목록 어느 줄과도 짝이 안 되는 사업만 — 짝: start_keys.json(by_key) 또는 주소·세대수 자동 짝(auto_match, 주택인허가만)"""
    taken = set()
    for no, m in rows.items():
        code = sd.sgg_code(cmap, m.group(4), m.group(5))
        key = keys.get(str(no))
        if key and key.get('hub') is False:
            continue
        if key and key.get('hub') == '주택인허가':
            rec = sd.by_key(key, code, housing, {})
            if rec is not None:
                taken.add(_rec_id(rec))
        elif key and key.get('addr') and key.get('hh'):
            for f in housing.get(code, []):          # 건축인허가로 짝지은 현장도 같은 번지·세대수 주택인허가 사업은 이미 있는 것으로 봄
                if key['addr'] in f[1] and f[17].split('.')[0] == str(key['hh']):
                    taken.add(_rec_id(f))
        hit = sd.auto_match(m, code, housing, {})
        if hit:
            taken.add(_rec_id(hit[1]))
    return [p for p in projects if (p['addr'], p['units']) not in taken]


if __name__ == "__main__":
    main()
