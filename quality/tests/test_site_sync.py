"""착공현장 자동 추가(construction/tools/site_sync.py) 단위 테스트 — 가상 자료만 사용.

  python -m unittest discover -s quality/tests -t .
"""
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'construction' / 'tools'))
import site_sync      # noqa: E402
import start_dates    # noqa: E402

TODAY = '20261214'


def hrec(addr, biz, code, units, area, approved, planned, actual, done, processed):
    """건축HUB 주택인허가 기본개요 가상 줄(29칸)"""
    f = [''] * 29
    f[1], f[2], f[3] = addr, biz, code
    f[16], f[17] = str(area), str(units)
    f[23], f[24], f[25], f[26], f[28] = approved, planned, actual, done, processed
    return f


def raw_line(no, name, sido, sgg, units, area, note, builder='가나건설', start='2026.03', status='공사중', sale='미확인'):
    return '  ' + json.dumps([no, name, sido, sgg, builder, start, '2029.01', units, area, '아파트', status, sale, note, False],
                             ensure_ascii=False, separators=(',', ':')) + ','


def page(*lines):
    return ('<script>\nconst RAW = [\n  // 머리말\n' + '\n'.join(lines) + '\n];\n'
            '// 착공 월 근거\nconst START_SRC = {"기준":{},"r":{}};\nconst RAW_SOC = [\n  [1,"소"]\n];\n</script>\n')


def rows_of(html):
    out = {}
    for line in html.split('\n'):
        m = start_dates.ROW.match(line)
        if m:
            out[int(m.group(2))] = m
    return out


CMAP = {('부산광역시', '해운대구'): '26350'}
P_ACTUAL = dict(code='26350', addr='부산광역시 해운대구 우동 100번지', biz='우동 공동주택', units=300, area=40000,
                approved='20230101', start='20260315', start_actual=True, done='20290101', rec=None)


class Grouping(unittest.TestCase):
    def test_group_merges_change_records(self):
        h = {'26350': [hrec('부산광역시 해운대구 우동 100번지', '우동 공동주택', '26350', 300, 40000, '20230101', '20260301', '', '20290101', '20250101'),
                       hrec('부산광역시 해운대구 우동 100번지', '우동 공동주택', '26350', 300, 40020, '20230101', '20260301', '20260315', '20290101', '20260401')]}
        ps = site_sync.group_projects(h, TODAY)
        self.assertEqual(len(ps), 1)
        self.assertEqual(ps[0]['start'], '20260315')
        self.assertTrue(ps[0]['start_actual'])
        self.assertEqual(ps[0]['units'], 300)

    def test_planned_start_kept(self):
        h = {'26350': [hrec('부산광역시 해운대구 우동 100번지', '우동', '26350', 300, 40000, '20230101', '20270301', '', '20300101', '20260401')]}
        p = site_sync.group_projects(h, TODAY)[0]
        self.assertEqual(p['start'], '20270301')
        self.assertFalse(p['start_actual'])

    def test_filters(self):
        h = {'26350': [
            hrec('부산 해운대구 우동 1번지', 'a', '26350', 99, 20000, '20230101', '20260301', '', '20290101', '1'),       # 100세대 미만
            hrec('부산 해운대구 우동 2번지', 'b', '26350', 300, 40000, '20181231', '20260301', '', '20290101', '1'),      # 2018 승인
            hrec('부산 해운대구 우동 3번지', 'c', '26350', 300, 40000, '20230101', '', '', '20290101', '1'),              # 착공일 없음
            hrec('부산 해운대구 우동 4번지', 'd', '26350', 300, 40000, '20230101', '20230301', '20230301', '20251201', '1'),  # 준공 지남
        ]}
        self.assertEqual(site_sync.group_projects(h, TODAY), [])

    def test_done_blank_kept(self):
        h = {'26350': [hrec('부산 해운대구 우동 5번지', 'e', '26350', 300, 40000, '20230101', '20260301', '', '', '1')]}
        self.assertEqual(len(site_sync.group_projects(h, TODAY)), 1)


