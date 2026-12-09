# Positionen der ISS14-Geräte auf den Stations-Maps

Diese Liste zeigt, wo die eigenen Wirtschafts- und Casino-Geräte auf den Maps stehen. Die Koordinaten sind Kachel-Koordinaten auf dem Stations-Grid (im Spiel mit `tp x y` oder im Mapping-Modus zu finden).

Die Geräte werden nicht von Hand gesetzt, sondern von `Tools/iss14_place_devices.py`. Das Werkzeug entfernt bei jedem Lauf seine alten Geräte und setzt den ganzen Satz neu, es kann also nach jedem Upstream-Update der Maps wieder laufen:

```
python Tools/iss14_place_devices.py Resources/Maps/packed.yml                  # nur Plan anzeigen
python Tools/iss14_place_devices.py --preview vorschau Resources/Maps/*.yml   # Plan plus Vorschaubilder
python Tools/iss14_place_devices.py --write Resources/Maps/packed.yml          # Map ändern
```

Einzelne Positionen lassen sich in `Tools/iss14_placements.json` festlegen oder abschalten. Die Datei gibt es erst, wenn eine Position festgelegt wurde; das Format steht im Kopf des Werkzeugs.

Stand: Lauf vom 2026-12-09 auf develop nach dem Upstream-Merge (1af3fbb24).

## bagel

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 13, -23 | row |
| slot_2 | `SlotMachine` | 14, -23 | row |
| atm_casino | `ATM` | 15, -21 | row |
| chip_exchanger | `ChipExchanger` | 15, -20 | row |
| atm_hop | `ATM` | 1, -33 | HoP line |
| register_bar | `CashRegister` | 15, -36 | counter |
| register_kitchen | `CashRegister` | 22, -35 | counter |
| fine_terminal | `FineTerminal` | -26, -3 |  |
| board_security | `TaskBoard` | -23, -14 |  |
| board_cargo | `TaskBoard` | 41, 12 |  |
| slot_highroller | `SlotMachineHighRoller` | 50, 2 | QM office / cargo |
| board_engineering | `TaskBoard` | -1, 13 |  |
| board_medical | `TaskBoard` | 45, -12 |  |
| board_science | `TaskBoard` | -48, -3 |  |
| board_service | `TaskBoard` | 21, -29 |  |

## box

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 26, -13 | row |
| slot_2 | `SlotMachine` | 27, -13 | row |
| atm_casino | `ATM` | 20, -13 | row |
| chip_exchanger | `ChipExchanger` | 21, -13 | row |
| atm_hop | `ATM` | -16, -22 | HoP line |
| register_bar | `CashRegister` | 28, -5 | counter |
| register_kitchen | `CashRegister` | 35, -11 | counter |
| fine_terminal | `FineTerminal` | -7, 47 |  |
| board_security | `TaskBoard` | 2, 47 |  |
| board_cargo | `TaskBoard` | -29, -23 |  |
| slot_highroller | `SlotMachineHighRoller` | -29, -32 | QM office / cargo |
| board_engineering | `TaskBoard` | 0, -55 |  |
| board_medical | `TaskBoard` | 42, -23 |  |
| board_science | `TaskBoard` | 74, -23 |  |
| board_service | `TaskBoard` | 30, -13 |  |

## elkridge

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -17, -26 | row |
| slot_2 | `SlotMachine` | -17, -25 | row |
| atm_casino | `ATM` | -15, -22 | row |
| chip_exchanger | `ChipExchanger` | -15, -21 | row |
| atm_hop | `ATM` | -31, -16 | HoP line |
| register_bar | `CashRegister` | -2, -6 | counter |
| register_kitchen | `CashRegister` | 7, -1 | counter |
| fine_terminal | `FineTerminal` | -1, -13 |  |
| board_security | `TaskBoard` | 8, -13 |  |
| board_cargo | `TaskBoard` | 12, 33 |  |
| slot_highroller | `SlotMachineHighRoller` | -29, -9 | QM office / cargo |
| board_engineering | `TaskBoard` | 24, -6 |  |
| board_medical | `TaskBoard` | 30, 19 |  |
| board_science | `TaskBoard` | -11, 16 |  |
| board_service | `TaskBoard` | 2, 6 |  |
| (von Hand) | `ComputerPeerReview` | -20, -27 | Peer-Review-Konsole |

