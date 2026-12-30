import functools
import random
from otp.ai.AIBaseGlobal import *
from toontown.building import SuitBuildingGlobals
from toontown.building.SuitPlannerInteriorAI import SuitPlannerInteriorAI
from toontown.suit import SuitDNA


class SuitPlannerCogdoInteriorAI(SuitPlannerInteriorAI):

    def __init__(self, cogdoLayout, bldgLevel, bldgTrack, zone):
        self._cogdoLayout = cogdoLayout
        SuitPlannerInteriorAI.__init__(self, self._cogdoLayout.getNumGameFloors(), bldgLevel, bldgTrack, zone, respectInvasions=0)

    def _genSuitInfos(self, numFloors, bldgLevel, bldgTrack, numToons=None, isBoss=False):
        self.suitInfos = []
        totalFloors = self._cogdoLayout.getNumFloors()
        bossFloor = self._cogdoLayout.getBossBattleFloor() if self._cogdoLayout.hasBossBattle() else -1
        difficulty = max(0, min(int(bldgLevel), len(SuitBuildingGlobals.CogdoBuildingInfo) - 1))
        bldgInfo = SuitBuildingGlobals.CogdoBuildingInfo[difficulty]
        suitLvls = bldgInfo[SuitBuildingGlobals.SUIT_BLDG_INFO_SUIT_LVLS]
        bossLvls = bldgInfo[SuitBuildingGlobals.SUIT_BLDG_INFO_BOSS_LVLS]
        lvlPoolRange = bldgInfo[SuitBuildingGlobals.SUIT_BLDG_INFO_LVL_POOL]
        lvlPoolMults = bldgInfo[SuitBuildingGlobals.SUIT_BLDG_INFO_LVL_POOL_MULTS]

        for currFloor in range(totalFloors):
            isBossFloor = (currFloor == bossFloor)
            multIdx = 0
            if isBossFloor:
                multIdx = 2
            elif isBossFloor and bldgTrack == "l":
                multIdx = 1
            lvlPool = random.randint(int(lvlPoolRange[0] * lvlPoolMults[multIdx]), int(lvlPoolRange[1] * lvlPoolMults[multIdx]))
            lvls = []
            boss_lvl = 8
            if isBossFloor:
                for guaranteedLvl in SuitBuildingGlobals.CogdoGuaranteedBossFloorLevels.get(difficulty, []):
                    lvls.append(guaranteedLvl)
                    lvlPool -= guaranteedLvl
            while lvlPool >= suitLvls[0]:
                newLvl = random.randint(suitLvls[0], min(lvlPool, suitLvls[1]))
                lvls.append(newLvl)
                lvlPool -= newLvl
            if isBossFloor:
                boss_lvl = random.randint(bossLvls[0], bossLvls[1])
            if not lvls:
                lvls.append(suitLvls[0])
            random.shuffle(lvls)
            lvls.append(boss_lvl)

            maxActive = min(4, len(lvls))
            if self.dbg_nSuits1stRound:
                numActive = min(self.dbg_nSuits1stRound, maxActive)
            else:
                numActive = random.randint(1, maxActive)

            if isBossFloor and len(lvls) > 1:
                origBossSpot = len(lvls) - 1
                newBossSpot = 0 if numActive == 1 else numActive - 2
                lvls[newBossSpot], lvls[origBossSpot] = lvls[origBossSpot], lvls[newBossSpot]

            activeDicts = []
            for currActive in range(numActive - 1, -1, -1):
                level = lvls[currActive]
                activeDicts.append({
                    'type': self._genCogdoSuitType(level),
                    'track': bldgTrack,
                    'level': level,
                    'revives': 0,
                    'immune': 0,
                })

            numReserve = len(lvls) - numActive
            joinChances = sorted(random.randint(1, 100) for _ in range(numReserve))
            reserveDicts = []
            for currReserve in range(numReserve):
                level = lvls[currReserve + numActive]
                reserveDicts.append({
                    'type': self._genCogdoSuitType(level),
                    'track': bldgTrack,
                    'level': level,
                    'revives': 0,
                    'joinChance': joinChances[currReserve],
                })

            self.suitInfos.append({
                'activeSuits': activeDicts,
                'reserveSuits': reserveDicts,
            })

    def _genCogdoSuitType(self, lvl):
        if self.dbg_defaultSuitType is not None:
            return self.dbg_defaultSuitType
        return SuitDNA.getRandomSuitType(lvl)
