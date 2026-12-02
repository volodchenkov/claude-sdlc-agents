# Mobile

> Fill in: the Inventory, the Interop line, the Hosts table and the device
> matrix for this project. Read by android-developer, ios-developer,
> mobile-tester, system-analyst, designer, architect and reviewer.
>
> House default stack for native mobile apps (iOS + Android) over our standard
> backend (Django + DRF + drf-spectacular, REST/JSON). Copy into a project's
> `kb/` and fill in the **Inventory**; the stack below is locked — a deviation
> needs an ADR in the SPEC that names the reason.
>
> Versions: the latest stable on 2026-12-02, checked against Maven Central,
> Google Maven, Gradle and GitHub releases. Re-check them at project bootstrap;
> never pin a version from memory.

## Inventory

> Fill in: one row per mobile app in this repo.

| App | Path | Platforms | Purpose |
|---|---|---|---|
| `<name>` | `apps/<dir>` | iOS + Android | <one-line purpose> |

## Architecture (locked)

**Shared Kotlin Multiplatform core + native UI on each platform.**

- `shared/` (KMP): models, API client, local DB, business rules, ViewModels.
- `androidApp/`: Jetpack Compose + Material 3.
- `iosApp/`: SwiftUI, consumes `shared` through SwiftPM.

Why native UI and not Compose Multiplatform on iOS: CMP is stable on iOS since
1.8 but draws its own widgets (Skia), so scrolling, button placement and system
styling differ from what iOS users expect; XCTest and VoiceOver see Compose
semantics only through CMP's accessibility bridge, not native UIKit elements; the iOS binary grows by tens of MB. That weighs most where iOS
is a priority market (<fill in: markets>). CMP shared UI is allowed by ADR for internal tools where speed matters
more than native feel (e.g. a POS terminal).

Not used: Flutter, React Native, CMP for iOS UI by default, Retrofit, RxJava,
Dagger / Anvil / kapt, MVIKotlin / Decompose, CocoaPods, protobuf.

## Build

| What | Choice | Version |
|---|---|---|
| Kotlin | Kotlin; Swift interop via built-in **Swift export** (Beta in 2.5) | 2.5.0 |
| Fallback if Swift export breaks on Flow / suspend / sealed | Kotlin 2.4.21 + **SKIE** (supports ≤ 2.4.21; no 2.5 yet) | SKIE 0.10.16 |
| Android Gradle Plugin | AGP; shared module uses `com.android.kotlin.multiplatform.library` (the old `com.android.library` + KMP pair is removed in AGP 10) | 9.5.3 |
| Gradle | wrapper; version catalog `gradle/libs.versions.toml`; convention plugins in `build-logic/` | 9.9.3 |
| iOS packaging | SwiftPM: with Swift export Kotlin generates `Package.swift`; with the SKIE fallback the XCFramework is wrapped in a hand-written `Package.swift` | — |
| Min platforms | Android API 26, iOS 17 (Observation framework) | — |
| compile / target SDK | the latest stable Android platform | 36 |

Swift export vs SKIE is decided by the first spike: build on 2.5.0 with Swift
export, consume a shared ViewModel, a `StateFlow`, a `suspend` function and a
sealed class from SwiftUI. Any of them broken → fall back to 2.4.21 + SKIE.

**Interop:** `<Swift export | SKIE>` — decided `<date>`, spike `<link>`. (Fill in.)

Libraries are pinned in `gradle/libs.versions.toml` (and SwiftPM `Package.resolved`).
A library named in this file is approved; its version is the latest stable from
the official release page at bootstrap or upgrade. A library not named here
needs an ADR.

## Hosts and order of work

| Platform | Host | Status |
|---|---|---|
| `shared` + Android (build, unit tests, emulator) | Linux pipeline host (<name>): Android SDK in `$ANDROID_HOME`, KVM for the emulator | <fill in> |
| iOS (Xcode, simulator) | macOS host — <fill in: permanent Mac, or a cloud Mac rented when iOS work is batched (e.g. Scaleway Mac mini), and how it is provisioned> | <fill in> |
| Real devices | Android: USB to the Linux host, over `adb`. iPhone: USB to the macOS host, over Xcode / `xcrun devicectl` | <fill in> |

- Kotlin/Native Apple targets and the iOS app build only on macOS. Linux never
  builds them; that is why platform capabilities are injected interfaces, not
  `expect`/`actual` (below).
