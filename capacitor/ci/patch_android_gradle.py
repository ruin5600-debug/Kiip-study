#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""android/app/build.gradle(또는 build.gradle.kts)에 릴리스 서명 설정과 versionName/versionCode 를 멱등하게 보장합니다.

왜 필요한가:
  · `npx cap add android` 가 새로 만드는 android/app/build.gradle 에는 signingConfigs 가 없고
    versionCode 1 / versionName "1.0" 이 하드코딩되어 있습니다. 그 상태로 `./gradlew bundleRelease` 를
    돌리면 서명되지 않은 AAB 가 나오고(Play Console 업로드 불가), GitHub Actions workflow 가 넘기는
    `-PversionName=` / `-PversionCode=` 값도 반영되지 않습니다.
  · 이 스크립트는 생성된 android/app/build.gradle 에 아래 네 가지를 안전하게(멱등하게) 채웁니다.
      1) android/key.properties 를 읽는 keystoreProperties 로더
      2) android { signingConfigs { release { ... } } } 블록
           - storeFile = kiip-release.keystore (android/app/ 기준 상대 경로; workflow 가 android/app/ 에 둠)
           - key.properties 가 없으면 아무 것도 하지 않음 → 키 없이 로컬에서 빌드해도 깨지지 않음
      3) buildTypes { release { signingConfig signingConfigs.release } }
      4) defaultConfig 의 versionCode / versionName 을 -PversionCode / -PversionName 반영식으로 교체
           - 안 넘기면 기본값(versionCode 1 / versionName "1.0.0") 사용
  · Groovy DSL(build.gradle)과 Kotlin DSL(build.gradle.kts)을 모두 지원합니다.
  · 멱등(idempotent): 이미 적용된 항목은 다시 건드리지 않습니다. `npx cap add android` 직후 한 번만 실행.
    (.github/workflows/android-release.yml 이 ci/patch_android_manifest.py 다음에 이 스크립트를 실행합니다)

사용법 (capacitor 폴더에서):
    python3 ci/patch_android_gradle.py
    # 또는 경로 지정: python3 ci/patch_android_gradle.py android/app/build.gradle
"""
from __future__ import annotations

import pathlib
import re
import sys

DEFAULT_VERSION_NAME = "1.0.0"
DEFAULT_VERSION_CODE = "1"

# ── 블록 정규식 (줄 시작 + 들여쓰기 + 이름 + '{') ─────────────────────────────
_ANDROID = r"^[ \t]*android\s*\{"
_DEFAULT_CONFIG = r"^[ \t]*defaultConfig\s*\{"
_BUILD_TYPES = r"^[ \t]*buildTypes\s*\{"
_RELEASE_GROOVY = r"^[ \t]*release\s*\{"
_RELEASE_KTS_PATTERNS = (
    r"^[ \t]*release\s*\{",
    r'^[ \t]*getByName\(\s*"release"\s*\)\s*\{',
    r'^[ \t]*named\(\s*"release"\s*\)\s*\{',
)


class PatchError(Exception):
    """Gradle 파일 구조가 예상과 달라 패치할 수 없을 때."""


# ── 코드 조각 ────────────────────────────────────────────────────────────────
_GROOVY_LOADER = (
    "def keystoreProperties = new Properties()\n"
    'def keystorePropertiesFile = rootProject.file("key.properties")\n'
    "if (keystorePropertiesFile.exists()) {\n"
    "    keystoreProperties.load(new FileInputStream(keystorePropertiesFile))\n"
    "}\n"
)

_KTS_LOADER = (
    "val keystoreProperties = Properties()\n"
    'val keystorePropertiesFile = rootProject.file("key.properties")\n'
    "if (keystorePropertiesFile.exists()) {\n"
    "    keystoreProperties.load(FileInputStream(keystorePropertiesFile))\n"
    "}\n"
)


def _groovy_signing_configs(indent: str) -> str:
    i = indent
    return (
        f"{i}signingConfigs {{\n"
        f"{i}    release {{\n"
        f"{i}        if (keystorePropertiesFile.exists()) {{\n"
        f'{i}            storeFile file(keystoreProperties["storeFile"] ?: "kiip-release.keystore")\n'
        f'{i}            storePassword keystoreProperties["storePassword"]\n'
        f'{i}            keyAlias keystoreProperties["keyAlias"]\n'
        f'{i}            keyPassword keystoreProperties["keyPassword"]\n'
        f"{i}        }}\n"
        f"{i}    }}\n"
        f"{i}}}\n"
        "\n"
    )


def _groovy_release_signing(indent: str) -> str:
    # release { 바로 뒤('{' 다음)에 끼워 넣는다.
    return (
        f"\n{indent}if (keystorePropertiesFile.exists()) {{\n"
        f"{indent}    signingConfig signingConfigs.release\n"
        f"{indent}}}"
    )


def _kts_signing_configs(indent: str) -> str:
    i = indent
    return (
        f"{i}signingConfigs {{\n"
        f'{i}    create("release") {{\n'
        f"{i}        if (keystorePropertiesFile.exists()) {{\n"
        f'{i}            storeFile = file(keystoreProperties.getProperty("storeFile") ?: "kiip-release.keystore")\n'
        f'{i}            storePassword = keystoreProperties.getProperty("storePassword")\n'
        f'{i}            keyAlias = keystoreProperties.getProperty("keyAlias")\n'
        f'{i}            keyPassword = keystoreProperties.getProperty("keyPassword")\n'
        f"{i}        }}\n"
        f"{i}    }}\n"
        f"{i}}}\n"
        "\n"
    )


def _kts_release_signing(indent: str) -> str:
    return (
        f"\n{indent}if (keystorePropertiesFile.exists()) {{\n"
        f'{indent}    signingConfig = signingConfigs.getByName("release")\n'
        f"{indent}}}"
    )


# ── 문자열/주석을 건너뛰는 중괄호 짝 찾기 ────────────────────────────────────
def _skip_string(text: str, i: int) -> int:
    """i 가 따옴표 문자일 때, 닫는 따옴표 다음 위치를 돌려준다."""
    n = len(text)
    q = text[i]
    if text.startswith(q * 3, i):  # ''' 또는 """ (멀티라인)
        j = text.find(q * 3, i + 3)
        if j < 0:
            raise ValueError("닫히지 않은 멀티라인 문자열이 있습니다")
        return j + 3
    j = i + 1
    while j < n:
        c = text[j]
        if c == "\\":
            j += 2
            continue
        if c == q:
            return j + 1
        if c == "\n":  # 한 줄 문자열이 줄을 넘어가지 않음
            return j
        j += 1
    raise ValueError("닫히지 않은 문자열이 있습니다")


