#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_android_gradle.py 오프라인 단위 테스트 (네트워크·Node·Gradle 불필요).

실행 (capacitor 폴더에서):
    python3 -m unittest discover -s ci -p "test_*.py" -v
    # 또는
    python3 ci/test_patch_android_gradle.py
"""
from __future__ import annotations

import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import patch_android_gradle as pg  # noqa: E402

SCRIPT = pathlib.Path(__file__).resolve().parent / "patch_android_gradle.py"

# Capacitor 9.2.1 (`@capacitor/cli@9.2.1/assets/android-template.tar.gz`) 의
# android/app/build.gradle 원본에 `npx cap add android` 가 하는 appId/namespace 치환
# (com.getcapacitor.app → com.hongjun.kiipstudy)을 적용한 것과 같은 샘플.
GROOVY_TEMPLATE = '''apply plugin: 'com.android.application'

def androidxAppCompatVersion = rootProject.ext.androidxAppCompatVersion
def androidxCoordinatorLayoutVersion = rootProject.ext.androidxCoordinatorLayoutVersion
def coreSplashScreenVersion = rootProject.ext.coreSplashScreenVersion
def junitVersion = rootProject.ext.junitVersion
def androidxJunitVersion = rootProject.ext.androidxJunitVersion
def androidxEspressoCoreVersion = rootProject.ext.androidxEspressoCoreVersion

android {
    namespace = "com.hongjun.kiipstudy"
    compileSdk = rootProject.ext.compileSdkVersion
    defaultConfig {
        applicationId "com.hongjun.kiipstudy"
        minSdkVersion rootProject.ext.minSdkVersion
        versionCode 1
        versionName "1.0"
        testInstrumentationRunner "androidx.test.runner.AndroidJUnitRunner"
        aaptOptions {
             // Files and dirs to omit from the packaged assets dir, modified to accommodate modern web apps.
             // Default: https://android.googlesource.com/platform/frameworks/base/+/282e181b58cf72b6ca770dc7ca5f91f135444502/tools/aapt/AaptAssets.cpp#61
            ignoreAssetsPattern = '!.svn:!.git:!.ds_store:!*.scc:.*:!CVS:!thumbs.db:!picasa.ini:!*~'
        }
    }
    buildTypes {
        release {
            minifyEnabled true
            proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
        }
    }
}

dependencies {
    implementation fileTree(include: ['*.jar'], dir: 'libs')
    implementation "androidx.appcompat:appcompat:$androidxAppCompatVersion"
    implementation "androidx.coordinatorlayout:coordinatorlayout:$androidxCoordinatorLayoutVersion"
    implementation "androidx.core:core-splashscreen:$coreSplashScreenVersion"
    implementation project(':capacitor-android')
    testImplementation "junit:junit:$junitVersion"
    androidTestImplementation "androidx.test.ext:junit:$androidxJunitVersion"
    androidTestImplementation "androidx.test.espresso:espresso-core:$androidxEspressoCoreVersion"
}

apply from: 'capacitor.build.gradle'

try {
    def servicesJSON = file('google-services.json')
    if (servicesJSON.text) {
        apply plugin: 'com.google.gms.google-services'
    }
} catch(Exception e) {
    logger.info("google-services.json not found, google-services plugin not applied. Push Notifications won't work")
}
'''

# Capacitor 9 템플릿을 Kotlin DSL 로 옮긴 형태 (release { } 사용).
KTS_RELEASE = '''plugins {
    id("com.android.application")
}

android {
    namespace = "com.hongjun.kiipstudy"
    compileSdk = 37

    defaultConfig {
        applicationId = "com.hongjun.kiipstudy"
        minSdk = 26
        targetSdk = 37
        versionCode = 1
        versionName = "1.0"
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_21
        targetCompatibility = JavaVersion.VERSION_21
    }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.8.0")
    implementation(project(":capacitor-android"))
}
'''

# buildTypes 에서 release 를 getByName("release") 으로 여는 형태.
KTS_GETBYNAME = '''import com.android.build.gradle.BaseExtension

android {
    namespace = "com.hongjun.kiipstudy"
    defaultConfig {
        versionCode = 1
        versionName = "1.0"
    }
    buildTypes {
        getByName("release") {
            isMinifyEnabled = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }
}
'''


def brace_balance(text: str) -> int:
    """문자열·주석을 건너뛰고 { } 깊이 차이를 돌려준다 (0 이면 균형)."""
    depth = 0
    i = 0
    n = len(text)
    while i < n:
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
            continue
        if text.startswith("/*", i):
            j = text.find("*/", i)
            i = j + 2
            continue
        c = text[i]
        if c in "'\"":
            if text.startswith(c * 3, i):
                j = text.find(c * 3, i + 3)
                i = j + 3
                continue
            j = i + 1
            while j < n and text[j] != c:
                j += 2 if text[j] == "\\" else 1
            i = j + 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
        i += 1
    return depth


def block_of(text: str, pattern: str, start: int = 0):
    blk = pg._find_block(text, pattern, start)
    assert blk is not None, pattern
    return blk


class GroovyPatchTests(unittest.TestCase):
    def test_template_is_unpatched_first(self):
        self.assertNotIn("signingConfigs", GROOVY_TEMPLATE)
        self.assertIn("versionCode 1", GROOVY_TEMPLATE)
        self.assertIn('versionName "1.0"', GROOVY_TEMPLATE)

    def test_template_patched(self):
        out, changes = pg.patch(GROOVY_TEMPLATE, kotlin=False)
        self.assertEqual(len(changes), 5, changes)
        self.assertEqual(brace_balance(out), 0)

        # 1) 로더: android { } 위(최상위)
        self.assertIn("def keystoreProperties = new Properties()", out)
        self.assertIn('rootProject.file("key.properties")', out)
        self.assertLess(out.index("keystorePropertiesFile = rootProject.file"), out.index("\nandroid {"))

        # 2) signingConfigs.release: android { } 안, buildTypes 앞
        android = block_of(out, pg._ANDROID)
        signing = block_of(out, r"^[ \t]*signingConfigs\s*\{", android.open_brace + 1)
        build_types = block_of(out, pg._BUILD_TYPES, android.open_brace + 1)
        self.assertGreater(signing.open_brace, android.open_brace)
        self.assertLess(signing.close_brace, build_types.line_start)
        self.assertLess(build_types.close_brace, android.close_brace)
        body = out[signing.open_brace:signing.close_brace]
        self.assertIn('storeFile file(keystoreProperties["storeFile"] ?: "kiip-release.keystore")', body)
        self.assertIn('storePassword keystoreProperties["storePassword"]', body)
        self.assertIn('keyAlias keystoreProperties["keyAlias"]', body)
        self.assertIn('keyPassword keystoreProperties["keyPassword"]', body)
        self.assertIn("if (keystorePropertiesFile.exists()) {", body)

        # 3) buildTypes.release 안에 signingConfig
        release = block_of(out, pg._RELEASE_GROOVY, build_types.open_brace + 1)
        rel_body = out[release.open_brace:release.close_brace]
        self.assertIn("signingConfig signingConfigs.release", rel_body)
        self.assertIn("minifyEnabled true", rel_body)
        self.assertEqual(out.count("signingConfig signingConfigs.release"), 1)

        # 4) versionCode / versionName → -P 반영
        default_config = block_of(out, pg._DEFAULT_CONFIG, android.open_brace + 1)
        dc_body = out[default_config.open_brace:default_config.close_brace]
        self.assertIn(
            'versionCode project.hasProperty("versionCode") ? project.property("versionCode").toInteger() : 1',
            dc_body,
        )
        self.assertIn(
            'versionName project.hasProperty("versionName") ? project.property("versionName").toString() : "1.0.0"',
            dc_body,
        )
        self.assertNotIn("versionCode 1", out)
        self.assertNotIn('versionName "1.0"', out)

        # 기존 내용 보존
        self.assertIn('applicationId "com.hongjun.kiipstudy"', out)
        self.assertIn('namespace = "com.hongjun.kiipstudy"', out)
        self.assertIn("apply from: 'capacitor.build.gradle'", out)

    def test_template_idempotent(self):
        once, _ = pg.patch(GROOVY_TEMPLATE, kotlin=False)
        twice, changes2 = pg.patch(once, kotlin=False)
        self.assertEqual(changes2, [])
        self.assertEqual(once, twice)
        self.assertEqual(twice.count("def keystoreProperties = new Properties()"), 1)
        self.assertEqual(twice.count("signingConfigs {"), 1)

    def test_partial_patch_completed(self):
        # versionCode 만 이미 반영된 파일에 나머지가 채워지는지
        partial = GROOVY_TEMPLATE.replace(
            "versionCode 1",
            'versionCode project.hasProperty("versionCode") ? project.property("versionCode").toInteger() : 1',
        )
        out, changes = pg.patch(partial, kotlin=False)
        self.assertEqual(len(changes), 4, changes)
        self.assertIn('project.hasProperty("versionName")', out)
        self.assertIn("signingConfigs {", out)

    def test_comments_and_strings_with_braces(self):
        sample = GROOVY_TEMPLATE.replace(
            "    buildTypes {\n        release {\n            minifyEnabled true",
            "    // 설정 메모: { 중괄호 } 와 \"따옴표\" 가 주석에 있어도 블록 찾기에 영향 없음\n"
            "    /* 블록 주석 { } */\n"
            "    buildTypes {\n        release {\n            // release { } 안 주석\n"
            "            minifyEnabled true",
        )
        out, changes = pg.patch(sample, kotlin=False)
        self.assertEqual(len(changes), 5)
        self.assertEqual(brace_balance(out), 0)
        self.assertIn("// 설정 메모: { 중괄호 } 와 \"따옴표\" 가 주석에 있어도 블록 찾기에 영향 없음", out)
        release = block_of(out, pg._RELEASE_GROOVY, block_of(out, pg._BUILD_TYPES).open_brace + 1)
        self.assertIn("signingConfig signingConfigs.release", out[release.open_brace:release.close_brace])
        again, ch2 = pg.patch(out, kotlin=False)
        self.assertEqual(ch2, [])
        self.assertEqual(again, out)

    def test_missing_android_block_raises(self):
        with self.assertRaises(pg.PatchError):
            pg.patch("plugins { id 'java' }\n", kotlin=False)

    def test_missing_version_line_raises(self):
        sample = GROOVY_TEMPLATE.replace("        versionCode 1\n", "")
        with self.assertRaises(pg.PatchError):
            pg.patch(sample, kotlin=False)


class KotlinPatchTests(unittest.TestCase):
    def test_kts_release_block_patched(self):
        out, changes = pg.patch(KTS_RELEASE, kotlin=True)
        self.assertEqual(len(changes), 6, changes)  # import(1항목) + 로더 + signingConfigs + 연결 + 버전 2개
        self.assertEqual(brace_balance(out), 0)

        # imports 가 파일 맨 위(plugins 블록 앞)에 생김
        self.assertTrue(out.startswith("import java.util.Properties\nimport java.io.FileInputStream\n\nplugins {"), out[:120])
        self.assertEqual(out.count("import java.util.Properties"), 1)
        self.assertEqual(out.count("import java.io.FileInputStream"), 1)

        # 로더는 android { } 위
        self.assertIn("val keystoreProperties = Properties()", out)
        self.assertLess(out.index("keystorePropertiesFile = rootProject.file"), out.index("\nandroid {"))

        android = block_of(out, pg._ANDROID)
        signing = block_of(out, r"^[ \t]*signingConfigs\s*\{", android.open_brace + 1)
        bt = block_of(out, pg._BUILD_TYPES, android.open_brace + 1)
        self.assertLess(signing.close_brace, bt.line_start)
        sbody = out[signing.open_brace:signing.close_brace]
        self.assertIn('create("release") {', sbody)
        self.assertIn('storeFile = file(keystoreProperties.getProperty("storeFile") ?: "kiip-release.keystore")', sbody)
        self.assertIn('storePassword = keystoreProperties.getProperty("storePassword")', sbody)
        self.assertIn('keyAlias = keystoreProperties.getProperty("keyAlias")', sbody)
        self.assertIn('keyPassword = keystoreProperties.getProperty("keyPassword")', sbody)

        release = block_of(out, r"^[ \t]*release\s*\{", bt.open_brace + 1)
        rbody = out[release.open_brace:release.close_brace]
        self.assertIn('signingConfig = signingConfigs.getByName("release")', rbody)
        self.assertIn("isMinifyEnabled = true", rbody)

        dc = block_of(out, pg._DEFAULT_CONFIG, android.open_brace + 1)
        dc_body = out[dc.open_brace:dc.close_brace]
        self.assertIn(
            'versionCode = (project.findProperty("versionCode") as String?)?.toInt() ?: 1', dc_body
        )
        self.assertIn(
            'versionName = (project.findProperty("versionName") as String?) ?: "1.0.0"', dc_body
        )
        self.assertNotIn("versionCode = 1\n", out)
        self.assertNotIn('versionName = "1.0"\n', out)
        self.assertIn('applicationId = "com.hongjun.kiipstudy"', out)

    def test_kts_idempotent(self):
        once, _ = pg.patch(KTS_RELEASE, kotlin=True)
        twice, changes = pg.patch(once, kotlin=True)
        self.assertEqual(changes, [])
        self.assertEqual(once, twice)

    def test_kts_existing_imports_reused(self):
        sample = KTS_RELEASE.replace(
            "plugins {",
            "import java.io.FileInputStream\n\nplugins {",
        )
        out, changes = pg.patch(sample, kotlin=True)
        self.assertEqual(out.count("import java.io.FileInputStream"), 1)
        self.assertEqual(out.count("import java.util.Properties"), 1)
        # 기존 import 바로 다음 줄에 추가
        self.assertIn("import java.io.FileInputStream\nimport java.util.Properties\n\nplugins {", out)
        self.assertEqual(brace_balance(out), 0)

    def test_kts_get_by_name_release(self):
        out, changes = pg.patch(KTS_GETBYNAME, kotlin=True)
        self.assertEqual(brace_balance(out), 0)
        bt = block_of(out, pg._BUILD_TYPES)
        rel = block_of(out, r'^[ \t]*getByName\(\s*"release"\s*\)\s*\{', bt.open_brace + 1)
        self.assertIn('signingConfig = signingConfigs.getByName("release")', out[rel.open_brace:rel.close_brace])
        self.assertIn('create("release")', out)
        # 기존 import 가 있으면 그 뒤에 추가되고, 없던 FileInputStream 만 추가됨
        self.assertEqual(out.count("import com.android.build.gradle.BaseExtension"), 1)
        self.assertEqual(out.count("import java.util.Properties"), 1)
        self.assertEqual(out.count("import java.io.FileInputStream"), 1)
        self.assertTrue(out.startswith("import com.android.build.gradle.BaseExtension\nimport java.util.Properties"))
        again, ch2 = pg.patch(out, kotlin=True)
        self.assertEqual(ch2, [])
        self.assertEqual(again, out)

    def test_kts_missing_release_raises(self):
        sample = KTS_RELEASE.replace("release {", "debug {")
        with self.assertRaises(pg.PatchError):
            pg.patch(sample, kotlin=True)


class CliTests(unittest.TestCase):
    def _run(self, cwd: pathlib.Path, *args: str) -> subprocess.CompletedProcess:
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            timeout=60,
        )

    def test_defaults(self):
        self.assertEqual(pg.DEFAULT_VERSION_CODE, "1")
        self.assertEqual(pg.DEFAULT_VERSION_NAME, "1.0.0")

    def test_cli_groovy_autodetect_and_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            cap = pathlib.Path(tmp) / "capacitor"
            gradle = cap / "android" / "app" / "build.gradle"
            gradle.parent.mkdir(parents=True)
            gradle.write_text(GROOVY_TEMPLATE, encoding="utf-8")

            r1 = self._run(cap)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertIn("5개 항목 반영", r1.stdout)
            self.assertIn("Groovy DSL", r1.stdout)
            patched = gradle.read_text(encoding="utf-8")
            self.assertIn("signingConfig signingConfigs.release", patched)

            r2 = self._run(cap)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertIn("변경 없음", r2.stdout)
            self.assertEqual(gradle.read_text(encoding="utf-8"), patched)

    def test_cli_kts_autodetect(self):
        with tempfile.TemporaryDirectory() as tmp:
            cap = pathlib.Path(tmp) / "capacitor"
            gradle = cap / "android" / "app" / "build.gradle.kts"
            gradle.parent.mkdir(parents=True)
            gradle.write_text(KTS_RELEASE, encoding="utf-8")

            r1 = self._run(cap)
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertIn("Kotlin DSL", r1.stdout)
            self.assertIn('create("release")', gradle.read_text(encoding="utf-8"))

    def test_cli_explicit_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            gradle = pathlib.Path(tmp) / "build.gradle"
            gradle.write_text(GROOVY_TEMPLATE, encoding="utf-8")
            r = self._run(pathlib.Path(tmp), str(gradle))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("signingConfigs.release", gradle.read_text(encoding="utf-8"))

    def test_cli_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = self._run(pathlib.Path(tmp))
            self.assertEqual(r.returncode, 1)
            self.assertIn("찾을 수 없습니다", r.stderr)

            r2 = self._run(pathlib.Path(tmp), str(pathlib.Path(tmp) / "nope.gradle"))
            self.assertEqual(r2.returncode, 1)
            self.assertIn("파일이 없습니다", r2.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
