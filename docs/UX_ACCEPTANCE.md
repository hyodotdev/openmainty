# UX 인수 기준 (UX_ACCEPTANCE) — 2026-10-18 KST (UI truthfulness 개정)

통합 대상: [src/openmainty/dashboard.html](/Users/crossplatformkorea/Github/hyodotdev/openmainty/src/openmainty/dashboard.html) (3433줄, 단일 파일, 바닐라 JS).
원본 격리본: `/tmp/openmainty-supervision-20261018/dashboard-redesign.html` (UX revision2 완료분).
이전판 백업(task-only): `/tmp/openmainty-supervision-20261018/dashboard-backup-pre-integration-20261018.html`.

## 설계 (구현된 것)

- 첫 화면 = 관제센터(`#/command`): 상태 요약(실제 모드·마지막/다음 스캔·워커 상태) → 저장소 카드(상태 1줄/지금/마지막 결과/다음 스캔, Primary 1개+자세히+…메뉴) → 결정 필요(답변 대기+리뷰 각 1행, 중복 없음) → 최근 결과(결정·진행 제외, 중복 없음) → 막힌 일(인라인 답변) → 최근 사건(KST+한글 종류). "지금 해야 할 일/끝낸 일" 거대 중복 카드 삭제.
- 저장소 워크스페이스(`#/repo/:name`): 개요/작업/의존성/브랜치/활동 5탭.
- 의존성 탭: 제안의 실체는 스케줄러 큐 항목(key). 패키지당 `details` 아코디언 1개로 묶는다(같은 패키지의 큐 항목 중복 행 제거). 요약은 이름·버전 변화(단일 `설치 → 목표`, 여러 종이면 `외 N종`)+종류·레인·상태·제안/스코프 수만. 펼치면 항목별 선언(범위)/설치/목표/스코프·파일/출처/확인 시각(KST)/레인+이유/브랜치/시도·차단 사유와 npm 레지스트리 링크. major 번호·lane 우연 묶음 없음. 미변경 재고는 접힌 "변경 없음"(검색 가능, 실행 동작 없음)으로 분리. 로컬·수동 관리(unmanaged/sdk)는 외부 업그레이드 대상 아님으로 표기. "실행 검토"는 해당 key의 검토 패널만 열고, "이 제안 실행"은 `POST /api/sched/run-due {repo,key}`로 정확히 그 key만 실행한다(거부 시 사유 표시, 대체 실행 없음, `startPlan`·키 없는 다음-1건 호출 없음). 아코디언 펼침·검토 패널·검색어는 폴링·재렌더 뒤에도 복원된다.
- 대화 요약 카드: 관련 참조는 실제 제목을 주 표기로, 번호는 부기로. `via`(예: 답글 초안)는 언급 출처일 뿐 참조 대상의 종류가 아니다. 저장된 피어 제목이 없으면 `GET /api/refs?repo=<등록이름>&numbers=...`를 뷰 열림당 1회만 호출해 공식 제목·종류(PR/이슈)·상태(열림/닫힘, 병합은 검증된 경우만)로 채운다(`hydrateRefs`+`refCache`, 폴링마다 재요청 없음). 끝내 없으면 "제목 미확인(이슈 링크에서 직접 확인)"으로 정직 표기. PR이면 공식 URL 기준 "PR 논의 ↗"+"PR 변경 파일 ↗(`/files`)" 타입 링크를 단다. 관련 참조는 기본 접힘 `관련 변경·언급 N건` 아코디언에 모은다. 본문 속 bare `#NNN`은 slug를 알 때만 링크로 바꾸고(`linkifyIssueRefs`, 링크·코드 안은 제외), 메타데이터가 있으면 접근 가능한 이름(제목·종류·상태)을 붙인다. 제목 지어내기·병합 단정 금지.
- 작업 인스펙터(`#/work/:id`): 요약/바뀐 내용/검증/다음 행동 + 기술 정보 details. 초안 본문 덤프 금지(버튼으로만 열람, 원시 파일명과 사람용 별칭은 1파일 1라벨로 합쳐 `저장 증거·초안 N건 보기` 아코디언에). 다음 행동 버튼은 고정 id `w-next` 하나(동작은 act 분기). 바뀐 내용은 `sourceChanges` 인스펙터(`#chg-sec`): 합계문+`전체 diff 보기` 1차 버튼이 먼저, 파일 목록은 `파일 목록 N개 보기` 펼침(링크형 `.filelink` 버튼), 기준·출처는 `기준·출처 보기` 접힘. 파일 클릭은 항상 파일 단위 lazy 리더(`GET /api/work/changes?run=&path=`, `filePatch{path,diff,diffCommitted,diffStaged,diffUnstaged,untrackedContents,availability,historical,capped,error}`)를 먼저 쓰고, 단건 API가 없으면 같은 파일의 집계 구획만, 없으면 해당 경로의 구체적 사유를 말한다(다른 파일로 점프 금지). 미추적 내용은 다른 섹션이 있어도 항상 포함(집계 `untrackedContents`+합친 diff 미추적 구획, 중복 1회). `전체 diff 보기` 모달은 제공된 전 섹션+잘림 고지. 미발행 로컬 커밋의 원격 커밋 URL은 절대 만들지 않는다. 검증은 기기 판정 한 줄이 먼저: 실제 셸 명령+범위+종료+증명으로만 판단하고(단계 이름·메모·`e2e.log` 파일명의 "e2e"는 기기 실행 아님, `SCOPE_KO` 타입검사/린트/단위 테스트/빌드/기기·네이티브 실행), 블록별 한 줄(한글 범위·종료·상태)+`명령·근거 보기` 펼침에 정확한 기록 명령을 둔다. 모델 단계 상태는 완료/미실행까지만 말하고 통과로 말하지 않는다. 미확인 분류는 "판단 보류"로만 말한다. 완료 표기는 읽기 시점 증명과 묶는다: 전부 done이어도 `source.proof`가 legacy/stale/unknown이면 "완료(과거 기록 · 현재 검증 없음)", none이면 "완료(검증 기록 없음)", current일 때만 "로컬 검증 완료".
- 관제센터 개요 목록의 완료 표기는 proof가 없으므로 "완료"까지만 말한다. "완료(로컬 검증)" 단정 삭제, 리뷰행은 "완료 · 미게시(검증 상태는 작업 상세에서 확인)". 막힌 일 답변창은 결정 카드 안에 하나뿐(중복 `막힌 일` 카드·`답변창으로` 점프 삭제, 인라인 입력+Enter 전송).
- 최근 사건·활동: 한 줄 요약(시각·종류·저장소·제목 140자, 요약됨 표시) + 접힌 상세. 스캔 세미콜론 덤프는 항목별(패키지명→저장소 의존성 탭 `#/repo/<이름>?tab=deps`, proven `#번호` 칩)로 접어 보여준다. 저장되지 않은 구조 필드는 지어내지 않는다.
- 의존성 탭: 레지스트리 링크는 실제 매니저별(`registryUrl`: npm→npmjs, pub→pub.dev, 모르면 링크 없음). 제안 카드·드리프트·위험·확인필요 행 모두 적용. unmanaged/sdk/로컬 행은 외부 링크 없음.
- 관계 그래프 인스펙터: 실행 노드는 실제 작업 제목 버튼이 주요 클릭 대상(id 부기, `#gd-title`→작업 열기), 간결 한글 증명(과거 기록·현재 검증 없음 등)·범위(레인·브랜치·기준)만 먼저, 원문 근거는 접힘. 관련 노드도 제목 우선(`relTitle`). 캔버스 라벨도 제목이 있으면 제목 우선(`#번호` 부기). 브랜치는 간선 기준 실체 구분: 실행 `works-on`이 물면 실제 작업 브랜치, 큐 `targets`만이면 제안된 목표(예정). 스캔 라우트 문자열을 실제 취급하지 않는다.
- 관계 그래프(`#/graph`): 저장소별×유형별 집계가 기본. 묶음 클릭 → 구성원 → 집중(이웃만) → 작업 열기. 묶음 라벨은 항상 짧은 분류 라벨(예: 의존성 9건)이며 저장소 이름은 루트 노드에만 나온다. 배치는 `window`가 아니라 빈 인스펙터를 먼저 치운 뒤 잰 캔버스 실측폭(`graphCanvasW`) 기준. 메인 열이 1000px 미만이면 인스펙터를 아래로 쌓고 빈 패널은 숨겨, 인스펙터가 가로챈 폭으로 배치를 정하는 일이 없다. 560px 미만은 들여쓰기 트리(루트 x=40, 자식 묶음 x=72, 루트 x의 수직 척추+자식 y의 수평 가지 elbow 간선 — 루트·자식 동열 직선 없음), 그 이상은 시작 x좌표를 감안한 열 수(`colsAt`)로 월드 폭을 패널 안에 넣는다. 초기 맞춤은 항상 1:1(viewBox 폭 = CSS 픽셀 폭, 화면 글자 12px 그대로). 남는 높이는 SVG를 키워 페이지 스크롤로 보여주고 고정 높이에 우겨넣어 축소하지 않으므로 작은 글자 면책 문구가 없다. 라벨은 그릴 자리에 들어가도록 자르고(전체 이름은 title·근거 패널), 오른쪽 끝은 왼쪽으로 달아 겹침·잘라냄을 막는다. 개요 포함 간선 라벨 없음. `window.__graphMetrics`에 투영 글자 크기·잘라냄 수를 노출한다. 사이드바 너비 설정(`om_side_w`)은 유지하며 리셋하지 않는다.
- 사이드바 저장소 목록은 `ul > li > button`이며 버튼에 role을 덮지 않는다(`getByRole(button, name=저장소명)` 그대로 동작, 장식점은 `aria-hidden`).
- 상태바 1개(진행/일시정지/실패+재시도/구독한도/오프라인), 상단 연결 표시, 해시 라우팅+뒤로가기, 30초 폴링(입력·모달·그래프 조작 중 뼈대 렌더 스킵). 작업 상세 조용한 폴링은 기존 DOM을 뜯지 않고 바뀐 상태·증명·출처(`workFpFor` 지문)가 있을 때만 다시 그리며, 모달·입력·증거 조작 중에는 미루고 내용 도착 뒤 스크롤·펼침·포커스를 복원한다(`workSeq` 오래된 응답 버림).
- 모든 시각 fmtKST(Asia/Seoul, 'KST'). UTC 잘라내기(`slice(11,16)`) 잔재 없음.

