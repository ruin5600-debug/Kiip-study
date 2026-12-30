# 한국어·KIIP 공부방 — Android `.aab` 서명 빌드 & Google Play Console 출시 가이드

이 폴더(`capacitor/`)는 `../web/`(PWA 웹앱)을 **Capacitor**로 감싸서 Google Play에 올릴 **Android App Bundle(.aab)** 을 만드는 프로젝트입니다.

| 항목 | 값 |
|---|---|
| 앱 ID (applicationId) | `com.hongjun.kiipstudy` |
| 앱 이름 | `한국어·KIIP 공부방` |
| 웹 자산 경로 (`webDir`) | `../web` (= `lao-korean-study-release/web`) |
| Capacitor | 9.2.x (`@capacitor/core`, `@capacitor/cli`, `@capacitor/android`) |
| 네이티브 TTS | `@capacitor-community/text-to-speech` **^9.0.1** (Capacitor 9 호환: peer `@capacitor/core >=9.0.0`) → `Plugins.TextToSpeech` |
| 결과물 | `android/app/build/outputs/bundle/release/app-release.aab` |

> ⚠️ 이 저장소에는 `android/` 플랫폼 폴더가 들어 있지 않습니다. 처음 한 번 `npx cap add android`로 **직접 생성**합니다. (Android Studio·Gradle 설정은 자동 생성본을 쓰는 것이 가장 안전합니다.)

---

## 0. 준비물 (PC 1회 설치)

| 도구 | 버전 | 비고 |
|---|---|---|
| Node.js | **24 이상** | Capacitor 9 CLI 요구 사항 |
| JDK | **21** (Temurin 권장) | `JAVA_HOME` 설정 |
| Android Studio | 최신 안정판 | Android SDK 35+ / Build-Tools 설치 |
| Git | 최신 | GitHub Actions 사용 시 |

> 💡 PC에 Android Studio 설치가 부담되면 **방법 B(GitHub Actions)** 만으로 `.aab`를 만들 수 있습니다. (아래 4장)

---

## 1. 프로젝트 생성 & 동기화 (최초 1회)

```bash
cd lao-korean-study-release/capacitor

npm install
npx cap add android      # android/ 폴더 생성 (최초 1회만)
npx cap sync android     # web/ 최신 파일 + 플러그인 동기화
python3 ci/patch_android_manifest.py   # Android 11+ TTS_SERVICE <queries> 보장 (멱등)
python3 ci/patch_android_gradle.py     # 릴리스 서명 설정 + -PversionName/-PversionCode 반영 (멱등)
```

- `cap add android`가 실패하면 `capacitor.config.json`의 `webDir` 경로(`../web`)와 `../web/index.html` 존재 여부를 먼저 확인하세요.
- 웹 파일(`../web/index.html`, `manifest.json`, `sw.js`, 아이콘, `../web/assets/*.webp` 일러스트 64개 — 나머지 245개는 HTML 인라인)을 수정한 뒤에는 항상 `npx cap sync android`를 다시 실행합니다. (`cap sync`가 `webDir` 폴더를 통째로 복사합니다)
- 원본 앱 `../lao-korean-study/index.html`이 새 버전으로 바뀌면 먼저 `python3 _work/build_web.py`로 `web/`를 갱신한 뒤 `npx cap sync android` 하세요.
- Capacitor 앱 안에서는 Service Worker를 등록하지 않습니다(`index.html`에서 `window.Capacitor.isNativePlatform()` 감지). 앱 업데이트 시 옛 캐시가 남지 않게 하기 위한 것입니다.

### 네이티브 한국어 TTS (Android WebView에는 `speechSynthesis`가 없음)

Android WebView에는 `window.speechSynthesis`가 없어서, Capacitor 앱에서는 **네이티브 TTS 플러그인**으로 말합니다.

