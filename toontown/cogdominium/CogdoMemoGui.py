from direct.gui.DirectGui import DGG, DirectFrame, DirectLabel
from panda3d.core import TextNode
from toontown.toonbase import ToontownGlobals
from toontown.toonbase import ToontownIntervals
from toontown.toonbase import TTLocalizer
from . import CogdoUtil
from . import CogdoGameConsts
MEMOICON_SCALE = 0.2

class CogdoMemoGui(DirectFrame):

    def __init__(self, parent, guiType='joke_card'):
        DirectFrame.__init__(self, parent=parent, relief=None, state=DGG.NORMAL, sortOrder=DGG.BACKGROUND_SORT_INDEX)
        self._pulseIval = None
        self._initModel(guiType)
        self.hide()
        return

    def destroy(self):
        if self._pulseIval is not None:
            self._pulseIval.clearToInitial()
            self._pulseIval = None
        ToontownIntervals.cleanup('memocount_pulse')
        self._countLabel.destroy()
        del self._countLabel
        self._memoIcon.removeNode()
        del self._memoIcon
        DirectFrame.destroy(self)

    def posNextToLaffMeter(self):
        self.reparentTo(base.a2dBottomLeft)
        self.setPos(0.358, 0, 0.125)

    def _initModel(self, guiType='joke_card'):
        self._countLabel = DirectLabel(parent=self, relief=None, pos=(0.0625, 0, -0.025), scale=CogdoGameConsts.MemoGuiTextScale, text=str(0), text_fg=CogdoGameConsts.MemoGuiTextColor, text_shadow=(0.2, 0.2, 0.2, 1), text_align=TextNode.ALeft, text_font=ToontownGlobals.getToonFont())
        self._memoIcon = CogdoUtil.loadModel(guiType, game='shared', group='gui')
        self._memoIcon.reparentTo(self)
        self._memoIcon.setScale(MEMOICON_SCALE)
        return

    def setCount(self, count):
        self._countLabel['text'] = str(count)
        self._countLabel.setText()
        if self._pulseIval is not None:
            self._pulseIval.clearToInitial()
        ToontownIntervals.cleanup('memocount_pulse')
        self._pulseIval = ToontownIntervals.start(ToontownIntervals.getPulseLargerIval(self._memoIcon, 'memocount_pulse', scale=MEMOICON_SCALE))