## 통합 시 추가한 조정 (격리본 대비, 현행 API 보존)

1. `…` 메뉴에 **다음 1건 실행** 복원 → `POST /api/sched/run-due {repo, fake:false}`. 이전판 대시보드에 있던 컨트롤이며 격리본에 빠져 있었음.
2. 정규화 `/api/work` 필드 소비(있으면 우선, 없으면 레거시 그대로):
   `changed_files(+total/source)` → 파일별 변경수·출처 표기,
   `verification` 셸 블록 → 검증 1차 증거(proof 한글: 최신/이전 내용 기준/예전 방식 기록, 검증지문, 범위),
   `source` → base/work+지문+증명 상태, `outcome` → 분류(triage 한글)+승격 막힘,
   `evidence_files` → diffstat/md/summary 계열만 열기 버튼으로 추가(로그 덤프 없음).
3. 그 외 현행 컨트롤 전부 유지: execute_enabled 토글, pause/auto, 서비스 상태·워커 heartbeat 정직 표기, 큐 취소·run 연결·재시도 시각, 채팅/실행/답변/계획/저장소 추가·설정·파일 증거 경로.

## 실제 확인 — UI revision7 mobilediagram (2026-10-18 KST, 브라우저 아님, Muse Spark1.3 구현)

- 좁은 개요만 들여쓰기 트리로 변경(`src/openmainty/dashboard.html` `paintGraph` 내 개요 `ovNarrow` 배치+간선 분기): 루트 x=40·자식 x=72, 간선은 루트 x 수직 척추(루트 원 아래+3부터) + 자식 y 수평 가지(자식 원 왼쪽 가장자리−1에서 종료) elbow `path` — 원 영역·라벨과 겹치지 않고 형제를 통과하는 직선 없음. 데스크톱 fanout·focus/group/all·필터·인스펙터·폴링·Changes·아코디언 untouched.
- 루트 전체 이름은 추가 코드 없이 확인됨: 저장소 루트 사전 잘라내기 64자(UI5 기변경 유지), 좁은 화면 cap 없음(`wideRootCap`은 넓은 개요만) + 실제 잔여폭 `fitLabel` — 316px 캔버스에서 루트 잔여 252px·자식 잔여 220px. 140px cap·16자 cut은 루트에 없음(16자는 비-루트 좁은 라벨만).
- `node --check`: 임베디드 스크립트 구문 OK. `DashboardStaticContractTests` 16개 전부 PASS(수정은 테스트 untouched). `/tmp/narrow-tree-probe.js`(task-only, 커밋 안 함): 출고 상수·공식으로 316px 캔버스·2저장소 기준 루트/자식 x분리·elbow 기하·척추-원간극·루트 전체표기·수평 넘침 0·형제 행분리·투영 12px 전부 PASS. 렌더 픽셀 증명 아님.
- 남은 실제 확인은 Codex 소유: 390px Chrome에서 잘라냄 0·투영 12px(`window.__graphMetrics`)·실제 투영 육안(형제 구분) 재측정.

## 실제 확인 — UI revision6 (2026-10-18 KST, 브라우저 아님, Muse Spark1.3 구현)

