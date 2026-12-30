# 📱 한국어·KIIP 공부방 — 구글플레이·PWA 출시 패키지

`/workspace/lao-korean-study/index.html` 원본은 **읽기만 하고 수정하지 않은 채**, 출시에 필요한 파일만 모아 둔 패키지입니다.
외부 업로드·결제·1min.ai 호출은 전혀 하지 않았습니다(추가 크레딧 0).

> **스냅샷 기준: v8.1** — 309단어 · **309개 단어 일러스트**(파일 64개 `assets/*.webp` + HTML 인라인 data URI 245개) · 그림 퀴즈(**591문항**) · PBT·CBT 실전 모의고사 · **전체 문제풀 562문항 = 객관식 324 · OX 160 · 단답형 8 · 구술 70** · 오답노트·약점 분석 · 학습 포인트 · **🎲 윷놀이 OX 미니게임**(**v6.9**: v6.8 진짜 전통 29칸 그래프 — 바깥 20칸 + 대각선 지름길 `d1a..d4b` + 중앙 `방` · 5·10 모서리에 정확히 멈추면 다음 턴 지름길 진입, 통과하면 바깥 길 · 중앙 방에서 최단 완주 · `pathHistory` 되감기 오답 -1칸 · 도/개/걸/윷/모 · KIIP OX 100문항 · 완주 ⭐ +50P + **v6.9 2인 잡기 규칙**(같은 칸 도착 + OX 정답 → 상대 출발점으로 + 한 번 더 던지기) + **v6.9 윷가락 4개 던지기 모션**(toss → 0/70/140/210ms 시차 바운드 착지 → 윷/모 glow)) · **검수용 한국어 UI 모드**(`한국어` 토글, 347개 UI 키 ko 번역, 기본값은 그대로 라오스어) · **Android WebView를 고려한 음성 호환 수정** · **토스트 상단 슬림 배너 UI(v6.7.1)** · **☀️ 라이트 / 🌙 다크 테마 토글(v6.7.1, 기본 라이트·`localStorage[theme]` 저장)** · **목표 달성 토스트 제거(v6.8, +10P·진행률 바만 조용히 반영)** · **단어 전수 점검(v6.9.1)**: 지명 3개 교체(특정 지역명 → 일반 장소명, 새 그림 2장 0크레딧) + 예문·표기 오류 4건 수정 · **🍳 한글 요리 연구소 미니게임(v7.0)**: 재료 45종(베이스 10·주재료 20·토핑·양념 15, 45장 인라인 일러스트) + 대표 한식 16종(전용 일러스트 16장, 순서 무관 매칭·`✨ 대표 한식 완성!`) + 가상 괴식 24종 + 범용 시식평 60개(천재/도전/괴식/충격 4등급×15, ko/lo/th) + 실시간 레이어 합성 그릇/컵 + 도감 40종(`localStorage` `kbook_<id>` 개별 키) + 첫 발견 ⭐ +10P(하루 5회 캡, 조용히 적립) + 「✨ AI 사진으로 보기 (출시 예정)」 안내 토스트 + 3개 언어(lo/th/ko) + ☀️/🌙 대비 · **v7.1**: **⌨️ 한글 자모 조합 모드**(한글 요리 연구소 기본 모드 — 순수 JS 유니코드 오토마타 `0xAC00`으로 ㄱ·ㅣ·ㅁ·ㅊ·ㅣ → `김치`, ㄸ·ㅓ·ㄱ·ㅂ·ㅗ·ㄲ·ㅇ·ㅣ → `떡볶이`; 자음 14 + 쌍자음 시프트 `ㄲㄸㅃㅆㅉ` + 모음 10(복합 모음 자동 결합) · 자모 1타 백스페이스 · 실시간 재료/대표 한식 이름 매칭 · 담기 + 최대 3개 · 💡 힌트 · 자유 단어 fallback + 비슷한 재료 추천 · `[⌨️ 자모 조합] [🃏 재료 카드]` 토글·`localStorage[kd_mode]`) + **상식 보조 조합 `altIngredients`**(`coffee+milk+water`·`coffee+milk` → classic_13 카페라떼, `coffee+water` → classic_06 아메리카노, `milk+strawberry` → classic_07, `soda+lemon` → classic_15 — 기존 정확 매칭 40개는 그대로) + **윷가락 앞/뒤 구분**(등 `.round` = 짙은 나무 + 목각 `✕ ✕ ✕` 3개, 배 `.flat` = 밝은 미송 무표시, 라이트/다크 대비) · **v7.1.1 긴급 수정**: 자모 조합 모음 버튼 10개(`ㅏㅑㅓㅕㅗㅛㅜㅠㅡㅣ`) `textContent` 표시 + 복합 모음 힌트 칩 2개(`ㅏ+ㅣ=ㅐ`, `ㅓ+ㅣ=ㅔ`) · **v8.0**: **KIIP PBT·CBT 300문항 통합(DIV-48)** — 확장팩 1·2·3 (`cbt_pack_1/2/3`, 각 100문항: 객관식 67/67/66 · OX 20 · 구술 13/13/14, `tier: paid_ready` 메타데이터만 보존·전 문항 즉시 학습 가능) + **문제팩 필터 pills**(`전체` / `기본 핵심` / `확장팩 1` / `확장팩 2` / `확장팩 3`, `localStorage[pack_filter]`)를 객관식·OX·구술·모의고사에 적용(모의고사 기본은 전체 562문항 풀에서 48+2 / 23+2 출제, 단답형이 없는 확장팩은 그 자리를 객관식으로 채워 50/25문항 유지) + **ox_053 태국어 해설 표기 수정(DIV-49)** + 구술 확장 문항은 한국어 과제 + 라오·태국어 안내 + **예시 답안 카드** 1장으로 표시. 단어는 **309단어 그대로 유지(DIV-50 500단어는 사용자 결정으로 Google Play 출시 후 추가)**. · **v8.1 (2026-12-30)**: **버그 일괄 수정(DIV-54·55·56)** — ① 모의고사 영역별 정답률 13개 도메인 집계 복구(래퍼 `item.area` 보존 + `data.area` 폴백) ② 모바일 360/390px `.weak-row`/`.weak-val` 가로 넘침 수정(2줄 그리드) ③ 그림 퀴즈 오답노트에 단어 제목(`card.ko`)·썸네일·라오/태국어 뜻 표시, 오답 피드백은 `다음 그림` 버튼을 누를 때까지 유지(정답은 1.25초 자동 진행) ④ 오답노트·통계 라벨(`객관식`/`그림`/`전체`/`틀린 문제 목록`/`오답노트로 돌아가기`/단답 입력) ko·lo·th 번역 ⑤ 모의고사 진행 중 세션 `localStorage[mock_session]` 저장·복원 + `endAt`(epoch ms) 타이머 + 문항 50% 이상 답했을 때만 완료 보너스 ⭐ +50P ⑥ 구술 확장팩 40문항: 예시 답안 카드 전체 너비(`oral-card`)·`답안 듣기` aria-label·번역 누락 안전 처리 ⑦ 390px 시각 보완: 헤더 부제 `3~4급` 줄바꿈 방지(`keep-all`)·토스트를 상단 도구줄 아래로·본문 하단 여백 132px·다크모드 윷놀이 배너/모드 버튼 대비·비활성 버튼 가독성·`✨ 대표 메뉴 완성!` ⑧ 개인정보처리방침 앱 내 링크 추가·출시 웹 빌드에서 Pickle 전용 `prompt:` 요청 링크 제거·`manifest.json lang=lo`·`sw.js` 캐시 삭제를 `kiip-study-` 접두사로 한정 · **✍️ 한글 손글씨 따라쓰기**: 홈·시험→한글 표 진입, 자음 14+모음 10=24자 표준 획순 경로·가이드·시작 번호·방향 화살표·시범 보기 애니메이션·한 획 지우기/지우기/가이드 끄기/소리 듣기/완료 표시(`localStorage[trace_<자모>]`, 완료 n/24) — `meta.version = 8.1.0`, UI 키 381개(ko/lo/th).
> 원본 앱이 v8.1로 업그레이드되어, 패키지는 **최신 v8.1 원본을 그대로 복사**해 만들었습니다.
> **출시 패키지 추가분**(원본 미니앱에는 없음): PWA 메타·Service Worker 등록 + **Android 네이티브 TTS 브리지**(Capacitor `Plugins.TextToSpeech` → `speak({text, lang:'ko-KR', rate, ...})`, 실패 시 `speechSynthesis` → 안내 토스트 폴백).
> 나중에 v5 등으로 원본이 또 바뀌면 아래 **재빌드 한 줄**만 실행하면 됩니다.
> ```bash
> cd /workspace/lao-korean-study-release && python3 _work/build_web.py && python3 _work/verify.py && python3 _work/test_tts_bridge.py
> ```

