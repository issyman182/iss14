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

## Stationsradio und Jukebox

Seit dem Lauf vom 2026-12-23 setzt das Werkzeug auch das Stationsradio, aufgebaut wie auf Goob-Station:

- **Studio** in einem vorhandenen Raum: zuerst das Reporter-Büro, sonst die Bibliothek, sonst der Musiker-Raum, sonst das Theater. Der Server (`radio_server`) steht auf dem Boden, Rig (`radio_rig`) und Plattenspieler (`radio_player`) stehen auf Tischen. Hat der Raum keinen freien Tisch mehr, kommen sie auf den Boden.
- **Verkabelung:** Die Verbindungen Plattenspieler zu Rig und Server zu Rig werden in die Map geschrieben. Das Radio läuft ohne Multitool.
- **Vinyl-Kiste** (`radio_vinyls`) und **Spawnpunkt des Radio-Hosts** (`radio_host_spawn`) im Studio. Maps mit Spawnpunkt haben `RadioHost: [ 1, 1 ]` im Map-Prototyp unter `Resources/Prototypes/Maps`. Kommt auf einer Map ein Studio dazu oder fällt es weg, muss diese Zeile von Hand nachgezogen werden.
- **Empfänger** (`radio_recv_<raum>`) auf Tischen in den Räumen aus `RECEIVER_ROOMS` im Werkzeug. Die Räume werden über ihre Stations-Beacons gefunden. Nur an Empfängern hört man die Musik.
- **Jukebox** (`jukebox`) in der öffentlichen Bar, aber nur auf Maps, die noch keine haben.

Ohne Studio setzt das Werkzeug auch keine Empfänger. Auf relic gibt es keinen passenden Raum, dort steht kein Studio.

### Umgebaute Räume

Auf hike und packed hat keiner der üblichen Räume Platz für das Studio. Dort wird ein Raum umgebaut, so wie Starlight es auf seinen Maps gemacht hat. Der Umbau steht pro Map unter `studio` in `Tools/iss14_placements.json` und wird bei jedem Lauf wieder angewendet, also auch nach einem Upstream-Update der Map:

- `at`: eine Kachel des Raums. Dieser Raum wird als erster für das Studio geprüft.
- `remove`: Möbel, die verschwinden. `protos` nennt die Prototypen, `area` die Rechtecke `[x0, y0, x1, y1]`, in denen sie entfernt werden.
- `add`: Möbel, die dazukommen, als `[Prototyp, x, y]` oder `[Prototyp, x, y, Richtung]`. Sie gehören danach dem Werkzeug und erscheinen in den Tabellen als `studio_add_<n>`.

| Map | Raum | Was sich ändert |
|---|---|---|
| packed | Schlafkabinen neben der Kryo (wie auf Starlight) | Die neun Betten, die Vorhänge, das Dorms-Beacon und das Dorms-Schild sind weg. Neu sind drei Tische, ein Stuhl, eine Pflanze und ein Wasserspender. Die Kryokapseln nebenan bleiben. |
| hike | Sitzecke in der Wartung westlich des Anomalie-Labors | Die zwei Sessel sind weg, dafür stehen dort zwei Tische und ein Stuhl. |

### Neu gebaute Räume

Auf saltern steht das Studio in einem neuen Raum nördlich der Solarsteuerung. Er ist aus der Saltern von Starlight übernommen: Boden, Wände, Fenster mit Rollläden, Möbel, Lüftung, Luftalarm, Lampen und Kabel. Das macht `Tools/iss14_copy_room.py`:

```
python Tools/iss14_copy_room.py apply Tools/iss14_rooms/saltern_radio_studio.json Resources/Maps/saltern.yml --write
python Tools/iss14_place_devices.py --write Resources/Maps/saltern.yml
```

- Der Raum liegt als Datei in `Tools/iss14_rooms`. Nach einem Upstream-Update der Map reichen die zwei Befehle oben, die Map von Starlight wird dafür nicht gebraucht. Steht der Raum schon, ändert das Werkzeug nichts.
- `apply` räumt die Kacheln des Raums frei, setzt Boden und Luft und fügt die Einrichtung ein. Danach setzt das Platzierungs-Werkzeug die Radio-Geräte hinein, ihre Positionen stehen fest in `Tools/iss14_placements.json`.
- Die Datei `saltern_radio_studio.spec.json` hält fest, was beim Übernehmen angepasst wurde. Mit `extract` lässt sich daraus und aus der Starlight-Map die Raum-Datei neu erzeugen, und auf dieselbe Weise ein Raum aus einer anderen Map holen.

Abweichungen von Starlight auf saltern:

- Die Tür ist eine Service-Tür, weil es die Journalismus-Tür hier nicht gibt. Der Radio-Host hat Service-Zugang.
- Strom kommt über das Niederspannungskabel aus dem Wartungsgang darunter, nicht über eine eigene APC. Die Lüftung hängt an der Verteilerleitung im selben Gang, der Abluftfilter bläst wie bei Starlight ins All.
- Der Gang vor dem Studio endet an Wänden. Bei Starlight führen dort Türen in weitere Räume, die es hier nicht gibt.
- Kassettendeck, Faxgerät und On-Air-Schilder fehlen, weil es diese Gegenstände hier nicht gibt.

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
| jukebox | `Jukebox` | 16, -30 | bar |
| radio_server | `StationRadioServer` | 27, -14 | musician's room |
| radio_rig | `StationRadioRig` | 27, -13 | musician's room, table |
| radio_player | `VinylPlayer` | 27, -12 | musician's room, table |
| radio_vinyls | `CrateRadioHostVinyls` | 21, -14 |  |
| radio_host_spawn | `SpawnPointRadioHost` | 26, -14 |  |
| radio_recv_studio | `StationRadioReceiver` | 26, -12 |  |
| radio_recv_bar | `StationRadioReceiver` | 19, -32 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 25, -34 |  |
| radio_recv_bridge | `StationRadioReceiver` | -1, 2 |  |
| radio_recv_hop | `StationRadioReceiver` | 8, -29 |  |
| radio_recv_cargo | `StationRadioReceiver` | 46, 9 |  |
| radio_recv_salvage | `StationRadioReceiver` | 43, 0 |  |
| radio_recv_medbay | `StationRadioReceiver` | 41, -29 |  |
| radio_recv_chemistry | nicht platziert | | no free powered table in the room |
| radio_recv_security | `StationRadioReceiver` | -27, -10 |  |
| radio_recv_science | `StationRadioReceiver` | -46, -8 |  |
| radio_recv_robotics | `StationRadioReceiver` | -39, 14 |  |
| radio_recv_engineering | `StationRadioReceiver` | -19, 32 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_library | `StationRadioReceiver` | -11, 18 |  |
| radio_recv_chapel | `StationRadioReceiver` | -27, 19 |  |
| radio_recv_dorms | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | `StationRadioReceiver` | -6, -29 |  |
| radio_recv_evac | `StationRadioReceiver` | 47, 22 |  |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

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
| radio_server | `StationRadioServer` | -22, -11 | reporter's office |
| radio_rig | `StationRadioRig` | -24, -11 | reporter's office, table |
| radio_player | `VinylPlayer` | -24, -10 | reporter's office, table |
| radio_vinyls | `CrateRadioHostVinyls` | -21, -11 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -22, -13 |  |
| radio_recv_studio | `StationRadioReceiver` | -23, -13 |  |
| radio_recv_bar | `StationRadioReceiver` | 23, -9 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 35, -7 |  |
| radio_recv_bridge | `StationRadioReceiver` | -2, -5 |  |
| radio_recv_hop | `StationRadioReceiver` | -10, -25 |  |
| radio_recv_cargo | `StationRadioReceiver` | -29, -27 |  |
| radio_recv_salvage | `StationRadioReceiver` | -29, -34 |  |
| radio_recv_medbay | `StationRadioReceiver` | 29, -24 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 22, -19 |  |
| radio_recv_science | `StationRadioReceiver` | 74, -21 |  |
| radio_recv_robotics | `StationRadioReceiver` | 60, -20 |  |
| radio_recv_engineering | `StationRadioReceiver` | 6, -58 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_chapel | `StationRadioReceiver` | 68, -4 |  |
| radio_recv_dorms | `StationRadioReceiver` | 12, 10 |  |
| radio_recv_janitor | `StationRadioReceiver` | 2, -35 |  |
| radio_recv_evac | `StationRadioReceiver` | 76, -2 |  |
| radio_recv_arrivals | `StationRadioReceiver` | -62, -2 |  |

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
| jukebox | `Jukebox` | 12, -13 | bar |
| radio_server | `StationRadioServer` | -23, -34 | reporter's office |
| radio_rig | `StationRadioRig` | -23, -33 | reporter's office, table |
| radio_player | `VinylPlayer` | -24, -33 | reporter's office, table |
| radio_vinyls | `CrateRadioHostVinyls` | -23, -35 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -23, -32 |  |
| radio_recv_studio | `StationRadioReceiver` | -25, -33 |  |
| radio_recv_bar | `StationRadioReceiver` | 1, -5 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 11, -2 |  |
| radio_recv_bridge | `StationRadioReceiver` | -32, -11 |  |
| radio_recv_hop | `StationRadioReceiver` | -15, -7 |  |
| radio_recv_cargo | `StationRadioReceiver` | 14, 23 |  |
| radio_recv_salvage | `StationRadioReceiver` | 21, 36 |  |
| radio_recv_medbay | `StationRadioReceiver` | 36, 7 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 32, 13 |  |
| radio_recv_security | `StationRadioReceiver` | -6, -25 |  |
| radio_recv_science | `StationRadioReceiver` | -10, 20 |  |
| radio_recv_robotics | `StationRadioReceiver` | -16, 13 |  |
| radio_recv_engineering | `StationRadioReceiver` | 33, -22 |  |
| radio_recv_atmos | `StationRadioReceiver` | 28, -33 |  |
| radio_recv_botany | `StationRadioReceiver` | 6, 15 |  |
| radio_recv_library | nicht platziert | | no free powered table in the room |
| radio_recv_chapel | `StationRadioReceiver` | -37, -23 |  |
| radio_recv_dorms | `StationRadioReceiver` | -36, -36 |  |
| radio_recv_janitor | `StationRadioReceiver` | -6, 8 |  |
| radio_recv_evac | `StationRadioReceiver` | -65, -32 |  |
| radio_recv_arrivals | `StationRadioReceiver` | -9, 43 |  |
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
| radio_server | `StationRadioServer` | -30, -26 | reporter's office |
| radio_rig | `StationRadioRig` | -33, -27 | reporter's office, table |
| radio_player | `VinylPlayer` | -30, -27 | reporter's office |
| radio_vinyls | `CrateRadioHostVinyls` | -29, -25 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -30, -25 |  |
| radio_recv_bar | `StationRadioReceiver` | 30, -42 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 41, -45 |  |
| radio_recv_bridge | `StationRadioReceiver` | -49, -45 |  |
| radio_recv_hop | `StationRadioReceiver` | 13, -59 |  |
| radio_recv_cargo | `StationRadioReceiver` | 22, -87 |  |
| radio_recv_salvage | `StationRadioReceiver` | 52, -100 |  |
| radio_recv_medbay | `StationRadioReceiver` | 14, -28 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 11, -78 |  |
| radio_recv_security | `StationRadioReceiver` | 65, -33 |  |
| radio_recv_science | `StationRadioReceiver` | -4, -23 |  |
| radio_recv_robotics | `StationRadioReceiver` | -15, -29 |  |
| radio_recv_engineering | `StationRadioReceiver` | -15, -61 |  |
| radio_recv_atmos | `StationRadioReceiver` | 29, -77 |  |
| radio_recv_botany | `StationRadioReceiver` | 7, -51 |  |
| radio_recv_library | `StationRadioReceiver` | -3, -67 |  |
| radio_recv_chapel | `StationRadioReceiver` | -20, -42 |  |
| radio_recv_dorms | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_evac | `StationRadioReceiver` | -25, -15 |  |
| radio_recv_arrivals | `StationRadioReceiver` | 6, -4 |  |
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
| radio_server | `StationRadioServer` | -24, 60 | library |
| radio_rig | `StationRadioRig` | -25, 60 | library, table |
| radio_player | `VinylPlayer` | -26, 60 | library, table |
| radio_vinyls | `CrateRadioHostVinyls` | -25, 61 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -24, 61 |  |
| radio_recv_studio | `StationRadioReceiver` | -22, 60 |  |
| radio_recv_bar | `StationRadioReceiver` | -18, 26 |  |
| radio_recv_kitchen | `StationRadioReceiver` | -7, 19 |  |
| radio_recv_bridge | `StationRadioReceiver` | 67, 54 |  |
| radio_recv_hop | `StationRadioReceiver` | 61, 45 |  |
| radio_recv_cargo | `StationRadioReceiver` | 5, -16 |  |
| radio_recv_salvage | `StationRadioReceiver` | 12, -30 |  |
| radio_recv_medbay | `StationRadioReceiver` | 2, 59 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 21, 36 |  |
| radio_recv_security | `StationRadioReceiver` | 30, 22 |  |
| radio_recv_science | `StationRadioReceiver` | 51, -15 |  |
| radio_recv_robotics | nicht platziert | | no free powered table in the room |
| radio_recv_engineering | `StationRadioReceiver` | 74, -13 |  |
| radio_recv_atmos | `StationRadioReceiver` | 65, -22 |  |
| radio_recv_botany | `StationRadioReceiver` | -7, 40 |  |
| radio_recv_library | `StationRadioReceiver` | -20, 48 |  |
| radio_recv_chapel | `StationRadioReceiver` | -14, 64 |  |
| radio_recv_dorms | `StationRadioReceiver` | 82, 14 |  |
| radio_recv_janitor | `StationRadioReceiver` | 2, 10 |  |
| radio_recv_evac | nicht platziert | | no free powered table in the room |
| radio_recv_arrivals | `StationRadioReceiver` | -42, -27 |  |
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
| radio_server | `StationRadioServer` | -10, -15 | library |
| radio_rig | `StationRadioRig` | -9, -13 | library, table |
| radio_player | `VinylPlayer` | -8, -13 | library, table |
| radio_vinyls | `CrateRadioHostVinyls` | -11, -12 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -10, -16 |  |
| radio_recv_studio | `StationRadioReceiver` | -9, -12 |  |
| radio_recv_bar | `StationRadioReceiver` | 23, 44 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 28, 58 |  |
| radio_recv_bridge | `StationRadioReceiver` | -53, 29 |  |
| radio_recv_hop | `StationRadioReceiver` | -29, 25 |  |
| radio_recv_cargo | `StationRadioReceiver` | 51, -22 |  |
| radio_recv_salvage | `StationRadioReceiver` | 64, -29 |  |
| radio_recv_medbay | `StationRadioReceiver` | -10, -48 |  |
| radio_recv_chemistry | `StationRadioReceiver` | -24, -36 |  |
| radio_recv_security | `StationRadioReceiver` | -36, 39 |  |
| radio_recv_science | nicht platziert | | no free powered table in the room |
| radio_recv_robotics | nicht platziert | | no free powered table in the room |
| radio_recv_engineering | `StationRadioReceiver` | 16, -15 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | `StationRadioReceiver` | 66, 43 |  |
| radio_recv_library | `StationRadioReceiver` | -4, -7 |  |
| radio_recv_chapel | `StationRadioReceiver` | 43, 34 |  |
| radio_recv_dorms | `StationRadioReceiver` | -12, 61 |  |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_evac | `StationRadioReceiver` | 19, -36 |  |
| radio_recv_arrivals | `StationRadioReceiver` | 17, 68 |  |