- **플러그인**: `@capacitor-community/text-to-speech` `^9.0.1` (`package.json` dependencies에 포함 — `npm install` 때 자동 설치되고 `npx cap sync android`가 자동 등록). 9.0.1의 `peerDependencies`는 `@capacitor/core >=9.0.0`이라 Capacitor 9.2.1과 충돌 없음.
- **앱 코드(`../web/index.html`)**: `_work/build_web.py`가 원본 미니앱의 `speakKo()` 바로 앞에 `[TTS-NATIVE-BRIDGE-START]…[TTS-NATIVE-BRIDGE-END]` 블록을, `speakKo()` 맨 앞에 `[TTS-NATIVE-HOOK]` 한 줄을 자동 주입합니다(원본 `lao-korean-study/index.html`은 수정하지 않음).
- **동작**: `window.Capacitor.isNativePlatform()`이 참이고 `window.Capacitor.Plugins.TextToSpeech`가 있을 때만
  - 진행 중인 발화를 `TextToSpeech.stop()`으로 끊고 →
  - `TextToSpeech.speak({ text, lang: 'ko-KR', rate: 1.0 또는 0.75(🐢 느리게 버튼), pitch: 1.0, volume: 1.0, category: 'ambient', queueStrategy: 0 })` 호출.
  - 실패(엔진 미준비·한국어 음성 데이터 없음 등)하면 조용히 기존 `speechSynthesis` 경로로 폴백 → 그것도 없으면 기존 안내 토스트를 띄웁니다.
  - 일반 웹 브라우저(PWA)는 기존 `speechSynthesis` 경로 그대로(변경 없음).
- **Android 11+ 패키지 가시성(`<queries>`)**: Android 11(API 30)+에서는 아래 선언 없이 TTS 엔진을 못 찾는 경우가 있습니다. 플러그인 AAR 매니페스트에도 들어 있어 Gradle 병합으로 보통 자동 반영되지만, 앱 매니페스트에도 확실히 넣도록 **`ci/patch_android_manifest.py`** 가 생성된 `android/app/src/main/AndroidManifest.xml`에 다음을 멱등하게 추가합니다.

  ```xml
  <queries>
      <intent>
          <action android:name="android.intent.action.TTS_SERVICE" />
      </intent>
  </queries>
  ```

  `npx cap add android` / `npx cap sync android` 뒤에 매번 `python3 ci/patch_android_manifest.py` (또는 `npm run patch:android-manifest`)를 실행하세요. GitHub Actions(`ci/android-release.yml`)는 이 스텝을 이미 포함합니다.
- **실기기 확인**: 설정 → 언어 및 입력(또는 접근성) → **텍스트 음성 변환(TTS)** 에서 Google TTS(또는 삼성 TTS)의 **한국어 음성 데이터**가 설치·선택되어 있어야 합니다. 대부분 기본 설치되어 있습니다. 앱에서 듣기 버튼을 누르면 `localStorage.tts_diag`에 `...,native=1,rate=1` 같은 값이 기록됩니다.

### 앱 아이콘·스플래시 적용 (선택)

`capacitor/assets/`에 바로 쓸 수 있는 원본이 들어 있습니다.

- `capacitor/assets/icon-only.png` — 1024×1024 런처 아이콘 원본
- `capacitor/assets/splash.png` — 2732×2732 스플래시 원본

```bash
cd lao-korean-study-release/capacitor
npx cap sync android
npx capacitor-assets generate --android
```

`@capacitor/assets`가 실패하면 Android Studio에서 `android/app/src/main/res` → 우클릭 → **New → Image Asset** 로 `assets/icon_512.png`(또는 `capacitor/assets/icon-only.png`)을 지정해 런처 아이콘을 바꿀 수 있습니다.

---

## 2. 서명 키(업로드 키) 만들기 — 최초 1회

Google Play는 업로드용 서명 키가 필요합니다. **키스토어 파일과 비밀번호는 절대 공개 저장소·채팅에 올리지 말고** 본인만 보관하세요(분실 시 Play Console에서 업로드 키 재설정 요청 필요).

```bash
# 안전한 폴더(예: ~/keys)에서 실행
keytool -genkeypair -v \
  -keystore kiip-release.keystore \
  -alias kiip \
  -keyalg RSA -keysize 2048 -validity 10000
```

질문에 답하면 `kiip-release.keystore`가 만들어집니다. (`-alias kiip` 그대로 권장)

