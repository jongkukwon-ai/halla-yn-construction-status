// 착공현황·데이터 품질 관리·뉴스 화면 브라우저 테스트(가상 데이터 사용)
const { test, expect } = require('@playwright/test');
const fs = require('fs'), path = require('path');
const F = require('./fixtures');
const ROOT = path.resolve(__dirname, '..', '..');

async function setup(page, { quality = true, excel = true } = {}) {
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.route('**/construction/index.html', r => r.fulfill({ contentType: 'text/html; charset=utf-8',
    body: F.inject(fs.readFileSync(path.join(ROOT, 'construction/index.html'), 'utf8')) }));
  await page.route('**/data/quality.js', r => quality ? r.fulfill({ contentType: 'text/javascript', body: F.qualityJs }) : r.fulfill({ status: 404, body: '' }));
  if (!excel) await page.route('**/exceljs*/**', r => r.abort());
  await page.route('**/auth/**', r => r.fulfill({ contentType: 'text/javascript', body: '' }));
  return errors;
}
const rows = page => page.locator('#tbody tr');
async function pickRegion(page, ...names) {
  await page.locator('#f-region .ddBtn').click();
  for (const n of names) await page.locator('#f-region .ddItem', { hasText: n }).locator('input').check();
  await page.keyboard.press('Escape');
}

test.describe('착공현황', () => {
  test('전체 목록과 검증 상태 표시', async ({ page }) => {
    const errors = await setup(page);
    await page.goto('/construction/index.html');
    await expect(rows(page)).toHaveCount(6);
    await expect(page.locator('#kpi-total')).toHaveText('6');
    await expect(page.locator('#tbody .vq.ok')).toHaveCount(2);
    await expect(page.locator('#tbody .vq.fail')).toHaveCount(1);
    await expect(page.locator('#tbody .vq.need')).toHaveCount(3);
    await expect(page.locator('#header-meta')).toContainText('기준일 2026.11.30');      // 품질 결과 기준일 자동 표시
    expect(errors).toEqual([]);
  });

  test('착공 근거 구분: 실착공 / 예정 / 예정·경과 / 미확인', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    const tag = n => rows(page).filter({ hasText: n }).locator('.src-tag');
    await expect(tag('해운대 1단지')).toHaveText('실착공');
    await expect(tag('울산 센트럴')).toHaveText('예정');
    await expect(tag('창원 리버')).toHaveText('예정·경과');
    await expect(tag('대구 파크')).toHaveText('미확인');
    await expect(tag('해운대 2단지')).toHaveText('수동');
    await expect(rows(page).filter({ hasText: '창원 리버' }).locator('.st-flag')).toContainText('준공예정 경과');
  });

  test('지역별 검색(복수 선택)', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await pickRegion(page, '부산');
    await expect(rows(page)).toHaveCount(2);
    await pickRegion(page, '울산');
    await expect(rows(page)).toHaveCount(3);
  });

  test('건설사별 검색', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await page.selectOption('#f-builder', '가나건설');
    await expect(rows(page)).toHaveCount(3);
  });

  test('현장명 검색', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await page.fill('#f-search', '센트럴');
    await expect(rows(page)).toHaveCount(1);
    await expect(rows(page).first()).toContainText('테스트 울산 센트럴');
  });

  test('필터 조합(지역 + 상태 + 세대수)', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await pickRegion(page, '부산', '경남');
    await page.selectOption('#f-status', '공사중');
    await expect(rows(page)).toHaveCount(3);
    await page.selectOption('#f-units', '1000');
    await expect(rows(page)).toHaveCount(1);
    await expect(rows(page).first()).toContainText('창원 리버');
  });

  test('빈 검색 결과', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await page.fill('#f-search', '없는현장이름zzz');
    await expect(page.locator('.empty-state')).toContainText('조건에 맞는 현장이 없습니다');
    await expect(page.locator('#result-num')).toHaveText('0');
  });

  test('중복 의심·검증 상태 필터', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await page.selectOption('#f-verify', 'dup');
    await expect(rows(page)).toHaveCount(2);
    await page.selectOption('#f-verify', '검증 실패');
    await expect(rows(page)).toHaveCount(1);
    await expect(rows(page).first()).toContainText('대구 파크');
    await page.selectOption('#f-verify', 'passed');
    await expect(rows(page)).toHaveCount(1);
  });

  test('상세 보기에 검증 결과·현장 ID', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await rows(page).filter({ hasText: '대구 파크' }).click();
    await expect(page.locator('#d-body')).toContainText('YN-APT-0004');
    await expect(page.locator('#d-body')).toContainText('준공이 착공보다 빠르거나 같음');
  });

  test('입력값의 HTML·스크립트는 실행되지 않음', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    await expect(rows(page).filter({ hasText: '<b>테스트</b> 포항 오션' })).toHaveCount(1);   // 태그가 글자로 보임
    expect(await page.evaluate(() => window.__xss)).toBeUndefined();
  });

  test('엑셀 다운로드', async ({ page }) => {
    await setup(page);
    await page.goto('/construction/index.html');
    const [dl] = await Promise.all([page.waitForEvent('download'), page.click('text=EXCEL 다운로드')]);
    expect(dl.suggestedFilename()).toMatch(/^영남권착공현황_\d{4}-\d{2}-\d{2}\.xlsx$/);
    const buf = fs.readFileSync(await dl.path());
    expect(buf.slice(0, 2).toString()).toBe('PK');
    const names = buf.toString('latin1');
    expect(names).toContain('xl/worksheets/sheet1.xml');
  });

  test('새로고침 후 초기 상태', async ({ page }) => {
    const errors = await setup(page);
    await page.goto('/construction/index.html');
    await page.fill('#f-search', '센트럴');
    await expect(rows(page)).toHaveCount(1);
    await page.reload();
    await expect(rows(page)).toHaveCount(6);
    await expect(page.locator('#f-search')).toHaveValue('');
    expect(errors).toEqual([]);
  });

  test('품질 결과 파일을 못 받아도 화면은 동작', async ({ page }) => {
    const errors = await setup(page, { quality: false });
    await page.goto('/construction/index.html');
    await expect(rows(page)).toHaveCount(6);
    await expect(page.locator('#tbody .vq')).toHaveCount(0);
    await expect(page.locator('#f-verify')).toBeHidden();
    expect(errors).toEqual([]);
  });

  test('엑셀 라이브러리(CDN)를 못 받으면 안내', async ({ page }) => {
    await setup(page, { excel: false });
    await page.goto('/construction/index.html');
    const msg = new Promise(res => page.once('dialog', d => { res(d.message()); d.dismiss(); }));
    await page.click('text=EXCEL 다운로드');
    expect(await msg).toContain('엑셀 라이브러리를 불러오지 못했습니다');
  });

  test('모바일 화면 @mobile', async ({ page }) => {
    const errors = await setup(page);
    await page.goto('/construction/index.html');
    await expect(rows(page)).toHaveCount(6);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(1);                                   // 화면 전체가 옆으로 밀리지 않음(표는 자체 가로 스크롤)
    await page.fill('#f-search', '창원');
    await expect(rows(page)).toHaveCount(1);
    expect(errors).toEqual([]);
  });
});

