# Agent guide

Metrolist is a YouTube Music client for Android, desktop and iOS.

## Git on this fork

This is the `fork` branch of `fpeter8/Metrolist`: a private patch stack on an upstream release tag, never proposed upstream. `FORK.md` is its ledger and rebase procedure. Upstream work happens on branches from `upstream/main` under upstream's own `AGENTS.md`.

- `fork` is the trunk: commit to it directly, with no PRs or review branches. Every commit builds.
- One patch, one commit. Amend a patch with `fixup!` commits and `git rebase -i --autosquash`; rewriting `fork` history is normal.
- Push `fork` only with `--force-with-lease`. Never push to `origin/main`, and never push upstream's `v*.*.*` tags.
- Commit or push only when the user asks in that message. Otherwise report the working tree and offer the commit.
- Check `git status` first. Preserve existing work; never stage, revert or format unrelated files.
- Agree on separate changes for independent goals before implementing them. Ask about unclear behavior; do not invent requirements.
- Do **not** change `appVersion`.
- Run the relevant [checks](docs/checks.md) before committing.
- Match existing code style; comment only non-obvious logic.
- Do **not** use hardcoded English (`"en"`) or country (`"US"`) defaults. Always derive locale from system locale, user settings, or resource directories. Never silently fall back to English.

## Code quality constraints

- **No hardcoded strings.** Never hardcode user-facing strings or UI text in Kotlin code. Always extract strings into `shared/src/commonMain/composeResources/values/strings.xml` and access them via `stringResource(Res.string.<key>)` or `pluralStringResource(Res.plurals.<key>, ...)`. Translators localize these strings through Weblate.
- **No hardcoded fallback values.** Never use hardcoded language codes (e.g. `"en"`, `"de"`, `"it"`, `"es"`) as fallbacks or defaults. Derive locale-specific values from resource directories, system locale, or user settings at runtime.
- **No placeholders or workarounds.** Do not introduce placeholder values, hardcoded fallback strings, or workaround hacks. If a value depends on configuration, resolve it properly from settings or resources.
- **No hardcoded lists of supported languages.** Never hardcode `listOf("en", "de", "es", "it")` or similar. Derive bundled languages dynamically from the `composeResources/values*/` directory structure.
- **No inline fully qualified class names.** Always use proper `import` statements. Never write `com.metrolist.shared.viewmodels.UserPlaylist` inline; import it and use `UserPlaylist`.
- **No foreign strings in resource files.** Each `values-XX/strings.xml` must contain only text in language XX. The base `values/strings.xml` must contain only English. Never mix languages across resource files (e.g. no Italian in `values/strings.xml`, no English in `values-it/strings.xml`).
- **Desktop homepage sections:** Do not show library or locally-sourced sections on the desktop home page. Personalized API recommendation sections and Speed Dial are allowed, but filter out all `FEmusic_library*` browse IDs and library/local-only sections.
- **Content language must respect user settings.** When `contentLanguage` or `contentCountry` is set to `SYSTEM`, use the JVM system locale. When set to a specific code, use that code. Never silently fall back to English.
- **Shared strings:** Android and desktop string resources live only in `shared/src/commonMain/composeResources/values*/strings.xml`. Desktop uses `com.metrolist.shared.generated.resources.Res`; Android gets a generated subset containing only the keys it references (see `docs/strings.md`).

## Modules

| Module | Work here for |
| --- | --- |
| `androidApp` | Android UI, lifecycle and playback integration. |
| `desktopApp` | Desktop UI and application integration. Kotlin is in `src/jvmMain/kotlin/`; resources belong in `src/desktopMain/resources/`. |
| `iosApp` | Swift/Xcode host. Shared iOS Kotlin is in `shared/src/iosMain/`. |
| `shared` | Reusable logic and UI in `commonMain`, JVM HTTP/SABR in `jvmSharedMain`, desktop FFmpeg in `desktopMain`. |
| `listenTogetherProto` | JVM protobuf generation. Models and codecs live in `shared`. |
| `metroproto` | Upstream protobuf schema submodule. Do not modify it here. |
| `opusDecoder` | Vendored Media3/libopus JNI decoder. `buildOpusJni` is cacheable and builds ARM ABIs only. |

InnerTubeX is an external dependency maintained in a separate repository.

Use [development.md](docs/development.md) for setup and the code map. Before build, packaging, CI, strings or protocol changes, read the relevant [reference](docs/README.md). Update it when behavior changes.

## Implementation rules

