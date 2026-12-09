# Neue Objekte seit dem letzten Release (master, Hotfix 1.8.4) bis develop


Stand: develop vor dem Upstream-Merge vom 2026-12-09. Wo die Geräte heute stehen, zeigt [geraete-positionen.md](geraete-positionen.md).
Verglichen wurden alle Entity-Prototypen. Neu sind 490 Stück, davon 356 Gegenstände zum Tragen, 16 Mobs, 71 Sonstiges (Aktionen, Effekte usw.) und 47 Dinge, die man auf eine Map stellt.

## Dinge, die auf eine Map gehören

| Name | Prototyp-ID | Auf den Maps? |
|---|---|---|
| (ohne Namen) | `AirlockMaintEVALocked` | ja, 9 Maps |
| (ohne Namen) | `WindoorEVALocked` | ja, 6 Maps |
| ATM | `ATM` | ja, 17 Maps |
| cash register | `CashRegister` | ja, 16 Maps |
| chip exchanger | `ChipExchanger` | ja, 16 Maps |
| legal terminal | `FineTerminal` | ja, 17 Maps |
| task board | `TaskBoard` | ja, 17 Maps |
| (ohne Namen) | `TaskBoardCargo` | ja: cloud |
| (ohne Namen) | `TaskBoardEngineering` | ja: cloud |
| (ohne Namen) | `TaskBoardMedical` | ja: cloud |
| (ohne Namen) | `TaskBoardScience` | ja: cloud |
| (ohne Namen) | `TaskBoardSecurity` | ja: cloud |
| mosin crate | `CrateArmoryMosin` | nein |
| (ohne Namen) | `SpawnPointGhostSpaceChangeling` | nein |
| industrial smelter | `IndustrialSmelter` | nein |
| (ohne Namen) | `IndustrialSmelterAdmeme` | nein |
| (ohne Namen) | `DisposalRouterFlippedWaste` | nein |
| (ohne Namen) | `DisposalRouterWaste` | nein |
| (ohne Namen) | `ClosetMaintenanceWelded` | nein |
| EVA crate | `CrateEVASecure` | nein |
| Raptor - Fact or Fiction? | `PosterLegitRaptor` | nein |
| Vulture in Sunset | `PosterLegitVulture` | nein |
| fire axe cabinet | `FireAxeCabinetConstructed` | nein |
| shotgun cabinet | `ShotGunCabinetConstructed` | nein |
| (ohne Namen) | `BaseStationMap` | nein |
| station radio | `StationRadioReceiver` | nein |
| station radio rig | `StationRadioRig` | nein |
| station radio server | `StationRadioServer` | nein |
| vinyl player | `VinylPlayer` | nein |
| ATM crate | `CrateATM` | nein |
| (ohne Namen) | `CashRegisterCargo` | nein |
| (ohne Namen) | `CashRegisterEngineering` | nein |
| (ohne Namen) | `CashRegisterMedical` | nein |
| (ohne Namen) | `CashRegisterScience` | nein |
| (ohne Namen) | `CashRegisterSecurity` | nein |
| cash register crate | `CrateCashRegister` | nein |
| chip exchanger crate | `CrateChipExchanger` | nein |
| legal terminal crate | `CrateFineTerminal` | nein |
| task board crate | `CrateTaskBoards` | nein |
| station radio | `RandomSpawnStationRadioReceiver` | nein |
| CD rack | `CdRack` | nein |
| (ohne Namen) | `CdRackFilled` | nein |
| ads crate | `CrateRadioHostADs` | nein |
| vinyls crate | `CrateRadioHostVinyls` | nein |
| (ohne Namen) | `HolopadServiceRadioHost` | nein |
| radio host sign | `SignRadioHost` | nein |
| SpawnPointRadioHost | `SpawnPointRadioHost` | nein |

## Gegenstände, Mobs und Sonstiges (nach Datei)

