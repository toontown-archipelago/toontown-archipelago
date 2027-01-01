from toontown.minigame.MinigameGlobals import getSafezoneId, DifficultyOverrideMult, QuantizeDifficultyOverride, NoDifficultyOverride, getDifficulty, SafeZones
from toontown.minigame.MinigameGlobals import NoTrolleyZoneOverride as NoExteriorZoneOverride


def getCogdoDifficulty(zoneId):
    hoodZone = getSafezoneId(zoneId)
    if hoodZone in SafeZones:
        return float(SafeZones.index(hoodZone)) / (len(SafeZones) - 1)
    return 0.0
MaxPlayers = 4
MessageLabelBlinkTime = 0.25
MessageLabelFadeTime = 0.25
MemoGuiTextScale = 0.11
MemoGuiTextColor = (1, 1, 0, 1)
ExitDoorMoveDuration = 1.0
LaffRewardMin = 25
LaffRewardRange = 112
LaffPenalty = 50
PenthouseElevatorInPath = '**/elevatorIN_node'
PenthouseElevatorOutPath = '**/elevatorOUT_node'