class NewProjects(unittest.TestCase):
    H = {'26350': [hrec('부산광역시 해운대구 우동 100번지', '우동 공동주택', '26350', 300, 40000, '20230101', '20260301', '', '20290101', '20260401'),
                   hrec('부산광역시 해운대구 중동 777번지', '중동 공동주택', '26350', 450, 60000, '20240101', '20260601', '', '20300101', '20260401')]}

    def test_existing_site_not_added(self):
        html = page(raw_line(1, '해운대 테스트', '부산', '해운대구', 300, 40000, '해운대구 우동 100번지 일원'))
        ps = site_sync.group_projects(self.H, TODAY)
        new = site_sync.new_hub_projects(ps, rows_of(html), {}, CMAP, self.H)
        self.assertEqual([p['addr'] for p in new], ['부산광역시 해운대구 중동 777번지'])

    def test_keyed_site_not_added(self):
        html = page(raw_line(1, '이름만 다름', '부산', '해운대구', 450, None, ''))
        keys = {'1': {'hub': '주택인허가', 'addr': '중동 777번지', 'biz': '', 'hh': 450}}
        ps = site_sync.group_projects(self.H, TODAY)
        new = site_sync.new_hub_projects(ps, rows_of(html), keys, CMAP, self.H)
        self.assertEqual([p['addr'] for p in new], ['부산광역시 해운대구 우동 100번지'])

    def test_maybe_same_by_dong_skipped(self):
        """번지 없이 동 이름만 있는 기존 현장(짝 못 지음) — 같은 시군구·같은 동 사업은 추가하지 않고 확인 대상으로"""
        html = page(raw_line(1, '중동 재개발 (중동5구역)', '부산', '해운대구', 800, None, '해운대구 중동 재개발'))
        ps = site_sync.group_projects(self.H, TODAY)
        new, maybe = site_sync.split_maybe(site_sync.new_hub_projects(ps, rows_of(html), {}, CMAP, self.H),
                                           site_sync.raw_lists(html), {'26350': ('부산', '해운대구')})
        self.assertEqual([p['addr'] for p in new], ['부산광역시 해운대구 우동 100번지'])
        self.assertEqual([(p['addr'], no) for p, no in maybe], [('부산광역시 해운대구 중동 777번지', 1)])

    def test_maybe_same_by_units_skipped(self):
        """동 이름이 없어도 같은 시군구에 세대수 ±20% 현장이 있으면 추가하지 않음"""
        html = page(raw_line(1, '센텀 대단지', '부산', '해운대구', 330, None, ''))
        ps = site_sync.group_projects(self.H, TODAY)
        new, maybe = site_sync.split_maybe(site_sync.new_hub_projects(ps, rows_of(html), {}, CMAP, self.H),
                                           site_sync.raw_lists(html), {'26350': ('부산', '해운대구')})
        self.assertEqual([p['addr'] for p in new], ['부산광역시 해운대구 중동 777번지'])
        self.assertEqual([no for _, no in maybe], [1])

    def test_sgg_code_pohang_gu(self):
        """2026-12-20 버그: 「포항 북구」를 「포항시 북구」 코드로 못 바꿔 이미 넣은 포항 현장 3곳이 다시 추가됨"""
        cm = start_dates.code_map()
        self.assertEqual(start_dates.sgg_code(cm, '경북', '포항 북구'), '47113')
        self.assertEqual(start_dates.sgg_code(cm, '경북', '포항 남구'), '47111')
        self.assertEqual(start_dates.sgg_code(cm, '경남', '창원 성산구'), '48123')

    def test_fill_done_skips_before_start(self):
        """2026-12-20 버그: 준공 「미확인」을 건축HUB 준공예정(2026-12)으로 채웠는데 착공(2027-01)보다 빨라 검증 실패(No.263)"""
        self.assertEqual(start_dates.fill_done('미확인', '20261231', '20270131', '20261220'), '미확인')
        self.assertEqual(start_dates.fill_done('미확인', '20291231', '20270131', '20261220'), '2029.12')
        self.assertEqual(start_dates.fill_done('2030.03', '20291231', '20270131', '20261220'), '2030.03')
        self.assertEqual(start_dates.fill_done('미확인', '20251231', '20240131', '20261220'), '미확인')   # 이미 지난 준공예정은 채우지 않음(기존 동작)

    def test_yn_codes(self):
        cm = site_sync.yn_codes()
        self.assertEqual(cm['48123'], ('경남', '창원 성산구'))
        self.assertEqual(cm['47111'], ('경북', '포항 남구'))
        self.assertEqual(cm['26350'], ('부산', '해운대구'))
        self.assertNotIn('11110', cm)