### `android/key.properties` 파일 만들기

```properties
storePassword=키스토어_비밀번호
keyPassword=키_비밀번호
keyAlias=kiip
storeFile=kiip-release.keystore
```

- 파일 위치: `capacitor/android/key.properties`
- 키스토어 파일 위치: `capacitor/android/app/kiip-release.keystore` (`storeFile` 값이 `android/app/` 기준 상대 경로로 풀립니다)
- `.gitignore`에 `android/key.properties`, `*.keystore`, `*.jks`를 꼭 추가하세요.

### `android/app/build.gradle` 수정 (Groovy 문법) — `ci/patch_android_gradle.py` 가 자동 처리

> ✅ **손으로 편집하지 않아도 됩니다.** `python3 ci/patch_android_gradle.py` (또는 `npm run patch:android-gradle`)가 생성된 `android/app/build.gradle` 에 아래 수정을 **멱등하게** 자동 적용합니다. `.github/workflows/android-release.yml` 도 같은 스텝(`Patch android/app/build.gradle (release signing + versionName/versionCode)`)을 실행하므로 GitHub Actions 빌드에서는 이 절을 손댈 필요가 없습니다. `android/key.properties` 가 없으면 서명 설정을 건너뛰므로 키 없이 로컬에서 빌드해도 깨지지 않습니다. Kotlin DSL(`build.gradle.kts`)도 지원합니다.
>
> 아래는 스크립트가 넣는 내용을 이해하거나, 스크립트를 쓸 수 없는 환경에서 직접 확인할 때의 참고입니다. (오프라인 테스트: `python3 ci/test_patch_android_gradle.py`)

> Capacitor 9가 생성한 `android/app/build.gradle` 형식을 먼저 확인하세요. 파일이 `build.gradle.kts`(Kotlin DSL)라면 같은 항목을 Kotlin 문법으로 옮겨 적으면 됩니다.

파일 맨 위(`plugins { ... }` 아래)에 추가:

```gradle
def keystoreProperties = new Properties()
def keystorePropertiesFile = rootProject.file("key.properties")
if (keystorePropertiesFile.exists()) {
    keystoreProperties.load(new FileInputStream(keystorePropertiesFile))
}
```

`android { ... }` 블록 안에 추가:

```gradle
    defaultConfig {
        applicationId "com.hongjun.kiipstudy"
        versionCode project.hasProperty('versionCode') ? project.property('versionCode').toInteger() : 1
        versionName project.hasProperty('versionName') ? project.property('versionName').toString() : "1.0.0"
        minSdkVersion rootProject.ext.minSdkVersion
        targetSdkVersion rootProject.ext.targetSdkVersion
    }

    signingConfigs {
        release {
            if (keystorePropertiesFile.exists()) {
                storeFile file(keystoreProperties['storeFile'] ?: "kiip-release.keystore")
                storePassword keystoreProperties['storePassword']
                keyAlias keystoreProperties['keyAlias']
                keyPassword keystoreProperties['keyPassword']
            }
        }
    }

    buildTypes {
        release {
            signingConfig signingConfigs.release
            minifyEnabled false
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
```

> ⚠️ **업로드할 때마다 `versionCode`를 1씩 올려야** Play Console이 새 버전으로 받아 줍니다. 위 스니펫은 `./gradlew bundleRelease -PversionCode=2 -PversionName=1.0.1`처럼 넘길 수 있고, 안 넘기면 기본값(1 / 1.0.0 — 첫 업로드용)이 쓰입니다.

---

## 3. 빌드 (방법 A — 내 PC)

```bash
cd lao-korean-study-release/capacitor
npx cap sync android
python3 ci/patch_android_manifest.py   # TTS_SERVICE <queries> 보장 (멱등)
python3 ci/patch_android_gradle.py     # 서명 설정 + -PversionName/-PversionCode 반영 (멱등)

# 릴리스 AAB (Play 업로드용)
cd android
./gradlew bundleRelease            # Windows: gradlew.bat bundleRelease
# (선택) 테스트용 APK
./gradlew assembleDebug
```

