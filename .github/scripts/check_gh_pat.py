"""GH_PAT 점검 — 카카오 리프레시 토큰 자동 교체(send_kakao_news.update_secret)와 같은 방법으로 Secrets 쓰기가 되는지 확인.

실제 KAKAO_REFRESH_TOKEN은 건드리지 않고, 시험용 시크릿 GH_PAT_CHECK를 저장했다가 바로 지운다. 토큰 값은 출력하지 않는다.
GitHub Actions(gh_pat_check.yml)에서 실행.
"""
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone

API = 'https://api.github.com'


def req(method, path, pat, body=None):
    r = urllib.request.Request(API + path, method=method,
                               data=json.dumps(body).encode() if body is not None else None,
                               headers={'Authorization': f'Bearer {pat}', 'Accept': 'application/vnd.github+json',
                                        'X-GitHub-Api-Version': '2022-11-28', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(r, timeout=30) as resp:
        raw = resp.read()
        return resp.status, resp.headers, (json.loads(raw) if raw else None)


def fail(msg):
    print(f'::error::{msg}')
    sys.exit(1)


def main():
    pat, repo = os.environ.get('GH_PAT'), os.environ.get('GITHUB_REPOSITORY')
    if not pat:
        fail('GH_PAT 시크릿이 없습니다 — 저장소 Settings → Secrets and variables → Actions에 이름 GH_PAT로 넣었는지 확인하세요.')
    print('① GH_PAT 시크릿: 있음')

    # ② 읽기 권한(시크릿 암호화 공개키 가져오기) + 토큰 만료일
    try:
        _, hdr, key = req('GET', f'/repos/{repo}/actions/secrets/public-key', pat)
    except urllib.error.HTTPError as e:
        hint = {401: '토큰 값이 틀렸거나 만료됨 — 새로 만들어 GH_PAT 값을 바꾸세요.',
                403: 'Secrets 권한이 없음 — 토큰 Permissions에서 Secrets를 Read and write로.',
                404: '이 저장소에 접근 못 함 — Repository access에 halla-yn-construction-status가 선택됐는지 확인.'}.get(e.code, '')
        fail(f'② 저장소 시크릿 읽기 실패: HTTP {e.code}. {hint}')
    exp = hdr.get('github-authentication-token-expiration')
    if exp:
        left = (datetime.strptime(exp[:19], '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc) - datetime.now(timezone.utc)).days
        print(f'② 저장소 시크릿 읽기: 정상 (GH_PAT 만료 {exp[:10]}, {left}일 남음)')
        if left < 60:
            print(f'::warning::GH_PAT가 {left}일 뒤 만료됩니다 — 카카오 토큰 교체(약 2개월 주기)를 놓칠 수 있으니 더 긴 기간으로 다시 만드는 것을 권장.')
    else:
        print('② 저장소 시크릿 읽기: 정상 (GH_PAT 만료일: 없음)')

    # ③ 쓰기 권한 — 실제 카카오 토큰과 같은 방식(PyNaCl 암호화 → PUT)으로 시험용 시크릿 저장 후 삭제
    from nacl import encoding, public
    box = public.SealedBox(public.PublicKey(key['key'].encode(), encoding.Base64Encoder()))
    enc = base64.b64encode(box.encrypt(f'check {datetime.now(timezone.utc).isoformat()}'.encode())).decode()
    try:
        st, _, _ = req('PUT', f'/repos/{repo}/actions/secrets/GH_PAT_CHECK', pat, {'encrypted_value': enc, 'key_id': key['key_id']})
    except urllib.error.HTTPError as e:
        fail(f'③ 시크릿 쓰기 실패: HTTP {e.code} — 토큰 Permissions의 Secrets가 Read-only로 돼 있으면 Read and write로 바꾸세요.')
    print(f'③ 시크릿 쓰기: 정상 (시험용 GH_PAT_CHECK 저장, HTTP {st})')
    try:
        req('DELETE', f'/repos/{repo}/actions/secrets/GH_PAT_CHECK', pat)
        print('④ 시험용 시크릿 삭제: 정상')
    except urllib.error.HTTPError as e:
        print(f'::warning::④ 시험용 GH_PAT_CHECK 삭제 실패(HTTP {e.code}) — Secrets 화면에서 직접 지워도 됩니다(발송에는 영향 없음).')
    print('결과: GH_PAT 정상 — 카카오 리프레시 토큰이 새로 나오면 자동으로 교체됩니다.')
    print('::notice::GH_PAT 정상 — 읽기·쓰기 모두 확인(카카오 토큰 자동 교체 가능)')


if __name__ == '__main__':
    main()