## exo

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 5, -66 | row |
| slot_2 | `SlotMachine` | 6, -66 | row |
| atm_casino | `ATM` | 10, -69 | row |
| chip_exchanger | `ChipExchanger` | 10, -68 | row |
| atm_hop | `ATM` | 23, -63 | HoP line |
| register_bar | `CashRegister` | 35, -46 | counter |
| register_kitchen | nicht platziert | | no free counter tile between staff and the public |
| fine_terminal | `FineTerminal` | 64, -40 |  |
| board_security | `TaskBoard` | 64, -41 |  |
| board_cargo | `TaskBoard` | 9, -98 |  |
| slot_highroller | `SlotMachineHighRoller` | 17, -95 | QM office / cargo |
| board_engineering | `TaskBoard` | -20, -67 |  |
| board_medical | `TaskBoard` | 19, -23 |  |
| board_science | `TaskBoard` | -19, -20 |  |
| board_service | `TaskBoard` | 34, -40 |  |
| (von Hand) | `ComputerPeerReview` | -1, -69 | Peer-Review-Konsole |

## fland

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -2, 23 | row |
| slot_2 | `SlotMachine` | -2, 24 | row |
| atm_casino | `ATM` | -2, 15 | row |
| chip_exchanger | `ChipExchanger` | -2, 16 | row |
| atm_hop | `ATM` | 66, 40 | HoP line |
| register_bar | `CashRegister` | -26, 30 | counter |
| register_kitchen | `CashRegister` | -10, 18 | counter |
| fine_terminal | `FineTerminal` | 34, 7 |  |
| board_security | `TaskBoard` | 42, 7 |  |
| board_cargo | `TaskBoard` | -2, -22 |  |
| slot_highroller | `SlotMachineHighRoller` | -6, -27 | QM office / cargo |
| board_engineering | `TaskBoard` | 74, -1 |  |
| board_medical | `TaskBoard` | 10, 63 |  |
| board_science | `TaskBoard` | 32, -49 |  |
| board_service | `TaskBoard` | -11, 31 |  |
| (von Hand) | `ComputerPeerReview` | -20, 57 | Peer-Review-Konsole |

## gear

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -36, 13 | row |
| slot_2 | `SlotMachine` | -36, 14 | row |
| atm_casino | `ATM` | -34, 16 | row |
| chip_exchanger | `ChipExchanger` | -33, 16 | row |
| atm_hop | `ATM` | -37, 31 | HoP line |
| register_bar | `CashRegister` | 20, 46 | counter |
| register_kitchen | `CashRegister` | 24, 44 | counter |
| fine_terminal | `FineTerminal` | -47, 63 |  |
| board_security | `TaskBoard` | -48, 60 |  |
| board_cargo | `TaskBoard` | 43, -10 |  |
| slot_highroller | `SlotMachineHighRoller` | 61, -19 | QM office / cargo |
| board_engineering | `TaskBoard` | 13, -26 |  |
| board_medical | `TaskBoard` | -23, -42 |  |
| board_science | `TaskBoard` | -45, -39 |  |
| board_service | `TaskBoard` | 41, 53 |  |

## hike

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 1, 20 | row |
| slot_2 | `SlotMachine` | 1, 21 | row |
| atm_casino | `ATM` | 4, 23 | row |
| chip_exchanger | `ChipExchanger` | 5, 23 | row |
| atm_hop | `ATM` | 19, 33 | HoP line |
| register_bar | `CashRegister` | 19, 10 | counter |
| register_kitchen | `CashRegister` | 23, -2 | counter |
| fine_terminal | `FineTerminal` | 10, -2 |  |
| board_security | `TaskBoard` | 13, 1 |  |
| board_cargo | `TaskBoard` | 1, 27 |  |
| slot_highroller | nicht platziert | | no tile near 0,30 passes the rules (occupied 32, door 10, splits-path 4, walls-in-neighbour 4) |
| board_engineering | `TaskBoard` | -22, -5 |  |
| board_medical | nicht platziert | | no tile near 25,-19 passes the rules (occupied 28, door 8, no-wall-or-front 8, walls-in-neighbour 6) |
| board_science | nicht platziert | | no tile near 6,6 passes the rules (occupied 9, tile 7, door 3, no-wall-or-front 2) |
| board_service | `TaskBoard` | 24, 1 |  |

