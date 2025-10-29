import pygame
import sys
import math
import random

class StartMenu:
    def __init__(self, screen, font, big_font):
        self.screen = screen
        self.font = font
        self.big_font = big_font
        self.title_font = pygame.font.Font(None, 96)
        self.menu_items = [
            "Spiel starten",
            "Anleitung",
            "Beenden"
        ]
        self.selected_item = 0
        self.animation_timer = 0
        self.background_particles = []
        
        # Erstelle Hintergrund-Partikel für Effekt
        for _ in range(50):
            particle = {
                'x': random.randint(0, 800),
                'y': random.randint(0, 600),
                'speed': random.uniform(0.5, 2.0),
                'size': random.randint(1, 3),
                'brightness': random.randint(100, 255)
            }
            self.background_particles.append(particle)
    
    def handle_events(self, event):
        """Behandelt Menü-Events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_item = (self.selected_item - 1) % len(self.menu_items)
                return "navigate"
            elif event.key == pygame.K_DOWN:
                self.selected_item = (self.selected_item + 1) % len(self.menu_items)
                return "navigate"
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                if self.selected_item == 0:
                    return "start_game"
                elif self.selected_item == 1:
                    return "show_instructions"
                elif self.selected_item == 2:
                    return "quit"
            elif event.key == pygame.K_ESCAPE:
                return "quit"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = event.pos
            # Prüfe ob auf Menüpunkt geklickt wurde
            for i, item in enumerate(self.menu_items):
                item_y = 300 + i * 80
                if 250 <= mouse_x <= 550 and item_y - 30 <= mouse_y <= item_y + 30:
                    self.selected_item = i
                    if i == 0:
                        return "start_game"
                    elif i == 1:
                        return "show_instructions"
                    elif i == 2:
                        return "quit"
        elif event.type == pygame.MOUSEMOTION:
            mouse_x, mouse_y = event.pos
            # Hover-Effekt
            for i, item in enumerate(self.menu_items):
                item_y = 300 + i * 80
                if 250 <= mouse_x <= 550 and item_y - 30 <= mouse_y <= item_y + 30:
                    self.selected_item = i
        
        return None
    
    def update(self):
        """Aktualisiert das Menü (Animationen)"""
        self.animation_timer += 1
        
        # Bewege Hintergrund-Partikel
        for particle in self.background_particles:
            particle['y'] += particle['speed']
            if particle['y'] > 600:
                particle['y'] = -10
                particle['x'] = random.randint(0, 800)
    
    def draw(self):
        """Zeichnet das Startmenü"""
        # Dunkler Hintergrund mit Verlauf
        for y in range(600):
            color_value = int(20 + (y / 600) * 40)
            color = (color_value, color_value // 2, color_value + 10)
            pygame.draw.line(self.screen, color, (0, y), (800, y))
        
        # Hintergrund-Partikel zeichnen
        for particle in self.background_particles:
            alpha = int(particle['brightness'] * (0.5 + 0.5 * math.sin(self.animation_timer * 0.02)))
            color = (100, 150, 255, alpha)
            pygame.draw.circle(self.screen, (100, 150, 255), 
                             (int(particle['x']), int(particle['y'])), particle['size'])
        
        # Titel mit Glow-Effekt
        title_text = "Double Jump Adventure"
        
        # Glow-Effekt für Titel
        for offset in range(5, 0, -1):
            glow_color = (100 - offset * 15, 150 - offset * 20, 255 - offset * 30)
            title_surface = self.title_font.render(title_text, True, glow_color)
            title_rect = title_surface.get_rect(center=(400 + offset, 120 + offset))
            self.screen.blit(title_surface, title_rect)
        
        # Haupttitel
        title_surface = self.title_font.render(title_text, True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(400, 120))
        self.screen.blit(title_surface, title_rect)
        
        # Untertitel
        subtitle = "Ein episches Platformer-Abenteuer"
        subtitle_surface = self.font.render(subtitle, True, (200, 200, 255))
        subtitle_rect = subtitle_surface.get_rect(center=(400, 180))
        self.screen.blit(subtitle_surface, subtitle_rect)
        
        # Menüpunkte zeichnen
        for i, item in enumerate(self.menu_items):
            item_y = 300 + i * 80
            
            # Hintergrund für ausgewählten Punkt
            if i == self.selected_item:
                # Animierter Glow-Effekt
                glow_size = int(10 + 5 * math.sin(self.animation_timer * 0.1))
                glow_rect = pygame.Rect(200, item_y - 35, 400, 70)
                
                # Mehrere Glow-Layer
                for layer in range(glow_size, 0, -2):
                    alpha = int(30 * (1 - layer / glow_size))
                    glow_surface = pygame.Surface((400 + layer * 2, 70 + layer * 2), pygame.SRCALPHA)
                    glow_color = (100, 200, 255, alpha)
                    pygame.draw.rect(glow_surface, glow_color, 
                                   (0, 0, 400 + layer * 2, 70 + layer * 2), border_radius=15)
                    self.screen.blit(glow_surface, (200 - layer, item_y - 35 - layer))
                
                # Hauptrahmen
                pygame.draw.rect(self.screen, (80, 120, 200), 
                               (200, item_y - 35, 400, 70), border_radius=15)
                pygame.draw.rect(self.screen, (120, 160, 255), 
                               (200, item_y - 35, 400, 70), width=3, border_radius=15)
            
            # Text-Farbe je nach Auswahl
            text_color = (255, 255, 255) if i == self.selected_item else (180, 180, 180)
            
            # Schatten-Effekt
            shadow_surface = self.big_font.render(item, True, (50, 50, 50))
            shadow_rect = shadow_surface.get_rect(center=(402, item_y + 2))
            self.screen.blit(shadow_surface, shadow_rect)
            
            # Haupttext
            text_surface = self.big_font.render(item, True, text_color)
            text_rect = text_surface.get_rect(center=(400, item_y))
            self.screen.blit(text_surface, text_rect)
        
        # Steuerungshinweise
        controls_text = [
            "↑/↓ - Navigation    ENTER/SPACE - Auswählen    ESC - Beenden",
            "Oder verwende die Maus zum Klicken"
        ]
        
        for i, text in enumerate(controls_text):
            control_surface = pygame.font.Font(None, 24).render(text, True, (150, 150, 150))
            control_rect = control_surface.get_rect(center=(400, 520 + i * 25))
            self.screen.blit(control_surface, control_rect)


class InstructionMenu:
    def __init__(self, screen, font, big_font):
        self.screen = screen
        self.font = font
        self.big_font = big_font
        self.scroll_offset = 0
        self.max_scroll = 0
        
        # Anleitung-Inhalte
        self.instructions = [
            ("🎯 SPIELZIEL:", "Erreiche Level 10 und besiege den Boss!"),
            ("", ""),
            ("🎮 STEUERUNG:", ""),
            ("   Pfeiltasten", "Spieler bewegen (links/rechts)"),
            ("   Leertaste", "Springen (2x für Double Jump + Salto!)"),
            ("   X-Taste", "Schwert-Angriff (Nahkampf)"),
            ("   C-Taste", "Bogen laden/schießen (Fernkampf)"),
            ("   M-Taste", "Musik ein/ausschalten"),
            ("", ""),
            ("⚔️ KAMPFSYSTEM:", ""),
            ("   Schwert", "Starker Nahkampf-Angriff"),
            ("   Bogen", "Fernkampf mit begrenzten Pfeilen"),
            ("   Pfeile sammeln", "Laufe über steckende Pfeile"),
            ("", ""),
            ("🏆 LEVEL-ZIELE:", ""),
            ("   1. Münzen sammeln", "Alle Münzen im Level finden"),
            ("   2. Schloss öffnen", "Wird durch Münzen freigeschaltet"),
            ("   3. Decke berühren", "Um das Level abzuschließen"),
            ("", ""),
            ("👾 GEGNER:", ""),
            ("   Roboter", "Normale Gegner in Level 1-9"),
            ("   Boss (Level 10)", "Mächtiger Endgegner mit Spezialangriffen"),
            ("", ""),
            ("💀 BOSS-KAMPF:", ""),
            ("   Phase 1", "Boss besiegen mit Schwert/Bogen"),
            ("   Phase 2", "✨ Seine Seele einsammeln"),
            ("   Phase 3", "🔓 Schloss öffnet sich automatisch"),
            ("", ""),
            ("🎨 FEATURES:", ""),
            ("   10 Level", "Steigende Schwierigkeit"),
            ("   Skin-System", "Farb- und Sprite-basierte Skins"),
            ("   Sound-System", "Musik und Effekte"),
            ("   165 FPS", "Ultra-flüssiges Gameplay"),
            ("", ""),
            ("💡 TIPPS:", ""),
            ("   Double Jump", "Nutze ihn für schwere Sprünge"),
            ("   Pfeile sparen", "Sammle sie regelmäßig ein"),
            ("   Boss-Kampf", "Halte Abstand und nutze Pfeile"),
            ("   Münzen", "Erkunde jeden Winkel des Levels"),
            ("", ""),
            ("Drücke ESC um zurück zum Menü zu gehen", "")
        ]
    
    def handle_events(self, event):
        """Behandelt Anleitung-Events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "back_to_menu"
            elif event.key == pygame.K_UP:
                self.scroll_offset = max(0, self.scroll_offset - 30)
            elif event.key == pygame.K_DOWN:
                self.scroll_offset = min(self.max_scroll, self.scroll_offset + 30)
        elif event.type == pygame.MOUSEWHEEL:
            self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - event.y * 30))
        
        return None
    
    def draw(self):
        """Zeichnet die Anleitung"""
        # Dunkler Hintergrund
        self.screen.fill((30, 30, 40))
        
        # Titel
        title_surface = self.big_font.render("📖 SPIELANLEITUNG", True, (255, 255, 255))
        title_rect = title_surface.get_rect(center=(400, 50))
        self.screen.blit(title_surface, title_rect)
        
        # Anleitung-Text mit Scroll
        y_start = 100 - self.scroll_offset
        line_height = 30
        
        for i, (label, description) in enumerate(self.instructions):
            y_pos = y_start + i * line_height
            
            # Nur zeichnen wenn sichtbar
            if -30 <= y_pos <= 630:
                if label.startswith("🎯") or label.startswith("🎮") or label.startswith("⚔️") or label.startswith("🏆") or label.startswith("👾") or label.startswith("💀") or label.startswith("🎨") or label.startswith("💡"):
                    # Hauptkategorien - größer und farbig
                    text_surface = self.big_font.render(label, True, (255, 255, 100))
                elif label.startswith("   "):
                    # Eingerückte Items
                    text_surface = self.font.render(label, True, (100, 255, 100))
                    if description:
                        desc_surface = self.font.render(f"  - {description}", True, (200, 200, 200))
                        self.screen.blit(desc_surface, (250, y_pos))
                elif label == "":
                    continue  # Leerzeilen überspringen
                else:
                    # Normale Zeilen
                    text_surface = self.font.render(label, True, (255, 255, 255))
                
                if label != "":
                    self.screen.blit(text_surface, (50, y_pos))
        
        # Scroll-Indikatoren
        if self.scroll_offset > 0:
            up_arrow = self.font.render("↑ Scroll nach oben", True, (150, 150, 150))
            self.screen.blit(up_arrow, (600, 100))
        
        total_height = len(self.instructions) * line_height
        self.max_scroll = max(0, total_height - 400)
        
        if self.scroll_offset < self.max_scroll:
            down_arrow = self.font.render("↓ Scroll nach unten", True, (150, 150, 150))
            self.screen.blit(down_arrow, (600, 550))
        
        # Zurück-Hinweis
        back_text = self.font.render("ESC - Zurück zum Hauptmenü", True, (255, 200, 100))
        back_rect = back_text.get_rect(center=(400, 570))
        self.screen.blit(back_text, back_rect)