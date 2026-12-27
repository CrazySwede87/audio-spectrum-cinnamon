# Changelog

## 2.0 – 2026-12-27

Changes since Cinnamon Spices 1.4 and GitHub 1.3. Entries apply to both editions unless stated otherwise.

### Skins and stereo

- Added **Pulse** with 1.5 px amber strokes and **Wide Boys** with wide, segmented LED columns. Both adapt to light and dark panels. There are now 19 skins.
- Added optional **Stereo Split** with treble or bass at the center and a separate switch for the center line. Combined remains the default.
- Preserved the selected stereo layout below 60 bars. The display falls back to Combined and restores stereo when there is room.
- Mirrored the two **VU Meter** channels. They grow inward in Treble center and outward in Bass center.
- Tuned Wide Boys with dedicated frequency bands and stronger peak response at low bar counts and in compact stereo layouts.
- Adapted the CAVA band count to the skin and channel layout without changing the saved bar count.

### Panel and settings

- Made the drag preview translucent (40% opacity) in panel edit mode so Cinnamon’s green drop target stays visible.
- Cleared the panel highlight two seconds after opening settings so you can judge skin colors against the actual panel.
- Moved **Spectrum design** to the top and **Panel color mode** farther down. The new scrollable skin picker keeps the selection in view and avoids blank space in long menus.
- Added optional **Ctrl + mouse wheel** sensitivity adjustment over the spectrum with a brief on-screen readout.
- Added **Original**, **Balanced EQ** and **Treble enhanced** frequency presets. Upgrades retain the original response.
- Added optional hover details for the applet and CAVA versions, skin, bar count, sensitivity and FPS.

### CAVA and resource use

- Stopped the animation timer once bars and peaks settle during silence. CAVA keeps listening and the display resumes with the next signal.
- Reduced file monitoring after finding CAVA.
- Added **Install CAVA** and **Later** when CAVA is missing. Installation remains available from the context menu and the spectrum starts when CAVA is detected.
- Added **Check for CAVA updates** for system CAVA on supported systems using the local package list.
- Added automatic recovery if CAVA exits unexpectedly and **Restart CAVA** after three failed attempts.
- Added **Restart Audio Spectrum** to reload the applet from the context menu while keeping its settings.

### Installation and upgrades

- Separated the GitHub and Spices applet IDs, settings and CAVA processes. Spices uses system CAVA.
- **GitHub** · Easy Install backs up the old profile and migrates an active v1.3 panel entry, preserving its position and display settings.
- **GitHub** · Easy Install offers a private CAVA 1.0 when the system copy is missing or older than 1.0. **Auto detect** prefers a compatible private copy. You can also select either source manually.

### Documentation and translations

- Added animated skin and Stereo Split previews to both guides, with CAVA guidance and tested X11 environments.
- Updated the French and Spanish translations for the new controls.

## 1.3

- Added automatic light/dark panel background detection.
- Added a Panel color mode setting with Auto detect, Light panel and Dark panel options.
- Added dark outlines to active bars, segments and traces where needed for reliable contrast on light panels.
- Hidden inactive segment cells in both panel modes for a cleaner display.
- Removed background guide grids from Amber Analyzer, Futuristic Dashboard and Oscilloscope Blocks.
- Removed Classic LED's full-height black bar separators in both panel modes.
- Preserved the original glow treatment for line- and glow-based skins in dark panel mode.

## 1.2

- Added seven visualization styles: Vacuum Fluorescent, Amber Analyzer, LED Tower, Futuristic Dashboard, Oscilloscope Blocks, Cassette Deck and Pixel Plasma.
- The Easy Install package now reloads an active applet through Cinnamon's D-Bus interface after an upgrade.
- Retains all ten visualization styles from version 1.1.