class Recent(unittest.TestCase):
    """2026-12-14 사용자 결정: 착공일(실제·예정)이 최근 12개월 ~ 앞으로 6개월인 사업만 추가, 나머지는 참고 목록"""

    def test_split_recent(self):
        ps = [dict(P_ACTUAL, addr=a, start=s) for a, s in
              (('a', '20251214'), ('b', '20251213'), ('c', '20270614'), ('d', '20270615'), ('e', '20200101'), ('f', '20261201'))]
        recent, ref = site_sync.split_recent(ps, '2026-12-14')
        self.assertEqual([p['addr'] for p in recent], ['a', 'c', 'f'])
        self.assertEqual([p['addr'] for p in ref], ['b', 'd', 'e'])


class HubRow(unittest.TestCase):
    def test_hub_row_values(self):
        r = site_sync.hub_row(190, P_ACTUAL, ('부산', '해운대구'), '2026-12-14')
        self.assertEqual(r[0], 190)
        self.assertEqual(r[1], '우동 공동주택 (자동·건축HUB)')
        self.assertEqual((r[2], r[3], r[4]), ('부산', '해운대구', '미확인'))
        self.assertEqual((r[5], r[6]), ('2026.03', '2029.01'))
        self.assertEqual((r[7], r[8], r[9], r[10], r[11]), (300, 40000, '아파트', '공사중', '미확인'))
        self.assertTrue(r[12].startswith('[자동 추가 2026-12-14 · 건축HUB 주택인허가] '))
        self.assertIn('우동 100번지', r[12])
        self.assertIs(r[13], True)

    def test_planned_is_imminent(self):
        r = site_sync.hub_row(1, dict(P_ACTUAL, start='20270301', start_actual=False), ('부산', '해운대구'), '2026-12-14')
        self.assertEqual((r[5], r[10]), ('2027.03', '착공임박'))

    def test_planned_passed_stays_imminent(self):
        r = site_sync.hub_row(1, dict(P_ACTUAL, start='20260301', start_actual=False), ('부산', '해운대구'), '2026-12-14')
        self.assertEqual(r[10], '착공임박')

    def test_type_mixed_use(self):
        r = site_sync.hub_row(1, dict(P_ACTUAL, biz='우동 주상복합 신축'), ('부산', '해운대구'), '2026-12-14')
        self.assertEqual(r[9], '주상복합')

    def test_blank_biz_and_done(self):
        r = site_sync.hub_row(1, dict(P_ACTUAL, biz='', done=''), ('부산', '해운대구'), '2026-12-14')
        self.assertEqual(r[1], '우동 공동주택 (자동·건축HUB)')
        self.assertEqual(r[6], '미확인')

    def test_done_before_start_is_unknown(self):
        """건축HUB 원자료에서 준공예정이 착공(예정)보다 빠르면 준공은 「미확인」, 비고에 원래 값"""
        r = site_sync.hub_row(1, dict(P_ACTUAL, start='20270101', start_actual=False, done='20261231'), ('경남', '밀양시'), '2026-12-14')
        self.assertEqual(r[6], '미확인')
        self.assertIn('준공예정 2026-12-31(착공보다 빠름)', r[12])

    def test_quotes_escaped(self):
        line = site_sync.row_line(site_sync.hub_row(1, dict(P_ACTUAL, biz='A"B\\C'), ('부산', '해운대구'), '2026-12-14'))
        self.assertIsNotNone(start_dates.ROW.match(line))

    def test_insert_rows(self):
        html = page(raw_line(1, '기존', '부산', '해운대구', 300, 40000, ''))
        out = site_sync.insert_rows(html, [site_sync.hub_row(2, P_ACTUAL, ('부산', '해운대구'), '2026-12-14')])
        self.assertEqual(sorted(rows_of(out)), [1, 2])
        self.assertIn('const RAW_SOC = [\n  [1,"소"]\n];', out)
        self.assertLess(out.index('(자동·건축HUB)'), out.index('const START_SRC'))

    def test_insert_after_row_without_comma(self):
        html = page(raw_line(1, '기존', '부산', '해운대구', 300, 40000, '').rstrip(','))
        out = site_sync.insert_rows(html, [site_sync.hub_row(2, P_ACTUAL, ('부산', '해운대구'), '2026-12-14')])
        self.assertEqual(sorted(rows_of(out)), [1, 2])

    def test_next_no(self):
        html = page(raw_line(5, 'a', '부산', '해운대구', 300, 1, ''), raw_line(9, 'b', '부산', '해운대구', 300, 1, ''))
        self.assertEqual(site_sync.next_no(rows_of(html)), 10)

    def test_add_keys(self):
        keys = {}
        site_sync.add_keys(keys, 190, P_ACTUAL)
        self.assertEqual(keys['190'], {'hub': '주택인허가', 'addr': '우동 100번지', 'biz': '우동 공동주택', 'hh': 300, 'auto': 'site_sync'})

    def test_max_guard(self):
        with self.assertRaises(site_sync.TooMany):
            site_sync.guard(31, 30)
        site_sync.guard(30, 30)