| 결과물 | 경로 |
|---|---|
| **업로드용 AAB** | `capacitor/android/app/build/outputs/bundle/release/app-release.aab` |
| 디버그 APK | `capacitor/android/app/build/outputs/apk/debug/app-debug.apk` |

Android Studio에서 열어 미리보기/실기기 테스트:

```bash
cd lao-korean-study-release/capacitor
npx cap open android
```

> 첫 빌드는 Gradle 의존성을 내려받느라 5~15분 걸릴 수 있습니다. AAB는 PC에서 직접 설치할 수 없고, Play Console 업로드 또는 `bundletool`로 APK 변환 후 설치해 확인합니다.

---

## 4. 빌드 (방법 B — GitHub Actions, PC 없이)

이 패키지에는 **바로 쓸 수 있는 workflow**가 이미 들어 있습니다: `.github/workflows/android-release.yml` (= `capacitor/ci/android-release.yml` 템플릿과 동일 — 다른 저장소로 옮길 때만 복사하면 됩니다)

1. GitHub 저장소 **Settings → Secrets and variables → Actions** 에 4개 시크릿 등록:

| 시크릿 이름 | 값 |
|---|---|
| `ANDROID_KEYSTORE_BASE64` | `base64 -w0 kiip-release.keystore` 결과 (macOS: `base64 -i kiip-release.keystore \| pbcopy`) |
| `KEYSTORE_PASSWORD` | 키스토어 비밀번호 |
| `KEY_ALIAS` | `kiip` |
| `KEY_PASSWORD` | 키 비밀번호 |

2. GitHub **Actions → Android Release AAB → Run workflow** 실행 → 완료 후 Artifacts에서 `app-release-aab-vX.Y.Z` 다운로드.

> workflow의 `version_name`/`version_code` 입력 기본값은 첫 업로드용 **1.0.0 / 1** 입니다. 다음 업로드부터는 `version_code`를 +1 해서 실행하세요. workflow는 `android/` 폴더가 없으면 자동으로 `npx cap add android`를 실행하므로 저장소에 `android/`를 올리지 않아도 되고, `ci/patch_android_manifest.py` → `ci/patch_android_gradle.py`(서명·버전 반영) → `./gradlew bundleRelease` → `jarsigner` 서명 확인 순서로 진행합니다.

---

## 5. Google Play Console 등록 순서

### 5-1. 앱 만들기
- 앱 이름: `한국어·KIIP 공부방` / 기본 언어: 한국어 / 앱 또는 게임: **앱** / 무료
- 패키지 ID는 첫 AAB 업로드 시 `com.hongjun.kiipstudy`로 확정됩니다.

### 5-2. 앱 콘텐츠(App content) — 하나씩 모두 작성해야 출시 가능
| 항목 | 이 앱에서 선택할 답 |
|---|---|
| 개인정보처리방침 | 공개 URL 입력 — `privacy-policy.html`을 GitHub Pages·Netlify·Cloudflare Pages 등에 올린 주소 (5-4 참고) |
| 데이터 보안 (Data safety) | **수집하는 데이터 없음 / 공유하는 데이터 없음** (앱이 외부 서버로 보내는 정보가 없음 — `privacy-policy.html`과 일치) |
| 광고 | **예, 내 앱에 광고가 포함되어 있습니다 → 아니오** (광고 SDK 미탑재) |
| 콘텐츠 등급 | 설문 답변 후 등급 받기 (폭력·성적·도박·약물 등 모두 없음, 사용자 상호작용·위치 공유 없음) |
| 타깃층(대상 연령) | **만 18세 이상** 권장 (성인 이민자·학습자 대상 → Families 정책 요건 회피) |
| 뉴스 앱 / 정부 앱 / COVID-19 / 금융 기능 | 모두 **아니오** |
| 앱 접근 권한 | 모든 기능이 로그인 없이 사용 가능 → 별도 안내 없음 |
| 앱 카테고리 | **교육(Education)** |

