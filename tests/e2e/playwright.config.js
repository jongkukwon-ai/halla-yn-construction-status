// 브라우저 테스트 설정 — 이 PC에 설치된 Edge로 실행(브라우저 추가 설치 없음)
//   npx playwright test -c tests/e2e      (@playwright/test 필요: 저장소에는 넣지 않음)
const { defineConfig } = require('@playwright/test');
module.exports = defineConfig({
  testDir: __dirname,
  timeout: 30000,
  reporter: [['list']],
  use: { baseURL: 'http://127.0.0.1:8765', channel: process.env.PW_CHANNEL || 'msedge', headless: true, acceptDownloads: true },
  webServer: { command: 'node serve.js', cwd: __dirname, url: 'http://127.0.0.1:8765/construction/index.html', reuseExistingServer: true, timeout: 15000 },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1366, height: 900 } } },
    { name: 'mobile', use: { viewport: { width: 375, height: 812 }, isMobile: true, hasTouch: true }, grep: /@mobile/ },
  ],
});