class Seumter(unittest.TestCase):
    def fake_sheets(self, name, data):
        return {
            '목차': [['기간 2026.10.01 ~ 2026.10.31']],
            '착공_01': [['시도', '시군구', '총계', '주거용', None],
                        [None, None, None, '단독주택', '공동주택'],
                        ['부산광역시', '소계', 90000, 10000, 70000],
                        ['부산광역시', '해운대구', 60000, 5000, 52000],
                        ['경상남도', '창원시 성산구', 30000, 5000, 18000],
                        ['서울특별시', '종로구', 9999, 0, 9999]],
            '허가_01': [['시도', '시군구', '총계', '주거용', None], ['부산광역시', '해운대구', 1, 1, 1]],
        }

    def test_read_apt_starts(self):
        import import_seumter
        orig = import_seumter.sheets
        import_seumter.sheets = self.fake_sheets
        try:
            got = site_sync.read_apt_starts('시군구별_용도별_건축허가_착공_준공_현황(2026년10월).xlsx', b'')
        finally:
            import_seumter.sheets = orig
        self.assertEqual(got, {('부산', '해운대구', '2026-10'): 52000.0, ('경남', '창원시', '2026-10'): 18000.0})

    def test_read_apt_starts_no_column(self):
        import import_seumter
        orig = import_seumter.sheets
        import_seumter.sheets = lambda n, d: {'목차': [['2026.10.01 ~']], '착공_01': [['시도', '시군구', '총계'], ['부산광역시', '해운대구', 1]]}
        try:
            with self.assertRaises(RuntimeError):
                site_sync.read_apt_starts('x(2026년10월).xlsx', b'')
        finally:
            import_seumter.sheets = orig

    def row(self, sgg, start, area):
        return [1, 'X', '부산' if '구' in sgg and '창원' not in sgg else '경남', sgg, 'A', start, '2029.01', 300, area,
                '아파트', '공사중', '미확인', '', False]

    def test_gap_reported(self):
        g = site_sync.seumter_gaps({('부산', '해운대구', '2026-10'): 52000.0}, [self.row('해운대구', '2026.10', 40000)], ['2026-10'])
        self.assertEqual(len(g), 1)
        self.assertEqual((g[0]['province'], g[0]['city'], g[0]['month'], g[0]['gap']), ('부산', '해운대구', '2026-10', 12000))

    def test_gap_small_ignored(self):
        g = site_sync.seumter_gaps({('부산', '해운대구', '2026-10'): 49999.0}, [self.row('해운대구', '2026.10(예정)', 40000)], ['2026-10'])
        self.assertEqual(g, [])

    def test_changwon_merged(self):
        rows = [self.row('창원 성산구', '2026.10', 10000), self.row('창원 의창구', '2026.10', 5000)]
        g = site_sync.seumter_gaps({('경남', '창원시', '2026-10'): 18000.0}, rows, ['2026-10'])
        self.assertEqual(g, [])

    def test_other_month_ignored(self):
        g = site_sync.seumter_gaps({('부산', '해운대구', '2026-09'): 52000.0}, [], ['2026-10'])
        self.assertEqual(g, [])


def item(**kw):
    base = dict(area='부산', name='해운대 테스트', notice='2026-11-20', addr='부산광역시 해운대구 중동 500번지 일원', units=150,
                movein='2029.05', builder='가나건설(주)', union=False, site_no=None, note=None)
    base.update(kw)
    return base


