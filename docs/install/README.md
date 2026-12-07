# Install Metrolist KMP

Choose your platform: [Android](android.md), [iOS and iPadOS](ios.md), [Windows](windows.md), [macOS](macos.md), or [Linux](linux.md).

## Get the package

This fork publishes no packages, and upstream's release packages do not contain its patches. Build the package for your platform from this branch: see [Build and run](../development.md#build-and-run) and, for desktop installers and archives, [native packages](../desktop.md#native-packages).

For an installable Android APK, run `./gradlew :androidApp:assembleRelease` with `KEYSTORE_PATH`, `KEYSTORE_PASSWORD`, `KEY_ALIAS` and `KEY_PASSWORD` set for a keystore of your own, for example one made with `keytool -genkeypair`. Without all four the release APK is unsigned and Android refuses to install it. The APK is written under `androidApp/build/outputs/apk/release/`. The debug build, `com.metrolist.music.debug`, is signed with the local debug key instead.

For Windows x64, run `metro-wv2-helper/build_helper.bat`, then `./gradlew :desktopApp:assembleWindowsRelease -Pmetrolist.debug=false` on Windows. It writes the portable `dist/Metrolist-Desktop-Windows.zip`. No local build produces the Windows installer: the release workflow builds it from a separate repository and binds it to upstream's release.

Upstream's [release workflow](../../.github/workflows/release.yml) publishes its packages under the names below; local builds write other filenames. `VERSION` below means the version in the filename.

| Platform | Release asset |
| --- | --- |
| Android | `Metrolist.apk` |
| iOS | `Metrolist.ipa` |
| Windows x64 | `Metrolist-Desktop-windows.zip`, `metrolist-installer-windows-x64-VERSION.exe` |
| Windows ARM64 | `metrolist-desktop-windows-arm64-VERSION.zip` |
| macOS | `metrolist-desktop-macos-arm64-VERSION.dmg`, `metrolist-desktop-macos-x64-VERSION.dmg` |
| Linux | `metrolist-desktop-linux-x64-VERSION.AppImage`, `metrolist-desktop-linux-arm64-VERSION.AppImage` |

The workflows do not produce MSI, DEB, RPM or Flatpak files. DEB/RPM Gradle targets and a local Flatpak build exist; see the [desktop reference](../desktop.md#native-packages).

## Before updating or uninstalling

The in-app update checks on Android, desktop and iOS follow upstream's releases. Those packages do not contain this fork's patches, so update by building again from this branch and installing that build.

Export a backup from Metrolist's settings and keep it outside the installation directory or mobile app storage. Keep downloaded music separately if you need it. Do not assume a backup includes every downloaded audio file.

Use the same platform, architecture and installation method for updates. Avoid downgrading a database created by a newer version; see [downgrade safety](../crash-recovery.md). Uninstalling a mobile app deletes its local data. Removing a desktop application can leave settings, credentials, caches and downloaded music behind.

When reporting an installation or startup failure, include the package filename, app version, OS version, CPU architecture and exact error. For desktop failures, collect the [application log](../desktop.md#logs-and-profiling). Remove account details and tokens before sharing logs.