- `node --check`: 임베디드 스크립트 구문 OK (수정 후 재확인).
- `tests/test_serve.py::DashboardStaticContractTests` 전수 PASS (신규: refs 하이드레이션 캐시·sourceChanges 인스펙터·홈 사건 축소+단일 답변창·매니저별 레지스트리·그래프 제목-우선 인스펙터·core6 섹션/HISTORICAL·stale 표기).
- core-ui-contract CORE6 AMENDMENT 반영: `sourceChanges` 섹션 분리(diffCommitted/diffStaged/diffUnstaged+untracked 섹션 헤더 파싱)·availability(live/planned/historical/unavailable)·liveHead/headMatch 불일치 고지·patchSource·untracked 무시수·줄임-stat 경로 비점프화·disposition(처리 경위) 표기. core7 그래프 optional 필드(title/repo/issue/object_kind/url·branch planned/exists/status)는 있으면 우선, 없으면 기존 역추정(무위조). 저장소 루트 라벨은 좁은 화면에서도 픽셀 맞춤까지 전체 표기(16자 사전 잘라내기 제거).
- 전체 스위트: 서버 미사용 전부 PASS, 서버 바인드 31개는 샌드박스 loopback 차단(`PermissionError`)으로 실행 불가 — 코드 결함 아님. Codex 실기에서 exit status 재확인 필요.
- 자동 실행 플래그 불변, 유지보수 미실행, 백엔드·서비스·설정 변경 없음(대시보드·문서·테스트만 수정). 쓰기 호출 없음.
- 실기 Chrome 픽셀·조작 확인은 Codex 소유 (아래 남은 확인).

## 실제 확인 — UI revision5 (2026-10-18 KST, 브라우저 아님)

- `node --check`: 임베디드 스크립트 구문 OK.
- 출고 코드에서 추출한 실제 함수(`buildAggView`·`gLabelW`·`fitLabel`, 추출 스크립트는 task-only)로 불변식 계산 증명: 개요 묶음 라벨 전부 짧은 분류형, 361/390/730/1200px 폭에서 잘라냄 0·투영 글자 12px(1:1). 실기 Chrome `getScreenCTM`·바운딩박스 확인은 Codex 소유.
- `tests/test_serve.py::DashboardStaticContractTests` 11개 전부 PASS(신규 3·수정 2 포함: 정확-key 실행, 아코디언 공개, 제목-우선 참조, 1:1 그래프).
- 전체 260개 중 서버 미사용 229개 전부 PASS(0 실패). 서버 바인드 31개는 샌드박스 loopback 차단(`PermissionError`, `ThreadingHTTPServer` 바인드 불가)으로 실행 불가 — 코드 결함 아님. Codex 실기에서 exit status 재확인 필요.
- 자동 실행 플래그 불변, 유지보수 미실행. 의존성 "이 제안 실행"은 명시적 조작 시에만 `POST /api/sched/run-due {repo,key}`를 호출하는 코드 경로이며, 본 작업에서 실행하지 않았다.

## 실제 확인 (2026-10-18 KST, 브라우저 아님, revision3 기록)

- `node --check`: 임베디드 스크립트 구문 OK (수정 후 재확인).
- 배치 수치 검증 `/tmp/graph-fit-probe.js`(task-only, 커밋 안 함): 출고 코드와 같은 상수·공식으로 컨테이너폭 300/361/390/559/560/700/900/1200px × 묶음 1/3/7/9/15개 + 28자 전각 병리 케이스를 계산 — 전부 FIT(기본 개요는 잘라냄 없음). 단, 렌더 픽셀 증명은 아님. 실기 Chrome `getBoundingClientRect` 0-out-of-bounds(1197px 실측폭·390px) 확인은 Codex 소유.
- `tests/test_serve.py::DashboardStaticContractTests` 8개 전부 PASS: NUL 바이트 없음, `$()`→`id=` 전수 해결(기존 `test_html_ids_resolve` 실패 5건은 실제 결함이었음 — 동적 `w-*` 4종은 고정 `w-next`로, 도달 불가 `repopop`은 삭제. 테스트를 약화하지 않았음), 서빙 마커 보존, 사이드바 버튼 시맨틱, 의존성 검토-전용(실행 호출 없음), 플레이스홀더 제거, 그래프 컨테이너 적응 토큰, 홈 단일 결정 섹션.
- 전체 229개 중 서버 미사용 198개 전부 PASS(0 실패). 서버 바인드 31개는 샌드박스의 loopback 차단(`PermissionError`)으로 실행 불가 — 코드 결함 아님. Codex 실기에서 exit status 재확인 필요.
- 자동 실행 플래그 불변, 유지보수 미실행, 쓰기 호출 없음(스모크 GET·정적 검사만). 두 execute 플래그 OFF 유지.

- `node --check`: 임베디드 스크립트 구문 OK.
- 스모크 `/tmp/integ-smoke-20261018.js`: **62개 전부 PASS** (파이프 마스킹 없음, 실패 시 exit 1).
  API 28경로 존재, 정규화 리더 10종+레거시 가드 3종, 출고 코드 조각을 `vm`으로 추출해 실데이터에 직접 실행:
  작업-tree판 `/api/work?run=run-40857b36` → 파일 11건·합계문·출처(`review+fix.diffstat.txt`)·동일커밋 고지·분류 중복·승격막힘 2건·검증 e2e(`yarn typecheck`)·proof 한글·중첩배열 평탄화,
  구 8901 응답(레거시 키만) → 무예외 폴백(빈 표시+정직 문구),
  실 그래프 147노드/192엣지·개요 2저장소/7실행·`execute_enabled` 노출 확인.
- 확인된 진실 한 가지: 구 8901 프로세스는 정규화 필드 없이 응답(재시작 전 구 빌드), 작업-tree `serve.py` 직접 호출은 15키 전부 반환. UI는 양쪽 모두 처리. core 최종 백엔드 재시작 후 Codex가 Chrome port 8901에서 재확인 필요.

## 남은 확인 (Codex 소유: 실기 Chrome + 전체 테스트 exit status)

0. 전체 229개 exit status (샌드박스 loopback 차단으로 31개 미실행 — 실기에서 전수).

1. 데스크톱(~1197px)·390px 실측: 집계 개요 가독, 인스펙터 스택, 가로 넘침 없음, 사이드 내비·포커스.
2. 35초+ 폴링 후 그래프 선택·줌·모드 유지, Esc 복귀 체인.
3. 답변/이어하기/리뷰/대화 시작/다음 1건 실행의 실제 동작 1회씩.
4. 스크린리더·키보드(Tab/Enter/Esc) 기본 흐름.

가정: 그래프 노드에 repo/issue 필드 없음(간선·ID로 역추정, core가 내려주면 자동 우선). `execute_enabled` 토글은 `/api/sched/config`가 받음을 `serve.py`에서 확인. 모델·유지보수 작업 미실행, 자동 실행 플래그 불변. 사용자 상태·실행·세션 불변(읽기 GET·스모크 외 쓰기 없음).

## 남은 간극 (정직 기록)