- **Order:** a feature lands in `shared` + Android first (android-developer →
  mobile-tester → gate 3 → MR merged). The iOS part of the feature is its own
  root, built by the ios-developer on the macOS host from `<base>` with that
  `shared` merged. No branch crosses hosts before gate 3.
- Until a macOS host is in the workspace roster, iOS roots wait; the
  ios-developer is not in the roster.

## Device matrix

> Fill in: the emulator images and devices the mobile-tester runs on.

| Platform | Emulator / simulator | Real device |
|---|---|---|
| Android | API 26 small phone, latest API phone | <model, Android version> |
| iOS | oldest supported iOS small iPhone, latest iOS | <model, iOS version> |

## Shared core

| Layer | Choice | Version | Why |
|---|---|---|---|
| HTTP | Ktor client (Darwin engine on iOS, OkHttp on Android), `Auth` plugin with bearer + refresh for SimpleJWT, `ContentEncoding` (gzip/brotli) | 3.6.2 | The KMP standard; Retrofit is Android-only |
| JSON | kotlinx.serialization | 1.13.0 | Compile-time, multiplatform |
| API client | Generated from the backend's drf-spectacular schema (`/api/schema/`) with `openapi-kmp-gen`; fallback: generate models only, write the Ktor client by hand | 1.6.0 | One contract with the backend; the official openapi-generator targets Ktor 1.6.7 |
| Local DB / offline | Room 3 (`androidx.room3`) with the KSP Gradle plugin for its code generation (KSP version matching Kotlin) | 3.0.3 | Google's official DB, rebuilt for KMP; iOS supported |
| Key-value settings | DataStore (KMP) | 1.3.0 | Official, works in `commonMain` |
| Tokens / secrets | Own secure-storage interface in `shared` (~50 lines), implemented per app: Keychain on iOS, Tink-encrypted DataStore on Android | Tink 1.24.0 | EncryptedSharedPreferences is deprecated; third-party KMP vaults are young |
| DI | Koin | 4.2.2 | Plain Kotlin, no codegen, largest KMP docs base. Metro (compile-time) is the candidate to revisit |
| Async | kotlinx.coroutines + Flow | 1.11.0 | Standard |
| Date / time | kotlinx-datetime | 0.8.0 | Standard |
| State | AndroidX ViewModel (KMP) exposing `StateFlow<UiState>`; one-way data flow | lifecycle 2.11.1 | Google's documented KMP + SwiftUI path |
| Logging | Kermit; a writer forwards warnings/errors to Crashlytics | 2.2.0 | KMP logger with a Crashlytics sink |

## Android UI

| What | Choice | Version |
|---|---|---|
| UI | Jetpack Compose (BOM) | 2026.11.01 |
| Components | Material 3, incl. Expressive components | 1.5.0 |
| Navigation | Navigation 3 | 1.2.2 |
| Images | Coil 3 | 3.6.3 |
| Edge-to-edge, adaptive layouts | per the official Android skills | — |

## iOS UI

- SwiftUI, `@Observable` wrappers over shared ViewModels (one thin adapter per
  screen observing the `StateFlow` as an `AsyncSequence`).
- Navigation: `NavigationStack`. Images: `AsyncImage`.
- Built with the current Xcode / iOS SDK (App Store requires the iOS 26 SDK
  since 2026-04-28); Liquid Glass comes with the SDK.

## Design system

**Design dependency on a mobile root:** the SPEC marks it «required» when the
screens need a brief; the designer writes the Mode A brief before code as on
any root. There is no Mode B (UX review) for native apps yet, so the reviewer
waits for one only when the root has a Frontend sub-issue; the
mobile-tester's criteria 3–5 cover the implemented native screens.

Tokens (colors, typography, spacing, radii) are defined once in this KB and
implemented as a theme on each platform (`MaterialTheme` on Android, a
`Theme` environment on iOS). Components stay native.

## Platform capabilities

Rule: a Kotlin interface in `shared`, implemented by each app (Kotlin on
Android, Swift on iOS) and injected — not `expect`/`actual`, because the iOS
side is built on another host. No cross-platform wrappers around these SDKs.
The SDKs below are approved; versions per «Libraries are pinned» above.

