# Double Jump Adventure

Ein einfaches 2D-Platformer-Spiel mit pygame, das eine Double-Jump-Mechanik beinhaltet.

## Spielbeschreibung

In diesem Spiel steuern Sie einen blauen Charakter, der durch verschiedene Plattformen springen kann. Das Besondere: Sie können einen Doppelsprung ausführen!

### Spielziel
- Sammeln Sie alle goldenen Münzen (★)
- Vermeiden Sie es, vom Bildschirm zu fallen
- Erreichen Sie den höchstmöglichen Score

### Steuerung
- **Pfeiltasten Links/Rechts** oder **A/D**: Bewegung
- **Leertaste**: Springen / Doppelsprung
- **R**: Spiel neustarten (nach Game Over)
- **ESC**: Spiel beenden

### Spielmechaniken
- **Double Jump**: Sie können in der Luft ein zweites Mal springen
- **Physik**: Realistische Schwerkraft und Sprungmechanik
- **Score System**: 10 Punkte pro gesammelter Münze
- **Animierte Münzen**: Die Münzen schweben und glänzen

## Installation und Start

1. Stellen Sie sicher, dass Python 3.x installiert ist
2. Installieren Sie pygame:
   ```
   pip install pygame
   ```
3. Starten Sie das Spiel:
   ```
   python main.py
   ```

## Projektstruktur

- `main.py` - Hauptspielschleife und Spiellogik
- `player.py` - Spielercharakter mit Double-Jump-Mechanik
- `game_objects.py` - Plattformen und Münzen
- `README.md` - Diese Datei

## Features

- ✅ Double Jump Mechanik
- ✅ Physik-basierte Bewegung
- ✅ Kollisionserkennung
- ✅ Animierte Spielelemente
- ✅ Score System
- ✅ Game Over und Restart Funktionalität
- ✅ Visuelle Sprung-Indikatoren

## Technische Details

- **Engine**: pygame
- **Auflösung**: 800x600 Pixel
- **FPS**: 60
- **Sprachen**: Python 3.x

Viel Spaß beim Spielen!