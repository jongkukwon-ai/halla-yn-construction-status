// 브라우저 테스트용 가상 데이터 — 실제 현장 데이터가 아님. 화면 파일의 RAW·RAW_SOC·START_SRC·QUALITY 자리에 끼워 넣어 시험한다.
const RAW = [
  [1, '테스트 해운대 1단지', '부산', '해운대구', '가나건설', '2025.03', '2028.06', 500, 60000, '아파트', '공사중', '분양완료(2025.01)', '테스트 비고 1', false],
  [2, '테스트 해운대 2단지', '부산', '해운대구', '가나건설', '2025.03', '2028.06', 500, 60000, '아파트', '공사중', '분양완료(2025.01)', '테스트 비고 2', false],
  [3, '테스트 울산 센트럴', '울산', '남구', '다라건설', '2027.02(예정)', '2029.12', 300, 40000, '주상복합', '착공임박', '분양예정', '테스트 비고 3', true],
  [4, '테스트 대구 파크', '대구', '수성구', '마바건설', '미확인', '미확인', 800, null, '아파트', '인허가진행', '미확인', '테스트 비고 4', false],
  [5, '테스트 창원 리버', '경남', '창원 의창구', '가나건설', '2024.05', '2026.10', 1200, 150000, '아파트', '공사중', '분양완료(2024.03)', '테스트 비고 5', false],
  [6, '<b>테스트</b> 포항 오션', '경북', '포항 북구', '사아건설', '2026.01', '2029.01', 400, 50000, '아파트', '공사중', '분양완료(2025.12)', '<img src=x onerror="window.__xss=1">', false],
];
const RAW_SOC = [
  [1, '테스트 교량', '교량', '부산', '강서구', '부산시', '가나건설', '2025.04', '2030.06', 2.9, 'km', '교량 2.9km', 1000, '공사중', '테스트 SOC', false],
];
const START_SRC = { 기준: { 갱신: '2026-11-20', 주택인허가: '2026-10', 건축인허가: '2026-10', 세움터: '2026-10' }, r: {
  1: ['HUB', '건축HUB 주택인허가 실제착공일 2025-03-02 · 연면적 60,000㎡'],
  3: ['HUB', '건축HUB 주택인허가 착공(예정)일 2027-02-15 · 연면적 40,000㎡'],
  5: ['HUB', '건축HUB 주택인허가 착공(예정)일 2024-05-01 · 연면적 150,000㎡'],
} };
const iss = (code, level, field, msg, ack = '') => [code, level, field, msg, ack];
const QUALITY = {
  generated: '2026-11-30 11:10', asof: '2026-11-30',
  summary: { total: 7, apt: 6, soc: 1, verified: 3, need: 3, failed: 1, dup: 2, conflict: 0, collect_fail: 1, collect_fail_all: 2, stale: 0 },
  rules: { H1_dup_suspect: ['warn', '중복 의심 현장'], B2_done_before_start: ['error', '준공이 착공보다 빠르거나 같음'], B5_done_passed: ['warn', '준공(예정)월이 지났는데 공사중 — 사용승인 확인 필요'] },
  sites: {
    A1: { id: 'YN-APT-0001', st: '확인 필요', last: '2026-11-01', iss: [iss('H1_dup_suspect', 'warn', 'name', '중복 의심 현장 — No.2')] },
    A2: { id: 'YN-APT-0002', st: '확인 필요', last: '2026-11-01', iss: [iss('H1_dup_suspect', 'warn', 'name', '중복 의심 현장 — No.1')] },
    A3: { id: 'YN-APT-0003', st: '검증 완료', last: '2026-11-01', iss: [] },
    A4: { id: 'YN-APT-0004', st: '검증 실패', last: '2026-11-01', iss: [iss('B2_done_before_start', 'error', 'done', '준공이 착공보다 빠르거나 같음')] },
    A5: { id: 'YN-APT-0005', st: '확인 필요', last: '2026-11-01', iss: [iss('B5_done_passed', 'warn', 'done', '준공(예정)월이 지났는데 공사중 — 사용승인 확인 필요')] },
    A6: { id: 'YN-APT-0006', st: '검증 완료', last: '2026-11-01', iss: [] },
    S1: { id: 'YN-SOC-0001', st: '검증 완료', last: '2026-11-01', iss: [] },
  },
  dups: [{ pair: '1-2', a: 1, b: 2, score: 67, why: ['이름 유사도 0.93', '단지·블록 번호 다름(1 / 2)'], class: '중복 의심' }],
  names: [['A1', '테스트 해운대 1단지', '부산', '해운대구'], ['A2', '테스트 해운대 2단지', '부산', '해운대구'], ['A3', '테스트 울산 센트럴', '울산', '남구'],
          ['A4', '테스트 대구 파크', '대구', '수성구'], ['A5', '테스트 창원 리버', '경남', '창원 의창구'], ['A6', '<b>테스트</b> 포항 오션', '경북', '포항 북구'], ['S1', '테스트 교량', '부산', '강서구']],
  collect: [{ workflow: 'startdates.yml', at: '2026-11-30 10:32Z', url: 'https://example.invalid/run/1', retried_ok: false },
            { workflow: 'weather.yml', at: '2026-11-29 05:23Z', url: 'https://example.invalid/run/2', retried_ok: true }],
  refresh_days: { 착공임박: 45, 공사중: 180 }, start_src: {},
};
const NEWS = `const NEWS_UPDATED = "2026-11-30";
const NEWS_CONSTRUCTION = [ { title:"<img src=x onerror=\\"window.__xss=1\\">테스트 기사", source:"<b>테스트</b>", date:"2026-11-30", url:"javascript:window.__xss=1" } ];
const NEWS_CEMENT = [];
const NEWS_OTHER = [];`;

function block(name, rows) {
  return `const ${name} = [\n` + rows.map(r => '  ' + JSON.stringify(r)).join(',\n') + '\n];';
}
// 실제 화면 HTML에서 데이터 부분만 가상 데이터로 바꿈
function inject(html) {
  const swap = (src, name, rows) => {
    const s = src.indexOf(`const ${name} = [`);
    const e = src.indexOf('\n];', s) + 3;
    if (s < 0 || e < 3) throw new Error(`${name} 자리를 찾지 못함`);
    return src.slice(0, s) + block(name, rows) + src.slice(e);
  };
  let out = swap(swap(html, 'RAW', RAW), 'RAW_SOC', RAW_SOC);
  out = out.replace(/const START_SRC = \{.*?\};/, () => 'const START_SRC = ' + JSON.stringify(START_SRC) + ';');
  return out;
}
module.exports = { RAW, RAW_SOC, START_SRC, QUALITY, NEWS, inject, qualityJs: 'const QUALITY = ' + JSON.stringify(QUALITY) + ';' };
