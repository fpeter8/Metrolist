# Install on Android

## Requirements and download

Use Android 7 or later, API 24. Build a signed release APK as described in [Get the package](README.md#get-the-package). The release app ID is `com.metrolist.music`; debug uses `com.metrolist.music.debug`. An APK signed with your own key cannot update an installed upstream APK, which carries upstream's key: export a backup, uninstall the upstream app, install your build, then restore the backup.

## Install and verify

1. Open the APK and allow installation from that browser or file manager when Android prompts.
2. Install, then remove that installation permission if no longer needed.
3. Complete onboarding and check the version in settings.
4. Play audio, lock the screen and check system controls. If signing in, verify the account after reopening.

## Android Auto

Complete onboarding first; playback services remain disabled until it finishes. Sideloaded media apps may also need Android Auto's developer **Unknown sources** setting, separate from Android's APK installation permission. Follow [Google's car-app testing instructions](https://developer.android.com/training/cars/testing#unknown-sources), then check Android Auto's Customize launcher list.

If the app is missing, report the phone/OS, Android Auto and app versions, package source and launcher-list state. If it appears but cannot browse, collect logs and see [service binding](../android-startup.md#service-binding).

## Update and uninstall

[Export a backup](README.md#before-updating-or-uninstalling). Install an APK with the same app ID and signing key over the existing app. Debug and release builds do not update each other.

The in-app updater downloads upstream's release APK, which lacks this fork's patches and carries a different signing key. The updater rejects it with a checksum error, which here means the key differs; retrying without verification fails too, because Android refuses the key. Update by building and installing again. The updater installs through the Android package installer by default. While the update details screen is resumed, `UpdateInstallReceiver` launches any system confirmation prompt directly from that activity so it stays above Metrolist's task; if no update screen is resumed, Android 10 and newer post an update prompt notification (whose swipe dismissal aborts and clears the pending install) while older versions try launching the prompt and fall back to that notification on failure. In Settings > Updates, **Install updates with** can switch to root or [Shizuku](https://shizuku.rikka.app/). Both stream the verified APK into `pm install -i com.metrolist.music`, so no prompt appears, and choosing either runs `pm set-installer` to record Metrolist as its own installer. On Android 12 and newer the package installer also updates Metrolist without a prompt once it may install apps, using `UPDATE_PACKAGES_WITHOUT_USER_ACTION`, unless another app has claimed update ownership on Android 14 and newer. **Install updates automatically** downloads each update found by the startup or hourly check and installs it once playback is paused or stopped. After a failed automatic install it waits for the next launch. It needs one of those prompt-free paths. Installing closes Metrolist, which does not reopen by itself; `UpdateInstallReceiver` clears any pending confirmation prompt notification on `MY_PACKAGE_REPLACED`, and when update notifications are enabled, background or post-kill install failures post an error notification carrying the installer failure details.

Uninstalling removes private settings, library and downloads. Exported shared-storage files can remain. Preserve those files and backups before deleting data.

## Common problems

For parsing or installation failure, check the Android requirement, app ID and signing key. For startup failure, record the exact build and device and use [crash recovery](../crash-recovery.md). Do not clear storage as a first step when a backup is still possible.
