# VoiceStudio — Android phone quick start

This repository already contains a native Android app in `mobile/android/`.
It is not necessary to convert the desktop Electron app into a phone webpage to
use the phone app. The Android app is a separate Kotlin/Jetpack Compose client.

## Phone requirements

- Android 10 (API 29) or newer.
- Free storage for the app and the speech models you choose to download.
- Internet for the first model/runtime downloads. Once compatible models are
  installed, supported on-device tasks can run offline.
- Microphone permission for recording, cloning and dictation; file/media access
  when importing audio or video.

## Build an installable APK without a computer

A GitHub Actions workflow is included at
`.github/workflows/android-apk-manual.yml`.

1. Put this project in a GitHub repository you own (or upload the changed files
   to the repository you use for this project).
2. Open that repository in Chrome on your Android phone and sign in to GitHub.
3. Open **Actions** → **Build Android APK** → **Run workflow**.
4. Wait for the workflow to finish successfully.
5. Open its run, scroll to **Artifacts**, and download `VoiceStudio-Android-debug-APK`.
6. Extract the artifact ZIP, tap the `.apk` file, and allow Chrome/Files to
   install apps from that source if Android asks.

The workflow creates a debug APK for personal testing. It is not a Play Store
release-signed APK. Keep the same signing key for future production updates.

## First launch

1. Open VoiceStudio and review the privacy/voice-consent prompts.
2. Open **Models** and download the models required for the feature you want.
3. Open **Speech**, **Voices**, **Dictate** or **Dub** and grant only the
   permissions required for that task.
4. For computer-backed tasks, use **Connect** to pair with a VoiceStudio host.
   Phone-only tasks do not require pairing when the required on-device models
   are installed.

## What is included

The existing Android app source includes native screens and implementation for
speech generation, voice management/cloning, dictation, dubbing, model
management, settings and optional connection to a VoiceStudio computer. The
exact engines and available operations depend on the installed model packages,
Android device capability and the permissions granted.

## Important limitations

- The upstream project labels Android as a **Preview** app. This package does
  not change that upstream support status.
- Model downloads can be large and require storage and network data.
- Not every desktop engine or desktop-only workflow is available on Android.
- This source package has not been built or device-tested in this environment.
  A successful GitHub Actions build and a real-device smoke test are still
  required before treating the APK as verified.
- The project is licensed under AGPL-3.0-only; see `LICENSE` and
  `LICENSE-NOTICE.md` before redistributing modified builds.
