# 지사 정보 조회 시스템 — 운영 안내 (Claude Code용)

이 폴더는 한라시멘트 지사 정보 조회 시스템입니다. 작업 전에 `README.md`와 `branch.json`(지사명·권역 시도·영업소)을 먼저 읽으세요.

## 말하는 방식
- 모든 설명은 **한글로**, 컴퓨터 초보 눈높이로 단계별로 합니다.

## 구조 요약
- `construction/index.html` — 착공현황. 아파트 `const RAW = [...]`, SOC `const RAW_SOC = [...]`, 착공 근거 `const START_SRC`. 데이터 형식은 README 5장에 있습니다.
- `construction/trend.html` — 착공·인허가 통계. 데이터 줄은 `construction/tools/auto_update.py`가 씁니다. 손으로 고치지 않습니다.
- `quality/`, `data/` — 품질 점검. `data/`는 자동 생성되고, 사람이 고치는 파일은 `data/review.json`(확인 기록)뿐입니다.
- `weather/`, `weather-data.js` — 날씨(자동). `news-data.js` — 뉴스(자동).
- `.github/workflows/` — 자동 갱신: 뉴스, 통계, 누락 점검, 착공 월, 품질 점검, 날씨.

## 자주 하는 일
- **착공현황 점검·보완**: README 6장의 요청문 기준. 청약홈으로 들어온 단지의 착공 시점, 총세대수(재개발·조합은 조합원분 포함), 분양 결과를 공식 자료와 보도로 확인합니다. 분양 없이 짓는 100세대 이상 아파트를 추가하고, 입주가 시작된 단지는 뺍니다.
- **누락 점검 이슈 처리**: GitHub 이슈 「[주간 점검] …」에 뜬 단지를 확인해 RAW에 추가합니다. 이미 다른 이름으로 있으면 `construction/tools/applyhome_alias.json`에 적습니다.
- **품질 관리 「확인 필요」 처리**: 값이 틀렸으면 RAW를 근거와 함께 고칩니다. 맞는 값이면 `data/review.json`의 `ack`에 기록합니다.
- **건축HUB 자동 짝이 틀린 현장**: `construction/tools/start_keys.json`에서 그 No의 `"hub"`를 `false`로 바꿉니다.
- 고친 뒤에는 `python -m unittest discover -s quality/tests -t .`과 `python -m quality.build --no-github`로 확인합니다.

## 꼭 지킬 것
- **확인된 사실만** 넣습니다. 모르면 「미확인」으로 두고, 추정은 「(추정)」으로 표시합니다. 시공사·세대수 같은 핵심 항목은 2개 이상 출처로 교차확인합니다.
- 공식 근거 없이 「공사중」·「준공」으로 바꾸지 않습니다. 근거가 엇갈리면 값은 두고 비고에 「[YYYY-MM-DD 점검] 확인 필요」와 이유를 적습니다.
- 비고에는 사실만 쓰고, 검증 과정이나 메타 문구는 쓰지 않습니다.
- 현장 No는 다시 쓰지 않습니다(지운 No는 결번). 중복은 자동으로 합치지 말고 근거를 보여 준 뒤 사용자 승인을 받아 처리합니다.
- 화면 기능을 지우거나 데이터 구조(RAW 칸 순서 등)를 바꾸기 전에는 사용자에게 먼저 설명하고 승인을 받습니다.
- 바꾼 내용은 `CHANGELOG.md`에 날짜별로 기록합니다.
- 인증키·토큰·비밀번호는 보거나 파일·커밋에 적지 않습니다(GitHub Secrets는 사용자가 직접 넣음). 사용자 계정으로 로그인하지 않습니다.
- 공개 저장소이므로 개인정보를 넣지 않습니다. 내려받은 원자료는 저장소에 올리지 않습니다.
- 자동 갱신 작업이 자주 push하므로, push가 거부되면 `git pull --no-edit origin main` 후 다시 push합니다.
