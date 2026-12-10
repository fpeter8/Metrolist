# Fork ledger

This branch (`fork`) is a patch stack on top of an upstream release tag of
[MetrolistGroup/Metrolist](https://github.com/MetrolistGroup/Metrolist). It is never proposed upstream.
The base and the list of patches are in the note at the top of `README.md`.

## Branches

| Branch | Base | Purpose |
|---|---|---|
| `main` | `upstream/main` | Mirror of upstream. Never commit to it. |
| `fix/…`, `feat/…` | `upstream/main` | One upstream PR each; follow `AGENTS.md`. |
| `fork` | release tag | This stack: one commit per patch, listed in `README.md` in stack order. |

## Kinds of patch

- **upstream** – PR to upstream; cherry-picked here while pending, dropped once the base contains it.
- **private** – exists only here; commit scope `fork`, e.g. `feat(fork): …`.
- **partial** – a toggleable public part (upstream PR, cherry-picked here) followed by a separate
  private commit holding the opinionated delta (defaults, toggles forced on). Keep the delta small.

Every commit carries a `Fork-Patch: <slug>` trailer, plus `Upstream-PR: MetrolistGroup/Metrolist#<n>`
when one exists. Keep one commit per patch with `fixup!` commits and `git rebase -i --autosquash`.

Every commit also adds or updates its own line in the `README.md` note, in the same commit:
`` - `<slug>`: <one-line summary> ``, with `` ([#<n>](https://github.com/MetrolistGroup/Metrolist/pull/<n>), pending upstream) ``
after the slug while an upstream PR is open. The one line is the summary; the commit message carries the
full detail: what changed, why it lives here, what it touches.

## Rebasing onto a new base

```bash
git fetch upstream --tags
git diff <current-base> <new-tag> -- AGENTS.md           # see below before going on
git tag fork-pre-<new-tag> fork                       # rollback point
git rebase -i --onto <new-tag> <current-base> fork    # drop patches upstream merged
git range-diff <current-base>..fork-pre-<new-tag> <new-tag>..fork
git push --force-with-lease origin fork
```

When the `AGENTS.md` diff is not empty, show the user each new or changed upstream rule and ask
whether `fork`'s `AGENTS.md` adopts it, adapts it or drops it — before rebasing, never by resolving
the conflict alone. Record the answer in the `fork-agents` entry.

Then update the base tag and link in the `README.md` note, and the status of each line. `rerere` is enabled locally, so
repeated conflict resolutions are replayed.

Never push upstream's `v*.*.*` tags to `origin`: they trigger `release.yml` on the fork. Pushing
`origin/main` triggers `ci.yml` and `nightly.yml` there; pushing `fork` triggers neither.

## Patch notes

Only for a patch that needs more than its commit message across rebases: known conflicts and how to
resolve them, or decisions about upstream changes.

### fork-agents

- **Rebase notes:** conflicts whenever upstream edits `AGENTS.md`. Before rebasing, show the user each new or changed upstream rule and ask whether `fork`'s `AGENTS.md` adopts, adapts or drops it (see the rebase procedure), then record the answer below.
- **Decisions:**
  - `v14.1.0`: `## Tests`, its pointer in "Verify and report" and the PR-scoping test line were already covered; the two `AI usage:` PR-body rules were adopted as written, appended to "Commits".

### fork-docs

- **Rebase notes:** conflicts whenever upstream edits the removed README sections or `docs/install/`. Keep this fork's version: no upstream download, store, package-manager, sponsor or community links, no political messaging; carry over upstream's other changes (features list, platform requirements, install steps), and point new download channels to [Get the package](docs/install/README.md#get-the-package) instead.
- **Decisions:** v14.1.0: `docs/changelog.md`, `docs/distribution.md` (apart from `fork-no-politics`'s Omarchy sentence), `docs/releasing.md`, `packaging/`, `SECURITY.md` and the fastlane metadata stay as upstream wrote them: they are history and maintainer docs, and security reports go upstream.

### fork-no-politics

- **Rebase notes:** conflicts when upstream edits the About screen footer, `runDesktopApp`'s startup checks, `DesktopPlatformSupport.kt`, the neighbouring base strings, or the Omarchy sentences in `docs/install/linux.md` and `docs/distribution.md`. Keep them removed; remove any new political message upstream adds there in the same patch. The locale catalogs keep the four removed keys for good (Weblate never commits to `fork`, and editing them is forbidden), so the build still generates their accessors and a reintroduced reference compiles: after each rebase, `git grep -nE 'stands_with_palestine|desktop_omarchy_unsupported|desktop_platform_unsupported|isOmarchy|stopomarchy' -- ':!shared/src/commonMain/composeResources/values-*' ':!FORK.md'` must print nothing.

### fork-no-upstream-services

- **Rebase notes:** the gates are `UPDATER_ENABLED = false` in `androidApp/build.gradle.kts` (checked in `AppUpdateManager.checkAtStartup`/`check`, `SettingsScreen`, `MetrolistApp`, `CrashActivity` and `App.kt`), the `tools:node="remove"` entries in `androidApp/src/release/AndroidManifest.xml` (install permissions, update receivers, Shizuku provider), `DesktopUpdateManager.UPDATES_ENABLED` (guards in `checkForRecovery`, `check`, `cachedReleases`, plus `SettingsOverlay` and `DesktopCrashRecovery`) and `isCrashReportingAvailable()` returning `false` in `shared/.../utils/CrashReporting.kt`. Upstream edits to these lines or to `CrashReporting.kt`'s signature conflict: take upstream's change and keep the gate. New upstream update or Sentry entry points do not conflict and run ungated, so after each rebase review every hit of `git grep -nE 'api\.github\.com|Sentry\.init|SentryAndroid\.init|isCrashReportingAvailable\(' -- androidApp desktopApp shared ':!shared/src/iosMain'`: today it prints the two updaters' URL constants (unreachable behind their gates), the two `Sentry*.init` calls behind `isCrashReportingAvailable()`, the gate's own callers and `LATEST_RELEASE_URL` (used only by iOS). Gate any new update check, release-API call or Sentry init the same way, and hide any new updater UI on Android and desktop.

### fork-android-app-id

- **Rebase notes:** besides `applicationId` in `androidApp/build.gradle.kts`, the patch makes the static shortcuts in `androidApp/src/main/res/xml-v25/shortcuts.xml` explicit: every `<shortcut>` intent needs `android:targetPackage="@string/shortcut_target_package"` and an `android:targetClass`, or it also opens upstream's app when both are installed. New upstream shortcuts arrive without them and do not conflict, so check that file after each rebase. The string comes from an `onVariants` `resValue` (with `buildFeatures.resValues = true`), and `GenerateAndroidStringsTask` skips it through `buildGeneratedStrings`; on a conflict in that task keep the exemption, and keep `shortcutTargetPackageString` above `VerifyComposeResourcesTask`, where `scripts/test_generate_android_strings.py` copies it from.

### fork-desktop-identity

- **Rebase notes:** the Linux identity lives in `DesktopAppIdentity` (`shared/src/desktopMain/.../utils/DesktopAppIdentity.kt`, fork-only), the `forkDesktopId`/`forkDirectoryName` extras in `desktopApp/build.gradle.kts`, and literals in `scripts/linux-appimage-apprun.sh`, `scripts/build_appimage.sh`, `scripts/desktop-native-image/package.py`, `scripts/desktop-native-image/java/NativeCrashLog.java`, the `flatpak/com.metrolist.desktop.fork.*` files, `Makefile`, the AUR recipe (`aur/metrolist.desktop` with `StartupWMClass=Metrolist-Fork`, and `aur/PKGBUILD`, which installs it as `Metrolist-Fork.desktop` and pins its sha256: recompute the pin with `sha256sum aur/metrolist.desktop` whenever the file changes, also in `aur/.SRCINFO`), and the test-profile directories in `scripts/desktop_smoke.py`, `scripts/desktop-native-image/run.py` and `scripts/metromem`. Conflicts come from upstream edits to the converted lines: each `File(XdgUtils.get…(), "${DesktopAppIdentity.DIRECTORY_NAME}/…")` call site and its import, the keyring attributes and `legacyNodes` in `PlatformSettings.desktop.kt`, `oldFile` in `HistoryRepository.kt`, `configureLinuxWindowIdentity` in `Main.kt`, the Discord, MPRIS, taskbar and WebView literals, the AppImage desktop entry and wrapper script in `packaging-launchers.gradle.kts`, and the Windows/macOS `-XX:ErrorFile` paths in `build.gradle.kts` (they must match `DesktopJvmErrorFile.kt`, or every start relaunches). Take upstream's line and re-apply the fork's name. Upstream edits to `flatpak/com.metrolist.desktop.*` arrive as rename conflicts: apply them to the `.fork` files and keep the fork's IDs, `StartupWMClass=Metrolist-Fork` and MPRIS name. The patch deleted test methods that pinned upstream's names in `.github/tests/test_desktop_launcher.py`, `scripts/test_build_appimage.py`, `scripts/test_linux_appimage_apprun.py`, `scripts/test_desktop_smoke.py` and `scripts/desktop-native-image/test_run.py`; drop them again if upstream changes them. New upstream paths do not conflict; they silently share upstream's data. After each rebase, `git grep -nE '"\.?metrolist(/[^"]*)?"|"Metrolist(/[^"]*|\.desktop|\.png|\.AppImage)"|/\.?metrolist(/|"|$)|org\.mpris\.MediaPlayer2\.metrolist\b|"com\.metrolist\.desktop(\.desktop)?"|Preferences\.user' -- desktopApp/src/jvmMain 'desktopApp/*.kts' shared/src/desktopMain shared/src/jvmSharedMain 'scripts/*.sh' scripts/desktop-native-image/package.py scripts/desktop-native-image/java flatpak Makefile` may print only Windows/macOS paths, the `metrolist` URI scheme, upstream's disabled updater and comments; convert any other hit, and keep `Preferences.user…` and `~/.metrolist` out of the legacy imports. The scripts and the AUR recipe need their own pattern, because their package-internal names (`/opt/metrolist`, `com/metrolist/` class paths) are fine: `git grep -nE '(config|state|cache|data)\}?/metrolist([/"]|$)|StartupWMClass=Metrolist$|applications/Metrolist\.desktop' -- 'scripts/*.py' scripts/metromem aur` must print nothing.
- **Decisions:** `v14.1.0`: the visible name stays "Metrolist"; the `metrolist://` and `metrolist-auth://` schemes and cast port 57643 stay shared. Gradle `packageName = "Metrolist"` stays: it only names files inside the AppImage and Flatpak. The AUR recipe installs the fork's entry as `Metrolist-Fork.desktop` but keeps upstream's package name `metrolist-git` (and `provides`/`conflicts=metrolist`), so it replaces rather than sits beside upstream's AUR package. The recipe is meant for `make aur-install` from a checkout of this branch; its non-local source still clones upstream's `main`, which would package upstream's build under the fork's entry. Nix, DEB/RPM targets and `.github` workflows still use upstream's names, so they do not install next to upstream's packages.

### fork-no-discord

- **Rebase notes:** the gate is `DISCORD_INTEGRATION_AVAILABLE = false` in `shared/.../discord/DiscordAvailability.kt` (fork-only). It is checked in `DiscordRpcManager.init(httpClient)`, which every Android and desktop entry point calls, and in `buildIntegrationsRegistry` (`SharedIntegrationsScreen.kt`), which leaves the Discord page out of the Integrations root group and out of settings search. The patch also drops the `metrolist-auth://discord/callback` intent filter from `androidApp/src/main/AndroidManifest.xml`, and `x-scheme-handler/metrolist-auth` from the Linux desktop entries in `desktopApp/packaging-launchers.gradle.kts`, `flatpak/com.metrolist.desktop.fork.desktop`, `aur/metrolist.desktop` (re-pin its sha256 in `aur/PKGBUILD` and `aur/.SRCINFO`) and `scripts/desktop-native-image/package.py`, and replaces "Discord Rich Presence and scrobbling" with "Scrobbling" in `README.md`'s feature list. Upstream edits to those lines conflict: take upstream's change and keep the gate or the removal. A new upstream call to the internal `init(httpClient, dispatcher)` overload, or a new Discord entry point outside the Integrations registry, does not conflict and runs ungated, so after each rebase `git grep -nE 'DiscordRpcManager\.init\(|SettingsPageId\.DISCORD|metrolist-auth' -- androidApp/src/main desktopApp/src/jvmMain shared/src/commonMain 'desktopApp/*.kts' flatpak aur 'scripts/desktop-native-image/package.py'` should print only the one-argument `init` calls, the Integrations registry and the Android `Screen.Discord` route (which nothing navigates to), the Discord package's own redirect constants, the login code (`DiscordLoginFlow`, `DesktopDiscordLogin`, `DesktopDiscordRegistration`, reached only from the hidden page), iOS's `MobileApp` page list and the macOS URL types in `desktopApp/build.gradle.kts` and `package.py`.
- **Decisions:** `v14.1.0`: switch off, do not delete, so upstream's Discord changes keep applying cleanly. Settings, stored tokens and the Discord code stay; the onboarding account summary still shows a Discord account carried over in a restored upstream backup, and a restored `enableDiscordIntegration = true` keeps the players' presence bookkeeping running against the never-started manager (no network) with no switch left to turn it off. This supersedes `fork-desktop-identity`'s decision that `metrolist-auth://` stays shared: with Discord off, this fork no longer claims it.

### fork-no-recaps

- **Rebase notes:** the gate is `RECAPS_AVAILABLE = false` in `shared/.../ui/wrapped/RecapAvailability.kt` (fork-only), checked in `WrappedHomeCard` (its early return), in `StatisticsScreen`'s app-bar Wrapped button, and twice in `HomeShelfBuilder`: the `recap_playlists` shelf and `recapItemIds`, which keeps the `FEmusic_listening_review` section's items out of Speed Dial. Upstream edits to those lines conflict: take upstream's change and keep the gate. A new Wrapped entry point does not conflict and shows, so after each rebase `git grep -nE 'WrappedHomeCard\(|onOpenWrapped|WrappedScreen\(|recap_playlists' -- androidApp/src/main/kotlin desktopApp/src/jvmMain shared/src/commonMain/kotlin` should print only the `WrappedHomeCard` and `WrappedScreen` definitions, the card's call sites, the Statistics hosts and their `WrappedScreen` destinations including Android's `AndroidWrappedScreen` and `Screen.Wrapped` route (reachable only through the gated button and card), the gated shelf and iOS's `MobileApp`/`MobileStatisticsScreen`; gate any other hit.
- **Decisions:** `v14.1.0`: switch off, do not delete. Wrapped's code, font and dismissed-card setting stay.

### fork-integrations-off

- **Rebase notes:** two defaults in `shared/.../settings/Settings.kt`: `lastFmEnabled` and `listenTogetherEnabled` are `false`. Upstream edits to those lines conflict: take upstream's change and keep `false`. A new integration does not conflict, so after each rebase check that every master switch on the Integrations screen (`buildIntegrationsRegistry` in `SharedIntegrationsScreen.kt`) still defaults off: `git grep -nE 'var (enableDiscordIntegration|lastFmEnabled|listenBrainzEnabled|listenTogetherEnabled|deviceConnectEnabled|carLightsEnabled) by' -- shared/src/commonMain/kotlin/com/metrolist/shared/settings/Settings.kt` must show `false` for each, and a new page there needs the same. `ListenTogetherManagerLifecycleTest.setUp` turns `listenTogetherEnabled` on, because its tests cover the enabled feature; a new Listen Together test class needs the same.
- **Decisions:** `v14.1.0`: only the master switches change. Their sub-options (now playing, friends' activity, auto-connect and so on) keep upstream's defaults because they act only once their integration is on. Last.fm sign-in is available only after its switch is turned on. A stored value is kept, but upstream's backup holds these switches only if the upstream user changed them, so a restored upstream backup usually brings the Last.fm session back with scrobbling off and Listen Together off. With Listen Together off, `metrolist://` invite links are dropped without a message (upstream's disabled behaviour) and settings search does not list its page; on Android, `https://metrolist.cc` invites go to upstream's app, never this one.

### fork-no-unchosen-music

- **Rebase notes:** the patch only switches upstream's radio code off; nothing is deleted. `autoLoadMore` defaults to `false` and the new `showRadioActions` (`false`, key `ShowRadioActionsKey` in `PreferenceKeys.kt`) sits next to it in `Settings.kt`, `PlaybackSettingsRegistration.kt`, `SettingsOrdering.kt` and the base `strings.xml`; the legacy `similarContent` migrations in `LegacySettingsMigration.kt` and `Settings.portableSettingsFromLegacy` fall back to `false` too. The `autoLoadMore` gates are `shouldBootstrapQueueRecommendations` (Android; an open-ended queue gets recommendations only if it is an explicit radio), `PlayerConnection.startsRadio` and `DesktopPlaybackController.startsLoneRadio` (a lone song plays alone), the Android Speed Dial song tap in `HomeScreen.kt`, the voice `PlaySearch` branch in `MetrolistApp.kt` and the artist branch of `AutomotiveMediaLibrary.resolveVoiceSearch` (Android Auto and media-session voice play the artist's own songs). `androidAutoSongPlaybackMode` defaults to `SINGLE_SONG` in `Settings.kt`. Upstream edits to these lines conflict: take upstream's change and keep the gate. After each rebase, `git grep -n showRadioActions -- androidApp desktopApp shared ':!shared/src/iosMain'` must still hit `AndroidQueueCoordinator.selectQueueChip`, `automotiveSongPlaybackMode` in `AutomotiveQueuePolicy.kt` (used by `MusicService` and `AndroidAutoScreen`), the media-session button list and `ACTION_TOGGLE_START_RADIO` in `MusicService.kt`, `DesktopMenuBar.kt`, `SpeedDialGrid.kt`, `songPrimaryActions` in `SongMenuActions.kt`, the chips in `QueueScreen.kt`, the desktop Suggested tracks list in `QueueSideSheet.kt`, `ArtistActionRow` in `ArtistScreen.kt` and the top-result Mix button in `SearchContent.kt`. New upstream entry points do not conflict and run ungated, so review every new hit of `git grep -nE 'startRadio\(|playMix\(|playSongRadio\(|startArtistRadio\(|bootstrapRecommendations\(|appendRadioRecommendations\(|freshRadioRecommendations\(|startRadioQueue\(|continueRadioQueue\(|addToQueue\(.*(RECOMMENDED|AUTO_MIX)|AutomotiveSongPlaybackMode\.RADIO' -- androidApp/src/main desktopApp/src/jvmMain shared/src/commonMain` in `git diff <old-base> <new-tag>`: a new button or menu item that starts a radio or mix hides behind `showRadioActions` (song menus get it free through `songPrimaryActions`), and a new path that appends songs or starts a radio without an explicit user action checks `autoLoadMore`.
- **Decisions:** `v14.1.0`: Home shelves (Quick picks and the rest), `HidePlaylistRecommendations`, `ClassicRecommendations`, `speedDialSurprisePinned`, playback-tracking pings, Listen Together, Discord and the Device Connect `finite`/`explicitRadioQueue` fields are left alone; a radio another device starts explicitly still runs here. Android's Suggested tracks section stays visible: its rows are songs already in the queue, and hiding them would leave them playing unseen. Desktop's lists songs that are not queued, so it hides with the radio actions. Android Auto search plays only the selected song by default (`SINGLE_SONG`); choosing the full result queue is the user's explicit choice, and a stored Radio plays the selected song only while **Radio and mixes** is off.

### Entry template

```markdown
### <slug>

- **Rebase notes:** <known conflicts and how to resolve them>
- **Decisions:** <base tag>: <what was decided about an upstream change, and why>
```