## 📂 폴더 구성

| 경로 | 내용 |
|---|---|
| `assets/icon_512.png` | **512×512 RGBA** 구글 플레이 앱 아이콘 (독짬빠 꽃 + 크림/코랄/민트 + 한글 '가' 심볼) |
| `assets/icon_192.png` | **192×192 RGBA** PWA 아이콘 |
| `assets/apple_touch_icon_180.png` | **180×180 RGB** 아이폰 홈 화면 추가용 아이콘 |
| `assets/feature_graphic_1024x500.png` | **1024×500 RGB** 구글 플레이 상단 그래픽 (한·로·태 3개 국어 타이틀 + 309단어·그림 퀴즈·KIIP 3~4급 핵심 배지) |
| `assets/icon_512.svg`, `assets/feature_graphic_1024x500.svg` | 위 PNG의 벡터 원본 (SVG → resvg 고해상도 렌더링 + 슈퍼샘플링 다운스케일) |
| `web/index.html` | v8.1 앱 복사본 + PWA 메타(`manifest`, `apple-mobile-web-app-capable`, `apple-touch-icon`, `theme-color`) + Service Worker 등록 스크립트 + **Android 네이티브 TTS 브리지**(`[TTS-NATIVE-BRIDGE]` 블록·`speakKo` 훅: Capacitor `Plugins.TextToSpeech`가 있을 때 `speak({text, lang:'ko-KR', rate, ...})`, 실패 시 `speechSynthesis` → 안내 토스트 폴백) + 출시 웹 빌드 정리 스크립트(Pickle 전용 `prompt:` 요청 링크 3개 제거) — 추가분을 제거하면 원본과 100% 동일 |
| `web/assets/` | 카드가 파일로 참조하는 단어 일러스트 64개(`*.webp`, 220×220) 복사본 — 나머지 245개는 앱 HTML 안에 data URI(`IMG_INLINE`)로 이미 포함 |
| `web/manifest.json` | PWA 매니페스트 (`standalone`, `#FFF9F2`, `lang: lo`, `icon_192.png` / `icon_512.png`) |
| `web/sw.js` | 오프라인 캐싱 Service Worker (stale-while-revalidate, 앱 셸·아이콘·일러스트 파일 64개 = 70개 항목 프리캐시, `CACHE_VERSION=kiip-study-v8.1.0-330f1ce5`, `activate` 캐시 삭제는 `kiip-study-` 접두사로만 한정) |
| `web/icon_192.png`, `web/icon_512.png`, `web/apple_touch_icon_180.png` | `web/`만 배포해도 되도록 복사해 둔 아이콘 |
| `capacitor/package.json` | Capacitor 9.2.1 의존성 + **네이티브 TTS** `@capacitor-community/text-to-speech` `^9.0.1`(Capacitor 9 호환, peer `@capacitor/core >=9.0.0`) · 스크립트 |
| `capacitor/capacitor.config.json` | `appId: com.hongjun.kiipstudy`, `appName: 한국어·KIIP 공부방`, `webDir: ../web` |
| `capacitor/assets/` | `@capacitor/assets`용 아이콘(`icon-only.png` 1024²)·스플래시(`splash.png` 2732²) 원본 |
| `capacitor/README_BUILD.md` | **PC/GitHub Actions 서명 `.aab` 빌드 → Play Console 업로드 → 테스터 12명/14일 체크리스트 → iOS Codemagic 확장 안내** |
| `capacitor/ci/android-release.yml` | GitHub Actions 워크플로 템플릿 (`.github/workflows/`로 복사해 사용) — `npm install`·`cap sync` 후 `ci/patch_android_manifest.py` 자동 실행 |
| `capacitor/ci/patch_android_manifest.py` | 생성된 `android/app/src/main/AndroidManifest.xml`에 Android 11+ 패키지 가시성용 `<queries><intent><action android:name="android.intent.action.TTS_SERVICE" /></intent></queries>`를 멱등하게 보장하는 스크립트 |
| `capacitor/ci/codemagic-ios.yml` | 추후 iOS 확장용 Codemagic 템플릿 |
| `privacy-policy.html` | **한·영·로·태 4개 언어** 개인정보처리방침 (외부 전송 0 · 회원가입 0 · 기기 내 localStorage만 · 광고 SDK 미탑재 · 추후 AdMob 시 갱신 안내) |
| `STORE_LISTING.md` | 4개 국어 앱 이름(≤30자)·간단 설명(≤80자)·자세한 설명(≤4000자) + KIIP 공식 앱 아님 면책 + 테스터 12명 모집 3줄 문구 |
| `downloads/kiip_app_icon_512.png`, `downloads/kiip_feature_1024x500.png` | 미리보기용 복사본 (`/workspace/downloads/`에 저장됨) |
| `_work/` | 생성 스크립트(`make_assets.py`, `build_web.py`, `make_store_listing.py` …)·검증 스크립트·`verify_report.txt` (출시 업로드에는 불필요) |