## marathon

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 8, 9 | row |
| slot_2 | `SlotMachine` | 8, 10 | row |
| atm_casino | `ATM` | 8, 14 | row |
| chip_exchanger | `ChipExchanger` | 8, 15 | row |
| atm_hop | `ATM` | 7, 34 | HoP line |
| register_bar | `CashRegister` | -5, 12 | counter |
| register_kitchen | `CashRegister` | -11, 6 | counter |
| fine_terminal | `FineTerminal` | -35, 54 |  |
| board_security | `TaskBoard` | -42, 60 |  |
| board_cargo | `TaskBoard` | 14, -2 |  |
| slot_highroller | `SlotMachineHighRoller` | 27, -2 | QM office / cargo |
| board_engineering | `TaskBoard` | -15, -55 |  |
| board_medical | `TaskBoard` | -23, -21 |  |
| board_science | `TaskBoard` | 23, 7 |  |
| board_service | `TaskBoard` | -20, 7 |  |

## oasis

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -1, -54 | row |
| slot_2 | `SlotMachine` | -1, -53 | row |
| atm_casino | `ATM` | -1, -52 | row |
| chip_exchanger | `ChipExchanger` | -1, -51 | row |
| atm_hop | `ATM` | 22, 1 | HoP line |
| register_bar | `CashRegister` | -18, 8 | counter |
| register_kitchen | `CashRegister` | -9, 18 | counter |
| fine_terminal | `FineTerminal` | 38, -33 |  |
| board_security | `TaskBoard` | 42, -32 |  |
| board_cargo | `TaskBoard` | -41, -4 |  |
| slot_highroller | `SlotMachineHighRoller` | 22, 18 | QM office / cargo |
| board_engineering | `TaskBoard` | 19, 33 |  |
| board_medical | `TaskBoard` | -39, -33 |  |
| board_science | `TaskBoard` | 17, -37 |  |
| board_service | `TaskBoard` | 50, 1 |  |
| (von Hand) | `ComputerPeerReview` | -19, 32 | Peer-Review-Konsole |

## packed

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 37, 1 | row |
| slot_2 | `SlotMachine` | 38, 1 | row |
| atm_casino | `ATM` | 43, 0 | row |
| chip_exchanger | `ChipExchanger` | 44, 0 | row |
| atm_hop | `ATM` | 19, 1 | HoP line |
| register_bar | `CashRegister` | 37, -8 | counter |
| register_kitchen | `CashRegister` | 35, -9 | counter |
| fine_terminal | `FineTerminal` | 32, 29 |  |
| board_security | `TaskBoard` | 34, 28 |  |
| board_cargo | `TaskBoard` | 25, 26 |  |
| slot_highroller | `SlotMachineHighRoller` | 27, 18 | QM office / cargo |
| board_engineering | `TaskBoard` | 23, -39 |  |
| board_medical | `TaskBoard` | 69, 0 |  |
| board_science | `TaskBoard` | 55, 22 |  |
| board_service | `TaskBoard` | 27, -8 |  |
| (von Hand) | `ComputerPeerReview` | 11, 4 | Peer-Review-Konsole |

## plasma

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -28, 21 | row |
| slot_2 | `SlotMachine` | -27, 21 | row |
| atm_casino | `ATM` | -33, 21 | row |
| chip_exchanger | `ChipExchanger` | -32, 21 | row |
| atm_hop | `ATM` | -41, -13 | HoP line |
| register_bar | `CashRegister` | -71, -38 | counter |
| register_kitchen | `CashRegister` | -57, -30 | counter |
| fine_terminal | `FineTerminal` | -89, -35 |  |
| board_security | `TaskBoard` | -91, -35 |  |
| board_cargo | `TaskBoard` | -101, 16 |  |
| slot_highroller | `SlotMachineHighRoller` | -68, -5 | QM office / cargo |
| board_engineering | `TaskBoard` | -108, -13 |  |
| board_medical | `TaskBoard` | -29, -42 |  |
| board_science | `TaskBoard` | -119, -44 |  |
| board_service | `TaskBoard` | -66, -19 |  |
| (von Hand) | `ComputerPeerReview` | -53, -56 | Peer-Review-Konsole |