def row(no, name='기존 단지', builder='다라건설', sale='분양완료(2025.01)', note='', sgg='해운대구'):
    return [no, name, '부산', sgg, builder, '2025.01', '2028.01', 300, 40000, '아파트', '공사중', sale, note, False]


class Applyhome(unittest.TestCase):
    def test_applyhome_new_row(self):
        new, fills = site_sync.applyhome_plan([item()], [row(1)], '2026-12-14')
        self.assertEqual(fills, [])
        r = new[0]
        self.assertEqual(r[1], '해운대 테스트 (자동·청약홈)')
        self.assertEqual((r[2], r[3], r[4]), ('부산', '해운대구', '가나건설(주)'))
        self.assertEqual((r[5], r[6], r[7], r[8]), ('미확인', '2029.05', 150, None))
        self.assertEqual((r[10], r[11]), ('공사중', '분양완료(공고 2026.11)'))
        self.assertTrue(r[12].startswith('[자동 추가 2026-12-14 · 청약홈] '))
        self.assertIn('일반분양분', r[12])
        self.assertIn('추정', r[12])

    def test_changwon_city(self):
        new, _ = site_sync.applyhome_plan([item(area='경남', addr='경상남도 창원시 성산구 중앙동 99-4번지 일원')], [], '2026-12-14')
        self.assertEqual((new[0][2], new[0][3]), ('경남', '창원 성산구'))

    def test_future_notice_is_planned(self):
        new, _ = site_sync.applyhome_plan([item(notice='2027-01-05')], [], '2026-12-14')
        self.assertEqual(new[0][11], '분양예정(2027.01)')

    def test_skip_small_or_moved_in(self):
        new, _ = site_sync.applyhome_plan([item(units=99), item(name='b', movein='2026.11'), item(name='c', note='제외')], [], '2026-12-14')
        self.assertEqual(new, [])

    def test_fill_unknown_only(self):
        _, fills = site_sync.applyhome_plan([item(site_no=1)], [row(1, builder='미확인', sale='미확인')], '2026-12-14')
        self.assertEqual(sorted(fills), [(1, 4, '가나건설(주)'), (1, 11, '분양완료(공고 2026.11)')])
        _, fills = site_sync.applyhome_plan([item(site_no=1)], [row(1)], '2026-12-14')
        self.assertEqual(fills, [])

    def test_applyhome_fills_hub_row(self):
        hub = row(7, name='중동 공동주택 (자동·건축HUB)', builder='미확인', sale='미확인',
                  note='[자동 추가 2026-11-20 · 건축HUB 주택인허가] 대지위치 부산광역시 해운대구 중동 500번지, 사업승인 2024-01-01')
        new, fills = site_sync.applyhome_plan([item()], [hub], '2026-12-14')
        self.assertEqual(new, [])
        self.assertIn((7, 1, '해운대 테스트 (자동·건축HUB)'), fills)
        self.assertIn((7, 4, '가나건설(주)'), fills)

    HUB_NOTE = '[자동 추가 2026-11-20 · 건축HUB 주택인허가] 대지위치 부산광역시 해운대구 중동 500번지, 사업승인 2024-01-01'

    def test_verify_auto_row_by_address(self):
        """2026-12-21 사용자 결정: 자동 추가 현장은 청약홈 공고의 공급위치(동·번지)가 맞으면 자동으로 「확인 완료」"""
        hub = row(7, name='중동 공동주택 (자동·건축HUB)', builder='미확인', note=self.HUB_NOTE)
        v = site_sync.applyhome_verify([item()], [hub], {}, '2026-12-14')
        self.assertEqual(list(v), ['A7'])
        self.assertTrue(v['A7'].startswith('청약홈 2026-12-14 · 해운대 테스트'))
        self.assertIn('중동 500번지', v['A7'])

    def test_verify_needs_same_address(self):
        hub = row(7, name='중동 공동주택 (자동·건축HUB)', note=self.HUB_NOTE)
        self.assertEqual(site_sync.applyhome_verify([item(addr='부산광역시 해운대구 중동 501번지 일원')], [hub], {}, '2026-12-14'), {})
        self.assertEqual(site_sync.applyhome_verify([item(area='울산')], [hub], {}, '2026-12-14'), {})

    def test_verify_skips_done_and_manual_rows(self):
        hub = row(7, name='중동 공동주택 (자동·건축HUB)', note=self.HUB_NOTE)
        self.assertEqual(site_sync.applyhome_verify([item()], [hub], {'A7': '호갱노노 2026-12-01'}, '2026-12-14'), {})
        manual = row(8, note='해운대구 중동 500번지 일원')
        self.assertEqual(site_sync.applyhome_verify([item()], [manual], {}, '2026-12-14'), {})
        self.assertEqual(site_sync.applyhome_verify([item(note='제외')], [hub], {}, '2026-12-14'), {})

    def test_block_address_matches_existing_row(self):
        """2026-12-21 미리보기에서 발견: 공급위치가 블록뿐인 공고(「…S-4BL」)가 같은 블록의 기존 현장과 짝을 못 지어 중복 추가될 뻔함"""
        hub = row(260, name='사천선인 공공주택지구 S-4BL 공동주택 신축공사 (자동·건축HUB)', builder='미확인', sgg='사천시',
                  note='[자동 추가 2026-12-14 · 건축HUB 주택인허가] 대지위치 경상남도 사천시 사천읍 선인리 블록, 사업승인 2026-09-09')
        hub[2] = '경남'
        it = item(area='경남', name='사천선인지구 S4블록', addr='경상남도 사천시 사천선인 공공주택지구 S-4BL', builder='')
        new, _ = site_sync.applyhome_plan([it], [hub], '2026-12-21')
        self.assertEqual(new, [])
        self.assertEqual(list(site_sync.applyhome_verify([it], [hub], {}, '2026-12-21')), ['A260'])

    def test_block_number_must_match(self):
        hub = row(246, name='B-10BL 공동주택 및 부대복리시설 (자동·건축HUB)', sgg='예천군', note='[자동 추가 2026-12-14 · 건축HUB 주택인허가] 대지위치 경상북도 예천군 호명읍 블록')
        hub[2] = '경북'
        other = item(area='경북', name='도청 신도시 B-1BL', addr='경상북도 예천군 호명읍 경북도청신도시 B-1BL')
        new, _ = site_sync.applyhome_plan([other], [hub], '2026-12-21')
        self.assertEqual(len(new), 1)
        same = item(area='경북', name='경북도청 푸르지오 퍼스티온', addr='경상북도 예천군 호명읍 경북도청신도시 2단계 B-10BL')
        new, _ = site_sync.applyhome_plan([same], [hub], '2026-12-21')
        self.assertEqual(new, [])

    def test_compare_matches_name_in_parentheses(self):
        """2026-12-21 미리보기에서 발견: 「초량3구역 재개발 (호반써밋 초량)」처럼 괄호 안 분양명이 있는 현장을 못 찾아 중복 추가될 뻔함"""
        import applyhome_check as ah
        n = dict(pbno='1', hmno='1', name='호반써밋 초량', area='부산', kind='', builder='호반건설', notice='2026-11-13',
                 addr='부산광역시 동구 초량3동 659번지 일원', units=236, movein='2029.08', union=False)
        r = row(21, name='초량3구역 재개발 (호반써밋 초량)', note='초량동 659 일원', sgg='동구')
        self.assertEqual(ah.compare([n], [r], {})[0]['site_no'], 21)

    def test_apply_fills(self):
        html = page(raw_line(3, '중동 공동주택 (자동·건축HUB)', '부산', '해운대구', 300, 40000, '비고', builder='미확인'))
        out = site_sync.apply_fills(html, [(3, 1, '해운대 테스트 (자동·건축HUB)'), (3, 4, '가나건설')])
        m = rows_of(out)[3]
        self.assertEqual((m.group(3), m.group(6)), ('해운대 테스트 (자동·건축HUB)', '가나건설'))


