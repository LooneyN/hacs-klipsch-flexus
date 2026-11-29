"""Constants for the Klipsch Flexus integration."""

DOMAIN = "klipsch_flexus"
SCAN_INTERVAL_SECONDS = 5

# API nodes (StreamUnlimited-style API on the soundbar)
P_POWER = "powermanager:target"
P_POWER_REQUEST = "powermanager:targetRequest"
P_VOLUME = "player:volume"
P_MUTE = "settings:/mediaPlayer/mute"
P_INPUT = "cinema:/external/physicalAudioInput"
P_INPUTS = "cinema:/external/physicalAudioInput/inputs"
P_SOUND_MODE = "settings:/cinema/postProcessorMode"
P_DIALOG = "settings:/cinema/dialogMode"
P_NIGHT = "cinema:/nightMode"
P_LED = "settings:/cinema/ledMode"
P_DIRAC = "dirac:/activeFilter"
P_DIRAC_FILTERS = "dirac:filters"
P_PLAYER_DATA = "player:player/data"
P_PLAYER_CONTROL = "player:player/control"
P_DEVICE_NAME = "settings:/deviceName"

VOLUME_MAX = 50

# Channel level nodes: key -> (path, name, min, max)
LEVELS: dict[str, tuple[str, str, int, int]] = {
    "front_height": ("settings:/cinema/dsp/frontHeightVolume", "Front height level", -6, 6),
    "back_height": ("settings:/cinema/dsp/backHeightVolume", "Rear height level", -6, 6),
    "side_left": ("settings:/cinema/dsp/sideLeftVolume", "Surround left level", -6, 6),
    "side_right": ("settings:/cinema/dsp/sideRightVolume", "Surround right level", -6, 6),
    "back_left": ("settings:/cinema/dsp/backLeftVolume", "Rear left level", -6, 6),
    "back_right": ("settings:/cinema/dsp/backRightVolume", "Rear right level", -6, 6),
    "wired_sub": ("settings:/cinema/dsp/wiredSubwooferVolume", "Wired subwoofer level", -12, 6),
    "wireless_sub": ("settings:/cinema/dsp/wirelessSubwoofersVolume", "Wireless subwoofer level", -12, 6),
}

# Add-on speakers the user can switch off in the options. The soundbar reports
# their levels as adjustable even when they aren't connected. Levels of the
# soundbar's own drivers (front height, side) are not part of this.
CONF_SPEAKERS = "speakers"
SPEAKER_GROUPS: dict[str, tuple[str, list[str]]] = {
    "rear": ("Wireless surround speakers (rear left/right, rear height)", ["back_left", "back_right", "back_height"]),
    "wired_sub": ("Wired subwoofer", ["wired_sub"]),
    "wireless_sub": ("Wireless subwoofer", ["wireless_sub"]),
}
# Levels of the soundbar itself, always offered when the soundbar reports them
BUILTIN_LEVELS = {"front_height", "side_left", "side_right"}

# Switches matching the Klipsch app's settings: key -> (path, name, icon)
SWITCHES: dict[str, tuple[str, str, str]] = {
    "auto_power": ("settings:/system/autoOn", "Auto power", "mdi:power-settings"),
    "auto_standby": ("settings:/system/autoStandby", "Auto standby", "mdi:power-sleep"),
    "auto_update": ("settings:/cinema/otaUpdateEnabled", "Auto update", "mdi:update"),
    "function_sounds": ("settings:/cinema/audioEffectsEnabled", "Function sounds", "mdi:music-note"),
    "auto_lip_sync": ("settings:/cinema/dsp/autoLipSyncDelayEnabled", "Auto lip sync", "mdi:sync"),
}
P_MANUAL_LIP_SYNC = "settings:/cinema/dsp/manualLipSyncDelay"

SOUND_MODES = {"movie": "Movie", "music": "Music"}
DIALOG_MODES = {"off": "Off", "dialog_1": "Low", "dialog_2": "Medium", "dialog_3": "High"}
NIGHT_MODES = {"off": "Off", "nightMode_1": "On"}
LED_MODES = {"dim": "Dim", "normal": "Normal"}

# Inputs not offered as a selectable source
HIDDEN_INPUTS = {"dirac"}