## hike

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| studio_add_1 | `TableWood` | -18, 13 | maintenance lounge |
| studio_add_2 | `TableWood` | -17, 13 | maintenance lounge |
| studio_add_3 | `ChairOfficeDark` | -17, 14 | maintenance lounge |
| slot_1 | `SlotMachine` | 29, 1 | row |
| slot_2 | `SlotMachine` | 30, 1 | row |
| atm_casino | `ATM` | 33, 1 | row |
| chip_exchanger | `ChipExchanger` | 34, 1 | row |
| atm_hop | `ATM` | 17, 28 | HoP line |
| register_bar | `CashRegister` | 19, 10 | counter |
| register_kitchen | `CashRegister` | 23, -2 | counter |
| fine_terminal | `FineTerminal` | 13, 1 |  |
| board_security | `TaskBoard` | -1, -17 |  |
| board_cargo | `TaskBoard` | 1, 27 |  |
| slot_highroller | nicht platziert | | no tile near 0,30 passes the rules (occupied 32, door 10, splits-path 4, walls-in-neighbour 4) |
| board_engineering | `TaskBoard` | -22, -5 |  |
| board_medical | nicht platziert | | no tile near 25,-19 passes the rules (occupied 28, walls-in-neighbour 8, no-wall-or-front 7, door 6) |
| board_science | nicht platziert | | no tile near 6,6 passes the rules (tile 16, occupied 4, door 2, mount 1) |
| board_service | `TaskBoard` | 24, 1 |  |
| jukebox | `Jukebox` | 22, 6 | bar |
| radio_server | `StationRadioServer` | -17, 15 | maintenance lounge |
| radio_rig | `StationRadioRig` | -17, 13 | maintenance lounge, table |
| radio_player | `VinylPlayer` | -18, 13 | maintenance lounge, table |
| radio_vinyls | `CrateRadioHostVinyls` | -13, 12 | pinned, breaks the placement rules! |
| radio_host_spawn | `SpawnPointRadioHost` | -18, 15 |  |
| radio_recv_studio | `StationRadioReceiver` | -16, 13 |  |
| radio_recv_bar | `StationRadioReceiver` | 19, 8 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 24, -6 |  |
| radio_recv_bridge | `StationRadioReceiver` | 28, 25 |  |
| radio_recv_hop | `StationRadioReceiver` | 17, 14 |  |
| radio_recv_cargo | `StationRadioReceiver` | 6, 28 |  |
| radio_recv_salvage | `StationRadioReceiver` | -11, 35 |  |
| radio_recv_medbay | `StationRadioReceiver` | 25, -21 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 28, -14 |  |
| radio_recv_security | `StationRadioReceiver` | 4, -8 |  |
| radio_recv_science | `StationRadioReceiver` | 3, 4 |  |
| radio_recv_engineering | `StationRadioReceiver` | -22, -2 |  |
| radio_recv_atmos | `StationRadioReceiver` | -44, 6 |  |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_dorms | `StationRadioReceiver` | 44, -7 |  |
| radio_recv_janitor | `StationRadioReceiver` | -9, -2 |  |
| radio_recv_evac | `StationRadioReceiver` | 43, 1 |  |
| radio_recv_arrivals | `StationRadioReceiver` | 21, 31 |  |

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
| jukebox | `Jukebox` | -9, 4 | bar |
| radio_server | `StationRadioServer` | -64, -63 | library |
| radio_rig | `StationRadioRig` | -66, -64 | library, table |
| radio_player | `VinylPlayer` | -63, -65 | library, table |
| radio_vinyls | `CrateRadioHostVinyls` | -61, -65 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -65, -63 |  |
| radio_recv_studio | `StationRadioReceiver` | -66, -65 |  |
| radio_recv_bar | `StationRadioReceiver` | -1, 9 |  |
| radio_recv_kitchen | `StationRadioReceiver` | -13, 8 |  |
| radio_recv_bridge | `StationRadioReceiver` | -14, 42 |  |
| radio_recv_hop | `StationRadioReceiver` | 2, 31 |  |
| radio_recv_cargo | `StationRadioReceiver` | 18, 0 |  |
| radio_recv_salvage | nicht platziert | | no free powered table in the room |
| radio_recv_medbay | `StationRadioReceiver` | -8, -7 |  |
| radio_recv_chemistry | nicht platziert | | no free powered table in the room |
| radio_recv_security | `StationRadioReceiver` | -38, 48 |  |
| radio_recv_science | `StationRadioReceiver` | 19, 13 |  |
| radio_recv_robotics | `StationRadioReceiver` | 16, 23 |  |
| radio_recv_engineering | nicht platziert | | no free powered table in the room |
| radio_recv_atmos | `StationRadioReceiver` | 12, -26 |  |
| radio_recv_botany | `StationRadioReceiver` | -29, 8 |  |
| radio_recv_library | `StationRadioReceiver` | -59, -64 |  |
| radio_recv_chapel | `StationRadioReceiver` | -64, -47 |  |
| radio_recv_dorms | `StationRadioReceiver` | 23, 36 |  |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_evac | `StationRadioReceiver` | -52, 25 |  |
| radio_recv_arrivals | `StationRadioReceiver` | -50, 5 |  |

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
| radio_server | `StationRadioServer` | -30, -47 | musician's room |
| radio_rig | `StationRadioRig` | -32, -46 | musician's room, table |
| radio_player | `VinylPlayer` | -32, -45 | musician's room, table |
| radio_vinyls | `CrateRadioHostVinyls` | -30, -48 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -31, -48 |  |
| radio_recv_studio | `StationRadioReceiver` | -32, -43 |  |
| radio_recv_bar | `StationRadioReceiver` | -22, 6 |  |
| radio_recv_kitchen | `StationRadioReceiver` | -5, 22 |  |
| radio_recv_bridge | `StationRadioReceiver` | 25, 9 |  |
| radio_recv_hop | `StationRadioReceiver` | 46, -5 |  |
| radio_recv_cargo | `StationRadioReceiver` | -50, 3 |  |
| radio_recv_medbay | `StationRadioReceiver` | -12, -34 |  |
| radio_recv_chemistry | nicht platziert | | no free powered table in the room |
| radio_recv_science | `StationRadioReceiver` | 11, -42 |  |
| radio_recv_robotics | `StationRadioReceiver` | -6, -49 |  |
| radio_recv_engineering | `StationRadioReceiver` | 8, 35 |  |
| radio_recv_atmos | `StationRadioReceiver` | -28, 13 |  |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_library | `StationRadioReceiver` | -9, 36 |  |
| radio_recv_chapel | nicht platziert | | no free powered table in the room |
| radio_recv_dorms | `StationRadioReceiver` | -39, -22 |  |
| radio_recv_janitor | `StationRadioReceiver` | 22, -5 |  |
| radio_recv_evac | `StationRadioReceiver` | 60, -11 |  |
| radio_recv_arrivals | `StationRadioReceiver` | -3, -62 |  |
| (von Hand) | `ComputerPeerReview` | -19, 32 | Peer-Review-Konsole |

