> [!NOTE]
> **Personal fork.** This `fork` branch of fpeter8/Metrolist is [MetrolistGroup/Metrolist](https://github.com/MetrolistGroup/Metrolist) [`v14.1.0`](https://github.com/MetrolistGroup/Metrolist/releases/tag/v14.1.0) plus the commits below, one line each in stack order. Each commit's message has the full detail; [`FORK.md`](FORK.md) explains the branch model.
>
> - `fork-ledger`: add `FORK.md` and this list, documenting the branch model and the rebase procedure.
> - `fork-agents`: rewrite `AGENTS.md` for committing to this branch directly instead of preparing upstream PRs.
> - `fork-docs`: drop upstream's download and install channels, support, credits, translation and contributor sections (one line points to upstream instead) and political messaging from the docs, and document building, installing and updating from this branch instead.
> - `fork-no-politics`: remove the About screen's "stands with Palestine" line and the desktop app's refusal to start on Omarchy.
> - `fork-flatpak-branch`: build the local Flatpak from the `fork` branch instead of the upstream mirror `main`.
> - `fork-no-upstream-services`: turn off the in-app updater and upstream's Sentry crash reporting on Android and desktop.
> - `fork-android-app-id`: use the Android app ID `com.metrolist.music.fork` so this build installs next to upstream's app.
> - `fork-desktop-identity`: give the Linux desktop build its own data directories (`metrolist-fork`), desktop entry and window class (`Metrolist-Fork`), keyring entry, MPRIS name and Flatpak ID (`com.metrolist.desktop.fork`), and stop importing upstream's legacy data, so it installs and runs next to upstream's.
> - `fork-no-discord`: switch off the Discord integration: hide its settings page and never start it, and drop the Discord sign-in callback handler on Android and Linux.
> - `fork-no-recaps`: switch off recaps: hide Metrolist Wrapped's Statistics button and Home card, and YouTube's recap shelf on Home.
> - `fork-integrations-off`: turn the Last.fm scrobbling and Listen Together switches off by default, so every integration starts off.
> - `fork-no-unchosen-music`: turn **Add similar songs automatically** off by default so nothing is added to a queue unasked (no autoplay, no radio after a lone song, voice plays the top match or an artist's own songs), play only the selected Android Auto search result by default, and hide every Start radio, artist Radio/Mix, Surprise, queue mix chip and desktop Suggested tracks action behind a new **Radio and mixes** setting, also off by default.

<div style="display: flex; gap: 1rem;">
  <img src="fastlane/metadata/android/en-US/images/icon.png" alt="Metrolist app icon" width="200" height="200" />
  <div>
      <h1>Metrolist</h1>
      <h3>A Material Design YouTube Music client for Android, iOS and desktop</h3>
      <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-blue?style=for-the-badge&labelColor=0d1117" alt="License: GPL-3.0" /></a>
  </div>
</div>

<br>

> [!WARNING]
> <details>
>   <summary>The use of Metrolist to access YouTube Music may violate YouTube's Terms of Service.</summary>
>   <p>You use Metrolist at your own risk. You are solely responsible for any consequences. Metrolist's contributors are not liable for damages, claims or actions against your account. We have received no reports of bans or restrictions for using Metrolist, but that does not guarantee your account's safety.</p>
> </details>
>
> YouTube Music is region-restricted. If the service is unavailable in your region, you need a [VPN or proxy in a supported region](https://one.one.one.one/) to use the app. [Changing your DNS](https://developers.cloudflare.com/1.1.1.1/setup/) can bypass some blocks.

<!---

DO NOT REMOVE THIS SECTION, I WANT TO ADD IT LATER!!!
---
<div align="center">

<h1><a id="screenshots"></a>Screenshots</h1>

<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_1.png" alt="Home screen" width="30%" />
<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_2.png" alt="Artist screen" width="30%" />
<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_3.png" alt="Recognize music screen" width="30%" />
<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_4.png" alt="Listen together screen" width="30%" />
<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_5.png" alt="Player screen" width="30%" />
<img src="fastlane/metadata/android/en-US/images/screenshots/screenshot_6.png" alt="Player lyrics screen" width="30%" />

</div>
-->

<div align="center">
<h1>Features</h1>
</div>

- YouTube Music playback with or without signing in
- Android 7+, iOS 15+, Windows 10+, macOS 15+ and Linux support
- Material 3 Expressive design
- Scrobbling through Last.fm and ListenBrainz
- No ads
- Listen Together for shared playback online
- Casting to Google Cast, F-Cast and SONOS devices, and over DLNA (Android and desktop)
- Backup and playlist imports from 30+ clients and 6 services
- Music recognition through Shazam
- Lyrics with translation and romanization
- Translations in over 15 languages
- Video playback (Android and desktop)
- Content filters for AI-generated content, explicit-only playback and SFW-only playback
- Canvas from Apple Music, Spotify and YouTube Music
- Player, thumbnail, miniplayer and background styles
- Custom fonts and app icons

<div align="center">

<h1><a id="build"></a>Build</h1>

<p>This fork publishes no packages. <a href="docs/development.md#build-and-run">Build it from source</a>; the <a href="docs/install/README.md">platform guides</a> cover installing the result, and the <a href="docs/README.md">developer docs</a> cover the rest.</p>

</div>

<br>

Support, credits, translations and contributors: see [upstream Metrolist](https://github.com/MetrolistGroup/Metrolist).

<br>

> [!WARNING]
> <h2>Legal disclaimer</h2>
> <p>This project is not affiliated with, funded, authorized or endorsed by YouTube, Google LLC, MetroList MLS, or their affiliates and subsidiaries.</p>
>
> <p>All trademarks, service marks, and intellectual property rights referenced in this project belong to their respective owners.</p>

<br/>

<div align="center">

**Developed by [the Metrolist development team](https://github.com/MetrolistGroup)**

</div>