- 참조 메타데이터 통합 완료(revision6): `GET /api/refs`(공식 제목·종류·상태·URL, 24h 캐시)와 `sourceChanges`+`GET /api/work/changes`(로컬 실측 diff)를 UI가 소비한다. 끝점을 새로 만들지 않았다. `sourceChanges`의 스테이지드/언스테이지드 실제 패치 분리(core6)와 그래프 실제 이슈/참조 간선·계획/실제 브랜치 정규화(core7)가 오면 UI는 스키마 그대로 렌더한다 — 현재 브랜치 실제/예정 구분은 `works-on` 간선 유무 기준이다.
- 실기 Chrome 픽셀 검증은 Codex 소유: `window.__graphMetrics`(`projectedFont`·`clipped`)로 1197px/사이드바 419px·390px에서 투영 글자 12px·잘라냄 0을 직접 확인해야 한다. 본 개정은 출고 코드에서 추출한 실제 함수로 361/390/730/1200px 폭의 라벨·잘라냄 불변식만 계산 증명했다.
- 로컬 워크스페이스 자체 패키지(nitro-sound `*` → `0.0.0-use.local`)의 외부 드리프트 오분류 의심은 core(deps) 영역. UI는 `unmanaged`/`sdk` 행을 "로컬·수동 관리"로만 표기하며, 백엔드가 내려주는 대로 보여준다.

## 실제 확인 — UI revision8 small polish (2026-10-18 KST, Muse Spark1.3 구현, Codex 감독)
- 진행 중 표기 공유 헬퍼 `liveRunHead(run)` 신설: 실제 `run.title`을 주로(예: `chore(deps): @react-native-community/slider 5.2.0 -> 5.2.1`), 단계는 한글(`STEP_KO`: 분류/재현/분석/수정/검토/기기 검증/배포/알림), `repo#합성issue·run id`는 부기/툴팁으로만. 상태바·호환 플로팅·구독한도행·작업 헤더(`h1` 제목 우선, 기존 부제 보존)에 적용. 클릭 이동은 정확한 bare run id 그대로, busy 인디케이터·경과 타이머·취소 버튼 유지.
- 관련 참조 행 배지 1개로 축소: `hydrateRefs`가 종류·상태 칩(`data-refmeta`)을 1곳에만 채우고 `data-refnote`는 배지가 생기면 제거, 실패/미확인 때만 "제목 미확인(이슈 링크에서 직접 확인)". 미확인 placeholder의 `이슈 #N` 단정을 `#N` 중립으로, 종류 판명 시 `PR #N`/`이슈 #N`으로만 표기. 공용 안내문은 `provnote` 접힘("표기 기준")으로 축소. PR 논의/PR 변경 파일 링크·aria/title·캐시(갱신 실패) 정직 표기 유지.
- `node --check`: 임베디드 스크립트 구문 OK. `DashboardStaticContractTests` 18개 전부 PASS(신규 2개 포함). 렌더 픽셀 증명은 Codex 소유.
- 파생 대화방 표기 공유 헬퍼 `chatHeadFor(chat, runs)` 신설: 알려진 run 연결(`run_id`)이면 실행 제목을 주로, 수동 제목은 유지, 연결 없고 `dep-` 접두만 있으면 "의존성 업데이트"로만 말하고 매칭을 지어내지 않는다. 원시 기술 id(`dep-…`·합성 issue·chat/run id)는 툴팁·부기로만. 사이드바 `chatlist`+대화방 바타이틀에 적용. UI6 모바일 기하·UI7 제목 우선 라벨+단일 PR 배지 유지.

## revision50 작업 보고·현재 QA·대화 타임라인 (2026-10-19 KST, Muse Spark 1.3 구현, Root 감독) — CODE/TEST FREEZE

- 작업 화면은 현재 통합 QA가 1차: `/api/work.current_qa` 서버 읽기 시점 projection(묶음·HEAD·지문·clean·게이트·검토 소견·통합 변경 파일, 클라이언트 캐시 없음). 원본 후보 기록은 파일 수·검사 범위 실측치와 함께 접힌 역사로만. 검증 섹션은 원본 로컬 범위와 현재 통합을 라벨로 구분. 게이트 1차 표기는 묶음 정책 사람용 라벨, 원시 키는 부기.
- 대화 화면은 완료 실행의 앱 단계 알림만 접힌 실행 타임라인으로(원문 보존, 사람·수동 메시지 제외), 하단에 같은 실행 현재 결과 패널(작업 보고·통합 변경 증거 버튼). 조용한 폴링은 판정 지문(`currQaFp`: HEAD·지문·게이트 내용·소견·사유·변경 목록, 시계 제외)이 바뀔 때만 패널을 다시 그리고 입력·펼침·스크롤을 보존. 실패는 `fetch-error` 지문으로 unknown 명시.
- 활성 상태바가 입력창을 덮던 겹침 수정(`body.has-sb .composer` 하단 여백). 토스트는 클릭을 가로채지 않음(`pointer-events: none`).
- 390px 실측: 작업·대화·묶음 변경 화면 모두 뷰포트 초과 0(카드·버튼 경계 실측). Podfile.lock 실제 diff까지 작업→묶음 상세 딥링크를 실제 브라우저로 확인.

## 알려진 미해결 후속 (bounded follow-up, 수정 주장 없음·24시간 증명 아님)