## 🚀 지금 바로 할 수 있는 것 (무료)

1. **아이폰·PC 사용자 (PWA)**: `web/` 폴더 전체(약 5.9MB — v8.0 키친 인라인 일러스트 61장 포함)를 GitHub Pages·Netlify Drop·Cloudflare Pages 등에 올리면 끝. 아이폰 Safari → 공유 → **홈 화면에 추가** → 앱처럼 오프라인 실행(일러스트까지 오프라인 캐시). HTTPS 필수.
2. **개인정보처리방침 URL**: 같은 호스팅에 `privacy-policy.html`을 함께 올리면 `https://.../privacy-policy.html` 주소가 Play Console 입력용으로 바로 쓸 수 있습니다.
3. **Android `.aab`**: `capacitor/README_BUILD.md`의 순서대로 `npm install → npx cap add android → npx cap sync android → python3 ci/patch_android_manifest.py → ./gradlew bundleRelease` (또는 GitHub Actions 템플릿). `npx cap sync`가 `web/assets/*.webp`(64개)까지 함께 복사하고, 나머지 245개 일러스트는 HTML 안에 이미 들어 있어 그대로 동작합니다.
4. **Android 네이티브 한국어 TTS**: Android WebView에는 `speechSynthesis`가 없어서, `@capacitor-community/text-to-speech`(9.0.1) 플러그인으로 네이티브 `TextToSpeech.speak({ text, lang: 'ko-KR', rate: 1.0|0.75, pitch: 1.0, volume: 1.0, category: 'ambient' })`를 호출합니다(호출 전 `stop()`). 실패 시 기존 `speechSynthesis` → 안내 토스트로 폴백하고, 일반 브라우저 PWA는 기존 경로 그대로입니다. Android 11+ `TTS_SERVICE` `<queries>`는 플러그인 AAR에 포함되며 `capacitor/ci/patch_android_manifest.py`가 앱 매니페스트에도 보장합니다.