- `Actions/changeling.yml` (3): Armblade, Armblade Sting, Fleshtomb
- `Actions/station_ai.yml` (1): Shunt
- `Entities/Clothing/Shoes/misc.yml` (2): black sandals, brown sandals
- `Entities/Mobs/NPCs/Spiders/base.yml` (1): MobSpiderAnimated
- `Entities/Mobs/NPCs/Spiders/clown.yml` (3): clown spider, SolutionVenomSpiderClown, MobGiantSpiderClownAngry
- `Entities/Mobs/NPCs/Spiders/guard.yml` (3): guard spider, SolutionVenomSpiderGuard, MobGiantSpiderGuardAngry
- `Entities/Mobs/NPCs/Spiders/hunter.yml` (3): hunter spider, SolutionVenomSpiderHunter, MobGiantSpiderHunterAngry
- `Entities/Mobs/NPCs/Spiders/midwife.yml` (3): midwife spider, SolutionVenomSpiderMidwife, MobGiantSpiderMidwifeAngry
- `Entities/Mobs/NPCs/Spiders/nurse.yml` (3): nurse spider, SolutionVenomSpiderNurse, MobGiantSpiderNurseAngry
- `Entities/Mobs/NPCs/Spiders/tarantula.yml` (3): tarantula, SolutionVenomSpiderTarantula, MobGiantSpiderTarantulaAngry
- `Entities/Mobs/NPCs/carp.yml` (1): MobSharkDragon
- `Entities/Mobs/Player/changeling.yml` (1): elder headslug
- `Entities/Mobs/Player/jaunt_mobs.yml` (1): BaseMobJaunt
- `Entities/Mobs/base.yml` (1): BaseMobIrradiated
- `Entities/Objects/Consumable/Drinks/drinks_bottles_plastic.yml` (5): lemon juice jug, milk jug, pineapple juice jug, sol dry jug, tomato juice jug
- `Entities/Objects/Consumable/Food/ingredients.yml` (2): salt container, pepper container
- `Entities/Objects/Devices/Circuitboards/law_boards.yml` (1): law board (Crewsimov) (auf Maps: bagel, box, elkridge, exo, marathon, packed, plasma, snowball, sushi, tram2)
- `Entities/Objects/Devices/Electronics/door_access.yml` (1): DoorElectronicsEVA
- `Entities/Objects/Devices/pda.yml` (1): PrisonerPDA
- `Entities/Objects/Fun/Plushies/plushies.yml` (4): BasePlushieGinormous, BasePlushieNormal, BasePlushieSmall, BasePlushieTiny
- `Entities/Objects/Shields/shields.yml` (3): BaseGinormousShield, BaseLargeShield, BaseRoundShield
- `Entities/Objects/Specific/Hydroponics/chemicals.yml` (1): Frank's Funky Fertilizer
- `Entities/Objects/Vehicles/vehicles.yml` (1): VehicleWheelchairFolded
- `Entities/Objects/Weapons/Guns/Battery/battery_guns.yml` (1): BaseWeaponBatterySmallNoAmmoCounter
- `Entities/Objects/Weapons/Guns/Projectiles/Energy/stun.yml` (3): disabler smg bolt, BulletDisablerSmgSlowing, BulletDisablerSmgStunning
- `Entities/Objects/Weapons/Melee/armblade.yml` (2): Armblade, ArmbladeDull
- `Entities/Objects/base_item.yml` (3): BaseSlicingRefinableButchering, BaseStashPlushie, BaseStashCake
- `Entities/StatusEffects/body.yml` (1): Night Vision
- `Entities/StatusEffects/clumsy.yml` (1): StatusEffectClumsyZombie
- `Entities/StatusEffects/misc.yml` (3): forced cat ears, forced maid outfit, forced armblade
- `Entities/StatusEffects/movement.yml` (1): knockdown
- `Entities/Structures/Specific/changeling.yml` (1): flesh cocoon
- `Entities/Structures/Specific/dragon.yml` (1): MobDragonBrood
- `EstacaoPirata/Entities/Objects/Misc/black_cards.yml` (59): deck box, hand of cards, deck of cards, black deck box, deck of cards, card, CardSc2OfClubsBlack, CardSc3OfClubsBlack und 51 weitere
- `EstacaoPirata/Entities/Objects/Misc/nt_cards.yml` (56): card, nanotrasen deck box, deck of cards, CardSc2OfClubsNanotrasen, CardSc3OfClubsNanotrasen, CardSc4OfClubsNanotrasen, CardSc5OfClubsNanotrasen, CardSc6OfClubsNanotrasen und 48 weitere
- `EstacaoPirata/Entities/Objects/Misc/syndicate_cards.yml` (56): card, syndicate deck box, deck of cards, CardSc2OfClubsSyndicate, CardSc3OfClubsSyndicate, CardSc4OfClubsSyndicate, CardSc5OfClubsSyndicate, CardSc6OfClubsSyndicate und 48 weitere
- `GameRules/events.yml` (1): SpaceChangelingSpawn
- `Objectives/paradoxClone.yml` (1): BaseParadoxCloneObjective
- `Roles/Antags/changeling.yml` (1): ChangelingMeteor
- `XenoArch/triggers.yml` (39): Unknown, Harmonical sound vibrations, High temperature gas, Low temperature gas, Oxygen-free environment, Water, Carbon dioxide, Non-solid plasma und 31 weitere
- `_DV/Actions/chitinid.yml` (1): Cough Up Chitzite
- `_DV/Body/Organs/chitinid.yml` (1): stomach
- `_DV/Body/Parts/chitinid.yml` (11): chitinid chest, chitinid groin, chitinid head, left chitinid arm, right chitinid arm, left chitinid hand, right chitinid hand, left chitinid leg und 3 weitere
- `_DV/Entities/Mobs/Player/chitinid.yml` (1): MobChitinid
- `_DV/Entities/Mobs/Species/chitinid.yml` (1): MobChitinidDummy
- `_DV/Entities/Objects/Specific/Species/chitinid.yml` (2): chitzite, SolutionChitzite
- `_Goobstation/Entities/Objects/Fun/RadioHost/base.yml` (1): broken vinyl disc
- `_Goobstation/Entities/Objects/Fun/RadioHost/basecustomvinyls.yml` (12): BaseVinylAI, BaseVinylCarrot, BaseVinylDevil, BaseVinylEarth, BaseVinylFloaty, BaseVinylForgotten, BaseVinylGlossy, BaseVinylPizza und 4 weitere
- `_Goobstation/Entities/Objects/Fun/RadioHost/cds.yml` (20): CD: Bill Movie, CD: Captain Training, CD: Cargonia Recruitment, CD: Chemistry Advertisement, CD: Cloning PSA, CD: Danito's Burritos, CD: Dan's Golden Tickets, CD: Pope Crunch Cereal und 12 weitere
- `_Goobstation/Entities/Objects/Fun/RadioHost/sleeves.yml` (41): vinyl sleeve: AI, vinyl sleeve: Blockycraft, vinyl sleeve: Christmas, vinyl sleeve: Clown, vinyl sleeve: Coffee, vinyl sleeve: Devil, vinyl sleeve: DJ Clown, vinyl sleeve: DJ Tider und 33 weitere
- `_Goobstation/Entities/Objects/Fun/RadioHost/vinyls.yml` (29): vinyl: Airport Lounge, vinyl: Boogie Part, vinyl: Burn The World Waltz, vinyl: Corncob, vinyl: Deadly Roulette, vinyl: Feral Angel Waltz, vinyl: Jingle Bells, vinyl: Late Night Radio und 21 weitere
- `_Goobstation/Objects/Fun/poker_chips.yml` (5): poker chips, PokerChips10, PokerChips50, PokerChips100, PokerChips500
- `_ISS14/Economy/atm.yml` (1): ATM flatpack
- `_ISS14/Economy/cash_register.yml` (6): cash register flatpack, CashRegisterSecurityFlatpack, CashRegisterCargoFlatpack, CashRegisterMedicalFlatpack, CashRegisterScienceFlatpack, CashRegisterEngineeringFlatpack
- `_ISS14/Economy/chip_exchanger.yml` (1): chip exchanger flatpack
- `_ISS14/Economy/fine_terminal.yml` (2): legal terminal flatpack, legal representation agreement
- `_ISS14/Economy/task_board.yml` (6): task board flatpack, TaskBoardCargoFlatpack, TaskBoardEngineeringFlatpack, TaskBoardMedicalFlatpack, TaskBoardScienceFlatpack, TaskBoardSecurityFlatpack
- `_ISS14/Entities/Clothing/Head/hats.yml` (1): capotain
- `_ISS14/Entities/Objects/Weapons/Melee/mimic5.yml` (1): Cybersun MIMIC-5
- `_Starlight/Entities/Objects/Fun/RadioHost/vinyls.yml` (14): vinyl: Crazy Bot, vinyl: D2, vinyl: Acid Raindream, vinyl: Smarties, vinyl: Silver and Cold, vinyl: Circles of Black and Red, vinyl: Depressed Wawa tries to protest, vinyl: Space Asshole und 6 weitere
- `_Starlight/StationRadio/station_radio.yml` (8): radio host's over-ear headset, radio host ID card, radio host PDA, vinyl player machine board, station radio server machine board, station radio rig machine board, station radio machine board, DefaultStationBeaconRadioHost