def _match_brace(text: str, open_idx: int) -> int:
    """open_idx 가 '{' 일 때 짝이 맞는 '}' 위치를 돌려준다 (문자열·주석 무시)."""
    depth = 0
    i = open_idx
    n = len(text)
    while i < n:
        c = text[i]
        if c == "/" and i + 1 < n and text[i + 1] == "/":
            j = text.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if c == "/" and i + 1 < n and text[i + 1] == "*":
            j = text.find("*/", i + 2)
            if j < 0:
                raise ValueError("닫히지 않은 /* */ 주석이 있습니다")
            i = j + 2
            continue
        if c in "\"'":
            i = _skip_string(text, i)
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("중괄호 { } 짝이 맞지 않습니다")


class Block:
    __slots__ = ("line_start", "open_brace", "close_brace", "indent")

    def __init__(self, line_start: int, open_brace: int, close_brace: int, indent: str):
        self.line_start = line_start  # 블록이 시작하는 줄의 첫 글자 위치
        self.open_brace = open_brace  # '{' 위치
        self.close_brace = close_brace  # 짝이 맞는 '}' 위치
        self.indent = indent  # 줄 앞쪽 공백


def _find_block(text: str, pattern: str, start: int = 0, end: int | None = None) -> Block | None:
    """`pattern`(끝이 `{` 인 정규식, re.M)으로 블록을 찾아 Block 을 돌려준다. 없으면 None."""
    stop = len(text) if end is None else end
    m = re.compile(pattern, re.M).search(text, start, stop)
    if not m or not m.group(0).endswith("{"):
        return None
    open_brace = m.end() - 1
    close_brace = _match_brace(text, open_brace)
    if end is not None and close_brace >= end:
        return None  # 이 범위 안에서 닫히지 않음
    indent = re.match(r"[ \t]*", text[m.start():]).group(0)
    return Block(m.start(), open_brace, close_brace, indent)


