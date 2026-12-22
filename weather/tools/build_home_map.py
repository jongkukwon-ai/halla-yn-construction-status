"""첫 화면 영남 날씨 지도(assets/yn-map.js) 만들기 — 한 번만 돌리면 됨(경계가 바뀔 때만 다시)

원자료: 통계청 SGIS 시도 경계(2018, 공공누리 제1유형) — GitHub southkorea/southkorea-maps
        kostat/2018/json/skorea-provinces-2018-topo-simple.json (약 220KB, 임시 폴더에 받아서 사용, 저장소엔 넣지 않음)
  python weather/tools/build_home_map.py <받은 topo-simple.json 경로>
울릉도·독도는 지도가 너무 넓어져서 뺌. 2023-07 군위군 대구 편입은 2018 원자료라 반영 안 됨(날씨 지도 용도엔 지장 없음).
"""
import json, math, sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / 'assets' / 'yn-map.js'
SIDO = {'부산광역시': '부산', '대구광역시': '대구', '울산광역시': '울산', '경상북도': '경북', '경상남도': '경남'}
LON0, LON1, LAT0, LAT1 = 127.35, 130.05, 37.62, 34.30      # 그릴 범위(바다 쪽에 날씨 카드 자리를 남김)
W = 1000
C = math.cos(math.radians(36))                               # 위도 36도 기준 가로 비율(등장방형 근사)
K = W / ((LON1 - LON0) * C)
H = round((LAT0 - LAT1) * K)


def xy(lon, lat):
    return round((lon - LON0) * C * K, 1), round((LAT0 - lat) * K, 1)


def main(src):
    t = json.load(open(src, encoding='utf-8'))
    sx, sy = t['transform']['scale']
    tx, ty = t['transform']['translate']
    arcs = []
    for a in t['arcs']:
        x = y = 0
        pts = []
        for dx, dy in a:
            x += dx; y += dy
            pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)

    def ring(idx):
        pts = []
        for i in idx:
            seg = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += seg if not pts else seg[1:]
        return pts

    out = []
    for g in list(t['objects'].values())[0]['geometries']:
        name = SIDO.get(g['properties']['name'])
        if not name:
            continue
        polys = g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]
        d = []
        for poly in polys:
            outer = ring(poly[0])
            if min(p[0] for p in outer) > 130.5:            # 울릉도·독도
                continue
            for r in poly:
                pts = [xy(*p) for p in ring(r)]
                area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))) / 2
                if area < 40:                                # 아주 작은 섬은 생략
                    continue
                simp = [pts[0]]
                for p in pts[1:]:
                    if abs(p[0] - simp[-1][0]) + abs(p[1] - simp[-1][1]) >= 3.5:
                        simp.append(p)
                d.append('M' + 'L'.join(f'{x:.0f},{y:.0f}' for x, y in simp) + 'Z')
        out.append({'name': name, 'd': ''.join(d)})
    body = {'w': W, 'h': H, 'lon0': LON0, 'lat0': LAT0, 'k': round(K, 4), 'c': round(C, 6),
            'source': '통계청 SGIS 시도 경계(2018, 공공누리 제1유형)', 'paths': out}
    OUT.write_text('// 첫 화면 영남 날씨 지도 — weather/tools/build_home_map.py가 만듦(손으로 고치지 말 것)\n'
                   'const YN_MAP = ' + json.dumps(body, ensure_ascii=False, separators=(',', ':')) + ';\n',
                   encoding='utf-8', newline='\n')
    print(f'{OUT} {OUT.stat().st_size // 1024}KB, {W}x{H}')


if __name__ == '__main__':
    main(sys.argv[1])
