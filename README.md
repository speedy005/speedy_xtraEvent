![speedy_xtraEvent • Enigma2 • Smart Artwork](docs/media/cinema.svg)

**English** · [Deutsch](README.de.md)

[![9.3](docs/media/version.svg)](RELEASE-NOTES.md) [![Downloads](docs/media/download.svg)](#downloads) [![Enigma2](docs/media/platform.svg)](#compatibility) [![Non-commercial · Rights](docs/media/license.svg)](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)

# speedy_xtraEvent 9.3

Find posters, banners, backdrops, logos and cast photos for your Enigma2 programme guide. Pick the right image from the sofa and protect your favourites.

[Installation](#installation) · [Smart Artwork](#smart-artwork) · [Skins](#skins) · [Downloads](#downloads) · [FAQ](#faq) · [Support](#support)

## Installation

> **Non-commercial project** · The maintainer confirms that kitte888 and mnasr granted permission to continue development and publish the plugin. Third-party content remains subject to its own terms. [Credits and rights](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt) · The command requires a published `v9.3` release.

### One command in PuTTY

Use an interactive root SSH session. Back up your settings and wait for recordings and downloads to finish. Copy the entire line from the trusted **9.3** README once the release is available.

```sh
python3 -IB -c 'import urllib.request as u,ssl,hashlib,tempfile,pathlib,subprocess,sys;R=u.HTTPRedirectHandler;r=R.redirect_request;R.redirect_request=lambda s,q,f,c,m,h,x:r(s,q,f,c,m,h,x) if x.startswith("https://") else None;b=u.urlopen("https://github.com/speedy005/speedy_xtraEvent/releases/download/v9.3/installer.sh",context=ssl.create_default_context(),timeout=30).read(131073);hashlib.sha256(b).hexdigest()=="22a44004fd13547833b82d678b46b3320606223a429ea5ec4fc72eca06123c00" or sys.exit("STOP: SHA-256");d=tempfile.TemporaryDirectory(dir="/tmp");p=pathlib.Path(d.name)/"installer.sh";p.write_bytes(b);sys.exit(subprocess.call(["/bin/sh",str(p),"auto"]))'
```

**Confirm with `YES` or `JA`** when you are ready for a GUI restart. Any other answer cancels. The command checks the installer against an embedded SHA-256 digest before running it. The installer checks the package against its own pinned digest. Both downloads use HTTPS.

| Receiver | Action |
|---|---|
| New installation | FULL |
| 8.4 through 9.2 | Cumulative Delta |
| 9.3 | Verify only |
| Unknown or modified files | Stop and review the message |

After the restart, open **Plugins → speedy_xtraEvent**, choose a writable storage folder and select bouquets. Enable the providers you use and enter your own keys where required.

## Smart Artwork

Open **MENU → Artwork centre**. Browse the first 100 EPG entries on the current channel.

| Remote | Action |
|---|---|
| ↑ ↓ / ← → | Programme / artwork type |
| OK | Preview the next candidate |
| 🟢 Green | Save the preview |
| 🟡 Yellow | Protect or unlock the current image ★ |
| 🔵 Blue | Correct a title, year or provider ID |
| MENU | Repair missing images, review storage and manage profiles |

| Feature | What it does |
|---|---|
| International search | Uses original titles, dates and IDs where available. German artwork takes priority over English. |
| Local names | Keeps the EPG spelling, umlauts and part numbers. Looks up older filenames without renaming them. |
| Size | Optional 920 × 220 banners and 275 × 385 posters with preserved proportions. |
| Main menu | Optional shortcut. Plugin browser access stays available. |

Each manual search uses its own preview folder. Deleting artwork with Yellow or keys 1–3 on the download screen requires confirmation. Protected images are retained.

**Example** — `Tatort (2026)` becomes `Tatort 2026.jpg`. `Spiderman I`, `Spiderman 1` and `Der Hannes Teil 1` retain their part numbers.

## Skins

**Fonts and colours → OK** opens the designer. Select Global or the active skin. Use ↑ ↓ to choose a row, ← → to change it. Preview 17 groups including the clock, film title, statistics and four remote keys. Choose a colour, relative size, available font and weight. Yellow resets the selected scope, green saves and red discards. Reopen the screen to apply changes.

| Skin | Palette |
|---|---|
| Original 1 | 🔵 Atlas |
| Original 2 | 🟣 Studio |
| Neon Future | 🩵 Cyan |
| Cinema Premium | 🟠 Amber |
| Fjord | 🔵 #8EDFFF |
| Jade | 🟢 #82F6C1 |
| Ruby | 🔴 #FFABC5 |
| Solar | 🟡 #FFCF54 |
| Iris | 🟣 #DFAAFF |
| Graphite | ⚪ #F4F6FA |

**Archive image · 9.0** — Download screen from an earlier version.

[![Download • 9.0](docs/media/download-9.0.jpg)](docs/media/download-9.0.jpg)

<details>
<summary>Four historical layout previews with sample data (8.4)</summary>

[Atlas](docs/skins/atlas.png) · [Studio](docs/skins/studio.png) · [Neon](docs/skins/neon.png) · [Cinema](docs/skins/cinema.png)

</details>

## Compatibility

| Requirement | Details |
|---|---|
| Enigma2 | Python 3.9+, standard module paths and interactive root shell |
| Online setup | TLS, current CA certificates, correct receiver time and writable /tmp |
| Dependencies | Requests, Pillow and standard library modules. Automatic installation needs working opkg feeds. |
| GUI | SysV init 4/3 or an active systemd enigma2.service |
| Display | HD 1280 × 720, FHD 1920 × 1080, WQHD 2560 × 1440 |

The openATV layout and OpenPLi menu API were simulated. Test on your particular receiver before relying on image-specific behaviour.

English · Deutsch · Français · Español · Italiano · Português · Türkçe · Русский · Polski · Ελληνικά · العربية

## Downloads

[**FULL ZIP**](packages/speedy_xtraEvent-9.3-FULL.zip) · [**Delta ZIP**](packages/speedy_xtraEvent-9.3-Update.zip) · [Installer](packages/installer.sh) · [SHA-256](packages/SHA256SUMS.txt)

[Changelog](CHANGELOG.md) · [Release notes](RELEASE-NOTES.md)

### Offline installation and recovery

Copy [all seven files](packages) to the same folder and open it in your SSH shell. Check the installer against the trusted digest first.

```sh
echo "22a44004fd13547833b82d678b46b3320606223a429ea5ec4fc72eca06123c00  installer.sh" | sha256sum -c - && sha256sum -c SHA256SUMS.txt && sh installer.sh check
```

Only after a successful check, choose **one** action in that folder.

| Action | SSH |
|---|---|
| Fresh install | `sh installer.sh install` |
| Update 8.4–9.2 | `sh installer.sh update` |
| Undo the last change | `sh installer.sh rollback` |
| Recover an interrupted operation | `sh installer.sh recover` |

**From the receiver** — MENU → Update checks for new versions. Green confirms the update, yellow opens rollback. Restart the GUI afterwards.

## FAQ

**No artwork?** Check the mount, EPG entries, selected bouquets and provider credentials. Use the blue key to correct a mismatch.

**The download or checksum failed.** Stop. Check the release version, system time and trusted certificates. Keep TLS and hash verification enabled.

**Where are my skins?** Select a skin in the plugin settings. Fonts depend on the receiver. The designer limits sizes to fit the available space.

## Support

Use the [project page](https://github.com/speedy005/speedy_xtraEvent) to find the support options. Include receiver model, image version, plugin version and steps to reproduce. Remove passwords, API keys and private data from logs.

Thank you to the **Enigma2 community** for your testing, translations and feedback. Based on xtraEvent 7.1 by digiteng, kitte888 and mnasr.

© speedy005 · Further development, integration, testing and maintenance. Individual contributor notices remain in place. · [Rights and distribution notice](usr/lib/enigma2/python/Plugins/Extensions/speedy_xtraEvent/NOTICE.txt)
