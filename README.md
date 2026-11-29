# Klipsch Flexus (Home Assistant)

> [!NOTE]
> **Disclaimer:** This integration was created 100% with Claude (Anthropic's AI assistant), including the API exploration and all code. It is an unofficial community project, not affiliated with or endorsed by Klipsch. Use at your own risk.

Local control of Klipsch Flexus soundbars (tested: Flexus Core 300) via the soundbar's HTTP API.

- Media player: power, volume, mute, source, sound mode (Movie/Music), now playing with cover, playback buttons as far as the soundbar allows them for the current source
- Selects: dialog mode, night mode, LED brightness, Dirac profile
- Number "Volume" on the soundbar's own 0–50 scale (same value as the Klipsch app)
- Numbers: channel levels (front height, surround, plus rear and subwoofer for add-on speakers), lip sync delay
- Switches: auto power, auto standby, auto update, function sounds, auto lip sync
- Options (**Configure**): choose which add-on speakers are connected (wireless surround speakers, wired subwoofer, wireless subwoofer)

## Installation

### Via the Marketplace (recommended)

1. In Home Assistant, open the **Marketplace** and add this repository as a custom repository:
   `https://github.com/LooneyN/hacs-klipsch-flexus` (type: **Integration**)
2. Search for **Klipsch Flexus**, download it and restart Home Assistant.
3. Updates are offered in the Marketplace from then on.

### Manual

Copy `custom_components/klipsch_flexus` into your Home Assistant `config/custom_components/` folder and restart Home Assistant.

## Setup

**Settings → Devices & services → Add integration → "Klipsch Flexus"** and enter the soundbar's IP address.
Give the soundbar a fixed IP address in your router, otherwise Home Assistant loses it when the address changes.

## Known limitations

- Tested on a Flexus Core 300 only. Core 100/200 may work but are untested.
- Some firmware versions reject write commands sent as GET (HTTP 405). The integration then retries as POST; this fallback is untested on real hardware so far.
- With Spotify Connect, the soundbar only allows pausing. Resume, next and previous have to come from Spotify itself (app or Spotify integration).
- Night mode and power off are not fully tested yet.

## Changelog

See [CHANGELOG.md](CHANGELOG.md).
