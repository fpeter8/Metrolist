/**
 * Metrolist Project (C) 2026
 * Licensed under GPL-3.0 | See git history for contributors
 */

package com.metrolist.shared.utils

/** This fork's desktop identity, distinct from upstream's so both builds install and run side by side with separate data. */
object DesktopAppIdentity {
    /** Directory name under the XDG data, config, cache and state homes; also names the single-instance lock. */
    const val DIRECTORY_NAME = "metrolist-fork"

    /** Portable-mode directory beside the launcher. */
    const val PORTABLE_DIRECTORY_NAME = ".$DIRECTORY_NAME"

    /** Desktop entry basename, AWT app id and X11 window class, matching the packaged `StartupWMClass`. */
    const val DESKTOP_ID = "Metrolist-Fork"

    /** Reverse-DNS id: the Flatpak app id, the keyring service and the Discord callback entry's prefix. */
    const val APP_ID = "com.metrolist.desktop.fork"

    const val KEYRING_SCHEMA = "metrolist-fork-settings"

    // D-Bus name elements avoid '-'.
    const val MPRIS_BUS_NAME = "org.mpris.MediaPlayer2.metrolist_fork"
}