- 상속 QA 읽기 일시 불일치 2건 기록됨(원인 미확정, 수정 주장 없음). (1) 2026-10-18 19:12Z경 `/api/work` current_qa stale(`inherited nitro-main not fully proven 0/8`) — 같은 시각 batch 측정이 남지 않아 동일 입력 불일치로 확정 불가. (2) 12회 진단 루프 중 1회 stale(7/8) — 단, 직후 재평가는 *새로운* live-map을 떠서 ready였으므로 범인 스냅샷을 잃었고 증거가 되지 않음.
- 같은 live-map 20회 추적의 관측(Root 읽기 전용 추적과 `/tmp/openmainty-supervision-20261018/muse51-flap-hunt2.log` — 새 진단 루프 금지): 5회차 원본 후보 fccf clean False·정식 지문 2c52, 12회차 상속 A clean True·지문 ff024d(정식 20525와 다름), runner git rc 실패 기록 없음. 두 관측 다 미해결이다. 두 표면이 같은 `_live_map_for_batches`+`evaluate`를 공유한다는 사실이 시간적·읽기 원자성을 증명하지는 않으므로, 구조적으로 불가능하다고 단정하지 않는다. 실패-닫힘(fail-closed) 방향 수정도 추적 증거 확보 전까지 보류.
- Root 읽기 전용 추적 18회+59회=총 77회는 전부 ready, 지문·clean 이상 없음 — 재현 실패이며 24시간 안정 증명이 아니다. 후속 진단 조건: stale 재현 시 같은 live-map으로 N→A 재귀 평가 + 소스별 head/fp/clean + 실패 게이트/사유를 통째로 기록하고, runner git 호출 rc+stderr(경로만, 비밀 없음)를 함께 남길 것. `tests/test_current_qa.py`의 A→B 상속 parity(ready/stale 양쪽 일치)는 통과 상태로 유지.
- 수신된 최종 결과: 전체 앱 673 테스트 RC=0 OK(147.453s), Python 3.9 128 테스트 RC=0 OK(58.028s), 모두 source_unchanged. 네이티브는 3bea/7b61 accepted-with-notes 최종(재실행 없음). 보존 범위: 원본 N16 run파일·proofs + 기존 수락 15 + 보호 refs + 앱 index — 스케줄러가 정당 생성한 신규 3 후보를 제외하고 live DB 전체 불변을 주장하지 않음. 자체 실제 브라우저(desktop·390·대화·딥링크·입력) PASS. 네이티브 판정은 모델 보고서가 아니라 등록된 Root QA manifest만 인용.
- Root 최종 실제 UI 수락(with notes, 2026-10-19): desktop1440 보고 계층·아코디언 + 390 22파일 버튼 전부 내부(all right 349, client=scroll) + 작업 Podfile.lock 클릭→정확한 N묶음 next레인 실제 2621자 diff(NitroModules 0.37.1) + 390 view380/380 + 대화 31초 폴링 보존(미전송 초안·타임라인·읽기 스크롤, 전송 없이 정리) + 390 멀티라인 idle + 그래프 57노드 + package.json 모달 Escape/포커스. 주장하지 않는 것: 활성바+멀티라인 조합 전체·물리 기기·충실도·24시간. 스케줄러 등록 1800s 간격 last exit0(틱 사이 dormant 정상). 다섯 묶음 16고유 primary ready, 신규 미등록 3 후보는 pending 유지. 원본 16run파일·앱 index·보호 main/next 변경 없음(20:08:27 확인).

## revision52 안정 묶음 자가 사용 + 독립 검수 (2026-10-18T22:28:31Z 실측, Muse Spark 1.3 구현, Root 감독) — CODE/TEST/CONFIG FREEZE

- Muse 실제 개인 브라우저로 준비·추가수정·파일 업로드·가져오기 전 과정 수행 + 렌더 자가 점검. Bob 작업에서 main 후보 기준 선택이 최신 next 묶음으로 기본되던 결함을 직접 목격(데스크톱+390 스크린샷) → 레인 필터·완전준비 한정·목적 우선 라벨·짧은 플레이스홀더·감싸는 사유행(`role=status`)·44px 터치로 수정 후 리로드 재확인.
- Root 독립 Chrome: 양쪽 작업 보고 모두 현재 10/10, 의미 있는 검토 문구·네이티브 범위 명시, 실제 package.json diff·열람한 수락 JSON 증거 확인. 390 보고 client380/scroll380/right366, 묶음 380/380, 수정 라벨 독립 검수 5·허위 화면 라벨 0, 전체 목적 44px main 기본 선택. 그래프 등 기존 50 항목은 변경 없음(네이티브 재증명 없음).
- 근거물: `root52-final-report-390.png`(보고 390), `root52-final-batch-390.json`(묶음 390). 역사적 앞 절은 보존하며 덮어쓰지 않음.

## revision53 등록-준비 정직화 + tsx 실사용 (2026-10-19, Muse Spark 1.3 구현, Root 감독) — CODE/TEST FREEZE

- 결함 목격(실제 브라우저): Bob `run-d9a81cd8` 현재 QA 10/10 ready인데 준비 폼이 자기 묶음을 기본선택한 채 준비 가능 상태. Prettier `run-0cd7d603`은 준비 당시 fast/native 대기를 현재 다음 행동처럼 노출.
- 수정 후 렌더(실제 Chrome 리로드 실측 — ready·미등록·역사·동작): 등록 run은 준비 선택·버튼 없음 — `이미 등록됨 — 현재 통합 검증됨` + `묶음에서 보기`(바운드 묶음 변경·증거로 이동 실확인) + `최신 상태 다시 읽기`(재조회 실확인, 재검증 표기 없음). 준비 기록은 원본 게이트 그대로 접힌 역사로(Prettier 펼침 실확인), 파일 수 캡션은 기록 기준→HEAD 누적·계승분 포함으로만 서술. 미등록 후보(tsx 준비 전)는 폼 그대로(기본 선택·준비 버튼 실사용).
- 합성 DOM 드라이버 케이스(실제 브라우저 고장 주입 아님): stale은 `재검증 필요 · 정확 사유` + 조회·새로고침 유지·준비 숨김·녹색 단정 없음, unknown·판독불가는 준비 숨김 fail-closed + 정확한 사유·새로고침 경로. stale·unknown 실제 브라우저 QA를 했다고 주장하지 않는다.
- 실측 증거(본인 브라우저, 절대경로): Bob 데스크톱 등록 패널·준비 폼 부재, Bob 새로고침·묶음 이동, Prettier 역사 펼침(원본 게이트 보존), Bob/tsx 390(scrollW=390·섹션 right=376·버튼 전부 보임·겹침 0), tsx 준비 직후 상태·출처·게이트, tsx 등록 후 10/10 보고·준비 역사화, 캡션 문구. 파일은 `/tmp/openmainty-supervision-20261018/muse53-browser/muse53-*.png` 7건. 접근성: 준비 상태·사유행 `role=status`, 전체 이름은 title·버튼 그대로. 44px 터치는 기존 미등록 준비 select에만 실측된 범위이며 신규 버튼 전체에 대한 주장 없음.
- 주장하지 않는 것: 물리 기기·충실도·24시간. 네이티브 재증명 없음.

## revision54 확정대기 pill + 증거 정직화 (2026-10-19, Muse Spark 1.3 구현, Root 감독) — CODE/TEST FREEZE

