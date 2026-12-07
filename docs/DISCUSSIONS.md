# Discussions 커뮤니티 검토 — 운영자 안내 (2026-10-26 KST, revision67)

대상: OpenMainty 대시보드 → 저장소 작업대 → 커뮤니티 탭.
실측 앱: [nitro 커뮤니티](http://127.0.0.1:8901/#/repo/react-native-nitro-sound?tab=community)
(비활성 저장소 보기:
[calendar 커뮤니티](http://127.0.0.1:8901/#/repo/flutter_calendar_carousel?tab=community)).

## 목록에서 읽기

- 커뮤니티 목록은 제목 우선 행 + 상태·플랫폼·유형 칩 + 오류 건수
  (`오류 1건` 같은 집계)로 표시된다. 색만으로 상태를 판단하지 않는다 —
  모든 상태는 텍스트 칩으로 함께 읽힌다.
- 행을 선택하면 검사기에 전체 제목·본문·라벨·근거가 열린다.
  데스크톱은 대기열+검사기, 모바일은 목록 또는 선택 상세(Back으로 목록 복귀)
  흐름이다. 돌아가면(Back/행 재선택) 읽기 위치가 유지된다.

## 원본 라벨 vs 로컬 제안

- 원본 라벨: GitHub에 실제로 달린 라벨. 없으면 `원본 라벨 없음`으로 표기한다.
- 로컬 제안: OpenMainty 검토가 만든 구조화된 로컬 제안 칩
  (예: `🤖 Android · 제안`). **GitHub에 게시되지 않는다.** 칩의 `제안`
  접미사가 구분자다.
- 제안·초안은 복사해서 사람이 직접 게시하는 용도다. 자동 게시·댓글·라벨
  변경은 이 슬라이스에서 금지다.

## 검토 범위 선택과 읽기 전용 실행

1. 항목 검사기의 근거 선택기에서 실제 소스 파일을 고른다(858 실측:
   `src/specs/Sound.nitro.ts`, `README.md`,
   `android/.../audiorecorderplayer/Sound.kt`; 483 실측:
   `src/useSound.ts` 선택 후 빼기로 끝냄, 전송 없음).
   저장소 상대 폴더 입력+Enter로 이동하고, 브레드크럼을 누르거나 현재
   폴더 이름 찾기로 좁힌다(전역·재귀 검색 없음). 숨김·의존성·빌드
   폴더는 목록에 나오지 않으며 직접 입력해도 거부된다.
2. 선택 목록(`다음 검토에 포함할 파일 N건(아직 미실행)`)을 확인한다.
   보이는 것은 전체 경로+현재 크기뿐이며, 아직 검토에 보내지 않은
   선택이다(전송·인용·부분 주장이 없음). 최대 25건·파일당 512KB,
   5건 초과분은 접힘으로 본다.
3. `검토 시작` 성격의 읽기 전용 확인 대화상자
   (`읽기 전용 앱 검토를 시작합니다(게시·변경 없음, ...)`)에서만 진행한다.
4. 실행 중에는 작업 표시와 작업 기록을 보고, 끝나면 상태·보고서·입력을
   확인한다. 같은 새 검토를 다시 시작하지 않는다.

## 입력·부분전송·출처 해시·인용 읽기

- 검토 결과의 `검토에 사용한 입력 #858` 뷰어는 요청/전달/인용/제외 건수를
  그대로 보여준다(858 실측: 요청 3건 / 전달 3건 / 인용 2건 /
  보내지 않음 0건).
- 파일당 상한으로 잘린 소스는 `부분 검토:` 줄에 바이트가 명시된다
  (예: `README.md: 31895B 중 20000B만 전송됨`). 잘린 나머지는 읽지 않은
  것으로 취급한다.
- 전송된 소스는 `input_snapshot.sources[]`의 경로·sha256·전송 바이트로
  확정된다. 보고서의 인용은 전송된 원문·코드 근거에만 귀속된다.

## 작업·기록·과거 실패 보존

- 모델 작업은 `review-job-858.json`(상태·지문·종료 시각·사용량)과 불변
  아티팩트(`review-858-<지문>-<시각>.json`, SHA 기록)로 남는다.
- 실패한 과거 시도(858 구 아티팩트 `...T0924240000.json`, SHA `5050cdfb…`,
  `report:null`)는 삭제·덮어쓰기 없이 보존된다. 새 시도가 옛 실패를
  고쳐 쓴 것처럼 보이면 안 된다.
- 회신 초안은 비공개이며 복사 전용이다(`게시되지 않음` 표기 확인).

## 내용이 바뀌었을 때

- 검토 후 토론 본문·댓글이 바뀌면 기존 보고서는 오래된(stale) 것으로 보고
  새 입력을 다시 확인한다. 오래된 보고서를 최신 판단처럼 인용하지 않는다.
- 목록 개정이 캐시된 선택 원문보다 새로우면(제목·갱신시각, 미검토 포함)
  선택 노드만 캐시 GET으로 맞춘다. 그래도 뒤처지면 낡음 알림과 함께
  모델 없는 기존 원문 가져오기 단추만 제공한다(클릭 때만 POST, 폴이
  자동으로 POST하지 않는다). 원문이 목록보다 새로우면 오래됐다고
  말하지 않는다.
- 목록 신호 없는 댓글 편집은 이 화면이 감지하지 못한다(후속 과제).
  감지됐다고 주장하지 않는다.

## 실패 구분 (발명된 보장 없음)

- 인증 만료·쿼터 소진·모델 바쁨은 각기 다른 문구로 표시되며, 재시도 전에
  작업 기록의 실제 오류를 먼저 읽는다.
- 바쁨(worker lock live)일 때는 새 검토를 시작하지 않고 끝날 때까지 둔다.
- 네트워크·인증 실패는 성공으로 표기되지 않는다. `오류` 상태와 사유를
  그대로 둔다.

## 실측 기록 (revision67)

- 858 [Opus support for Android](https://github.com/hyochan/react-native-nitro-sound/discussions/858):
  Android Opus 인코더 기능 요청(전체 Android 미지원 아님).
  요구 3건/전송 44101B/부분 2건/제외 0건, 인용 2건.
- 아티팩트:
  [review-858-115159b345d7-2026-10-25T1441340000.json](/Users/crossplatformkorea/.openmainty/discussions/hyochan__react-native-nitro-sound/review-858-115159b345d7-2026-10-25T1441340000.json)
  (SHA `87df052ec2556054a80958e1c7c720bd597cff59e46e0cfa8ebfec21be0173f5`,
  `outcome:done/error:null`, 구조화된 로컬 제안
  `status[needs-review]/platform[android]/type[feature]`, 원본 라벨 0건).
- 모델: `muse-spark-1.3` 구독(contributor 적용, exit 0,
  토큰 측정 불가 null). 회신 초안 비공개·미게시.
- 나머지 25건은 미검토로 둔다. RN 0.88/Expo 58 네이티브 Pod 락 보류와
  Babel 7/8 혼합 PR 보류는 그대로 두며, 네이티브 검사는 이 슬라이스에서
  하지 않았다.
- 비활성 저장소 새로 고침: calendar 커뮤니티 새로 고침은 일반 비활성
  성공(POST `/api/discussions/refresh` 200, 14:49:21Z) — 캐시·카탈로그
  유지, 모델 호출 없음.
- 제한·후속: 수평 탭 넘침은 키보드로 도달 가능하나 발견 단서가 약하다.
  390 선택기 긴 파일 경로 요약이 오른쪽으로 삐져나가는 현상은 후속 과제로
  기록한다. 전체 유지보수·24시간·전 UI·네이티브 호환 완료를 주장하지 않는다.

## 실측 기록 (revision72)

- 483 [Network outage, use startPlayer to play URL, error callback
  required](https://github.com/hyochan/react-native-nitro-sound/discussions/483):
  역사적 audio-recorder-player 3.3.0/RN0.63.4 네트워크 단절 재생 콜백
  부재 보고. 앱 소유 읽기 전용 2차 검토 1회만 수행했고, 첫 실패는 그대로
  둔다(본문 언급 #437 인용 시도 → `rejected invented citations`,
  아티팩트 SHA `405781f2…` 보존).
- 2차 입력: 토론 원문 3129B 전부 + 코드 2건(`src/useSound.ts` 7476/7476B
  전부, `Sound.kt` 20000/37779B 부분 상한), 둘 다 전달만·미인용.
  시도 `a496adbeb54b-2026-10-25T2235160000`(07:35 KST), 결과 완료.
  근거 4건은 구조 Discussion URL만 인용했고 #437은 인용하지 않았다.
  프롬프트는 검증기와 같은 결정적 구조 URL 허용 목록을 명시하고 시도마다
  `input_snapshot`에 덧보태 저장한다(의미 지문 밖). 목록에 없는 본문 언급
  링크는 미열람·인용 불가이며, 목록 URL이 본문에 함께 나와도 자격을
  유지한다. 제안 라벨 android/bug/ios/needs-review는 로컬 제안(원격 미적용), 원본
  todo/need-more-investigation 유지, 회신 초안 비공개·미게시.
- 성공 아티팩트 SHA `9f743946…`(exit 0·유효 보고서, 토큰 측정 불가).
  현행 코드 버그 판정·수정·런타임 재현이 아니며, 공개 게시·라벨 변경·타깃
  쓰기는 없다. 나머지 23건은 미검토로 둔다.
- 제한·후속: 소스 선택기가 깊은 폴더 탐색과 만료 스냅샷 ref로 번거로웠다
  (경로/브레드크럼/안정 선택 UX 후속). 원문 기술 오류 문구와 빽빽한 영어
  트리아지 판독성은 그대로 둔다.

관련 기록: [MAINTAINER](MAINTAINER.md) 최상단 revision72 포인터,
Root 영수증
[codex72-483-semantic-and-native-acceptance.json](/tmp/openmainty-supervision-20261018/codex72-483-semantic-and-native-acceptance.json),
소스 승인
[codex72-independent-source-acceptance.json](/tmp/openmainty-supervision-20261018/codex72-independent-source-acceptance.json).

## 실측 기록 (revision75)

- 근거 선택기 slice가 `a05ffaafebe0f572`/PID 66381에 동결·배포됐다
  (`dev_differs:false`, 35파일+고정 런처 일치). 112 중
  `dashboard.html`·`serve.py`(소스 목록 경계)·`test_discussions_ui.py`
  3경로만 변경, 나머지·문서 외 전부 동결.
- 합성 v7 미리보기: Root 네이티브가 실제 rev1→rev2 폴 반영·400 오류·
  로딩 지속·캐럿 유지·390 줄바꿈을 통과했다. Muse는 폴더 Enter·
  브레드크럼·이름 찾기·25건 선택/26건째 거부·접기 펼치기·빼기·
  1280+390 가시 조작을 자가 확인했다(합성 기록:
  [자가QA](/tmp/openmainty-supervision-20261018/codex75-picker-selfqa-report-v7.md)).
- 실제 8901 자가사용: 483 보고서·입력·이력이 그대로 렌더됨을 확인하고
  `src/useSound.ts` 7476B 선택 후 빼기로 끝냈다(전송·인용·모델·공개
  없음). 상세는 [실제 자가사용 기록](/tmp/openmainty-supervision-20261018/codex75-actual-selfuse-report-8901.md)
  ([자막 정정 부기](/tmp/openmainty-supervision-20261018/codex75-actual-selfuse-caption-correction.md):
  보고서의 "queue rev2"는 합성 자막 오기이며 실제 483이다).
- Root Full 2268 rc0/985.56초(기존 선택 1 스킵)·Py39 198 rc0(스킵 없음)·
  Muse 집중 78 rc0. 나머지 23건 미검토, RN/Expo/Babel/네이티브 게이트는
  그대로 둔다. 전체 UI·24시간 완료를 주장하지 않는다.

관련 기록: [MAINTAINER](MAINTAINER.md) 최상단 revision75 포인터,
소스 승인
[codex75-independent-source-acceptance.json](/tmp/openmainty-supervision-20261018/codex75-independent-source-acceptance.json),
Full 승격 명세
[root66-picker-codex75-final1-independent-full.json](/tmp/openmainty-supervision-20261018/claude66/root66-picker-codex75-final1-independent-full.json),
배포·실측 기록
[codex75-running-app-after-restart.json](/tmp/openmainty-supervision-20261018/codex75-running-app-after-restart.json).

관련 기록(구): [MAINTAINER](MAINTAINER.md) 최상단 revision67 포인터,
Root 영수증
[codex67-final3-independent-acceptance.json](/tmp/openmainty-supervision-20261018/codex67-final3-independent-acceptance.json),
동결 목록
[codex67-discussions-freeze-final3.json](/tmp/openmainty-supervision-20261018/codex67-discussions-freeze-final3.json),
승격 명세
[root66-discussions-ui-codex67-final3-independent-full.json](/tmp/openmainty-supervision-20261018/claude66/root66-discussions-ui-codex67-final3-independent-full.json).
