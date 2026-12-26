# Nordzy for Omarchy

The right-handed [Nordzy](https://gitlab.com/gboehm/Nordzy-cursors) cursor set, **rebuilt specifically for Omarchy**. Switch desktop themes and Omarchy redraws the cursors using your new foreground, background and accent colors.

![All 34 Nordzy cursors in Nord on the left and Catppuccin Latte on the right, with animated wait and progress indicators](https://raw.githubusercontent.com/DeV-433/omarchy-nordzy-cursors/assets/preview.gif)

*Nord on the left, Catppuccin Latte on the right. Both previews use Omarchy’s own renderer.*

**v1.1** adds a fine diagonal accent along the lower edge of the arrow, sharper badges and a visible gap around each spinner segment even when the foreground and accent match. Hotspots and animation timing are unchanged.

## Install

On an Omarchy system with the `omarchy cursors` command, run

```bash
omarchy cursors install https://github.com/DeV-433/omarchy-nordzy-cursors.git
```

This installs and selects **Nordzy**. No separate Nordzy package or build step is needed. If an app still shows the previous pointer, reopen it from the app launcher.

## Switch back to Nordzy

Choose **Appearance → Cursors → Choose → Nordzy** or run

```bash
omarchy cursors set Nordzy
```

## Remove

```bash
omarchy cursors remove Nordzy
```

If Nordzy is active, Omarchy switches to Kite. To update an existing installation, remove it and run the install command again.

## How it works

The set uses the same SVG template format as Arcade, Kite and Monolith. It covers all 34 Omarchy cursor shapes, including 16-frame wait and progress animations. Omarchy handles sizing, cursor aliases and recoloring whenever you change themes.

The [assets branch](https://github.com/DeV-433/omarchy-nordzy-cursors/tree/assets) contains the conversion script, render checks and preview generator. The default branch stays directly installable by Omarchy.

## Credits and license

Based on [Nordzy Cursors](https://gitlab.com/gboehm/Nordzy-cursors) by Guillaume Boehm, using the Nordzy Hyprcursor 2.5.0 artwork. This independent adaptation converts the paths, simplifies gradients, rounds hotspots to Omarchy’s grid and rebuilds the animated arcs.

Released under the [GNU General Public License v3](https://github.com/DeV-433/omarchy-nordzy-cursors/blob/assets/LICENSE).
