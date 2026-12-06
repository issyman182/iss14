#!/usr/bin/env python3
"""iss14: generates Resources/Maps/kepler.yml - "Kepler Station", a mid-size cross-shaped station.

Layout: a west-east promenade (arrivals at the west end, evac at the east end) crossed by a north-south spine
(command at the north end, engineering at the south end). The four quadrants hold service (NW), medical and
science (NE), supply and dorms (SW) and security (SE), each with a front row on the promenade, an inner hall and a
back row. A maintenance ring runs behind the back rows.

Rooms are rectangles with a small drawing each (see Tools/iss14_mapgen.py for what is derived from them). Run

    python Tools/iss14_gen_kepler.py

to rewrite the map after editing this file. The output is a normal map file, so it can be refined in the editor.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from iss14_mapgen import Gen, ROOT, step

# Default drawing legend. Border characters hang on / replace the wall, the rest stands on the floor.
BASE = {
    "W": "ReinforcedWindow", "D": "AirlockGlass", "M": "AirlockMaintLocked",
    "T": "Table", "R": "TableReinforced", "t": "TableWood", "g": "TableGlass", "=": "TableCounterWood",
    "-": "TableCounterMetal", "c": "ChairOfficeDark", "o": "ChairOfficeLight", "h": "Chair", "C": "ComfyChair",
    "w": "ChairWood", "P": "PottedPlantRandom", "x": "Rack", "B": ["Bed", "BedsheetSpawner"],
    "$": "ATM", "U": "DisposalUnit",
}


def office(locker, extra, spawn, pet=None):
    """Legend shared by the heads' offices."""
    return {"l": locker, "s": extra, "d": "DresserFilled", "1": spawn, "F": ["TableWood", "FaxMachineBase"],
            "L": ["TableWood", "LampGold"], "p": pet or "PottedPlantRandom"}


