# speedy_xtraEvent 8.0

Enigma2 artwork and programme information for live TV and recordings.

## Updating from 7.9

Use the exact release asset `speedy_xtraEvent-8.0-Update.zip`. If the plugin cannot open, transfer the extracted `usr/` tree to the receiver root, preserving paths. Back up the current installation first and restart the Enigma2 GUI afterwards. The update requires an existing 7.9 installation.

## Compatibility

This release fixes the layout callback used by openATV. It leaves the renderer classes and skin files intact. External skins must reference `speedy_xtraParental` with the underscore.

The release was tested with simulated Enigma2 services. Physical receiver validation is pending. See the included NOTICE.txt for attribution and distribution restrictions.