## reach

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | -2, -4 | row |
| slot_2 | `SlotMachine` | -2, -3 | row |
| atm_casino | `ATM` | 0, -2 | row |
| chip_exchanger | `ChipExchanger` | 0, -1 | row |
| atm_hop | nicht platziert | | no HoP office on this map |
| register_bar | `CashRegister` | -10, 2 | counter |
| register_kitchen | `CashRegister` | -5, 2 | counter |
| fine_terminal | `FineTerminal` | 14, 1 |  |
| board_security | `TaskBoard` | 13, 5 |  |
| board_cargo | `TaskBoard` | -1, 5 |  |
| slot_highroller | nicht platziert | | no tile near 2,8 passes the rules (occupied 59, door 16, walls-in-neighbour 16, no-wall-or-front 8) |
| board_engineering | `TaskBoard` | -13, 1 |  |
| board_medical | `TaskBoard` | 0, 2 |  |
| board_science | `TaskBoard` | -2, 3 |  |
| board_service | `TaskBoard` | -12, -1 |  |

## relic

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | nicht platziert | | no public bar / arcade room with enough free wall found |
| slot_2 | nicht platziert | | no public bar / arcade room with enough free wall found |
| atm_casino | nicht platziert | | no public bar / arcade room with enough free wall found |
| chip_exchanger | nicht platziert | | no public bar / arcade room with enough free wall found |
| atm_hop | `ATM` | 61, 36 | HoP line |
| register_bar | nicht platziert | | no BoozeDispenser / VendingMachineBooze on this map |
| register_kitchen | nicht platziert | | no VendingMachineChefvend on this map |
| fine_terminal | `FineTerminal` | 13, -3 |  |
| board_security | `TaskBoard` | 11, -4 |  |
| board_cargo | nicht platziert | | nothing on this map to place it next to |
| slot_highroller | nicht platziert | | nothing on this map to place it next to |
| board_engineering | nicht platziert | | no tile near 7,-4 passes the rules (occupied 18, no-wall-or-front 10, mount 6, door 5) |
| board_medical | nicht platziert | | no tile near 7,-3 passes the rules (occupied 18, no-wall-or-front 10, mount 6, door 5) |
| board_science | `TaskBoard` | 51, 1 |  |
| service_console | nicht platziert | | nothing on this map to place it next to |
| board_service | nicht platziert | | nothing on this map to place it next to |

## saltern

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 2, -6 | row |
| slot_2 | `SlotMachine` | 2, -5 | row |
| atm_casino | `ATM` | 2, 1 | row |
| chip_exchanger | `ChipExchanger` | 2, 2 | row |
| atm_hop | `ATM` | 4, 21 | HoP line |
| register_bar | `CashRegister` | -7, -5 | counter |
| register_kitchen | `CashRegister` | -11, 0 | counter |
| fine_terminal | `FineTerminal` | -12, 5 |  |
| board_security | `TaskBoard` | -15, 5 |  |
| board_cargo | `TaskBoard` | 12, 10 |  |
| slot_highroller | `SlotMachineHighRoller` | 31, 10 | QM office / cargo |
| board_engineering | `TaskBoard` | 38, 6 |  |
| board_medical | `TaskBoard` | 19, -13 |  |
| board_science | `TaskBoard` | -16, -28 |  |
| service_console | `ComputerCargoOrdersService` | -16, 5 |  |
| board_service | `TaskBoard` | -21, 0 |  |
| (von Hand) | `ComputerPeerReview` | 12, -28 | Peer-Review-Konsole |

