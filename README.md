# Audio Spectrum

![Version](https://img.shields.io/badge/version-2.0-blue)
![License](https://img.shields.io/badge/license-GPL--3.0-blue)
![Platform](https://img.shields.io/badge/platform-Cinnamon-green)

Audio Spectrum turns the sound playing on your computer into a live spectrum in the Cinnamon panel. Choose from **19 skins**, from retro LED meters to fine amber lines. CAVA analyzes the audio while you control how it looks.

![LED Tower](docs/images/led-tower.gif)

## What’s new in v2.0

See the left and right channels separately with **Stereo Split**, try two new skins and adjust sensitivity with **Ctrl + mouse wheel**. The animation timer now stops when the display settles during silence. [Full changelog](CHANGELOG.md)

**Pulse** · Thin amber lines expand above and below the center of the panel.

![Pulse](docs/images/pulse.gif)

**Wide Boys** · Broad LED columns rise from red through orange to warm white.

![Wide Boys](docs/images/wide-boys.gif)

## Installation

### Easy Install

Download the Easy Install archive from [Releases](https://github.com/CrazySwede87/audio-spectrum-cinnamon/releases). Extract it, close the applet settings and run the following command from the extracted installer directory as your desktop user.

```bash
bash "Install Audio Spectrum.sh"
```

For a new installation, open Cinnamon’s Applets settings and add **Audio Spectrum (GitHub)** to your panel. Easy Install can build a private copy of CAVA 1.0.0 with your permission. This may require installing build dependencies. On Mint 27 you can decline and use system CAVA.

### Upgrading from GitHub v1.3

Leave the existing applet on the panel. Easy Install backs up your settings and switches the active panel entry to the new GitHub ID. It keeps your panel position, skin, sensitivity and display settings. Your previous files remain available. The installer prints the backup location.

### Manual installation

For a fresh installation, copy the folder `audio-spectrum-github@CrazySwede87` into `~/.local/share/cinnamon/applets/` and add **Audio Spectrum (GitHub)** in Applets. Use Easy Install to migrate an existing v1.3 profile.

### Choosing CAVA

In settings, **Auto detect** prefers a compatible private copy and falls back to system CAVA. Choose **System CAVA** or **Private CAVA** to use a specific copy. The GitHub and Cinnamon Spices editions keep separate settings and can run side by side.

## Stereo Split

![LED Tower in Stereo Split with treble in the center and bass at the outer edges](docs/images/stereo-split.gif)

Open **Spectrum channel mode** to choose a layout.

- **Combined** (default) brings both channels together in one spectrum.
- **Stereo – Treble center** puts the bass at the outer edges and the treble in the middle.
- **Stereo – Bass center** puts the bass in the middle and the treble at the outer edges.

In stereo, each channel gets half the panel space. Below **60 bars**, the display temporarily switches to Combined. Your stereo layout returns automatically at 60 bars or more. Use **Stereo center separator** to toggle the dividing line.

I recommend **120 bars** for Stereo Split. My favorite is **Pulse** with Treble center and the separator turned off.

## Adjust the display

- **Sensitivity** controls how high the bars rise. Enable **Adjust sensitivity with Ctrl + mouse wheel**, place the pointer over the spectrum, hold Ctrl and scroll. A brief readout shows the new value.
- **Frequency balance** affects the display only. Choose **Original** for the familiar response, **Balanced EQ** for more midrange and treble or **Treble enhanced** for a stronger high end.
- **Appearance** controls include bar width, spacing, height and alignment. Panel colors adapt automatically. You can also select a light or dark panel manually.
- **Motion** settings control frame rate, fall speed and how long peak markers stay visible.
- **Show spectrum details on hover** lets you check the skin, sensitivity, bar count, FPS and software versions.

In panel edit mode, the preview turns translucent as you drag the applet so you can see Cinnamon’s green drop target.

![Audio Spectrum (GitHub) settings with CAVA source set to Auto detect](docs/images/settings.webp)

## More skins

**Cassette Deck**

![Cassette Deck](docs/images/cassette-deck.gif)

**Neon Line**

![Neon Line](docs/images/neon-line.gif)

**Amber Analyzer**

![Amber Analyzer](docs/images/amber-analyzer.gif)

**Pixel Plasma**

![Pixel Plasma](docs/images/pixel-plasma.gif)

## CAVA and troubleshooting

I recommend **CAVA 0.10.7 or later** when available from your distribution. Linux Mint 27 already offers 0.10.7. Mint 22.3’s CAVA 0.7.4 works in compatibility mode and can miss brief treble peaks.

If the bars barely move, check the volume in your player and adjust input sensitivity. Audio Spectrum remembers separate sensitivity values for older and newer CAVA versions.

If CAVA exits unexpectedly, the applet tries to restart it. After three failed attempts, right-click and choose **Restart CAVA**. If the display freezes, **Restart Audio Spectrum** reloads the applet and keeps your settings.

### Tested environments

| Linux Mint | Cinnamon | Session | CAVA |
| --- | --- | --- | --- |
| 22.3 (installed) | 6.6.9 | X11 | Private 1.0 |
| 27 Adrien (live USB) | 6.8.7 | X11 | System 0.10.7 |

Wayland has yet to be tested for this release.

## Bug reports and feature requests

Report bugs or request features through [GitHub Issues](https://github.com/CrazySwede87/audio-spectrum-cinnamon/issues).

## Contributors

A special thank you to [claudiux](https://github.com/claudiux) for his support, French translation, code contributions and help bringing Audio Spectrum to Cinnamon Spices. His [Enhanced Sound](https://cinnamon-spices.linuxmint.com/applets/view/306) applet also served as a source of inspiration during development.

Thank you to [haggen88](https://github.com/haggen88) for the original Spanish translation of Audio Spectrum.

## License

Copyright (C) 2026 CrazySwede87

Audio Spectrum is licensed under the GNU General Public License version 3.