def build():
    g = Gen("Kepler Station", "Kepler")
    R = g.room

    # ============================================================================== corridors ==============
    hall = dict(kind="corridor", floor="FloorSteel")
    R("Promenade West", -44, -1, -23, 1, **hall, trim="#D4D4D496")
    R("Promenade Midwest", -22, -1, -2, 1, **hall, trim="#D4D4D496")
    R("Central Crossing", -1, -1, 1, 1, **hall, auto=False)
    R("Promenade Mideast", 2, -1, 22, 1, **hall, trim="#D4D4D496")
    R("Promenade East", 23, -1, 44, 1, **hall, trim="#D4D4D496")
    R("North Spine", -1, 2, 1, 25, **hall, trim="#334E6DC8")
    R("South Spine", -1, -25, 1, -2, **hall, trim="#EFB34196")

    R("Service Hall", -40, 12, -3, 13, **hall, dept="Service", trim="#9FED5896")
    R("Medical Hall", 3, 12, 21, 13, kind="corridor", floor="FloorWhite", dept="Medical", trim="#52B4E996")
    R("Science Hall", 23, 12, 40, 13, kind="corridor", floor="FloorWhite", dept="Science", trim="#D381C996")
    R("Cargo Hall", -40, -13, -20, -12, **hall, dept="Supply", trim="#A4610696")
    R("Dorm Hall", -18, -13, -3, -12, **hall, trim="#D4D4D496")
    R("Security Hall", 3, -13, 40, -12, kind="corridor", floor="FloorDark", dept="Security", trim="#DE3A3A96")

    maint = dict(kind="maint")
    R("Northwest Maintenance", -43, 24, -3, 25, **maint)
    R("West Maintenance", -43, 3, -42, 23, **maint)
    R("Northeast Maintenance", 3, 24, 43, 25, **maint)
    R("East Maintenance", 42, 3, 43, 23, **maint)
    R("Southeast Maintenance", 3, -25, 43, -24, **maint)
    R("Southeast Side Maintenance", 42, -23, 43, -3, **maint)
    R("Southwest Maintenance", -40, -25, -3, -24, **maint)
    R("Disposals", -18, -22, -11, -21, floor="FloorSteelCheckerDark", beacon="Disposals", camera=False, art="""
##########
#........#
#........#
###M######
""")
    R("Maintenance Storage", -9, -22, -3, -21, **maint, art="""
#########
#x.a.kxf#
#.......#
###M#####
""", legend={"k": "CrateFilledSpawner", "a": "ClosetMaintenanceFilledRandom", "f": "ClosetFireFilled",
             "x": ["Rack", "MaintenanceToolSpawner"]})

    # ============================================================================== arrivals / evac ========
    R("Arrivals", -54, -5, -45, 5, floor="FloorSteelMini", beacon="Arrivals", art="""
############
#cc.....vV.#
A..........#
#.........U#
#hh.....P..#
#...........
#...l..l....
#...........
#hh.....P..#
A..........#
#..........#
#$.....ef.m#
############
""", legend={"A": "AirlockExternalGlassShuttleArrivals", "c": "CryogenicSleepUnitSpawnerLateJoin",
             "v": "VendingMachineCola", "V": "VendingMachineSnack", "l": "SpawnPointLatejoin",
             "e": "ClosetEmergencyFilledRandom", "f": "ClosetFireFilled", "m": "VendingMachineClothing"})
    R("Evac", 45, -6, 54, 6, floor="FloorSteelMini", beacon="Evac", art="""
############
#P........P#
#..........X
#U.........#
#..........X
#..hh..hh..#
...........#
...........#
...........#
#..hh..hh..#
#..........X
#..........#
#..........X
#ef......vP#
############
""", legend={"X": "AirlockExternalGlassShuttleEmergencyLocked", "e": "ClosetEmergencyFilledRandom",
             "f": "ClosetFireFilled", "v": "VendingMachineCoffee"})

    # ============================================================================== NW: service ============
    R("Bar", -14, 3, -3, 10, floor="FloorWood", dept="Service", beacon="Bar", art="""
#####b########
#12Vk.....S..#
#.........p..#
#............#
#.=====r==...#
#.sssssss....D
H............#
#.wtw..wtw..J#
#P....m....qU#
##WWWW#D#WWWW#
""", legend={"b": "AirlockBarLocked", "1": "BoozeDispenser", "2": "SodaDispenser", "V": "VendingMachineBooze",
             "k": "LockerBoozeFilled", "S": "Sink", "p": "SpawnPointBartender", "s": "StoolBar",
             "r": ["TableCounterWood", "CashRegister"], "J": "Jukebox", "m": "SpawnPointMusician",
             "q": "SpawnPointServiceWorker",
             "H": ("COUNTER", "in", "WindoorBarKitchenLocked", "TableCounterMetal")})
    R("Kitchen", -21, 3, -16, 10, floor="FloorKitchen", dept="Service", beacon="Kitchen", art="""
####K###
#mgo.e.#
#......#
F.--..U#
#.--.p.#
#......#
#......#
#S....v#
#u....d#
###Q####
""", legend={"K": "AirlockKitchenLocked", "F": "AirlockFreezerKitchenHydroLocked",
             "m": ["TableCounterMetal", "KitchenMicrowave"], "g": ["TableCounterMetal", "KitchenReagentGrinder"],
             "o": "KitchenElectricGrill", "e": "ClosetChefFilled",
             "p": "SpawnPointChef", "S": "Sink", "v": "VendingMachineDinnerware", "u": "VendingMachineChefvend",
             "d": "VendingMachineCondiments",
             "Q": ("COUNTER", "out", "WindoorKitchenLocked", "TableCounterMetal")})
    R("Freezer", -25, 7, -23, 10, floor="FloorFreezer", dept="Service", vents=0, art="""
#####
#lsl#
#...#
#...#
#l.l#
#####
""", legend={"l": "LockerFreezer", "s": "KitchenSpike"})
    R("Janitor's Closet", -25, 3, -23, 5, floor="FloorSteelCheckerDark", dept="Service", beacon="JanitorsCloset",
      art="""
#####
#jmv#
#..p#
#b.S#
##J##
""", legend={"j": "ClosetJanitorFilled", "m": "JanitorialTrolley", "v": "VendingMachineJaniDrobe",
             "p": "SpawnPointJanitor", "b": "MopBucket", "S": "Sink", "J": "AirlockJanitorLocked"})
    R("Hydroponics", -34, 3, -27, 10, floor="FloorSteelLime", dept="Service", beacon="Botany", art="""
#####Y####
#sn.e..lw#
#........#
#.hh..hh.#
#.hh..hh.#
#...p....#
#.hh..hh.#
#.hh..hh.#
#.......U#
###Q#y####
""", legend={"Y": "AirlockHydroponicsLocked", "y": "AirlockHydroGlassLocked", "s": "VendingMachineSeeds",
             "n": "VendingMachineNutri", "e": "SeedExtractor", "l": "LockerBotanistFilled",
             "w": "WaterTankHighCapacity", "h": "hydroponicsTray", "p": "SpawnPointBotanist",
             "Q": ("COUNTER", "out", "WindoorHydroponicsLocked", "TableCounterMetal")})
    R("Tool Storage", -40, 3, -36, 10, floor="FloorSteelMini", beacon="ToolRoom", art="""
#######
#xx.yv#
#.....#
#1...a#
#2...f#
M.....#
#3...k#
#4...u#
#.....#
###D###
""", legend={"x": ["Rack", "MaintenanceToolSpawner"], "y": "VendingMachineYouTool", "v": "VendingMachineVendomat",
             "1": ["Table", "ToolboxMechanicalFilled"], "2": ["Table", "ToolboxElectricalFilled"],
             "3": ["Table", "ClothingHandsGlovesColorYellow"], "4": ["Table", "FlashlightLantern"],
             "a": "ClosetEmergencyFilledRandom", "f": "ClosetFireFilled", "k": "WeldingFuelTankFull",
             "u": "WaterTankFull"})

    R("Lounge", -14, 15, -3, 22, floor="FloorArcadeBlue", dept="Service", art="""
#######M######
#aa.S.S.S..vU#
#............#
#..CtC..CtC..#
#............#
#.e........$.#
#..CtC..CtC..#
#............#
#P....q.....P#
#######D######
""", legend={"a": "RandomArcade", "S": "SlotMachine", "v": "VendingMachineGames", "e": "ChipExchanger",
             "q": "SpawnPointPassenger"})
    R("Library", -23, 15, -16, 22, floor="FloorWood", dept="Service", beacon="Library", art="""
##########
#bbbb.bbb#
#........#
#.wttw...#
#.wttw...#
#........#
#b.gc.l..#
#b......P#
#b......v#
####D#####
""", legend={"b": "BookshelfFilled", "g": "ComputerSurveillanceWirelessCameraMonitor",
             "l": "SpawnPointLibrarian", "v": "VendingMachineCoffee"})
    R("Chapel", -32, 15, -25, 22, floor="FloorDark", dept="Service", beacon="Chapel", art="""
#####M####
#k..aa..c#
#........#
#.hh..hh.#
#.hh..hh.#
#.hh..hh.#
#........#
#P..p...v#
#........#
#####D####
""", legend={"k": "WardrobeChapelFilled", "a": "AltarSpawner", "c": "Crematorium", "h": "ChairWood@N",
             "p": "SpawnPointChaplain", "v": "VendingMachineChapel"})
    R("Theatre", -40, 15, -34, 22, floor="FloorWood", dept="Service", beacon="Theater", art="""
#########
#v....ik#
#.1.2.3.#
#.......#
#.......#
M.hhhhh.#
#.hhhhh.#
#.......#
#P.....P#
####D####
""", legend={"v": "VendingMachineTheater", "i": "PianoInstrument",
             "k": "LockerFreezer", "1": "SpawnPointClown", "2": "SpawnPointMime", "3": "SpawnPointPassenger",
             "h": "Chair@N"})

    # ============================================================================== NE: medical ============
    med = dict(floor="FloorWhite", dept="Medical")
    R("Medbay", 3, 3, 14, 10, **med, beacon="Medbay", art="""
######m#######
#vVlL.....sSU#
#............#
#.b.b.b...y..#
#............#
N.....12.....n
#.TT......b..#
#.o3......b..#
#....k.h.h.hP#
##Q###N##WWW##
""", legend={"m": "AirlockMedicalLocked", "N": "AirlockMedicalGlassLocked", "n": "AirlockChemistryLocked",
             "v": "VendingMachineMedical", "V": "VendingMachineMediDrobe", "l": "LockerMedicalFilled",
             "L": "LockerMedicineFilled", "s": "MedicalScanner", "S": "StasisBed", "b": "MedicalBed",
             "y": "MedicalTechFab", "1": "SpawnPointMedicalDoctor", "2": "SpawnPointMedicalIntern",
             "3": "SpawnPointParamedic", "k": "ComputerCrewMonitoring",
             "T": ["Table", "MedkitFilled"],
             "Q": ("COUNTER", "out", "WindoorMedicalLocked", "TableReinforced")})
    R("Chemistry", 16, 3, 21, 10, **med, beacon="Chemistry", art="""
###n####
#dm..lv#
#......#
#.12.p.#
#......#
#......#
#h....S#
#g....e#
#.....U#
###Q####
""", legend={"n": "AirlockChemistryLocked", "d": "ChemDispenser", "m": "ChemMaster", "l": "LockerChemistryFilled",
             "v": "VendingMachineChemicals", "1": ["Table", "LargeBeaker"], "2": ["Table", "BoxBeaker"],
             "p": "SpawnPointChemist", "h": ["Table", "ChemistryHotplate"], "S": "Sink",
             "g": ["Table", "KitchenReagentGrinder"], "e": "MachineElectrolysisUnit",
             "Q": ("COUNTER", "out", "WindoorChemistryLocked", "TableReinforced")})
    R("Chief Medical Officer", 3, 15, 7, 22, floor="FloorWhiteMini", dept="Medical", beacon="CMORoom", art="""
#######
#lsB.d#
#.....#
#.....#
#.tL..#
#.c1..#
#.....#
#F...k#
#p....#
###X###
""", legend={**office("LockerChiefMedicalOfficerFilledHardsuit", "SuitStorageCMO", "SpawnPointChiefMedicalOfficer",
                      "SpawnMobCatRuntime"),
             "X": "AirlockChiefMedicalOfficerLocked", "c": "ChairOfficeLight", "k": "ComputerCargoOrdersMedical"})
    R("Surgery", 9, 15, 14, 22, **med, beacon="Surgery", art="""
########
#lv..S.#
#......#
#..o...#
#......#
#1....b#
#2....b#
#......#
#......#
###m####
""", legend={"m": "AirlockMedicalLocked", "l": "LockerMedicalFilled", "v": "VendingMachineMedical", "S": "Sink",
             "o": "OperatingTable", "1": "CrateMedicalSurgery", "2": ["Table", "BoxLatexGloves"],
             "b": "MedicalBed"})
    R("Morgue", 16, 15, 21, 22, floor="FloorDark", dept="Medical", beacon="Morgue", art="""
###X####
#m....m#
#m....m#
#m....m#
#......#
#.TT...#
#......#
#k....P#
#......#
###G####
""", legend={"X": "AirlockMedicalMorgueMaintLocked", "G": "AirlockMedicalMorgueLocked", "m": "Morgue",
             "k": "Crematorium"})

    # ============================================================================== NE: science ============
    sci = dict(floor="FloorWhite", dept="Science")
    R("Research and Development", 23, 3, 32, 10, **sci, beacon="RND", art="""
#####s######
#pic..aA.vl#
#..........#
#.TT..12...#
#..........#
#..........r
#.34....k..#
#..........#
#.........U#
###Q#S######
""", legend={"s": "AirlockScienceLocked", "S": "AirlockScienceGlassLocked", "r": "AirlockScienceGlassLocked",
             "p": "Protolathe", "i": "CircuitImprinter", "c": "ComputerResearchAndDevelopment", "a": "Autolathe",
             "A": "ComputerTechnologyDiskTerminal", "v": "VendingMachineSciDrobe", "l": "LockerScienceFilled",
             "1": "SpawnPointScientist", "2": "SpawnPointResearchAssistant",
             "3": ["Table", "ToolboxMechanicalFilled"], "4": ["Table", "Multitool"], "k": "TaskBoardScience",
             "Q": ("COUNTER", "out", "WindoorScienceLocked", "TableReinforced")})
    R("Robotics", 34, 3, 40, 10, floor="FloorSteelMini", dept="Science", beacon="Robotics", art="""
####s####
#ef..vw.#
#.......#
#.TT.1..#
#.......#
#.......M
#.o..k..#
#.......#
#b.....b#
#########
""", legend={"s": "AirlockScienceLocked", "M": "AirlockMaintRnDLocked", "e": "ExosuitFabricator", "f": "Autolathe",
             "v": "VendingMachineRobotics", "w": "VendingMachineRoboDrobe", "1": "SpawnPointBorg",
             "o": "OperatingTable", "k": "ComputerRoboticsControl", "b": "BorgCharger"})
    R("Research Director", 23, 15, 27, 22, floor="FloorWhiteMini", dept="Science", beacon="RDRoom", art="""
#######
#lsB.d#
#.....#
#.....#
#.tL..#
#.c1..#
#.....#
#F...k#
#p...S#
###r###
""", legend={**office("LockerResearchDirectorFilledHardsuit", "SuitStorageRD", "SpawnPointResearchDirector",
                      "SpawnMobSmile"),
             "r": "AirlockResearchDirectorLocked", "k": "ComputerCargoOrdersScience",
             "S": "ResearchAndDevelopmentServer"})
    R("Xenoarchaeology", 29, 15, 34, 22, **sci, beacon="ArtifactLab", art="""
########
#a....A#
#......#
#..x...#
#......#
#1....k#
#2.....#
#......#
#......#
###s####
""", legend={"s": "AirlockScienceLocked", "a": "MachineArtifactAnalyzer", "A": "ComputerAnalysisConsole",
             "x": "RandomArtifactSpawner", "1": ["Table", "NodeScanner"], "2": ["Table", "AnomalyScanner"],
             "k": "CrateArtifactContainer"})
    R("Anomaly Lab", 36, 15, 40, 22, floor="FloorDark", dept="Science", beacon="AnomalyGenerator", art="""
#######
#v...v#
#.....#
#..G..#
#.....#
#a...a#
#.....#
#1....#
#.....#
###s###
""", legend={"s": "AirlockScienceLocked", "v": "MachineAnomalyVessel", "G": "MachineAnomalyGenerator",
             "a": "MachineAPE", "1": ["Table", "AnomalyScanner"]})

    # ============================================================================== SW: supply =============
    sup = dict(floor="FloorSteel", dept="Supply")
    R("Cargo Lobby", -12, -10, -3, -3, **sup, beacon="CargoReception", art="""
#####D######
#h.h.....P.#
#..........#
Q..........#
Q..........D
#..........#
#m.........#
#..........#
#P..hhh...$#
############
""", legend={"m": "VendingMachineCigs", "h": "Chair",
             "Q": ("COUNTER", "in", "WindoorCargoLocked", "TableReinforced")})
    R("Cargo Office", -24, -10, -14, -3, **sup, beacon="Supply", art="""
######G######
#ab.......1.#
#.........2.#
#..34.......#
q...........#
#...........#
#.TT....xx..#
#...........#
#v.k.f....yU#
#####C#######
""", legend={"G": "AirlockCargoGlassLocked", "C": "AirlockCargoLocked", "q": "AirlockQuartermasterLocked",
             "a": "ComputerCargoOrders", "b": "ComputerCargoBounty", "1": ["Table", "HandLabeler"],
             "2": ["Table", "AppraisalTool"], "3": "SpawnPointCargoTechnician", "4": "SpawnPointCargoTechnician",
             "v": "VendingMachineCargoDrobe", "k": "TaskBoardCargo", "f": "ComputerFundingAllocation",
             "y": "Autolathe"})
    R("Quartermaster", -31, -10, -26, -3, floor="FloorCarpetOffice", dept="Supply", beacon="QMRoom", art="""
########
#lB..d.#
#......#
#.tL...#
#.c1...#
#......#
#F....k#
#......#
#p.....#
########
""", legend={**office("LockerQuarterMasterFilled", "PottedPlantRandom", "SpawnPointQuartermaster"),
             "k": "ComputerCargoOrders"})
    R("Salvage", -40, -10, -33, -3, **sup, beacon="Salvage", art="""
##########
#lls.v..m#
#.......k#
#..12....#
#........#
E........#
#.TT...o.#
#......x.#
#........#
####S#####
""", legend={"l": "LockerSalvageSpecialistFilledHardsuit", "s": "SuitStorageSalv", "v": "VendingMachineSalvage",
             "m": "SalvageMagnet", "k": "ComputerSalvageExpedition", "1": "SpawnPointSalvageSpecialist",
             "2": "SpawnPointSalvageSpecialist", "E": "AirlockSalvageGlassLocked", "o": "OreProcessor",
             "S": "AirlockSalvageLocked"})
    R("Salvage Airlock", -43, -7, -42, -7, kind="airlock", dept="Supply", floor="Plating")
    R("Cargo Bay", -40, -22, -29, -15, **sup, beacon="CargoBay", art="""
######C#######
#c.........xx#
#............#
#.pppp.......#
K.pppp.......w
#............#
K.pppp...kk..#
#.pppp...kk..#
#t...........#
######M#######
""", legend={"C": "AirlockCargoGlassLocked", "w": "AirlockCargoLocked", "M": "AirlockMaintCargoLocked",
             "K": "AirlockExternalGlassShuttleCargo", "c": "ComputerShuttleCargo", "p": "CargoPallet",
             "k": "CrateEmptySpawner", "t": "CargoTelepad"})
    R("Warehouse", -27, -22, -20, -15, floor="FloorSteelMini", dept="Supply", art="""
####C#####
#xx..xx.x#
#........#
#.kk..kk.#
#........#
#.kk..kk.#
#........#
#f.....m.#
#xx...xx.#
##########
""", legend={"C": "AirlockCargoLocked", "k": "CrateFilledSpawner", "f": "WeldingFuelTankFull",
             "m": "MachineMaterialSilo", "x": ["Rack", "MaintenanceFluffSpawner"]})
    dorm = """
##D##
#...#
#B.d#
#...#
#tc.#
#..l#
#####
"""
    for i, x in enumerate((-18, -14, -10)):
        R(f"Dorm {i + 1}", x, -19, x + 2, -15, floor="FloorCarpetOffice", art=dorm, camera=False,
          beacon="Dorms" if i == 1 else None,
          legend={"D": "Airlock", "d": "DresserFilled", "l": "WardrobeMixedFilled"})
    R("Washroom", -6, -19, -3, -15, floor="FloorWhiteMini", camera=False, art="""
##D###
#....#
#s..o#
#s..o#
#....#
#m..o#
######
""", legend={"D": "Airlock", "s": "Sink", "o": "ToiletEmpty", "m": "VendingMachineSustenance"})

    # ============================================================================== SE: security ===========
    sec = dict(floor="FloorDark", dept="Security")
    R("Security Lobby", 3, -10, 8, -3, floor="FloorSteel", dept="Security", beacon="SecurityCheckpoint", art="""
###D####
#h....P#
#h.....#
#......Q
#......Q
#h.....#
#h.....#
#......#
#$....f#
########
""", legend={"f": "FineTerminal", "Q": ("COUNTER", "in", "WindoorSecurityLocked", "TableReinforced")})
    R("Security Office", 10, -10, 19, -3, **sec, beacon="Security", art="""
############
#lll.vV.aAU#
#..........#
#..12......#
#..........#
#..hhhh....#
S..TTTT....#
#..hhhh...rb
#k...3.....#
#####S######
""", legend={"S": "AirlockSecurityGlassLocked", "b": "AirlockBrigGlassLocked", "l": "LockerSecurityFilled",
             "v": "VendingMachineSec", "V": "VendingMachineSecDrobe", "a": "ComputerCriminalRecords",
             "A": "ComputerSurveillanceCameraMonitor", "1": "SpawnPointSecurityOfficer",
             "2": "SpawnPointSecurityOfficer", "3": "SpawnPointSecurityCadet",
             "r": ["Table", "WeaponCapacitorRecharger"], "k": "TaskBoardSecurity"})
    R("Brig", 21, -10, 32, -8, **sec, beacon="Brig", art="""
##b###b###b###
#............#
#............#
#l..........w#
#####S########
""", legend={"b": "AirlockBrigGlassLocked", "S": "AirlockSecurityGlassLocked", "l": "LockerEvidence",
             "w": "WardrobePrisonFilled"})
    cell = {"o": "ToiletEmpty", "B": ["Bed", "BedsheetOrange"]}
    R("Cell 1", 21, -6, 23, -3, **sec, camera=False, legend=cell, art="""
#WWW#
#B.o#
#...#
#...#
#...#
#####
""")
    R("Cell 2", 25, -6, 27, -3, **sec, camera=False, legend=cell, art="""
#WWW#
#B.o#
#...#
#...#
#...#
#####
""")
    R("Cell 3", 29, -6, 32, -3, **sec, camera=False, legend=cell, art="""
#WWWW#
#B..o#
#....#
#....#
#....#
######
""")
    R("Detective", 34, -10, 40, -3, floor="FloorWood", dept="Security", beacon="DetectiveRoom", art="""
####d####
#l.....f#
#.......#
#..tL...#
#..c1...M
#.......#
#k.....v#
#.......#
#P......#
####d####
""", legend={"d": "AirlockDetectiveLocked", "M": "AirlockMaintDetectiveLocked", "l": "LockerDetectiveFilled",
             "f": "filingCabinetRandom", "L": ["TableWood", "LampGold"], "1": "SpawnPointDetective",
             "k": "ComputerCriminalRecords", "v": "VendingMachineDetDrobe"})
    R("Law Office", 3, -22, 8, -15, floor="FloorWood", dept="Security", beacon="LawOffice", art="""
########
#f....b#
#......#
#.tl...#
L.c1...#
#......#
#h.h...#
#.....P#
#......#
########
""", legend={"L": "AirlockLawyerLocked", "f": "filingCabinetRandom", "b": "BookshelfFilled",
             "1": "SpawnPointLawyer", "l": ["TableWood", "LampGold"]})
    R("Interrogation", 10, -22, 13, -15, **sec, art="""
##S###
#....#
#.h..#
#.T..#
#.h..#
#....#
#....#
#....#
#....#
######
""", legend={"S": "AirlockSecurityLocked", "h": "Chair"})
    R("Warden's Office", 15, -22, 20, -15, **sec, beacon="WardensOffice", art="""
###S####
#l..kK.#
#......#
#.tL...#
#.c1...a
#......#
#......#
#P.....#
#......#
########
""", legend={"S": "AirlockSecurityLocked", "a": "AirlockArmoryLocked", "l": "LockerWardenFilledHardsuit",
             "k": "ComputerCriminalRecords", "K": "ComputerSurveillanceCameraMonitor",
             "L": ["TableWood", "LampGold"], "1": "SpawnPointWarden"})
    R("Armory", 22, -22, 27, -15, **sec, secure=True, beacon="Armory", art="""
########
#12..ss#
#......#
#......#
#......#
#......#
#xx..xx#
#......#
#L....r#
########
""", legend={"1": "GunSafeDisabler", "2": "GunSafeShotgunKammerer", "s": "SuitStorageSec",
             "L": "ClosetL3SecurityFilled", "r": ["Table", "WeaponCapacitorRecharger"],
             "x": ["Rack", "BoxHandcuff"]})
    R("Head of Security", 29, -22, 33, -15, floor="FloorCarpetOffice", dept="Security", beacon="HOSRoom", art="""
###H###
#lsB.d#
#.....#
#.tL..#
#.c1..#
#.....#
#F...k#
#.....#
#p....#
#######
""", legend={**office("LockerHeadOfSecurityFilledHardsuit", "SuitStorageHOS", "SpawnPointHeadOfSecurity",
                      "SpawnMobShiva"),
             "H": "AirlockHeadOfSecurityLocked", "k": "ComputerCargoOrdersSecurity"})
    R("Security Lockers", 35, -22, 40, -15, **sec, art="""
###S####
#ll..ll#
#......#
#......#
#.TT...#
#......#
#e....e#
#......#
#P.....#
########
""", legend={"S": "AirlockSecurityLocked", "l": "LockerSecurityFilled", "e": "LockerEvidence"})

    # ============================================================================== command ================
    cmd = dict(floor="FloorDark", dept="Command")
    R("Command Lobby", -6, 27, 6, 29, kind="corridor", floor="FloorDark", dept="Command", trim="#334E6DC8", art="""
#######B#######
#P...........P#
E.............Q
#hh.........h.H
#######D#######
""", legend={"B": "AirlockCommandGlassLocked", "E": "AirlockEVAGlassLocked", "H": "AirlockHeadOfPersonnelLocked",
             "Q": ("COUNTER", "in", "WindoorHeadOfPersonnelLocked", "TableReinforced")})
    R("Head of Personnel", 8, 27, 13, 33, floor="FloorCarpetOffice", dept="Command", beacon="HOPOffice", art="""
########
#lB..d.#
#......#
#.....F#
#......#
#.i....#
#c1...k#
#.....p#
########
""", legend={**office("LockerHeadOfPersonnelFilled", "PottedPlantRandom", "SpawnPointHeadOfPersonnel",
                      "SpawnMobCorgi"),
             "i": "ComputerId", "k": "ComputerCargoOrdersService"})
    R("EVA Storage", -13, 27, -8, 33, floor="FloorSteelMini", dept="Command", beacon="EVAStorage", art="""
########
#ss.ss.#
#......#
#j....t#
#......#
#x....x#
#......#
#x....P#
########
""", legend={"s": "SuitStorageEVA", "j": ["Table", "JetpackMiniFilled"], "t": "VendingMachineTankDispenserEVA",
             "x": ["Rack", "ClothingShoesBootsMag"]})
    R("Bridge", -6, 31, 6, 38, **cmd, secure=True, beacon="Bridge", art="""
###WWWWWWWWW###
#abd.efmni.jkl#
#ccc.ccccc.ccc#
K.............V
#.............#
#...GGGGGGG...#
#...hhh1hhh...#
#............U#
#F...........P#
###############
""", legend={"K": "AirlockCaptainLocked", "V": "AirlockVaultLocked", "a": "ComputerAlert",
             "b": "ComputerCrewMonitoring", "d": "ComputerStationRecords", "e": "ComputerShuttle",
             "f": "ComputerComms", "G": "TableGlass", "h": "ChairOfficeDark@N", "m": "ComputerPowerMonitoring",
             "n": "ComputerRadar",
             "i": "ComputerSurveillanceCameraMonitor", "j": "ComputerCargoOrders", "k": "ComputerId",
             "l": "ComputerEmergencyShuttle", "c": "ChairOfficeDark@N", "1": ["ChairOfficeDark@N", "SpawnPointCaptain"],
             "F": ["TableGlass", "FaxMachineCaptain"]})
    R("Captain's Quarters", -13, 35, -8, 39, floor="FloorWood", dept="Command", beacon="CaptainsQuarters", art="""
########
#lsB.d.#
#......#
#.tL...#
#.c....#
#P...p.#
########
""", legend=office("LockerCaptainFilledHardsuit", "SuitStorageCaptain", "SpawnPointCaptain", "SpawnMobFoxRenault"))
    R("Vault", 8, 35, 13, 39, floor="FloorSteelMini", dept="Command", secure=True, beacon="Vault", art="""
########
#n....1#
#......#
#..f...#
#......#
#2....3#
########
""", legend={"n": "NuclearBomb", "f": "LockerFreezerVaultFilled", "1": ["Table", "IngotGold"],
             "2": ["Rack", "SpaceCash1000"], "3": ["Rack", "IngotSilver"]})

    # ============================================================================== engineering ============
    eng = dict(floor="FloorSteel", dept="Engineering")
    R("Engineering", -8, -34, 8, -27, **eng, beacon="Engineering", art="""
#########E#########
#lll.ss..........v#
#................y#
#..TT.........12..c
A..TT.........3...#
#................U#
#..xx.....45......#
#.................e
#wf....k.....a...P#
#########e#########
""", legend={"E": "AirlockEngineeringGlassLocked", "e": "AirlockEngineeringLocked",
             "c": "AirlockChiefEngineerLocked", "A": "AirlockAtmosphericsGlassLocked",
             "l": "LockerEngineerFilledHardsuit", "s": "SuitStorageEngi", "v": "VendingMachineEngivend",
             "y": "VendingMachineYouTool", "1": "SpawnPointStationEngineer", "2": "SpawnPointStationEngineer",
             "3": "SpawnPointTechnicalAssistant", "x": ["Rack", "SheetSteel"],
             "4": ["Table", "ToolboxElectricalFilled"], "5": ["Table", "ClothingHandsGlovesColorYellow"],
             "w": "WeldingFuelTankFull", "f": "WaterTankFull", "k": "TaskBoardEngineering", "a": "Autolathe",
             "T": ["Table", "RandomBoard"]})
    R("Chief Engineer", 10, -31, 15, -27, floor="FloorCarpetOffice", dept="Engineering", beacon="CERoom", art="""
########
#lsB.d.#
#......#
#.tL...#
#.c1...#
#p....k#
########
""", legend={**office("LockerChiefEngineerFilledHardsuit", "SuitStorageCE", "SpawnPointChiefEngineer"),
             "k": "ComputerCargoOrdersEngineering"})
    R("Tech Storage", 10, -37, 16, -33, floor="FloorSteelMini", dept="Engineering", beacon="TechVault", art="""
#########
#.xx.xxx#
#.......#
#.xx.xx.t
#.......#
#.xx.xxv#
#########
""", legend={"x": ["Rack", "RandomBoard"], "t": "AirlockCommandLocked", "v": "VendingMachineTankDispenserEVA"})
    R("Telecomms", 18, -37, 23, -33, floor="FloorDark", dept="Engineering", secure=True, beacon="Telecoms", art="""
########
#tm.123#
#......#
#......#
#......#
#45678.#
########
""", legend={"t": "TelecomServerFilled", "m": "CrewMonitoringServer",
             "1": "SurveillanceCameraRouterGeneral", "2": "SurveillanceCameraRouterCommand",
             "3": "SurveillanceCameraRouterEngineering", "4": "SurveillanceCameraRouterMedical",
             "5": "SurveillanceCameraRouterScience", "6": "SurveillanceCameraRouterSecurity",
             "7": "SurveillanceCameraRouterService", "8": "SurveillanceCameraRouterSupply"})
    R("Power Room", -8, -42, 8, -36, floor="FloorTechMaint2", dept="Engineering", secure=True, beacon="PowerBank",
      art="""
###################
#.....p...........#
#.................#
#.................#
#.................#
#.................e
#.................#
#.................#
###################
""", legend={"e": "AirlockEngineeringLocked", "p": "ComputerPowerMonitoring"})
    R("Antimatter Engine", 10, -44, 15, -39, floor="FloorTechMaint2", dept="Engineering", secure=True, beacon="AME",
      art="""
########
#j....r#
#......#
#......G
#......#
#......#
#......#
########
""", legend={"j": "CrateEngineeringAMEJar", "r": "ClosetRadiationSuitFilled", "G": "AirlockEngineeringLocked"})
    R("Gravity Generator", 17, -44, 22, -39, floor="FloorTechMaint2", dept="Engineering", secure=True,
      beacon="GravGen", art="""
########
#......#
#......#
#......S
#......#
#......#
#c.....#
########
""", legend={"S": "AirlockExternalGlassEngineeringLocked", "c": "ComputerSolarControl"})
    R("Solar Airlock", 24, -41, 25, -41, kind="airlock", dept="Engineering", floor="Plating")
    R("Atmospherics", -22, -38, -10, -27, floor="FloorTechMaint2", dept="Engineering", beacon="Atmospherics", art="""
###############
#lls.v.......k#
#.............#
#..12.........#
#.............#
#aa...........#
#on...........#
#.............#
#.............#
#.............#
#.............#
#.............#
#.............#
###############
""", legend={"l": "LockerAtmosphericsFilledHardsuit", "s": "SuitStorageAtmos", "v": "VendingMachineAtmosDrobe",
             "k": "ComputerAtmosMonitoring", "1": "SpawnPointAtmos", "2": "SpawnPointAtmos", "a": "AirCanister",
             "o": "OxygenCanister", "n": "NitrogenCanister"})
    chamber = dict(kind="chamber", secure=True, air=False, auto=False, floor="FloorReinforced")
    R("Nitrogen Chamber", -22, -42, -20, -40, **chamber)
    R("Oxygen Chamber", -18, -42, -16, -40, **chamber)

    g.furnish(BASE)

    # ============================================================================== doors by coordinate =====
    D = g.door
    for x, y in ((-43, 2), (43, 2), (43, -2), (-2, 24), (2, 24), (-2, -24), (2, -24), (-41, 12), (41, 12),
                 (41, -12)):
        if (x, y) not in g.doors:
            D(x, y, "AirlockMaintLocked")
    D(-2, 12, "AirlockGlass"); D(-2, -12, "AirlockGlass")
    D(2, 12, "AirlockMedicalGlassLocked"); D(2, -12, "AirlockSecurityGlassLocked")
    D(-19, -12, "AirlockCargoLocked")
    D(22, 12, "AirlockMedicalScienceLocked")
    D(-44, -7, "AirlockExternalGlassCargoLocked")
    D(26, -41, "AirlockExternalGlassEngineeringLocked")
    # windows: lounges look out, the gas chambers can be watched from atmos
    g.window(-55, -1, -55, 1); g.window(-52, 6, -47, 6); g.window(-52, -6, -47, -6)
    g.window(55, -1, 55, 1); g.window(47, 7, 52, 7); g.window(47, -7, 52, -7)
    g.window(-22, -39, -20, -39, proto="ReinforcedPlasmaWindow"); g.window(-18, -39, -16, -39, "ReinforcedPlasmaWindow")
    # corridor sections close off separately
    for x in (-23, -2, 2, 23):
        g.firelocks(x, -1, x, 1)
    g.firelocks(-1, 2, 1, 2); g.firelocks(-1, -2, 1, -2); g.firelocks(-1, 23, 1, 23); g.firelocks(-1, -23, 1, -23)
    g.firelocks(-44, -1, -44, 1); g.firelocks(44, -1, 44, 1)

    signs = [((-8, 2), "S", "SignBar"), ((-19, 2), "S", "SignKitchen"), ((-24, 2), "S", "SignJanitor"),
             ((-30, 2), "S", "SignHydro1"), ((-38, 2), "S", "SignToolStorage"), ((8, 2), "S", "SignMedical"),
             ((18, 2), "S", "SignChem"), ((27, 2), "S", "SignRND"), ((37, 11), "N", "SignRobo"),
             ((-8, -2), "N", "SignCargo"), ((5, -2), "N", "SignSecurity"), ((37, -2), "N", "SignDetective"),
             ((2, -18), "W", "SignLawyer"), ((0, 26), "S", "SignBridge"), ((0, -26), "N", "SignEngineering"),
             ((-9, -30), "E", "SignAtmos"), ((-7, 28), "E", "SignEVA"), ((7, 36), "W", "SignVault"),
             ((21, -18), "W", "SignArmory"), ((-20, 14), "S", "SignLibrary"), ((-28, 14), "S", "SignChapel"),
             ((-37, 14), "S", "SignTheater"), ((-8, 14), "S", "SignArcade"), ((11, 14), "S", "SignSurgery"),
             ((18, 14), "S", "SignMorgue"), ((38, 14), "S", "SignAnomaly"), ((31, 14), "S", "SignScience"),
             ((-35, -14), "N", "SignCargoDock"), ((-37, -11), "S", "SignSalvage"), ((-5, -14), "N", "SignRestroom"),
             ((11, -14), "N", "SignInterrogation"), ((17, -35), "W", "SignTelecomms"), ((16, -41), "W", "SignGravity"),
             ((0, -35), "N", "SignElectricalMed"), ((9, -40), "W", "SignRadiationMed"),
             ((-16, -23), "S", "SignDisposalSpace"), ((8, 2), "S", "StationMap"), ((-8, -2), "N", "StationMap"),
             ((0, 26), "S", "StationMap")]
    for door, towards, proto in signs:
        g.sign(proto, door, towards)
    g.mount("StationMap", (-46, 6), "S"); g.mount("StationMap", (46, 7), "S")
    # brig cells: a timer beside each cell door closes it and lets the prisoner out when it runs down
    for i, door in enumerate(((22, -7), (26, -7), (30, -7))):
        timer = g.sign("BrigTimer", door, "S", comps=f"    - type: SignalTimer\n      label: cell {i + 1}\n")
        g.after_doors.append(lambda timer=timer, door=door: g.link(
            timer, [g.door_ents[door]], [("Start", "Close"), ("Timer", "AutoClose"), ("Timer", "Open")]))

    power_and_atmos(g)
    dressing(g)
    g.finish()
    return g


