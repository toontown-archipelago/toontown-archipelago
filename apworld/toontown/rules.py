from enum import Enum, auto


class Rule(Enum):
    ### Street Access ###

    SillyStreet    = auto()  # TTC => DG
    LoopyLane      = auto()  # TTC => MML
    PunchlinePlace = auto()  # TTC => DD
    BarnacleBoulevard = auto()  # DD => TTC
    SeaweedStreet     = auto()  # DD => DG
    LighthouseLane    = auto()  # DD => TB
    AATunnel = auto()  # DD => AA
    ElmStreet   = auto()  # DG => TTC
    MapleStreet = auto()  # DG => DD
    OakStreet   = auto()  # DG => SBHQ
    AltoAvenue        = auto()  # MML => TTC
    BaritoneBoulevard = auto()  # MML => TB
    TenorTerrace      = auto()  # MML => DDL
    WalrusWay   = auto()  # TB => DD
    SleetStreet = auto()  # TB => MML
    PolarPlace  = auto()  # TB => LBHQ
    LullabyLane = auto()  # DDL => MML
    PajamaPlace = auto()  # DDL => CBHQ

    TunnelCanBeUsed = auto()
    HasTeleportAccess = auto()

    ### Playground Accessibility ###

    # NOTE - avoid using these rules for region defs
    CanReachTTC  = auto()
    CanReachDD   = auto()
    CanReachDG   = auto()
    CanReachMML  = auto()
    CanReachTB   = auto()
    CanReachDDL  = auto()
    CanReachAA   = auto()
    CanReachGS   = auto()
    CanReachSBHQ = auto()
    CanReachCBHQ = auto()
    CanReachLBHQ = auto()
    CanReachBBHQ = auto()

    OnePlaygroundAccessible    = auto()
    TwoPlaygroundsAccessible   = auto()
    ThreePlaygroundsAccessible = auto()
    FourPlaygroundsAccessible  = auto()
    FivePlaygroundsAccessible  = auto()
    SixPlaygroundsAccessible   = auto()

    HasTTCHQAccess = auto()
    HasDDHQAccess  = auto()
    HasDGHQAccess  = auto()
    HasMMLHQAccess = auto()
    HasTBHQAccess  = auto()
    HasDDLHQAccess = auto()

    ### Joke Access ###

    HasTTCBook = auto()
    HasDDBook  = auto()
    HasDGBook  = auto()
    HasMMLBook = auto()
    HasTBBook  = auto()
    HasDDLBook = auto()

    ### Building Access ###

    OneStory      = auto()
    TwoStory      = auto()
    ThreeStory    = auto()
    FourStory     = auto()
    FiveStory     = auto()

    ### Cog Tier Access ###

    TierOneCogs   = auto()
    TierTwoCogs   = auto()
    TierThreeCogs = auto()

    TierFourSellbot  = auto()
    TierFourCashbot = auto()
    TierFourLawbot = auto()
    TierFourBossbot = auto()
    TierFourCogs = auto()

    TierFiveSellbot = auto()
    TierFiveCashbot = auto()
    TierFiveLawbot = auto()
    TierFiveBossbot = auto()
    TierFiveCogs = auto()

    TierSixSellbot = auto()
    TierSixCashbot = auto()
    TierSixLawbot = auto()
    TierSixBossbot = auto()
    TierSixCogs = auto()

    TierSevenCogs = auto()

    TierEightSellbot = auto()
    TierEightCashbot = auto()
    TierEightLawbot  = auto()
    TierEightBossbot = auto()
    TierEightCogs = auto()

    LevelOneCogs = auto()
    LevelTwoCogs = auto()
    LevelThreeCogs = auto()
    LevelFourCogs = auto()
    LevelFiveCogs = auto()
    LevelSixCogs = auto()
    LevelSevenCogs = auto()
    LevelEightCogs = auto()
    LevelNineCogs = auto()
    LevelTenCogs = auto()
    LevelElevenCogs = auto()
    LevelTwelveCogs = auto()
    LevelThirteenCogs = auto()
    LevelFourteenCogs = auto()
    LevelFifteenCogs = auto()

    ### Field Office Access ###

    CanTTCFieldOffice = auto()
    CanDDFieldOffice  = auto()
    CanDGFieldOffice  = auto()
    CanMMLFieldOffice = auto()
    CanTBFieldOffice  = auto()
    CanDDLFieldOffice = auto()

    CanMaxTierOneSellbot = auto()
    CanMaxTierOneCashbot = auto()
    CanMaxTierOneLawbot = auto()
    CanMaxTierOneBossbot = auto()

    CanMaxTierTwoSellbot = auto()
    CanMaxTierTwoCashbot = auto()
    CanMaxTierTwoLawbot = auto()
    CanMaxTierTwoBossbot = auto()

    CanMaxTierThreeSellbot = auto()
    CanMaxTierThreeCashbot = auto()
    CanMaxTierThreeLawbot = auto()
    CanMaxTierThreeBossbot = auto()

    CanMaxTierFourSellbot = auto()
    CanMaxTierFourCashbot = auto()
    CanMaxTierFourLawbot = auto()
    CanMaxTierFourBossbot = auto()

    CanMaxTierFiveSellbot = auto()
    CanMaxTierFiveCashbot = auto()
    CanMaxTierFiveLawbot = auto()
    CanMaxTierFiveBossbot = auto()

    CanMaxTierSixSellbot = auto()
    CanMaxTierSixCashbot = auto()
    CanMaxTierSixLawbot = auto()
    CanMaxTierSixBossbot = auto()

    CanMaxTierEightSellbot = auto()
    CanMaxTierEightCashbot = auto()
    CanMaxTierEightLawbot = auto()
    CanMaxTierEightBossbot = auto()

    ### Facility Keys ###

    FrontFactoryKey = auto()
    SideFactoryKey  = auto()

    CoinMintKey    = auto()
    DollarMintKey  = auto()
    BullionMintKey = auto()

    OfficeAKey = auto()
    OfficeBKey = auto()
    OfficeCKey = auto()
    OfficeDKey = auto()

    FrontOneKey  = auto()
    MiddleTwoKey = auto()
    BackThreeKey = auto()

    CanAnyFacility = auto()

    ### Laff Logic ###

    Has10PercentMax = auto()
    Has20PercentMax = auto()
    Has30PercentMax = auto()
    Has40PercentMax = auto()
    Has50PercentMax = auto()
    Has60PercentMax = auto()
    Has70PercentMax = auto()
    Has80PercentMax = auto()

    ### Activities ###

    Racing  = auto()
    Golfing = auto()

    ### Cog Disguises ###

    SellbotDisguise = auto()
    CashbotDisguise = auto()
    LawbotDisguise  = auto()
    BossbotDisguise = auto()

    ### Doodles ###

    CanBuyTTCDoodle1 = auto()
    CanBuyDDDoodle1 = auto()
    CanBuyDGDoodle1 = auto()
    CanBuyMMLDoodle1 = auto()
    CanBuyTBDoodle1 = auto()
    CanBuyDDLDoodle1 = auto()
    CanBuyTTCDoodle2 = auto()
    CanBuyDDDoodle2 = auto()
    CanBuyDGDoodle2 = auto()
    CanBuyMMLDoodle2 = auto()
    CanBuyTBDoodle2 = auto()
    CanBuyDDLDoodle2 = auto()
    CanBuyTTCDoodle3 = auto()
    CanBuyDDDoodle3 = auto()
    CanBuyDGDoodle3 = auto()
    CanBuyMMLDoodle3 = auto()
    CanBuyTBDoodle3 = auto()
    CanBuyDDLDoodle3 = auto()

    ### Gardening ###

    GardenKitOne = auto()
    GardenKitTwo = auto()
    GardenKitThree = auto()
    GardenKitFour = auto()
    GardenShovelOne = auto()
    GardenShovelTwo = auto()
    GardenShovelThree = auto()
    GardenCanOne = auto()
    GardenCanTwo = auto()
    GardenCanThree = auto()
    CanBuyCatalogCheckOne = auto()
    CanBuyCatalogCheckTwo = auto()
    CanBuyCatalogCheckThree = auto()
    CanBuyCatalogCheckFour = auto()
    CanBuyCatalogCheckFive = auto()
    CanBuyCatalogCheckSix = auto()
    CanBuyCatalogCheckSeven = auto()
    CanBuyCatalogCheckEight = auto()
    CanBuyCatalogCheckNine = auto()
    CanBuyCatalogCheckTen = auto()
    CanBuyCatalogCheckEleven = auto()
    CanBuyCatalogCheckTwelve = auto()
    GardenGagLevelOne = auto()
    GardenGagLevelTwo = auto()
    GardenGagLevelThree = auto()
    GardenGagLevelFour = auto()
    GardenGagLevelFive = auto()
    GardenGagLevelSix = auto()
    GardenGagLevelSeven = auto()
    AnyGagLevelOne = auto()
    AnyGagLevelTwo = auto()
    AnyGagLevelThree = auto()
    AnyGagLevelFour = auto()
    AnyGagLevelFive = auto()
    AnyGagLevelSix = auto()
    AnyGagLevelSeven = auto()

    ### Gag Rules ###

    ToonUpOne   = auto()
    ToonUpTwo   = auto()
    ToonUpThree = auto()
    ToonUpFour  = auto()
    ToonUpFive  = auto()
    ToonUpSix   = auto()
    ToonUpSeven = auto()

    TrapOne   = auto()
    TrapTwo   = auto()
    TrapThree = auto()
    TrapFour  = auto()
    TrapFive  = auto()
    TrapSix   = auto()
    TrapSeven = auto()

    LureOne   = auto()
    LureTwo   = auto()
    LureThree = auto()
    LureFour  = auto()
    LureFive  = auto()
    LureSix   = auto()
    LureSeven = auto()

    SoundOne   = auto()
    SoundTwo   = auto()
    SoundThree = auto()
    SoundFour  = auto()
    SoundFive  = auto()
    SoundSix   = auto()
    SoundSeven = auto()

    ThrowOne   = auto()
    ThrowTwo   = auto()
    ThrowThree = auto()
    ThrowFour  = auto()
    ThrowFive  = auto()
    ThrowSix   = auto()
    ThrowSeven = auto()

    SquirtOne   = auto()
    SquirtTwo   = auto()
    SquirtThree = auto()
    SquirtFour  = auto()
    SquirtFive  = auto()
    SquirtSix   = auto()
    SquirtSeven = auto()

    DropOne   = auto()
    DropTwo   = auto()
    DropThree = auto()
    DropFour  = auto()
    DropFive  = auto()
    DropSix   = auto()
    DropSeven = auto()

    HasLevelOneOffenseGag = auto()
    HasLevelTwoOffenseGag = auto()
    HasLevelThreeOffenseGag = auto()
    HasLevelFourOffenseGag = auto()
    HasLevelFiveOffenseGag = auto()
    HasLevelSixOffenseGag = auto()
    HasLevelSevenOffenseGag = auto()
    HasLevelEightOffenseGag = auto()

    ### Fishing ###

    FishCatch   = auto()
    FishGenus  = auto()
    FishGallery = auto()

    ### General ###

    CanFightVP  = auto()
    CanFightCFO = auto()
    CanFightCJ  = auto()
    CanFightCEO = auto()
    CanJump     = auto()

    ### WIN CONDITION ###

    AllBossesDefeated = auto()
    AllFishCaught = auto()
    TaskedAllHoods = auto()
    GainedEnoughLaff = auto()
    MaxedAllGags = auto()
    CanReachBounties = auto()

    CanWinGame = auto()


class ItemRule(Enum):
    RestrictDisguises = auto()