test.describe('데이터 품질 관리', () => {
  test('요약 카드·문제 현장·중복·수집 실패', async ({ page }) => {
    const errors = await setup(page);
    await page.goto('/construction/quality.html');
    await expect(page.locator('.kpi')).toHaveCount(8);
    await expect(page.locator('.kpi[data-k="fail"] .v')).toHaveText('1');
    await expect(page.locator('#rows tr.row')).toHaveCount(4);                 // 확인 필요 3 + 실패 1
    await page.click('.kpi[data-k="fail"]');
    await expect(page.locator('#rows tr.row')).toHaveCount(1);
    await page.locator('#rows tr.row').first().click();
    await expect(page.locator('#dlg')).toBeVisible();
    await expect(page.locator('#dlg-b')).toContainText('준공이 착공보다 빠르거나 같음');
    await page.click('#dlg .btn:has-text("닫기")');
    await expect(page.locator('#dups tr')).toHaveCount(1);
    await expect(page.locator('#fails')).toContainText('미복구');
    await expect(page.locator('#fails')).toContainText('복구됨');
    expect(await page.evaluate(() => window.__xss)).toBeUndefined();
    expect(errors).toEqual([]);
  });

  test('품질 결과가 없으면 안내 @mobile', async ({ page }) => {
    await setup(page, { quality: false });
    await page.goto('/construction/quality.html');
    await expect(page.locator('main')).toContainText('품질 결과(data/quality.js)를 불러오지 못했습니다');
  });
});

test.describe('업종 뉴스', () => {
  test('외부 기사 제목·주소의 스크립트는 실행되지 않음', async ({ page }) => {
    await page.route(/news-data\.js/, r => r.fulfill({ contentType: 'text/javascript', body: F.NEWS }));
    await page.route('**/auth/**', r => r.fulfill({ contentType: 'text/javascript', body: '' }));
    await page.clock.setFixedTime(new Date('2026-11-30T12:00:00+09:00'));
    await page.goto('/news/index.html');
    const a = page.locator('#list-construction a, .news-item a').first();
    await expect(a).toContainText('테스트 기사');
    expect(await a.getAttribute('href')).toBe('#');
    expect(await page.evaluate(() => window.__xss)).toBeUndefined();
  });
});
