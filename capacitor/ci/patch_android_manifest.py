#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Android 11+ 패키지 가시성(package visibility)을 위해 AndroidManifest.xml 에 TTS_SERVICE <queries> 를 보장합니다.

왜 필요한가:
  · Android 11(API 30)+ 부터는 매니페스트에 <queries> 로 선언하지 않은 다른 앱의 서비스는
    조회/바인딩이 제한됩니다. 네이티브 TTS(android.speech.tts.TextToSpeech)가 한국어 TTS 엔진을
    찾지 못하는 흔한 원인이 바로 이 <queries> 누락입니다.
      <queries>
          <intent>
              <action android:name="android.intent.action.TTS_SERVICE" />
          </intent>
      </queries>
  · @capacitor-community/text-to-speech 9.0.1 의 AAR 매니페스트에도 같은 <queries> 가 들어 있어
    Gradle 매니페스트 병합(manifest merger)으로 보통 자동 반영됩니다. 이 스크립트는 그와 별개로
    앱 매니페스트(android/app/src/main/AndroidManifest.xml)에도 같은 블록을 확실히 넣어 둡니다.
    (라이브러리 매니페스트가 바뀌거나 병합되지 않는 경우에도 안전)
  · 멱등(idempotent): 이미 있으면 아무것도 바꾸지 않습니다. `npx cap add android` / `cap sync`
    뒤에 매번 실행해도 안전합니다.

사용법 (lao-korean-study-release/capacitor 폴더에서):
    npx cap add android && npx cap sync android
    python3 ci/patch_android_manifest.py
    # 또는: npm run patch:android-manifest
    # 경로 지정: python3 ci/patch_android_manifest.py android/app/src/main/AndroidManifest.xml
"""
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

ACTION = "android.intent.action.TTS_SERVICE"
QUERIES_BLOCK = (
    "    <queries>\n"
    "        <intent>\n"
    '            <action android:name="android.intent.action.TTS_SERVICE" />\n'
    "        </intent>\n"
    "    </queries>\n"
)
INTENT_BODY = (
    "\n        <intent>\n"
    '            <action android:name="android.intent.action.TTS_SERVICE" />\n'
    "        </intent>"
)


def patch(text: str):
    """Return (new_text, changed). Idempotent."""
    if ACTION in text:
        return text, False

    # 1) <queries> 가 이미 있으면 그 안에 <intent> 를 추가
    m = re.search(r"<queries\b[^>]*>", text)
    if m:
        tag = m.group(0)
        if tag[:-1].rstrip().endswith("/"):
            # 자기완결형 <queries /> → 블록으로 확장
            open_tag = tag[:-2].rstrip() + ">"
            expanded = (
                open_tag
                + INTENT_BODY
                + "\n    </queries>"
            )
            return text[: m.start()] + expanded + text[m.end():], True
        return text[: m.end()] + INTENT_BODY + text[m.end():], True

    # 2) <queries> 가 없으면 <application ...> 앞(없으면 </manifest> 앞)에 추가
    m2 = re.search(r"^[ \t]*<application\b", text, re.M)
    if m2:
        return text[: m2.start()] + QUERIES_BLOCK + "\n" + text[m2.start():], True
    m3 = text.rfind("</manifest>")
    if m3 < 0:
        raise SystemExit("AndroidManifest.xml: </manifest> 를 찾을 수 없습니다")
    return text[:m3] + QUERIES_BLOCK + text[m3:], True


def main():
    path = (
        pathlib.Path(sys.argv[1])
        if len(sys.argv) > 1
        else pathlib.Path("android/app/src/main/AndroidManifest.xml")
    )
    if not path.is_file():
        print(
            f"[patch_android_manifest] 파일이 없습니다: {path}\n"
            "  capacitor/ 폴더에서 먼저 `npx cap add android` 를 실행하세요."
        )
        sys.exit(1)
    text = path.read_text(encoding="utf-8")
    new_text, changed = patch(text)
    if changed:
        ET.fromstring(new_text)  # XML 형식 검증
        path.write_text(new_text, encoding="utf-8")
        print(f"[patch_android_manifest] TTS_SERVICE <queries> 추가 → {path}")
    else:
        print(f"[patch_android_manifest] TTS_SERVICE <queries> 이미 있음 → {path} (변경 없음)")


if __name__ == "__main__":
    main()
