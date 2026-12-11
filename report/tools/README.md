# 영남권 건설 동향 리포트 — 월간 발간 절차

통계(construction/trend.html DATA)는 GitHub 「착공·인허가 통계 갱신」(trend.yml)이 매일 09:30 새 달을 확인해 넣는다.
리포트는 Claude Code 예약 작업 **yn-monthly-report**가 평일 오전에 아래 1번으로 확인하고, 새 달이 있으면 2~8번을 진행한다.
사람이 직접 할 때도 같은 순서로 하면 된다. 파이썬은 `python -X utf8`로 실행한다.

## 1. 만들 때가 됐는지 확인
```
git pull
python report/tools/check_new.py
```
- `NONE ...` → 끝. `NEW <호수> <통계월>` → 계속 (예: `NEW 2027-01 2026-11` = 11월 통계로 2027년 1월호).
- 작업 폴더(이하 `<W>`)는 운영체제 임시 폴더 아래에 만든다. **저장소 안에 원자료를 두지 않는다.**

## 2. 통계·그림
```
python report/tools/charts.py <통계월> <W>/fig
```
→ fig1~4.png와 stats.json(지역별 당월·전월·전년동월, 1~당월 누계, 최근 12개월). 숫자는 stats.json 값만 쓴다.

## 3. 시·군·구 증감과 현장
```
python report/tools/district_sites.py <통계월> --workdir <W>/raw --out <W>/district.md
```
- 세움터 그 달 엑셀(약 1MB)과 건축HUB 주택인허가 기본개요(약 7.5MB)를 `<W>/raw`에 내려받는다. 끝나면 지운다.
- 리포트에는 **'확인'(면적 일치) 현장만** 단지명으로 적는다. '후보'는 단지명 없이 용도·면적만 적는다.
- 시공사·단지명(분양명)은 construction/index.html 착공현황 목록(RAW)이나 원문 기사에서 확인된 것만 적는다.
- 감소 지역은 전월·전년 기저효과 등 숫자로 설명할 수 있는 것만 적는다. 근거를 못 찾은 내용(예정 현장 등)은 넣지 않는다.

## 4. 뉴스 (지난 한 달, 영남권 건설·주택·시멘트)
- 3개 소제목 구성: **전국·영남 전반**(국토부 월간 주택통계 — 미분양·인허가·착공, 주산연 분양전망지수) / **지역별 동향**(부산·울산·경남·대구·경북 SOC·정비사업·분양) / **전망·업계**(시멘트협회·건설산업연구원 등).
- 4~6건. **원문 기사를 직접 열어 확인한 수치만** 쓰고, 기사마다 `출처: 매체 (날짜)`와 출처 링크를 단다. 검색 결과 요약만 보고 쓰지 않는다.

## 5. 본문 파일(spec.json) 쓰기
- `report/tools/spec_example.json`(12월호)과 같은 블록 순서·문장 형식으로 `<W>/spec.json`을 쓴다. id=호수, header="영남권 건설 동향 리포트 · YYYY년 M월", date=작성일.
- 날짜·기간 문구를 모두 새 달로 바꾼다: 부제, 1장 제목, 표 머리(`'26.1~N`), 그림 2 기간(60개월), 그림 4 제목, 「통계 기준」 조회기간·조회일.
- 통계 기준 문구는 "국토부 통계누리 시도별 계/계" 기준 그대로 둔다. 1월 통계(누계가 1개월)인 해에는 확정·잠정 연도 문구도 고친다.
- img 블록의 src는 `<W>/fig/figN.png`.

## 6. 워드 파일과 웹 화면 자료 만들기
```
python report/tools/build_issue.py <W>/spec.json <W>/영남권_건설동향_리포트_<호수>.docx
python report/tools/docx_to_issue.py <W>/영남권_건설동향_리포트_<호수>.docx <호수>
```
- build_issue.py는 가장 최근 호 report.docx의 서식을 본뜬다. 확인: report/issues/<호수>/content.js 블록 수가 spec 블록 수와 같은지, 그림 4개·표 2개.

## 7. 올리기
```
git add report/issues.js report/issues/<호수> CHANGELOG.md
git commit -m "리포트 <호수> 발간"
git pull --no-edit origin main && git push origin HEAD:main
```
- CHANGELOG.md 맨 위에 날짜·호수·핵심 수치·확인 현장·뉴스 출처를 적는다.
- 다른 파일(다른 작업 중인 index.html·sw.js 등)은 커밋하지 않는다. 고객사용 사이트는 자동 동기화로 따라간다.

## 8. 마무리
- `<W>/raw` 원자료를 지운다.
- 착공현황 목록(RAW)과 다른 점(예: 착공 확인됐는데 목록은 「착공예정」, 목록에 없는 확인 현장)은 **목록을 고치지 말고** 사용자에게 제안만 한다.
