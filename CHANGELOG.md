# Changelog

## 0.3.3

### Added
- Switches for the settings from the Klipsch app: auto power, auto standby, auto update, function sounds and auto lip sync.
- "Lip sync delay" (0–500 ms), used by the soundbar when auto lip sync is off.
- Options (**Configure**) to choose which add-on speakers are connected: wireless surround speakers, wired subwoofer, wireless subwoofer. Level sliders for add-ons you don't have are removed. The soundbar reports all levels as adjustable even without the speakers, so this can't be detected automatically. Levels of the soundbar's own drivers (front height, surround left/right) are always shown. Existing setups keep all sliders until you change the options.

### Changed
- "Side left/right level" renamed to "Surround left/right level", matching the Klipsch app. Entity IDs of existing setups stay the same.

### Fixed
- Play, next and previous caused errors with Spotify Connect. Playback buttons are now only offered when the soundbar reports them as allowed (with Spotify Connect: pause only; resume from the Spotify app).
- "Next track" now sends the command name the soundbar actually uses (`next_`).

### Removed
- Stop button (not supported by the soundbar).

## 0.3.2

### Changed
- Release notes are now taken from this changelog instead of a plain commit list.
- README: installation via the Home Assistant Marketplace, setup notes and known limitations.

## 0.3.1

### Fixed
- Dirac profiles created after Home Assistant started were shown as "unknown". The profile list is now re-read every minute, and immediately when an unknown profile becomes active.

## 0.3.0

### Fixed
- Soundbars whose firmware rejects write commands sent as GET (HTTP 405) could be read but not controlled. Writes are now retried as POST.

### Changed
- Channel level sliders are only created for levels the soundbar reports as adjustable (e.g. no wireless subwoofer slider without a wireless subwoofer). Min/max values are read from the soundbar.
- Clearer error message when the soundbar refuses a setting.

## 0.2.2

### Fixed
- Volume and channel level sliders showed no value ("—").

## 0.2.1

### Added
- GitHub releases, so HACS shows version numbers instead of commit hashes.

## 0.2.0

### Added
- "Volume" number entity on the soundbar's own 0–50 scale, matching the Klipsch app.

## 0.1.0

### Added
- First version: media player (power, volume, mute, source, sound mode, now playing with cover, playback controls), selects for dialog mode, night mode, LED brightness and Dirac profile, sliders for channel levels.
