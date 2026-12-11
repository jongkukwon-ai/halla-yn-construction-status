"""새 리포트를 만들 때가 됐는지 확인.

  python report/tools/check_new.py
  → 'NEW <호수> <통계월>'  (예: NEW 2027-01 2026-11) — construction/trend.html 통계에 새 달이 들어와
     아직 그 달 기준 리포트가 없을 때
  → 'NONE <최근 통계월> <최근 리포트 기준월>' — 만들 것 없음

호수 = 통계월 + 2개월 (예: 10월 통계는 12월호). 통계(trend.html DATA)는 GitHub 「착공·인허가 통계 갱신」
작업(trend.yml)이 매일 09:30 새 달을 확인해 넣는다.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def latest_stats_month():
    h = (ROOT / 'construction' / 'trend.html').read_text(encoding='utf-8')
    m = re.search(r'const DATA\s*=\s*', h)
    months = json.JSONDecoder().raw_decode(h[m.end():])[0]['months']
    return months[-1]


def latest_report_basis():
    bases = [json.loads(p.read_text(encoding='utf-8')).get('basis', '')
             for p in (ROOT / 'report' / 'issues').glob('*/meta.json')]
    return max(bases) if bases else ''


def add_months(month, k):
    y, m = map(int, month.split('-'))
    m += k
    y, m = y + (m - 1) // 12, (m - 1) % 12 + 1
    return f'{y}-{m:02d}'


def main():
    stats, basis = latest_stats_month(), latest_report_basis()
    if stats > basis:
        print('NEW', add_months(stats, 2), stats)
    else:
        print('NONE', stats, basis)


if __name__ == '__main__':
    main()
