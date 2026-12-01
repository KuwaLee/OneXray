import os
import shutil
from pathlib import Path

from app.builder import Builder
from app.command_line import flutter_command, run_command

# ONEXRAY_ANDROID_APK_ONLY=1 builds a universal APK into the output directory
# instead of publishing an app bundle to Google Play. The APK is signed with
# android/keystore/keystore.properties when present, else with the debug key.
APK_ONLY_ENV = "ONEXRAY_ANDROID_APK_ONLY"


class AndroidBuilder(Builder):
    def build_app(self):
        if os.environ.get(APK_ONLY_ENV) == "1":
            self.build_apk()
            return
        run_command(
            [
                flutter_command(),
                "build",
                "appbundle",
                "--target-platform",
                "android-arm64,android-x64",
            ],
            cwd=self.root_dir,
        )
        run_command(
            ["fastlane", "deploy", "--verbose"],
            cwd=self.project_dir,
            env={"ONEXRAY_BUILD_NUMBER": str(self.build_number)},
        )
        shutil.copy2(
            Path(self.root_dir) / "build/app/outputs/bundle/release/app-release.aab",
            self.output_dir,
        )

    def build_apk(self):
        run_command(
            [
                flutter_command(),
                "build",
                "apk",
                "--release",
                "--target-platform",
                "android-arm64,android-x64",
            ],
            cwd=self.root_dir,
        )
        shutil.copy2(
            Path(self.root_dir) / "build/app/outputs/flutter-apk/app-release.apk",
            Path(self.output_dir) / "OneXray-android-universal.apk",
        )
