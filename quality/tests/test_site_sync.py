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

    def test_yn_codes(self):
        cm = site_sync.yn_codes()
        self.assertEqual(cm['48123'], ('경남', '창원 성산구'))
        self.assertEqual(cm['47111'], ('경북', '포항 남구'))
        self.assertEqual(cm['26350'], ('부산', '해운대구'))
        self.assertNotIn('11110', cm)


if __name__ == '__main__':
    unittest.main()
