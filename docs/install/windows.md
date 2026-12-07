# Install on Windows

## Requirements and download

Use Windows 10 or later on x64. Build the portable ZIP as described in [Get the package](README.md#get-the-package); no local build produces the installer. The local ZIP bundles its Java runtime. Upstream's x64 release package is instead a native executable that needs no Java, and its ARM64 package includes Java. Login requires Microsoft Edge WebView2 Runtime.

## Install and verify

1. Extract the complete portable ZIP to a writable directory. To keep settings, the library and caches in a `.metrolist` folder beside `Metrolist.exe`, create an empty `portable.txt` next to it now, before the first launch. See [portable mode](../desktop.md#portable-mode).
2. Launch Metrolist and check playback and login.
3. Restart and confirm that saved credentials return.

Keep the extracted runtime and helper files with the executable. A portable ZIP does not register an installed application or Start Menu entry.

## Update and uninstall

Back up first. The installer update in settings installs upstream's release, which drops this fork's patches; build a new ZIP instead. Portable installations replace their extracted directory after quitting. In portable mode, copy `portable.txt` and the `.metrolist` folder into the new directory before launching it; otherwise the new copy uses the user profile instead. See [desktop updates](../desktop.md#updates-and-restore).

Uninstall a registered copy through Windows Settings, Apps. For portable copies, delete the extracted directory and shortcuts. Profile data and music outside it can remain. Sign out first if removing saved credentials.

## Common problems

Confirm the source before allowing a blocked file. Do not disable Windows security globally. For failed login, check WebView2 Runtime and the bundled helper. Include the [desktop log](../desktop.md#logs-and-profiling) in a failure report.