### 5-3. 스토어 등록정보(Store listing)
- `../STORE_LISTING.md`의 4개 언어 문구를 복사해 붙여넣습니다.
- 아이콘: `../assets/icon_512.png`
- 상단 그래픽(Feature graphic): `../assets/feature_graphic_1024x500.png`
- 휴대전화 스크린샷: **최소 2장** 필요(Play Console 필수 입력) — 실제 기기 또는 Chrome 개발자도구에서 앱을 열어 ① 일러스트가 보이는 낱말 카드 화면 ② 그림 퀴즈 4지선다(또는 KIIP 모의퀴즈) 화면을 캡처해 올리세요. (세로 16:9 또는 9:16, 1080×1920 권장)

### 5-4. 개인정보처리방침 공개 호스팅 (무료)
`privacy-policy.html`은 정적 파일 하나입니다. 다음 중 하나로 무료 공개 URL을 만들 수 있습니다(외부 업로드는 출시 단계에서 홍준님이 직접).
- **GitHub Pages**: `web/` 폴더와 `privacy-policy.html`을 한 저장소에 올리고 Settings → Pages 활성화 → `https://<계정>.github.io/<저장소>/privacy-policy.html`
- **Netlify Drop / Cloudflare Pages**: `lao-korean-study-release` 폴더를 끌어다 놓기만 하면 됩니다.
- 같은 주소로 PWA(`web/index.html`)도 바로 배포할 수 있어, 아이폰 사용자는 Safari에서 **공유 → 홈 화면에 추가**로 무료 설치 가능합니다. (PWA/Service Worker는 HTTPS에서만 동작)

> ⚠️ `privacy-policy.html`의 문의 이메일은 자리표시자(`[개발자 연락처 이메일]`)로 되어 있습니다. 공개 전에 실제 연락 받을 이메일로 바꿔 주세요.

### 5-5. 비공개 테스트(Closed testing) — 신규 개인 개발자 계정 필수 요건
2023년 11월 13일 이후 생성된 **개인 개발자 계정**은 프로덕션 출시 전 아래를 충족해야 합니다.
Google 정책은 바뀔 수 있으니 Play Console 안내를 함께 확인하세요.

**체크리스트**
- [ ] Play Console → **테스트 → 비공개 테스트(Closed testing)** 트랙 만들기 (예: `알파`)
- [ ] 테스터 이메일 **12개 이상**(Google 계정 이메일) 등록 — 기존 테스터 목록 → 새 목록 → 이메일 붙여넣기
- [ ] `.aab` 업로드 후 **출시 시작** (검토 대기로 넘어가고, 보통 몇 시간 안에 승인)
- [ ] 테스터 12명에게 **옵트인(참여) URL**을 보내 모두 **참여 수락 + Play 스토어에서 설치**
- [ ] 12명이 **14일 연속** 참여(옵트인 해제 안 함) 상태 유지 — 중간에 빠지면 그 사람은 처음부터 다시 계산됩니다. 여유 있게 **14~15명** 모집 권장
- [ ] Play Console 개요 화면에서 "14일 연속 테스터 충족" 표시 확인
- [ ] **프로덕션 신청** 후 프로덕션 트랙에 같은(또는 versionCode를 올린) `.aab` 출시 → Google 검토(신규 앱은 보통 며칠~1주)

> 조직(법인) 개발자 계정은 테스터 요건이 면제될 수 있으므로, 가능하면 **조직 계정**으로 등록하는 방법도 검토해 보세요(사업자 정보 필요).

**테스터 12명 모집 문구**는 `../STORE_LISTING.md` 맨 아래에 카톡/페북 3줄 문구로 정리해 두었습니다.

---

## 6. 추후 iOS(아이폰) 확장 — Codemagic

아이폰 사용자는 지금도 **무료 PWA**(Safari → 공유 → 홈 화면에 추가)로 앱처럼 쓸 수 있습니다. App Store 정식 출시가 필요해지면 아래 순서로 확장합니다.

