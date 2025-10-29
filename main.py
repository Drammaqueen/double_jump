import pygame
import sys
import random
import os
import math
from typing import List, Tuple

from player import Player
from game_objects import Platform, Coin, Robot, Lock, Boss, PickupArrow, Bird
from menu import StartMenu, InstructionMenu
from graphics_utils import GraphicsUtils

# Initialisierung von pygame
pygame.init()
pygame.mixer.init()  # Mixer für Musik und Sounds initialisieren

# Konstanten
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
FPS = 60  # Normale Geschwindigkeit für bessere Spielbarkeit

# Farben - Erweiterte Farbpalette für schönere Grafiken
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
GREEN = (50, 255, 50)
RED = (255, 50, 50)
BROWN = (139, 69, 19)
YELLOW = (255, 255, 0)

# Neue schöne Farben
DARK_BLUE = (25, 75, 150)
LIGHT_BLUE = (100, 200, 255)
GOLD = (255, 215, 0)
SILVER = (192, 192, 192)
PURPLE = (128, 0, 128)
ORANGE = (255, 165, 0)
PINK = (255, 192, 203)
CYAN = (0, 255, 255)
LIME = (0, 255, 0)
MAGENTA = (255, 0, 255)

# Gradient-Farben für Hintergründe
SKY_BLUE_TOP = (135, 206, 250)
SKY_BLUE_BOTTOM = (70, 130, 180)
SUNSET_TOP = (255, 94, 77)
SUNSET_BOTTOM = (255, 154, 0)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Double Jump Adventure")
        self.clock = pygame.time.Clock()
        self.running = True
        self.score = 0
        self.level = 1
        self.max_level = 10  # Erweitert auf 10 Level mit Boss auf Level 10
        self.level_complete = False
        self.lives = 3  # Leben-System
        self.max_lives = 3
        self.invulnerable = False  # Unverwundbarkeit nach Treffer
        self.invulnerable_time = 0
        self.is_boss_level = False  # Boss-Level Flag
        self.boss = None  # Boss-Gegner
        self.font = pygame.font.Font(None, 36)
        self.big_font = pygame.font.Font(None, 72)
        
        # Menü-System
        self.game_state = "menu"  # "menu", "instructions", "playing", "game_over"
        self.start_menu = StartMenu(self.screen, self.font, self.big_font)
        self.instruction_menu = InstructionMenu(self.screen, self.font, self.big_font)
        
        # Spielobjekte
        self.player = None
        self.platforms = []
        self.coins = []
        self.robots = []
        self.birds = []  # Böse Vögel
        self.lock = None
        self.pickup_arrows = []  # Pfeile die im Level herumliegen
        
        # Zielsystem
        self.mouse_pos = (0, 0)
        self.show_aim_line = False
        
        # Musik und Sound-System
        self.music_playing = False
        self.sound_enabled = True
        # Verfügbare Skins (Name -> Farbsatz)
        self.available_skins = [
            {
                'name': 'Default',
                'type': 'color',
                'body_color': (100, 50, 25),
                'skin_color': (255, 220, 177),
                'sword_color': (192, 192, 192),
                'cape_color': (150, 0, 0),
                'bow_color': (139, 69, 19),
                'arrow_color': (160, 82, 45)
            },
            {
                'name': 'Forest',
                'type': 'color',
                'body_color': (34, 85, 34),
                'skin_color': (230, 200, 160),
                'sword_color': (170, 170, 170),
                'cape_color': (20, 120, 60),
                'bow_color': (100, 60, 30),
                'arrow_color': (120, 80, 40)
            },
            {
                'name': 'Ice',
                'type': 'color',
                'body_color': (180, 210, 230),
                'skin_color': (240, 230, 220),
                'sword_color': (220, 240, 255),
                'cape_color': (100, 180, 220),
                'bow_color': (160, 200, 220),
                'arrow_color': (180, 200, 220)
            }
        ]
        
        # Lade zusätzliche Sprite-Skins aus dem skins Ordner
        self.load_sprite_skins()
        self.selected_skin_index = 0
        self.player_skin = None

        # Lade Sounds
        self.load_sounds()

        # Spiel startet im Menü-Modus
        # setup_game() wird erst aufgerufen wenn "Spiel starten" gewählt wird
    
    def load_sounds(self):
        """Lädt alle Sound-Dateien"""
        try:
            # Erstelle einfache Sounds mit pygame.mixer
            # Da wir keine echten Sound-Dateien haben, erstellen wir sie programmiert
            
            # Hintergrundmusik starten
            if not self.music_playing:
                # Erstelle eine simple Melodie
                self.start_background_music()
                
            # Sound-Effekte werden live generiert
            self.sounds_loaded = True
            
        except Exception as e:
            print(f"Sound-Fehler: {e}")
            self.sound_enabled = False
    
    def start_background_music(self):
        """Startet die Hintergrundmusik"""
        try:
            # Da wir keine Musik-Datei haben, erstellen wir eine simple Loop
            # Hier würde normalerweise pygame.mixer.music.load("music.mp3") stehen
            self.music_playing = True
            print("🎵 Hintergrundmusik gestartet!")
        except:
            self.music_playing = False

    def load_sprite_skins(self):
        """Lädt Sprite-basierte Skins aus dem skins Ordner"""
        skins_folder = "skins"
        if not os.path.exists(skins_folder):
            return
            
        try:
            for filename in os.listdir(skins_folder):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                    filepath = os.path.join(skins_folder, filename)
                    try:
                        # Lade das Bild
                        sprite = pygame.image.load(filepath)
                        # Skaliere es auf Spielergröße (45x60)
                        sprite = pygame.transform.scale(sprite, (45, 60))
                        
                        # Name aus Dateiname ableiten
                        name = os.path.splitext(filename)[0].replace('-', ' ').title()
                        
                        # Füge Sprite-Skin zur Liste hinzu
                        sprite_skin = {
                            'name': name,
                            'type': 'sprite',
                            'sprite': sprite,
                            'filepath': filepath
                        }
                        self.available_skins.append(sprite_skin)
                        print(f"✅ Sprite-Skin geladen: {name}")
                        
                    except Exception as e:
                        print(f"❌ Fehler beim Laden von {filename}: {e}")
                        
        except Exception as e:
            print(f"❌ Fehler beim Scannen des skins Ordners: {e}")
    
    def play_sound(self, sound_type):
        """Spielt einen Sound-Effekt ab"""
        if not self.sound_enabled:
            return
            
        try:
            # Erstelle verschiedene Sound-Effekte
            if sound_type == "jump":
                # Sprung-Sound (hoher Ton)
                self.create_sound_effect(440, 0.1)  # A4 Note
            elif sound_type == "coin":
                # Münz-Sound (heller Ton)
                self.create_sound_effect(880, 0.15)  # A5 Note
            elif sound_type == "sword":
                # Schwert-Sound (mittlerer Ton)
                self.create_sound_effect(330, 0.2)  # E4 Note
            elif sound_type == "arrow":
                # Pfeil-Sound (schneller hoher Ton)
                self.create_sound_effect(660, 0.1)  # E5 Note
            elif sound_type == "hurt":
                # Schmerz-Sound (tiefer Ton)
                self.create_sound_effect(220, 0.3)  # A3 Note
            elif sound_type == "pickup":
                # Pickup-Sound (angenehmer Ton)
                self.create_sound_effect(523, 0.2)  # C5 Note
            elif sound_type == "unlock":
                # Schloss-Sound (Erfolgs-Akkord)
                self.create_sound_effect(523, 0.3)  # C5 Note
            elif sound_type == "boss_hit":
                # Boss-Treffer (mächtiger Ton)
                self.create_sound_effect(110, 0.4)  # A2 Note
            elif sound_type == "soul":
                # Seelen-Sound (magischer, hoher Ton mit Nachhall)
                self.create_sound_effect(1000, 0.5)  # Sehr hoher, magischer Ton
                
        except Exception as e:
            print(f"Sound-Effekt Fehler: {e}")
    
    def create_sound_effect(self, frequency, duration):
        """Erstellt einen einfachen Sound-Effekt"""
        try:
            import numpy as np
            
            # Sound-Parameter
            sample_rate = 22050
            frames = int(duration * sample_rate)
            
            # Erzeuge eine Sinuswelle
            wave_array = np.sin(2 * np.pi * frequency * np.linspace(0, duration, frames))
            
            # Fade-out für sanfteren Klang
            fade_frames = frames // 4
            for i in range(fade_frames):
                wave_array[-(i+1)] *= (i / fade_frames)
            
            # Konvertiere zu pygame Sound (korrigiert für C-contiguous)
            wave_array = (wave_array * 32767).astype(np.int16)
            
            # Erstelle stereo array richtig
            stereo_array = np.column_stack((wave_array, wave_array))
            stereo_array = np.ascontiguousarray(stereo_array)
            
            sound = pygame.sndarray.make_sound(stereo_array)
            sound.set_volume(0.3)  # Leiser machen
            sound.play()
            
        except ImportError:
            # Fallback ohne numpy - einfacher Beep
            print(f"🔊 {frequency}Hz Sound!")
        except Exception as e:
            # Einfacher Fallback - nur Text-Ausgabe
            print(f"🔊 Sound: {frequency}Hz für {duration}s")
    
    def toggle_music(self):
        """Schaltet die Musik ein oder aus"""
        if self.music_playing:
            self.music_playing = False
            self.sound_enabled = False
            print("🔇 Musik ausgeschaltet")
        else:
            self.music_playing = True
            self.sound_enabled = True
            print("🎵 Musik eingeschaltet")
            self.start_background_music()

    def select_skin(self):
        """Zeigt eine einfache Skin-Auswahl vor Spielstart."""
        selecting = True
        clock = pygame.time.Clock()

        while selecting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RIGHT:
                        self.selected_skin_index = (self.selected_skin_index + 1) % len(self.available_skins)
                    elif event.key == pygame.K_LEFT:
                        self.selected_skin_index = (self.selected_skin_index - 1) % len(self.available_skins)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        selecting = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = event.pos
                    # check clicks on skin option boxes
                    box_w = 180
                    box_h = 80
                    start_x = 80
                    gap = 40
                    for i in range(len(self.available_skins)):
                        bx = start_x + i * (box_w + gap)
                        by = WINDOW_HEIGHT // 2 - box_h // 2
                        if bx <= mx <= bx + box_w and by <= my <= by + box_h:
                            self.selected_skin_index = i
                            selecting = False

            # Draw selection screen
            self.screen.fill((30, 30, 40))
            title = pygame.font.Font(None, 48).render("Wähle deinen Skin", True, (240, 240, 240))
            self.screen.blit(title, (WINDOW_WIDTH//2 - title.get_width()//2, 40))

            # Draw options
            box_w = 180
            box_h = 80
            start_x = 80
            gap = 40
            for i, skin in enumerate(self.available_skins):
                bx = start_x + i * (box_w + gap)
                by = WINDOW_HEIGHT // 2 - box_h // 2
                rect = pygame.Rect(bx, by, box_w, box_h)
                color = (80, 80, 80) if i != self.selected_skin_index else (200, 200, 90)
                pygame.draw.rect(self.screen, color, rect)
                name_surf = pygame.font.Font(None, 28).render(skin['name'], True, (0,0,0))
                self.screen.blit(name_surf, (bx + 10, by + 10))
                
                # Unterschiedliche Vorschau je nach Skin-Typ
                if skin.get('type') == 'sprite':
                    # Sprite-Vorschau
                    sprite = skin['sprite']
                    # Skaliere für Vorschau
                    preview_sprite = pygame.transform.scale(sprite, (60, 20))
                    self.screen.blit(preview_sprite, (bx + 10, by + 40))
                else:
                    # Farb-Vorschau (original)
                    pygame.draw.rect(self.screen, skin['body_color'], (bx + 10, by + 40, 40, 20))
                    pygame.draw.rect(self.screen, skin['cape_color'], (bx + 60, by + 40, 40, 20))
                    pygame.draw.rect(self.screen, skin['arrow_color'], (bx + 110, by + 40, 40, 20))

            # Draw preview of the player with selected skin
            preview_skin = self.available_skins[self.selected_skin_index]
            preview_player = Player(WINDOW_WIDTH//2 - 22, WINDOW_HEIGHT//2 + 120)
            preview_player.apply_skin(preview_skin)
            preview_player.draw(self.screen)

            instr = pygame.font.Font(None, 24).render("←/→ auswählen — ENTER/SPACE bestätigen", True, (220,220,220))
            self.screen.blit(instr, (WINDOW_WIDTH//2 - instr.get_width()//2, WINDOW_HEIGHT - 60))

            pygame.display.flip()
            clock.tick(30)

        # Set selected skin for when player is created
        self.player_skin = self.available_skins[self.selected_skin_index]
    
    def setup_game(self):
        """Initialisiert das Spiel und erstellt alle Objekte"""
        # Prüfe ob Boss-Level
        self.is_boss_level = (self.level == 10)
        
        # Boss zurücksetzen (wichtig!)
        self.boss = None
        
        # Erstelle Spieler (angepasst für größere Spielerfigur)
        self.player = Player(100, WINDOW_HEIGHT - 170)  # Höher spawnen wegen größerer Figur
        # Wende gewählten Skin an (falls vorhanden)
        try:
            self.player.apply_skin(self.player_skin)
        except Exception:
            pass
        
        # Erstelle Plattformen
        self.create_platforms()
        
        # Erstelle Münzen
        self.create_coins()
        
        # Erstelle Roboter oder Boss
        if self.is_boss_level:
            self.create_boss()
        else:
            self.create_robots()
            self.create_birds()  # Vögel hinzufügen
        
        # Erstelle Schloss
        self.lock = Lock(400, 30)  # Zentral oben
        
        # Erstelle Pickup-Pfeile
        self.create_pickup_arrows()
    
    def create_platforms(self):
        """Erstellt die Plattformen im Spiel basierend auf dem aktuellen Level"""
        self.platforms.clear()  # Alte Plattformen löschen
        
        # Boden (immer vorhanden)
        self.platforms.append(Platform(0, WINDOW_HEIGHT - 50, WINDOW_WIDTH, 50))
        
        # Level-spezifische Plattformen
        if self.level == 1:
            # Level 1 - Einfach
            self.platforms.append(Platform(200, WINDOW_HEIGHT - 200, 150, 20))
            self.platforms.append(Platform(400, WINDOW_HEIGHT - 300, 150, 20))
            self.platforms.append(Platform(100, WINDOW_HEIGHT - 400, 120, 20))
        
        elif self.level == 2:
            # Level 2 - Mittelschwer
            self.platforms.append(Platform(150, WINDOW_HEIGHT - 180, 120, 20))
            self.platforms.append(Platform(350, WINDOW_HEIGHT - 280, 120, 20))
            self.platforms.append(Platform(550, WINDOW_HEIGHT - 200, 120, 20))
            self.platforms.append(Platform(250, WINDOW_HEIGHT - 400, 100, 20))
            self.platforms.append(Platform(500, WINDOW_HEIGHT - 480, 100, 20))
        
        elif self.level == 3:
            # Level 3 - Schwer
            self.platforms.append(Platform(100, WINDOW_HEIGHT - 150, 80, 20))
            self.platforms.append(Platform(250, WINDOW_HEIGHT - 250, 80, 20))
            self.platforms.append(Platform(450, WINDOW_HEIGHT - 180, 80, 20))
            self.platforms.append(Platform(600, WINDOW_HEIGHT - 320, 80, 20))
            self.platforms.append(Platform(150, WINDOW_HEIGHT - 420, 80, 20))
            self.platforms.append(Platform(400, WINDOW_HEIGHT - 500, 80, 20))
        
        elif self.level == 4:
            # Level 4 - Sehr schwer
            self.platforms.append(Platform(50, WINDOW_HEIGHT - 160, 60, 20))
            self.platforms.append(Platform(200, WINDOW_HEIGHT - 220, 60, 20))
            self.platforms.append(Platform(350, WINDOW_HEIGHT - 180, 60, 20))
            self.platforms.append(Platform(500, WINDOW_HEIGHT - 280, 60, 20))
            self.platforms.append(Platform(650, WINDOW_HEIGHT - 200, 60, 20))
            self.platforms.append(Platform(100, WINDOW_HEIGHT - 380, 60, 20))
            self.platforms.append(Platform(300, WINDOW_HEIGHT - 460, 60, 20))
            self.platforms.append(Platform(550, WINDOW_HEIGHT - 520, 60, 20))
        
        elif self.level >= 5 and self.level <= 9:
            # Level 5-9 - Extrem schwer
            self.platforms.append(Platform(80, WINDOW_HEIGHT - 140, 50, 20))
            self.platforms.append(Platform(200, WINDOW_HEIGHT - 200, 50, 20))
            self.platforms.append(Platform(320, WINDOW_HEIGHT - 160, 50, 20))
            self.platforms.append(Platform(440, WINDOW_HEIGHT - 240, 50, 20))
            self.platforms.append(Platform(560, WINDOW_HEIGHT - 180, 50, 20))
            self.platforms.append(Platform(680, WINDOW_HEIGHT - 280, 50, 20))
            self.platforms.append(Platform(120, WINDOW_HEIGHT - 320, 50, 20))
            self.platforms.append(Platform(280, WINDOW_HEIGHT - 400, 50, 20))
            self.platforms.append(Platform(450, WINDOW_HEIGHT - 480, 50, 20))
            self.platforms.append(Platform(620, WINDOW_HEIGHT - 540, 50, 20))
        
        elif self.level == 10:
            # Boss Arena - Spezielle Boss-Plattformen
            self.platforms.append(Platform(150, WINDOW_HEIGHT - 200, 100, 20))
            self.platforms.append(Platform(350, WINDOW_HEIGHT - 300, 100, 20))
            self.platforms.append(Platform(550, WINDOW_HEIGHT - 200, 100, 20))
            self.platforms.append(Platform(250, WINDOW_HEIGHT - 450, 80, 20))
            self.platforms.append(Platform(470, WINDOW_HEIGHT - 450, 80, 20))
    
    def create_coins(self):
        """Erstellt Münzen zum Sammeln basierend auf dem aktuellen Level"""
        self.coins.clear()  # Alte Münzen löschen
        
        # Level-spezifische Münzen
        if self.level == 1:
            coin_positions = [
                (250, WINDOW_HEIGHT - 240),
                (450, WINDOW_HEIGHT - 340),
                (150, WINDOW_HEIGHT - 440),
            ]
        elif self.level == 2:
            coin_positions = [
                (200, WINDOW_HEIGHT - 220),
                (400, WINDOW_HEIGHT - 320),
                (600, WINDOW_HEIGHT - 240),
                (300, WINDOW_HEIGHT - 440),
                (550, WINDOW_HEIGHT - 520),
            ]
        elif self.level == 3:
            coin_positions = [
                (140, WINDOW_HEIGHT - 190),
                (290, WINDOW_HEIGHT - 290),
                (490, WINDOW_HEIGHT - 220),
                (640, WINDOW_HEIGHT - 360),
                (190, WINDOW_HEIGHT - 460),
                (440, WINDOW_HEIGHT - 540),
            ]
        elif self.level == 4:
            coin_positions = [
                (80, WINDOW_HEIGHT - 200),
                (230, WINDOW_HEIGHT - 260),
                (380, WINDOW_HEIGHT - 220),
                (530, WINDOW_HEIGHT - 320),
                (680, WINDOW_HEIGHT - 240),
                (130, WINDOW_HEIGHT - 420),
                (330, WINDOW_HEIGHT - 500),
                (580, WINDOW_HEIGHT - 560),
            ]
        else:  # Level 5-9
            coin_positions = [
                (110, WINDOW_HEIGHT - 180),
                (230, WINDOW_HEIGHT - 240),
                (350, WINDOW_HEIGHT - 200),
                (470, WINDOW_HEIGHT - 280),
                (590, WINDOW_HEIGHT - 220),
                (710, WINDOW_HEIGHT - 320),
                (150, WINDOW_HEIGHT - 360),
                (310, WINDOW_HEIGHT - 440),
                (480, WINDOW_HEIGHT - 520),
                (650, WINDOW_HEIGHT - 580),
            ]
        
        # Für Level 10 (Boss-Level) weniger Münzen, einfacher zu sammeln
        if self.level == 10:
            coin_positions = [
                (200, WINDOW_HEIGHT - 250),
                (400, WINDOW_HEIGHT - 350),
                (600, WINDOW_HEIGHT - 250),
            ]
        
        for x, y in coin_positions:
            self.coins.append(Coin(x, y))
    
    def create_robots(self):
        """Erstellt Roboter-Gegner basierend auf dem aktuellen Level"""
        self.robots.clear()  # Alte Roboter löschen
        
        # Level-spezifische Roboter
        if self.level == 1:
            # Level 1 - Ein einfacher Roboter
            robot_positions = [
                (300, WINDOW_HEIGHT - 120),
            ]
        elif self.level == 2:
            # Level 2 - Zwei Roboter
            robot_positions = [
                (250, WINDOW_HEIGHT - 120),
                (500, WINDOW_HEIGHT - 120),
            ]
        elif self.level == 3:
            # Level 3 - Drei Roboter, auch auf Plattformen
            robot_positions = [
                (200, WINDOW_HEIGHT - 120),
                (350, WINDOW_HEIGHT - 200),
                (550, WINDOW_HEIGHT - 120),
            ]
        elif self.level == 4:
            # Level 4 - Vier Roboter, strategisch platziert
            robot_positions = [
                (150, WINDOW_HEIGHT - 120),
                (300, WINDOW_HEIGHT - 180),
                (450, WINDOW_HEIGHT - 200),
                (600, WINDOW_HEIGHT - 120),
            ]
        else:  # Level 5-9
            # Level 5-9 - Viele Roboter
            robot_positions = [
                (120, WINDOW_HEIGHT - 120),
                (250, WINDOW_HEIGHT - 160),
                (380, WINDOW_HEIGHT - 140),
                (510, WINDOW_HEIGHT - 200),
                (640, WINDOW_HEIGHT - 120),
            ]
        
        for x, y in robot_positions:
            self.robots.append(Robot(x, y))
    
    def create_birds(self):
        """Erstellt Vogel-Gegner basierend auf dem aktuellen Level"""
        self.birds.clear()  # Alte Vögel löschen
        
        # Level-spezifische Vögel
        if self.level == 1:
            # Level 1 - Ein Vogel
            bird_positions = [
                (600, 200),
            ]
        elif self.level == 2:
            # Level 2 - Zwei Vögel
            bird_positions = [
                (500, 150),
                (650, 250),
            ]
        elif self.level == 3:
            # Level 3 - Drei Vögel
            bird_positions = [
                (400, 120),
                (600, 200),
                (700, 180),
            ]
        elif self.level == 4:
            # Level 4 - Vier Vögel
            bird_positions = [
                (350, 100),
                (500, 180),
                (650, 140),
                (750, 220),
            ]
        elif self.level >= 5 and self.level <= 9:
            # Level 5-9 - Viele Vögel
            bird_positions = [
                (300, 80),
                (450, 150),
                (600, 120),
                (700, 200),
                (550, 250),
                (400, 180),
            ]
        else:
            bird_positions = []
        
        for x, y in bird_positions:
            self.birds.append(Bird(x, y))
    
    def create_pickup_arrows(self):
        """Erstellt Pickup-Pfeile die im Level verteilt sind"""
        self.pickup_arrows.clear()  # Alte Pfeile löschen
        
        # Anzahl der Pfeile pro Level
        arrows_per_level = {
            1: 2,  # Level 1: 2 Pfeile
            2: 3,  # Level 2: 3 Pfeile
            3: 3,  # Level 3: 3 Pfeile
            4: 4,  # Level 4: 4 Pfeile
            5: 4,  # Level 5-9: 4 Pfeile
            6: 4,
            7: 4,
            8: 4,
            9: 4,
            10: 5  # Boss-Level: 5 Pfeile (mehr für den Kampf)
        }
        
        num_arrows = arrows_per_level.get(self.level, 3)
        
        # Level-spezifische Pfeil-Positionen
        if self.level == 1:
            arrow_positions = [
                (320, WINDOW_HEIGHT - 130),  # Auf dem Boden
                (500, WINDOW_HEIGHT - 330),  # Auf Plattform
            ]
        elif self.level == 2:
            arrow_positions = [
                (180, WINDOW_HEIGHT - 210),  # Auf Plattform
                (480, WINDOW_HEIGHT - 130),  # Auf Boden
                (380, WINDOW_HEIGHT - 310),  # Auf Plattform
            ]
        elif self.level == 3:
            arrow_positions = [
                (130, WINDOW_HEIGHT - 180),  # Auf Plattform
                (280, WINDOW_HEIGHT - 280),  # Auf Plattform
                (630, WINDOW_HEIGHT - 350),  # Auf Plattform
            ]
        elif self.level == 4:
            arrow_positions = [
                (80, WINDOW_HEIGHT - 190),   # Auf Plattform
                (230, WINDOW_HEIGHT - 250),  # Auf Plattform
                (380, WINDOW_HEIGHT - 210),  # Auf Plattform
                (530, WINDOW_HEIGHT - 310),  # Auf Plattform
            ]
        elif self.level >= 5 and self.level <= 9:
            arrow_positions = [
                (110, WINDOW_HEIGHT - 170),  # Auf Plattform
                (230, WINDOW_HEIGHT - 230),  # Auf Plattform
                (350, WINDOW_HEIGHT - 190),  # Auf Plattform
                (470, WINDOW_HEIGHT - 270),  # Auf Plattform
            ]
        elif self.level == 10:
            # Boss-Level: Strategische Platzierung für den Kampf
            arrow_positions = [
                (180, WINDOW_HEIGHT - 230),  # Auf linker Plattform
                (420, WINDOW_HEIGHT - 330),  # Auf mittlerer Plattform
                (580, WINDOW_HEIGHT - 230),  # Auf rechter Plattform
                (280, WINDOW_HEIGHT - 480),  # Auf oberer linker Plattform
                (500, WINDOW_HEIGHT - 480),  # Auf oberer rechter Plattform
            ]
        else:
            # Fallback für unerwartete Level
            arrow_positions = [
                (200, WINDOW_HEIGHT - 130),
                (400, WINDOW_HEIGHT - 130),
                (600, WINDOW_HEIGHT - 130),
            ]
        
        # Erstelle die Pickup-Pfeile
        for i in range(min(num_arrows, len(arrow_positions))):
            x, y = arrow_positions[i]
            self.pickup_arrows.append(PickupArrow(x, y))
    
    def create_boss(self):
        """Erstellt den Boss für Level 10"""
        if self.level == 10:
            # Boss in der Mitte der Arena spawnen
            boss_x = WINDOW_WIDTH // 2 - 30  # Boss ist 60 breit
            boss_y = WINDOW_HEIGHT - 150     # Auf dem Boden
            self.boss = Boss(boss_x, boss_y)
    
    def handle_events(self):
        """Behandelt alle Ereignisse"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            # Menü-Events behandeln
            if self.game_state == "menu":
                result = self.start_menu.handle_events(event)
                if result == "start_game":
                    self.start_new_game()
                elif result == "show_instructions":
                    self.game_state = "instructions"
                elif result == "quit":
                    self.running = False
            
            elif self.game_state == "instructions":
                result = self.instruction_menu.handle_events(event)
                if result == "back_to_menu":
                    self.game_state = "menu"
            
            elif self.game_state == "playing":
                # Spiel-Events (wie vorher)
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        if not self.level_complete:
                            self.player.jump()
                            self.play_sound("jump")  # Sprung-Sound
                    elif event.key == pygame.K_x:
                        if not self.level_complete:
                            self.player.attack()
                            self.play_sound("sword")  # Schwert-Sound
                    elif event.key == pygame.K_c:  # C-Taste für Bogen
                        if not self.level_complete:
                            self.player.start_bow_charge()
                            self.show_aim_line = True  # Ziellinie anzeigen
                elif event.type == pygame.KEYUP:
                    if event.key == pygame.K_c:  # C loslassen = Pfeil schießen
                        if not self.level_complete:
                            self.player.release_bow_with_aim(self.mouse_pos)
                            self.play_sound("arrow")  # Pfeil-Sound
                            self.show_aim_line = False  # Ziellinie verstecken
                    elif event.key == pygame.K_r and (not self.running or self.level_complete):
                        self.restart_game()
                    elif event.key == pygame.K_n and self.level_complete:
                        self.next_level()
                    elif event.key == pygame.K_b:  # Cheat: Springe zu Boss-Level
                        self.level = 10
                        self.setup_game()
                    elif event.key == pygame.K_m:  # M-Taste für Musik ein/aus
                        self.toggle_music()
                    elif event.key == pygame.K_ESCAPE:  # ESC zurück zum Menü
                        self.game_state = "menu"
                elif event.type == pygame.MOUSEMOTION:
                    # Mausposition für Zielen aktualisieren
                    self.mouse_pos = event.pos
            
            elif self.game_state == "game_over":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        self.restart_game()
                    elif event.key == pygame.K_ESCAPE:
                        self.game_state = "menu"
    
    def start_new_game(self):
        """Startet ein neues Spiel mit Skin-Auswahl"""
        # Zeige Skin-Auswahl
        self.select_skin()
        
        # Setze Spiel-Variablen zurück
        self.level = 1
        self.score = 0
        self.lives = self.max_lives
        self.invulnerable = False
        self.invulnerable_time = 0
        self.level_complete = False
        self.boss = None
        
        # Wechsle in Spiel-Modus
        self.game_state = "playing"
        
        # Initialisiere das Spiel
        self.setup_game()
    
    def update(self):
        """Aktualisiert den Spielzustand"""
        if self.game_state == "menu":
            self.start_menu.update()
        elif self.game_state == "instructions":
            # Anleitung braucht kein Update
            pass
        elif self.game_state == "playing":
            if not self.level_complete:
                # Unverwundbarkeits-Timer aktualisieren
                if self.invulnerable:
                    self.invulnerable_time -= 1
                    if self.invulnerable_time <= 0:
                        self.invulnerable = False
                
                # Spieler aktualisieren
                self.player.update()
                
                # Roboter aktualisieren
                for robot in self.robots:
                    robot.update(self.player, self.platforms)
                
                # Vögel aktualisieren
                for bird in self.birds:
                    bird.update(self.player, self.platforms)
                
                # Boss aktualisieren (falls vorhanden)
                if self.boss:
                    self.boss.update(self.player, self.platforms)
                
                # Pickup-Pfeile aktualisieren
                for pickup_arrow in self.pickup_arrows:
                    pickup_arrow.update()
                
                # Kollisionen mit Plattformen prüfen
                self.check_platform_collisions()
                
                # Pfeil-Kollisionen mit Plattformen prüfen
                self.check_arrow_platform_collisions()
                
                # Münzen sammeln
                self.check_coin_collection()
                
                # Pfeile einsammeln (ZUERST, bevor andere Kollisionen!)
                self.check_arrow_collection()
                
                # Roboter-Kollisionen prüfen
                self.check_robot_collisions()
                
                # Boss-Kollisionen prüfen (falls Boss vorhanden)
                if self.boss:
                    self.check_boss_collisions()
                
                # Prüfen ob Spieler die Decke berührt hat (Level complete!)
                if self.player.y <= 0:
                    self.player.y = 0  # Spieler an der Decke stoppen
                    self.player.velocity_y = 0  # Bewegung stoppen
                    
                    # Für Boss-Level: Boss muss besiegt und Schloss entsperrt sein
                    if self.level == 10:
                        # Boss muss tot sein UND (Seele gesammelt ODER Schloss entsperrt)
                        boss_defeated = self.boss and self.boss.is_dead
                        soul_collected = self.boss and self.boss.soul and self.boss.soul.collected
                        lock_unlocked = not self.lock.locked
                        
                        if boss_defeated and (soul_collected or lock_unlocked):
                            self.complete_level()
                        else:
                            # Spieler wird zurückgestoßen mit Hinweis
                            self.player.y = 5
                            self.player.velocity_y = 3
                            if not boss_defeated:
                                print("⚔️ Du musst zuerst den Boss besiegen!")
                            elif not soul_collected and not lock_unlocked:
                                print("✨ Sammle die Seele des Bosses um das Level zu beenden!")
                    # Für normale Level: Nur Schloss muss entsperrt sein
                    else:
                        if not self.lock.locked:
                            self.complete_level()
                        else:
                            # Spieler wird zurückgestoßen wenn Schloss noch gesperrt ist
                            self.player.y = 5
                            self.player.velocity_y = 3  # Leichter Rückstoß nach unten
                
                # Prüfen ob Spieler gefallen ist
                if self.player.y > WINDOW_HEIGHT:
                    self.lose_life()
        
        elif self.game_state == "game_over":
            # Game Over State - nichts zu aktualisieren
            pass
    
    def check_platform_collisions(self):
        """Prüft Kollisionen zwischen Spieler und Plattformen"""
        for platform in self.platforms:
            if self.player.collides_with(platform):
                # Spieler ist auf der Plattform gelandet
                if self.player.velocity_y > 0:  # Fallend
                    self.player.land_on_platform(platform.y)
    
    def check_arrow_platform_collisions(self):
        """Prüft Kollisionen zwischen Pfeilen und Plattformen"""
        for arrow in self.player.arrows:
            if arrow.active and not arrow.stuck:
                for platform in self.platforms:
                    if arrow.rect.colliderect(platform.rect):
                        # Pfeil bleibt in Plattform stecken
                        arrow.stick_to_platform()
                        break
    
    def check_coin_collection(self):
        """Prüft ob der Spieler Münzen gesammelt hat"""
        for coin in self.coins[:]:  # Kopie der Liste für sicheres Entfernen
            if self.player.collides_with(coin):
                self.coins.remove(coin)
                self.score += 10
                self.play_sound("coin")  # Münz-Sound
                
                # Prüfen ob alle Münzen gesammelt wurden
                if len(self.coins) == 0:
                    self.lock.unlock()  # Schloss entsperren
                    self.play_sound("unlock")  # Schloss-Sound
    
    def check_arrow_collection(self):
        """Prüft ob der Spieler Pfeile einsammeln kann"""
        # Sammle geschossene Pfeile ein
        for arrow in self.player.arrows[:]:  # Kopie für sicheres Entfernen
            if arrow.stuck and self.player.collides_with(arrow):
                if self.player.collect_arrow(arrow):
                    self.player.arrows.remove(arrow)  # Pfeil aus der Liste entfernen
                    break  # Nur einen Pfeil pro Frame einsammeln
        
        # Sammle Pickup-Pfeile ein
        for pickup_arrow in self.pickup_arrows[:]:  # Kopie für sicheres Entfernen
            if self.player.collides_with(pickup_arrow):
                if self.player.arrow_inventory < 20:  # Maximum 20 Pfeile
                    self.player.arrow_inventory += 1
                    self.pickup_arrows.remove(pickup_arrow)
                    self.score += 5  # Bonus für Pfeil-Sammlung
                    self.play_sound("pickup")  # Pickup-Sound
                    break  # Nur einen Pfeil pro Frame einsammeln
    
    def check_robot_collisions(self):
        """Prüft Kollisionen zwischen Spieler und Robotern"""
        # Prüfe Schwert-Angriffe auf Roboter
        sword_rect = self.player.get_sword_rect()
        if sword_rect:
            for robot in self.robots[:]:  # Kopie für sicheres Entfernen
                if sword_rect.colliderect(robot.rect):
                    self.robots.remove(robot)
                    self.score += 25  # Bonus für Roboter-Zerstörung
                    break
        
        # Prüfe Schwert-Angriffe auf Vögel
        if sword_rect:
            for bird in self.birds[:]:  # Kopie für sicheres Entfernen
                if sword_rect.colliderect(bird.rect):
                    self.birds.remove(bird)
                    self.score += 30  # Etwas mehr Bonus für schwerer zu treffende Vögel
                    break
        
        # Prüfe Pfeil-Angriffe auf Roboter
        for arrow in self.player.get_arrows():
            for robot in self.robots[:]:  # Kopie für sicheres Entfernen
                if arrow.collides_with(robot):
                    self.robots.remove(robot)
                    arrow.active = False  # Pfeil entfernen
                    self.score += 30  # Bonus für Fernkampf-Treffer
                    break
        
        # Prüfe Pfeil-Angriffe auf Vögel
        for arrow in self.player.get_arrows():
            for bird in self.birds[:]:  # Kopie für sicheres Entfernen
                if arrow.collides_with(bird):
                    self.birds.remove(bird)
                    arrow.active = False  # Pfeil entfernen
                    self.score += 35  # Bonus für schwerer zu treffende Vögel
                    break
        
        # Prüfe Roboter-Kollisionen mit Spieler
        if not self.invulnerable:
            for robot in self.robots:
                if self.player.collides_with(robot):
                    self.lose_life()
                    break
        
        # Prüfe Vogel-Kollisionen mit Spieler
        if not self.invulnerable:
            for bird in self.birds:
                if self.player.collides_with(bird):
                    self.lose_life()
                    break
    
    def check_boss_collisions(self):
        """Prüft Kollisionen zwischen Spieler und Boss"""
        if not self.boss:
            return
        
        # Prüfe Seelen-Einsammlung
        if self.boss.soul and self.boss.soul.collides_with(self.player):
            self.boss.soul.collected = True
            self.score += 1000  # Großer Bonus für Seelen-Sammlung
            self.play_sound("soul")  # Magischer Sound
            print("✨ Du hast die Seele des Bosses gesammelt!")
            
            # Schloss entsperren wenn noch nicht geschehen
            if self.lock.locked:
                self.lock.unlock()
                print("🔓 Das Schloss wurde durch die Seele geöffnet!")
            return
        
        # Wenn Boss tot ist, keine weiteren Kollisionen prüfen
        if self.boss.is_dead:
            return
        
        # Prüfe Schwert-Angriffe auf Boss
        sword_rect = self.player.get_sword_rect()
        if sword_rect and sword_rect.colliderect(self.boss.rect):
            # Boss nimmt Schaden (nur wenn nicht im Cooldown)
                if self.boss.take_damage(20):
                    # Boss besiegt!
                    self.score += 500  # Großer Bonus für Boss-Sieg
                    self.play_sound("boss_hit")  # Boss-Besiegungs Sound
                    print("💀 Boss besiegt! Seine Seele wird freigesetzt...")
                else:
                    # Boss getroffen aber nicht besiegt
                    if self.boss.damage_cooldown == 60:  # Nur beim ersten Treffer Punkte geben
                        self.score += 50  # Bonus für Boss-Treffer
                        self.play_sound("boss_hit")  # Boss-Treffer Sound        # Prüfe Pfeil-Angriffe auf Boss
        for arrow in self.player.get_arrows():
            if arrow.collides_with(self.boss):
                # Boss nimmt Schaden von Pfeil
                if self.boss.take_damage(15):  # Pfeile machen weniger Schaden
                    # Boss besiegt!
                    self.score += 500  # Großer Bonus für Boss-Sieg
                    self.play_sound("boss_hit")  # Boss-Besiegungs Sound
                    print("💀 Boss besiegt! Seine Seele wird freigesetzt...")
                else:
                    # Boss getroffen aber nicht besiegt
                    if self.boss.damage_cooldown == 60:  # Nur beim ersten Treffer Punkte geben
                        self.score += 40  # Bonus für Pfeil-Treffer
                arrow.active = False  # Pfeil entfernen
                break
        
        # Prüfe Boss-Laser-Kollisionen mit Spieler
        if not self.invulnerable:
            for laser in self.boss.lasers:
                if laser.collides_with(self.player):
                    self.lose_life()
                    break
        
        # Prüfe Boss-Bomben-Kollisionen mit Spieler
        if not self.invulnerable:
            for bomb in self.boss.bombs:
                if bomb.collides_with(self.player):
                    self.lose_life()
                    break
        
        # Boss-Berührung schadet NICHT mehr - nur seine Angriffe sind gefährlich!
    
    def lose_life(self):
        """Spieler verliert ein Leben"""
        self.lives -= 1
        self.play_sound("hurt")  # Schmerz-Sound
        
        if self.lives <= 0:
            # Game Over
            self.game_state = "game_over"
        else:
            # Spieler respawnen und kurz unverwundbar machen (angepasst für größere Figur)
            self.player.x = 100
            self.player.y = WINDOW_HEIGHT - 170  # Höher respawnen wegen größerer Figur
            self.player.velocity_x = 0
            self.player.velocity_y = 0
            self.player.on_ground = False
            self.player.jumps_available = self.player.max_jumps
            
            # Unverwundbarkeit für 2 Sekunden (330 Frames bei 165 FPS)
            self.invulnerable = True
            self.invulnerable_time = 330
    
    def complete_level(self):
        """Markiert das aktuelle Level als abgeschlossen"""
        self.level_complete = True
        bonus_score = len(self.coins) * 5  # Bonus für übrige Münzen
        self.score += bonus_score + (self.level * 50)  # Level-Bonus
    
    def next_level(self):
        """Geht zum nächsten Level über"""
        if self.level < self.max_level:
            self.level += 1
            self.level_complete = False
            self.player.x = 100  # Spieler zurücksetzen
            self.player.y = WINDOW_HEIGHT - 150
            self.player.velocity_x = 0
            self.player.velocity_y = 0
            self.player.on_ground = False
            self.player.jumps_available = self.player.max_jumps
            # Schloss wird in setup_game() automatisch neu erstellt (gesperrt)
            self.setup_game()
        else:
            # Alle Level abgeschlossen!
            self.running = False
    
    def draw(self):
        """Zeichnet alles auf den Bildschirm"""
        if self.game_state == "menu":
            self.start_menu.draw()
        
        elif self.game_state == "instructions":
            self.instruction_menu.draw()
        
        elif self.game_state == "playing":
            self.draw_game()
        
        elif self.game_state == "game_over":
            self.draw_game_over()
        
        pygame.display.flip()
    
    def draw_game(self):
        """Zeichnet das Hauptspiel mit verbesserter Grafik"""
        # Schöner Himmel-Gradient als Hintergrund
        if self.level <= 5:
            # Heller Himmel für frühe Level
            GraphicsUtils.draw_gradient_rect(self.screen, SKY_BLUE_TOP, SKY_BLUE_BOTTOM, 
                                           pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))
        else:
            # Sonnenuntergang für späte Level
            GraphicsUtils.draw_gradient_rect(self.screen, SUNSET_TOP, SUNSET_BOTTOM, 
                                           pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Wolken-Effekt im Hintergrund
        self.draw_background_clouds()
        
        # Plattformen mit 3D-Effekt zeichnen
        for platform in self.platforms:
            platform.draw(self.screen)
        
        # Münzen mit Glow-Effekt zeichnen
        for coin in self.coins:
            coin.draw(self.screen)
        
        # Schloss mit Schatten zeichnen (nur wenn Level läuft)
        if not self.level_complete:
            self.lock.draw(self.screen)
        
        # Roboter zeichnen
        for robot in self.robots:
            robot.draw(self.screen)
        
        # Vögel zeichnen
        for bird in self.birds:
            bird.draw(self.screen)
        
        # Pickup-Pfeile zeichnen
        for pickup_arrow in self.pickup_arrows:
            pickup_arrow.draw(self.screen)
        
        # Boss zeichnen (falls vorhanden)
        if self.boss:
            self.boss.draw(self.screen)
        
        # Ziellinie zeichnen (wenn Bogen geladen wird)
        if self.show_aim_line and self.player.bow_charging:
            self.draw_aim_line()
        
        # Spieler zeichnen (mit Blink-Effekt wenn unverwundbar)
        if not self.invulnerable or (self.invulnerable_time // 28) % 2:  # Angepasst für 165 FPS
            self.player.draw(self.screen)
        
        # Schöne UI mit Glaseffekt
        self.draw_beautiful_ui()
        
        # Level Complete Nachricht mit Effekten
        if self.level_complete:
            self.draw_level_complete_effects()
        
        # Anweisungen entfernt - kein Anweisungsfeld mehr
        # else:
        #     self.draw_instructions_box()
    
    def draw_background_clouds(self):
        """Zeichnet schöne Hintergrund-Wolken"""
        cloud_color = (255, 255, 255, 100)  # Transparente weiße Wolken
        
        # Verschiedene Wolken je nach Level
        cloud_positions = [
            (100, 80), (300, 60), (500, 90), (650, 70)
        ]
        
        for i, (x, y) in enumerate(cloud_positions):
            # Animierte Wolken-Position
            animated_x = x + math.sin(pygame.time.get_ticks() * 0.001 + i) * 20
            
            # Wolke als mehrere Kreise
            cloud_surface = pygame.Surface((80, 40), pygame.SRCALPHA)
            pygame.draw.circle(cloud_surface, cloud_color, (20, 25), 15)
            pygame.draw.circle(cloud_surface, cloud_color, (35, 20), 18)
            pygame.draw.circle(cloud_surface, cloud_color, (50, 25), 15)
            pygame.draw.circle(cloud_surface, cloud_color, (35, 30), 12)
            
            self.screen.blit(cloud_surface, (animated_x, y))
    
    def draw_aim_line(self):
        """Zeichnet eine Ziellinie vom Spieler zur Mausposition"""
        if self.player and self.player.bow_charging:
            # Spieler-Position (Mitte)
            player_x = self.player.x + self.player.width // 2
            player_y = self.player.y + self.player.height // 2
            
            # Mausposition
            mouse_x, mouse_y = self.mouse_pos
            
            # Distanz berechnen
            dx = mouse_x - player_x
            dy = mouse_y - player_y
            distance = math.sqrt(dx**2 + dy**2)
            
            if distance > 0:
                # Ladestand-basierte Eigenschaften
                charge_ratio = min(self.player.bow_charge_time / self.player.max_bow_charge, 1.0)
                
                # Maximale Pfeil-Reichweite basierend auf Ladestand
                max_range = 200 + (charge_ratio * 300)  # 200-500 Pixel Reichweite
                
                # Endpunkt der Linie berechnen
                if distance > max_range:
                    # Linie auf maximale Reichweite begrenzen
                    end_x = player_x + (dx / distance) * max_range
                    end_y = player_y + (dy / distance) * max_range
                else:
                    end_x = mouse_x
                    end_y = mouse_y
                
                # Farbe basierend auf Ladestand (rot -> grün)
                if charge_ratio < 0.3:
                    line_color = (255, 100, 100)  # Schwaches Rot
                elif charge_ratio < 0.7:
                    line_color = (255, 255, 100)  # Gelb
                else:
                    line_color = (100, 255, 100)  # Starkes Grün
                
                # Ziellinie zeichnen (gestrichelt)
                steps = int(distance // 10)
                for i in range(0, steps, 2):  # Nur jeder zweite Schritt für gestrichelte Linie
                    if i + 1 < steps:
                        start_ratio = i / steps
                        end_ratio = (i + 1) / steps
                        
                        line_start_x = player_x + dx * start_ratio
                        line_start_y = player_y + dy * start_ratio
                        line_end_x = player_x + dx * end_ratio
                        line_end_y = player_y + dy * end_ratio
                        
                        pygame.draw.line(self.screen, line_color, 
                                       (line_start_x, line_start_y), 
                                       (line_end_x, line_end_y), 3)
                
                # Zielpunkt markieren
                pygame.draw.circle(self.screen, line_color, (int(end_x), int(end_y)), 8, 3)
                pygame.draw.circle(self.screen, line_color, (int(end_x), int(end_y)), 4, 2)
    
    def draw_beautiful_ui(self):
        """Zeichnet eine schöne Benutzeroberfläche"""
        # Glaseffekt-Panel für UI
        ui_panel = pygame.Surface((WINDOW_WIDTH, 140), pygame.SRCALPHA)
        
        # Gradient für UI-Panel
        for y in range(140):
            alpha = max(50, 150 - y)
            color = (20, 20, 40, alpha)
            pygame.draw.line(ui_panel, color, (0, y), (WINDOW_WIDTH, y))
        
        self.screen.blit(ui_panel, (0, 0))
        
        # Score mit Schatten und Glow
        score_text = f"Score: {self.score}"
        self.draw_glowing_text(score_text, (20, 15), self.font, GOLD)
        
        level_text = f"Level: {self.level}"
        self.draw_glowing_text(level_text, (20, 55), self.font, LIGHT_BLUE)
        
        # Schöne Herzen mit 3D-Effekt
        for i in range(self.max_lives):
            heart_x = 20 + i * 40
            heart_y = 95
            
            if i < self.lives:
                # Volles Herz mit Glow
                self.draw_3d_heart(heart_x, heart_y, RED, True)
            else:
                # Leeres Herz
                self.draw_3d_heart(heart_x, heart_y, (100, 100, 100), False)
    
    def draw_glowing_text(self, text, pos, font, color):
        """Zeichnet Text mit Glow-Effekt"""
        # Schatten
        shadow_surface = font.render(text, True, (0, 0, 0))
        self.screen.blit(shadow_surface, (pos[0] + 2, pos[1] + 2))
        
        # Glow-Effekt
        for offset in range(3, 0, -1):
            glow_color = (color[0] // 2, color[1] // 2, color[2] // 2)
            glow_surface = font.render(text, True, glow_color)
            self.screen.blit(glow_surface, (pos[0] - offset, pos[1] - offset))
            self.screen.blit(glow_surface, (pos[0] + offset, pos[1] - offset))
            self.screen.blit(glow_surface, (pos[0] - offset, pos[1] + offset))
            self.screen.blit(glow_surface, (pos[0] + offset, pos[1] + offset))
        
        # Haupttext
        main_surface = font.render(text, True, color)
        self.screen.blit(main_surface, pos)
    
    def draw_3d_heart(self, x, y, color, filled=True):
        """Zeichnet ein 3D-Herz"""
        if filled:
            # Schatten
            shadow_points = [(x + 17, y + 10), (x + 12, y + 5), (x + 7, y + 10), 
                           (x + 17, y + 27), (x + 27, y + 10), (x + 22, y + 5)]
            pygame.draw.polygon(self.screen, (color[0]//2, color[1]//2, color[2]//2), shadow_points)
            
            # Hauptherz
            GraphicsUtils.draw_glow_circle(self.screen, color, (x + 12, y + 10), 8)
            GraphicsUtils.draw_glow_circle(self.screen, color, (x + 22, y + 10), 8)
            
            # Herz-Form
            heart_points = [(x + 15, y + 8), (x + 10, y + 3), (x + 5, y + 8), 
                           (x + 15, y + 25), (x + 25, y + 8), (x + 20, y + 3)]
            pygame.draw.polygon(self.screen, color, heart_points)
        else:
            # Leeres Herz (nur Umriss)
            heart_points = [(x + 15, y + 8), (x + 10, y + 3), (x + 5, y + 8), 
                           (x + 15, y + 25), (x + 25, y + 8), (x + 20, y + 3)]
            pygame.draw.polygon(self.screen, color, heart_points, 3)
    
    def draw_level_complete_effects(self):
        """Zeichnet schöne Level-Complete-Effekte"""
        # Transparenter Overlay
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))
        
        # Animierter Rahmen
        frame_rect = pygame.Rect(WINDOW_WIDTH//2 - 250, WINDOW_HEIGHT//2 - 150, 500, 300)
        GraphicsUtils.draw_3d_button(self.screen, (50, 50, 100), frame_rect)
        
        if self.level < self.max_level:
            complete_text = "LEVEL COMPLETE!"
            text_color = GOLD
            
            # Glowing text
            self.draw_glowing_text(complete_text, 
                                 (WINDOW_WIDTH//2 - 150, WINDOW_HEIGHT//2 - 100), 
                                 self.big_font, text_color)
            
            # Instruktionen mit schönem Styling
            instructions = [
                ("Drücke N für nächstes Level", LIGHT_BLUE),
                ("Drücke R zum Neustarten", ORANGE),
                ("Drücke ESC für Hauptmenü", CYAN)
            ]
            
            for i, (text, color) in enumerate(instructions):
                y_pos = WINDOW_HEIGHT//2 - 30 + i * 40
                self.draw_glowing_text(text, (WINDOW_WIDTH//2 - 120, y_pos), self.font, color)
        else:
            # Spiel gewonnen - noch spektakulärer
            win_text = "SPIEL GEWONNEN!"
            self.draw_glowing_text(win_text, 
                                 (WINDOW_WIDTH//2 - 170, WINDOW_HEIGHT//2 - 100), 
                                 self.big_font, GOLD)
            
            final_score_text = f"Finaler Score: {self.score}"
            self.draw_glowing_text(final_score_text, 
                                 (WINDOW_WIDTH//2 - 100, WINDOW_HEIGHT//2 - 30), 
                                 self.font, SILVER)
            
            instructions = [
                ("Drücke R zum Neustarten", ORANGE),
                ("Drücke ESC für Hauptmenü", CYAN)
            ]
            
            for i, (text, color) in enumerate(instructions):
                y_pos = WINDOW_HEIGHT//2 + 20 + i * 40
                self.draw_glowing_text(text, (WINDOW_WIDTH//2 - 110, y_pos), self.font, color)
    
    def draw_instructions_box(self):
        """Zeichnet Anweisungen in einer schönen Box"""
        if self.level == 10:  # Boss-Level Anweisungen
            instructions = [
                ("⚔️ BOSS-LEVEL 10 ⚔️", RED),
                ("Pfeiltasten: Bewegen", WHITE),
                ("Leertaste: Springen/SALTO beim Double Jump!", YELLOW),
                ("X: Schwert-Angriff (Nahkampf)", ORANGE),
                ("C: Bogen laden/schießen (Fernkampf)", LIGHT_BLUE),
                ("💀 BESIEGE DEN BOSS!", RED),
                ("✨ SAMMLE SEINE SEELE nach seinem Tod!", CYAN),
                ("🔓 Die Seele öffnet das Schloss automatisch!", GOLD),
                ("🏆 Berühre dann die DECKE um zu gewinnen!", LIME),
                ("ESC: Zurück zum Hauptmenü", PINK)
            ]
        else:  # Normale Level Anweisungen
            instructions = [
                ("Pfeiltasten: Bewegen", WHITE),
                ("Leertaste: Springen/SALTO beim Double Jump!", YELLOW),
                ("X: Schwert-Angriff (Nahkampf)", ORANGE),
                ("C: Bogen laden/schießen (Fernkampf)", LIGHT_BLUE),
                ("M: Musik ein/ausschalten", PURPLE),
                ("Laufe über steckende Pfeile um sie einzusammeln!", CYAN),
                ("SAMMLE ALLE MÜNZEN um das Schloss zu öffnen!", GOLD),
                ("Dann berühre die DECKE um das Level zu schaffen!", LIME),
                ("B: Springe direkt zum Boss-Level 10", MAGENTA),
                ("ESC: Zurück zum Hauptmenü", PINK)
            ]
        
        # Semi-transparente Box
        box_height = len(instructions) * 28 + 20
        box_rect = pygame.Rect(10, 150, 600, box_height)
        
        # Box mit Transparenz
        box_surface = pygame.Surface((box_rect.width, box_rect.height), pygame.SRCALPHA)
        box_surface.fill((0, 0, 0, 120))
        self.screen.blit(box_surface, box_rect.topleft)
        
        # Rahmen
        pygame.draw.rect(self.screen, LIGHT_BLUE, box_rect, 2)
        
        # Anweisungen
        for i, (instruction, color) in enumerate(instructions):
            y_pos = 160 + i * 28
            text_surface = pygame.font.Font(None, 24).render(instruction, True, color)
            self.screen.blit(text_surface, (20, y_pos))
    
    def draw_game_over(self):
        """Zeichnet den Game Over Bildschirm mit schönen Effekten"""
        # Dramatischer Gradient-Hintergrund
        GraphicsUtils.draw_gradient_rect(self.screen, (80, 0, 0), (20, 0, 0), 
                                       pygame.Rect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT))
        
        # Rote Partikel-Effekte (simuliert)
        for i in range(20):
            x = random.randint(0, WINDOW_WIDTH)
            y = random.randint(0, WINDOW_HEIGHT)
            size = random.randint(1, 3)
            alpha = random.randint(50, 150)
            particle_surface = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, (255, 100, 100, alpha), (size, size), size)
            self.screen.blit(particle_surface, (x, y))
        
        # Hauptframe mit 3D-Effekt
        frame_rect = pygame.Rect(WINDOW_WIDTH//2 - 200, WINDOW_HEIGHT//2 - 150, 400, 300)
        GraphicsUtils.draw_3d_button(self.screen, (40, 40, 40), frame_rect)
        
        # Game Over Text mit dramatischem Effekt
        self.draw_glowing_text("GAME OVER", 
                             (WINDOW_WIDTH//2 - 120, WINDOW_HEIGHT//2 - 120), 
                             self.big_font, RED)
        
        # Score mit goldenem Glow
        score_text = f"Score: {self.score}"
        self.draw_glowing_text(score_text, 
                             (WINDOW_WIDTH//2 - 80, WINDOW_HEIGHT//2 - 50), 
                             self.big_font, GOLD)
        
        # Level erreicht
        level_text = f"Erreicht bis Level: {self.level}"
        self.draw_glowing_text(level_text, 
                             (WINDOW_WIDTH//2 - 100, WINDOW_HEIGHT//2), 
                             self.font, SILVER)
        
        # Optionen mit verschiedenen Farben
        restart_text = "R - Neues Spiel starten"
        self.draw_glowing_text(restart_text, 
                             (WINDOW_WIDTH//2 - 110, WINDOW_HEIGHT//2 + 60), 
                             self.font, LIME)
        
        menu_text = "ESC - Zurück zum Hauptmenü"
        self.draw_glowing_text(menu_text, 
                             (WINDOW_WIDTH//2 - 130, WINDOW_HEIGHT//2 + 90), 
                             self.font, CYAN)
    
    def restart_game(self):
        """Startet das Spiel neu"""
        self.level = 1
        self.score = 0
        self.lives = self.max_lives
        self.invulnerable = False
        self.invulnerable_time = 0
        self.level_complete = False
        self.boss = None  # Boss zurücksetzen
        self.coins.clear()
        self.platforms.clear()
        self.robots.clear()
        self.birds.clear()  # Vögel auch löschen
        self.game_state = "playing"
        self.setup_game()
    
    def run(self):
        """Hauptspielschleife"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()