def power_and_atmos(g):
    A = g.add
    hvgen, hv, hvsol = g.cables["hvgen"], g.cables["hv"], g.cables["hvsol"]
    # ---- power room: generators -> bus -> terminals | SMES -> output bus
    for x in range(-7, 1):
        A("GeneratorBasic15kW", x, -42)
        hvgen.add((x, -42))
    for x in range(-7, 12):
        hvgen.add((x, -41))
    for x in (3, 5, 7):
        hvgen.update({(x, -40), (x, -39)})
        A("CableTerminal", x, -39, "N", block=False)
        A("SMESBasic", x, -38, name="main SMES")
        hv.update({(x, -38), (x, -37)})
        g._smes_tiles.update({(x, -38), (x, -39)})
    hv.update({(4, -37), (6, -37)})
    g.hv_root = (5, -37)
    A("SubstationBasic", -7, -37, name="engineering substation")
    g.substations.append(((-7, -37), "engineering"))
    A("WeldingFuelTankFull", -7, -39); A("PortableGeneratorPacman", -5, -39); A("PortableGeneratorSuperPacman", -4, -39)
    # ---- antimatter engine: prebuilt core, engineers add the fuel jar
    for x in range(12, 15):
        for y in range(-44, -41):
            A("AmeShielding", x, y)
    A("AmeController", 11, -43)
    hvgen.update({(11, -43), (11, -42)})
    # ---- gravity
    A("GravityGenerator", 19, -42)
    for x in range(18, 21):
        for y in range(-43, -40):
            g.blocked[(x, y)] = "GravityGenerator"
    # ---- solars: array east of the airlock, own SMES feeding the generator bus
    for x in range(27, 42):
        g.lattice(x, -41, x, -41, "Plating")
        A("Catwalk", x, -41, block=False)
    for x in range(28, 41):
        for y in range(-46, -36):
            if y != -41:
                g.lattice(x, y, x, y)
                A("SolarPanel" if x % 2 == 0 and abs(y + 41) >= 2 else "Catwalk", x, y, block=False)
            hvsol.add((x, y))
    hvsol.update({(26, -41), (27, -41), (41, -41)})
    A("SolarTracker", 41, -41)
    for x in range(22, 26):
        hvsol.add((x, -41))
    hvsol.update({(22, -42), (22, -43)})
    A("CableTerminal", 22, -43, "S", block=False)
    A("SMESBasic", 22, -44, name="solar SMES")
    g._smes_tiles.update({(22, -43), (22, -44)})
    for x in range(12, 23):
        hvgen.add((x, -45))                # under the south wall back to the generator bus
    hvgen.update({(22, -44), (11, -45), (11, -44)})
    # ---- atmos supply: miners -> passive vents -> mixer -> pump -> distro
    g.net("n2", 0, "#DE3A3AFF"); g.net("o2", 0, "#3AB5DEFF"); g.net("mix", 0, "#03FCD3FF")
    g.net("wasteout", 1, "#990000FF")
    for (x0, marker, miner) in ((-22, "AtmosFixNitrogenMarker", "GasMinerNitrogenStation"),
                                (-18, "AtmosFixOxygenMarker", "GasMinerOxygenStation")):
        for x in range(x0, x0 + 3):
            for y in range(-42, -39):
                g.fix_gas[(x, y)] = marker
        A(miner, x0 + 1, -41, block=False)
    g.pipe_device("GasPassiveVent", -21, -40, "N", {"N": "n2"}, block=False)
    g.pipe_run("n2", (-21, -39), (-21, -36), (-18, -36))
    g.pipe_device("GasPassiveVent", -17, -40, "N", {"N": "o2"}, block=False)
    g.pipe_run("o2", (-17, -39), (-17, -37))
    g.pipe_device("GasMixerFlipped", -17, -36, None, {"S": "o2", "W": "n2", "N": "mix"}, name="air mixer", comps=(
        "    - type: GasMixer\n      inletOneConcentration: 0.21\n      inletTwoConcentration: 0.79\n"
        "      targetPressure: 4500\n      enabled: True\n"))
    g.nets["mix"].pipes.add((-17, -35))
    g.pipe_device("GasPressurePump", -17, -34, "N", {"S": "mix", "N": "distro"}, name="distro pump", comps=(
        "    - type: GasPressurePump\n      targetPressure: 300\n      enabled: True\n"))
    g.distro_root = (-17, -33)
    g.pipe_run("distro", (-17, -33), (-17, -30), (-8, -30))
    # a port on the distro main: wheel an air canister here if the miners are ever lost
    g.pipe_device("GasPort", -18, -32, "E", {"E": "distro"}, block=False)
    # waste: scrubbers -> pump -> space
    g.pipe_device("GasPressurePumpAlt1", -12, -34, "S", {"N": "waste", "S": "wasteout"}, name="waste pump", comps=(
        "    - type: GasPressurePump\n      targetPressure: 4500\n      enabled: True\n"))
    g.waste_root = (-12, -33)
    g.pipe_run("waste", (-12, -33), (-12, -31), (-8, -31))
    g.lattice(-12, -40, -12, -40)
    g.pipe_run("wasteout", (-12, -35), (-12, -39))
    g.pipe_device("GasPassiveVentAlt1", -12, -40, "N", {"N": "wasteout"}, block=False)
    # ---- substations in the maintenance ring
    for (x, y, name) in ((-22, 25, "service"), (22, 25, "medical and science"), (-22, -25, "supply"),
                         (22, -25, "security"), (4, 25, "command"), (-43, 8, "arrivals"), (43, -8, "evac")):
        A("SubstationBasic", x, y, name=f"{name} substation")
        g.substations.append(((x, y), name))


