# OpenMainty Maintainer — 설계/인수 문서

목표: `flutter_calendar_carousel`, `react-native-nitro-sound` 두 저장소를
OpenMainty가 24시간 시니어 유지보수하듯 관리. 사람 눈에 보이는 추적 + 관계 그래프.

## 현재 상태 (2026-10-26 KST revision75, Muse Spark1.3 — 아래 revision72 이하 전부 역사적 기록)

- revision75 현행: 근거 파일 고르기(소스 선택기) UX slice가 동결·배포됐다.
  프로모션 SHA `a05ffaafebe0f572`(이전 `7dfd8c8fa18d7131`), 대시보드만
  PID 66381 재시작(maintenance unit 변경 없음). Root Full 2268 OK(기존
  선택 1 스킵)·Py39 198 OK(스킵 없음)·Muse 집중 78 OK. 상세는 아래
  `근거 선택기 UX 마감` 섹션.
- revision72 구현·실측 역사 (현행 아님): 인용 계약 명확화 프롬프트 2경로가 동결·배포됐다.
  프로모션 SHA `7dfd8c8fa18d7131`(이전 `a7446718be7840f1`), 대시보드
  PID 92765 재시작(maintenance unit 변경 없음). Root Full 2250 OK(기존
  선택 1 스킵)·영향 Py39 170 OK(스킵 없음)·Muse 집중 98 OK. 상세는 아래
  `인용 계약 명확화 마감` 섹션.
- revision71 구현·실측 역사 (현행 아님): 운용자 보고서(`fastcheck_report`)가 동결·배포됐다.
  프로모션 SHA `a7446718be7840f1`(이전 `b42cec0e5157b19c`), 대시보드
  PID 93407 재시작. Root Full 2249 OK(기존 선택 1 스킵)·Py39 845 OK(스킵
  없음)·Muse 집중 48 OK. 상세는 아래 `운용자 보고서 마감` 섹션.
- revision69 구현·실측 역사 (현행 아님; 워커 영수증 유효·revision71에서
  미재실행): Turbo Web 소비자 검증(M2.17)만 추가된 fastcheck 2경로가
  동결·배포됐다. 프로모션 SHA `b42cec0e5157b19c`(이전
  `52610ea626fa178a`), 대시보드 PID 22522 재시작. Root Full 2206 OK(기존
  선택 1 스킵)·영향 Py39 621 OK(스킵 없음), 자작 155 × 양 버전 OK, 110 경로
  동결 해시 일치·2경로만 변경.
- 당시 실측: 올바른 Turbo op(`run-5720a20b`)에서 앱 UI `검증 다시 실행`
  1회 수행. 구 영수증 보관·새 fastcheck 통과(버전 2.11.10 일치·Web 작업
  1건·force 실제 빌드 rc 0·11.17초/전체 66.8초·엄격 샌드박스·소스 동일).
  보류·10게이트·네이티브 미검증 유지. `outputs` 경고는 관측만, 미해결.
- 아래 revision71 블록과 revision69 이하 섹션은 역사적 사실로만 유지되며
  현행 상태가 아니다.