## ⚠️ 출시 전 홍준님이 직접 해 주실 것

- [ ] **구글 플레이 개발자 계정** 가입 (최초 1회 25달러) — 신규 개인 계정은 비공개 테스트 **12명 × 14일** 요건
- [x] `privacy-policy.html`의 연락처 4곳을 `ruin5600@gmail.com`으로 교체 완료 (공개 호스팅 전 최종 확인)
- [ ] 업로드 키(키스토어) 생성 및 보관 (PC 또는 GitHub Secrets)
- [ ] Play Console **스토어 등록정보 휴대전화 스크린샷 최소 2장** 캡처 — \*필수 입력 항목 (예: 일러스트 낱말 카드 화면, 그림 퀴즈 4지선다 또는 KIIP 모의퀴즈 화면)
- [ ] 테스터 12~15명 모집 → 비공개 테스트 → 14일 유지 → 프로덕션 신청

## ✅ 검증 결과

`_work/verify_report.txt` 참고 — **172 PASS / 0 FAIL (전체 PASS ✅)** — PNG·JSON·manifest(`lang: lo`)·문자 수·태그 구조·sw.js 프리캐시/캐시 범위·원본 대비 추가분 분리·외부 URL(개인정보처리방침 링크 1개만 허용)·네이티브 TTS 브리지·JS 문법·STORE_LISTING 562문항/따라쓰기/윷놀이/요리·privacy-policy §2/§3 최신 항목·이메일 4개 언어 유지 모두 PASS.