1. **Apple Developer Program** 가입(연 $99, 개인/사업자)
2. Mac 또는 Codemagic(macOS 인스턴스)에서 iOS 플랫폼 추가
   ```bash
   cd lao-korean-study-release/capacitor
   npx cap add ios
   npx cap sync ios
   ```
   - `capacitor.config.json`의 `appId`가 그대로 Xcode Bundle ID가 됩니다(`com.hongjun.kiipstudy`).
   - CocoaPods 설치 필요 (`sudo gem install cocoapods` 또는 `brew install cocoapods`).
   - 같은 `@capacitor-community/text-to-speech` 플러그인이 iOS 네이티브 TTS(iOS 16+)도 제공하므로, iOS 앱에서도 `web/index.html`의 TTS 브리지가 그대로 동작합니다.
3. App Store Connect에서 앱 레코드 생성 + **App Store Connect API 키**(Issuer ID, Key ID, `.p8`) 발급
4. **Codemagic**에서 GitHub 저장소 연결 → `capacitor/ci/codemagic-ios.yml` 템플릿을 프로젝트 루트 `codemagic.yaml`로 복사 → 환경변수(API 키, 인증서) 등록 후 빌드
5. TestFlight로 먼저 배포 → 심사 제출. (iOS는 개인정보처리방침 URL과 App Privacy 설문도 필요하며, Android와 같은 내용으로 "수집 안 함" 응답)

> iOS 빌드는 macOS + Xcode가 반드시 필요해서 Windows/Linux PC만으로는 불가능합니다. Codemagic은 macOS 빌드 머신을 클라우드로 제공합니다(무료 크레딧 한도 있음).

---

## 7. 업데이트 배포 요령

1. `../web/` 파일 수정 → 필요하면 `../web/sw.js`의 `CACHE_VERSION` 값 갱신(웹/PWA만 해당)
2. `../assets/` 아이콘·그래픽은 변경 시 교체 후 `make` 스크립트 재실행
3. `npx cap sync android`
4. `python3 ci/patch_android_manifest.py` (android/를 새로 만졌다면 항상 — TTS_SERVICE `<queries>` 보장)
5. `python3 ci/patch_android_gradle.py` (android/를 새로 만들었을 때만 필요 — 서명 설정·버전 반영, 멱등)
6. `versionCode` +1, `versionName` 갱신 → `./gradlew bundleRelease` (또는 Actions 실행)
7. Play Console → 테스트 트랙(또는 프로덕션) → 새 버전 만들기 → AAB 업로드 → 출시 노트 작성 → 출시

## 8. 문제 해결

| 증상 | 해결 |
|---|---|
| `cap add android` 시 `webDir does not exist` | `../web/index.html` 존재 확인, `capacitor/` 폴더에서 실행했는지 확인 |
| `JAVA_HOME is not set` / Gradle JDK 오류 | JDK 21 설치 후 `JAVA_HOME` 설정, Android Studio → Settings → Gradle JDK 21 선택 |
| `SDK location not found` | Android Studio로 한 번 열어 SDK 설치, `ANDROID_HOME` 환경변수 설정 |
| 업로드 시 "서명되지 않음/업로드 키 불일치" | `python3 ci/patch_android_gradle.py` 로 `android/app/build.gradle` 에 `signingConfigs.release`·`signingConfig signingConfigs.release` 가 들어갔는지 확인 → `key.properties`·키스토어 위치·별칭 확인. Play Console → 앱 서명 → 업로드 키 인증서 지문 확인 |
| 업로드 시 "versionCode가 이미 사용됨" | `versionCode`를 1 올려 다시 빌드 |
| 앱 실행 후 흰 화면 | `npx cap sync android` 다시 실행 후 재빌드. `../web/index.html`이 단일 파일인지 확인 |
| 앱에서 듣기(🔊) 눌러도 소리가 안 남 | `npx cap sync android`로 `@capacitor-community/text-to-speech`가 등록됐는지 확인 → `python3 ci/patch_android_manifest.py` 실행 → 기기 **설정 → 텍스트 음성 변환(TTS)** 에서 Google/삼성 TTS **한국어 음성 데이터** 설치·선택 확인. 앱 `localStorage.tts_diag`에 `native=1`이 찍히면 네이티브 경로 정상 |
| Capacitor 9에서 플러그인 peer 충돌 | `@capacitor-community/text-to-speech`는 `^9.0.1` 고정(peer `@capacitor/core >=9.0.0`). 다른 버전을 쓰지 마세요 |
