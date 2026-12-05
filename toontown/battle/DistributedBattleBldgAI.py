from otp.ai.AIBase import *
from direct.distributed.ClockDelta import *
from .BattleBase import *
from .BattleCalculatorAI import *
from toontown.toonbase.ToontownBattleGlobals import *
from toontown.toonbase.ToontownGlobals import DaisyGardens, DonaldsDock, DonaldsDreamland, MinniesMelodyland, TheBrrrgh, ToonHall, ToontownCentral
from .SuitBattleGlobals import *
from direct.showbase.PythonUtil import addListsByValue
from . import DistributedBattleBaseAI
from direct.task import Task
from direct.directnotify import DirectNotifyGlobal
import random
from toontown.hood import ZoneUtil
from toontown.suit import SuitDNA
from direct.fsm import State
from direct.fsm import ClassicFSM, State
from otp.otpbase import PythonUtil

class DistributedBattleBldgAI(DistributedBattleBaseAI.DistributedBattleBaseAI):
    notify = DirectNotifyGlobal.directNotify.newCategory('DistributedBattleBldgAI')

    def __init__(self, air, zoneId, roundCallback = None, finishCallback = None, maxSuits = 4, bossBattle = 0):
        DistributedBattleBaseAI.DistributedBattleBaseAI.__init__(self, air, zoneId, finishCallback, maxSuits, bossBattle)
        self.streetBattle = 0
        self.roundCallback = roundCallback
        self.fsm.addState(State.State('BuildingReward', self.enterBuildingReward, self.exitBuildingReward, ['Resume']))
        playMovieState = self.fsm.getStateNamed('PlayMovie')
        playMovieState.addTransition('BuildingReward')
        self.elevatorPos = Point3(0, -30, 0)
        self.resumeNeedUpdate = 0

    def setInitialMembers(self, toonIds, suits):
        for suit in suits:
            self.addSuit(suit)

        for toonId in toonIds:
            self.addToon(toonId)

        self.fsm.request('FaceOff')

    def delete(self):
        del self.roundCallback
        DistributedBattleBaseAI.DistributedBattleBaseAI.delete(self)

    def faceOffDone(self):
        toonId = self.air.getAvatarIdFromSender()
        if self.ignoreResponses == 1:
            self.notify.debug('faceOffDone() - ignoring toon: %d' % toonId)
            return
        elif self.fsm.getCurrentState().getName() != 'FaceOff':
            self.notify.warning('faceOffDone() - in state: %s' % self.fsm.getCurrentState().getName())
            return
        elif self.toons.count(toonId) == 0:
            self.notify.warning('faceOffDone() - toon: %d not in toon list' % toonId)
            return
        self.responses[toonId] += 1
        self.notify.debug('toon: %d done facing off' % toonId)
        if not self.ignoreFaceOffDone:
            if self.allToonsResponded():
                self.handleFaceOffDone()
            else:
                self.timer.stop()
                self.timer.startCallback(TIMEOUT_PER_USER, self.__serverFaceOffDone)

    def enterFaceOff(self):
        self.notify.debug('enterFaceOff()')
        self.joinableFsm.request('Joinable')
        self.runableFsm.request('Unrunable')
        self.timer.startCallback(self.calcToonMoveTime(self.pos, self.elevatorPos) + FACEOFF_TAUNT_T + SERVER_BUFFER_TIME, self.__serverFaceOffDone)
        return None

    def __serverFaceOffDone(self):
        self.notify.debug('faceoff timed out on server')
        self.ignoreFaceOffDone = 1
        self.handleFaceOffDone()

    def exitFaceOff(self):
        self.timer.stop()
        self.resetResponses()
        return None

    def handleFaceOffDone(self):
        for suit in self.suits:
            self.activeSuits.append(suit)

        for toon in self.toons:
            self.activeToons.append(toon)
            self.sendEarnedExperience(toon)

        self.d_setMembers()
        self.b_setState('WaitForInput')

    def localMovieDone(self, needUpdate, deadToons, deadSuits, lastActiveSuitDied):
        self.timer.stop()
        self.resumeNeedUpdate = needUpdate
        self.resumeDeadToons = deadToons
        self.resumeDeadSuits = deadSuits
        self.resumeLastActiveSuitDied = lastActiveSuitDied
        if len(self.toons) == 0:
            self.d_setMembers()
            self.b_setState('Resume')
        else:
            totalHp = 0
            for suit in self.suits:
                if suit.currHP > 0:
                    totalHp += suit.currHP

            self.roundCallback(self.activeToons, totalHp, deadSuits)

    def __goToResumeState(self, task):
        self.b_setState('Resume')

    def resume(self, currentFloor = 0, topFloor = 0):
        if len(self.suits) == 0:
            self.d_setMembers()
            self.suitsKilledPerFloor.append(self.suitsKilledThisBattle)
            if topFloor == 0:
                self.b_setState('Reward')
            else:
                numFloors = currentFloor+1
                for floorNum, cogsThisFloor in PythonUtil.enumerate(self.suitsKilledPerFloor):
                    for toonId in self.activeToons:
                        toon = self.getToon(toonId)
                        if toon:
                            recovered, notRecovered = self.air.questManager.recoverItems(toon, cogsThisFloor, self.zoneId)
                            self.toonItems[toonId][0].extend(recovered)
                            self.toonItems[toonId][1].extend(notRecovered)
                            meritArray = self.air.promotionMgr.recoverMerits(toon, cogsThisFloor, self.zoneId, getInteriorCreditMultiplier(numFloors))
                            if toonId in self.helpfulToons:
                                self.toonMerits[toonId] = addListsByValue(self.toonMerits[toonId], meritArray)
                            else:
                                self.notify.debug('toon %d not helpful, skipping merits' % toonId)

                self.d_setBattleExperience()
                self.b_setState('BuildingReward')
        else:
            if self.resumeNeedUpdate == 1:
                self.d_setMembers()
                if len(self.resumeDeadSuits) > 0 and self.resumeLastActiveSuitDied == 0 or len(self.resumeDeadToons) > 0:
                    self.needAdjust = 1
            self.setState('WaitForJoin')
        self.resumeNeedUpdate = 0
        self.resumeDeadToons = []
        self.resumeDeadSuits = []
        self.resumeLastActiveSuitDied = 0

    def enterReservesJoining(self, ts = 0):
        return None

    def exitReservesJoining(self, ts = 0):
        return None

    def enterReward(self):
        # Revive dead toons to 1 laff
        self.reviveDeadToons()
        self.timer.startCallback(FLOOR_REWARD_TIMEOUT, self.serverRewardDone)
        self.rewardFloorCleared()
        return None

    def exitReward(self):
        self.timer.stop()
        return None

    def enterBuildingReward(self):
        self.resetResponses()
        self.assignRewards()
        self.handleBuildingQuests()
        self.rewardFloorCleared()
        self.timer.startCallback(BUILDING_REWARD_TIMEOUT, self.serverRewardDone)
        return None

    def exitBuildingReward(self):
        return None

    def enterResume(self):
        DistributedBattleBaseAI.DistributedBattleBaseAI.enterResume(self)
        self.finishCallback(self.zoneId, self.activeToons)

    def exitResume(self):
        DistributedBattleBaseAI.DistributedBattleBaseAI.exitResume(self)
        taskName = self.taskName('finish')
        taskMgr.remove(taskName)

    def rewardFloorCleared(self):
        if self.floorCheckLocation is not None:
            for t in self.activeToons:
                toon = self.getToon(t)
                if toon:
                    if getattr(toon, 'isDisconnected', 0):
                        toon.queueReconnectChecks([self.floorCheckLocation])
                    else:
                        toon.addCheckedLocations([self.floorCheckLocation])
        checks = [self.getBuildingSuitCheck(), self.getBuildingHoodCheck()]
        validChecks = [check for check in checks if check is not None]
        for t in self.activeToons:
            toon = self.getToon(t)
            if toon:
                if getattr(toon, 'isDisconnected', 0):
                    toon.queueReconnectChecks(validChecks)
                else:
                    toon.addCheckedLocations(validChecks)

    def getBuildingHoodCheck(self):
        hoodToCheck = {
            ToontownCentral:   util.ap_location_name_to_id(locations.ToontownLocationName.TOONTOWN_CENTRAL_BUILDING.value),
            DonaldsDock:       util.ap_location_name_to_id(locations.ToontownLocationName.DONALDS_DOCK_BUILDING.value),
            DaisyGardens:      util.ap_location_name_to_id(locations.ToontownLocationName.DAISYS_GARDENS_BUILDING.value),
            MinniesMelodyland: util.ap_location_name_to_id(locations.ToontownLocationName.MINNIES_MELODYLAND_BUILDING.value),
            TheBrrrgh:         util.ap_location_name_to_id(locations.ToontownLocationName.THE_BRRRGH_BUILDING.value),
            DonaldsDreamland:  util.ap_location_name_to_id(locations.ToontownLocationName.DONALDS_DREAMLAND_BUILDING.value),
        }
        hoodId = ZoneUtil.getHoodId(self.zoneId)
        if hoodId in hoodToCheck and self.isTopFloor():
            return hoodToCheck[hoodId]
        else:
            return None

    def getBuildingSuitCheck(self):
        # We're in a building, cog should always be same dept as building
        # Kinda silly way to do this but will work
        suitToCheck = {
            SuitDNA.suitDepts[0]: util.ap_location_name_to_id(locations.ToontownLocationName.BOSSBOT_BUILDING.value),
            SuitDNA.suitDepts[1]: util.ap_location_name_to_id(locations.ToontownLocationName.LAWBOT_BUILDING.value),
            SuitDNA.suitDepts[2]: util.ap_location_name_to_id(locations.ToontownLocationName.CASHBOT_BUILDING.value),
            SuitDNA.suitDepts[3]: util.ap_location_name_to_id(locations.ToontownLocationName.SELLBOT_BUILDING.value),
        }
        if suitToCheck and self.isTopFloor():
            return suitToCheck[self.getBuildingTrack()]
        else:
            return None

    def handleBuildingQuests(self):
        for t in self.activeToons:
            toon = self.getToon(t)
            if toon:
                self.air.questManager.toonKilledBuilding(toon, self.getBuildingTrack(), 0, self.topFloor + 1, self.zoneId, self.activeToons)

    def getBuildingTrack(self):
        suitForTrack = self.suitsKilled[0]
        return suitForTrack['track']

    def isTopFloor(self):
        return self.currentFloor == self.topFloor