- DEFAULT (Standard) player seek bars must use the stock Material 3 `Slider`; never replace or restyle its thumb or track or change its dimensions. Passing the player palette through `colors` is the only allowed customization.
- Read the connected code and its callers first. Reuse existing components and patterns. Fix shared causes in shared code.
- Match existing style and use imports instead of inline fully qualified class names. Comment only non-obvious reasons.
- Do not add placeholder values, hardcoded fallback strings or workaround hacks. Resolve configuration from settings or resources and preserve validation and error handling.
- Define preference keys in `PreferenceKeys.kt`; access them through `Settings.shared.<name>`.
- On Android, use `stringResource()`, `colorResource()` and `painterResource()`, not `LocalContext.current` for lookups. Use `LocalResources.current` for direct access. Add `ExperimentalMaterial3Api` or `ExperimentalMaterial3ExpressiveApi` opt-ins when required.
- Desktop Home must exclude library/local-only sections and `FEmusic_library*` browse IDs. Personalized API recommendations and Speed Dial are allowed.
- Keep Listen Together's upstream schema, JVM generation, shared models and both codecs synchronized, including `PortableMessageCodec`. Follow [listen-together.md](docs/listen-together.md#protocol). Do not replace shared models with generated JVM types.

## Strings and locale

- Never hardcode user-facing Kotlin text. Add English to `shared/src/commonMain/composeResources/values/strings.xml` and use `stringResource(Res.string.<key>)` or `pluralStringResource(Res.plurals.<key>, ...)`.
- Desktop uses `com.metrolist.shared.generated.resources.Res`; Android generates its referenced subset. Do not create platform-local catalogs.
- Add English only to `values/strings.xml`, including KMP-only keys. The shared XML catalogs are the single source of truth; translators maintain `values-*/strings.xml` only through Weblate as described in [strings.md](docs/strings.md). Missing UI translations fall back to the base English resources at runtime. Do not add translation side tables or copy English into locale catalogs. Never add, remove or rename keys in `values-*/strings.xml`, even to delete a key you removed from the base catalog; Weblate syncs locale catalogs and manual edits break its merges.
- Derive locale defaults and fallbacks from system locale, settings or resources. Never silently fall back to English or hardcode language or country defaults. Derive bundled languages from `composeResources/values*/`, never a hardcoded list.
- When `contentLanguage` or `contentCountry` is `SYSTEM`, use the JVM system locale. Otherwise use the selected code.

## Tests

Tests cost CI time and agent context, so the suite is kept small on purpose. A test belongs here only when a silent regression would lose user data or break an external contract that types and review cannot catch:

- Parsers and decoders checked against recorded or reduced fixtures: InnerTube responses, lyrics formats, XML and media containers.
- Database migrations, backup, restore and import.
- Credential and secret storage, crypto, and the Listen Together, Device Connect and cast codecs and protocols.
- The reflection-free server suites in `shared/build.gradle.kts` and the opt-in live and LAN probes.

Do not add a test by default. A bug fix or feature needs no test unless it falls in that list, and the test must fail on a realistic future break of user-visible behavior. Never write tests that:

- Cover view models, UI state, navigation, menus, motion, layout, timing, haptics or polling.
- Mirror the implementation: asserting call order on fakes or mocks, computing the expected value with production code, faking the unit under test, or failing on any refactor that keeps behavior.
- Pin constants, defaults, enum mappings, data classes, string resources or source text.
- Add a new file or regression suite for one fix. Extend the existing test beside the code instead.
- Exist to raise coverage or prove that a change works. Verify on CI and report unverified behavior instead.

If a change breaks an existing test that falls outside the list, delete that test. Do not repair it.

## Verify and report

- Follow [Tests](#tests). Do not add or maintain coded UI tests.
- Build affected code and run relevant [checks](docs/checks.md) before committing. Fix failures you introduce; report unrelated blockers without expanding scope.
- Only the Linux desktop and Android builds matter on this fork: run their checks and skip building, testing and reviewing Windows, macOS and iOS. Leave those platforms' code and docs in place, but when removing a platform-specific part makes the task at hand simpler, remove it instead of adapting it.
- Format changed Kotlin with `ktlint --format`. Documentation-only edits need link checks and `git diff --check`, not an app rebuild.
- Live YouTube tests are opt-in and never run in CI. Ask for device or emulator testing when backend checks are insufficient.
- Review the final diff for unrelated changes, debug code and secrets. Report actual changes, commands, results and unverified behavior. Never invent verification.

## Commits

- Use Conventional Commits, such as `fix(player): preserve queue position`; private patches use the `fork` scope.
- End every commit with a `Fork-Patch: <slug>` trailer, plus `Upstream-PR: MetrolistGroup/Metrolist#<n>` when one exists.
- Every commit adds or updates its one-line summary in the note at the top of `README.md`, as `FORK.md` describes. The commit message carries the full detail: what changed, why it lives on this branch, what it touches.
- Keep commit messages factual and accurate to the change. Never invent work performed or test results.
- Every PR body must contain a visible `AI usage:` line naming all AI models used to author or modify its code or documentation, including follow-up edits. Include model versions when known; tool names such as Codex or Cursor alone are insufficient. Do not guess model identities. If no AI authored any changes, write `AI usage: No AI was used.`
- Do not approve or merge a PR with a missing or incomplete AI disclosure; ask the author to add it to the PR body. The PR disclosure workflow comments on missing declarations; reviewers must still check that the declared models are specific and accurate.
