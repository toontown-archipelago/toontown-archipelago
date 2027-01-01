from direct.directnotify.DirectNotifyGlobal import directNotify
from direct.distributed.DistributedObject import DistributedObject
from otp.otpbase import OTPGlobals

class DistributedDistrict(DistributedObject):
    notify = directNotify.newCategory('DistributedDistrict')
    neverDisable = 1

    def __init__(self, cr):
        DistributedObject.__init__(self, cr)
        self.name = 'NotGiven'
        self.available = 0
        self.avatarCount = 0
        self.newAvatarCount = 0

    def announceGenerate(self):
        DistributedObject.announceGenerate(self)
        self.cr.activeDistrictMap[self.doId] = self
        messenger.send('shardInfoUpdated')

    def delete(self):
        isCurrentDistrict = (base.cr.distributedDistrict is self)
        if isCurrentDistrict:
            base.cr.distributedDistrict = None
        if self.doId in self.cr.activeDistrictMap:
            del self.cr.activeDistrictMap[self.doId]
        DistributedObject.delete(self)
        messenger.send('shardInfoUpdated')
        if (isCurrentDistrict and base.cr.isConnected()
                and base.cr.loginFSM.getCurrentState()
                and base.cr.loginFSM.getCurrentState().getName() == 'playingGame'):
            base.cr.bootedIndex = OTPGlobals.BootedDistrictReset
            base.cr.bootedText = ''
            base.cr.sendDisconnect()
            base.cr.loginFSM.request('noConnection')
        return

    def setAvailable(self, available):
        self.available = available
        messenger.send('shardInfoUpdated')

    def setName(self, name):
        self.name = name
        messenger.send('shardInfoUpdated')