- 결함 목격(실제 브라우저): 차단 질문 답변 후 확정된 외부 대기 run에 하단 상태바가 `실패 · run- runID`로만 표시. fix `fix.diffstat.txt`/`review.diffstat.txt` 버튼이 대기 단계에서도 클릭 가능으로 노출되어 404가 `레거시 실행`으로 오인 표기.
- 수정 후 렌더(실제 리로드 실측 — fresh `page.reload`, 해시 이동 아님): 상태바 `외부 대기 확정 · @babel/preset-env → 8.0.7 · 작업 종료 rc1` + 원시 실행·작업 ID 툴팁 + `기록 보기`가 묶인 작업 상세를 정확히 연다. 진짜 실패(rc2·구간 밖·불일치 ID)는 순서 무관하게 `실패`가 우선하고 확정 pill은 숨는다(합성 드라이버 mixed-order 케이스). 증거 수는 저장 1건(plan.md만 버튼), fix/review 부재는 클릭 불가 `변경 없음 확정으로 요약 파일 없음(예상됨)` 문구. 404 모달은 상태(HTTP/404)만 말한다.
- 실측 증거(본인 브라우저, 절대경로): `/tmp/openmainty-supervision-20261018/muse54-browser/muse54-babel-watch-desktop.png`·`muse54-babel-watch-390.png`(pill 전체 문구·1건 버튼·예상 문구 육안 확인), `muse54-rnweb-batch-desktop.png`·`muse54-rnweb-batch-390.png`(10개 게이트 전부 통과·증거 링크, 390 겹침 0·pill ellipsis+`기록 보기` 도달). RNWeb import 대화상자 `가져옴 — nitro-main-rnweb-20261019 · 고유 1건 · 계승 1건` 실확인, 묶음 패널 10/10 readback.
- 합성 DOM 드라이버(실제 브라우저 고장 주입 아님): 신규 `tests/test_watch_evidence54_ui.py` 1건이 실제 출하 스크립트에서 `diffstatEvState`·`settledWatchPillFor`·`watchPillSubject`·`paintStatusbar` 전체를 추출 구동 — 적대 케이스(실행중·취소·RC0/RC2·부분일치·문자열 대기·시각 부재/무효/구간 밖)와 2확정+1실패 순서 무관 우선순위, CTA 정확 work 이동을 단언. `esc`는 기존 revision50과 같은 하네스 한계로 스텁(커버리지 주장 없음).
- 미해결(단정 없음): 390 게이트 증거 링크가 12.5px/타깃 14.5px 밀집 텍스트 — 전체 UI 승인으로 주장하지 않으며 phase55 공유 컴포넌트 polish 범위로 기록. 일시 stale 자연 회복·watch 입력 간극은 MAINTAINER backlog 참조.
- 주장하지 않는 것: 물리 기기·충실도·24시간. 네이티브 재증명 없음.

## revision55 공유 증거·배지 가독성 polish (2026-10-19, Muse Spark 1.3 구현, Root 감독) — CODE/TEST FREEZE

- 문제 목격(실제 브라우저 390): RNWeb 묶음 게이트 증거 앵커가 12.5px/타깃 높이 15px 밀집 텍스트 — 읽기·탭 어려움. 전체 대시보드는 넘침 없으나 모바일 본문 위계가 빽빽함.
- 수정 후 렌더(실제 리로드 실측): 증거 앵커는 공유 `evlink` 칩(390에서 14px·높이 44, 간격 10px wrap, 무넘침 `scrollW=clientW=390`), 데스크톱은 32px/13px compact. 게이트 배지(`qchip`, 실제 사용 클래스)와 `pill`은 양축 중앙·높이 24·한 줄 고정. 작업 보고·검토 행 14px 위계(앱 전체 body는 13.5px 유지), 기술 메타는 의도적 소형 유지. 제목은 어절 단위 감쌈. 모든 href/target/rel·CTA·아코디언·폴링·바인딩·경고·실패우선·saved-only·404 동작 불변. 그래프 기하 변경 없음.
- 실측 증거(본인 브라우저, 절대경로): `/tmp/openmainty-supervision-20261018/muse54-browser/muse55-rnweb-gates-390d.png`(개방 게이트 칩 행 육안 확인), `muse55-rnweb-gates-desktop.png`(10 게이트 칩·증거 링크), `muse55-babel-watch-desktop.png`(1건 버튼·예상 문구·pill). 본인 MCP 측정값: 보이는 증거 링크 h44·버튼 h44·무넘침 확인 + 화면 육안 열람. 19 가시 링크·버튼 표본 8건·키보드 포커스 수치는 Root 독립 Chrome 실측으로 귀속(본인이 각 건을 재측정하지 않음). 증거 JSON 새 탭 실개봉 후 닫기, work→묶음 바운드 이동, Babel 저장 1건·pill CTA 재확인. 초장기 STALE 라벨 너비 QA는 미수행 — bounded 잔여 케이스.
- 작업 중 캐스케이드 결함(Root 지적, 수정됨): 이른 480px 블록 규칙이 뒤 기본 규칙에 같은 명시도로 덮여 무효였음 — 실효 모바일 규칙을 기본 뒤로 통합하고 obsolete `.batchdetail 42px`를 제거하여 단일 44px로 정리. 텍스트 존재가 아닌 실제 계산 박스로 확인.
- 합성 테스트: 신규 미러/정적 테스트 없음(지침 준수). `node --check` 통과. 전체 UI 승인으로 주장하지 않음 — unit-only로 모바일·전체 UI 합격을 단정하지 않으며, 다음 UI 변경 후 Root fresh Chrome QA가 필요.
- 주장하지 않는 것: 물리 기기·충실도·24시간. 네이티브 재증명 없음.

## revision56 감시 기준 편집 self-use (2026-10-19, Muse Spark 1.3 구현, Root 감독) — CODE/TEST/CONFIG FREEZE

- 문제 목격(Root 실제 Chrome 390): 펼친 후보 긴 목록이 저장 버튼을 아래로 밀어내고, 접으면 staged 이름·개수가 숨으며, 변경 기록이 최신 요약+동일 행+구/신 행으로 납작하게 중복됐다.
- 수정 후 렌더(본인 실제 브라우저 리로드 실측): 후보 검색이 실제 풀을 좁히고(53→babel 4건), 미저장 선택이 접힘·포커스를 유지한 채 staged 이름+개수를 보인다. 저장 툴바는 목록보다 먼저 있고, max4/8 힌트·카운터가 보인다. 변경 기록은 기본 접힘 한 줄(언제·누가·추가/제외·총건수) + 펼침에 기준값 변화 + 그 안에 실행·원본 식별 접힘. 기록 없음은 `기록된 기준 변경이 없습니다` 그대로.
- 키보드(self-use): 검색창에 b·a·b·e·l 한 자씩 → 포커스 유지·4/53. 중간삽입 `babeXl` → 캐럿 점프 없이 0/53 정직 빈 상태. Backspace → babel 복구. @babel/core 선택 → 체크·포커스 유지·`작성 중 — 추가 1건`. 선택 지우기 → 0/4, 저장 없음(live 2 inputs/1 audit 불변).
- 실측 증거(본인 브라우저, 절대경로 `/tmp/openmainty-supervision-20261018/muse56-browser/`): `root56-selfuse-desktop-staged-history.png`(펼친 기록 단일 요약+기준값+중첩 원본, staged 선택 상태) + `root56-selfuse-390-cleared.png`(390 너비 편집기·0/4·검색창 무넘침 — 기록 영역은 뷰포트 아래라 본인 화면 미확인). 390에서 후보 닫힘·기록 펼침을 각각 유지한 실측은 Root `root56-final-history20-actual-Chrome-proof.json`에 귀속. 390에서 제외 버튼이 단독 행으로 내려오나 44px 타깃 유지, 칩은 감쌈. 지움 직후 저장 비활성 DOM 재확인은 스냅샷으로 남기지 않았음 — 카운터 0/4·무저장으로만 확인(정직한 한계).
- 합성 vs 실제: 2주기 재연기·zero-model·차기 버전 리프트는 단위 테스트 합성으로만 주장하고, 실제 upstream 릴리스 관측으로 말하지 않는다. UI 스캔 1회(스캔 전용·모델 디스패치 없음, 68건·6감시·변화 없음)와 폴링 재그림 영수증은 `root56-after-actual-Muse-UI-scan-readback.json` + `root56-before/after-actual-UI-scan-DOM.json`. history20 렌더 확인 `root56-final-history20-actual-Chrome-proof.json`은 별개 렌더 검사다.
- 주장하지 않는 것: 향후 호환 예측·네이티브 재실행·24시간·전체 UI 합격.

