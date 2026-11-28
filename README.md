# Klipsch Flexus (Home Assistant)

> [!NOTE]
> **Disclaimer:** This integration was created 100% with Claude (Anthropic's AI assistant), including the API exploration and all code. It is an unofficial community project, not affiliated with or endorsed by Klipsch. Use at your own risk.

Local control of Klipsch Flexus soundbars (tested: Flexus Core 300) via the soundbar's HTTP API.

- Media player: power, volume, mute, source, sound mode (Movie/Music), now playing with cover, play/pause/next/previous
- Selects: dialog mode, night mode, LED brightness, Dirac profile
- Number "Volume" on the soundbar's own 0–50 scale (same value as the Klipsch app)
- Numbers: channel levels (height, side, rear, subwoofer)

Install: copy `custom_components/klipsch_flexus` into your HA `config/custom_components/`, restart, then
Settings → Devices & services → Add integration → "Klipsch Flexus" and enter the soundbar's IP.