def dressing(g):
    """Corridor furniture, maintenance clutter, the disposals line, floor markings."""
    A = g.add
    # disposals: everything thrown into a bin anywhere on the station drops onto this belt and into the recycler
    g.disposal_out = ((-18, -21), "E")
    belts = [A("ConveyorBelt", x, -21, "E", block=False) for x in (-18, -17, -16, -15, -14, -12)]
    belts.append(A("Recycler", -13, -21, "E"))
    lever = A("TwoWayLever", -15, -22, block=False)
    g.link(lever, belts, [("Left", "Reverse"), ("Right", "Forward"), ("Middle", "Off")])
    A("DisposalUnit", -20, 1); A("DisposalUnit", 20, -1); A("DisposalUnit", -1, 16); A("DisposalUnit", 1, -16)
    for e in g.ents:
        if e.proto == "CargoPallet":
            g.decal("Bot", e.tile[0], e.tile[1])
    for y in range(-5, 6):
        g.decal("WarnLineW", -54, y)
    for y in range(-6, 7):
        g.decal("WarnLineE", 54, y)
    for y in range(-22, -14):
        g.decal("WarnLineW", -40, y)
    for (x, y, proto) in ((-30, 1, "VendingMachineCola"), (-12, -1, "VendingMachineSnack"), (12, 1, "VendingMachineCoffee"),
                          (30, -1, "VendingMachineCigs"), (-36, -1, "PottedPlantRandom"), (36, 1, "PottedPlantRandom"),
                          (-1, 20, "PottedPlantRandom"), (1, -20, "PottedPlantRandom")):
        A(proto, x, y)
    for (x, y) in ((-16, -1), (16, -1), (-1, 8), (1, -8)):
        A("SpawnPointLatejoin", x, y, block=False)
    A("SpawnPointObserver", 0, 0, block=False)
    for (x, y) in ((-6, 1), (6, -1), (-20, 12)):
        A("SpawnPointPassenger", x, y, block=False)
    # maintenance: closets and loot on the outer side of the tunnels
    loot = ["ClosetMaintenanceFilledRandom", "MaintenanceToolSpawner", "ClosetEmergencyFilledRandom",
            "MaintenanceFluffSpawner", "Rack", "ClosetFireFilled", "MaintenancePlantSpawner", "CrateFilledSpawner"]
    i = 0
    for r in g.rooms:
        if r.kind != "maint" or r.art:
            continue
        horiz = r.w >= r.h
        outer = (r.y1 if r.y0 > 0 else r.y0) if horiz else (r.x1 if r.x0 > 0 else r.x0)
        for k in range(4, (r.w if horiz else r.h) - 2, 7):
            t = (r.x0 + k, outer) if horiz else (outer, r.y0 + k)
            if t in g.blocked or t in g.reserved or any(step(t, d) in g.doors for d in "NESW"):
                continue
            proto = loot[i % len(loot)]
            i += 1
            A(proto, t[0], t[1])
            if proto == "Rack":
                A("MaintenanceToolSpawner", t[0], t[1])