## 인용 계약 명확화 마감 (2026-10-26 KST revision72, Muse Spark1.3)
- 이전 문제: Discussion 483 첫 검토가 본문 속 언급 링크(#437)를 근거로
  인용해 실패 종료(`report:null`, 실패 아티팩트 보존)했다. 프롬프트의
  "본문 그대로 인용 가능" 문구와 검증기(`_known_urls`·구조 URL만 허용)의
  계약이 모호했던 것이 원인이다. 검증기·의미 지문·소스 상한·오류 분류·
  기존 858/842 아티팩트는 손대지 않고, 프롬프트가 검증기와 동일한 결정적
  구조 URL 목록(이 483 입력에는 5건)을 명시하도록 정확히 2경로만
  수정했다(`src/openmainty/discussions.py`·`tests/test_discussions.py`, 112 동결 중).
  목록에 없는 본문 속 링크만 미열람·인용 불가이며, 목록에 든 구조 URL이
  본문에 함께 나와도 인용 자격을 유지한다. 같은 목록이 시도마다
  `input_snapshot`에 덧보태 기록되며(의미 지문 밖), `SourceUnreadable`
  fail-closed는 그대로다.
- 실측(앱 소유 읽기 전용 구독 실행, 게시 없음): 483 재검토 1회가 새 런타임
  `7dfd8c8fa18d7131`/PID 92765에서 완료됐다. 시도 식별자
  `a496adbeb54b-2026-10-25T2235160000`(07:35 KST). 요청 2건/전달 2건/코드
  인용 0건/제외 0건 — `useSound.ts` 7476/7476B 전부, `Sound.kt`
  20000/37779B 부분(파일당 상한), 둘 다 전달만·미인용. 근거 4건은 모두 구조
  Discussion URL이며 #437은 인용하지 않아 계약 준수를 실증했다. 제안 라벨
  Android/iOS/버그/검토요청은 로컬 제안(원격 미적용)이고, 원본
  todo/need-more-investigation과 회신 초안(비공개·미게시)은 그대로 둔다.
  역사적 3.3.0/RN0.63.4 트리아지이며 현행 코드 버그 판정·수정·런타임 재현이
  아니다. 실측 프레임: [483 보고서](../om67-actual8901-1280x900-disc483-report.png),
  [입력 꼬리·기술 기록·신구 시도 이력](/tmp/openmainty-supervision-20261018/claude66/muse66-browser/codex72-483-second-scope-draft-1280x900.png)
  (파일명은 scope-draft이나 실제 보이는 것은 입력·기술기록·이력이며 초안
  픽셀은 포함하지 않는다).
- 실패 계보 유지: 첫 시도 오류 아티팩트 SHA `405781f2…` 보존, 성공
  아티팩트 SHA `9f743946…`(exit 0·유효 보고서, 토큰 측정 불가 null). 첫
  시도 통과로 주장하지 않는다. Root 승인: Full 2250 rc0/912.338초(기존 선택
  1 스킵)·영향 Py39 170 rc0/15.424초(스킵 없음)·Muse 집중 98 rc0.
- 한계·후속: 검토 3건(858/842/483), 미검토 23건. 초안 미게시·원격 라벨 변경
  없음. 양 저장소 마지막 수집 22:24 UTC·다음 22:54 UTC(22:26 UTC 기준 관측,
  보장 아님) — 현 런타임 승격 전 관측이며 다음 7dfd 틱은 미관측.
  소스 선택기는 깊은 폴더 탐색과 만료 스냅샷 ref로 번거로웠으며,
  경로/브레드크럼/안정 선택 UX를 후속 과제로 기록한다(수정 아님). 전체
  유지보수·24시간·전 UI 완료를 주장하지 않는다.
- 영수증: [소스 승인](/tmp/openmainty-supervision-20261018/codex72-independent-source-acceptance.json),
  [보고서·실측 승인](/tmp/openmainty-supervision-20261018/codex72-483-semantic-and-native-acceptance.json),
  [Full 승격 명세](/tmp/openmainty-supervision-20261018/claude66/root66-citation-contract-codex72-final1-independent-full.json).

## 근거 선택기 UX 마감 (2026-10-26 KST revision75, Muse Spark1.3)
- 이전 문제: 깊은 폴더 이동이 브레드크럼 없이 번거로웠고(폴링 중
  스냅샷 ref 만료 포함), 390px에서 선택 경로가 잘렸으며, 목록 개정 뒤
  캐시된 선택 원문이 낡은 채 남았다. `src/openmainty/dashboard.html` 근거 선택기
  상태·그리기·배선·폴링과 `src/openmainty/serve.py`의 소스 목록 경계,
  `tests/test_discussions_ui.py` 바인딩·회귀만 수정했다(3경로,
  112 동결 중). 검증기·지문·상한·화이트리스트·보고서 UI·Turbo/M2는
  그대로다.
- 동작: 저장소 상대 폴더 입력+Enter, 클릭 가능 브레드크럼, 현재 폴더
  이름 찾기(전역·재귀 검색 없음). 선택 파일은 전체 경로+현재 크기만
  보이는 행 목록(전송·인용·부분 주장이 없음, 단일 제목
  "다음 검토에 포함할 파일"), 25건 상한·초과 거부 문구, 5건 초과 접기,
  44px 빼기. 390px에서는 크기 단위 유지·분리자 부착·좁은 입력 여백.
- 상태 유지: 선택·초안·폴더·포커스/캐럿·접힘은 폴 교체·로딩·오류·수정
  탐색을 넘어 유지되며, 느린 옛 성공/실패가 새 탐색을 덮지 않는다
  (폴더별 요청 세대). 최신 대기/실패가 구 성공 캐시보다 우선한다
  (바깥 화면 재렌더 시; 초기 slow GET은 재렌더 전까지 구 목록이 보일
  수 있다). 이전 목록 표시는 한 줄 알림만(파일 날목록 없음) 두며,
  Root 실제 변경-필터 재렌더에서 한 줄 건수를 확인했다.
- 원문 신선도: 목록 개정과 캐시된 선택 원문이 다르면 미검토·검토됨
  불문하고 선택 노드만 캐시 GET으로 맞춘다(모델 호출·상위 POST 없음).

  그래도 뒤처지면 "보관된 원문이 목록보다 오래됨" + 모델 없는 기존
  detail fetch 단추(클릭 때만 POST, 중복 합침, 다른 탭 이동 시 그리기
  생략)만 둔다. 원문이 목록보다 새로우면 오래됐다고 말하지 않으며,
  목록 신호 없는 댓글 편집은 미검출(후속)임을 밝힌다. 저장된 보고서·
  입력·근거는 손대지 않는다.
- 실측: Root Full 2268 rc0/985.56초(기존 선택 1 스킵)·Py39 198
  rc0(스킵 없음)·Muse 집중 78 rc0. Root 네이티브 v7 합성 검사에서 실제
  rev1→rev2 폴 반영·오류/로딩/캐럿·390을 통과했고, Muse는 25/26 상한·
  접기·1280+390 가시 조작을 자가 확인했다. 실제 8901에서는 483 보고서·
  입력·이력이 그대로 렌더됨을 확인하고 선택 1건→빼기로 끝냈다(전송·
  인용·모델·타깃·공개 없음). 프로모션 `a05ffaafebe0f572`/PID 66381,
  35파일+고정 런처 일치, 서빙 바이트 v3·`dev_differs:false`.
- 영수증: [소스 승인](/tmp/openmainty-supervision-20261018/codex75-independent-source-acceptance.json),
  [Full 승격 명세](/tmp/openmainty-supervision-20261018/claude66/root66-picker-codex75-final1-independent-full.json),
  [UI 게이트](/tmp/openmainty-supervision-20261018/codex75-bounded-UI-gate-before-Full.json),
  [실측+배포 기록](/tmp/openmainty-supervision-20261018/codex75-running-app-after-restart.json),
  [v7 미리보기 제안](/tmp/openmainty-supervision-20261018/codex75-picker-preview-v7-proposal.md),
  [합성 자가QA](/tmp/openmainty-supervision-20261018/codex75-picker-selfqa-report-v7.md),
  [실제 자가사용](/tmp/openmainty-supervision-20261018/codex75-actual-selfuse-report-8901.md)
  ([자막 정정 부기](/tmp/openmainty-supervision-20261018/codex75-actual-selfuse-caption-correction.md):
  보고서의 "queue rev2"는 합성 자막 오기이며 실제 483이다).
- 한계·후속: 미검토 23건, RN/Expo/Babel/네이티브 10개 게이트 미해결.
  원문 가져오기 POST는 가드·회귀로만 검증했고 실제 GitHub 대상으로는
  실행하지 않았다(실제 483에 불일치 없음, 불일치 조작 없음).
  전체 UI·그래프·스크린리더·오디오·24시간·전체 유지보수 완료를
  주장하지 않는다. 이전 7dfd와 모든 검토 아티팩트는 보존된다.
  Root 실제 네이티브 한계 승인:
  [actual-native-bounded-acceptance](/tmp/openmainty-supervision-20261018/codex75-actual-native-bounded-acceptance.json).

## 운용자 보고서 마감 (2026-10-26 KST revision71, Muse Spark1.3)
- 이전 문제: fastcheck 워커 증거가 준비 이력 속에 묻히고, 통과 문구가
  독립 검수를 대기·완료한 것처럼 읽혔다. 현재 `/api/work`의
  `fastcheck_report`는 최신 1건을 사실 격자(범위·실행·대기·판단·보류)와
  접힘(보류 원문·경고 원문·소비 검증·단계별 명령·기록 출처)으로 보여준다.
- 증거 귀속: 실측 영수증 바이트·게이트 SHA·기록 핀·실시간 소스를 묶어
  판정한다. 분실·손상·불일치·드리프트는 미확인/stale/기록없음으로만
  말하고 통과를 단정하지 않는다. 긴 로그 `<pre>`는
  `tabindex="0"`·`role="region"`·단계별 이름(`"…" 로그`)을 가진 키보드
  정지점이며, `로그 일부 잘림` 표시와 기존 스크롤·포커스 양식을 유지한다.
- 실측 보고: [run-5720a20b 운용자 보고서](http://127.0.0.1:8901/#/work/run-5720a20b)
  (6단계·66.8초·Turbo Web 2.11.10 1작업·대기 10건·5경고·보류 유지).
  프로모션 `a7446718be7840f1`/PID 93407. Root 승인: Full 2249
  rc0/921.88초(기존 선택 1 스킵 `nitro checkout not linked on this
  machine`)·Py39 845 rc0/290.47초·Muse 집중 48 rc0. 상세는 Root 영수증
  ([소스·UI 승인](/tmp/openmainty-supervision-20261018/codex71-final2-independent-source-and-bounded-ui-acceptance.json),
  [실측 UI·보고서 승인](/tmp/openmainty-supervision-20261018/codex71-actual-ui-and-report-acceptance.json),
  [Full 영수증](/tmp/openmainty-supervision-20261018/claude66/root66-operator-report-codex71-final2-independent-full.json)) 참조.
- 실패 계보 유지: v1 독립 검사(Full/Py39)는 `test_work_ui_logic`의
  `fcReportHtml` 미정의로 실패했다(보존:
  `codex71-independent-final1-*.json`,
  `codex71-independent-check-failure-readonly-diagnosis.txt`). 이후 집중
  1차(`/tmp/om67-codex71-fixcheck1.log`)는 추가한 내장 JS 픽스처의
  `pending_gates` 콤마·개행 이스케이프 문법 실패였으며, 2차에서 수정해
  집중 48 rc0을 기록했다. 첫 시도 통과로 주장하지 않는다.
- 한계: 6단계 워커 기록만이며 Root 게이트 10건·등록 보류는 그대로 둔다.
  `outputs` 경고·네이티브/Android CI는 미해결. 전체 UI·24시간·무오류를
  주장하지 않는다. 기존 UI/백로그 후속과 미검토 24건 Discussions가 남는다.
  favicon 후속: 구/네이티브 콘솔의 `favicon.ico` 404 기록이 있으나
  시점·원인 미확정이므로 이 보고서 Slice에 귀속하지 않는다. 현행
  `rel=icon`/`favicon.svg` 200(`image/svg+xml`)과 경로·소스 무변경은
  사실이며, 소스 변경 없이 관찰만 한다.

## 과거 기록 (2026-10-26 KST revision67 — 아래 revision41 이하 전부 역사적 기록)

- revision67 현행: Discussions 커뮤니티 검토 UI(대기열+검사기) 개편이
  동결·배포됐다. 프로모션 SHA `52610ea626fa178a`(이전
  `09cc639b07dd722d`), 대시보드만 재시작. Root Full 2180 OK·영향 Py39
  705 OK(각 1건 기존 선택 스킵), JS 인라인·108 Python AST 양 버전 OK,
  110 경로 동결 해시 일치. 운영자 안내는 [DISCUSSIONS](DISCUSSIONS.md).
- 현행 실측: 858 `Opus support for Android` 정정 검토 완료
  (요청 3/전송 44101B/부분 2/제외 0/인용 2, `outcome:done/error:null`,
  SHA `87df052e…e0173f5`, 구조화된 로컬 제안
  `status[needs-review]/platform[android]/type[feature]`, 초안 비공개).
  구 실패 아티팩트(SHA `5050cdfb…`, `report:null`) 보존. 나머지 25건
  미검토. calendar 새로 고침은 일반 비활성 성공(refresh 200).
  RN 0.88/Expo 58 네이티브 보류·Babel 혼합 PR 보류 유지, 네이티브 검사 없음.
- 아래 revision41 이하 섹션은 역사적 사실로만 유지되며 현행 상태가 아니다.

## 과거 기록 (2026-10-18 revision41, Muse Spark1.3 — 아래 과거 시각 기록은 역사적 사실로 유지)

- revision41 현행(2026-10-18T05:09Z 실측, STATIC UI ONLY — Python 런타임·큐·대상·plist·서비스 변경 0):
  Root 실제 Chrome 재현(직접 로드 `/#/work/run-71c1de11`에서 작업 본문은
  뜨나 좌측 `#repolist`/`#chatlist`·내비 뱃지가 비어 있고 `#navcmd` 클릭 시
  이미 받은 데이터로 채워짐)의 최소 초기화 수리. 원인 확정:
  `loadAll` 작업 분기가 첫 비조용 부트스트랩까지
  `renderWorkView({quiet:true})`로 조기 복귀하여 `render()`→`renderSide()`를
  건너뜀. 수정(`src/openmainty/dashboard.html` 1줄+주석):
  작업 분기 조기 복귀 전 `if (!quiet) renderSide();`로 이미 받은 O에서
  내비게이션만 초기화. 조용 폴링의 본문·포커스·펼침 보존 그대로,
  매 폴링 전체 렌더·작업 중복 조회 없음, 레이아웃·문구·백엔드 변경 없음.
  HTML `d7f6a91d…1996` → `5adfd69b…8002`, 소스 다이제스트
  `bb9896f9…f377`(52파일) → `34cb07dd…9c39`(53파일, delta = html 1줄+
  신규 테스트 1파일). 51개 Python 파일 전부 revision40 영수증 해시와
  바이트 동일. 테스트: 신규 `tests/test_work_sidebar_init.py` 2건 OK
  (실제 제품 `loadAll` 추출 구동 + 인라인 전체 `node --check`,
  수정 제거 변이판은 예상대로 실패), 관련 UI 13건 OK. 219/전체 재실행
  없음(범위 준수). 실제 Chrome 데스크톱/390 직접 새로고침 게이트는
  Root 검증 대기 — 브라우저 패스 단정 없음.
  영수증:
  `/tmp/openmainty-supervision-20261018/runtime-revision41-acceptance.json`.
- revision40 당시(역사적 유지 — 현행 상태 아님, 아래 원문 보존,
  WORKFLOW REPAIR ONLY — UI·정적 HTML 변경 0):
  revision39가 노출한 실제 간격(`cli._cmd_resume_held`이 issue lock만
  해제하고 스케줄러 큐를 확정하지 않음)을 최소 guarded 경로로 복구.
  신규 공유 경로 `sched.finalize_finished_run(repo, key, run_id)`
  (단일 repo-lock 임계구역에서 검증+변이, 전역 OS worker lease,
  exact identity repo+queue_key+run_id+dep/target/branch,
  전 단계 done+waitReason 없음+resume gate 없음+commitBlocked 없음,
  review+e2e HEAD/fingerprint 상호일치+fresh live snapshot 일치,
  dep-update는 base..worktree lock/manifest delta 필수).
  정상 CLI resume 성공(`--only` 전체일 때만)이 동일 run·동일 attempts로
  큐를 waiting-review verified-true로 전파, 스케줄러 retry/entry는 완료
  run을 fork 대신 reconcile(모델 호출 0). stale/missing proof·subset·
  blocked·오인식은 거부하고 unverified 유지. cancelled/superseded는
  기본 자동 부활 없음 — 명시적 `sched reconcile --repo --key --run
  --reason`(사유 필수)만 실제 완료 run을 정정하며 prior cancelled
  상태+사유를 history/event/run intervention에 기록.
  run-71c1de11 정정 적용: 동일 ID·attempts 2 유지,
  waiting-review verified-true, history에 04:41 cancelled 보존 +
  04:58 waiting-review(corrected_from cancelled+사유), run 로그·캐시
  아카이브·과거 실패 기록 보존. live HEAD 88a9ff0/fp 667f2df0 fresh 일치, evidence
  package.json+yarn.lock. 검증 카운트 12(nitro 11 + calendar 1) —
  del-cli는 이제 큐 verified-true로 계상. 대시보드 API로 동일 큐 링크
  확인(영수증만이 아님). 복원 후 자연 디스패치(run-b657ae23,
  eslint-plugin-prettier 5.5.6→5.5.7 patch)가 표준 경로로 정상 완료되어
  nitro verified-true는 12가 됨(정정 시점 11 + 자연 1, calendar 1 별도).
  자연 워커에 미간섭·완료 단정 없음.
  소스 52파일 해시 `42910f14…26832` → `bb9896f9…f377`
  (delta = sched.py 공유 확정+호출부 3곳+_finalize 멱등,
  cli.py resume 전파+reconcile 액션, 테스트 10건 신규·1건 제거).
  집중 142건 OK(기본 Python, 39의 133 − 자가참조 1 + 신규 10),
  전체 550건 OK, 실제 Python 3.9 24건 OK(신규 10 + HeadlessFlags 5 +
  install_path 9). 네이티브/디바이스/오디오 패스 없음(정직한 제한 유지).
  영수증:
  `/tmp/openmainty-supervision-20261018/runtime-revision40-acceptance.json`.
- revision39 당시(역사적 유지 — 현행 상태 아님):
  이하 revision39 현행 기록 원문 보존(테스트 1건 revision40에서 제거 —
  아래 "저장소 스타일 lint 선택" 단언은 자가참조 Python mirror였으며
  실제 ESLint 순회 증거는 Root 실측 영수증
  `root-revision39-real-eslint-traversal.json`에만 귀속; 39의 나머지
  코드·fingerprint/commit 격리 가드는 유지):
- revision39 현행(2026-10-18T04:41Z 실측, OPERATIONAL RUNTIME ONLY — UI·정적 HTML 변경 0):
  nitro `run-71c1de11`(del-cli 7.0.0→8.0.1, `codex/next/del-cli-8-0-1`)의
  e2e lint 실패(80 problems = 4 errors + 76 warnings) 원인 확정·복구.
  원인은 del-cli 소스 비호환이 아니라 런처가 작업트리 안에 두던
  `.openmainty-cache/corepack`에 내려받은 Yarn JS를 ESLint
  `**/*.{js,ts,tsx}` 순회가 lint한 환경 오염 — 무수정 베이스에서도
  동일 4 errors 재현으로 입증. e2e 로그는 tail 4000만 남겨
  에러 헤더가 소실됐으나, 오염 제거 후 동일 run 재개로 exit 0
  확정으로 대체 검증됨.
  수정(`src/openmainty/muse.py` `worker_cache_env`만): per-run 캐시를
  예약 prefix 안의 nested `node_modules` 아래로 이동
  (`.openmainty-cache/node_modules/{corepack,yarn-cache,yarn-global,npm-cache}`).
  기본 JS 툴 순회가 `node_modules` 세그먼트를 무시하므로 target
  eslint/config/package 스크립트 수정·`--no-ignore`·검사 약화·전역
  샌드박스/네트워크 해제 없이 오염이 원천 차단됨. prefix 유지로
  fingerprint/commit-noise 격리 그대로, target 정상 `node_modules`
  아래가 아니므로 yarn이 자기 패키지 매니저를 지우지 않음. fallback
  (TMPDIR) 및 streaming/nonstreaming 모두 동일 함수 경유로 일관.
  테스트 3건 추가(`tests/test_core5.py` HeadlessFlagsTests):
  nested 배치 단언, 저장소 스타일 lint 선택에서 fixture 제외·실소스
  포함·구 배치 포함(버그 유형 기록), nested shim fixture의
  fingerprint/untracked 격리. 기존 cache/commit 격리 테스트는
  `worker_cache_env` 동적 경로이므로 신 배치 그대로 커버.
  소스 51파일 해시 `e658b721…5b7653` → `42910f14…26832`
  (delta = muse.py 캐시 배치 + 테스트 3건).
- run-71c1de11 복구(동일 run ID, 모델 재작업 없음): legacy 캐시
  2806파일(약 500MB)을 HEAD(`88a9ff0`)·fingerprint(`667f2df0…`)
  전제 + 무활성 프로세스(lsof·전역 리스·current_job·label unload)
  확인 후 run-owned archive dir로 바이트 동일 이동(영수증 포함),
  실패 e2e 로그 사본 보존. 지원 CLI `resume`으로 동일 run 재개 —
  fix/review(03:52/03:53Z, 세션 불변) 재호출 없이 e2e만 fresh 재실행:
  typecheck 0·Jest 7 pass·lint exit 0, HEAD+fingerprint fresh
  바인딩(`verifiedCommits.e2e`·`verifiedFingerprints.e2e`),
  release/announce는 draft only(미게시). `yarn clean` 미실행(파괴적).
- 큐 정직 분류: run 수준 성공이나 스케줄러 큐는 지원 디스패치
  경로에서만 `waiting-review verified=true`로 전이되며, 완료된 run은
  재개 대상이 아니라 신규 fork가 되므로 동일 재시도 방지를 위해
  지원 `sched cancel`로 해당 queued 항목만 retired(사유·history 보존,
  attempts 2·run_id 연결 유지). 따라서 검증 카운트는 11 유지
  (nitro 10 + calendar 1) — del-cli는 run-수준 완료이나 큐 검증
  true로 계상하지 않음. 지원 cancel이 `--reason`을 큐에 기록하지
  않는 문제(무시됨)를 발견 — 이번 턴 범위 밖, 후속 검토 대상.
  스케줄러 설계 간격: CLI resume 완료 run의 큐 확정(finalize) 경로가
  없음 — Root 검토 요청.
- revision38 현행 유지(fresh-dep-watch repair):
  `src/openmainty/sched.py` baseline-class 추론 + 8 회귀 테스트,
  Jest watch 첫 실제 레지스트리 baseline 적재(check_error None,
  same ID·attempts 0·verified false·모델 재실행 없음).
  영수증: `/tmp/openmainty-supervision-20261018/runtime-revision38-acceptance.json`.
- revision36 UI가 현행 accepted UI:
  `src/openmainty/dashboard.html`(`d7f6a91d…`, 이번 턴 무편집) +
  Root 실측 Chrome(desktop·390). 정적 HTML 변경 없음.
- 정정(receipt33 시각): 하네스 envelope의 `finished_at`/`recorded_at`은
  논리 시각으로 실제 wall-clock 완료가 아님. revision33 실제 종료는
  Root 관측 실측치에 근거한 경계 02:47:39..02:48:47Z 범위로만
  한정됨(02:43 아님). 구 영수증 JSON은 역사적 원문 유지 —
  발명된 초 단위로 다시 쓰지 않음.
- — 이하 revision35·34 당시 기록(역사적 유지; 현행 상태 아님) —

- revision34 현행(2026-10-18T02:51Z 실측, OPS+DOC/영수증 정정 — 소스·테스트·설정 변경 0):
  newest entry는 아래 `## runtime-revision33` 섹션(역사적 body·33 entry 보존, 삭제 없음).
  영수증: `/tmp/openmainty-supervision-20261018/runtime-revision33-acceptance.json`(finished_at 정정 대상)
  + `/tmp/openmainty-supervision-20261018/runtime-revision34-acceptance.json`(본 정정 영수증)
  + `/tmp/openmainty-supervision-20261018/root-revision33-tests.json`(Root 독립 게이트).
  검증 8 유지(nitro 7 + calendar cupertino 1). Babel module+production web 통과(webpack 경고 3건),
  네이티브/디바이스/E2E 미검증 명시. Jest preset은 실제 비호환 external-watch 미검증 유지 —
  9번째 성공으로 계상하지 않음. intl cancelled은 verified true 저장 가능하나 active count에서 제외.
  대시보드 reload: PID 52733(구 cli/planner 캐시) → PID 76587(2026-10-18T02:50:26Z 기동),
  `/`·`/api/overview` HTTP200 실측(02:50:34Z), plist 무변경, dashboard-local jobs 0 확인 후
  `launchctl kickstart -k`만 사용. 소스 해시 불변(`6cfcdb53…47790`, 50파일).
  maintenance 미접촉(kickstart는 dashboard에만): reload 직후(02:50:34Z) PID 73911 +
  run-6881eb58(02:47:28Z 기동) 실행 중 확인, 02:51:25Z 자연 종료(최종 exit 0,
  label loaded 유지, worker_lock free, current_job 없음). auto ON 1800 유지
  (StartInterval·양 repo execute_enabled).
- revision35 현행(2026-10-18T02:58Z 실측, STATIC-UI ONLY — Python 런타임·설정·큐·워커 변경 0):
  Root Chrome 확정 실패(`run-5ba27aee` 저장 증거 미발견) 정정. `src/openmainty/dashboard.html`만
  수정 + `tests/test_work_evidence_ui.py` 신규 3건. 등록 산출물(추가 빌드 로그·영수증·정리 기록,
  검토 범위/변경분)과 검증 블록 실제 증거 로그/JSON을 evidence_files 존재 확인 후에만
  한글 라벨로 표면화, 현재 문서·초안/검증 로그·영수증/과거 기록(접힘)으로 그룹화, 검증
  `명령·근거 보기` 안에 증거 버튼 추가, 기존 data-evfile 읽기 전용 모달 재사용, 중첩
  details 안정 ID(`chg-ev`/`chg-ev-hist`/`ver-ev-N`)로 폴링 복원 유지. run.json·숨김·미등록
  원시 파일 표면화 없음, 기기/E2E 단정 없음. 실측 run-5ba27aee: 증거 26건(현재 8·검증 7·
  과거 11), supplemental 3건 클릭 가능, 물리 중복·라벨 중복 0. 테스트 30건 OK(신규 3 +
  work_ui_logic 2 + serve contract 25), node --check OK. 소스 aggregate 50파일
  `6cfcdb53…47790` → 51파일 `30875521…f8d335df` (delta = dashboard.html 수정 + UI 테스트
  1건 추가, `.py` 전건 무편집). maintenance·dashboard 미접촉(launchctl 목록 조회만).
  영수증: `/tmp/openmainty-supervision-20261018/runtime-revision35-acceptance.json`.
  newest entry는 아래 `## runtime-revision35` 섹션. Chrome 데스크톱/390 실측은 Root 담당.
- revision31 당시(2026-10-18T01:34Z 실측, 역사적 유지 — 현행 상태 아님):
  nitro `run-c4f39226`(@eslint/js→10.0.1, queued, attempts1)의
  "eslint core ^10 동시 범프 여부" 질문을 fresh npm 레지스트리 근거로
  종결 — **조건부 무변경 external-watch로 정착**(동일 run ID·attempts1·
  history 보존, 큐 waiting-review, verified=false 유지, 소스 변경 0).
  `@eslint/js@10.0.1` peer `eslint:^10` 실측 vs 설치 `^9.39.5` 충돌 확인.
  lint 체인 중 `@react-native/eslint-config@0.88.0`(latest stable)만
  peer `eslint:^8||^9`로 10을 불허 — flat config `extends('@react-native')`
  원천이므로 동시 범프는 lint 게이트 파괴. 나머지(compat 2.1.1·
  ts-eslint 8.71.2×2·jest-plugin 29.17.0·prettier-plugin 5.5.7·
  config-prettier 10.1.8·eslintrc 3.3.7)는 전부 eslint 10 허용 실측.
  재개 트리거: RN eslint-config의 eslint ^10 허용 stable 릴리스(또는
  js/core latest 이동). 감시 입력은 스캐너가 refresh 가능한 plain npm
  이름 10건. 독립 eslint-core 큐 항목(10.13.0, run 없음)은 불변·미취소.
  모델 파이프라인 미기동(스케줄러가 watch lift 시 안전 재개). 원시 증거:
  `/tmp/openmainty-supervision-20261018/runtime-revision31-acceptance.json`.
  소스 해시 전후 동일(`a69a41b…34872`, 49파일, suite 미재실행).
- revision30 당시(2026-10-18T00:17Z 실측, 역사적 유지): 아래 revision29 당시
  per-run 서술은 역사적 기록 — 현행 상태가 아님. 특히 calendar
  "queued"/SDK 서술은 당시 스냅샷이며, 현행 active 외부 watch를
  덮어쓰지 않음.
- 정정: "호스트에 3.9 인터프리터 없음"(revision29 floors)은 오기.
  `/usr/bin/python3` = Python 3.9.6 실재
  (sys.executable `/Applications/Xcode.app/Contents/Developer/usr/bin/python3`).
  Root가 3.9.6 + isolated home에서 openmainty 22모듈 전량 import +
  launcher·commit/cache focused 22테스트 전부 OK(8.226s, 실제 모델
  호출 0건, 실제 저장소 변경 0건). 원시 증거:
  `/tmp/openmainty-supervision-20261018/root-python39-final.json`.
  전체 516은 3.14에서 실행된 것이며, 3.9 전체 재실행으로 주장하지 않음.
- 대시보드 reload: revision28 이전 기동 PID 27074(구 `muse.py`/`runner.py`가
  in-process 잔류 — 수동 UI resume 경로 `serve.api_job_resume →
  cli.cmd_resume`이 구 런처 argv 사용)는 동일 plist 무변경
  `launchctl kickstart -k`로만 재기동 → PID 52733, `/`·`/api/overview`
  HTTP200 실측, 재기동 전 dashboard `_JOBS` 0·worker_lock free·연결 없음
  확인(실행 중 local chat/job 없음). maintenance label 미접촉
  (loaded, last exit 0, StartInterval 1800, next tick 00:40:34Z).
  양 저장소 auto ON 유지, 중복 작업 유발 없음.
- `run-34e91bec` 현행 실측(00:16–00:17Z, run.json):
  triage/analyze/fix/review/e2e/release/announce 전부 done — fix exit0 +
  로컬 커밋 `1252649eaca8`, review valid finding 0건, e2e 3 checks passed,
  release/announce는 draft only(미게시). 구 worker PID 49716은 이미 종료
  (부재), maintenance label idle. verified 표기 없음 — fresh review/e2e +
  queue 확인 전까지 미검증 유지. 코드 수정·모델 재실행 없음, maintenance
  정상 계속.
- — 이하 revision29 당시 기록(역사적 유지; 현행 상태 아님) —
- 정정: revision27 소스 편집 중 일부는 `run-34e91bec` fix 실행과 겹쳤다
  (idle window 완전 보호 주장이 아님). revision28은 maintenance label을
  정상 unload한 idle window에서 legacy commitBlocked fail-closed +
  compact watch UI를 저장하고 focused 테스트까지 통과했으나, hung된
  browser tool에서 Root SIGINT로 중단 — 28에서 whole-suite 최종 acceptance 없음.
- revision29 워커 네트워크 장애 원인 확정·수정: 실패 job은 CLI 기본
  `proxy-only`에서 node DNS ENOTFOUND(양 레지스트리) — 호스트 DNS+HTTP200
  정상과 대비. DEFAULT 런처(`src/openmainty/muse.py build_cmd`)에
  `--sandbox-network enabled` 명시(파일시스템 샌드박스는 `managed` 유지) +
  run-owned workdir 기준 per-run JS 캐시 env(`worker_cache_env`:
  COREPACK_HOME/YARN_CACHE_FOLDER/YARN_GLOBAL_FOLDER/npm_config_cache,
  머신 종속 경로 커밋 없음). `runner.muse_step_stream` 동일 적용.
- 실제 증거(호스트-only 아님): 동일 런처/프로파일 diagnostic 세션 5건 —
  node DNS 양쪽 resolve, registry 메타 HTTP200·2.1.1 존재, `yarn add
  @eslint/compat@2.1.1` exit0→2.1.1 설치, per-run yarn-cache zip 3건,
  npm install→2.1.1, GH API 200. export effective policy
  `local_command_network=enabled` + `filesystem=managed`. 원시 영수증:
  `/tmp/openmainty-supervision-20261018/worker-network-proof.json`.
- `.openmainty-cache`는 절대 소스가 아님: fingerprint/untracked/commit
  후보/복구 clean 게이트에서 일관 제외 + 통합 테스트 2건; driver
  gate14(네트워크)·gate15(캐시) 통과.
- 최종 gate: `verify_suite.py --label runtime29` exit0 — 516 tests OK,
  source hash 전후 동일. py3.9 문법 OK(수정 4파일), JS 변경 없음.
- 서비스: plist는 백업과 byte-identical(StartInterval 1800), 양 저장소
  enabled+execute ON으로 복원, 복원 직후 fresh scan(00:10:31Z).
  동일 ID `run-34e91bec`(@eslint/compat→2.1.1, queued, attempts1,
  unverified, history 보존)가 복원된 서비스에서 재시도 **실행 중**
  (PID 49893, 수정된 런처 argv 실측) — 결과 대기, 검증 주장 없음.
  workdir는 `package.json` 한 줄(`^2.1.0`→`^2.1.1`)만 수정 상태; 임시
  `.yarnrc.yml`(cacheFolder /tmp/yc + enableMirror:false)는 taskdir에
  archive 후 HEAD로 복원 — 커밋된 적 없음.
- 24시간 uptime 주장을 하지 않음(호스트 조건: 로그인 세션+전원+네트워크).

- 자동 모드는 이미 ON이다(두 저장소 모두 enabled + execute_enabled, 30분
  launchd `dev.openmainty.maintenance` 활성 — 별도 인간 승인을 기다리는
  상태가 아님).
- 단일 워커 리스: 스케줄러/CLI 시작·재개·답변 전 경로가 실행 내내 동일한
  OS 리스(`sched.acquire_worker_lease`, 소유 스레드 한정 재진입)를 잡는다.
  경합 시 모델 호출 없이 거부(CLI 종료코드 4, API 409), run 불변.
  답변은 항상 먼저 영속 저장 후 SAME run을 queued로 전환 —
  waiting-review에 stranded되지 않음. `/api/job/answer` 응답은
  saved/queued/started 플래그를 함께 반환(`job` 키 유지).
- calendar `run-6a243a45` (#431 material_ui 4.0.0 질문): 루틴 감독 결정
  기록됨 — 트리거 미충족(설치 SDK stable 3.44-candidate.0의 material.dart에
  deprecation 0건, #431 코멘트 0건, material_ui 최신 1.7.0은 flutter
  >=3.47.0 요구)으로 코드 변경 없이 재현 증거에서 중단, 3.x 유지.
  동일 run에 답변 저장 + queued(다음 데몬 디스패치가 이어받음).
  재방문 조건: stable 정식 deprecation 또는 #431 수요 발생 시(스캔이 감지).
  nitro #279 Raw Buffer 질문에는 답하지 않음(별개).
- nitro babel `run-fed7e06a`: fix 실패 후 same-run queued(재시도 대기),
  current_job 없음. calendar `run-6a243a45`: answered + queued.
  (2026-10-18 revision16 — 아래 과거 시각 기록은 역사적 사실로 유지)
- nitro babel `run-fed7e06a` (revision22 현재): `external-watch`로
  정착 — `waiting-review`, 동일 run ID·attempts 2·history 보존, 세 번째
  코드 시도 없음. DRAFT 노트는 run artifact로 보관 후 브랜치에서
  로컬 제거 커밋(푸시 없음). nitro slider `run-4b8fd653`은 검증 완료
  그대로 `waiting-review`(attempts 0, 동일 ID) — watch 아님.

- nitro `run-4b8fd653` (slider 5.2.1): 최종 diff는 **yarn.lock 단일 변경**
  (5.2.0→5.2.1, version/resolution/checksum). 구 pin 테스트
  (`sliderDependency.test.ts`, 65행)는 전진 커밋 `647fecf`로 삭제됨.
  review+e2e가 수정 head에 fresh 바인딩, reproduce는 의존성 유지보수
  not-applicable skip. `/api/work` proof=**current**, promotion_ready=true,
  큐 waiting-review verified=true. 과거 "pin 테스트 포함" 초안은
  `*.historical-*`로 보존되고 현행 초안에서 제거됨.
- calendar `run-ef5c1c8e` (intl 0.20.3): 최종 diff **EMPTY**
  (tracked `example/pubspec.lock` 이미 0.20.3, root 범위가 허용, 구 0.19.0
  핀은 git-ignored root lock only). 큐 **cancelled-superseded**
  (사유 기록, run_id 연결 유지, history `cancelled`). review/e2e는
  역사적 stale로 유지, promotion_ready=false — **검증된 업그레이드로
  보이지 않음**. 소스 변경 없으므로 추가 job/review 없음.
- 유지보수 서비스: `dev.openmainty.maintenance` (30분=`StartInterval 1800`,
  `sched daemon-tick --executor muse`, 대시보드 서비스와 분리, 로그
  `~/.openmainty/maintenance.log`). 설치된 plist에 `EnvironmentVariables
  PATH`를 명시함(대시보드 plist의 동작 PATH와 동일 — 기존 `gh`/`muse`/
  `yarn`/`flutter`가 서비스 컨텍스트에서 resolved됨을 실측, `gh exit 127`
  해소, 서비스 컨텍스트 스캔 `scan_ok=true, issues_error=None`).
  tracked 예시는 `examples/launchd/dev.openmainty.maintenance.plist`.
  과거 "PATH 없음" 지적은 해소됨(역사적 기록으로 유지).
- 제어 명령: `./openmainty sched auto --repo X --mode on|off`
  (= `enabled=true` + `execute_enabled`), 대시보드 카드 버튼,
  `POST /api/sched/config`. 실행모드 ON 저장소만 daemon-tick이 다음
  1건을 실행(전역 1워커 + dedup/crash/quota/backoff 유지). OFF면
  읽기전용 스캔만.
- 호스트 조건: Mac 로그인 세션 활성 + 전원 깸 + 네트워크 정상일 때만
  30분 주기가 돈다(수면/오프라인/자격 만료 시 불가 — 정직한 제한 유지).
- 자동 실행 플래그는 UI 최종 승인 게이트
  (`ui-final-acceptance.json` passed:true, Codex 작성) 통과 +
  백엔드 테스트 green 이후에 켠다. 그 전까지 양쪽 모두 OFF(아래 과거
  "OFF 유지" 기록과 일치, 모순 아님).

## 파이프라인 (실제로 동작함)

```
manifest 탐색 → 레지스트리 조회 → 보수적 분류 → main/next 라우팅
  → 스케줄러 스캔(읽기전용) → 큐(dedup) → worktree 실행 → 검증 → 결과 노출
```

## 모듈

- `manifests.py` — 실제 manifest 탐색. npm: `package.json` + `example/package.json`,
  설치핀은 `yarn.lock`(v1/berry, 셀렉터별 매핑+`resolution` 우선, 스코프 유지)/
  `package-lock.json`. pub: `pubspec.yaml` 선언범위 + `pubspec.lock` 설치핀 +
  `environment/sdk`. `file:/workspace:/git+` 등 비레지스트리 스펙은
  `unmanaged`으로 분류되어 레지스트리에 절대 조회하지 않음.
  없는 파일은 "unavailable"로 정직 표기.
- `versions.py` — semver 파싱/범위충족(`^ ~ >= 비교 || 와일드카드`).
  핵심 규칙: **major==0이면 minor 변경도 breaking** (`rn-minor` → `next`).
  patch/none만 `main`, 나머지는 전부 `next`. pre-release는 stable 범위에
  절대 포함되지 않음(npm 규칙). 락이 없을 땐 범위 하한(`floor_of_range`)으로
  비교하므로 `^6.0.0 → 7.0.0` 같은 major도 놓치지 않음.
  모르는 문법은 `None`(미지원)으로, 절대 drift-ok으로 취급 금지.
- `deps.py` — 선언이 없으면 manifest 자동 탐색.
  행: declared/installed/latest, update_kind, lane, branch, reason, source, checked_at.
  SDK(dart-sdk/flutter)는 공식 stable 릴리스 근거와 선언 제약을 대조.
  레지스트리 실패 행은 error로 유지되며 스캔을 healthy로 위장하지 않음.
- `branches.py` — `codex/maint/<topic>` / `codex/next/<topic>`, 로컬 `next`는
  next-lane 항목이 실제로 필요할 때만 생성(푸시 없음, 히스토리 불변).
  기준 ref가 없으면 HEAD 폴백 없이 명시 실패.
  `promotion_readiness`: review done + e2e가 현 커밋에 대해 verified +
  미해결 질문 없음 + 릴리스노트 초안.
- `sched.py` — `<home>/sched/<repo>.json` 영속 상태:
  enabled/interval(기본 1800s)/execute_enabled/last·next_scan/heartbeat/
  current_job/scan_ok/sources/error/backoff/queue/history/last_rows/
  last_issues/issues_error.
  전역 1워커 락은 실행 내내 유지되는 OS advisory flock(`.worker.flock`)이며
  `.worker.lock`의 소유자/pid/heartbeat JSON은 표시용이다. 빈 파일·깨진 메타는
  살아있는 홀더를 빼앗는 근거가 될 수 없고, 크래시 시 OS가 즉시 해제하므로
  TTL 대기가 없다(구 TTL 메타는 살아있는 pid의 fresh heartbeat일 때만 호환
  거부). 실행 중 하트비트 스레드가 heartbeat를 갱신하고, repo별 flock으로
  스캔/설정/워커 갱신 충돌 방지. dedup은 queued/running/blocked/
  **waiting-review** + history/cancelled 전체에 적용, 동일 dep의
  root/example/peer 선언은 한 잡으로 합침(scopes 유지, 최신 target).
  재시도 3회+백오프(`next_retry_at`)이며 uncaught error도 attempts를 증가시켜
  무한 재시도하지 않는다. quota는 backoff 후 같은 run 재개. run.json 신원은
  첫 워커/모델/셸 스텝 **전에** 큐·current_job에 영속되므로 크래시 후에도
  같은 run/worktree/branch/attempts로 재개된다. 락 경합은 queued 유지+60초
  후 재시도(영구 blocked 아님). cancel_requested는 finalize에서 취소로
  확정되며, 실행 중 명령에는 cancel 감시 스레드가 cancel_event로 전파한다.
  일시정지(pause)는 새 작업 시작을 멈추고, 진행 중 작업은 의도적 cancel로만
  중단한다. 서비스 전달 시각은 스캔 시각과 별도로
  `last_dispatch/next_dispatch`(+`.dispatch.json`)에 기록된다.
  `tick()`은 읽기전용 스캔, `daemon_tick()`은 스캔+실행모드ON 저장소의
  다음 1건 실행. `run_due`는 lane/branch/정확 base를 run.json에 영속하고
  이름 있는 feature worktree를 레인 base에서 생성한다. 실행 전 원격 ref는
  fetch로 갱신만 하고(체크아웃·로컬 브랜치 불변) 기존 `origin/next`가 있으면
  그것을 base로 우선 사용한다. 락 일관성은 worktree manifest 선언과
  셀렉터별 락 매핑으로 정확히 대조하며(부분문자열 아님), 락 없음·불일치는
  blocked/재시도 사유이지 성공이 아니다. fixture executor는 파일을 바꾸지
  않으므로 락 증명 대신 명시적 미증명 note를 남긴다.
- `runner.py` — worktree는 base의 이름 있는 브랜치(`-b`, 기존 브랜치면 attach).
  `.git`이 파일인 링크 worktree 체크아웃도 git 경로로 처리하며(조용한 복사
  없음), `node_modules` 등 탈출 심링크는 worktree 안에서만 제거(원본 체크아웃
  절대 불변). 검증은 현 커밋 기준 fresh verified만 인정.
- `events.py` — `<home>/events.jsonl` append-only 타임라인(재시작 후에도 유지).
  깨진 줄은 건너뜀(구 포맷 호환).
- `graph.py` — 저장된 실체로만 구성: repo→dependency(스캔행),
  dependency→queue, queue→run(`run_id`/이슈 매칭), run→branch(repo 범위),
  run→verification(**fresh만**), issue는 `owner/repo#n` 범위+명시 참조만,
  질문은 **현재 대기 중**인 것만. 모든 엣지는 양 끝점 존재+provenance 검증.

## 대시보드 (`serve.py` + `dashboard.html`, 포트 8901 유지)

- 기본 화면 = **관제센터**: 두 저장소 카드(지금 하는 일, 마지막/다음 스캔,
  대기/진행/차단/리뷰대기 수, 최근 결과, 다음 행동), 전역 할 일, 최근 사건,
  유지보수 서비스 상태(설치/PID), 워커 락 소유자. 기존 채팅 상세는 그대로 유지.
- 작업 상세(`/api/work`): trigger/why/증거/파일/브랜치/명령·테스트 결과/
  외부 이슈 링크/차단·질문/승격 준비도/다음 행동.
- 관계 그래프: SVG(프레임워크 없음), 클릭 조사, repo/상태/유형 필터, 범례,
  연결 유지 선택, 빈 상태. dependency/work/run/verification/branch/issue/question.
- 자율 실행 제어: 카드별 **자동실행 켜기/끄기**(확인 대화상자, quota 소모 고지),
  **다음 1건 실행** 버튼. API: `GET /api/sched /api/graph /api/events
  /api/deps/discover /api/work`,
  `POST /api/sched/config(enable+execute_enabled) /api/sched/scan
  /api/sched/run-due /api/sched/daemon /api/sched/cancel`.

## CLI 추가

- `openmainty deps-discover --repo X` — 레지스트리 없이 manifest 목록.
- `openmainty sched {status,enable,disable,scan,tick,daemon-tick,auto,run-due,cancel}`.
  `auto --repo X --mode on|off` = 자율 실행모드. `daemon-tick` = 유지보수
  서비스가 30분마다 도는 것과 동일한 1스텝.

## 실측 증거 (2026-10-17, 공개 레지스트리 + gh)

- nitro: 68개 탐색·락 매핑, 43 drift → coupled dedup 후 큐 40건 +
  이슈 10건 open(`issues: ok`). `react-native 0.86.2 → 0.88.0` rn-minor→next,
  `react 19.2.8 → 19.3.1` minor→next, root/example/peer 동일 dep 1잡으로 합침.
- calendar: 5행, drift 0, `intl 0.19.0 → 0.20.3`은 범위 내지만 설치핀 기준
  minor로 기록(행 유지, 큐 미등록), `dart-sdk` 선언 `>=3.8.0 <4.0.0`이
  stable 3.13.5 인정, `flutter_lints` none. 이슈 1건 open → triage 1건 큐.
  양쪽 `scan_ok: true`.
- 격리 픽스처(git 분기 main/next + fake executor/registry): next레인 실행이
  `codex/next/*` worktree에서 next base로 동작, run에 lane/branch/base 영속,
  재스캔 dedup, 재시작·재시도 동일 run 재개를 테스트로 증명
  (`tests/test_maintain.py` DivergentLaneExecutionTests 등).
- 전체 스위트: `python3 -m unittest discover -s tests` **174건 OK**
  (소켓 바인드 테스트 포함, 호스트에서 실행).

## 수정 증거 (2026-10-18 KST, 2차 리뷰 대응)

- 전역 락: 실행 내내 유지되는 flock + 실행 중 하트비트 스레드. 빈 메타파일을
  살아있는 홀더의 것으로 오인해 빼앗는 경합 제거, 크래시 즉시 해제, 경합 시
  queued 유지+60초 재시도. `GlobalFlockTests` 5건(빈 파일 불가탈취·레이싱 단일
  승자·kill 즉시해제·하트비트 갱신·경합 재큐)으로 증명.
- run 신원: `on_created` 콜백으로 run.json 생성 직후(첫 스텝 전) 큐·current_job에
  영속. 첫 스텝 중 kill 후 재시작이 같은 run/worktree/branch로 재개됨을
  `CrashIdentityTests`로 증명(quota는 실제 muse 경로 포함).
- 락 일관성: 셀렉터별 정확 대조. 부분문자열·락없음 성공 판정을
  `ExactLockTests` 5건으로 차단(부족분은 blocked/재시도).
- 브랜치: `origin/next` 우선, fetch만으로 갱신(체크아웃 불변), `.git` 파일
  체크아웃 git 경로 처리, peer 충돌 시 next행 유지(`PeerBranchTests`).
- 카운트 정직화: `checked`는 실제 의존성만, manifest note는 `warnings`,
  레지스트리 실패는 `registry_errors`, 미지원 체크아웃은 `unsupported`+스캔
  불가로 표기. `tests/test_serve.py` 회귀는 `checked==0, warnings==1`로 수정.
- uncaught error도 attempts 증가+3회 후 blocked, cancel은 finalize에서 확정.
- 전체 스위트(2026-10-18 KST): `python3 -m unittest discover -s tests`
  **192건 OK**(exit 0, 로그 별도 보관).

## 실운영 상태 (이 머신)

- 프로파일 검사 반영됨: nitro `yarn typecheck/test/lint`,
  calendar `flutter analyze/test`. nitro `node_modules` 없음 → node 검사는
  실행 시 환경 실패로 정직 보고됨(워커가 worktree에 설치 후 검증).
- capability 실측: `xcode=true, ios_simulator=true(2대), ios_device=false,
  android_emulator=false`. 디바이스 검사는 미구성 → blocked로 정직 표기.
- 양쪽 스케줄러 등록(30분, 읽기전용: `execute_enabled=false`),
  첫 실스캔 완료·큐 적재됨. 실행 작업은 리뷰어 확인 전까지 미실행.
- 유지보수 서비스 설치·동작 확인됨:
  `dev.openmainty.maintenance` (30분 `daemon-tick --executor muse`,
  대시보드 서비스와 분리, 로그 `~/.openmainty/maintenance.log`).
  실행모드 OFF이므로 현재는 스캔만 수행.
- 대시보드 서비스 재시작됨(새 UI/API 로드, 8901 유지).
  실행은 `./openmainty sched run-due --repo X --executor muse` 로만 (구독 로그인 유지).
  자율 실행을 켜려면 리뷰어 승인 후
  `./openmainty sched auto --repo X --mode on` (또는 대시보드 버튼).
- 병합/릴리스/퍼블리시/공개댓글은 명시적 승인 전까지 금지.

## 정직한 제한

- 24/7 주장은 유지보수 서비스 설치·동작 확인 후에만 가능(머신 수면/오프라인·자격 만료 시 불가).
  현재 서비스는 설치됨이나 실행모드 OFF → 스캔만 자동, 실행은 수동 승인.
- e2E/디바이스 검사는 해당 skill + 실기기가 있을 때만; 컴파일 통과를 런타임 통과로 주장 금지.
- 테스트 2건은 요구된 계약 변경에 맞춰 갱신함(리뷰어 지시 우선):
  `tests/test_runner_workdir.py`는 심링크 공유 금지에 맞춰 격리 테스트로 교체.
  `tests/test_serve.py`의 watch checked 기대값은 manifest note를 checked로
  세던 오류를 바로잡아 `checked==0, warnings==1, unsupported==True`로 수정 —
  note 1건을 성공 검사로 둔갑시키지 않는다.

## 수정 증거 (2026-10-18 KST, 3차: 소스 검증 신원)

- 결함(Codex가 TEMP 실제 git 저장소로 재현): tracked `a.txt`를 고쳐도
  `runner.work_commit`은 같은 HEAD를 반환. `verifiedCommits`/승격 판정/
  그래프 green이 서로 다른 dirty 소스를 보증하는 셈이었다.
- 지문(`runner.source_snapshot`): HEAD와 별개 필드로 exact git HEAD를
  유지하면서, tracked staged/unstaged 작업트리 바이트 + 관련 untracked
  소스에 대한 sha256을 묶는다. git ignore를 존중하고
  node_modules/build 등 생성물·캐시는 걷지 않는다. non-git 픽스처는 같은
  방식으로 가시 트리를 해시한다. dirty↔commit 동일 바이트는 동일 지문.
- 바인딩: 검증 통과 시점의 스냅샷을 `verifiedFingerprints`에 기록하고
  `workTreeFingerprint`를 갱신. 실행 시작/resume마다 fresh 스냅샷 후
  `invalidate_stale_verifications`가 커밋·지문 불일치를 pending으로 되돌린다
  (HEAD 동일해도 무효화). 검사 이후 모델·생성물 변경은 다음 resume에서
  반드시 재검증된다.
- 로컬 work 커밋(`maybe_commit_worktree`): 이름 있는 스케줄러 feature
  worktree에서만, 해당 run의 worktree 안에서만, fix/review 경계에서
  `git add -u` + 관련 untracked 소스만 `git add` 후 로컬 커밋. base/head는
  별개 필드로 유지. push/merge/rebase/force/히스토리 재작성은 없음.
  무명(detached/대화형) 실행·구 run·사용자 체크아웃은 절대 커밋하지 않는다.
- 레거시 정직화: 지문 증거 없는 done 단계는 `legacy`(역사적 기록)로만 표기.
  그래프 verified 노드·승격 판정에서 제외. `run-40857b36` 같은 과거 실행은
  HEAD 동일성을 현재 검증으로 둔갑시키지 않는다.
- 승격 기준 강화(`branches.promotion_readiness`): review/e2e가 현 소스에
  fresh 바인딩이어야 하며, next 레인·breaking 종류는 typecheck/lint만으로
  불가 — unit/build/native-runtime 중 하나 이상의 실제 실행 범위가 있어야
  하고, 없으면 missing coverage로 보고한다.
- `/api/work` 확충(기존 키 호환 유지): `changed_files(+total/source)`는
  fix/review.diffstat.txt 파싱(없을 때만 base 대비 live worktree diff,
  절대 창작 없음), `evidence_files`(저장 파일·크기·종류),
  `verification`(셸 실명령·scopes·model/shell 구분·증명 상태),
  `source`(base/head/지문/proof), `outcome`(triage 마커·차단 사유·
  summary.json 계약이 있을 때만 요약, UI용 렌더를 위한 모델 호출 없음),
  `details`(단계별 raw 디버그). 실측: `run-40857b36`은 변경파일 11건,
  e2e=`yarn typecheck` 단일(types-only, runtime 아님), proof=legacy로 표시.
- 테스트: 신규 `tests/test_source_identity.py` 13건(실제 git 저장소로
  tracked 수정·untracked 추가·ignore/캐시 제외·HEAD 동일·리뷰어 수정
  무효화·무변경 유지·feature 로컬 커밋 base/head 분리·resume 재실행·
  레거시 비green·typecheck-only 승격 불가·`/api/work` 근거).
  HEAD 전용이던 기존 3건은 강한 계약으로 갱신하고 사유를 주석에 명시
  (`test_state.py` 무효화, `test_maintain.py` 승격준비·graph stale).
  약화를 위한 테스트 수정은 없음.
- 전체 스위트(2026-10-18 KST): `python3 -m unittest discover -s tests`
  **205건 중 204건 통과**. 1건 실패(`test_serve.py`
  `test_html_ids_resolve`)는 다른 작업자가 작성 중인 untracked
  `dashboard.html`의 id 불일치로, 본 변경과 무관한 기존 결함이다(해당 파일
  쓰기 금지 범위라 손대지 않음, 테스트도 약화하지 않음).
- 자동 실행은 계속 OFF(Codex 최종 리뷰까지). 대시보드 에이전트만 재시작해
  새 `/api/work` 필드를 노출하고, 스케줄러·프로파일 설정은 손대지 않음.

## 남은 간격 (3차까지)

- `test_html_ids_resolve` 실패 해소는 UI 작업자 범위(`dashboard.html` id
  정합). 본 작업에서 수정하지 않음.
- worktree 밖에서 run worktree를 직접 고친 경우, 다음 실행/resume의 fresh
  스냅샷 시점에 stale이 확정된다(읽기 경로인 그래프·승격·`/api/work`는
  마지막 기록 스냅샷 기준으로만 판정). run worktree는 실행 소유이므로 정상
  경로에서는 발생하지 않는다.
- 완전히 새로운 종류의 breaking 변경에 대한 필요 검증 범위 판정은 e2e
  실명령 분류(types/lint/unit/build/native-runtime)에 의존한다. 프로파일에
  등록되지 않은 검증은 계속 missing coverage로 보고된다.

## 수정 증거 (2026-10-18 KST, 4차: workspace 식별·지정 실행·읽기시점 증명)

- Gate 1 (self-workspace 오탐, 실측 후 수정): example
  `react-native-nitro-sound: "*"`가 yarn berry 락에서
  `react-native-nitro-sound@workspace:.` (`0.0.0-use.local`)로 해결됨을
  실제 manifest/lock으로 확인(root `workspaces: ["example"]`,
  `packageManager yarn@4.18.0`). 선언 텍스트가 아니라 락 verdict가
  로컬 정체성을 증명한다. `manifests._parse_yarn_lock`이 셀렉터별
  `by_resolution`을 보존하고, `resolution_for`/
  `local_resolution_reason`으로 판정한다. workspace/file/link/portal/
  patch 해결은 `deps`에서 unmanaged 행으로 기록한다(레지스트리 미조회·
  drift false·branch None, `lock_resolution` provenance 유지, 스캔 큐
  등록 불가). `*`가 `npm:x.y.z`로 해결되면 그대로 외부 취급하므로
  와일드카드를 맹목적 로컬로 보지 않으며, 셀렉터별 버전 분리도 유지한다.
  package-lock의 `"link": true`도 local resolution으로 기록한다.
  재스캔 실측: self 행은 latest None·unmanaged·lane main으로 정정, 큐에
  self 항목 없음. 기존 큐 sweep 결과 취소 대상 0건이었으므로(drift=false라
  큐에 든 적 없음) 비파괴 정리는 코드 경로로만 증명한다. 양쪽
  `scan_ok: true`, 실행모드는 계속 OFF.
- Gate 2 (지정 실행): `sched.run_due(repo, executor, model=None,
  key=None)` — key 없으면 기존 Next1 그대로. key가 있으면 큐 실체와
  대조해 정확히 그 항목만 실행한다. lane/branch/target은 저장된 항목에서만
  오고 payload의 target/branch는 무시한다. unknown/history-종료/
  cancelled/선언제거·로컬전환·이미적용(non-queued·backoff·paused 포함)은
  reason+status+key로 거부하며 다음 작업으로 절대 폴백하지 않는다.
  실행 직전 `_recheck_applicability`가 로컬 manifest+lock으로 증명된
  stale만 cancelled+reason+history+event로 비파괴 정리한다(네트워크·쓰기
  없음, 입증 불가면 실행 가능 유지). `api_sched_run_due`에 optional
  `key`를 노출하고, CLI `sched run-due --key`를 전달한다.
  `cancel(repo, key, reason=None)`은 사유·history를 남긴다.
- 읽기시점 증명: `runner.fresh_fingerprint(state)`는 읽기전용이다(저장·
  사용자파일 변경 없음). `store.verification_status`는 `USE_STORED`
  기본 + 명시 None을 unknown(미검증)으로 구분한다.
  `graph.build`·`api_work`·`promotion_readiness`는 읽기 시점의 fresh
  지문으로 검증하므로 외부 수정이 다음 resume 전까지 CURRENT로 둔갑하지
  않는다(읽기 대상은 verified 후보 run으로 제한). worktree를 읽을 수
  없으면 unknown, 레거시는 legacy 유지. 무효화 책임은 기존대로
  execute/resume 경로에 있다.
- 테스트(신규 16건, 네트워크 없음): `tests/test_deps.py`
  WorkspaceLockTests 3건(berry 락 픽스처·self 미조회·외부 `*` 유지·
  셀렉터 분리), `tests/test_maintain.py` KeyedRunTests 11건(2개 distinct
  proposal 정확 지정·5종 거부 모두 fallback 없음·stale 4종 취소·API
  payload 무시), `tests/test_source_identity.py`
  ReadTimeValidationTests 2건(실제 git: 수정 전 current→수정 후 stale,
  run.json·사용자 체크아웃 무변경 증명·worktree 삭제 시 unknown).
  기존 13건 유지(총 15건). `test_no_stale_verified...`는 저장값 변조
  대신 실제 바이트 수정으로 강화하고 수정 전 green 비진공 assert를 추가.
- 전체 스위트: `python3 -m unittest discover -s tests` **221건 OK**
  (exit 0). `test_html_ids_resolve`는 UI 작업자의 `dashboard.html`
  수정으로 해소되어 본 범위에서 손대지 않았다.

## 남은 간격 (4차 이후)

- no-key Next1 경로는 명세대로 기존 동작을 유지하므로 실행 전 로컬
  재확인을 하지 않는다. stale 의심 항목은 key 지정 실행 또는 다음 스캔의
  dedup/refresh가 처리한다. → **5차에서 해소**: no-key 경로도 실행 전
  proven-stale head를 bounded loop로 supersede(사유 기록 후 취소)하고
  다음 actionable 항목을 실행한다. 모두 stale이면 실행 없이 사유 보고.
  keyed는 기존대로 no-fallback 거부.
- keyed 재확인은 로컬 manifest/lock 범위이며 registry latest 이동은 다음
  스캔이 담당한다. (5차도 동일. 변경 없음)
- 그래프의 fresh 읽기는 verified 후보 run으로 제한했으나 run이 많을 때
  git 호출 비용이 있다. (5차도 동일. 변경 없음)
- 자동 실행은 계속 OFF(Codex 최종 리뷰까지). 병합/릴리스/퍼블리시/
  공개댓글은 명시적 승인 전까지 금지. (5차도 동일. 변경 없음)

## 5차 correctness revision (2026-10-18, Muse Spark1.3)

최종 runtime gates 파일의 모든 항목을 백엔드 범위에서 해소. UI
(`dashboard.html`/docsUX/UI 계약 assert)는 UI 작업자 소유이므로 손대지
않았다. 자동 실행 플래그는 양쪽 repo 모두 OFF 유지.

- **P0 리뷰 스코프**: `runner.review_scope_artifact()`가 base..HEAD +
  dirty/untracked 나머지를 `review.scope.json`/`review.diff.txt`로
  저장하고, 리뷰 프롬프트는 이 스코프를 전달한다. bare `git diff`가
  비어 있어도 리뷰어는 실제 변경(base/head/지문/경로)을 받는다.
  apply-review 후에는 새 지문 기준으로 기존 검증을 무효화하고 review를
  재바인딩한다. 테스트: 실제 git 커밋 픽스처에서 bare diff empty를
  먼저 증명한 뒤 스코프에 변경행/base/head가 들어있음을 검증.
- **P0 이슈 본문**: `cli.fetch_issue_content()`가 실행 시점에 `gh issue
  view --json number,title,body,state,url`로 읽고 provenance/fetched_at을
  기록한다. 본문은 untrusted로 구분선과 함께 전달된다. 읽기 실패는
  재시도(retry)로 연기하고, CLOSED 등은 취소한다. title-only fix를
  날조하지 않는다. 공개 쓰기는 없다.
- **P0 스캔 실패 정직성**: `cli._open_issues()`가 gh exit!=0/비JSON에
  raise한다. 스케줄러는 기존 except 경로로 `scan_ok=false`,
  `issues_error`, `last_issues` 유지를 기록한다. `cmd_watch`/serve
  호출자는 skip 출력/빈 목록으로 대응한다. 회귀 테스트는 `run_cmd`
  mock로 nonzero/비JSON을 직접 재현한다.
- **P1 triage**: 프롬프트가 `DISPOSITION:` 선행 행을 강제하고,
  `planner.parse_triage_disposition()`이 DUPLICATE/INFO-NEEDED/
  ACTIONABLE/UNKNOWN을 구조화한다. DUPLICATE는 코드 변경 없이
  `duplicate:` 대기, INFO-NEEDED는 `question:` 블록으로 동일 run
  identity에서 중단한다. dep-update run은 reproduce를 "no upstream
  bug"로 done 처리하고 intent/target/scopes를 유지한다.
- **P1 headless 호출**: `muse.build_cmd()`에 `--approval-mode never`와
  `--trust-workspace`를 추가했다. 대상은 runner가 격리한 run 소유
  worktree이며, 프롬프트의 외부 목적지 금지는 그대로다. 지원 모델만
  사용하고 자격증명을 출력하지 않는다.
- **지식 참조**: 양쪽 등록 프로필의 `knowledge: ["AGENTS.md"]`가 실제
  체크아웃에 존재함을 확인했다( nitro-sound는
  `.claude/commands/upgrade-deps.md`도 존재). 존재하지 않는 경로를
  새로 만들지 않았다. 모든 worker 프롬프트는 run context의 knowledge
  목록을 전달한다.
- **P1 fresh base**: fetch는 `git fetch origin --prune` 전체로 변경해
  origin/next 부재를 전체 실패로 취급하지 않는다(두 실제 repo 모두
  origin/next 없음). main 레인은 freshly fetched `origin/<base>`를
  우선하고, next 레인은 origin/next > next > origin/<base> 순으로
  선택한다. 사용자 체크아웃을 checkout/pull하지 않으며, 기존 next
  분기는 preserved + behind/ahead만 기록한다. 기존 run은 기록된 base를
  그대로 resume한다. offline은 run evidence에 fallback으로 기록된다.
- **Lock refresh**: 선언 범위가 latest를 이미 허용하는데 lock이
  뒤처지면 `drift=false`를 유지하되 `outdated=true`,
  `update_kind=lock-refresh`로 명시하고 스케줄러가 큐에 넣는다.
  0.x minor는 기존 route대로 next 레인. 테스트: 구lock 제안됨·최신
  설치 no-op·unmanaged 제외·실행 후 정확 target lock.
- **컨텍스트 계약**: 모든 단계 프롬프트에 lane/branch/base_ref/
  base_commit/task_kind/target/scopes/knowledge의 불변 run context가
  들어가고, analyze/fix는 원문 body(untrusted 구분)도 받는다.
  리뷰어는 profile main이 아니라 기록된 base를 검토한다.
- **참조 메타데이터/캐시**: `refs.py`가 `gh api repos/{gh}/issues/{n}`
  (PR은 `pull_request` 키로 구분)로 kind/title/state/url을 읽어
  `<home>/refs/`에 24h TTL로 캐시한다. 저장값 우선, 실패 시 stale
  명시 제공, 미보관+실패는 `unknown`+error. 모델 추측 금지.
- **로컬 diff 계약**: `api_work`에 기존 키를 유지한 채 `sourceChanges`
  를 추가했고, `GET /api/work/changes?run=`와
  `GET /api/refs?repo=&numbers=`를 신설했다. 미발행 로컬 커밋의 remote
  URL은 절대 생성하지 않는다. 상세 키 계약은
  `/tmp/openmainty-supervision-20261018/core-ui-contract.txt`에 있다.
- 테스트: `tests/test_core5.py` 28건(네트워크 없음, 실제 git 픽스처
  포함). 전체 스위트는 하단 참조.
- nitro-sound-workflows 스킬은 Codex가 이미 검토한 repo별 유지보수
  절차용이며, 제품 UI에 그 지침을 복사하지 않았다. 실제 bounded
  유지보수 실행은 별도 runtime followup에서 두 auto 플래그를 켠 뒤에.

## 6차 correctness revision (2026-10-18, Muse Spark1.3, 백엔드 범위)

Codex 독립 재현 2건(`post-core5-review-pending.txt`,
`duplicate-resume-reproduction.txt`)을 백엔드에서 해소. UI
(`dashboard.html`/docsUX/UI 계약 assert)는 UI4 소유이므로 손대지
않았다. 자동 실행 플래그는 양쪽 repo 모두 OFF 유지.

- **P0 durable triage disposition** (`runner.py`): triage verdict를
  `run.disposition {kind,detail,ref,at}`로 영속화. DUPLICATE/
  INFO-NEEDED/UNKNOWN은 `resume_gate()`가 모든 진입점(direct
  `execute`, SAME-run resume, `cmd_resume`, 스케줄러 retry/daemon,
  `_drive_fake`)에서 worker 호출 전에 차단한다. 동일 상태 resume은
  호출 0건·반환 False·`waitReason` 유지(재현 증거와 대조 검증).
  UNKNOWN/무형식 verdict는 ACTIONABLE으로 간주하지 않고
  `question:` 블록. DUPLICATE는 terminal(steps는 triage-done
  나머지 pending, 전체 green 금지). `record_answer`가 WAITING
  disposition을 해제해 동일 identity로 resume한다.
- **P0 스케줄러 정산** (`sched.py`): `_resumable()`이 duplicate/
  waiting을 제외. `_execute_item`은 duplicate prev-run을 fork 없이
  `no-code` finalize로 종료하고, 실행 후 duplicate/waiting으로 끝난
  run을 `failed-retry`로 붕괴시키지 않는다(`_settle_waiting_or_nocode`).
  `no-code` queue outcome: waiting-review + verified=false + note +
  history `no-code` + event `run-no-code`, attempts/backoff 미소모.
  scan은 terminal duplicate issue를 재queue하지 않는다.
  FakeExecutor 기본 triage 출력에 ACTIONABLE verdict를 포함(프롬프트를
  따르는 worker를 가장하므로; 명시적 무verdict 스크립트는 여전히
  UNKNOWN 블록).
- **P0 inspectable diff** (`serve.py`): `sourceChanges`가 live
  worktree에서 committed(base..HEAD) + staged(`--cached`) + unstaged
  + bounded untracked source content를 섹션 헤더와 함께 제공한다.
  기존 키 전부 유지, `liveHead`/`headMatch`로 기록 HEAD와 구분,
  `diffCommitted/diffStaged/diffUnstaged`, `untrackedContents`(20개·
  3000자·30000자 bound, 바이너리 제외), `untrackedSkipped`,
  `availability` live|planned|historical|unavailable,
  `patchSource`, `error` 추가. worktree 부재 시 저장 패치는 명시적
  historical로만, 그 외는 planned 거짓말 없이 unavailable. collapsed
  `dir/` untracked도 noise 필터 적용. 미발행 커밋 remote URL 생성
  없음(`localOnly`, commit_url 없음). 상세 키 계약은 supervision
  `core-ui-contract.txt` §1·§6 + CORE6 AMENDMENT.
- **refs 캐시 정정** (`refs.py`): 양의 정수 issue ID만 fetch/캐시하고
  나머지는 무네트워크 invalid 항목. 미보관 실패는 bounded negative
  캐시(`next_retry_at` 900s)로 offline poll이 gh를 hammer하지 않음.
  stale refresh 실패는 300s quiet window 후 재시도. `fresh`는 성공
  후 TTL 내/직접 fetch만. `stale/last_success_at/last_attempt_at/
  next_retry_at/failures` 명시, gh read 20s bound. 수동 refresh는
  캐시 파일 삭제.
- 테스트: `tests/test_core5.py`에 DuplicateResumeTests 6건(초기
  disposition·동일-run resume 무호출·CLI 게이트·UNKNOWN 블록·
  미응답 유지·응답 후 동일 identity resume),
  SchedDispositionTests 3건(실제 `run_due` duplicate no-code/
  question 대기·`_drive_fake` resume 무호출),
  SourceChangesDirtyTests 4건(실제 git committed+staged+unstaged+
  untracked·base==HEAD dirty·historical·unavailable),
  RefsNegativeCacheTests 4건 추가. 총 45건 통과.

## 7차 correctness revision (2026-10-18, Muse Spark1.3, 그래프 접지)

Codex `graph-trace-review-pending.txt` 2건 + `source-changes-path-review.txt`
1건을 백엔드에서 해소. UI(`dashboard.html`/docsUX/UI 테스트)는 UI5
소유이므로 손대지 않았다. 자동 실행 플래그는 양쪽 repo 모두 OFF 유지,
추가 GH fetch 없음(그래프 poll은 영속 캐시·로컬 ref만 읽음).

- **실제 maintenance trace 그래프** (`graph.py`): run/queue-owned 숫자
  issue가 repo-scoped issue 노드(`issue:<slug>#<n>`)를 만들고
  `about` 간선 issue→run/work로 연결한다. 동일 repo+번호는
  run/queue/chat/text 출처와 무관하게 1개 노드로 dedup되고, 다른
  repo의 같은 번호는 분리된다. `dep-xxx` 등 synthetic id는 issue가
  아니다. 노드 라벨은 실제 저장 title이主, `technical_label`이 기존
  id 표기(`slug#n`, `run-id #issue`)를 유지한다(구 키
  id/type/label/status/detail 전부 유지, 추가 키만 부여).
- **영속 chat 근거** (`graph.py` + `chat.session_card`): 저장된 세션의
  owned 숫자 issue와 `related` 명시 참조가 `mentions` 간선(절대
  fixes 아님)으로 연결된다. 출처는 실제 `source_chat` id +
  provenance. 예: chat-766(답글 초안)이 #774/#832/#836을 언급하면
  766→774/832/836 `mentions` 간선이 생긴다. 제목·kind·URL은 영속
  refs 캐시에 있을 때만(없으면 `object_kind: unknown`, 빈 문자열 —
  invent 금지). 그래프 경로는 `refs.lookup`을 호출하지 않으므로
  poll당 GH/네트워크 0건이다.
- **planned vs created 브랜치** (`graph.py`): 스캔 라우팅만으로는
  `planned`(생성 주장 금지). run이 실제 기록한 브랜치는 `created`로
  승격되며, 먼저 들어온 planned 메타가 `add()`에 동결되지 않는다
  (upsert가 생성으로 갱신). `exists`는 repo당 1회 읽은 로컬
  `git show-ref` 대조(true|false, 체크아웃 불능 시 null +
  `unknown`). 미발행 로컬 브랜치에 GitHub URL을 만들지 않는다.
- **triage terminal 상태** (`graph.py` `_run_status`): DUPLICATE
  disposition/`duplicate:` 대기는 `duplicate`(미사용 pending 단계가
  많아도 active로 영원히 렌더하지 않음). INFO-NEEDED/UNKNOWN은
  `waiting`. 저장 history는 여전히 legacy로만 렌더한다.
- **live Changes 실제 경로** (`serve.py`): live `fileDiffs`가
  `git diff --stat` 약어(`...` truncation + bar 문자 계수) 대신
  `git diff --numstat`로 전체 상대경로 + 실제 add/del 카운트를
  제공한다(committed/staged/unstaged 3구간 + `_changed_files` live
  fallback). 저장된 historical diffstat 파서는 그대로 두어
  historical provenance를 현재 live로 위장하지 않는다. 리네임은
  new side, 바이너리는 0/0, 공백·deep 경로 보존.
- 테스트: `tests/test_graph_grounding.py` 16건(자체 숫자 issue→
  run/queue `about`·dedup·레포 분리·synthetic 제외·chat 766형
  `mentions`+캐시 kind/title/URL·미캐시 unknown·fixes invented
  없음·네트워크 호출 차단 assert·planned/created/승격/unknown·
  duplicate/waiting 상태·numstat 단위+실제 git deep-path fixture).
  네트워크 없음. 기존 스위트 미약화 없음(test_core5 45건,
  test_serve 46건 포함 전부 통과 — 하단 전체 로그 참조).

## 8차 correctness revision (2026-10-18, Muse Spark1.3, 파일별 패치+triage 정정)

Codex `final-work-browser-findings.txt` 2·3번을 백엔드에서 해소.
UI(`dashboard.html`/docsUX/UI 테스트)는 UI7·UI8 소유이므로 손대지
않았다. 자동 실행 플래그는 양쪽 repo 모두 OFF 유지. 수동 runtime
worker(run-4b8fd653)는 untouched.

- **P0 triage 오분류 정정** (`serve.py` `_run_outcome`): 기존
  first-keyword regex가 `##DUPLICATE` 헤더어만 보고 DUPLICATE를
  반환하던 문제를 해소. 권한 순서: durable
  `state.disposition.kind` → triage log의 명시적 `DISPOSITION:` 행
  → 엄격한 legacy positive(헤더는 verdict가 아님; 정확히 1개
  positive section만 인정, bare `KIND: detail` 행은 affirmative
  detail일 때만, DUPLICATE는 `#N` 지명 필수) → 그 외 unknown
  (None). run-40857b36 로그(No known duplicate/None/Yes ACTIONABLE)
  는 ACTIONABLE로 정정. 새 additive 키 `outcome.triageSource`
  (disposition|disposition-line|legacy-positive|unknown|none).
  malformed DISPOSITION 행은 unknown(실행도 UNKNOWN 블록과 일치).
  읽기 전용 — historical run을 mutate하지 않음.
- **P0 파일별 lazy patch** (`serve.py`): `GET
  /api/work/changes?run=<id>&path=<exact relative path>` →
  `{run, sourceChanges, filePatch}`. run-only 응답은 backward
  compatible(`filePatch` null). `filePatch`는 정확히 선택된 변경
  파일의 committed/staged/unstaged/untracked 섹션(각각
  30000/15000/15000 cap, 전체 60000, `capped` 명시)과 기존 형식의
  `untrackedContents`(파일별 30000자, aggregate cap과 무관 — cap에
  잘린 마지막 파일도 전체 조회 가능)를 반환한다. 미검증/탈출/
  symlink-escape는 400/404 + reason, 절대 다른 파일로 fallback
  하지 않는다. 안전한 git 인자 리스트(`-- <path>`), 임의 파일
  리더 아님. worktree 부재 시 저장 패치의 정확 섹션만
  historical로, 없으면 파일별 unavailable(never planned). aggregate
  untracked 리더도 symlink를 read-through하지 않음. 소스 쓰기·발행
  없음, stdlib only. 상세 스키마는 supervision
  `core-ui-contract.txt` CORE8 IMPLEMENTATION.
- 테스트: `tests/test_core5.py`에 FilePatchTests 7건(aggregate-cap
  대비 선택-마지막-파일 전체·untracked 정확 파일·동일 파일
  staged+unstaged 분리·unknown/traversal/absolute/symlink 거부 및
  비밀 유출 없음·공백 deep 경로 + 실제 numstat 카운트·historical
  정확 섹션/diffstat-only unavailable/unknown 404),
  OutcomeTriageTests 9건(disposition 양방향 우선·run-381 legacy
  텍스트·전부 부정/모호 unknown·#N 지명 duplicate·DISPOSITION 행
  우선·malformed unknown·bare `ACTIONABLE: bump` 호환·로그 없음
  none·run.json 바이트 동일 비변이). 전체 317건 통과.

## runtime revision18 최종 상태 (2026-10-18, Muse Spark1.3 — 아래는 현재 상태만, 과거 기록은 위 보존)

- 자동 실행: 양쪽 repo 모두 ON 유지(`enabled=true` +
  `execute_enabled=true`, 30분 주기 `interval_s=1800`,
  `dev.openmainty.maintenance`). 본 작업에서 플래그·큐·서비스를
  변경하지 않음. 병합/릴리스/퍼블리시/공개댓글 금지 유지.
- 현재 작업: calendar `run-6a243a45`(#431)는 동일 ID로 답변 저장 +
  queued(attempts 1, 재시도 시각 경과 — 다음 daemon-tick이 이어받음).
  nitro babel `run-fed7e06a`(@babel/core 8.0.7)는 fix 실패 후 동일
  run queued + backoff(attempts 1, run_id 보존). 양쪽 `current_job`
  null, 유지보수 데몬 idle(최종 exit 0). 실행 중 워커를 죽이거나
  별도 작업을 실행하지 않음.
- Calendar #431 routine permission: 재질문 대상이 아니라 저장된
  조건부 지침이다. `run-6a243a45` 답변에 영속 기록됨 — 코드 변경
  없이 재현 증거에서 중단, 3.x 유지. 재방문 조건: stable 정식
  deprecation 또는 #431 수요 발생(스캔이 감지). 근거는 Root 독립
  확인 공식 문서(`calendar431-official-evidence.txt`:
  docs.flutter.dev, 2026-09-29 갱신, Flutter 3.47 기준 formal
  deprecation은 upcoming) + 설치 SDK 실측(3.44-candidate.0,
  material.dart deprecation 0건) + #431 코멘트 0건. 로컬 SDK만으로
  최신 upstream을 단정하지 않음. nitro #279 Raw Buffer 질문에는
  요구사항을 꾸미지 않고 답하지 않음.
- Nitro Babel8 분류(읽기 전용 확인, 소스 수정 없음): 정상적인
  호환성/업그레이드 검토 대기이다. fix 실패 사유는 툴체인
  하드커플링(`@react-native/babel-preset@0.86.2` 등 Babel 7 종속이
  Babel 8 대응 릴리스를 내놓을 때까지 재시도 불가) — 앱이 실행을
  못 하는 오류가 아니다. 과장 없이 기록하고 동일 ID·backoff 보존.
  정해진 자동 실행과 감독 작업이 이어간다.
- 중첩 리스 회귀 증거: runtime16 일반 경로 11건 + full 363건이
  green이었으나 Root 독립 프로브에서 실제 재현 실패(격리 HOME,
  acquire 2회 → inner release 1회 후 별도 프로세스가 ACQUIRED,
  정답은 BUSY). 원인: `acquire_worker_lease()`가 소유 스레드
  재진입 시 토큰만 반환하고 깊이를 세지 않음. 수정은 최소 카운팅
  fix(`sched.py`: 재진입 시 기존 토큰을 한 번 더 push —
  outer release 때만 OS flock/heartbeat 해제, 타 스레드·타
  프로세스 거부는 그대로). `tests/test_worker_lease.py`에
  `test_nested_release_keeps_lease_until_outer` 추가(격리 HOME:
  outer+inner 획득 → inner 해제 → 별도 프로세스 BUSY → outer 해제
  → 별도 프로세스 ACQUIRED; 구 코드에서 FAIL 확인 후 fix에서
  PASS). 집중 12건 OK, 전체 **364건 OK**(61.3s, 실측 exit 0,
  파이프 마스킹 없음, 로그 `runtime18-fullsuite.log`). UI17은
  종료(focused UI + node syntax green) — UI 소스·테스트 변경 없음.
- 대시보드: 기존 라벨·포트 유지(`dev.openmainty.dashboard`,
  :8901)하며 서비스만 재시작해 새 API 잠금 경계 로드(구 pid
  56080 → 신 pid 82584, `/api/sched`·`/api/work/changes` 200
  확인). 유지보수 데몬은 손대지 않음.

## runtime revision22 최종 상태 (2026-10-18, Muse Spark1.3 — Codex 리뷰 전용)

- P0 데드락 수정(`src/openmainty/sched.py` `scan()`): `locked(repo)`
  안에서 `check_repo_watches()`를 호출하던 중첩 flock 제거. watch
  관측/정산은 뮤텍스 밖에서, 마지막 bookkeeping은 fresh load 후
  스칼라 필드만 저장(큐 덮어쓰기 없음). `check_repo_watches`
  docstring에 재진입 금지 명시. 인터프로세스 flock 유지, 우회 없음.
- 회귀 테스트(`tests/test_maintain.py` `ScanWatchDeadlockTests`):
  fixture+scan+가짜 실행+watch 정착+실제 `daemon_tick` 전체를
  서브프로세스에서 10초 바운드로 실행. 구 코드(재인입)에서 10초
  타임아웃 FAIL 확인 후 fix에서 PASS(0.3초). repo 뮤텍스는
  모킹하지 않음(레지스트리/이슈 조회만 fixture).
- 리뷰 false-green 수정(`src/openmainty/runner.py` `run_review`):
  초기 리뷰어·fresh 재리뷰어 모두 명시적 clean verdict 요구
  (`REVIEW-VERDICT: CLEAN` 신규 마커 또는 기존 `VALID: none`/
  `no VALID findings` — 보수적 유지). 빈/unknown/거부/검사불가/
  모순 텍스트는 정직 FAIL. 구체적 VALID finding이 항상 우선.
  성공 시 reviewer/apply/verify 3개 usage + 3세션 command +
  증거 5종 기록(verify usage 유실 수정). 프롬프트에 마커 지시 추가
  (`src/openmainty/planner.py`). `FakeExecutor` 기본 텍스트를
  계약에 충실하게(리뷰 clean verdict, apply APPLIED 마커) —
  명시적 스크립트 edge case는 그대로 FAIL.
- 행동 테스트(`tests/test_review_findings.py`
  `RunReviewUnknownVerdictTests` 8건): root-runtime21 probe 그대로
  (VALID finding + APPLIED 무수정 + unknown verify → FAIL, 소스
  buggy 유지), 첫 리뷰 empty/unknown/거부 FAIL, quoted VALID:none
  옆 실제 finding FAIL, 실제 수정+마커 clean JSONL PASS, 성공 시
  usage 3종·command·증거 확인, SKIPPED 무수정+unknown verify FAIL.
  기존 17건 포함 25건 OK. Python 3.9에서도 25건 OK.
- Python 3.9 floor 수정: `runner.py` 713행 PEP701 멀티라인
  f-string을 3.9 호환 형태로 분할(선언 `requires-python >=3.9`).
  `/usr/bin/python3 -m compileall` OK, 22개 모듈 import OK(3.9.6).
- watch 입력 수정(`sched.py` `observe_watch_inputs`): baseline이
  `manager:id` 키로 선언한 패키지에 item dep 평문 중복 관측 제거
  (`test_explicit_manager_id_keys` FAIL → PASS).
- flock 테스트 2건 환경 수정(`tests/test_maintain.py`): 홀더
  서브프로세스를 `python3`(PATH 제거 시 Xcode 3.9 — 현 소스
  파싱 불가) 대신 `sys.executable`로 실행. 테스트 전용, 소스
  변경 없음.
- 대시보드 파서 수정 1자(`src/openmainty/dashboard.html`
  `depActionFor` 닫는 괄호 누락 → node syntax 2건 PASS) +
  `isExternalWatch` 추출 목록 추가(`tests/test_work_ui_logic.py`,
  10건 OK). 레이아웃·문구 변경 없음, 우회 실행 없음 유지.
- 설치 경로 테스트 1건 fixture 정합화
  (`tests/test_install_path.py` `_InstallingFakeExecutor`: exit-0
  설치는 node_modules 실물 생성 — 소스 정직 검증과 일치).
- 전체 **476건 중 474건 OK**(70.1초, 실측 exit 코드, 로그
  `/tmp/fullsuite-test.log`). 사전부터 남은 2건은 정직 기록:
  (1) `test_manager_detection` — package.json+pubspec 공존 시
  선행순위 테스트(flutter 기대) vs 소스(npm 우선) 불일치,
  제품 판단 필요로 scope 외 보존; (2)
  `test_install_and_check_in_isolated_worktree` — 실제 npm이
  무의존 패키지에 "up to date"로 node_modules 미생성(npm 버전
  동작), 환경 이슈. 둘 다 본 수정과 무관.
- 실운영 복구: 데드락 데몬 25702(35분 wedge, current_job null,
  모델 자식 없음) → 기존 `dev.openmainty.maintenance` 라벨
  `kickstart -k` 재시작(신규 tick ~195초 완료, 양쪽 last_scan
  22:12 갱신·scan_ok, 큐 49건·ID·attempts 보존). 검증 tick 동안만
  `execute_enabled` off→on 복원(양쪽 ON). stale 리스 메타 해제
  확인(flock free, pid 25750 종료). 대시보드 기존 라벨 재시작
  (pid 50958, :8901 HTTP 200). 사용자 체크아웃 무변경(nitro
  efd5e54 clean). Codex가 종료시킨 task-owned 테스트 외 잔류 없음.
- 라이브 정산(모델 호출 0, 타깃 소스 변경 없음 — run worktree
  로컬 제외): babel `run-fed7e06a`를 `set_external_watch`로
  `waiting-review` 정착(동일 ID·attempts 2·history 보존, 세 번째
  시도 없음). 베이스라인 실측 latests: @babel/core 8.0.7,
  @babel/preset-env 8.0.7, @react-native/babel-preset 0.88.0,
  metro-transform-plugins 0.87.1, babel-jest 30.5.2. DRAFT 노트는
  run artifact로 보관 후 브랜치에서 로컬 제거 커밋 88a9319(푸시
  없음). 후속 실스캔에서 watch checked 1·unchanged·deferred 확인.
  slider `run-4b8fd653`은 기록 리뷰가 신 계약에서 explicit-clean
  으로 판정되어 그대로 `waiting-review` 유지(watch 아님).
- 정직한 제한: 위 fullsuite 2건 미해결(환경/제품판단). 설치
  경로 이중 manifest 우선순위와 무의존 npm 동작은 차기 판단용
  기록으로 남김. 공개 쓰기/머지/푸시/릴리스 없음.
  (revision23에서 정정됨 — 아래. 과거 실패 로그는 역사 기록으로 보존.)

## runtime revision23 최종 상태 (2026-10-18, Muse Spark1.3 — Codex 리뷰 전용)

- 정정: revision22의 "2건 사전부터 무관" 기록은 부정확했다.
  `tests/test_install_path.py`는 runtime20에 본 수정을 위해 만든 동일
  수정 범위 테스트이며, 소스 동작이 아닌 fixture가 잘못된 것이었다. 본
  revision에서 제품 동작 변경 없이 fixture만 의미 있게 수정하고 fullsuite를
  green으로 되돌렸다(아래). 과거 실패 로그는 역사 기록으로 보존.
- 설치 테스트 수정(소스 변경 없음): `test_manager_detection`은 pub 케이스
  전 package.json 제거(독립 현실 fixture) + 이중-manifest npm-first 명시
  테스트 `test_dual_manifest_prefers_npm` 추가.
  `test_install_and_check_in_isolated_worktree`는 격리 worktree 안
  `file:./vendor/fixture-dep` 로컬 의존 + require 검증 probe로 npm이 실제로
  설치함을 확인(offline/결정적, sentinel 무변경).
- 운영 상태 정직화 1 — 워커 liveness(`src/openmainty/serve.py`
  `overview()`): `sched._read_lock()` 직접 노출을
  `sched.global_lock_status()` 실제 probe로 교체. stale/dead 메타는 live로
  표시하지 않고 소유자만 비활성 기술 증거로 유지. probe 실패·없음 →
  unknown, 실행 중으로 말하지 않음. 대시보드는 `live===true`일 때만 실행
  중 표시(live+소유자 미상은 주체 미상 실행 중). 앱 연결·대시보드 서비스
  존재를 워커 진행과 혼동하지 않음.
- 운영 상태 정직화 2 — 스캔 신선도: enabled repo의 next_scan이 grace
  (600초) 초과 + 최근 완료 없음이면 지연 표시(작업 처리 중이면 처리 중
  지연, 아니면 서비스 확인 필요). 원인 추측·watchdog·주기 변경 없음.
  신선 스캔이면 경고 해제. scan_ok은 역사 기록으로 별도 유지.
- 운영 상태 정직화 3 — 카운트: active external-watch 항목은 저장상
  waiting-review라도 실행 가능한 리뷰 수·주요 버튼·결정 목록에서
  제외(deferred로만 집계, 중복 집계 금지). cancelled/종료 항목의 역사
  watch 필드는 deferred에서 제외. raw queue status는 하위호환 유지. key
  지정 실행의 watch 거부는 그대로. 결과: calendar watch-only는 외부 대기
  1·리뷰 필요 없음, nitro slider 리뷰 1 유지.
- watcher 인스펙터: 외부 대기 사유/해제/마지막·다음 확인/근거를 제목 우선
  점진 공개(원시 로그 벽 없음). 실패 단계가 있어도 대기 중이면 이어하기를
  내지 않음(`watchNextAct`, 우회 실행 없음). groupedChanges/refs/poll/focus
  유지, 재설계 없음.
- 대시보드 순수 함수 2종(`workerLockWord`, `watchNextAct`)을 node driver로
  테스트(`tests/test_work_ui_logic.py` 15·16항). 백엔드는
  `tests/test_serve.py` `OverviewOperationalStatusTests` 8건(실제
  stale/dead-PID 메타+free lease, 실제 live holder, 메타 없고 live flock
  시 busy 미상, lease 무작용, 실제 큐+watch 형태 카운트, 신선도 지연·회복).
  key watch 거부 기존 커버리지(`tests/test_external_watch.py`) 유지.
- 라이브 정산(지원 함수·리스 보유, 모델 호출 0, 동일 ID·attempts, history
  보존): babel `run-fed7e06a`는 구 형식 false 리뷰(`reviewer found no
  VALID findings`)를 `set_external_watch(..., reopen_steps=("review",))`로
  pending 재개(사유 기록, 구 usage 영수 보존). 증거 정정: e2e typecheck
  exit 1은 환경 실패(missing node_modules·네트워크 차단 설치 불가)이며
  호환성 판단이 아님; 호환성 근거는 fix resolver peer 범위 분석 +
  ^7.29.7 무변경(HEAD 88a9319). e2e 단계 기록은 원본 유지(재작성 없음).
  calendar `run-6a243a45`는 baseline을 실제 이슈 #431 스냅샷(open·0
  comments·2026-09-18) + 공식 stable Flutter 3.47.7로 채움(설치 SDK 단독
  근거 아님). 22:15:36 fix-worker 정착은 history에 보존, 본 supervisor
  baseline 보강은 별도 history 항목. slider `run-4b8fd653` 무변경.
- 전체 **485건 OK**(76.5초, 실측 exit 0, 로그
  `/tmp/fullsuite-rev23.log`). Python 3.9 floor: `/usr/bin/python3 -m
  compileall -q src/openmainty` exit 0, 22개 모듈 import OK(3.9.6). Node
  syntax green.
- 서비스: 수정 전 idle 상태에서 maintenance bootout(maintenance window)
  후 수정·테스트, 수정 후 bootstrap 복원 + 대시보드만 재시작(62954,
  :8901 200, 신 소스 로드 확인). 양쪽 autoON1800 유지. 복원 tick이 queued
  cupertino_icons 2.0.0을 정상 자동 실행 중(`run-adfdc211`, 소유자
  pid-62880 live 표시 확인) — watch 2건·slider 리뷰는 무변경(동일
  ID·attempts). 잔류 helper 리스 없음.
- 소스 지문: 변경은 `src/openmainty/serve.py` +
  `src/openmainty/dashboard.html`만(fingerprint 전/후 diff 확인). 타깃
  repo 소스 변경 없음. 공개 쓰기/머지/푸시/릴리스/배포 없음.

## runtime-revision24 (2026-10-18): live-source read correction
Read-path only, no worker/state changes. `GET /api/work` current-source fields now report the readable worktree HEAD+fingerprint+kind (Babel run-fed7e06a: live 88a9319/36669ed5, recorded c170434/b3c8 kept as `recorded_*`, empty live changes authoritative, no green, no GET mutation). Moved HEAD is stale even with identical bytes; missing worktree is unknown. Dashboard labels: `external-watch` → '외부 대기', raw pid/owner tooltip-only. Full suite 487 OK (exit 0, /tmp/fullsuite-rev24.log); py3.9 floor OK. Acceptance: /tmp/openmainty-supervision-20261018/runtime-revision24-acceptance.json.

## runtime-revision25 (2026-10-18): commit-engine repair + live run-7fc8d753 rescue + watch copy
P0 operational gate (24 writer EXIT 확인 후): Nitro 자동 작업
run-7fc8d753(@commitlint/cli 21.2.1 → 21.2.3)의 staged package.json+yarn.lock
(157+/2-)이 커밋 실패 후 base..HEAD만 보는 증거 게이트에 test/plan-only
no-code로 오분류된 것을 수정·실제 복구. 코드 손실 없음.
- 엔진: `runner.commit_subject_for` — 기존 conventional task title 그대로
  사용, 아니면 안전 fallback(`chore(maint): ...`); runID/step은 body/trailer로만
  (type 앞 prefix 금지, argv 전달). `maybe_commit_worktree` 실패 시
  commit-blocked 명시 결과(exit/stderr 기록, 인덱스 보존, fix 성공·검증·no-code로
  둔갑 금지, 동일 run commit-only 재시도 지원, hooks ON 유지).
  `sched._dep_diff_evidence`는 base..worktree(committed+staged+unstaged)로 판정 —
  staged 실제 업그레이드는 test/plan-only 불가. 미확인 증거는 unknown/actionable,
  진짜 빈 delta만 no-code. done-ok 확정 시 stale test/plan-only note 제거
  (history/events 보존).
- 실복구(리스 보유, 지원 helper만): 기존 staged 2파일을 수정 helper로 로컬 커밋
  5a80239(브랜치 codex/maint/commitlint-cli-21-2-3, hooks ON, 푸시 없음) →
  동일 run `resume` 재검증(review 무결점 + typecheck/test/lint, 모두 5a80239에
  바인딩) → `_finalize done-ok`로 큐 waiting-review verifiedtrue, stale note 제거,
  attempts 0·ID·history 보존. 재검증 통과 시에만 verifiedtrue.
- 회귀: `tests/test_commit_repair.py` 9건(실제 임시 git repo + commit-msg hook;
  구 prefix 거부·신 subject 통과, 강제 실패 시 staged 보존·blocked 기록·증거 유지,
  재시도 모델 미호출, staged-delta 오분류 금지, 빈/unknown 경계).
- Watch inspector 복사(Babel run-fed7e06a, Chrome390): WHY를 실제 필드에서
  (`의존성 업데이트 제안 @babel/core → 8.0.7 (next 레인)`, 합성 dep-키는 툴팁/기술정보로만,
  이슈 날조 금지); 판단은 확정 외부대기 사유(판단 기록 없음 금지); 1차 요약에서
  원시 처리경위·참조 키 제거(종류 한 줄만, 전문은 기존 disclosure에 완전 보존);
  다음 확인은 기록 next_check vs 저장소 next_scan 구분 정직 표기(지난 예정 미래 위장 금지,
  대기/지남/미정, 원인 추측·큐 변이 없음). `tests/test_watch_copy.py` 2건.
- 전체 **498건 OK**(80.1초, 실측 exit 0, 로그
  `/tmp/openmainty-supervision-20261018/runtime25-fullsuite.log`, 소스 전/후 해시 동일
  99bd8a89…, 변경 0건). Node syntax + py_compile OK.
  Acceptance: `/tmp/openmainty-supervision-20261018/runtime-revision25-acceptance.json`.
- openmainty 작업본은 리뷰용으로 미커밋 유지(24일자 기존 수정 포함). 타깃 repo 푸시/릴리스 없음.

## runtime-revision26 (2026-10-18): commit-blocked pipeline barrier + same-run recovery
25 정정: revision25의 "도우미 blocked 기록이 성공·검증·no-code 둔갑을 금지한다"는
주장은 한 구체적 P0 경로에서 부정확했다. 실제 재현(격리 임시 git + reject hook +
fake model/checks, `commit_blocked_probe.py`): fix 커밋 exit1에도 `run_worker_step`이
fix done으로 표시하고 ok=True를 반환 → review/e2e/release/announce가 미커밋 후보에
실행되고 `_finish_run`이 waiting-review verifiedtrue, `promotion_readiness` readytrue가
됐다. helper 필드(`commitBlocked`)만으로는 실행·확정·승격을 막지 못한다.
- 전파(관련 실행·방어 경계만, 정상 non-scheduler/no-commit 흐름 불변):
  `run_worker_step` fix 커밋 blocked → fix `blocked` + `commit-blocked:` waitReason +
  즉시 False 반환(review/검사 진입 금지). 리뷰 apply 후 커밋 blocked → review `blocked` +
  waitReason + False(미커밋 바이트에 green 바인딩 금지, bounded 재검토 루프 없음).
  `sched._finish_run` 방어 경계(`_commit_block_for`): 직접 ok=True 호출에도 차단
  흔적이 있으면 done-ok 대신 failed-retry(verified 부여 없음). `branches.promotion_readiness`
  선행 기준 "no hook-blocked local commit" 추가(차단 시 ready 불가).
- 동일 run commit-only 복구(`runner._recover_commit_blocked`, `_execute_inner` gate
  직후 preamble): 기존 후보의 커밋만 재시도 — fix 모델 미호출, 새 run/branch 없음.
  입증된 신규 커밋 또는 진실된 already-committed(작업트리 clean + HEAD가 base 진전 +
  커밋된 manifest/lock 증거)일 때만 차단 해제, 실패는 차단 유지(새 hook 증거 갱신).
  커밋 성공 시 HEAD 이동이므로 source 스냅샷·무효화·draft 정리를 다시 수행한 뒤
  review/e2e가 새 HEAD에 fresh 바인딩. `_drive_fake`은 `execute` 위임이므로 자동 상속.
- 회귀(`tests/test_commit_repair.py` CommitBlockedPipelineTests 4건, 전부 실제 임시
  git + hooks ON): fix 차단 파이프라인 중단·방어 확정 거부·승격 거부 / 리뷰 적용분
  커밋 실패의 review 실패 처리 / 동일 run 커밋 전용 복구(fix 모델 총 1회, 복구 후
  review/e2e 새 HEAD fresh 바인딩, done-ok verifiedtrue·promotion ready) /
  수동 커밋済 진실 해소(모델 미호출). 기존 9건 유지(도우미 직접 호출 테스트는 그대로,
  fixture 리팩터 없음 — 재사용만).
- 실측: root probe 통과(runner false·fix blocked·하류 pending·queue queued 미검증·
  promotion false), 전체 **502건 OK**(80.9초, 실측 exit 0, 로그
  `/tmp/openmainty-supervision-20261018/runtime26-fullsuite.log`, 소스 전/후 해시 동일
  502d867f…, 변경 0건). py_compile OK, dashboard.html 미변경.
- 운영: 활성 run-f77fffc9(@commitlint/config-conventional, daemon98962) 자연 종료 대기 후
  (fix 커밋 dac52d6·review clean·e2e 3건 통과, waiting-review verifiedtrue — 정직한 성공,
  수동 모델 재실행 없음) 정비 윈도우에서만 편집. run-7fc8d753 무변경(5a80239, fresh 검사
  유지). 유지보수 라벨 기존 plist 그대로 복원(1800, 양 repo enabled+executeON),
  daemon 새 tick이 다음 queued 항목(run-34e91bec @eslint/compat)으로 정상 스캔·진행 확인,
  작업자 리스 소유자는 daemon 본체(자가 helper 잔류 없음). 대시보드는 변경 없어 재시작 없음.
  Acceptance: `/tmp/openmainty-supervision-20261018/runtime-revision26-acceptance.json`.

## runtime-revision27 (2026-10-18): exact candidate identity + stage-failure block + UI 3건
26 정정 2건(502 green이 커버하지 못한 독립 probe 음성 2건 + Codex 확장 1건):
probe는 수정하지 않고 소스·테스트만 고쳤다.
- P0-A 정체성(`runner.py`): 차단 기록에 후보 정체성(`candidate`: dep/target/
  declared/scopes/queue_key/base + 전체 변경 경로집합 `paths` + 경로별 sha256
  (`files`, 삭제는 `DELETED` 마커) + `complete` bound 256)을 저장. 해소
  (`_candidate_already_committed`)는 clean·HEAD>base·dep/target 일치 +
  기록 경로 전체의 HEAD 바이트 해시 일치를 요구 — 무관 manifest 편집은 절대
  해소 불가. 식별자 없는 레거시 차단은 해소 불가(수동 조정 대기, 성공 날조
  금지). 복구(`_recover_commit_blocked`)는 작업트리가 기록 집합·바이트와
  정확히 일치할 때만 커밋 재시도하고, 어긋나면(무관 신규 파일·제자리 수정·
  파기·불완전 식별) 자동 커밋 없이 명시적 차단 유지. clean 트리는 기존대로
  exact-HEAD 증명으로만 해소되므로 수동 exact 커밋 복구는 그대로 동작.
- P0-B 스테이지(`maybe_commit_worktree`): `git add -u`/`git add -- untracked`
  실패를 명시 blocked로 기록(stage/exit/stdout/stderr 보존, 작업트리 보존)하고
  중단 — `committed=False` 무차단 반환(하류 실행) 금지. detached/비소유/
  clean/noise 스킵은 그대로(요구 커밋 경로에서만 blocked). fix·review 양쪽
  호출부가 기존 `blocked` 분기로 중단하므로 추가 분기 없음. git nonzero 전수
  점검은 이 helper 한정, 광범위 재작성 없음.
- 회귀(`tests/test_commit_repair.py` +3, 전부 실제 임시 git): 무관 메타데이터
  커밋 후에도 차단 유지(하류 호출 0) / 실제 `.git/index.lock` 스테이지 실패
  차단(stage/exit/stderr 증거, review pending) + 해제 후 hook 거부 연속성 /
  무관 신규 파일 + hook 해소 후에도 자동 커밋 없이 차단 유지(파일 보존·미커밋).
  기존 positive(차단→hook 해소→commit-only 복구→fresh 바인딩,
  수동 exact 커밋 해소)는 전원 유지 — 26 강제 hook 테스트도 그대로.
- UI-1 감시 인스펙터: 1차 `판단`은 구조적 종류(외부 대기) 한 줄로만, 원시
  160자+ 사유는 기존 `#watch-record` 펼침(사유·해제·근거·시간)에 정확히 1회.
  `decisionFor` 빈 기록은 발명 없이 빈값. 번역 진단·호환 추론 없음.
- UI-2 모바일 사이드바: 오버레이 폭을 `min(var(--side-w), 100vw-56px)`로
  가둬 56px 해제 띠 확보. 보이는 닫기 버튼 + backdrop 탭 + Escape(모달·팔레트
  열림 제외)로 닫기, 열 때 닫기 버튼·닫을 때 토글로 포커스. nav 선택 닫기는
  유지(backdrop 동반). 데스크톱 420px 영속값·localStorage 리셋 없음.
- UI-3 그래프 감시 진실: 큐 노드 `status`를 활성 watch이면 `watch`로 도출,
  원시는 `raw_status`에 보존(스케줄러 저장 무변경, 취소 기록은 취소 유지).
  대시보드 `GST_KO.watch=외부 대기`가 기존 그대로 노드/묶음/필터/인스펙터에
  일괄 적용되고, 의존성 제안 칩·`depActionFor` 사유도 `queueDisplayStatus`
  읽기 전용 도출로 외부 대기 표기(실행 게이팅 불변). 실측 live babel 노드
  `status=watch/raw=waiting-review`, 저장 큐 불변 확인.
- 실측: root probe 4시나리오 전부 통과(기존 차단 + 무관커밋 + index.lock +
  무관신규파일, 모델 호출 0·실제 repo 변경 0), 전체 **510건 OK**(502 + 신규
  8: commit 3·graph 3·watch-copy 1·serve 1, exit 0, 소스 전/후 해시 동일,
  변경 0건). Node 구문 OK, 변경 파일 Python3.9 문법 OK(ast feature_version).
- 운영: 활성 run-34e91bec(fix running) 자연 진행 중 편집 없음(테스트·probe는
  격리 임시 HOME만 사용). run-7fc8d753·run-fed7e06a 무변경. 양 repo auto ON +
  1800 + launchd 라벨 기존 그대로. 대시보드는 UI 변경분 로드로만 안전 재시작
  (아래 acceptance에 재시작 전/후 확인 기록), 그 외 서비스·리스 untouched.
  Acceptance: `/tmp/openmainty-supervision-20261018/runtime-revision27-acceptance.json`.

## runtime-revision33 (2026-10-18): revision32 finisher — planner/CLI/artifacts + 테스트 + babel 생성물 정리 + draft/plan 재생성
- 범위: 확정된 revision32 잔업만 완결. 32는 planner.py 부분 편집(프로 provenance 블록·default 헤더) + 서비스 복구만 하고 exit 0이었으며, CLI 미배선·artifacts 미수정·테스트 없음·draft 미재생 상태였다. 전체 코드 재탐색 없이 확인된 3건만 처리.
- Fix1 (`cli.py` `_start_run_with_held`): 생성 시 `runner.run_context_for(state, profile)`를 `planner.plan_for`에 전달. `cmd_plan` 프리뷰는 ctx 없이 기존 형태 유지(구 호출자 호환). 합성 dep 키 + ctx일 때 헤더는 의미 있는 타이틀 선행 + `Local run key:` 행, 실제 숫자 이슈는 기존 헤더 그대로. 브랜치/워커/큐 전략 불변.
- Fix2 (`artifacts.py`): `is_github_issue_number`(`^[1-9][0-9]*$` ASCII 한정). `Fixes` closing/이슈 URL은 실제 양수 숫자 이슈에만. 합성·결측·0·변형 ID는 타이틀+run id의 로컬 문맥행. reproduce N/A 스킵은 `store.verification_status` 기준 `skipped (not applicable …)` 표기, `reproduce@?` 표기 금지, review/e2e 바인딩 유지. release/medium/discord/slack 합성 경로도 타이틀 사용, dep ID 버그리포트화·PR 링크 날조 없음. 실제 숫자 이슈 흐름은 바이트 동일.
- 테스트(`tests/test_provenance.py` 신규 10건): ID 판별(숫자 유효 vs 합성/결측/0/변형), 숫자 유지·합성 closing 금지, next 실제 vs main 기본, 실제 CLI 생성 배선(offline FakeExecutor), N/A 스킵 표기. **28건 OK**(provenance 10 + state + watch, exit 0), **py3.9.6 import + 10건 OK**. 516 전체 스위트는 지시대로 미반복(소스 동결 후 Root 최종 게이트).
- 소스 해시: planner `75be872e…`, cli `5e7d307e…`, artifacts `2e310814…`, test `da67a152…`. 테스트 시작 후 소스 동결.
- Fix3 (babel 생성물 정리, `run-5ba27aee/work`): manifest 선검증(HEAD `6cbdfda1…`, after-SHA 3건 일치) 후 tracked 3종만 HEAD에서 복원(before-SHA 바이트 일치 확인), 신규 2종만 SHA 확인 후 삭제. bulk reset/clean 없음. raw base diff **3파일 90+/4-**, HEAD·fingerprint(`51bf02da…`) 불변, webpack 재실행 없음. `.openmainty-cache/`·`lib/` untouched.
- Draft/plan 재생성(유지 helper만, 모델·스텝 재실행·수동 state 편집 없음): 8개 검증 run 모두 live HEAD+fingerprint → `verification_status` review/e2e fresh 확인 후 `_archive_draft`(기존 historical 보존) + `_draft_context`/`write_drafts` 재생성. pr 전건 closing 합성행 제거·스킵 정직 표기·review@/e2e@ 유지 검증. plan 3건(babel·eslint-config·jest)은 기존 plan body 원문 그대로 + 기록 ctx로 `plan_for` 재생성, 구 plan archive. Babel supplemental 로그/영수증 + 정리 영수증을 run artifactdir에 복사·`artifacts` 등록·e2e evidence 연결(원본 증명·시각 불변). 요약은 module+web 통과·webpack 경고 3건·네이티브/E2E 미검증 명시.
- 검증 수 8 유지(nitro 7 + cupertino 1; intl cancelled·jest watch는 제외). jest 외부 watch 기존 유지, 9번째 성공으로 계상하지 않음.
- 운영: plist/sched/pc 바이트 백업 후 maintenance만 bootout, dashboard 200 유지. 작업 후 plist 바이트 동일 확인 후 maintenance 복구(HTTP 200, 양 repo enabled+execute ON 1800). 복구 tick(pid 73911)이 정상 dispatch한 신규 run-6881eb58은 미접촉·현황만 기록. 이후 src/test 편집 없음.
  Acceptance: `/tmp/openmainty-supervision-20261018/runtime-revision33-acceptance.json`.
## runtime-revision35 (2026-10-18): stored-evidence discovery UI fix (static only)
- 원인(Root Chrome 확정): `run-5ba27aee`에 33이 붙인 실파일 3종(`state.artifacts` +
  e2e evidence: `supplemental-web-build.log.txt`, `supplemental-build-receipt.json`,
  `supplemental-build-cleanup-receipt.json`, 원본 `/tmp/openmainty-supervision-20261018/root-babel088-web-build.log/json`
  그대로 복사, module+production webpack exit 0 — 네이티브/디바이스 E2E 아님)이
  저장됐으나, 작업 페이지 `저장 증거·초안 19건 보기`에 historical 원시 파일명만 나열되고
  supplemental 로그/JSON 버튼이 0건, 검증 `명령·근거 보기`에도 `b.evidence` 버튼이 없었다.
  원인 3건: (1) `evNames` 확장자 필터(diffstat/md/summary/outcome만)가 로그/영수증 JSON 탈락,
  (2) `artKeys = Object.keys(ART_LABEL)`가 등록된 supplemental/review_* 키 누락,
  (3) 검증 details가 명령·note만 렌더링.
- 수정(`src/openmainty/dashboard.html`만, 백엔드·API 변경 없음 — `api_work`의
  artifacts/evidence_files/verification[].evidence/tests[].evidence를 그대로 사용):
  PURE 헬퍼 `artifactLabelFor`/`evidenceLabelFor`/`flattenEvidence`(중첩 evidence 대응)/
  `isVerEvidenceFile`(검증 기록+evidence_files 존재+로그/JSON만, run.json·숨김·미등록 제외)/
  `isHistoricalName`/`groupEvidenceFiles`(현재 문서·초안/검증 로그·영수증/과거 기록)/
  `uniqueEvidenceLabels`(1파일 1라벨) 추가. 등록 산출물은 ART_LABEL 6종 + supplemental 3종
  (+review_scope/review_diff/`*_historical` 일반 규칙)까지 저장 파일 존재 시에만 표면화.
  과거 기록 11건은 `chg-ev-hist` 접힘으로 분리 보존, 현재·검증은 펼침 그룹. 검증 블록
  details(`ver-ev-N` 안정 ID)에 실증거 버튼 추가(없는 파일은 버튼 없음). 모든 실파일 버튼은
  기존 `data-evfile` 읽기 전용 모달(`safe_run_file` containment 유지)로 열리고, 라벨은
  한글 우선·파일명은 부기/툴팁, `.evbtn` 감쌈으로 390px 본문 넘침 없음. 폴링 복원은 기존
  `workOpenDetails`/`workRestoreDetails` 그대로(안정 ID라 텍스트 중복 매칭보다 정확).
  요약·다음 행동·Changes·그래프·발행 상태 로직 무변경, 기기/E2E 단정 없음.
- 실측(`run-5ba27aee` 실데이터로 패치 로직 그대로 실행): 증거 26건 = 현재 8(초안 6+diffstat 2)
  + 검증 7(e2e 로그·검토 범위/변경분/검토 로그·supplemental 3) + 과거 11(등록 6은
  `(과거 기록)` 한글, 미등록 구스냅샷 5는 기존 원시 표기 유지·접힘). 물리 중복 0·라벨 중복 0.
- 테스트(`tests/test_work_evidence_ui.py` 신규, 본인 작성 — 선언 범위만): supplemental 포함 대
  미등록/결측 대비, 1파일 1라벨(dedupe+충돌 별칭), 역사 분리/현재 문서, 가독 라벨(무기기 단정),
  인라인 초안 보존, 정적 마커(그룹 ID·한글 라벨·run ID 하드코딩 금지) + node --check.
  **30건 OK**(신규 3 + `test_work_ui_logic` 2 + serve contract 25, exit 0 실측, 파이프 마스킹 없음).
  백엔드 56/516 전체 스위트 미반복(지시대로). Chrome 데스크톱/390 실측은 Root 담당.
- 운영: `.py` 전건 무편집(최근 30분 쓰기 = 본 turn 3건만). maintenance·dashboard 미접촉
  (`launchctl list` 조회만: maintenance loaded·last-exit-0, dashboard PID 76587 실행 중).
  Acceptance: `/tmp/openmainty-supervision-20261018/runtime-revision35-acceptance.json`.
## runtime-revision42 (2026-10-18): Expo 58 next 후보 supplemental 플러그인 영수증 첨부 (증거 연결만, 앱 소스 변경 0)
- 대상: `run-0bb0d3f6` (expo 57.0.11→58.0.14, next 전용 `codex/next/expo-58-0-14`). live HEAD `e575afaf…8279b`/fp `a92137d2…5873101` 일치, 8단계 done 유지, 큐 waiting-review verified-true, review/e2e live fresh (reproduce는 dep-maintenance skip).
- 첨부(Root 실측 원본 그대로 복사, SHA `bdfd126f…83dc7`, 2886B): `/tmp/openmainty-supervision-20261018/root-expo58-plugin-proof.json` → run dir `supplemental-build-receipt.json`, `state.artifacts['supplemental_build_receipt']` 등록 + `steps.e2e.evidence`에 dedupe 추가. 기존 `SUPP_LABEL`(추가 빌드 영수증) 그대로 노출 — 웹빌드 파일명 아님. run.json diff는 위 2경로뿐이며 step 상태·명령·note·시각·usage·verifiedCommits/Fingerprints·workCommit/fp 전부 불변. worker lease 획득 후 reload + live snapshot 검증 후 저장, busy였으면 읽기만(실측 당시 idle 확인).
- 범위/한계: 설치된 TypeScript로 `plugin/tsconfig.json`을 disposable outDir에 컴파일(저장소 생성물·version-sync 없음, exit 0) + 컴파일된 플러그인을 설치된 Expo 58.0.14 export로 로드해 Android manifest·iOS infoPlist 훅 등록 + run-once 유지 확인(exit 0). Expo SDK 58 전체 앱/런타임 지원·네이티브 prebuild/build·Web 프로덕션 빌드·디바이스/오디오 E2E가 아님. RN 0.86.2 유지. Bun 빌드 스크립트 미실행(version-sync가 소스를 바꾸므로).
- 카운트(실측 스냅샷 기준, QA 완료 아님): waiting-review verified-true 14건(nitro 13 + calendar 1). 네이티브/전체 SDK QA 미완 — pending.
- 정정: revision41 영수증의 "no 3.9 on host"는 오기. `/usr/bin/python3` 실측 Python 3.9.6 존재. Root가 실제 3.9.6에서 UI 5건 + 백엔드 15건 실행 완료(Root 보고, 본 turn은 미반복). 인터프리터 설치 없음.
- 소스 무변경 정정(revision43 DOC-ONLY): 53개 파일 전부가 accepted-source 바이트와 동일(변경 0 — Root 전수 바이트 비교). `366ba5b0…11e555`는 source_digest()가 src.py·src.html·tests.py를 각각 정렬 후 이어붙여 해시한 값이고, `34cb07dd…c39f`는 같은 53개 합집합을 전역 정렬 후 해시한 값으로, 동일 바이트·순서 차이만의 결과이다. revision42의 "본 turn 이전 dirty 워킹트리 포함 측정치" 인과 설명은 오기이므로 철회한다. 전역값 `34cb07dd…c39f` 불변. Chrome 실측 단정 없음 — artifact 버튼 노출 + 동일 증명 확인은 Root Chrome 게이트에서 최종 확정.
  Receipts: `/tmp/openmainty-supervision-20261018/root-expo58-plugin-proof.json`, run 내 `supplemental-build-receipt.json` (`/api/file?run=run-0bb0d3f6&name=supplemental-build-receipt.json`), `/tmp/openmainty-supervision-20261018/runtime-revision42-acceptance.json`.
## runtime-revision48 (2026-10-18): 리뷰 묶음(batch) 추적 UI + 실제 15+4 적재
- 백엔드(`src/openmainty/batches.py` SCHEMA 3, `cli.py batches import/list/show/evaluate`, `serve.py` 읽기 API만; HTTP import 없음): 독립검토 15건을 묶음 4건(nitro-main 8, nitro-next-tooling 5+계승8, nitro-expo58 1+계승8, calendar-next 1)으로 적재. 기대 원본 head/fp·베이스 head는 영수증과 함께 전달되고 실측 불일치 시 거부(재바인딩 없음). 수락은 fresh review+e2e(reproduce legacy 기록) + 통과 게이트 입력고정·실물 증거·런타임 Root 검증을 요구. 준비 0/15 — iOS A FAIL(SIGTRAP), 나머지는 Chrome 실측·재빌드·후속 게이트 대기(PENDING/BLOCKED). 초회 적재의 live-head 차용 오류는 재적재로 정정(개정 이력은 batch history에 보존).
- UI(`dashboard.html` 검토 탭): 1차 항목 한 줄 요약 + 레인별 공유 게이트 아코디언 + 정책 카탈로그 라벨/한글 상태 + 실제 화면 검수(대기) + 기술정보 접기 + 통합 변경 뷰어(기록 base..head) + 미등록 전망(batch 불필요) + 개요 카드/CTA. 폴링은 파생 콘텐츠 리비전으로 재생성 판단, data-k/data-dk/스크롤 복원, 조용한 경로에서 #view를 갈아엎지 않음. 저장 통과가 현행과 다르면 통과(기록·불일치).
- 검증: 전체 591 OK rc0(`/tmp/full48.log`), focused 39 OK rc0 + Python 3.9.6 39 OK, fp 로직 node 실실행, dashboard node --check. 전체 체인 폴링·데스크톱/390/그래프는 Root Chrome QA 대기.
- 운영: maintenance 서비스는 소스 동결 후 동일 plist로 복원, 스케줄러 1800s 유지, 자가 lease는 stop sentinel로 해제. 프로덕션 dashboard(:8901, 구 코드 서빙 중)는 미접촉.
  Receipts: `runtime-revision48-review-ui.json`, `runtime-revision48-progress.json`, `rev48-batch-payloads/`.
## runtime-revision48 OPS (2026-10-18T09:50Z): 프로덕션 대시보드 리로드 + 실측
- idle 확인(작업·실행·SSE 없음, 자가 프로세스·시뮬레이터 미접촉) 후 동일 plist로 dashboard kickstart 재시작(30728→78010). `/api/batches`·`/api/batch`·`/api/batch/changes`·evidence 전부 200, 실측 4묶음/15독립검토·0ready(명시적 미준비), 미등록 0(watch 제외 5종 제외 확인).
- 양 저장소 지원 스캔 성공(09:50:32/34Z, 다음 10:20:32/34Z, queued_added 0, 스케줄러 ON 1800 유지, 중복 디스패치 없음). BrokenPipe 로그는 본 turn의 잘린 curl 읽기 탓(양성).
- 소스 동결 유지(원본 15 run JSON 무변경). Receipt: `root-revision48-ops-reload.json`.
## runtime-revision48c (2026-10-18T10:09Z): 펼침 그래프 레이아웃 수정
- 증상(root48-graph56-expanded-fit.png): Nitro 56종 펼침이 격자 부채꼴 간선으로 1열 라벨을 가로지르고 '추적' 캡션 56개가 겹침. 개요 15그룹/241엔티티는 그대로 둠.
- 수정(HTML/SVG만, 백엔드 무변경·재시작 불필요): 펼침 그룹 한 열 들여쓰기(저장소 x=60, 구성원 x=92) + 척추 1개·수평 가지원 왼쪽 끝단(라벨은 오른쪽) + 관계명은 선택 간선에만(범례·호버 title 유지). 개수·순서·선택/Escape·맞춤/줌·검색·폴링 유지. 전체명은 title·인스펙터.
- 검증: graph 8/8 rc0, node 드라이버 PASS 114(기하 ~70건 실실행), node --check, 실서빙 8901 페이지에 5개 심볼 존재 확인 200.
- Receipt: `root-revision48c-graph.json`. lease 불필요(정적 HTML+읽기 검증만).
## runtime-revision49/48f FINAL (2026-10-18T15:28:52Z 실측, Muse 작성·Root 실측 QA)
- 목표 15건 전부 Root 수락 후 batches import/evaluate 15/15 ready(rc0, Root 독립 파싱 확인):
  Nitro 14건(`root49-Nitro-14-integration-QA-acceptance.json`, 각 레인 head가 해당 레인 Web 증명과 일치 —
  A 1f8e435·B 9dd25db·C 28f24ab, 3개 동일값 아님; Root 최종 재평가 15:21:45Z all 15 ready) +
  Calendar D 1건 f911179(`root49-D-integration-QA-acceptance.json`,
  iOS·Android 각 24/24 + clean publish 0/0 + analyze 0 + 177+3 tests + font SHA 일치).
- 한계(정직 유지): 가상기기 오디오 게이트만 통과 — HAL !obj 1건(A iOS)·2건(B iOS)·1건(C iOS) 및
  Android cold-start PopupWindowBadToken은 비치명 한정 경고로 분류, 오류 0·실기기·음질 주장 없음.
  물리 경계 1건: 이번 턴 새로 설치된 Maestro 헬퍼 2건만 제거 + 자가 56588 forward 부재 확인.
  2건째 bare run-android는 2G0YC(Error 3)·G0733(am not found) 시도에 그쳐 완료 기록 없음.
  기존 물리 8081 reverse 소유권 불명 — 보존, 손대지 않음.
  (`root49-second-incident-readonly-review.json`, `root49-second-incident-reverse-inspection.json`).
  managed Expo 호스트·충실도 검증 제외. 신규 21.2.4 3건은 미검증 queued 후보(별도 run 없음).
  외부 watch 5건 제외 유지, intl은 취소/대체/순증가분 없음(외부차단 pass 아님).
- P1 스케줄러 실수리: 버전결합 3건 복원(21.2.3) + 신규 3건 queued, 원자 저장·CAS·감사
  (`root49-P1-Root-live-apply-review.json`, 14:38:46Z); 일반 issue 5건 주입 lane/branch 제거 후
  noop 바이트동일(`root49-issue-signature-Root-live-repair.json`, 14:57:50Z). 백엔드 동결 4464d3cb.
- 48f UI 6항 + 실측 회귀: HTML 동결 `9bd7fcf2…57ff696`(Root Chrome PASS: 초기 로딩·Nitro14ready·
  검색766·Enter/Escape 포커스·390 전체라벨·그래프 실스캔 유지·검색재개·읽기앵커 dy0·라우트 이동
  scroll→0/조용폴링 유지). 테스트 `test_review48f_ui` 3건 + `test_graph_poll_ui_logic` 8건 OK(rc0 실측),
  사이드바 픽스처 `9ae654c0…ff8ebb` 포함 UI 13건 OK(rc0 실측). 전체 622건 PASS(Root 실측
  2026-10-18T15:28:52Z, 127.074s, rc0 — `root49-final-full-unittest3-review.json`),
  영향 41건 Python 3.9 pass(`root49-final-py39-affected-tests2.json`, 15:26:45Z).
- 운영: guard 98678 13:05:19Z 해제 → 30128 유지(최대한도 16:05Z, Root가 최종 QA 끝나면 즉시 정상 해제).
  소유 가상기기는 정상 종료. 자가 서버(10076) 외 프로세스 상태 단정 없음. 병합/푸시/릴리스 없음.

## runtime-revision50/51 FINAL (2026-10-19 KST, Muse Spark 1.3 구현·Root 감독) — CODE/TEST FREEZE

- 작업 보고·현재 QA·대화 타임라인: `/api/work.current_qa` 서버 읽기 시점 projection + 조용한 폴링 지문(`currQaFp`) + 대화 타임라인 접힘 + 상태바/입력 겹침 수정. 수신 결과: 전체 673 RC=0 OK, Py39 128 RC=0 OK, 모두 source_unchanged, 최종 소스 바인딩 63개 동일(20:09:10). 네이티브 3bea/7b61 accepted-with-notes 최종. favicon HTTP 200 image/svg+xml 실측.
- Root 최종 실제 UI accepted-with-notes(상세·수신 영수증은 `docs/UX_ACCEPTANCE.md` revision50 절과 root50-final-* receipts 참조).
- 상속 QA 일시 읽기 불일치 2건은 미해결 bounded follow-up(`docs/UX_ACCEPTANCE.md`에 조건·관측 그대로 기록, 수정 주장 없음).

## runtime-revision52 FINAL (2026-10-18T22:28:31Z 실측, Muse Spark1.3 구현·Root 감독) — CODE/TEST/CONFIG FREEZE

- main-vs-next 고정: main 후보는 main 기준에만, next 후보는 main·next 기준에만, 미상 레인은 양쪽 모두 fail-closed(변이 전). 백엔드 `prepare_integration`이 게이트이며, UI는 레인·완전준비(`ready==primaries>0`, attention 없음) 필터 + 목적 우선 라벨 + 짧은 플레이스홀더 + 감싸는 사유행(`role=status`, 44px 터치)만 둔다. 390 실측 select 44px·단일 main 옵션·overflow 0.
- P1 늦은 질문 차단: triage ACTIONABLE 뒤 analyze가 질문으로 막혀도 `resume_gate`가 현재 `question:` 텍스트를 먼저 보고 waiting으로 막는다(terminal DUPLICATE만 우선). 스케줄러·CLI·UI·fixture 재개 모두 모델 호출·attempt·fork 없이 정지하며, 실제 `record_answer`만이 같은 ID를 다시 연다. `api_job_resume`은 lease/job 생성 전 읽기전용 409 사전검사(저장 없음 — 동시 answer 덮어쓰기 불가). 재개 감사는 human 추론 없이 `resume` + 명시 entrypoint(scheduler/dashboard/cli).
- 검수 라벨 정직화: `root_attested` 게이트의 `실제 화면 검수` 표기를 `독립 검수[ 대기]`로 — 소스·패키지 독립 검토는 화면 실행 검증이 아니다. 런타임 게이트 고유명(Chrome 화면 실행 등)은 유지.
- 최종 Root 전체: full 687 RC=0 OK 150.985s(`root52-full-app-attestation-final.json/log`), Python 3.9 affected 152 RC=0 OK 67.446s(`root52-py39-attestation-final.json/log`), 양쪽 source SET+hash 불변. 직전 687 150.652s / Py39 152 66.639s는 라벨 문구 이전 유효 baseline.
- 실제 앱 UI 작업: `prep-run-0cd7d603-nitro-main-20261018`(Prettier, 준비 버튼) + Bob 추가수정 `fu-7487bf48`(같은 작업트리, 충돌 없음, 3파일 8+/8- 원본 동일) → 백엔드 커밋 `40a6914a2477aa7edd93d3a714c77718d3f1ef39`/fp `6e8b9fa7b8ac8558bda158ded8ead94186d953deb89d66180ede547c7efd06df`. 실제 UI import `nitro-main-devtools-20261019`(Prettier+Bob 2 fresh primaries, 개발 범위 10 gates, A8 계승). 최종 6묶음 18 UNIQUE ready(Nitro 17 + calendar 1). 신규 126 생성물은 A와 바이트 동일 — 신규 네이티브 pass 불필요·미주장, N 기존 증명 불변. 원본 19/22 lib-부재 실패는 준비물 문제(되돌림 재현)이며 현재 22/22.
- 남은 bounded: 미등록 3건(React 19.3.1 / RN 0.88.0 / 733 nitro-modules, 18 수락 밖) + 기존 source-read flap(미해결·fail-closed). 장래 관찰만: Bob 준비 선택기에 자기 묶음이 보여 중복 시도로 이어질 수 있음(백엔드가 막으므로 조치 없음). 24시간 주장·공개 쓰기 없음.
- 최종 수락 영수증: `/tmp/openmainty-supervision-20261018/root52-final-supervision-acceptance.json`(Root 확인 후 정상 경로 보관).

## runtime-revision53 FINAL (2026-10-19T00:54:15Z 기록, Muse Spark1.3 구현·Root 감독) — CODE/TEST FREEZE

- 등록-준비 정직화: 이미 등록된 후보(Bob 목격: currentQA 10/10인데 자기 묶음 기본선택+준비 가능)는 새 준비 폼 자체를 숨긴다 — 오래된 다른 묶음 포함 어떤 새 준비도 권하지 않는다. 묶인 통합 조회(`묶음에서 보기`)+`최신 상태 다시 읽기`(재읽기뿐, 재검증 표기 금지)만 둔다. stale은 정확한 사유+동일 동작, unknown·판독불가는 준비 숨김 fail-closed. 준비 기록이 있으면 현재 QA가 권위: ready·stale·unknown 모두 원본 게이트 그대로 접힌 역사로(ready "과거 준비 기록", stale/unknown "당시 기록"), 오래된 다음 지시를 현재 행동처럼 보이지 않게 한다. 파일 수 캡션은 `기록 기준(files_base) → 현재 통합 HEAD 누적 diff이며 계승분 포함, 묶음 상세에서 같은 기준·같은 파일 범위`로만 말한다(숫자·ID 하드코딩 없음).
- 백엔드 중복 거부(읽기전용·변이 전): `prepare_integration`이 요청 base의 직접+계승 primaries에 후보 키가 있으면 op·작업트리·브랜치·job·모델 호출 없이 `already present ... (direct primary | inherited via ...)`로 거부. 기록된 동일 op 재시도는 그대로 reconcile(멱등 유지). 레인 고정·52 main/next fail-closed 유지. UI만으로는 불충분하므로 서버가 게이트.
- 테스트(집중·분리): `PrepareMixin` 기준이 후보와 동일한 구 primary이던 불일치를 수정 — 별도 baseline run(bar 9.9.9 @ base)이 batch primary를 소유하고 후보(foo 1.2.3 @ cand)는 미등록이므로 정상 준비가 통과한다. 신규 `DuplicateGuardTests` 4건(직접·계승 무변이 거부+사유, 기록 재시도 reconcile, API 409). UI 드라이버 `renderW`+6~10 케이스(등록·stale·unknown 숨김/문구·배선, 준비+ready/stale/unknown 역사화, 미등록 원본 그대로). 작업 분리 lease race 수정: 자식이 실제 OS lease 획득을 증명한 뒤 ready 파일로 신호 → 부모는 신호 대기+조기 사망 감지 후 1회 결정적 경합 probe, 실패 종료는 kill+wait 회수, 자식 스크립트는 실제 개행 스크립트+사전 `compile` 검사. 생산 lease 변경 없음.
- Root 독립 검수(FINAL 수신): 전 691 RC0 OK 151.453s(완료 2026-10-19T00:55:40.919Z, `root53-full-app-handshake-final.json/log`)·Py39 lease 포함 168 RC0 OK 74.817s(완료 00:54:24.279Z, `root53-py39-handshake-final.json/log`), 양쪽 source SET/hash 불변. 직전 caption 포함 전 691은 RC1/164.332s로 lease 1건만 실패 — 자식 one-shot 획득이 부모 probe 창과 겹친 준비 race이며 생산 결함·실시간 생산 이슈 수정 주장 없음(원문 `root53-full-app-caption-final.json/log` 보존, 동일 Py39 156 RC0, 단독 lease 재실행 RC0). 그 이전 691 149.838s/Py39 156 69.242s는 역사적 baseline. 본 집중 lease 12건 3연속 RC0. Root 실제 Chrome 최종: caption/diff/증거/390 수락, 전 7묶음 19 ready.
- TS7 run.json 정정: 원본 5파일 중 4건(로그·증거 payload)은 불변, run.json은 자연 watch 메타 진행 관측 + 상태 해시 변경 — 최초 바이트를 복사해 두지 않았으므로 오직 last/next_check만 바뀌었다거나 정확한 필드 단위 diff를 안다고 주장하지 않는다. 소스 efd5e54/지문 36669… 불변. 영수증 `root53-original-preservation-checkpoint.json`. 옛 메타 복원 없음.
- 실제 앱 작업: tsx `prep-run-0bea486e-nitro-main-devtools-20261019`를 실제 UI 준비 버튼으로 DONE(00:08:16/17Z, `codex/review-tsx-4-23-15`, head `43cb9b55cad5`/fp `43c580bf…`, package.json 1줄+yarn.lock 기술자·항목·체크섬만, 전이 변경 0 — UI 전체 diff로 직접 확인). Root 대상 QA 7명령 전부 RC0(immutable·prepare·type·lint·Jest 6묶음22·Web 기존경고3·packed)+산출물 비교, fresh lib46·Nitrogen80이 devtools40과 바이트 동일, Root Chrome 9199 무콘솔경고. 실제 UI 파일 가져오기로 `nitro-main-tsx-20261019` 등록(00:41Z, 고유 1+계승 devtools2→A8, 게이트 10) → tsx 현재 QA 10/10. 전 7묶음·19 UNIQUE ready(18 nitro + 1 calendar). 등록 전에는 19로 계상하지 않음(준수).
- TS7 `run-97392afb` 읽기전용 분류: base efd 고정 external-watch, 원본 5파일 보존, fix done exit0·소스 변경 0·workCommit=base·verified 없음. `yarn lint` exit 2(typescript-eslint TS7 미지원, 최신 8.71.2 peer `<6.1.0`), 설치 5.9.3/파서 8.66.0. 강제 설치·재시도·소스 수정·타입검사만 PASS 없음. 재개 조건은 TS7 지원 파서 릴리스. React19.3.1/RN0.88 next-대기·coupled733 역사·covered-by 미래·#279 허구 없음 유지. 자연 23:47 스캔에서 watch 시각 진행 관측 + 상태 해시 변경이나 정확한 필드 단위 diff는 미증명(위 정정 절). video 6.19.3은 자연 발견 미등록 유지 — 이번 턴 범위 밖.
- 정직한 제한: build:web이 tracked `example/dist`를 재생성하므로 canonical fp는 build/dist를 의도적으로 제외 — canonical-clean ≠ 전체 git-clean, 정리(reset/clean) 금지. 네이티브 N 3bea/7b61 accepted-with-notes 유지(재실행 없음), 물리 기기 없음, 24시간 주장 없음, 구독 전용, 공개 쓰기·푸시·PR 없음. 보호 refs/index 불변(Root readback).

## runtime-revision54 (2026-10-19, Muse Spark1.3 구현·Root 감독) — CODE/TEST FREEZE

- A) Babel8 `run-8392b19f` (@babel/preset-env 7.29.7→8.0.7, lane NEXT): 실제 work UI에서 질문·plan·워커 증거 전문을 읽고 감독 결정으로 답변 저장(페이지 사건 10:47 KST answer-queued, 동일 ID·attempts 유지). 워커가 사실 독립 검증 후 fix done exit 0·소스 변경 0으로 `EXTERNAL-WATCH` 확정(`settled_at` 01:49:56Z, 사유/해제/근거 기록, verified 없음). 강제 preset8/core7도 core8 범위 확장도 하지 않고 현행 baseline 유지. #279 untouched.
- B) RNWeb `run-46590336` (0.21.2→0.21.4 + babel 플러그인 lockstep, base efd5e54/work 1323b20a/fp 448098e9, diff 2파일 16+/9- UI 직접 확인): 워커 idle에 실제 UI prepare로 `prep-run-46590336-nitro-main-tsx-20261019` DONE(01:52:39Z, 브랜치 `codex/review-react-native-web-0-21-4`, head a344d0e8/fp b4bf3187). FREEZE 후 Root 대상 QA 7명령 전부 RC0(현행 QA 10/10) → 실제 UI 파일 가져오기로 `nitro-main-rnweb-20261019` 등록(매니페스트 12831B, sha256 `c80a9736…`, 고유 1+계승 tsx1). 전 8묶음·20 UNIQUE ready(19 nitro + 1 calendar)는 실제 import 후에만 계상.
- 앱 수정(동결됨, Root full 692 RC0 + Py39 affected 84 RC0 + 신규 node 드라이버 39 assertions RC0, 소스 SET/hash 불변): (1) `diffstatEvState` — 저장 파일만 클릭 버튼, 대기·무변경 확정 부재는 예상됨 문구(0건에도 표시), 완료-부재는 클릭 불가 경고. (2) `settledWatchPillFor` 엄격 판정(resume·동일 ID·done·rc1·flat watch.active+disposition·구간 내 settled) — 상태바·실행기록 동일 헬퍼, 진짜 실패가 순서 무관 우선, 확정 pill은 사람용 주제+원시 ID/rc 툴팁+정확 work CTA. (3) 404 모달 상태 정직화(레거시 추측 제거). 파일: `src/openmainty/dashboard.html` + `tests/test_watch_evidence54_ui.py` 신규 1건. 네이티브 신규 없음. 직접 앱밖 타깃 편집 0 — Babel 소스 변경 0건, RNWeb은 앱 소유 prepare 통합으로 2파일 변경(package.json·yarn.lock, a344d0e8), 신규 네이티브 QA 없음.
- 정직한 제한·백로그(미해결, 단정 없음): (a) ~02:35Z RNWeb currentQA 일시 stale 후 자연 회복 — 간헐 읽기 실패 관측으로만 기록하고 원인·수정 주장 없음(원시 맵 `root54-new-actual-stale-exactmap.json` 보존). (b) Babel watch 입력이 preset-env 버전만 감시하고 RN 프리셋 core8 지원 트리거는 미감시 — phase55에서 앱 지원 watch-input 설정으로 다룸(현행 54 테스트 불변). (c) 390에서 게이트 증거 링크가 12.5px/타깃 14.5px 높이 밀집 텍스트 — phase55 공유 컴포넌트 polish(가독 위계·44px 터치) 범위로, watch 백엔드보다 먼저. (d) API Keys 화면은 openiap-kit 소유 — OpenMainty를 모방 개조하지 않음(해당 수정은 openiap-kit 스레드 전용).
- 영수증: `runtime-revision54-progress.json`, muse54-browser 스크린샷(desktop·390, 직접 열람), Root `root54-*-UI-freeze.json/log`, `root54-stable-QA-acceptance.json`, `root54-stable-batch-import.json`.

## runtime-revision55 공유 UI polish (2026-10-19, Muse Spark1.3 구현·Root 감독) — CODE/TEST FREEZE

- 범위: UI-only `src/openmainty/dashboard.html` CSS·마크업 polish. 백엔드 py·테스트·설정·타깃 저장소 금지(준수 — 수정 파일은 dashboard.html 1건). API Keys 화면은 openiap-kit 소유로 OpenMainty에서 모방 개조하지 않음.
- 변경(공유 컴포넌트 체계, 동작·바인딩 불변): 토큰 dark `--ink3 #6b717b→#959aa5`(일반 텍스트 대비 개선, light 불변); 작업 보고·검토 행 `.ev`·`.qitem`만 12.5/13→14px(앱 전체 body는 13.5px 유지, 기술 메타 `.t`·`.mono`·`.small`은 의도적 소형 유지); `.pill`·`.qchip` 양축 중앙+`min-height 24px`+한 줄 고정; 신규 공유 `a.evlink`·`.evlinks`(데스크톱 32px/13px 칩, 실제 `<a href target _blank>` 의미 그대로); 제목 keep-all 어절 감쌈; 게이트 템플릿 증거 컨테이너화(`·` 구분자 제거, gap으로 간격). 작업 중 Root 지적 캐스케이드 결함 수정 — 이른 480px 블록의 무효 규칙(뒤 기본규칙에 덮임)을 걷고 기본 뒤쪽에 실효 블록 통합, obsolete `.batchdetail 42px` 제거 후 단일 44px.
- 전/후 실측(본인 브라우저): 390에서 증거 앵커 12.5px/h15 → 14px/h44(보이는 19건; 숨은 h0 노드는 주장 제외), 칩 h24 중앙, 배치·증거 버튼 44, `scrollW=clientW=390` 무넘침. 데스크톱은 32px/13px 칩으로 compact 유지. 증거 JSON 새 탭 실개봉(불변 install 영수증 확인 후 탭 닫기), work→묶음 바운드 이동, Babel 1건+예상 문구+pill 재확인. 초장기 STALE 라벨 너비 QA는 미수행 — 재현·적합 인증 없음, bounded 잔여 케이스로 유지.
- 재관측된 간헐 읽기(RNWeb 준비 0/1·게이트 진행 중 → 폴링 후 1/1·전 항목 검증 완료 자연 회복): 원인·수정 주장 없이 fail-closed 기록 유지.
- 검증: 신규 미러 테스트 없음(지침). 기존 `node --check` 통과. Root 독립 full 692 RC0 + Py39 84 RC0(소스 SET/hash 불변). Root 실제 Chrome bounded PASS 값(19 가시 링크 44px·칩 24·버튼 표본 8건 44·380/380·키보드 포커스 가시성)은 Root 독립 실측으로 귀속. 본인 MCP 실측은 보이는 증거 링크 h44·버튼 44·무넘침 확인 + 화면 육안 열람.
- 연기: Babel RN 프리셋 core8 watch-input 간극은 phase56(55 아님). 일시 stale failing map 미확보 — 수정 없음. 8묶음·20 ready 유지(미등록 6건은 QA 밖 자연 항목).

## runtime-revision56 watch 기준 편집 (2026-10-19, Muse Spark1.3 구현·Root 감독) — CODE/TEST/CONFIG FREEZE

- 배경: Babel watch `run-8392b19f`가 `@babel/preset-env 8.0.7`만 감시하고, RN 프리셋 core8 조건 쪽은 감시 밖에 있었다. 56은 앱 안에서 감시 레지스트리 기준을 편집·저장·스캔전용(모델 실행 없는) 확인하는 최소 통로를 연다. 기존 `sched.observe_watch_inputs` 엔진을 재사용하고, 임의 contract DSL·광범위 UI 개편·네이티브/타깃 변경은 없다.
- 변경(7건만): `src/openmainty/sched.py`(리프트 시점 검증된 전체 관찰 스냅샷 보관) + `src/openmainty/runner.py`(자동 재연기 시 설정 키/클래스 유지 + 새 관찰값 채택, 결측·불완전·부정확 관찰은 fail-closed, 명시 입력·최초 감시 의미 불변) + `src/openmainty/serve.py`(신규 watch-inputs 설정 엔드포인트·work 응답 watch_history 화이트리스트 투영) + `src/openmainty/dashboard.html`(감시 대상 편집 UI: 검색/필터·접힘 상태 staged 표시·저장 툴바 선행·max4/8 힌트·스캔전용 `지금 확인(스캔만)`(모델 실행 없는 확인)·폴링 지문 watch 포함·변경 기록 단일 접힘) + 신규 `tests/test_watch_inputs_config.py` + 신규 `tests/test_watch_inputs_ui.py` + 기존 `tests/test_work_ui_logic.py` 확장. 그 외 소스·설정·타깃 불변.
- 실제 운용(합성 아님): 03:59:36Z 본인 UI 저장 — `@react-native/babel-preset 0.88.0` 추가, 2 inputs/1 구조 감사, 확정 01:49:56·원본 efd5e5/36669·판단·시도 보존. 04:42:34 UI 스캔 1회(스캔 전용·모델 디스패치 없음, 큐/확인 시각은 갱신될 수 있음) → 04:42:44 last_check, 68건 스캔·6건 감시·변화 없음. 별도 04:14 정기 스캔도 정상. Root 독립 Chrome 폴링 13:14→13:42/14:12 (미저장 초안·접힘·포커스 보존). 스캔·폴링 영수증 `root56-after-actual-Muse-UI-scan-readback.json` + `root56-before/after-actual-UI-scan-DOM.json`(history20 렌더 확인과는 별개). 보존 영수증 `root56-final-run-evidence-preservation.json`(04:44:38Z): 비감시 필드·확정 필드·구 감사 prefix·4 페이로드 해시·답변/단계 동일, verified 없음, attempts 0.
- 합성(실제 릴리스 주장 아님): `tests/test_watch_inputs_config.py`의 설정→릴리스→리프트→재연기 2주기, 변경 후 재연기 zero-model, 다음 버전 동일 ID 리프트, 형제 issue/sdk(`comments: 0` 포함)·실패 케이스. 라이브 run8392를 합성 릴리스·리프트·재연기로 건드리지 않았다.
- 검증 계보(혼동 금지): 초기 737 RC0/OK(162.681s, 2026-10-19T03:48:57Z) + Py39 236은 수리 전 증거로만 보존. 수리 배치 후 Root core full 744 RC0 + Py39 243(동일 67 SET/hash). history 접힘 HTML 수정 후 최종 UI scoped 19건 RC0(현행+Py39) + `node --check` 0. 744를 최종 HTML 검증으로 주장하지 않는다.
- 본인 실제 브라우저(self-use, 절대경로 `/tmp/openmainty-supervision-20261018/muse56-browser/`): `root56-selfuse-desktop-staged-history.png`(검색 babel→4/53·@babel/core 미저장 선택·포커스 유지·staged 표시·펼친 기록 단일 요약+기준값+중첩 원본) + `root56-selfuse-390-cleared.png`(초안 지움 후 편집기·0/4·검색창·넘침 없음 — 기록 영역은 뷰포트 아래라 본인 화면으로 확인하지 않음). 390에서 후보 닫힘·기록 펼침을 각각 유지한 실측은 Root `root56-final-history20-actual-Chrome-proof.json`에 귀속. 미드스트링 `babeXl` 캐럿 유지·Backspace 복구·선택→지우기 무저장 확인. live 2 inputs/1 audit은 손대지 않았다.
- 주장하지 않는 것: 향후 upstream 릴리스 호환 예측, 네이티브 재실행, 24시간 가동, 전체 UI 합격. 신규 자연 워커(run-54b040e5 webpack-cli)는 56 범위 밖.

## runtime-revision57 webpack-cli 7.2.3 + 읽기leaf 관측성 (2026-10-19, Muse Spark1.3 구현·Root 감독) — TARGET FREEZE + APP FIX SLICE

- 대상: webpack-cli 7.2.2→7.2.3 (main, devDependency, Web example 범위). 수락 RNWeb(`a344d0e8`/`b4bf3187`) 대비 실제 변경 2파일 7+/7-(`example/package.json` 기술자, `yarn.lock` 기술자·버전·체크섬·선택적 toml peer `^3||^4`→`^3||^4||^5` widening, 의존성 집합 불변). 누적 묶음 diff(15커밋·22파일)와 2파일 후보 delta는 다른 범위다.
- 실제 앱 UI prepare: `run-54b040e5` → 기준 `nitro-main-rnweb-20261019`, 1차 클릭 05:16:10.784Z 409 막힘(base 미READY·계승 tsx 0/1, 원인 단정 없음·원시 보존) → Root 직접 closure fresh 확인 → 2차 클릭 05:17:50.577Z DONE(op `prep-run-54b040e5-nitro-main-rnweb-20261019`, 생성 05:17:52/갱신 05:17:53Z). 격리 작업트리 `reviews/prep-nitro-main-rnweb-20261019-webpack-cli-7-2-3`, 브랜치 `codex/review-webpack-cli-7-2-3`, head `93c9b89ce00aacedc94dfec60bfafec4abc32cb4`, fp `abacbcc69c782bdee637c3507549fea28fd95765dbaeb35276e0416b558f034a`. FREEZE 후 Root 7명령 전부 RC0(immutable·prepare·type·lint·Jest 6묶음22·Web 기존성능경고3·packed 3조건+엄격TS) + lib46·Nitrogen80 바이트 동일 + 실제 Chrome Home/direct/hook/states+Back·볼륨100→50·390 무넘침무오류 → `root57-stable-QA-acceptance.json`(05:20:36Z, accept-with-notes).
- 실제 앱 UI 파일 가져오기로 `nitro-main-webpack-cli-20261019` 등록(매니페스트 sha256 `2910358a…c9c4c81`, 고유1+계승RNWeb1, 게이트10, Root 서면승인 후) → 9묶음·21 UNIQUE ready(nitro20+calendar1, import 후 계상). 후보원본 9 payloads 불변, 기존 네이티브 증명은 원본에만.
- 읽기 flap(기지 2회: 05:16 prepare 409 계승 tsx 0/1, 05:29 work보기 계승 RNWeb 0/1·재검증필요): 직접 closure·혼합 18 probe·task 진단 12 poll 전부 ready(음성 증거, 원인 미확정). 코드판독+I/O·자원압박·동시편집·지문읽기실패는 배제하지 못하므로 trigger는 UNCONFIRMED로만 기록. 확정 결함은 leaf 소실(중첩 사유 버림·0/1만 보고).
- 관측성 수정(승인범위, readiness·지문·게이트·lease 불변): `batches.py` 평가済 sub-result만 포맷하는 bounded leaf(`cause`는 stale 항목에만·fresh 4키호환, 결과 `leaf` ≤500, wrapper보다 최심leaf 우선, 재평가·재판독 없음) + prepare 거부 `leaf:` 접미 + `serve.py` work보고 `leaf` passthrough + `dashboard.html` `curQAHead` 비준비+leaf 때만 `하위 원인 보기` 단일 disclosure(`esc()`·기존 provnote·`data-dk="qa-leaf"`·390 래핑) + `currQaFp`에 leaf 포함(원인 변경 시 재그림). 회귀: LeafCause 6(3단 missing/STALE·fresh호환·무변이·호출계수1회구조·경계·순환종료) + work투영 + prepare거부 + 렌더러(배치·fp·data-dk·실제esc hostile). 초회 155중 154 + 자작assert 1패(로그보존) → 수정 후 UI스위트 RC0. Root 독립 전 753 RC0/159.680s + Py39 155 RC0/70.892s + node --check RC0, 67해시 전후 불변. Yarn peer·Web 3경고 보존, 신규 네이티브·mic 없음.
- 합성 fixture 분리: `muse57-diag/leaf-preview.html`(0/1 blocked 1게이트, 장문 leaf+hostile, 실제 렌더러·esc·스타일, 390 래핑, "QA fixture; not a captured production failure")는 Root 390 Chrome synthetic으로만 검수. 운영 실패 날조·운영 상태 변조 없음.
- 동시 외부 변경(본인 비저작, 보존): 05:14:33Z `serve.py` 개요 chat cap 50→200 + `tests/test_serve.py` 신규 1 test(51 chat records)·serve 67 RC0/30.466s. 67전체불변 주장 안 함. 대상 바이트·QA와 무관.
- 자가실사용(새 백엔드 새로고침 후): kickstart RC0(06:09Z, idle 확인 후, job/lease 비어있음) → work 현재검증됨 10/10·원인없음·leaf 미표시 정상 → 묶음 상세 게이트10·증거링크·15커밋22파일 확인. 데스크톱1280 실측 열람 + 390 실측 열람(파일명 역전 정정: desktop.png가 실제 390x844, desktop1280.png이 실제 1280x800). 단, 1280 프레임에 미해소 불일치 OPEN: 집계 pending5/verified15 + webpack 헤더 0/1·게이트진행중 vs 펼친 내부는 1/1·검증완료. 그 프레임의 실패 API payload를 확보하지 못했고, 직후 fresh 판독(06:15:12Z 1/1·leaf없음)은 earlier frame을 설명·해소하지 못한다. source/fingerprint 읽기 실패 배제 불가. 다음 진단 우선순위(원본 transient와 함께)로 유지, all-clear 아님.
- 미해결·비주장: 백로그 전체완수 아님. 최신 스캔 05:53Z 양쪽 autoON(1800), queued16·review31+1·operator 질문 hold는 Root 판독 시점값(변동 가능). 공개 쓰기·병합·배포·24h 주장 없음.

## runtime-revision58 목록관측 읽기일관 읽기전용 slice (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND
- 계보(혼동 금지): 원본 67 동결 후 Root 독립 FULL760 RC0/171.446s + Py39 162 RC0/77.886s + Node 0. FULL 이후 변경은 `src/openmainty/dashboard.html` + `tests/test_work_ui_logic.py` 2경로뿐. 최종 focused 양쪽 Python 2+2 RC0 + Node 0, 최종 67해시 동결 `root58-final-app-freeze.json`. FULL760이 최종 HTML에 돌아간 것으로 주장하지 않는다.
- 구현(동일 envelope, 재평가·재판독·캐시·신규 evaluator 없음): `serve.py` `api_batches`가 배치당 evaluate 1회만 수행하고 카드와 `batches.py` `summarize(precomputed=)`가 그 결과를 공유(이후 내부 이중관측 제거, 누락분은 미평가=validating fail-closed). 카드 실패맥락은 `batches.py` `card_diagnostic`이 만든다. 카드 `evaluation`은 bounded first-failure(사유≤3·leaf·상속≤3·스냅샷≤6+생략수) + 같은 envelope 자식카드 재사용 descendants(깊이2·잘림명시). 중첩은 provenance를 별도연산으로 표기하고 부모 `cause`를 원본으로 보존하며, stale 부모+ready 자식에는 disagreement 표식을 달아 자식 성공이 부모 실패를 해소·설명하는 것처럼 보이지 않게 한다. clean=false는 `source cleanliness check failed`(편집 단정 없음), 지문차이는 mismatch(특정파일 단정·stderr·덤프 없음), live 지문 부재는 빈값(None 문자열 금지).
- UI(의미동일성, ID 단독 경고 없음): 목록/상세 obs ID가 달라도 개수·첫실패원인·묶인원본이 같으면 조용. 의미가 다르면 분리 표기 + 미검증 합격·병합가능 문구 억제 + 원본 실패 흔적 esc 기술접힘 + 읽기전용 다시확인. 다시확인은 단일 가드 목록 렌더러로 보이는 집계·카드와 숨은 의미를 같은 응답에서 함께 다시 그리며(숨은갱신 분기 삭제됨), 요청·화면·분리본문 가드 + 교체 시 접힘·포커스·스크롤 복원. 레인 표제는 통과기록과 현재검증을 구분(`통과 기록 있음 · 현재 확인 필요`).
- 실제 게이트 스키마 버그(Root Chrome exact-HTML fixture 발견, Muse 수정): `/api/batches` 카드 게이트는 평탄 `inputs_head`/`inputs_fp`인데 `gateStale`이 중첩 `g.inputs`만 읽어 카드에서 항상 false → stale 통과기록 카드도 `검증 완료`. 상세(중첩)는 정상이라 차이 발생. 공유 순수 `gateStale`이 두 실제 스키마를 정규화하도록 수정 + 양쪽 모양 테스트(평탄 stale 감지·동등 조용·신원없음 비stale). 서버·readiness·정책 불변.
- 합성 negative Chrome(출하 스크립트 그대로+배너+fetch mock, 운영 아님): 목록 0/1(계승실패 흔적)+상세 1/1 → 실제 재확인에 보이는 목록·집계·카드·상세가 함께 1/1로 전환, 기술접힘 보존, hostile 리터럴·DOM이미지 없음·390 래핑, ID만 다르고 동일한 관측은 조용. 제거된 재확인 버튼에 포커스가 남는다고 주장하지 않으며, 합성이 운영 flap을 재현했다고 주장하지 않는다.
- 운영 실측: Root 1197/390 실제 Webpack 1/1·요약 20+calendar1 현재 ready. 원본 trigger는 STILL UNCONFIRMED/open. idle 전제 07:07Z jobs[]·lease empty + kickstart 1회 RC0(PID 26105→15926, 24h 주장 없음), 양쪽 06:58 스캔 fresh. 현재 nav 질문 4건(earlier 3 아님)·미등록 9건 유지, 답변 날조·58 대상업그레이드 없음. Nitrogen 원본 accepted native50/52 보존, 58 네이티브 작업 없음.
- 영수증: 초기 focused 실패 2건 + 불완전 log3은 보존되며 최종 green이 아니다(구현 수정이 섞였으므로 전부 하네스 결함이라 말하지 않음). gate 평탄 신규모 finding 기록. 영구 백업 revision58은 Root 수행 전까지 완료로 말하지 않는다. 전체 UI·백로그·공개완료 주장 없음.

## runtime-revision59 paired 플러그인 연결 slice (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 신규 업그레이드가 아니라 이미 적용된 babel-plugin 0.21.4를 기존 RNWeb 통합에 연결한 것이다. 렌더된 검토 파일가져오기로만 3회 등록(RNWeb full→2/2, Webpack full→자체1/1+계승2, RNWeb 한글→2/2 재등록). 미등록 9→8, nitro 21+calendar 1 = unique 22.
- 기존 웹 10게이트·21개 증거파일 그대로, 새 소스·네이티브·전체테스트 59 없음. 67소스·index·보호refs·원본runs/proofs 보존, git diff --check RC0(소스 diff가 없다는 뜻 아님; 기존 WIP 보존). 자리표시 draft는 가져오지 않았고 검토된 full+한글 JSON만 등록했다.
- 재현 59 확인: Root가 07:48Z 실제 실패를 목격(목록 21/검증중14/ready7, RNWeb 헤더0/2·상세1/2). 07:52Z 원본 실패 reportHTML 확보, leaf는 commitlint config-conventional 지문 변경. 실패 evaluator 스냅샷은 없어 원본 trigger는 여전히 미확정이며, 새로고침 성공은 수정이 아니다.
- 모바일 요약 20.8px은 후속 과제로 남기고 전체 44px 합격으로 말하지 않는다. 남은 8건(7 next 마이그레이션 + video 6.19.3은 공식 릴리스 기준 전용 네이티브 검증 필요)과 질문 5건(시점값, 답변 날조 없음). 24h·공개 주장 없음.

## runtime-revision60 읽기 실패 안전 처리 slice (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 확정 결함과 수정: git 읽기 실패를 빈 성공 신원으로 돌리던 경로(`_git_z` nonzero→`[]`, UNREADABLE 문자열·조용한 스킵)를 전부 `SourceUnreadable` fail-closed로 교체. 읽을 수 없음은 unknown/재시도 중단이며, 실제 편집의 stale과 구분된다. 불완전 증거는 인증 불가, 미증명 후보는 자동 커밋·모델 재실행 불가. 이 경계의 안전한 인앱 복구는 아직 없어 차단 후 명시적 조정이 필요하다.
- 불변식: 유효 지문 알고리즘·306파일 말뭉치·골든 `3eda7b0b…cfd766c53`(Root 독립 frozen59 연산과 일치) 그대로. 07:48/07:52 원본 flap trigger는 여전히 미확정이며, 합성 결함이 원인을 설명하지 않는다.
- 검증: 신규 회귀 20개(읽기실패·삭제구분·노이즈·골든·증거보존·재개 무모델/무스테이지) 통과. Root 독립 FULL780 RC0 + Py39 239 RC0은 최종 CSS 포커스 1줄 수정 전에 freeze 바이트로 수행했고, 그 뒤 기존 UI/Node 2+2만 추가 확인했다(전체 780을 최종 HTML에 대해 돌렸다고 말하지 않음). 초기 자작 1실패·중간 15+1 실패는 보존하며 하네스 탓으로 돌리지 않는다.
- 운용 관측(OPEN 잔여): 08:57:56 nitro 21건 중 ready14·validating7 재간헐, 08:58:25 devtools 2/2·f77f 후보 기대지문 일치는 별개 관측으로 08:57 실패를 설명하지 못한다. 미등록 9·질문 5건은 시점값. 보호 201파일·23runs·index/refs 보존, 네이티브 60 신규 없음·50/52 미재실행. 백엔드 15926→39765 지원 새로고침, 스캔 08:34·다음 09:04 periodic OnDemand/autoON 유지, 자가 품질가드는 08:51:53 정상 해제. 24h·백로그완료 주장 없음. 영구 백업 60은 Root 검증 전까지 미완료.

## runtime-revision61 미등록 후보 보고서 가독성 slice (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 보고서가 저장 증거만 쓴다: 저장 판단·분석·최종 리뷰는 저장 원문을 그대로 표시한다. full identity 대조는 `_read_review_scope`가 저장된 run state와 scope 파일의 base40/head40/fp64를 맞추는 범위에 한정되며, 그 매칭은 당시 역사 기록이지 현재 소스 인증이 아니다. 부분·형식오류·과대·경로이탈은 명시적 예외 상태로 두고, live 편집 뒤에도 review_scope는 recorded 역사로 유지된 채 현재 source/currentQA 증거만 stale·재검증 상태로 바뀌는 것이 `test_recorded_scope_stays_history_after_live_edit`의 검증이다. 첫 화면은 수정 내용·Muse 검토 그룹의 짧은 요약+파일 수만 두고 전문은 접힘, 공용 모바일 44 규칙을 재사용한다. unknown 분기의 서버 reason 누락은 최종 한 줄 수리로 보존한다.
- 변경 5경로(source 2개+test 3개), `tests/test_serve.py`는 순변경 없음. Core FULL795+Py39257은 첫 freeze(09:49~09:52) 시점이며, UI2는 Root 34/9+1197/390 실제 검수, UI3은 한 줄+실제 렌더러 회귀 후 Root 34/9+fresh 1197+합성 390으로 확인했다. 795를 최종 UI3에서 재실행한 것처럼 말하지 않는다.
- 3d56(@types/react)은 원래 앱 worker가 09:08:25 종료했고, 3파일 선언+lock 8+/8- 변경을 계획 lock-refresh와 실제 선언 변경의 차이 그대로 전문/diff로 추적한다. 미등록 QA로 유지하며 신규 통합·기기 완료를 주장하지 않는다. run-56678721은 앱 안에서 자연 생성되어 저장 분석·리뷰 범위가 연결됨(Root readback), 별도 타깃 유지보수가 아니다.
- 실패 이력은 보존한다: 첫 실제 제품 JS 구문 3건, 테스트 측 escape·추출·영역 실패, UI3 md 스텁 조립 구문 1건. 원인과 단계 freeze에 각각 남기고 모두 하네스 탓으로 뭉뚱그리지 않는다.
- 10:16:10 운영 영수증: 2저장소 auto/executeON, nitro 10:09:03·calendar 10:09:06 스캔 fresh, 다음 10:39, jobs/lease idle, waiting-review 37+1. 검수 잠금 77530은 09:57:38 정상 해제, dashboard는 39765→23070 지원 재시작 1회 후 유지. 정기 서비스는 periodic OnDemand이며 24h 연속가동으로 말하지 않는다.
- 보존 217파일·24원본 scope 사전감사·index/보호refs/원본 a101/evidence15 그대로, 새 네이티브 0. 원래 간헐 준비상태 flap은 OPEN·trigger 미확정이며, 60 hardening이 원인을 규명한 것이 아니다. 남은 범위: safe unavailable 후보 identity 복구·추가 미등록 후보·5질문·전체 UI 합격. 영구 백업은 Root verified copy 전까지 PENDING.

## 상시 운용 원칙 (standing workflow — 매 세션 적용)

- OpenMainty는 OpenMainty 자체로 운용한다: 렌더된 실제 UI를 직접 열고 써 보며 불편·버그를 찾고, 고치고, 리로드 후 실제 브라우저(desktop·390)로 다시 확인하고 증거(스크린샷·경계 실측)를 남긴다. 소스만 보고 "좋아 보인다"로 끝내지 않는다.
- 대상 저장소의 prepare/followup/import와 모든 증거 등록은 반드시 앱 내부 controls를 통하고 같은 source-bound run/batch 신원으로 추적한다. 별도 터미널 세션의 직접 대상 정비를 성공 라벨만 붙여 들여오는 지름길을 쓰지 않는다.
- 미발명·미단정: 없는 답을 지어내지 않고(#279류 실제 제출은 미수행이면 미수행으로), 초록은 fresh 판정으로만 말하며, 일시 관측은 미해결로 남긴다. 사용자·원본·보호 refs·index·runs/proofs는 보존한다.

## revision63 감독 기록 (2026-10-19, Muse Spark1.3 실행·Root 감독 — DOCS APPEND ONLY)
- 실제 앱 prepare 1건(run-56678721→devtools base 40a6914, codex/review-* app-controlled, lane next) + followup 2건(fu-e88e77d9→8359, fu-9cabff7d→bf63e72147c6/fp 0c55fddc). 원본 run 파일·증거 280파일 바이트 불변, 등록목록(index.json)은 승인된 새 행 1건만 추가(나머지 9행 직렬화 시 원래 SHA 0d4e28… 재현), Git index·보호 refs 불변. 첫 감사 실패는 Root 기대값 오류로 보존되며 실제 손상 없음.
- 원본 plugin 분석 오류(구 피어·skew 지원 단정·lock-only 계획 vs 실제 range 변경, 미충족 YN0060 NIT 면제 CLEAN)를 신 source-bound 검토로 supersede, 원본 QA 재바인딩 없음.
- Root 첫 loaded-config RC1(실제 로드 파서 8.66.0 중첩 복사본; require.resolve 증거 불충분) 후 대상 dedupe로 실제 로드 양쪽 8.71.2 확정. 최종 Root 8검사 RC0 + Jest 6스위트 22 통과, 80 생성물 base blob 일치·46 lib 출력 accepted-base 일치. 초기 Jest 3실패는 lib 미빌드 선행조건 실패로 원본 보존.
- 등록 batch nitro-next-eslint-pair-20261019(고유 2·계승 devtools 2·10게이트·증거 24, next). 등록 초안 v1은 policy/kind/head/narrative 오류로 등록 전 거부(v1 보존), v2 승인 해시 ba091547/10076B 그대로 UI 파일선택 등록(별도 미리보기·최종제출 버튼 조작 없음).
- UI 도구 RefNotFound 2건·파일선택기 부재·허용경로 거부는 도구 조작 문제로 구분, 동일 바이트 복사 후 picker 등록. 네이티브 신규 주장 0.
- release-it run-9f8bcebb 자연 시작·완료는 독립 QA 수락 아님. 서비스 시각은 영수증 있는 것만 사용, 24h 주장 없음.
- 최우선 미완료: 원래 readiness 실패 ROOTCAUSE 미확정(재읽기 완료처리·증거재바인딩 금지), generic peer 정책 gap, 사이드 뱃지 stale(37 vs 39, reload 회복).

## runtime-revision65 watchman 쿠키 flap 수정+관측 slice (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND
- 확정 메커니즘과 증거: watchman sync 쿠키(`.watchman-cookie-<host>-17185-<n>`)가 linked worktree(.git 파일) 루트에 약 60초 주기로 약 20ms 머문다. 증거 `claude65/root65-transient-entry-probe-f77f.json`, `root65-cookie-lifetime-f77f.json`(20~23ms), `root65-clean-race-probe2-same-read.json`(29560회 중 9회 not-clean, 같은 porcelain 읽기마다 `?? .watchman-cookie-…`, sweep 초에 집중), `root65-watchman-mechanism.json`. 분기 셋: clean 실패→"uncommitted changes"→계승 미증명 연쇄(57형), 해시 유입→"fingerprint changed"(59형 잎·f77f 지문변경과 정합할 뿐 증명 아님), 소멸 시점과 겹치면 `SourceUnreadable`→"unreadable" 분기도 가능하나 귀속 프레임 없음. 정렬 캡처(통상 GET /api/batches를 sweep에 맞춤, 수정 전): 13:27:08 tooling 4/5 branch A, 13:28:08 webpack-cli 0/1 branch B, 13:30:08 tooling 4/5 재현(원문 `flapwatch_aligned/NEG-ALIGNED-*.raw`), 13:29:08 OK — 4회 중 3 NEG. 비정렬 30초 폴러(별도): 13:29:11 rnweb 0/2+webpack-cli 0/1(계승 rnweb 0/2=57형) 1 NEG/48회. 이후 별도 평가는 회복. 원래 57/59/60/63 각 프레임의 범인 경로는 미확보이므로 과거 귀속은 주장하지 않는다.
- 수정: `runner._noise_rel`에 쿠키명 1규칙(`_is_watchman_cookie`, basename 일치·접두사, 전 깊이; dotfile 일반·실제 untracked는 그대로). `_worktree_changed`는 기존 `_NOISE_PATHS`에 쿠키 술어만 추가(TRACKED dist 편집은 여전히 실변경). `_snapshot/_source_clean/_git_head`는 동일 반환 래퍼(`_snapshot_status/_source_clean_diag(위반 상대경로≤160)/_git_head_diag`)로 분리, `live_map_with_diag`는 단일 패스·live 값 바이트 동일.
- 관측 계약(수정과 별개로 유지): 실패 리프마다 같은 응답에 체인(parent→…→leaf)·주키·라이브키 종류+worktree·기대/실측 short12+clean·reason_code·category/op/rc·offending 경로·`untracked_sample`(≤5, 같은 스냅샷, 이름만)를 둔다. stderr·파일바이트·시크릿은 절대 내보내지 않는다. 영속 기록은 `diagnostics/readiness-negatives.jsonl`+상태파일(`batches/` 제외 — `*.json` 글로브가 batch로 오인하므로), 상한 200줄/256KB·회전, 동일 서명은 회복까지 억제(suppressed/last_seen, 상태 플러시 ≤60초/키), 6시간 heartbeat, 회복은 무추가·기존행 불변. 기록은 `/api/batches·/api/batch·/api/work`·prepare 거부에서 최상위 평가당 1회, CLI는 무기록·무충돌, Threading lock+고유tmp+os.replace, 항시 best-effort.
- UI: `qaDiagFirst`(사실·한글 첫줄, 일시적 단정·무변경 주장 금지; category 한글 매핑 `DIAG_CAT_KO`) + `qaDiagSecond`(dep/target+mono worktree) + `qaDiagChain` + `qaDiagTech`(.mono 원시 토큰 전용)를 `qaDiagBlock`으로 작업뷰·묶음상세·목록관측에 동일 렌더. 모든 보간은 `esc()`, data-dk·리페인트 의미는 불변.
- 테스트 계보(실패 보존): 자작 focused1 3실패(신규 테스트 전제 오류 2+취약 단언 1 — lone 쿠키는 수정 후 정상이므로 실파일 트리거로 교체), focused1b/1c 각 1실패(단언 순서·기대/실측 혼동), full1 1실패+2에러(자작 api_batch live 형태 버그 1+기존 strict mock 래퍼 2건 `**kw` 전달로 유지, 단언 불변). 최종 자작 focused 23 OK·FULL816 OK(기존 795+신규 21)·Py39 278 OK, 전부 임시 HOME. Root 독립 동일 바이트 FULL816 RC0 163.1s·Py39 278 RC0 103.6s, freeze 9경로 sha 일치, 보호 350파일·2문서·refs 불변. 동일읽기 A/B 28467회 중 쿠키 13회 구규칙 전부 not-clean→신규칙 전부 clean·신규 not-clean 0, 평가비용 동등. 대시보드 launchd kickstart 14:12Z(pid 23070→10171, jobs idle 확인·스케줄러 불변), 수정 후 정렬 캡처 1차: 14:13:31 요청 1건은 180초 무응답(가용성, 준비상태 음성 아님), 나머지 정상(부하로 40~57초 소요라 sweep 겹침 증거가 약함). 2차 캡처 진행 중, 최종 판정은 Root.
- 가용성 소견(OPEN, 본 코드 회귀 아님): 재시작 직후 14:13-14:18Z 부하 평균 ~23+여분 페이지에서 평가 엔드포인트 적체(`/api/batches` 180초 무응답 1·overview 120초 타임아웃·serve CPU ~90%). 매 폴이 전체 closure를 재계산하고 동시 폴이 곱한다. 이번 slice에서 손대지 않고 기록만 한다.
- 자가사용: 실브라우저 1280x900+390x844에서 작업뷰·묶음목록·eslint-pair 상세·main 8종 상세를 열어 초록(하위원인 블록 없음)·무넘침을 픽셀로 직접 확인(PNG 5종 `claude65/muse65-browser/`). 부정 렌더는 라이브에서 조작하지 않고 실코드 기반 합성 판넬(`claude65/muse65-qa-fixture.html`, "QA fixture; not a captured production failure" 표기)로만 확인했다.
- OPEN 잔여: 과거 프레임 개별 귀속 없음, generic peer 정책, 사이드뱃지 P2, 아래 UI 백로그, 후보/질문. 24h·전체합격 주장 없음.

## revision65 UI 백로그 (OPEN, 2026-10-19 — Root 관측 + 자가사용 확인분, 미수정)
- 390 헤더 타이틀이 한 글자로 잘림("유"/"작업…", 자가 390 PNG에서 직접 확인).
- "질문 있음" 토스트가 하단 실행중 작업 바와 겹침.
- 재시작 후 첫 로드가 10초 넘게 스켈레톤(자가 관측: 작업뷰·묶음목록 각 ~20초+ 로딩).
- 사이드바 작업 타이틀 잘림("relea…", "eslin…", "web…", 자가 1280 PNG에서 직접 확인).
- 사용자 보고서에 날것 용어: "devtools-verified", "Root 실제 probe RC1"(자가 작업뷰 PNG에서 직접 확인).
- 묶음 요약 문구 단어 반복("main 개발 도구 검증 검증 완료", 자가 390 묶음 PNG에서 직접 확인).
- run_proof_stale 첫줄에 날것 스텝 토큰(review=unknown) 잔류.
- 레인에 통합이 없는 묶음은 빈 map 키로 일반 "읽기 실패" diag 행이 나감.

## runtime-revision66 대시보드 동시 폴링 가용성 slice (2026-10-20, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND
- 문제(인시던트): 14:13-14:18Z 2026-10-19, 재시작 직후 부하에서 `/api/batches` 180초 무응답 1건·overview 120초 타임아웃·serve CPU ~90%. 준비상태 음성이 아니라 가용성 적체다(전 slice `claude65` 기록과 정합).
- 원인: 매 GET이 전체 closure 읽기 패스를 처음부터 재계산한다. N 동시 폴러 = N 패스(burst 16요청에 서버 CPU 49.7초/26초 wall, `distinct_obs=16`으로 공유 0 증명). Root live 측정: 단일 batches 4.59초/overview 4.20초, burst p50=max=13.4초.
- 수정(계획 `claude66a/runtime-revision66-plan.md`, 승인 `claude66a/msp66a-t2-implement.txt`): `serve._live_for_batches`에 읽기 패스 합류 게이트(stdlib Lock/Condition, 신규 스레드 0 — 리더는 일반 요청 스레드). 키는 배치 id가 아니라 `batches.read_keys(closure(...))`의 정확한 읽기 키 집합(`wt:`·`cand:`·`_base_key`)이며, `live_map_with_diag`가 같은 함수를 순회하므로 키·맵 drift가 불가하다. 차세대 신선도: 도중 도착 요청은 k+1 세대를 타고, 도착 이후 시작된 세대에서만 소비한다(합류 즉시참여는 최대 1세대 묵은 소스로 오인하므로 기각). 실패 세대는 각 대기자가 자기 예외 인스턴스로 체인 raise 후 기존 엔드포인트 오류 경로로 fail-closed(rc=124는 예외가 아니라 공유 `(None+diag)` 데이터이므로 전원 동일 not-ready·동일 diag). 대기 예산 150초(=프로브 30초의 5배) 초과 시 `ReadGateTimeout`, 무공유 재읽기 없음(쐐기 상태에서 재읽기는 적체 재생). TTL·last-good 없음, 소진 시 항목 삭제. evaluate/summarize/card_diagnostic·obs 발행·`record=True` 위치는 전부 요청별 그대로.
- 불변: fingerprint·게이트·노이즈·reason 코드·diag 스키마, `runner._GIT_PROBE_TIMEOUT=30`(사용자 소유), `dashboard.html`, overview 이중 evaluate.
- 30초 타임아웃 상호작용: 느린 git → `SourceUnreadable`(rc=124) → 공유 not-ready + 동일 diag 리프, `readiness-negatives.jsonl`에는 같은 서명당 회복 전까지 1줄(revision65 dedupe 유지 — 공유 프레임의 N개 동일 음성도 1줄). 적체 자체를 제거하므로 프로브가 한계에 걸리는 일이 줄어든다. 값·라벨 변경 없음.
- 테스트 계보(실패 보존): 신규 `tests/test_readiness_gate66.py` 14종 — C1 키 3종(키=live 집합·내용변경 시 미공유·batches/overview 공유), (a) 8동시→2패스 동일, (d) 순차 무재사용, (b) 늦은 도착이 변경 후 헤드 확인, (c) rc124 공유 fail-closed, C3 공유 음성 1줄+회복, (c2) raise 세대별 인스턴스+회복, (e) obs 고유+의미 동일, C4 2종(대기 만료 무재읽기·overview `{}` 유지), C5 4경로 공유쌍 불변, (g) 실서버 8클라이언트. focused1 13/14 — (c2) 실패는 소스 버그가 아니라 테스트 정렬 결함(실패 세대가 마이크로초에 발행되어 코호트가 같은 항목에 모이기 전에 구항목 삭제, 뒤늦은 도착이 정상적으로 새 항목 시작). `_FailFirst`에 `wait_before`를 넣어 첫 실패를 코호트 주차까지 보류하는 테스트만 수정. focused2 (c2) OK·focused3 14/14 OK·focused4 기존 190 OK·full1 831 OK·py39-1 204 OK, 전부 임시 HOME(로그 `claude66a/muse66a-focused1..3.log`, `muse66a-focused4.log`, `muse66a-full1.log`, `muse66a-py39-1.log`, 실패 로그 포함·무삭제). Root 독립 동일 바이트: FULL 831 OK 238.8초(`root66a-independent-full.json`)·Py39 15모듈 293 OK 140.7초(`root66a-independent-py39.json`), freeze 70파일 sha 일치(`freeze66a-sha256.txt`), 인덱스 c9498c30·refs 불변, 실 `~/.openmainty/diagnostics`·레지스트리·runs 인덱스 무손상. 변경 파일은 `serve.py`·`batches.py`(키 유도만)·신규 테스트뿐(`runner.py`·`dashboard.html` 불변).
- Root 실측 A/B(실데이터, GET 전용 임시 2서버, 15배치, N=8, `root66a-ab-real-summary.json`, R0 old→new·R1 new→old): burst 8x2 `/api/batches` p50 old 35.7/27.3초 → new 22.8/23.1초, 서버 CPU 110/106초 → 66/66초. mix 8x2 p50 batch 5.1/5.8 → 3.7/3.8초, batches 27.9/28.0 → 22.0/22.2초, overview 28.4/28.4 → 25.6/26.5초, work 6.1/5.8 → 3.2/3.3초, 서버 CPU 258/257 → 150/154초. 4런 전부 readiness 바이트 동일·0 에러·negatives 0.
- Root live :8901 전후(`root66a-live-before-after.json`, 동일 프로브 N=8): 전(pid 23835, 구코드, 17:15Z) 단일 batches 7.4초, burst p50 26.7초·CPU 76초, mix p50 batch 4.4/batches 20.5/overview 23.3/work 5.2초·CPU 193초·wall 106초. kickstart 17:18:09Z(pid 23835→28181, 전제조건 대시보드 작업 0·스케줄러 워커 null·TUI 118초 quiet·스케줄러 미실행, `root66a-kickstart.json`). 후(pid 28181, rev66, 17:18Z) 단일 batches 5.4초, burst p50 15.9초·CPU 42초, mix p50 batch 3.2/batches 16.0/overview 19.3/work 3.0초·CPU 104초·wall 87초. 전후 readiness 동일(15배치 29/29 ready)·0 에러. 본 slice로 고쳐지지 않은 것: 요청별 evaluate CPU(overview summarize 패스·증거 재해시)는 여전히 N에 비례하므로 overview 개선이 가장 작다.
- OPEN 잔여: overview 이중 evaluate(후속 후보), evaluate 패스당 증거 6187파일/108.5MB 재해시, 테스트-env pop 관례(현행 유지·향후 정리 후보), revision65 UI 백로그 그대로.

## revision66-S1 UI 백로그+사이드뱃지 slice (2026-10-20, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND
- 범위: D3 UI 백로그 8건 + D4 사이드뱃지. 수정 파일은 `dashboard.html`(123줄)·`serve.py` diffstat 6줄뿐. rev66 동결 바이트 위에 구축했고 rev66 로직·`runner._GIT_PROBE_TIMEOUT`(사용자 소유)·batches/MAINTAINER/게이트 테스트는 불변.
- 수정: 질문 카드 전부 표시(최대 8+나머지 보기, repo 화면 동일; `slice(0,4)`가 #279를 자르던 원인 제거), prepare 기준 묶음 레인 인식 기본값(main 후보→첫 ready main, next 후보→첫 ready next, 기억은 레인별; 기본값이 엉뚱한 레인에 찍히던 F3 2회 실측 해소), 계승 문구 중복 제거(`검증 검증 완료`→`검증 완료`), diffstat 한글(`N개 파일 변경, +A/-D`; 과거 기록은 `(과거 기록)`), 기술 정보 줄은 tooltip 전용, vstat 한글 매핑(`review=unknown` 첫줄 누출점 `qaDiagFirst` 수정), 토스트를 하단 바 위로(bottom 76px), 잘림 항목 title tooltip, 390 헤더 `min-width:0`(실측 37px 박스/100px 텍스트에서 확인), 진행 중 항목 분리(`진행 중 N건`행), 조용한 폴링에 뱃지 전용 새로그림(`renderCounts()`; 작업 중·타이핑 중 건너뜀 폴링은 상태바만, ansKeep/dkKeep 그대로).
- 테스트 계보(실패 보존, 정직 기록): 자작 focused 11 OK. full1 842 중 3실패 — 전부 자작 변경의 하네스 여파(신규 `defaultBatch` 미추출, `renderCounts` 스텁 부재, diag 스코프에 stepKo/vstatKo 미포함)이며 소스 회귀가 아니다. 수정 과정에서 정정: `muse66-s1-full.log`는 실패런이 아니라 후속 1실패런에 덮인 상태이며, 원 3실패 내용은 MSP 와이어 로그에만 남고 Root가 1실패본을 `root66-preserved-muse66-s1-full-run1.log`로 보존했다. 기존 테스트 3건은 Root 지시 동작 변경분만 최소 수정(레인 인식 기본값 단언+F3 고정 케이스, counts 스텁+단언, diag 스코프+한글 vstat 단언). full2 842 OK·Py39 18모듈 308 OK(15 rev66 모듈+s1·prep_lane·sidebar), 전부 임시 HOME. Root 독립 동일 바이트 FULL 842 RC0·Py39 308 RC0, freeze sha 일치. 재시작 ~18:00Z(pid 38387), readiness 불변(nitro 28/28·calendar 1/1).
- 자가사용(격리 브라우저, 읽기 전용): 1280에서 질문 카드 5건 전부(#279 포함) DOM+PNG 확인, 묶음 목록에 `검증 검증` 없음·진행 중 행 없음(실행 중 작업 없음과 정합), 작업보고에 `2개 파일 변경, +30/-30`·날것 `file(s)` 없음, next 후보(metro-config)는 next 묶음·main 후보(video)는 main 묶음이 기본 선택됨(prepare 미클릭), 390에서 헤더가 한 글자 잘림 대신 말줄임(`작업 …` PNG 직접 확인). 토스트는 자연 발생 없어 미관측. 조용한 폴링 30초+ 관측에서 뱃지 안정·에러 없음·리로드 없음; 37→39형 전이는 관측 기회 없어 단언하지 않으며 단위 테스트가 논리를 담보한다.
- 미흡 1건(다음 UI slice로): 작업보고 현재 통합줄 `게이트 — 10/10 통과 · devtools-verified`의 `src.status`가 GST_KO를 거치지 않고 날것으로 렌더된다(`dashboard.html:4802`). S1 동결 후 발견이라 손대지 않고 기록만 한다.
- OPEN 잔여: D1 락 재생성·D2 다중커밋·D5 피어델타, 릴리스-it/타입스/jest/commitlint-cli prepare 막힘, 네이티브 기기 QA 연기분. 24h·전체합격 주장 없음.

## revision66-overnight S2/S3/S3.1/G3/G4/S1b (2026-10-19/20, Muse Spark1.3 구현·Root 감독) — UI 경유 유지보수 밤샘 기록
- S2(D2 다중커밋 리플레이): prepare가 기록된 순서대로 `git cherry-pick -n`을 묶음당 상수 건수까지 재생, 머지·히스토리 이동은 변경 전 거부, k번째 충돌이면 abort+작업트리 제거 후 `k/전체+해시+제목` 명시. op 기록에 `commit_list`/`replayed_from`. 단일커밋 경로는 바이트 동일. 신규 `tests/test_prepare_multicommit.py`(오프라인 fixture). 자작 FULL 848 OK·Py39 314 OK, Root 독립 동일 바이트 FULL 848·Py39 314, 재시작 18:26Z(pid 1716), readiness 불변. FREEZE coord 시각 오기(19:05Z라 썼으나 실제 약 18:22Z) — 이후 coord는 `date -u` 실측만 사용.
- S2-USE(실UI, prepare만): release-it 2커밋 나열 후 1/2에서 잠금 충돌로 중단·정리. 여기서 생산 결함 2건이 S3로 편입: P-HIST(재prepare가 결정적 op id를 덮어써 기존 거부 기록 소실 — coord·전사본에만 생존), P-LINE(막힌 op에도 `N개 커밋 순서대로 적용` 표시).
- S3(D1 잠금 재생성+P-HIST+P-LINE): 확인 절차 포함 POST 전용(자동 실행 없음), S2 재생 재사용 후 잠금만 base로 되돌리고 run 기록 intent로 재생성 — berry manifest bump는 `yarn install --mode=update-lockfile`, 범위 내 refresh는 dep 스탠자 삭제 후 동일 명령. D1-a 교정(로그 prose는 argv 금지), 스크립트 차단 env+YARN_ENABLE_SCRIPTS=0 등(`regenerated_by`에 기록, 비밀값 없음), 잠금 델타 가드(후보 closure만 이동, R1 berry/v1 들여쓰기·합집합 그래프·workspace 줄 판정, R6 peer 제외, R8 정확한 엔트리명), 선언 해석 검사(R7, workspace 선언 범위와 일치+나머지 버전은 base와 바이트 동일), 신규 파생 op(`derived_from`, `…-lockfix` 브랜치, DERIVED 커밋), 네트워크·도구 실패 명시. 가짜 매니저 shim은 `--mode=update-lockfile`·SCRIPTS-off를 강제. R2/R3/R4/R5 포함 전부 반영. 자작 FULL 877 OK·Py39 343 OK, Root 독립 동일 바이트 FULL 877·Py39 343+실데이터 4후보 리플레이, 재시작 19:22Z(pid 31717).
- S3-USE(실UI, 재생성 버튼만, 후보당 1클릭+409는 재시도 허용): @types/react 막힘(manifest 인접 충돌), release-it 성공(a67e1fc6), @commitlint/cli 막힘(기준이 같은 줄을 이미 ^21.2.3으로 이동 — stale 정직 거부), eslint-plugin-jest 성공(00ab8211). Root QA wave1 통과(양 파생 전부 rc0+잠금 감사: release-it 무관 이동 0·선언 ^21.1.1→21.1.1, jest 변경 1건). 남은 잔가지 2개는 base head 그대로·작업트리 없음.
- G3-IMPORT: 초안 2건→checker 0에러 승인→`Jest 6/22` 표현을 `Jest 6개 스위트·22개 테스트 전부 통과`로 고친 v2(같은 바이트 복사·sha 일치)→실UI 파일 선택기로 release-it·eslint-plugin-jest 순차 가져오기. readiness nitro 30/30. G2 배치들의 기존 `6/22` 문구는 불변이라 보고서에만 기록.
- S3.1(R9/R10/U1/U4/D1-d): 시도 체인 보존(3연속 시도 테스트), 막힌 op의 명시적 `retry:true` 재시도+잔가지 삭제 4조건(a 기록 일치·b base head 정확·c 작업트리 없음·d 경로 없음, `--force` 금지)+시도 상한, 충돌 경로 기록+정직 라벨(잠금만/선언줄인접/중립), 파생 칩 상태 게이트, D1-d 인접 선언 재적용(base 바이트+해당 줄만 교체 후 JSON 단일키 검증, stale은 `기준이 같은 의존성 선언을 이미 변경함(<범위>)` 거부). 자작 FULL 899 OK·Py39 365 OK, Root 독립 동일 바이트 FULL 899·Py39 365+실데이터 D1-d probe, 재시작 20:17Z(pid 50739).
- S3.1-USE(다시 시도만): @types/react 성공(7bee72a7, manifest-adjacent, attempts 1), @commitlint/cli 정직 stale 거부(attempts 1). 이전 시도 disclosure 확인.
- G4-IMPORT: types-react 초안→checker→실UI 가져오기, ready 1/1. Root 감사: index 18행·원본행 동일+신규 dir만, readiness nitro 31/31·calendar 1/1. 밤샘 집계: G2 5건+lefthook·webpack·turbo·rn-tsconfig·babel-runtime, G3 2건, G4 1건 — 전부 실UI 경유.
- S1b(UI 후속): 390 헤더 420px wrap(제목 최소 55%+말줄임, 칩 둘째 줄), `srcStatusKo`(GST_KO 적중·`상태: <원문>`·빈값 빈문자열; `devtools-verified`→`개발 도구 검증됨`은 기존 매핑), prepare 기본값을 최광 ready 동일레인으로(closure는 조상만·형제 제외, 동점 최신; next 후보의 main 허용 폴백 유지; 비ready 기본값 금지)+조용한 사유줄. Root 재심: next 8형제 동점(kin 3)이 newest 잎을 기본값으로 쌓는 문제를 지적 → 확정 kin 동점은 최심 공통 ready 조상으로(eslint-pair), 없으면 빈값+건수줄. main은 webpack-cli(kin 4) 유일 최대 그대로. 계승 정보 없는 동점은 조용히 최신 우선(구 fixture 동작 보존). 테스트 계보(실패 보존): 신규 `tests/test_s1b_ui_followups.py` 6종(헤더 미디어 규칙, STATUS-PASS 5, BROADEST-PASS 21 — (a)선형 최대·(b)3형제→공통조상 N=3·(c)분리 체인→빈값 N=2). full1 905 중 2실패 — 전부 기존 테스트 추출 목록 누락(새 헬퍼 미추출), 단언 변경 없음·소스 회귀 아님(로그 보존). full2 905 OK(재심 전 규칙), full3 905 OK(형제 규칙), Py39 20모듈 371 OK×2. 기존 테스트 수정은 추출 목록뿐(S1 PURE-PASS 13·prep-lane 레인 단언 전부 바이트 동일 유지). 재시작 ~21:00Z(pid 86024), readiness 불변.
- S1b 자가사용(격리 브라우저, 읽기 전용, 스크린샷 직접 확인): 390에서 제목 전폭+칩 둘째 줄, 타입스 작업보고에 `게이트 — 10/10 통과 · 개발 도구 검증됨`, next 미등록 후보(react run-b12c1c65) 기본값 eslint-pair+`같은 깊이의 형제 묶음 8개는 서로 포함하지 않음`, main 미등록 후보(video run-d60b6bc9) 기본값 webpack-cli+`계승 4건 포함`(형제줄 없음). prepare 미클릭. 관측 메모 1건: 사유줄은 첫 표시에는 붙으나, 내 메모리 초기화+동일 URL 재진입 직후 1회 표시 없이 관측됨 — 재현 불가·신규 로드 2회와 30초 폴링 안정성은 확인, 조용한 폴링은 fp 불변 시 조기 복귀라 prep DOM을 안 건드린다. 데이터 변경 재렌더 시 기억 경로로 사유줄이 붙지 않는 것은(첫 표시 전용) 기정 동작으로 기록해 둔다.
- Root 측 인시던트(정직 기록): 19:30Z Root 정리 명령 오파싱(pkill)이 Muse 클라이언트 파이프+사용자 Chrome/Claude 렌더러를 종료 — @types/react 클릭은 서버 미도달(파생 op·브랜치·작업트리 없음 확인)이라 미사용 클릭으로 정리 후 재시도. S3 턴·S3-USE 턴이 Root 클라이언트 문제로 2회 취소됐고, S3 중 `/tmp/wtdbg` 재승인이 decide 가드에 막혀 Root가 클라이언트를 재시작했다. release-it jest run1 rc1은 Root 하네스의 prepare 순서 결함으로 run1·run2 양쪽 receipts 보존.
- OPEN 잔여: S3.1 minor follow-up(D1-d 다중커밋 tip/compare 커밋 문제, 재시도 toast 문구), commitlint-cli는 현 main 기준의 새 유지보수 run 필요(스케줄러·오퍼레이터 영역, UI 가져오기 아님), 네이티브/기기 QA 미실시(react-native 0.88·nitro-modules·safe-area·video·react/react-dom·metro-config; 노출 겹침 nitro-nitrogen0371 확인 포함), 사이드바 질문 6건 무응답 유지, G2 불변 배치의 `6/22` 표현. D5 피어델타·S4 미착수. 24h·전체합격 주장 없음.

## runtime-revision67 Discussions 커뮤니티 검토 UI + 858 정정 검토 (2026-10-26 KST, Muse Spark1.3 구현·Root 감독) — DOCS APPEND ONLY
- 범위 정정: final2 대비 final3 변경은 정확히 7경로(UI 4 =
  `dashboard.html`·`test_discussions_ui.py`·`test_graph_poll_ui_logic.py`·
  `test_s1_ui_backlog.py` + 백엔드 correctness 3 =
  `discussions.py`·`serve.py`·`test_discussions.py`). 백엔드 3경로는
  revision3 correctness 체크포인트 이후 불변이었고, 110경로는 변경분이
  아니라 해시 동결 인벤토리다. 그 위 UI 4경로만 이후 체크포인트를 거쳤다.
- 테스트: Root Full 2180 OK·영향 Py39 705 OK(각 1건 기존 선택 스킵),
  자작 4모듈 176 OK × 양 버전, JS 인라인·108 Python AST 양 버전 OK.
- UI: 제목 우선 행 + 오류 건수, 라이트/다크 공용 토큰, 본문 흐름 내 상태
  스트립(부동 오버레이 제거), 항목별 펼침/읽기위치 보존, 모바일 목록/선택
  상세 Back 흐름, 키보드 도달 가능한 수평 탭(발견 단서는 후속 과제).
  합성 30건 스트레스로 변경-리페인트 실증(데스크톱/390 위치·열린 파일 유지).
- 배포: 지원 런처 `promote --manifest <RootFullJSON>` →
  `52610ea626fa178a`, 대시보드 launchd만 kickstart. idle 전제 실측
  (`jobs:[]`, `worker_lock.live:false`, maintenance 미실행).
- 858 실측(읽기 전용 구독 실행 1회, 재시작 없음): 범위 선택기 3건
  (Spec 4101B 전부·README 20000/31895·Sound.kt 20000/37779), 요청 3/전달 3/
  인용 2/제외 0, 확인 대화상자 후 완료 14:41:54Z. 아티팩트
  `review-858-115159b345d7-2026-10-25T1441340000.json`(SHA `87df052e…e0173f5`,
  `done/error:null`, 구조화된 로컬 제안 `needs-review/android/feature`,
  원본 라벨 0). 모델 `muse-spark-1.3-contributor`(contributor 적용, exit 0,
  토큰 null 측정불가). Android Opus 인코더 기능 요청(전체 미지원 아님,
  런타임 미검증). 초안 비공개·미게시, 구 실패(`5050cdfb…`, `report:null`)
  보존. 자동 게시·라벨 변경 없음.
- Root 실측 작업보고(run-a101fdec): 보고 사유·22파일 펼침·11게이트 근거
  표시, package.json 파일 버튼이 실제 저장소 검토·nitrogen 통합 diff로 연결.
  네이티브 기존 50 증명은 표시만, 신규 네이티브 검증 없음.
- calendar 커뮤니티 새로 고침 1회: POST refresh 200(14:49:21Z),
  disabled/error null/items 0/catalog 51 complete, 캐시 유지·모델 미호출.
- 제한: 25건 미검토, RN 0.88/Expo 58 네이티브 Pod 락 보류·Babel 7/8 혼합 PR
  보류 유지, 네이티브 검사·공개 동작 없음. 390 긴 파일경로 요약 삐져나감은
  후속 과제. 전체 유지보수·24시간·전 UI 완료 주장 없음.
- 영수증: [codex67-final3-independent-acceptance.json](/tmp/openmainty-supervision-20261018/codex67-final3-independent-acceptance.json),
  동결 [codex67-discussions-freeze-final3.json](/tmp/openmainty-supervision-20261018/codex67-discussions-freeze-final3.json),
  운영자 안내 [DISCUSSIONS](DISCUSSIONS.md).

## runtime-revision69 Turbo Web 소비자 검증 + 실제 op 재실행 (2026-10-26 KST, Muse Spark1.3 구현·Root 감독) — DOCS APPEND ONLY
- 범위: `src/openmainty/fastcheck.py` + `tests/test_fastcheck_consumer.py`
  정확히 2경로만 변경(110 동결 중). Turbo op 외 동작·라벨 불변.
  Root Full 2206 rc0(기존 선택 1 스킵)·영향 Py39 621 rc0(스킵 없음),
  자작 155 × 3.14/3.9 rc0. 프로모션 `b42cec0e5157b19c`, 대시보드 PID 22522.
- 내용: 기록된 주 Turbo 업그레이드+Yarn+선언 `build:web` 그래프에만
  3단계 Web 검증(버전 일치→dry 그래프 Web 전용 확인→동일 범위 force 실제
  빌드). 예산 600초 공유, 실패·모호·변경 모두 닫힘 실패. 라벨
  `Turbo Web 작업 실행 검증 통과`, Android/네이티브 미검증 명시.
- 실측(op `run-5720a20b` 앱 UI `검증 다시실행` 1회, 영수증 시작 17:37:47Z,
  Root 통과 관측 17:42:04Z): 준비 동일(`21fddcaf…`/`fe041d86…`), 버전
  2.11.10 일치, Web 작업 1건, force 빌드 rc 0, 소비자 11.17초/전체 66.8초,
  프로파일 6단계 통과, 엄격 샌드박스·작업자 증명(루트 증명 아님).
  구 영수증 `…20261025T173747Z` 보관. 보류·10게이트 유지, 승인·해제 없음.
- 제한·후속: Turbo `no output files found` 경고(디렉터리 example,
  outputs `example/dist`, expandedOutputs [])는 관측된 사실이며 원인
  추정은 미확정 — 해결 주장 없음. Webpack 에셋 경고 보존. Android·
  네이티브 CI·런타임 인증 없음. 준비 화면은 6단계 네트워크 요약만
  보여주고 버전/그래프/빌드 상세가 별도 보고서로 뜨지 않으므로,
  운영자 가시성·옛 보류 문구·목적 스탬프는 UX 후속 과제.
  24 Discussions·RN/Babel 보류 유지. 공개 쓰기 없음.
- 영수증: [codex69-actual-turbo-consumer-independent-acceptance.json](/tmp/openmainty-supervision-20261018/codex69-actual-turbo-consumer-independent-acceptance.json),
  승격 명세 [root66-turbo-probe-codex69-final1-independent-full.json](/tmp/openmainty-supervision-20261018/claude66/root66-turbo-probe-codex69-final1-independent-full.json).