## revision57 하위 원인 공개 self-use (2026-10-19, Muse Spark 1.3 구현, Root 감독) — TARGET FREEZE + APP FIX SLICE

- 준비 비준비 때만 보이는 한 줄: `curQAHead`가 `!ok && qa.leaf`일 때 기존 `provnote` disclosure로 `하위 원인 보기` 1건만 그린다. ready·leaf없음에는 미표시(실측: work 현재검증됨 10/10에 원인·disclosure 없음 정상). `esc()` 기존 공유 함수로 이스케이프, 기존 CSS(`provnote`·`muted small`, `overflow-wrap:anywhere`)라 390에서 감싸고 새 스타일 없음. `data-dk="qa-leaf"`로 조용한 폴링에 열린 채 유지. `currQaFp`에 leaf를 넣어 원인만 바뀌어도 다시 그린다.
- covers: driver에서 실제 `curQAHead`+실제 `esc`로 hostile `<img>/<script>` leaf가 `&lt;` 이스케이프되고 live markup 없이 1건만 공개됨을 확인. 합성 fixture(`leaf-preview.html`, 0/1 blocked·장문 leaf·hostile, 390 래핑, "QA fixture; not a captured production failure")는 Root synthetic 390 Chrome으로만 검수 — 운영 실패 아님.
- 실사용(새 백엔드, 읽기전용): work→묶음 바운드 이동으로 webpack 묶음 10게이트·증거링크·15커밋22파일 실측. 1280 실측 + 390 실측을 육안 열람(파일명 역전 정정: `final57-webpack-batch-desktop.png`=실제 390x844, `final57-webpack-batch-desktop1280.png`=실제 1280x800). 단, 1280 프레임의 헤더/내부 불일치(집계 pending5/verified15 + webpack 헤더 0/1 vs 펼친 내부 1/1)는 OPEN으로 유지: 실패 payload 미확보, 직후 fresh가 earlier를 설명하지 못함, source 읽기 실패 배제 불가. 다음 진단 우선순위이며 all-clear가 아니다.
- 주장하지 않는 것: trigger 규명·전체 UI 합격·네이티브·24시간. ready 결과에 원인 표기 없음이 정상이다.

## revision58 목록·상세 관측 일치 self-use (2026-10-19, Muse Spark 1.3 구현, Root 감독) — APP FREEZE + DOCS APPEND

- 같은 관측 ID가 달라도(목록 obs ≠ 상세 obs) 개수·첫 실패 원인·묶인 원본(head·지문·clean)이 같으면 경고 없음 — Root 독립 Chrome 1197/390에서 Webpack 1/1·요약 20+calendar1 ready 일치, 그리고 별도로 Muse 자가 1280x800 + 390x844 픽셀 직접 열람으로 같은 일치를 확인.
- 의미가 다르면(예: 목록 0/1 vs 상세 1/1) 분리 표기 + `다시 확인 필요` + 미검증 합격·병합가능 문구 억제 + 원본 실패 흔적을 esc 기술 접힘에 보존 + 읽기전용 다시확인 1건. 다시확인은 보이는 집계·카드와 숨은 의미를 같은 목록 응답에서 함께 다시 그린다(숨은갱신 분기는 삭제됨). 교체 시 열린 접힘·포커스·스크롤을 복원한다(제거된 버튼에 포커스가 남는다고 주장하지 않음).
- 레인 표제는 통과 기록과 현재 검증을 구분: 저장 게이트가 전부 pass여도 live 입력과 다르면 `통과 기록 있음 · 현재 확인 필요`이며 무자격 `검증 완료`를 쓰지 않는다. 카드 게이트(평탄)와 상세 게이트(중첩) 두 실제 스키마를 같이 읽는다.
- 합성 negative fixture(출하 스크립트 그대로 + 고정 배너 + fetch mock, 운영 아님): 목록 0/1(계승 실패·장문/hostile leaf 리터럴·게이트 접힘) + 상세 1/1 → 실제 재확인에 보이는 화면 전체가 1/1로 전환되고 경고가 걷힘. hostile은 리터럴로만 보이고 DOM 이미지는 생기지 않으며 390에서 감싼다. ID만 다른 동등 관측은 조용하다. 합성이 운영 flap을 재현했다고 주장하지 않는다.
- 원본 trigger는 STILL UNCONFIRMED/open: 확보된 원본 응답(`obs-f747f3cd00546218`, 9묶음 ready·실패없음)은 새로고침 후 음성 증거이며 실패 프레임이 아니다. 9 미등록·질문 4건은 손대지 않았고 답을 지어내지 않았다.
- 주장하지 않는 것: 전체 UI 합격·백로그 완료·네이티브·24시간·공개 완료. 영구 백업은 Root 수행 전까지 완료로 말하지 않는다.

## revision59 한글 검토문구 자가사용 (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 플러그인 작업보고에 한글 3문구가 렌더되고 현재통합 10/10·묶음에서보기→RNWeb 2개 검토·게이트10·증거·22파일 변경이 이어진다. 자가 열람: 데스크톱 1280x900 + 390x844 실측 PNG를 픽셀로 직접 확인했고, Root는 1197/390에서 report·그룹이동을 독립 검증했다(최종 리사이즈 1280x800은 캡처 아님).
- 07:48Z 재현은 실제 실패이며 새로고침 성공이 수정이 아니다. 07:52:48 실패 reportHTML은 확보했고 commitlint leaf 지문 변경을 확인했으나, 실패 evaluator 스냅샷은 미확보라 trigger는 미확정이다.
- 모바일 요약 20.8px은 그대로이며 전체 44px 합격을 주장하지 않는다. 다음 감독은 flap 원본 캡처와 공유 44px 요약을 별도 bounded 수정으로 먼저 하고, 그 뒤에 video 후보를 다룬다.