- 원본 `lao-korean-study/index.html` (스냅샷 v8.1, 5,249,286 bytes) sha256: `330f1ce5929ccba4eb7d8b4d5512456722816f144dd0ccfdf8633e3dddee6d10` — 패키지는 원본을 수정하지 않음
- `web/index.html`은 원본과 비교해 PWA 메타 11줄 + Service Worker 등록 스크립트 + **Android 네이티브 TTS 브리지**(`[TTS-NATIVE-BRIDGE-START..END]` 블록 + `speakKo` 훅 1줄)만 추가됨(제거 시 원본과 100% 동일)
- `web/`·`privacy-policy.html`·`sw.js`에 외부 리소스 요청 없음 — 앱 안의 외부 URL은 **개인정보처리방침 링크 1개**(`https://ruin5600-debug.github.io/Kiip-study/privacy-policy.html`, `<a href target="_blank" rel="noopener noreferrer">`)뿐이고 `fetch`·`<link>`·`@import` 0건
- v8.1+TTS `verify.py`: **172 PASS / 0 FAIL** · `web/index.html` 앱 `<script>` 전체 4,703,398 chars esprima 문법 검사 통과
- **네이티브 TTS 모의 환경 테스트** (`_work/test_tts_bridge.py`, dukpy로 실제 생성 JS 실행): **62 PASS / 0 FAIL** — ① Capacitor+`Plugins.TextToSpeech` 환경: `stop()` → `speak({text, lang:'ko-KR', rate:1.0/0.75, pitch:1.0, volume:1.0, category:'ambient'})` 정상(연속 호출·stale reject·0.75x 포함), ② 일반 브라우저(`speechSynthesis`): 기존 경로 그대로(`cancel()` 후 60ms 지연·1.1초 미시작 감시·tts_diag `ss=1,utt=1,voices=2,ko=1`), ③ 무음 WebView(둘 다 없음): 기존 안내 토스트. 네이티브 reject → `speechSynthesis` → 토스트 폴백, `Not yet initialized` 1회 재시도(300ms), AndroidManifest `<queries>` 패처 멱등성까지 확인
- `web/assets/` 64개 = 카드가 파일로 참조하는 일러스트 64개와 일치, HTML 인라인(`IMG_INLINE`) 245개 키도 모두 카드 `img`와 일치 → 카드 309개 일러스트 전부 오프라인 사용 가능
