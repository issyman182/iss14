# Vorschaubilder der Maps

Die Vorschaubilder werden von einem Skript gezeichnet, nicht von Hand und nicht vom Spiel selbst: `Tools/iss14_map_preview.py`.

Das Skript liest die Map-Datei, zeichnet die Bodenkacheln und darüber die Sprites der Prototypen aus `Resources/Textures`. Es braucht keinen Build des Spiels, nur Python mit Pillow und PyYAML. Es ist ein Schema und kein Screenshot: keine Beleuchtung, Wände ohne geglättete Kanten, Kabel und Rohre unter dem Boden fehlen.

## Ausschnitt oder ganze Map

```
python Tools/iss14_map_preview.py Resources/Maps/packed.yml X Y [RADIUS] bild.png
```

`X Y` ist die Kachel in der Bildmitte, `RADIUS` die halbe Kantenlänge in Kacheln. Jede Kachel wird 64 Pixel groß.

Die Übersicht der Kepler-Station entstand so:

```
python Tools/iss14_map_preview.py Resources/Maps/kepler.yml 0 -3 62 kepler_full.png
```

Das ergibt 8000 x 8000 Pixel und dauert etwa fünf Minuten. Das Bild wurde danach nur zugeschnitten und auf 3650 x 2875 Pixel verkleinert.

## Vorschau der Geräte-Platzierung

```
python Tools/iss14_place_devices.py --preview vorschau Resources/Maps/*.yml
```

Dabei entsteht pro Map ein Bild mit einem Ausschnitt je Gerät, das geplante Gerät ist markiert. Ohne `--write` wird an den Maps nichts geändert.

## Renderer des Spiels

Für Bilder im Stil des Upstream-Wikis gibt es zusätzlich `Content.MapRenderer` (`dotnet run --project Content.MapRenderer -- <MapId>`). Der braucht einen vollständigen Build und wird für die Vorschaubilder hier bisher nicht benutzt.