# ── Groovy DSL (android/app/build.gradle) ───────────────────────────────────
def _patch_groovy(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []

    android = _find_block(text, _ANDROID)
    if android is None:
        raise PatchError("android { ... } 블록을 찾을 수 없습니다")

    # 1) key.properties 로더 (android { } 바로 위, 스크립트 최상위)
    if "keystorePropertiesFile" not in text:
        text = text[:android.line_start] + _GROOVY_LOADER + "\n" + text[android.line_start:]
        changes.append("keystoreProperties 로더 추가")
        android = _find_block(text, _ANDROID)

    # 2) signingConfigs { release { ... } }
    if not re.search(r"\bsigningConfigs\s*\{", text):
        bt = _find_block(text, _BUILD_TYPES, android.open_brace + 1, android.close_brace)
        if bt is None:
            raise PatchError("android { } 안에서 buildTypes { } 블록을 찾을 수 없습니다")
        text = text[:bt.line_start] + _groovy_signing_configs(bt.indent) + text[bt.line_start:]
        changes.append("signingConfigs.release 추가")
        android = _find_block(text, _ANDROID)

    # 3) buildTypes.release 에 signingConfig 연결
    if "signingConfig signingConfigs.release" not in text:
        bt = _find_block(text, _BUILD_TYPES, android.open_brace + 1, android.close_brace)
        if bt is None:
            raise PatchError("android { } 안에서 buildTypes { } 블록을 찾을 수 없습니다")
        rb = _find_block(text, _RELEASE_GROOVY, bt.open_brace + 1, bt.close_brace)
        if rb is None:
            raise PatchError("buildTypes { } 안에서 release { } 블록을 찾을 수 없습니다")
        text = (
            text[:rb.open_brace + 1]
            + _groovy_release_signing(rb.indent + "    ")
            + text[rb.open_brace + 1:]
        )
        changes.append("buildTypes.release 에 signingConfig 연결")
        android = _find_block(text, _ANDROID)

    # 4) versionCode / versionName → -P 프로퍼티 반영
    if (
        'project.hasProperty("versionCode")' not in text
        or 'project.hasProperty("versionName")' not in text
    ):
        dc = _find_block(text, _DEFAULT_CONFIG, android.open_brace + 1, android.close_brace)
        if dc is None:
            raise PatchError("android { } 안에서 defaultConfig { } 블록을 찾을 수 없습니다")
        body = text[dc.open_brace + 1:dc.close_brace]

        if 'project.hasProperty("versionCode")' not in body:
            m = re.search(r"^([ \t]*)versionCode\b[^\n]*$", body, re.M)
            if m is None:
                raise PatchError("defaultConfig 안에서 versionCode 줄을 찾을 수 없습니다")
            new_line = (
                m.group(1)
                + 'versionCode project.hasProperty("versionCode") ? '
                + 'project.property("versionCode").toInteger() : '
                + DEFAULT_VERSION_CODE
            )
            body = body[:m.start()] + new_line + body[m.end():]
            changes.append("versionCode → -PversionCode 반영")

        if 'project.hasProperty("versionName")' not in body:
            m = re.search(r"^([ \t]*)versionName\b[^\n]*$", body, re.M)
            if m is None:
                raise PatchError("defaultConfig 안에서 versionName 줄을 찾을 수 없습니다")
            new_line = (
                m.group(1)
                + 'versionName project.hasProperty("versionName") ? '
                + 'project.property("versionName").toString() : "'
                + DEFAULT_VERSION_NAME
                + '"'
            )
            body = body[:m.start()] + new_line + body[m.end():]
            changes.append("versionName → -PversionName 반영")

        text = text[:dc.open_brace + 1] + body + text[dc.close_brace:]

    return text, changes


# ── Kotlin DSL (android/app/build.gradle.kts) ───────────────────────────────
def _patch_kts(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []

    android = _find_block(text, _ANDROID)
    if android is None:
        raise PatchError("android { ... } 블록을 찾을 수 없습니다")

    # 0) import (Kotlin DSL 은 Properties / FileInputStream 을 import 해야 함)
    imports = []
    if "import java.util.Properties" not in text:
        imports.append("import java.util.Properties")
    if "import java.io.FileInputStream" not in text:
        imports.append("import java.io.FileInputStream")
    if imports:
        block = "\n".join(imports)
        last_import = None
        for m in re.finditer(r"^import[ \t]+[^\n]+$", text, re.M):
            last_import = m
        if last_import is not None:
            text = text[:last_import.end()] + "\n" + block + text[last_import.end():]
        else:
            text = block + "\n\n" + text
        changes.append("import 추가 (" + ", ".join(x.split()[-1] for x in imports) + ")")
        android = _find_block(text, _ANDROID)

    # 1) key.properties 로더
    if "keystorePropertiesFile" not in text:
        text = text[:android.line_start] + _KTS_LOADER + "\n" + text[android.line_start:]
        changes.append("keystoreProperties 로더 추가")
        android = _find_block(text, _ANDROID)

    # 2) signingConfigs { create("release") { ... } }
    if not re.search(r"\bsigningConfigs\s*\{", text):
        bt = _find_block(text, _BUILD_TYPES, android.open_brace + 1, android.close_brace)
        if bt is None:
            raise PatchError("android { } 안에서 buildTypes { } 블록을 찾을 수 없습니다")
        text = text[:bt.line_start] + _kts_signing_configs(bt.indent) + text[bt.line_start:]
        changes.append('signingConfigs에 "release" 추가')
        android = _find_block(text, _ANDROID)

    # 3) buildTypes release 에 signingConfig 연결
    if 'signingConfig = signingConfigs.getByName("release")' not in text:
        bt = _find_block(text, _BUILD_TYPES, android.open_brace + 1, android.close_brace)
        if bt is None:
            raise PatchError("android { } 안에서 buildTypes { } 블록을 찾을 수 없습니다")
        rb = None
        for pat in _RELEASE_KTS_PATTERNS:
            rb = _find_block(text, pat, bt.open_brace + 1, bt.close_brace)
            if rb is not None:
                break
        if rb is None:
            raise PatchError(
                'buildTypes { } 안에서 release { } (또는 getByName("release") { }) 블록을 찾을 수 없습니다'
            )
        text = (
            text[:rb.open_brace + 1]
            + _kts_release_signing(rb.indent + "    ")
            + text[rb.open_brace + 1:]
        )
        changes.append("buildTypes release 에 signingConfig 연결")
        android = _find_block(text, _ANDROID)

    # 4) versionCode / versionName → -P 프로퍼티 반영
    if (
        'findProperty("versionCode")' not in text
        or 'findProperty("versionName")' not in text
    ):
        dc = _find_block(text, _DEFAULT_CONFIG, android.open_brace + 1, android.close_brace)
        if dc is None:
            raise PatchError("android { } 안에서 defaultConfig { } 블록을 찾을 수 없습니다")
        body = text[dc.open_brace + 1:dc.close_brace]

        if 'findProperty("versionCode")' not in body:
            m = re.search(r"^([ \t]*)versionCode[ \t]*=?[^\n]*$", body, re.M)
            if m is None:
                raise PatchError("defaultConfig 안에서 versionCode 줄을 찾을 수 없습니다")
            new_line = (
                m.group(1)
                + 'versionCode = (project.findProperty("versionCode") as String?)?.toInt() ?: '
                + DEFAULT_VERSION_CODE
            )
            body = body[:m.start()] + new_line + body[m.end():]
            changes.append("versionCode → -PversionCode 반영")

        if 'findProperty("versionName")' not in body:
            m = re.search(r"^([ \t]*)versionName[ \t]*=?[^\n]*$", body, re.M)
            if m is None:
                raise PatchError("defaultConfig 안에서 versionName 줄을 찾을 수 없습니다")
            new_line = (
                m.group(1)
                + 'versionName = (project.findProperty("versionName") as String?) ?: "'
                + DEFAULT_VERSION_NAME
                + '"'
            )
            body = body[:m.start()] + new_line + body[m.end():]
            changes.append("versionName → -PversionName 반영")

        text = text[:dc.open_brace + 1] + body + text[dc.close_brace:]

    return text, changes


def patch(text: str, kotlin: bool = False) -> tuple[str, list[str]]:
    """텍스트를 패치해 (새 텍스트, 변경 요약 목록) 을 돌려준다. 멱등(두 번째 호출은 변경 없음)."""
    try:
        if kotlin:
            return _patch_kts(text)
        return _patch_groovy(text)
    except ValueError as exc:  # _match_brace / _skip_string 오류
        raise PatchError(str(exc)) from exc


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) > 1:
        print(
            f"사용법: python3 {pathlib.Path(__file__).name} [android/app/build.gradle | android/app/build.gradle.kts]",
            file=sys.stderr,
        )
        return 2

    target: pathlib.Path | None = None
    if args:
        target = pathlib.Path(args[0])
        if not target.is_file():
            print(f"[patch_android_gradle] 파일이 없습니다: {target}", file=sys.stderr)
            return 1
    else:
        for name in ("android/app/build.gradle", "android/app/build.gradle.kts"):
            p = pathlib.Path(name)
            if p.is_file():
                target = p
                break
        if target is None:
            print(
                "[patch_android_gradle] android/app/build.gradle(또는 .kts)을 찾을 수 없습니다.\n"
                "  capacitor/ 폴더에서 먼저 `npx cap add android` 를 실행하세요.",
                file=sys.stderr,
            )
            return 1

    kotlin = target.name.endswith(".kts")
    try:
        original = target.read_text(encoding="utf-8")
        updated, changes = patch(original, kotlin=kotlin)
    except PatchError as exc:
        print(f"[patch_android_gradle] 패치 실패: {exc}\n  파일: {target}", file=sys.stderr)
        return 1

    dialect = "Kotlin DSL" if kotlin else "Groovy DSL"
    if updated == original:
        print(f"[patch_android_gradle] 이미 서명·버전 설정이 적용되어 있습니다 → {target} ({dialect}, 변경 없음)")
        return 0

    target.write_text(updated, encoding="utf-8")
    print(f"[patch_android_gradle] {len(changes)}개 항목 반영 → {target} ({dialect})")
    for c in changes:
        print(f"  · {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