class Steps(unittest.TestCase):
    """hub_step·applyhome_step — 임시 폴더의 가짜 페이지·zip으로 실행"""

    def setUp(self):
        import tempfile, zipfile
        self.tmp = Path(tempfile.mkdtemp())
        self.page = self.tmp / 'index.html'
        self.page.write_text(page(raw_line(1, '해운대 테스트', '부산', '해운대구', 300, 40000, '해운대구 우동 100번지 일원')),
                             encoding='utf-8')
        self.keys = self.tmp / 'keys.json'
        self.result = self.tmp / 'site_sync.json'
        self.zip = self.tmp / 'h.zip'
        recs = [hrec('부산광역시 해운대구 우동 100번지', '우동 공동주택', '26350', 300, 40000, '20230101', '20260301', '', '20290101', '20260401'),
                hrec('부산광역시 해운대구 중동 777번지', '중동 공동주택', '26350', 450, 60000, '20240101', '20260601', '20260610', '20300101', '20260401')]
        with zipfile.ZipFile(self.zip, 'w') as z:
            z.writestr('h.txt', '\n'.join('|'.join(f) for f in recs) + '\n')
        self.review = self.tmp / 'review.json'
        self.saved = (site_sync.PAGE, site_sync.KEYS, site_sync.RESULT, site_sync.REVIEW)
        site_sync.PAGE, site_sync.KEYS, site_sync.RESULT, site_sync.REVIEW = self.page, self.keys, self.result, self.review

    def tearDown(self):
        site_sync.PAGE, site_sync.KEYS, site_sync.RESULT, site_sync.REVIEW = self.saved

    def test_dry_run_writes_nothing(self):
        before = self.page.read_text(encoding='utf-8')
        res = site_sync.hub_step(self.zip, dry=True, today='2026-12-14')
        self.assertEqual([r[1] for r in res['added']], ['중동 공동주택 (자동·건축HUB)'])
        self.assertEqual(self.page.read_text(encoding='utf-8'), before)
        self.assertFalse(self.keys.exists())
        self.assertFalse(self.result.exists())

    def test_hub_step_writes(self):
        res = site_sync.hub_step(self.zip, today='2026-12-14', seumter=({('부산', '해운대구', '2026-06'): 80000.0}, ['2026-06']))
        rows = rows_of(self.page.read_text(encoding='utf-8'))
        self.assertEqual(sorted(rows), [1, 2])
        self.assertEqual(rows[2].group(3), '중동 공동주택 (자동·건축HUB)')
        self.assertEqual(json.loads(self.keys.read_text(encoding='utf-8'))['2']['addr'], '중동 777번지')
        saved = json.loads(self.result.read_text(encoding='utf-8'))['hub']
        self.assertEqual(saved['run'], '2026-12-14')
        self.assertEqual(saved['added'][0]['no'], 2)
        self.assertEqual(res['gaps'][0]['gap'], 20000)         # 세움터 80,000 − 새 현장 60,000

    def test_hub_step_old_start_is_reference(self):
        res = site_sync.hub_step(self.zip, today='2028-12-14')
        self.assertEqual(res['added'], [])
        self.assertEqual(res['reference'][0]['addr'], '부산광역시 해운대구 중동 777번지')
        self.assertEqual(sorted(rows_of(self.page.read_text(encoding='utf-8'))), [1])
        self.assertIn('참고', site_sync.report_md(res, '건축HUB'))

    def test_hub_step_maybe_not_added(self):
        self.page.write_text(page(raw_line(1, '해운대 테스트', '부산', '해운대구', 300, 40000, '해운대구 우동 100번지 일원'),
                                  raw_line(2, '중동 재개발', '부산', '해운대구', 900, None, '')), encoding='utf-8')
        res = site_sync.hub_step(self.zip, today='2026-12-14')
        self.assertEqual(res['added'], [])
        self.assertEqual(res['maybe'][0]['similar_no'], 2)
        self.assertEqual(sorted(rows_of(self.page.read_text(encoding='utf-8'))), [1, 2])
        self.assertIn('같은 현장인지 확인', site_sync.report_md(res, '건축HUB'))

    def test_too_many_writes_nothing(self):
        before = self.page.read_text(encoding='utf-8')
        with self.assertRaises(site_sync.TooMany):
            site_sync.hub_step(self.zip, limit=0, today='2026-12-14')
        self.assertEqual(self.page.read_text(encoding='utf-8'), before)

    def test_applyhome_step(self):
        import applyhome_check as ah
        saved = (ah.fetch, ah.SITE)
        ah.fetch = lambda: ([dict(pbno='1', hmno='1', name='센텀 테스트', area='부산', kind='', builder='가나건설', notice='2026-11-20',
                                  addr='부산광역시 해운대구 재송동 10번지', units=200, movein='2029.01', union=False)], '202112', '202612')
        ah.SITE = self.page
        try:
            res = site_sync.applyhome_step(today='2026-12-14', min_rows=1)
        finally:
            ah.fetch, ah.SITE = saved
        rows = rows_of(self.page.read_text(encoding='utf-8'))
        self.assertEqual(rows[2].group(3), '센텀 테스트 (자동·청약홈)')
        self.assertEqual(len(res['added']), 1)
        self.assertEqual(json.loads(self.result.read_text(encoding='utf-8'))['applyhome']['added'][0]['no'], 2)

    def run_applyhome(self, notices, dry=False):
        import applyhome_check as ah
        saved = (ah.fetch, ah.SITE)
        ah.fetch = lambda: (notices, '202112', '202612')
        ah.SITE = self.page
        try:
            return site_sync.applyhome_step(dry=dry, today='2026-12-14', min_rows=1)
        finally:
            ah.fetch, ah.SITE = saved

    def notice(self, **kw):
        n = dict(pbno='1', hmno='1', name='센텀 테스트', area='부산', kind='', builder='가나건설', notice='2026-11-20',
                 addr='부산광역시 해운대구 재송동 10번지', units=200, movein='2029.01', union=False)
        n.update(kw)
        return n

    def test_applyhome_step_verifies_hub_row(self):
        self.page.write_text(page(raw_line(1, '해운대 테스트', '부산', '해운대구', 300, 40000, '해운대구 우동 100번지 일원'),
                                  raw_line(2, '중동 공동주택 (자동·건축HUB)', '부산', '해운대구', 450, None,
                                           Applyhome.HUB_NOTE, builder='미확인')), encoding='utf-8')
        self.review.write_text(json.dumps({'dup': {}, 'ack': {}, 'verify': {'A9': '호갱노노 2026-12-01'}}), encoding='utf-8')
        res = self.run_applyhome([self.notice(name='해운대 센텀뷰', addr='부산광역시 해운대구 중동 500번지 일원')])
        vf = json.loads(self.review.read_text(encoding='utf-8'))['verify']
        self.assertEqual(sorted(vf), ['A2', 'A9'])
        self.assertTrue(vf['A2'].startswith('청약홈 2026-12-14 · 해운대 센텀뷰'))
        self.assertEqual([v['no'] for v in res['verified']], [2])
        self.assertEqual(rows_of(self.page.read_text(encoding='utf-8'))[2].group(6), '가나건설')   # 시공사 「미확인」도 채움
        self.assertIn('청약홈 공고로 확인', site_sync.report_md(res, '청약홈'))

    def test_applyhome_step_verifies_new_row(self):
        """청약홈 공고로 새로 넣은 현장은 그 공고가 근거이므로 바로 확인 완료"""
        res = self.run_applyhome([self.notice()])
        vf = json.loads(self.review.read_text(encoding='utf-8'))['verify']
        self.assertEqual(list(vf), ['A2'])
        self.assertIn('센텀 테스트', vf['A2'])
        self.assertEqual([v['no'] for v in res['verified']], [2])

    def test_applyhome_dry_run_keeps_review(self):
        self.page.write_text(page(raw_line(1, '해운대 테스트', '부산', '해운대구', 300, 40000, '해운대구 우동 100번지 일원'),
                                  raw_line(2, '중동 공동주택 (자동·건축HUB)', '부산', '해운대구', 450, None, Applyhome.HUB_NOTE)),
                             encoding='utf-8')
        res = self.run_applyhome([self.notice(addr='부산광역시 해운대구 중동 500번지')], dry=True)
        self.assertFalse(self.review.exists())
        self.assertEqual([v['no'] for v in res['verified']], [2])

    def test_report_md(self):
        md = site_sync.report_md({'run': '2026-12-14', 'added': [{'no': 2, 'name': 'X (자동·건축HUB)', 'province': '부산', 'city': '해운대구',
                                                                 'units': 450, 'start': '2026.06'}],
                                  'fills': [], 'gaps': [{'province': '부산', 'city': '해운대구', 'month': '2026-06', 'seumter': 80000,
                                                         'listed': 60000, 'gap': 20000}]}, '건축HUB')
        self.assertIn('No.2', md)
        self.assertIn('20,000', md)
        self.assertIn('호갱노노', md)
        self.assertNotIn('네이버', md)          # 2026-12-21 사용자 결정: 네이버부동산은 접근 불가 → 검증 출처에서 삭제


if __name__ == '__main__':
    unittest.main()
