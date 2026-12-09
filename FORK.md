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

### Entry template

```markdown
### <slug>

- **Rebase notes:** <known conflicts and how to resolve them>
- **Decisions:** <base tag>: <what was decided about an upstream change, and why>
```