| Capability | Android | iOS |
|---|---|---|
| Camera | CameraX | AVFoundation |
| Barcode / QR scanning | ML Kit Barcode Scanning (on-device) | VisionKit `DataScannerViewController` |
| Barcode / QR generation | ZXing core | CoreImage filters |
| Audio recording | MediaRecorder | AVAudioRecorder |
| Audio / video playback | Media3 ExoPlayer | AVPlayer |
| Biometrics | androidx.biometric | LocalAuthentication |
| Background work | WorkManager | BGTaskScheduler / background `URLSession` |
| Location / maps | Fused Location, Maps Compose (Yandex MapKit for RU markets) | CoreLocation, MapKit |
| Push | Firebase Cloud Messaging | APNs (via Firebase) |
| Remote config | Firebase Remote Config | Firebase Remote Config |
| Crash reporting | Firebase Crashlytics | Firebase Crashlytics |
| In-app update / review | Play In-App Updates / Review | `SKStoreReviewController` |
| Files / photos picker | Photo Picker, SAF | PhotosPicker, `fileImporter` |

### File uploads (S3)

The app never holds storage keys. The backend issues a presigned URL
(django-storages / boto3); the app uploads straight to S3 with Ktor. Large or
retryable uploads run in the background (WorkManager / background `URLSession`);
a retry whose presigned URL has expired (403) asks the backend for a new URL first.

### Transport

REST + JSON with gzip/brotli, pagination and ETags. Not protobuf: DRF and
drf-spectacular do not speak it, the OpenAPI client generation is lost, and the
payloads of CRUD and offline sync are small. A binary transport needs an ADR
with a measured reason (realtime stream, very large payloads).

## Tests

| Level | Tool |
|---|---|
| Shared logic | kotlin-test, Turbine (1.2.1) for flows, in-memory Room |
| Android UI | Compose UI tests |
| iOS UI | Swift Testing, XCUITest |
| End to end on a device (mobile-tester) | Maestro flows in `.maestro/`, committed with the feature as regression |

## Lint / format

ktlint (Gradle plugin `org.jlleitschuh.gradle.ktlint`) + Android Lint; swift-format. detekt only when 2.x is stable (1.23.x is
the old line, 2.0 is alpha).

## CI / CD

- <fill in: CI provider; house default GitLab CI>. Android jobs on a Linux runner (Docker image with the SDK).
- iOS jobs on a macOS runner (self-hosted Mac, later a cloud Mac) with fastlane:
  `match` for signing, `upload_to_testflight`.
- Android releases to the Play internal track (fastlane `supply` or
  gradle-play-publisher).

## Agent tooling

- Android: the `android` CLI — a separate download, not part of the SDK
  command-line tools (<https://developer.android.com/tools/agents/android-cli>);
  `android init` installs its skill — and
  Google's official skills (`android skills list`) — `android-cli`,
  `navigation-3`, `edge-to-edge`, `testing-setup`, `jetpack-compose-performance`.
  Not `agp-9-upgrade` (not for KMP). Device work falls back to `adb` when a CLI
  subcommand is missing.
- iOS: `xcodebuild` and `xcrun simctl` on the macOS host.
- End to end: Maestro CLI on the host that runs the emulator / devices.
- Roles: android-developer (`shared` + the Compose app), ios-developer
  (SwiftUI), mobile-tester (emulator, simulator, USB devices).

## Commands

The commands (build, test, lint, install, run) live in `kb/verify.md` — the
single source. Fill them in there at bootstrap.

## Sources (checked 2026-12-02)

- Versions: Maven Central / Google Maven metadata, `services.gradle.org`, GitHub releases.
- Kotlin 2.5 Swift export Beta: https://kotlinlang.org/docs/whatsnew25.html
- SKIE support up to 2.4.21: https://github.com/touchlab/SKIE/releases (0.10.16)
- AGP 9 KMP plugin: https://blog.jetbrains.com/kotlin/2026/01/update-your-projects-for-agp9/
- Room 3 for KMP: https://developer.android.com/jetpack/androidx/releases/room3
- App Store iOS 26 SDK requirement: https://developer.apple.com/news/upcoming-requirements/?id=04282026a
- openapi-generator Kotlin targets Ktor 1.6.7: https://openapi-generator.tech/docs/generators/kotlin/
- Compose Multiplatform on iOS (Skia rendering, XCTest opacity, binary size): https://batteriesincluded.io/insights/kotlin-multiplatform-and-compose-multiplatform
