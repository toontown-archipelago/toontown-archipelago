from direct.distributed import DistributedObjectAI
from direct.fsm import FSM

class DistributedGolfSpotAI(DistributedObjectAI.DistributedObjectAI, FSM.FSM):

    def __init__(self, air, boss, index):
        DistributedObjectAI.DistributedObjectAI.__init__(self, air)
        FSM.FSM.__init__(self, 'DistributedGolfSpotAI')
        self.boss = boss
        self.index = index
        self.avId = 0
        self.allowControl = True

    def delete(self):
        self.ignoreAll()
        DistributedObjectAI.DistributedObjectAI.delete(self)

    def getBossCogId(self):
        return self.boss.doId

    def getIndex(self):
        return self.index

    def d_setState(self, state, avId, extraInfo = 0):
        self.sendUpdate('setState', [state, avId, extraInfo])

    def requestControl(self):
        if not self.allowControl:
            return
        avId = self.air.getAvatarIdFromSender()
        toon = self.air.doId2do.get(avId)
        if not toon:
            return

        if avId not in self.boss.involvedToons:
            return

        if self.avId != 0 or self.state == 'Off':
            return

        golfSpotId = self.__getGolfSpotId(avId)
        if golfSpotId != 0:
            return

        if self.boss and not self.boss.isToonRoaming(avId):
            return

        if toon.getHp() <= 0:
            return

        self.request('Controlled', avId)

    def requestFree(self, gotHitByBoss):
        avId = self.air.getAvatarIdFromSender()
        if avId == self.avId and self.state == 'Controlled':
            self.request('Free', gotHitByBoss)

    def forceFree(self):
        self.request('Free', 0)

    def removeToon(self, avId):
        if avId == self.avId:
            self.request('Free')

    def __getGolfSpotId(self, avId):
        if self.boss and self.boss.golfSpots != None:
            for golfSpot in self.boss.golfSpots:
                if golfSpot.avId == avId:
                    return golfSpot.doId

        return 0

    def turnOff(self):
        self.request('Off')
        self.allowControl = False

    def enterOff(self):
        self.sendUpdate('setGoingToReward', [])
        self.d_setState('O', 0)

    def exitOff(self):
        pass

    def enterControlled(self, avId):
        self.avId = avId
        self.acceptOnce('avatarDisconnected-%d' % avId, self.__handleToonDisconnected)
        self.d_setState('C', avId)

    def __handleToonDisconnected(self, avId):
        if avId == self.avId:
            self.request('Free', 0)

    def exitControlled(self):
        self.ignore('avatarDisconnected-%d' % self.avId)

    def enterFree(self, gotHitByBoss):
        self.avId = 0
        self.d_setState('F', 0, gotHitByBoss)

    def exitFree(self):
        pass
