# Install on Android

## Requirements and download

Use Android 7 or later, API 24. Build a signed release APK as described in [Get the package](README.md#get-the-package). This fork's release app ID is `com.metrolist.music.fork` and debug uses `com.metrolist.music.fork.debug`, so both install next to upstream's `com.metrolist.music` and keep separate data. To carry a library over, export a backup in the upstream app and restore it in this one.

### Next to upstream's app

Both apps keep upstream's links, so with both installed:

- `https://metrolist.cc` links, Listen Together invites included, always open upstream's app: only upstream's app is verified for that domain.
- `metrolist://` links and the Discord sign-in callback `metrolist-auth://discord/callback` match both apps, and Android lists both as "Metrolist". Pick this fork in the chooser. If the Discord callback goes to upstream's app, the sign-in started in this one is lost; sign in again and pick this fork.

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

This fork's builds have no in-app updater: `UPDATER_ENABLED` is false, so Settings shows no Updates page and nothing checks upstream's releases. Update by building and installing again.

Uninstalling removes private settings, library and downloads. Exported shared-storage files can remain. Preserve those files and backups before deleting data.

## Common problems

For parsing or installation failure, check the Android requirement, app ID and signing key. For startup failure, record the exact build and device and use [crash recovery](../crash-recovery.md). Do not clear storage as a first step when a backup is still possible.
