"""건설 동향 리포트 그림 4종 — construction/trend.html DATA(국토부 통계누리 시도별 계/계)로 그림.

  python report/tools/charts.py YYYY-MM <출력 폴더>
  → fig1.png 지역별 당월 착공·인허가, fig2.png 영남권 합계 60개월 추이(+12개월 평균),
    fig3.png 지역별 월별 추이, fig4.png 1~당월 누계 전년동기 대비 증감률
그리고 stats.json(표·요약에 쓰는 숫자)을 같은 폴더에 쓴다. 크기는 11월호 그림(1320px 폭)과 같다.
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
NAVY, ORANGE = '#1F3864', '#E8833A'
for f in ('C:/Windows/Fonts/malgun.ttf', 'C:/Windows/Fonts/malgunbd.ttf'):
    if Path(f).exists():
        font_manager.fontManager.addfont(f)
plt.rcParams.update({'font.family': 'Malgun Gothic', 'axes.unicode_minus': False, 'font.size': 10})


def load_data():
    h = (ROOT / 'construction' / 'trend.html').read_text(encoding='utf-8')
    m = re.search(r'const DATA\s*=\s*', h)
    return json.JSONDecoder().raw_decode(h[m.end():])[0]


def pct(a, b):
    return (a / b - 1) * 100 if b else None


def stats(D, month):
    M, R, S = D['months'], D['regions'], D['series']
    y, mo = map(int, month.split('-'))
    i, ip, iy = M.index(month), M.index(f'{y if mo > 1 else y - 1}-{mo - 1 if mo > 1 else 12:02d}'), M.index(f'{y - 1}-{mo:02d}')
    val = lambda r, k, j: (S[r][k][j] or 0) / 1e4
    tot = lambda k, j: sum(val(r, k, j) for r in R)
    get = lambda r: (lambda k, j: tot(k, j)) if r == '합계' else (lambda k, j: val(r, k, j))
    cur = [M.index(f'{y}-{m:02d}') for m in range(1, mo + 1)]
    prev = [M.index(f'{y - 1}-{m:02d}') for m in range(1, mo + 1)]
    out = {'month': month, 'prev_month': M[ip], 'yoy_month': M[iy], 'regions': R, 'monthly': {}, 'cum': {},
           'first': M[0], 'last12': [M[i - 11], M[i]]}
    for r in R + ['합계']:
        g = get(r)
        out['monthly'][r] = {k: [g(k, i), g(k, ip), g(k, iy)] for k in ('start_area', 'permit_area')}
        out['cum'][r] = {k: [sum(g(k, j) for j in cur), sum(g(k, j) for j in prev)] for k in ('start_area', 'permit_area')}
    out['12m'] = {k: [sum(tot(k, j) for j in range(i - 11, i + 1)), sum(tot(k, j) for j in range(i - 23, i - 11))]
                  for k in ('start_area', 'permit_area')}
    return out


def style(ax):
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.grid(axis='y', color='#DDDDDD', linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis='y', labelsize=12)


def fig1(st, out):
    R = st['regions']
    fig, ax = plt.subplots(figsize=(13.2, 4.59), dpi=100)
    x = range(len(R))
    a = [st['monthly'][r]['start_area'][0] for r in R]
    b = [st['monthly'][r]['permit_area'][0] for r in R]
    w = 0.36
    ba = ax.bar([i - w / 2 for i in x], a, w, color=NAVY, label='착공')
    bb = ax.bar([i + w / 2 for i in x], b, w, color=ORANGE, label='인허가')
    for bars in (ba, bb):
        for p in bars:
            ax.text(p.get_x() + p.get_width() / 2, p.get_height(), f'{p.get_height():.1f}', ha='center', va='bottom', fontsize=12)
    ax.set_xticks(list(x), R, fontsize=13)
    ax.set_ylabel('만㎡', fontsize=12)
    ax.set_ylim(0, max(a + b) * 1.3)
    style(ax)
    ax.legend(loc='upper right', ncol=2, frameon=False, fontsize=13)
    fig.tight_layout()
    fig.savefig(out / 'fig1.png')
    plt.close(fig)


def fig2(D, out):
    M, R, S = D['months'], D['regions'], D['series']
    tot = {k: [sum((S[r][k][j] or 0) for r in R) / 1e4 for j in range(len(M))] for k in ('start_area', 'permit_area')}
    avg = {k: [None if j < 11 else sum(v[j - 11:j + 1]) / 12 for j in range(len(v))] for k, v in tot.items()}
    fig, ax = plt.subplots(figsize=(13.2, 5.0), dpi=100)
    x = range(len(M))
    ax.plot(x, tot['start_area'], color=NAVY, lw=2.6, label='착공')
    ax.plot(x, tot['permit_area'], color=ORANGE, lw=2.6, label='인허가')
    ax.plot(x, avg['start_area'], color=NAVY, lw=1.4, ls='--', alpha=0.55, label='착공 12개월 평균')
    ax.plot(x, avg['permit_area'], color=ORANGE, lw=1.4, ls='--', alpha=0.55, label='인허가 12개월 평균')
    n = len(M) - 1
    ax.text(n + 0.8, tot['permit_area'][-1], f"{tot['permit_area'][-1]:.0f}", color=ORANGE, va='center', fontsize=13)
    ax.text(n + 0.8, tot['start_area'][-1], f"{tot['start_area'][-1]:.0f}", color=NAVY, va='center', fontsize=13)
    ticks = [j for j, m in enumerate(M) if m[5:] in ('01', '07')] + [n]
    ax.set_xticks(ticks, [M[j][2:4] + '.' + M[j][5:] for j in ticks], fontsize=11)
    ax.set_xlim(-2, n + 3)
    ax.set_ylabel('만㎡', fontsize=12)
    style(ax)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.13), ncol=4, frameon=False, fontsize=13)
    fig.tight_layout()
    fig.savefig(out / 'fig2.png')
    plt.close(fig)


def fig3(D, out):
    M, R, S = D['months'], D['regions'], D['series']
    fig, axes = plt.subplots(2, 3, figsize=(13.2, 6.6), dpi=100)
    x = range(len(M))
    ticks = [j for j, m in enumerate(M) if m[5:] == '01']
    for ax, r in zip(axes.flat, R):
        ax.plot(x, [(v or 0) / 1e4 for v in S[r]['start_area']], color=NAVY, lw=1.4, label='착공')
        ax.plot(x, [(v or 0) / 1e4 for v in S[r]['permit_area']], color=ORANGE, lw=1.4, label='인허가')
        ax.set_title(r, loc='left', fontsize=15, fontweight='bold', color=NAVY)
        ax.set_xticks(ticks, [M[j][2:4] for j in ticks])
        ax.set_ylim(bottom=0)
        style(ax)
    last = axes.flat[len(R)]
    last.axis('off')
    h, l = axes.flat[0].get_legend_handles_labels()
    last.legend(h, l, loc='center', frameon=False, fontsize=15)
    last.text(0.5, 0.18, '단위: 만㎡ / x축: 연도(1월)\n※ 지역별 y축 스케일이 다름', ha='center', color='#888888', fontsize=11,
              transform=last.transAxes)
    for ax in list(axes.flat)[len(R) + 1:]:
        ax.axis('off')
    fig.tight_layout()
    fig.savefig(out / 'fig3.png')
    plt.close(fig)


def fig4(st, out):
    R = st['regions'] + ['합계']
    a = [pct(*st['cum'][r]['start_area']) for r in R]
    b = [pct(*st['cum'][r]['permit_area']) for r in R]
    fig, ax = plt.subplots(figsize=(13.2, 4.8), dpi=100)
    x = range(len(R))
    w = 0.36
    ba = ax.bar([i - w / 2 for i in x], a, w, color=NAVY, label='착공')
    bb = ax.bar([i + w / 2 for i in x], b, w, color=ORANGE, label='인허가')
    for bars in (ba, bb):
        for p in bars:
            v = p.get_height()
            ax.text(p.get_x() + p.get_width() / 2, v, f'{v:+.1f}%', ha='center', va='bottom' if v >= 0 else 'top', fontsize=12)
    ax.axhline(0, color='#444444', lw=1.2)
    ax.set_xticks(list(x), R, fontsize=13)
    ax.set_ylabel('전년동기 대비 증감률(%)', fontsize=12)
    lo, hi = min(a + b), max(a + b)
    ax.set_ylim(min(lo * 1.25, -10), max(hi * 1.35, 10))
    style(ax)
    ax.legend(loc='upper center', ncol=2, frameon=False, fontsize=13)
    fig.tight_layout()
    fig.savefig(out / 'fig4.png')
    plt.close(fig)


def main():
    month, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    D = load_data()
    st = stats(D, month)
    fig1(st, out)
    fig2(D, out)
    fig3(D, out)
    fig4(st, out)
    (out / 'stats.json').write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')
    print('그림 4개·stats.json →', out)


if __name__ == '__main__':
    main()