## serpentcrest

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 20, 1 | row |
| slot_2 | `SlotMachine` | 21, 1 | row |
| atm_casino | `ATM` | 17, 1 | row |
| chip_exchanger | `ChipExchanger` | 18, 1 | row |
| atm_hop | `ATM` | 33, 36 | HoP line |
| register_bar | `CashRegister` | 18, -5 | counter |
| register_kitchen | `CashRegister` | 10, -11 | counter |
| fine_terminal | `FineTerminal` | -12, 1 |  |
| board_security | `TaskBoard` | -1, 15 |  |
| board_cargo | `TaskBoard` | 56, -16 |  |
| slot_highroller | `SlotMachineHighRoller` | 62, -27 | QM office / cargo |
| board_engineering | `TaskBoard` | -53, 13 |  |
| board_medical | `TaskBoard` | 16, -40 |  |
| board_science | `TaskBoard` | 50, 12 |  |
| board_service | `TaskBoard` | 21, 45 |  |
| (von Hand) | `ComputerPeerReview` | -21, -12 | Peer-Review-Konsole |

## snowball

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 43, 68 | row |
| slot_2 | `SlotMachine` | 44, 68 | row |
| atm_casino | `ATM` | 39, 68 | row |
| chip_exchanger | `ChipExchanger` | 40, 68 | row |
| atm_hop | `ATM` | 27, 59 | HoP line |
| register_bar | `CashRegister` | 54, 73 | counter |
| register_kitchen | `CashRegister` | 45, 72 | counter |
| fine_terminal | `FineTerminal` | 46, 38 |  |
| board_security | `TaskBoard` | 40, 38 |  |
| board_cargo | `TaskBoard` | 84, 83 |  |
| slot_highroller | `SlotMachineHighRoller` | 84, 82 | QM office / cargo |
| board_engineering | `TaskBoard` | 65, 94 |  |
| board_medical | `TaskBoard` | 62, 57 |  |
| board_science | `TaskBoard` | 14, 92 |  |
| board_service | `TaskBoard` | 58, 76 |  |

## sushi

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 65, 95 | row |
| slot_2 | `SlotMachine` | 66, 95 | row |
| atm_casino | `ATM` | 70, 102 | row |
| chip_exchanger | `ChipExchanger` | 70, 103 | row |
| atm_hop | `ATM` | 76, 86 | HoP line |
| register_bar | `CashRegister` | 56, 96 | counter |
| register_kitchen | `CashRegister` | 68, 88 | counter |
| fine_terminal | `FineTerminal` | 104, 104 |  |
| board_security | `TaskBoard` | 107, 102 |  |
| board_cargo | `TaskBoard` | 71, 28 |  |
| slot_highroller | `SlotMachineHighRoller` | 73, 31 | QM office / cargo |
| board_engineering | `TaskBoard` | 54, 26 |  |
| board_medical | `TaskBoard` | 107, 57 |  |
| board_science | `TaskBoard` | 107, 71 |  |
| board_service | `TaskBoard` | 48, 82 |  |

## tram2

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| slot_1 | `SlotMachine` | 1, -4 | row |
| slot_2 | `SlotMachine` | 1, -3 | row |
| atm_casino | `ATM` | 3, -5 |  |
| chip_exchanger | `ChipExchanger` | 4, -4 |  |
| atm_hop | `ATM` | -46, 3 | HoP line |
| register_bar | `CashRegister` | 4, -9 | counter |
| register_kitchen | `CashRegister` | 4, -1 | counter |
| fine_terminal | `FineTerminal` | -32, 15 |  |
| board_security | `TaskBoard` | -32, 14 |  |
| board_cargo | `TaskBoard` | 72, -1 |  |
| slot_highroller | `SlotMachineHighRoller` | -48, -4 | QM office / cargo |
| board_engineering | `TaskBoard` | -62, -60 |  |
| board_medical | `TaskBoard` | -1, -39 |  |
| board_science | `TaskBoard` | 51, -49 |  |
| board_service | `TaskBoard` | 14, -4 |  |

## Nicht vom Werkzeug bearbeitet

- `cloud`: wird komplett von `Tools/iss14_gen_cloud.py` erzeugt, die Geräte stehen dort im Generator.
- `centcomm`: bekommt keine Geräte.