## revision60 공유 disclosure 자가사용 (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 공유 1규칙(`details.provnote > summary`, 820px 이하에서만 min-height 44px·대칭 패딩·list-item 마커 유지, 전역 포커스는 기존 강한 `var(--run)` 그대로): 데스크톱은 20.8px compact 유지, 390은 실측 44/44/44/61px·긴 라벨 2줄 래핑·수평 넘침 없음. 자가 실측은 새 문서(cachebuster) 1280x900 + 390x844 PNG를 픽셀로 직접 확인했고, 펼침/접힘 마커·묶음 링크 이동까지 동작했다. 실제 Tab 3회→SUMMARY 포커스 관측(41.59px)은 구 문서 시절 기록으로만 보존하고 새 문서 44px 증명으로 쓰지 않는다. 최종 Enter/Space/Tab·강한 포커스(rgb 88,166,255) 본증명은 Root 새 문서 Chrome에 귀속한다.
- 구 문서에서 재측정한 41.59px·규칙없음은 stale 에셋 소견으로 보존하며, 제품 회귀로 단정하지 않는다. 카드·액션버튼·데스크톱 정책은 손대지 않았다.
- 간헐적 검증 상태 변동의 원인은 미확정이며, 이번 수정은 독립적으로 재현한 읽기 실패 결함의 안전 처리와 모바일 펼치기 영역 개선에 한정한다. 24h·전체 UI 합격·백로그 완료 주장 없음.

## revision61 미등록 후보 보고서 자가사용 (2026-10-19, Muse Spark1.3 구현·Root 감독) — APP FREEZE + DOCS APPEND

- 첫 화면은 수정 내용·Muse 검토 그룹의 짧은 요약+파일 수만 두고 전문·범위·출처는 접힘이다. 판단은 저장 disposition 한 줄+전문 토글, 종류는 읽을 수 있는 표현+접힌 기록 출처, QA 안내는 1회만 표시한다. 검토 범위의 기술 지문·긴 stat는 출처 더보기에 모았고 검증행의 증거 표시는 유지했다. 관련 토글은 기존 provnote 그대로라 390에서 44px·포커스·래핑이 유지된다.
- 자가 실측은 새 문서(cachebuster) 1280 + 390x844 PNG를 픽셀로 직접 확인했고(판단·수정·검토 전문 열기, 리뷰 확인→보고서 이동, yarn.lock 실제 diff 개봉·닫기, 390 무넘침·요약 44px 실측), Root 실측(1197/390 조작·포커스, 합성 unknown)은 Root 증거로만 귀속한다. Root 합성 PNG도 한 번 열람해 픽셀 검토로 귀속한다.
- 본인이 본 불편 2건(검증행 검토 라벨 중복, 계획 vs 실제 구조화 없음)은 남은 UX 개선으로 기록하며 전체 UI 완료로 말하지 않는다. 24h·기기 새 검증·백로그 완료 주장 없음.

## revision63 페어 묶음 자가사용 (2026-10-19, Muse Spark1.3 실행·Root 감독) — DOCS APPEND ONLY
- 새 묶음 상세에서 10게이트·증거 링크·통합 22파일 diff를 실제 조작: 증거 링크(실제 로드 설정) 새 탭 개봉 후 닫음, root package.json diff에서 양쪽 ^8.71.2 선언 확인. 양 원본 작업보고에 현재 통합 10/10 + [해결] 그룹 소견 + 접힌 원본 역사.
- 자가 스크린샷 1280 + 390x844 PNG 픽셀 직접 확인(무넘침·10/10 표기·접힘 유지). Root 독립 Chrome은 한정 레이아웃·diff·증거링크 PASS, 운영 안정성은 flap OPEN으로 불합격.
- raw devtools-verified·Root/probe 약어와 결과/요약/보고 중복은 polish 후속이며 전체 UI 인증 아님. 24h·zero-error·all-UI 주장 없음.

## revision65 하위원인 diag 표기 수락 (2026-10-19)
- 첫줄은 평가 시점에 아는 사실만 한글로: 미커밋 파일 목격·상태 읽기 실패(범주 한글 매핑)·기록/현재 불일치·증명 불일치. 일시적 단정·무변경 주장을 금지한다.
- 원시 토큰(reason_code·category·op·rc)은 작은 기술 정보 줄(.mono)에만 둔다. dep/target+worktree 둘째 줄과 묶음 체인 줄을 함께 보여준다.
- 작업뷰·묶음상세·목록관측 기술흔적에 같은 `qaDiagBlock`을 렌더한다. 모든 보간은 `esc()`, data-dk·리페인트 의미 불변. run_proof 스텝 상태 표기는 백로그로 남긴다.

## revision66-S1 렌더 규칙 수락 (2026-10-20)
- 질문 카드는 전부 표시(최대 8건, 초과분은 `나머지 N건 보기` 펼침). 뱃지 건수와 목록 건수가 일치한다.
- prepare 기준 묶음 기본값은 후보와 같은 레인(main→첫 ready main, next→첫 ready next). 기억된 선택은 레인별로만 이어받는다. 크로스레인 기본 선택은 결함이다.
- 실행 중인 항목은 `미등록 검토 완료`에 두지 않고 별도 `진행 중 N건`행에 둔다. 워커 종료 후 아래 목록으로 이동한다.
- diffstat 합계는 한글(`N개 파일 변경, +A/-D`). 합성 dep-key·원시 토큰은 tooltip·기술 정보 줄 전용이며 본문에 인라인으로 두지 않는다. `devtools-verified`는 `개발 도구 검증됨`으로 표기한다.
- 조용한 폴링은 내비 뱃지만 새로그림한다(`renderCounts()`). 입력·포커스·펼침·초안은 그대로이며, 작업 중·타이핑 중 건너뜀 폴링은 상태바만 둔다.
- prepare 기준 묶음 기본값은 준비 완료 동일 레인 중 계승이 가장 넓은 묶음(계승 닫힘은 조상만, 형제 리프는 서로 포함하지 않음). 계승 정보가 확인된 동점 형제는 최심 공통 준비 조상을 기본값으로 하고 `기본 선택: 공통 기준 <목적> — 같은 깊이의 형제 묶음 N개는 서로 포함하지 않음`을 조용한 줄로 밝힌다. 공통 조상이 없으면 기본값 없이 `기본 선택 없음 — 같은 깊이의 형제 묶음 N개 중 직접 고르세요`를 보인다. 준비 안 된 묶음은 기본값으로 고르지 않는다. 기억된 선택·사용자 직접 선택에는 사유줄을 붙이지 않는다.
- 충돌 라벨은 정직 표기: 잠금 파일만 충돌하면 `잠금 파일만 충돌 — 기준 위에서 잠금 다시 풀기`, 선언줄 인접 충돌이면 `선언 줄 인접 충돌 — 의존성 선언만 다시 적용하고 잠금 다시 풀기`, 기록 없는 과거분은 중립 `충돌 해소 시도 — 서버가 범위를 확인`. 서버가 범위를 확인하기 전에는 `잠금만`을 단정하지 않는다.
- 막힌 prepare·파생 op에만 `다시 시도`를 보인다(확인 절차 포함). 재시도는 기존 기록을 시도 목록에 보존하고 op id를 유지한다. 파생 칩은 완료에만 `파생 준비됨(원본과 다름)`, 막힘에는 `파생 시도 막힘`을 보인다.