## packed

| Platz | Prototyp | Kachel | Hinweis |
|---|---|---|---|
| studio_add_1 | `TableWood` | 14, 16 | dorm cabins |
| studio_add_2 | `TableWood` | 15, 16 | dorm cabins |
| studio_add_3 | `ChairOfficeDark` | 15, 15 | dorm cabins |
| studio_add_4 | `TableWood` | 16, 14 | dorm cabins |
| studio_add_5 | `PottedPlantRandom` | 14, 14 | dorm cabins |
| studio_add_6 | `WaterCooler` | 14, 12 | dorm cabins |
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
| jukebox | `Jukebox` | 34, -3 | bar |
| radio_server | `StationRadioServer` | 16, 16 | pinned, breaks the placement rules! |
| radio_rig | `StationRadioRig` | 15, 16 | pinned |
| radio_player | `VinylPlayer` | 14, 16 | pinned |
| radio_vinyls | `CrateRadioHostVinyls` | 15, 12 | pinned, breaks the placement rules! |
| radio_host_spawn | `SpawnPointRadioHost` | 16, 15 |  |
| radio_recv_studio | `StationRadioReceiver` | 16, 14 |  |
| radio_recv_bar | `StationRadioReceiver` | 33, -5 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 35, -11 |  |
| radio_recv_bridge | `StationRadioReceiver` | 26, 47 |  |
| radio_recv_hop | `StationRadioReceiver` | 16, -6 |  |
| radio_recv_cargo | `StationRadioReceiver` | 18, 24 |  |
| radio_recv_salvage | nicht platziert | | no free powered table in the room |
| radio_recv_medbay | `StationRadioReceiver` | 51, 4 |  |
| radio_recv_chemistry | nicht platziert | | no free powered table in the room |
| radio_recv_security | nicht platziert | | no free powered table in the room |
| radio_recv_science | `StationRadioReceiver` | 54, 17 |  |
| radio_recv_robotics | `StationRadioReceiver` | 48, 11 |  |
| radio_recv_engineering | `StationRadioReceiver` | 18, -27 |  |
| radio_recv_atmos | `StationRadioReceiver` | 38, -30 |  |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_library | `StationRadioReceiver` | 10, 4 |  |
| radio_recv_chapel | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | `StationRadioReceiver` | 5, -4 |  |
| radio_recv_evac | `StationRadioReceiver` | -2, -4 |  |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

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
| radio_server | `StationRadioServer` | -54, -36 | musician's room |
| radio_rig | `StationRadioRig` | -56, -37 | musician's room, table |
| radio_player | `VinylPlayer` | -56, -38 | musician's room, table |
| radio_vinyls | `CrateRadioHostVinyls` | -55, -36 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -53, -36 |  |
| radio_recv_studio | `StationRadioReceiver` | -56, -39 |  |
| radio_recv_bar | `StationRadioReceiver` | -63, -32 |  |
| radio_recv_kitchen | `StationRadioReceiver` | -54, -30 |  |
| radio_recv_bridge | `StationRadioReceiver` | -64, 7 |  |
| radio_recv_hop | `StationRadioReceiver` | -53, -8 |  |
| radio_recv_cargo | nicht platziert | | no free powered table in the room |
| radio_recv_salvage | `StationRadioReceiver` | -94, 28 |  |
| radio_recv_medbay | `StationRadioReceiver` | -38, -31 |  |
| radio_recv_chemistry | `StationRadioReceiver` | -41, -22 |  |
| radio_recv_security | `StationRadioReceiver` | -92, -18 |  |
| radio_recv_science | `StationRadioReceiver` | -123, -51 |  |
| radio_recv_robotics | nicht platziert | | no free powered table in the room |
| radio_recv_engineering | `StationRadioReceiver` | -112, -34 |  |
| radio_recv_atmos | `StationRadioReceiver` | -122, -1 |  |
| radio_recv_botany | `StationRadioReceiver` | -61, -24 |  |
| radio_recv_library | `StationRadioReceiver` | -52, -55 |  |
| radio_recv_chapel | `StationRadioReceiver` | -55, -45 |  |
| radio_recv_dorms | `StationRadioReceiver` | -67, -56 |  |
| radio_recv_janitor | `StationRadioReceiver` | -18, -5 |  |
| radio_recv_evac | nicht platziert | | no free powered table in the room |
| radio_recv_arrivals | `StationRadioReceiver` | -19, 16 |  |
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
| jukebox | `Jukebox` | 0, 5 | bar |
| radio_server | `StationRadioServer` | -6, -4 | musician's room |
| radio_rig | `StationRadioRig` | -6, -5 | musician's room, table |
| radio_player | `VinylPlayer` | -4, 4 | musician's room, table |
| radio_vinyls | `CrateRadioHostVinyls` | -5, -2 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -6, -3 |  |
| radio_recv_bar | nicht platziert | | no free powered table in the room |
| radio_recv_kitchen | nicht platziert | | no free powered table in the room |
| radio_recv_bridge | nicht platziert | | no free powered table in the room |
| radio_recv_cargo | `StationRadioReceiver` | -3, 7 |  |
| radio_recv_medbay | `StationRadioReceiver` | 6, -1 |  |
| radio_recv_chemistry | nicht platziert | | no free powered table in the room |
| radio_recv_security | `StationRadioReceiver` | 16, -5 |  |
| radio_recv_science | nicht platziert | | no free powered table in the room |
| radio_recv_engineering | `StationRadioReceiver` | -19, 2 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_evac | nicht platziert | | no free powered table in the room |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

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
| jukebox | nicht platziert | | no public bar on this map |
| radio_server | nicht platziert | | no reporter's office, library, musician's room or theatre on this map |
| radio_rig | nicht platziert | | no reporter's office, library, musician's room or theatre on this map |
| radio_player | nicht platziert | | no reporter's office, library, musician's room or theatre on this map |
| radio_vinyls | nicht platziert | | no reporter's office, library, musician's room or theatre on this map |
| radio_host_spawn | nicht platziert | | no reporter's office, library, musician's room or theatre on this map |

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
| radio_server | `StationRadioServer` | -24, 28 | pinned, breaks the placement rules! |
| radio_rig | `StationRadioRig` | -24, 29 | pinned, breaks the placement rules! |
| radio_player | `VinylPlayer` | -23, 30 | pinned |
| radio_vinyls | `CrateRadioHostVinyls` | -21, 30 | pinned, breaks the placement rules! |
| radio_host_spawn | `SpawnPointRadioHost` | -22, 28 | pinned, breaks the placement rules! |
| radio_recv_studio | `StationRadioReceiver` | -20, 30 | pinned |
| radio_recv_bar | `StationRadioReceiver` | -6, -5 |  |
| radio_recv_kitchen | `StationRadioReceiver` | -15, -2 |  |
| radio_recv_bridge | `StationRadioReceiver` | 2, 31 |  |
| radio_recv_hop | `StationRadioReceiver` | 7, 18 |  |
| radio_recv_cargo | `StationRadioReceiver` | 14, 12 |  |
| radio_recv_salvage | `StationRadioReceiver` | 27, 15 |  |
| radio_recv_medbay | nicht platziert | | no free powered table in the room |
| radio_recv_chemistry | `StationRadioReceiver` | 11, 1 |  |
| radio_recv_security | `StationRadioReceiver` | -5, 12 |  |
| radio_recv_science | `StationRadioReceiver` | -18, -24 |  |
| radio_recv_robotics | `StationRadioReceiver` | -1, -28 |  |
| radio_recv_engineering | `StationRadioReceiver` | 31, 6 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | `StationRadioReceiver` | -21, -3 |  |
| radio_recv_library | `StationRadioReceiver` | 8, -29 |  |
| radio_recv_chapel | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_arrivals | `StationRadioReceiver` | -48, -10 |  |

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
| radio_server | `StationRadioServer` | -37, -27 | reporter's office |
| radio_rig | `StationRadioRig` | -37, -25 | reporter's office, table |
| radio_player | `VinylPlayer` | -34, -26 | reporter's office, table |
| radio_vinyls | `CrateRadioHostVinyls` | -38, -26 |  |
| radio_host_spawn | `SpawnPointRadioHost` | -38, -27 |  |
| radio_recv_bar | `StationRadioReceiver` | 14, -9 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 6, -14 |  |
| radio_recv_bridge | `StationRadioReceiver` | -10, 41 |  |
| radio_recv_hop | `StationRadioReceiver` | 26, 48 |  |
| radio_recv_cargo | `StationRadioReceiver` | 49, -18 |  |
| radio_recv_medbay | `StationRadioReceiver` | -8, -43 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 6, -57 |  |
| radio_recv_security | nicht platziert | | no free powered table in the room |
| radio_recv_science | `StationRadioReceiver` | 52, 10 |  |
| radio_recv_robotics | `StationRadioReceiver` | 52, 28 |  |
| radio_recv_engineering | `StationRadioReceiver` | -57, 11 |  |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | `StationRadioReceiver` | 3, -20 |  |
| radio_recv_library | `StationRadioReceiver` | -15, -17 |  |
| radio_recv_chapel | `StationRadioReceiver` | -9, -11 |  |
| radio_recv_dorms | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | `StationRadioReceiver` | -7, -25 |  |
| radio_recv_evac | `StationRadioReceiver` | -1, -67 |  |
| radio_recv_arrivals | `StationRadioReceiver` | -68, -15 |  |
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
| jukebox | `Jukebox` | 56, 70 | bar |
| radio_server | `StationRadioServer` | 83, 40 | library |
| radio_rig | `StationRadioRig` | 82, 42 | library, table |
| radio_player | `VinylPlayer` | 81, 38 | library, table |
| radio_vinyls | `CrateRadioHostVinyls` | 80, 40 |  |
| radio_host_spawn | `SpawnPointRadioHost` | 82, 40 |  |
| radio_recv_studio | `StationRadioReceiver` | 81, 42 |  |
| radio_recv_bar | `StationRadioReceiver` | 51, 73 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 44, 78 |  |
| radio_recv_bridge | `StationRadioReceiver` | 14, 48 |  |
| radio_recv_hop | `StationRadioReceiver` | 32, 63 |  |
| radio_recv_cargo | `StationRadioReceiver` | 84, 88 |  |
| radio_recv_medbay | `StationRadioReceiver` | 63, 46 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 64, 55 |  |
| radio_recv_security | `StationRadioReceiver` | 43, 38 |  |
| radio_recv_science | `StationRadioReceiver` | 16, 90 |  |
| radio_recv_robotics | `StationRadioReceiver` | 16, 83 |  |
| radio_recv_engineering | nicht platziert | | no free powered table in the room |
| radio_recv_atmos | nicht platziert | | no free powered table in the room |
| radio_recv_botany | `StationRadioReceiver` | 61, 74 |  |
| radio_recv_library | `StationRadioReceiver` | 80, 36 |  |
| radio_recv_chapel | `StationRadioReceiver` | 80, 55 |  |
| radio_recv_dorms | `StationRadioReceiver` | 36, 90 |  |
| radio_recv_janitor | nicht platziert | | no free powered table in the room |
| radio_recv_evac | nicht platziert | | no free powered table in the room |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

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
| jukebox | `Jukebox` | 67, 95 | bar |
| radio_server | `StationRadioServer` | 56, 89 | theatre |
| radio_rig | `StationRadioRig` | 54, 89 | theatre |
| radio_player | `VinylPlayer` | 54, 90 | theatre |
| radio_vinyls | `CrateRadioHostVinyls` | 57, 90 |  |
| radio_host_spawn | `SpawnPointRadioHost` | 57, 89 |  |
| radio_recv_bar | `StationRadioReceiver` | 57, 100 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 64, 85 |  |
| radio_recv_bridge | `StationRadioReceiver` | 76, 60 |  |
| radio_recv_hop | nicht platziert | | no free powered table in the room |
| radio_recv_cargo | `StationRadioReceiver` | 73, 36 |  |
| radio_recv_salvage | `StationRadioReceiver` | 92, 23 |  |
| radio_recv_medbay | `StationRadioReceiver` | 128, 53 |  |
| radio_recv_chemistry | `StationRadioReceiver` | 119, 46 |  |
| radio_recv_security | `StationRadioReceiver` | 116, 95 |  |
| radio_recv_science | `StationRadioReceiver` | 111, 75 |  |
| radio_recv_robotics | `StationRadioReceiver` | 98, 74 |  |
| radio_recv_engineering | nicht platziert | | no free powered table in the room |
| radio_recv_atmos | `StationRadioReceiver` | 31, 50 |  |
| radio_recv_botany | `StationRadioReceiver` | 55, 87 |  |
| radio_recv_library | `StationRadioReceiver` | 45, 100 |  |
| radio_recv_chapel | `StationRadioReceiver` | 42, 93 |  |
| radio_recv_dorms | nicht platziert | | no free powered table in the room |
| radio_recv_janitor | `StationRadioReceiver` | 112, 39 |  |
| radio_recv_evac | `StationRadioReceiver` | 16, 75 |  |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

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
| radio_server | `StationRadioServer` | 11, -5 | musician's room |
| radio_rig | `StationRadioRig` | 12, -2 | musician's room, table |
| radio_player | `VinylPlayer` | 15, -6 | musician's room, table |
| radio_vinyls | `CrateRadioHostVinyls` | 11, -4 |  |
| radio_host_spawn | `SpawnPointRadioHost` | 11, -6 |  |
| radio_recv_studio | `StationRadioReceiver` | 9, 1 |  |
| radio_recv_bar | `StationRadioReceiver` | 1, -6 |  |
| radio_recv_kitchen | `StationRadioReceiver` | 3, 5 |  |
| radio_recv_bridge | `StationRadioReceiver` | -49, -16 |  |
| radio_recv_hop | `StationRadioReceiver` | -56, -27 |  |
| radio_recv_cargo | `StationRadioReceiver` | 57, -16 |  |
| radio_recv_salvage | `StationRadioReceiver` | 73, -11 |  |
| radio_recv_medbay | `StationRadioReceiver` | 6, -45 |  |
| radio_recv_chemistry | `StationRadioReceiver` | -7, -34 |  |
| radio_recv_security | nicht platziert | | no free powered table in the room |
| radio_recv_science | `StationRadioReceiver` | 61, -40 |  |
| radio_recv_robotics | `StationRadioReceiver` | 74, -37 |  |
| radio_recv_engineering | `StationRadioReceiver` | -46, -45 |  |
| radio_recv_atmos | `StationRadioReceiver` | -34, -62 |  |
| radio_recv_botany | `StationRadioReceiver` | 3, -15 |  |
| radio_recv_library | `StationRadioReceiver` | -4, -13 |  |
| radio_recv_chapel | `StationRadioReceiver` | -69, -6 |  |
| radio_recv_dorms | `StationRadioReceiver` | 85, -33 |  |
| radio_recv_janitor | `StationRadioReceiver` | 17, -14 |  |
| radio_recv_evac | `StationRadioReceiver` | 85, -17 |  |
| radio_recv_arrivals | nicht platziert | | no free powered table in the room |

## Nicht vom Werkzeug bearbeitet

- `centcomm`: bekommt keine Geräte.