JOBS = """
            # Command
            Captain: [ 1, 1 ]
            HeadOfPersonnel: [ 1, 1 ]
            HeadOfSecurity: [ 1, 1 ]
            ChiefMedicalOfficer: [ 1, 1 ]
            ChiefEngineer: [ 1, 1 ]
            ResearchDirector: [ 1, 1 ]
            Quartermaster: [ 1, 1 ]
            # Service
            Bartender: [ 1, 1 ]
            Botanist: [ 1, 2 ]
            Chef: [ 1, 1 ]
            Janitor: [ 1, 2 ]
            Chaplain: [ 0, 1 ]
            Librarian: [ 0, 1 ]
            ServiceWorker: [ 0, 2 ]
            # Engineering
            AtmosphericTechnician: [ 1, 2 ]
            StationEngineer: [ 2, 4 ]
            TechnicalAssistant: [ 0, 3 ]
            # Medical
            Chemist: [ 1, 2 ]
            MedicalDoctor: [ 2, 3 ]
            Paramedic: [ 0, 1 ]
            MedicalIntern: [ 0, 3 ]
            # Science
            Scientist: [ 2, 4 ]
            ResearchAssistant: [ 0, 3 ]
            Borg: [ 0, 2 ]
            # Security
            Warden: [ 1, 1 ]
            SecurityOfficer: [ 2, 4 ]
            Detective: [ 0, 1 ]
            SecurityCadet: [ 0, 3 ]
            Lawyer: [ 0, 1 ]
            # Supply
            SalvageSpecialist: [ 1, 3 ]
            CargoTechnician: [ 2, 3 ]
            # Civilian
            Passenger: [ -1, -1 ]
            Clown: [ 0, 1 ]
            Mime: [ 0, 1 ]
            Musician: [ 0, 1 ]
"""


def check_jobs(g):
    """Every job offered in the map prototype needs a spawn point."""
    special = {"AtmosphericTechnician": "Atmos"}
    have = {e.proto for e in g.ents}
    for line in JOBS.splitlines():
        job = line.split(":")[0].strip()
        if job and not job.startswith("#") and "SpawnPoint" + special.get(job, job) not in have:
            g.problems.append(f"no spawn point for {job}")


if __name__ == "__main__":
    g = build()
    check_jobs(g)
    problems = g.validate(start=(-50, 0))
    out = os.path.join(ROOT, "Resources", "Maps", "kepler.yml")
    n = g.write(out)
    print(f"wrote {out}: {n} entities, {len(g.floor)} tiles, {len(g.rooms)} rooms")
    for p in problems:
        print("PROBLEM:", p)
    sys.exit(1 if problems else 0)
