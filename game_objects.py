import pygame
import math
import random

import pygame
import math
import random


class Laser:
    """Einfache Laser-Projektil Klasse für Boss-Angriffe"""
    def __init__(self, x, y, direction_x):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 5
        self.speed = 8
        self.direction_x = direction_x
        self.color = (255, 0, 0)  # Rot
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.active = True
    
    def update(self):
        """Bewegt den Laser"""
        if self.active:
            self.x += self.speed * self.direction_x
            self.rect.x = self.x
            
            # Laser löschen wenn außerhalb des Bildschirms
            if self.x < -50 or self.x > 850:
                self.active = False
    
    def collides_with(self, other):
        """Prüft Kollision mit anderem Objekt"""
        return self.active and self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet den Laser"""
        if self.active:
            pygame.draw.rect(screen, self.color, self.rect)
            # Glow-Effekt
            pygame.draw.rect(screen, (255, 100, 100), 
                           (self.rect.x - 1, self.rect.y - 1, 
                            self.rect.width + 2, self.rect.height + 2), 1)


class Bomb:
    """Boss-Bomben die nach unten fallen"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 15
        self.height = 15
        self.speed = 4
        self.color = (255, 165, 0)  # Orange
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.active = True
        self.fuse_timer = 180  # 1.8 Sekunden bis Explosion bei 100 FPS
        
        # Warnstrahl vor der Bombe
        self.warning_timer = 80  # 0.8 Sekunden Warnung
        self.target_x = x  # Wo die Bombe landen wird
        self.is_falling = False  # Bombe fällt erst nach Warnung
    
    def update(self):
        """Bewegt die Bombe nach unten"""
        if self.active:
            # Erst Warnung anzeigen, dann Bombe fallen lassen
            if self.warning_timer > 0:
                self.warning_timer -= 1
                # Bombe ist noch nicht sichtbar, nur Warnstrahl
                if self.warning_timer == 0:
                    self.is_falling = True
            
            # Bombe fällt erst nach Warnung
            if self.is_falling:
                self.y += self.speed
                self.rect.y = self.y
                self.fuse_timer -= 1
                
                # Bombe explodiert nach Timer oder wenn sie den Boden berührt
                if self.fuse_timer <= 0 or self.y > 600:
                    self.active = False
    
    def collides_with(self, other):
        """Prüft Kollision mit anderem Objekt"""
        # Kollision nur wenn Bombe tatsächlich fällt (nicht während Warnung)
        return self.active and self.is_falling and self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet die Bombe und Warnstrahl"""
        if self.active:
            # Warnstrahl zeichnen (vor der Bombe)
            if self.warning_timer > 0:
                # Roter Warnstrahl von oben bis unten
                warning_color = (255, 0, 0) if (self.warning_timer // 10) % 2 else (255, 100, 100)
                pygame.draw.line(screen, warning_color, 
                               (self.target_x, 0), (self.target_x, 600), 3)
                
                # Warnung Text
                if self.warning_timer > 40:  # Erste Hälfte der Warnung
                    font = pygame.font.Font(None, 24)
                    warning_text = font.render("!", True, (255, 0, 0))
                    screen.blit(warning_text, (self.target_x - 5, 20))
            
            # Bombe zeichnen (nur wenn sie fällt)
            elif self.is_falling:
                # Bombe wird rot wenn sie bald explodiert
                if self.fuse_timer < 60:  # Letzte Sekunde
                    bomb_color = (255, 0, 0) if (self.fuse_timer // 10) % 2 else self.color
                else:
                    bomb_color = self.color
                
                pygame.draw.circle(screen, bomb_color, 
                                 (self.rect.centerx, self.rect.centery), 
                                 self.width // 2)
                # Zündschnur
                pygame.draw.circle(screen, (0, 0, 0), 
                                 (self.rect.centerx, self.rect.centery - 8), 2)


class Platform:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.color = (139, 69, 19)  # Braun
        
        # Hitbox für Kollisionen
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen):
        """Zeichnet die Plattform mit schönem 3D-Effekt"""
        # Schatten erst zeichnen
        shadow_rect = pygame.Rect(self.x + 4, self.y + 4, self.width, self.height)
        pygame.draw.rect(screen, (60, 30, 10), shadow_rect)
        
        # Gradient für die Plattform
        for i in range(self.height):
            ratio = i / self.height
            r = int(self.color[0] * (1 - ratio * 0.3))
            g = int(self.color[1] * (1 - ratio * 0.3))
            b = int(self.color[2] * (1 - ratio * 0.3))
            line_color = (r, g, b)
            pygame.draw.line(screen, line_color, 
                           (self.x, self.y + i), 
                           (self.x + self.width, self.y + i))
        
        # Obere Kante hervorheben (Gras-Effekt)
        grass_color = (50, 150, 50)
        pygame.draw.rect(screen, grass_color, (self.x, self.y - 2, self.width, 4))
        
        # Kleine Gras-Details
        for i in range(0, self.width, 8):
            grass_x = self.x + i + random.randint(-2, 2)
            pygame.draw.line(screen, (30, 100, 30), 
                           (grass_x, self.y - 2), 
                           (grass_x, self.y - 6), 2)
        
        # Seitliche Highlights für 3D-Effekt
        light_color = (min(255, self.color[0] + 40), 
                      min(255, self.color[1] + 30), 
                      min(255, self.color[2] + 20))
        pygame.draw.line(screen, light_color, 
                        (self.x, self.y), 
                        (self.x, self.y + self.height), 3)
        pygame.draw.line(screen, light_color, 
                        (self.x, self.y), 
                        (self.x + self.width, self.y), 3)


class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 12
        self.color = (255, 215, 0)  # Gold
        self.collected = False
        
        # Animation
        self.spin_angle = 0
        self.bob_offset = 0
        self.bob_speed = 0.06  # Reduziert für 100 FPS
        
        # Hitbox für Kollisionen
        self.rect = pygame.Rect(self.x - self.radius, self.y - self.radius, 
                               self.radius * 2, self.radius * 2)
    
    def update(self):
        """Aktualisiert die Münzen-Animation"""
        self.spin_angle += 3  # Reduziert für 100 FPS
        self.bob_offset = math.sin(pygame.time.get_ticks() * self.bob_speed) * 3
        
        # Hitbox aktualisieren
        self.rect.y = self.y + self.bob_offset - self.radius
    
    def draw(self, screen):
        """Zeichnet die Münze mit verbesserter Animation und Effekten"""
        if not self.collected:
            self.update()
            
            # Münze mit Bob-Animation
            draw_y = self.y + self.bob_offset
            
            # Glow-Effekt um die Münze
            for i in range(5, 0, -1):
                glow_alpha = 30 - i * 5
                glow_radius = self.radius + i * 2
                glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (255, 215, 0, glow_alpha), 
                                 (glow_radius, glow_radius), glow_radius)
                screen.blit(glow_surface, 
                          (int(self.x - glow_radius), int(draw_y - glow_radius)))
            
            # Schatten unter der Münze
            shadow_y = self.y + 15  # Schatten auf dem Boden
            shadow_surface = pygame.Surface((self.radius * 2, 8), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_surface, (0, 0, 0, 100), 
                              (0, 0, self.radius * 2, 8))
            screen.blit(shadow_surface, (int(self.x - self.radius), int(shadow_y)))
            
            # Äußerer Ring (dunkler) mit Gradient
            for i in range(3):
                ring_color = (max(0, 218 - i * 30), max(0, 165 - i * 20), max(0, 32 - i * 5))
                pygame.draw.circle(screen, ring_color, 
                                 (int(self.x), int(draw_y)), self.radius + 2 - i)
            
            # Hauptmünze mit Gradient
            for i in range(self.radius):
                ratio = i / self.radius
                r = int(255 * (1 - ratio * 0.2))
                g = int(215 * (1 - ratio * 0.2))
                b = int(0 * (1 - ratio * 0.2))
                color = (r, g, b)
                if self.radius - i > 0:
                    pygame.draw.circle(screen, color, 
                                     (int(self.x), int(draw_y)), self.radius - i)
            
            # Glänzender Highlight
            highlight_x = int(self.x - 4)
            highlight_y = int(draw_y - 4)
            pygame.draw.circle(screen, (255, 255, 255), (highlight_x, highlight_y), 6)
            pygame.draw.circle(screen, (255, 255, 220), (highlight_x, highlight_y), 4)
            
            # Rotierendes Stern-Symbol
            star_angle = self.spin_angle
            star_points = []
            star_center = (int(self.x), int(draw_y))
            
            # 5-zackiger Stern
            for i in range(10):
                angle = star_angle + i * 36
                radius = 6 if i % 2 == 0 else 3
                x = star_center[0] + radius * math.cos(math.radians(angle))
                y = star_center[1] + radius * math.sin(math.radians(angle))
                star_points.append((x, y))
            
            if len(star_points) >= 3:
                pygame.draw.polygon(screen, (200, 100, 0), star_points)


class Robot:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 25
        self.height = 30
        self.speed = 0.9  # Reduziert für 100 FPS
        self.color = (150, 50, 50)  # Dunkelrot
        self.eye_color = (255, 0, 0)  # Rote Augen
        
        # AI Verhalten
        self.direction_x = random.choice([-1, 1])  # Startet in zufällige Richtung
        self.patrol_distance = 150
        self.start_x = x
        self.chase_range = 100  # Distanz ab der der Roboter den Spieler verfolgt
        self.chase_speed = 1.5  # Reduziert für 100 FPS
        
        # Physik
        self.velocity_y = 0
        self.gravity = 0.8
        self.on_ground = False
        
        # Hitbox für Kollisionen
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self, player, platforms):
        """Aktualisiert den Roboter (AI, Physik, etc.)"""
        # Distanz zum Spieler berechnen
        distance_to_player = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        
        # AI Verhalten: Verfolgen oder Patrouillieren
        if distance_to_player < self.chase_range:
            # Spieler verfolgen
            if player.x < self.x:
                self.x -= self.chase_speed
            elif player.x > self.x:
                self.x += self.chase_speed
        else:
            # Patrouillieren
            self.x += self.direction_x * self.speed
            
            # Richtung ändern wenn zu weit vom Startpunkt entfernt
            if abs(self.x - self.start_x) > self.patrol_distance:
                self.direction_x *= -1
        
        # Schwerkraft anwenden
        if not self.on_ground:
            self.velocity_y += self.gravity
            if self.velocity_y > 15:  # Max fall speed
                self.velocity_y = 15
        
        # Vertikale Bewegung
        self.y += self.velocity_y
        
        # Kollisionen mit Plattformen prüfen
        self.check_platform_collisions(platforms)
        
        # Bildschirmgrenzen (horizontal)
        if self.x < 0:
            self.x = 0
            self.direction_x = 1
        elif self.x + self.width > 800:
            self.x = 800 - self.width
            self.direction_x = -1
        
        # Hitbox aktualisieren
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Roboter fallen lassen wenn er zu tief fällt
        if self.y > 650:  # Etwas über dem Bildschirmrand
            self.respawn()
    
    def check_platform_collisions(self, platforms):
        """Prüft Kollisionen mit Plattformen"""
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0:  # Fallend
                    self.y = platform.y - self.height
                    self.velocity_y = 0
                    self.on_ground = True
                    self.rect.y = self.y
                    break
    
    def respawn(self):
        """Lässt den Roboter an einer sicheren Position respawnen"""
        self.x = self.start_x
        self.y = 400  # Mittlere Höhe
        self.velocity_y = 0
        self.direction_x = random.choice([-1, 1])
    
    def collides_with(self, other):
        """Prüft Kollision mit einem anderen Objekt"""
        return self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet den Roboter"""
        # Roboter Körper (Rechteck)
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))
        
        # Roboter Outline
        pygame.draw.rect(screen, (100, 30, 30), (self.x, self.y, self.width, self.height), 2)
        
        # Kopf
        head_size = 15
        head_x = self.x + (self.width - head_size) // 2
        head_y = self.y - head_size + 5
        pygame.draw.rect(screen, (120, 60, 60), (head_x, head_y, head_size, head_size))
        
        # Augen (rote LEDs)
        eye_size = 3
        left_eye_x = head_x + 3
        right_eye_x = head_x + head_size - 3 - eye_size
        eye_y = head_y + 4
        
        pygame.draw.circle(screen, self.eye_color, (left_eye_x + eye_size//2, eye_y + eye_size//2), eye_size)
        pygame.draw.circle(screen, self.eye_color, (right_eye_x + eye_size//2, eye_y + eye_size//2), eye_size)
        
        # Antenne
        antenna_x = self.x + self.width // 2
        antenna_y = head_y
        pygame.draw.line(screen, (200, 200, 200), (antenna_x, antenna_y), (antenna_x, antenna_y - 8), 2)
        pygame.draw.circle(screen, self.eye_color, (antenna_x, antenna_y - 8), 2)
        
        # Beine
        leg_width = 4
        leg_height = 8
        left_leg_x = self.x + 4
        right_leg_x = self.x + self.width - 4 - leg_width
        leg_y = self.y + self.height
        
        pygame.draw.rect(screen, (80, 40, 40), (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(screen, (80, 40, 40), (right_leg_x, leg_y, leg_width, leg_height))


class PickupArrow:
    """Pfeil der im Level herumliegt und eingesammelt werden kann"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 25
        self.height = 8
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
        self.color = (160, 82, 45)  # Braun
        self.glow_timer = 0  # Für Glow-Effekt
        self.bob_offset = 0  # Für schwebende Bewegung
        
    def update(self):
        """Aktualisiert den Pfeil (Glow und Bobbing)"""
        self.glow_timer += 3
        self.bob_offset = math.sin(self.glow_timer * 0.1) * 3  # Auf und ab schweben
        
        # Rect für Kollision aktualisieren (bob_offset berücksichtigen)
        self.rect.y = self.y + int(self.bob_offset)
        
    def collides_with(self, other):
        """Prüft Kollision mit anderem Objekt"""
        return self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet den Pickup-Pfeil"""
        # Schwebende Position
        draw_y = self.y + self.bob_offset
        
        # Glow-Effekt (sicherstellen, dass Werte zwischen 0-255 sind)
        glow_intensity = int(50 + 30 * abs(math.sin(self.glow_timer * 0.2)))
        glow_color = (255, min(255, 200 + glow_intensity), 100)
        
        # Glow-Hintergrund
        glow_rect = pygame.Rect(self.x - 3, draw_y - 3, self.width + 6, self.height + 6)
        pygame.draw.rect(screen, glow_color, glow_rect, 2)
        
        # Pfeil-Körper
        pygame.draw.rect(screen, self.color, (self.x, draw_y, self.width - 5, self.height))
        
        # Pfeil-Spitze
        tip_points = [
            (self.x + self.width, draw_y + self.height // 2),  # Spitze
            (self.x + self.width - 8, draw_y),  # Oben
            (self.x + self.width - 8, draw_y + self.height)  # Unten
        ]
        pygame.draw.polygon(screen, (100, 50, 25), tip_points)
        
        # Befiederung
        feather_x = self.x + 2
        pygame.draw.polygon(screen, (200, 180, 140), [
            (feather_x, draw_y + 2),
            (feather_x + 6, draw_y),
            (feather_x + 6, draw_y + self.height),
            (feather_x, draw_y + self.height - 2)
        ])


class Lock:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 60
        self.height = 40
        self.locked = True
        self.animation_timer = 0
        
        # Farben
        self.lock_color = (139, 69, 19)  # Braun
        self.keyhole_color = (0, 0, 0)  # Schwarz
        self.chain_color = (150, 150, 150)  # Grau
        
        # Hitbox
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def unlock(self):
        """Entsperrt das Schloss"""
        self.locked = False
    
    def update(self):
        """Aktualisiert die Animation"""
        self.animation_timer += 1
    
    def draw(self, screen):
        """Zeichnet das Schloss"""
        if self.locked:
            self.update()
            
            # Ketten/Riegel zeichnen (horizontal über die ganze Breite)
            chain_y = self.y + self.height // 2
            pygame.draw.rect(screen, self.chain_color, (0, chain_y - 3, 800, 6))
            pygame.draw.rect(screen, (100, 100, 100), (0, chain_y - 3, 800, 6), 2)
            
            # Schloss-Körper
            lock_x = self.x - self.width // 2
            lock_y = self.y - self.height // 2
            
            # Schatten
            pygame.draw.rect(screen, (80, 40, 20), (lock_x + 3, lock_y + 3, self.width, self.height))
            
            # Hauptschloss
            pygame.draw.rect(screen, self.lock_color, (lock_x, lock_y, self.width, self.height))
            pygame.draw.rect(screen, (100, 50, 25), (lock_x, lock_y, self.width, self.height), 3)
            
            # Schloss-Bügel (oben)
            center_x = lock_x + self.width // 2
            shackle_width = 30
            shackle_height = 20
            shackle_thickness = 6
            
            # Äußerer Bügel
            pygame.draw.arc(screen, self.chain_color, 
                          (center_x - shackle_width//2, lock_y - shackle_height, 
                           shackle_width, shackle_height * 2), 
                          0, math.pi, shackle_thickness)
            
            # Innerer Bügel (für 3D-Effekt)
            pygame.draw.arc(screen, (120, 120, 120), 
                          (center_x - shackle_width//2 + 2, lock_y - shackle_height + 2, 
                           shackle_width - 4, shackle_height * 2 - 4), 
                          0, math.pi, 3)
            
            # Schlüsselloch
            keyhole_size = 8
            keyhole_x = center_x - keyhole_size // 2
            keyhole_y = lock_y + self.height // 2 - keyhole_size // 2
            
            # Schlüsselloch (Kreis)
            pygame.draw.circle(screen, self.keyhole_color, 
                             (keyhole_x + keyhole_size//2, keyhole_y + keyhole_size//2), 
                             keyhole_size//2)
            
            # Schlüsselloch (Schlitz)
            slot_width = 3
            slot_height = 10
            slot_x = keyhole_x + keyhole_size//2 - slot_width//2
            slot_y = keyhole_y + keyhole_size//2
            pygame.draw.rect(screen, self.keyhole_color, 
                           (slot_x, slot_y, slot_width, slot_height))
            
            # Text "SAMMLE ALLE MÜNZEN!"
            font = pygame.font.Font(None, 32)
            text = font.render("SAMMLE ALLE MÜNZEN!", True, (255, 255, 255))
            text_rect = text.get_rect(center=(400, lock_y - 40))
            
            # Text-Schatten
            shadow_text = font.render("SAMMLE ALLE MÜNZEN!", True, (0, 0, 0))
            shadow_rect = shadow_text.get_rect(center=(402, lock_y - 38))
            screen.blit(shadow_text, shadow_rect)
            screen.blit(text, text_rect)
            
            # Animierter Glitzer-Effekt
            if self.animation_timer % 50 < 25:  # Angepasst für 100 FPS
                glitter_positions = [
                    (lock_x + 10, lock_y + 5),
                    (lock_x + self.width - 10, lock_y + 8),
                    (lock_x + self.width // 2, lock_y + self.height - 8),
                ]
                for gx, gy in glitter_positions:
                    pygame.draw.circle(screen, (255, 255, 255), (gx, gy), 2)
        else:
            # Entsperrtes Schloss (optional: kurze Animation zeigen)
            pass


class BossSoul:
    """Die Seele des Bosses, die nach seinem Tod erscheint"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.color = (100, 255, 255)  # Cyan/Blau
        self.glow_color = (200, 255, 255)  # Heller Cyan
        self.velocity_y = -2  # Schwebt nach oben
        self.float_timer = 0
        self.fade_timer = 495  # 3 Sekunden bei 165 FPS
        self.alpha = 255
        self.collected = False
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        """Seele schwebt nach oben und verschwindet langsam"""
        if self.collected:
            return
            
        # Sanftes Schweben nach oben
        self.y += self.velocity_y
        self.float_timer += 1
        
        # Sanfte horizontale Bewegung (wie ein schwebendes Licht)
        self.x += math.sin(self.float_timer * 0.1) * 0.5
        
        # Verblassen
        self.fade_timer -= 1
        if self.fade_timer <= 0:
            self.alpha = 0
        else:
            self.alpha = int(255 * (self.fade_timer / 495))  # Angepasst für 165 FPS
        
        # Hitbox aktualisieren
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, screen):
        """Zeichnet die Seele mit Glow-Effekt"""
        if self.collected or self.alpha <= 0:
            return
        
        # Glow-Effekt (mehrere Kreise)
        for radius in range(20, 5, -3):
            alpha = max(0, int(self.alpha * 0.3 * (1 - (radius - 5) / 15)))
            glow_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*self.glow_color, alpha), (radius, radius), radius)
            screen.blit(glow_surface, (self.x + self.width//2 - radius, self.y + self.height//2 - radius))
        
        # Kern der Seele
        soul_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        pygame.draw.circle(soul_surface, (*self.color, self.alpha), (self.width//2, self.height//2), self.width//2)
        pygame.draw.circle(soul_surface, (255, 255, 255, min(200, self.alpha)), (self.width//2, self.height//2), self.width//4)
        screen.blit(soul_surface, (self.x, self.y))
    
    def collides_with(self, other):
        """Prüft Kollision mit anderem Objekt"""
        return not self.collected and self.rect.colliderect(other.rect)


class Boss:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 80
        self.height = 100
        self.max_health = 300  # Viel mehr HP für längeren Kampf!
        self.health = self.max_health
        self.speed = 1.2
        self.color = (50, 50, 50)  # Dunkelgrau
        self.eye_color = (255, 100, 0)  # Orange Augen
        
        # Boss AI und Angriffe
        self.direction_x = 1
        self.attack_timer = 0
        self.attack_cooldown = 248  # Frames zwischen Angriffen (angepasst für 165 FPS)
        self.attack_type = 0  # 0=Bewegung, 1=Laser, 2=Sprung
        self.is_attacking = False
        
        # Physik
        self.velocity_y = 0
        self.gravity = 1.0
        self.on_ground = False
        self.jump_strength = -18
        
        # Laser-Angriff
        self.laser_active = False
        self.laser_timer = 0
        self.laser_duration = 165  # Angepasst für 165 FPS
        self.laser_charge_time = 83  # Angepasst für 165 FPS
        self.lasers = []  # Liste für aktive Laser-Projektile
        
        # Bomben-Angriff
        self.bombs = []  # Liste für aktive Bomben
        
        # Animation
        self.animation_timer = 0
        self.damaged_timer = 0  # Für Schaden-Blink-Effekt
        self.damage_cooldown = 0  # Schaden-Verzögerung
        
        # Tod und Seele
        self.is_dead = False
        self.death_timer = 0
        self.fall_velocity = 0
        self.soul = None  # Die Seele des Bosses
        
        # Hitbox
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self, player, platforms):
        """Aktualisiert den Boss (AI, Angriffe, Physik)"""
        self.animation_timer += 1
        
        # Wenn Boss tot ist, nur Fall-Animation und Seele verwalten
        if self.is_dead:
            # Boss fällt nach unten
            self.fall_velocity += 0.8  # Schwerkraft
            self.y += self.fall_velocity
            
            # Todes-Timer für Effekte
            self.death_timer += 1
            
            # Seele erstellen nach kurzer Zeit
            if self.death_timer == 99 and not self.soul:  # Nach 0.6 Sekunden bei 165 FPS
                soul_x = self.x + self.width // 2 - 15  # Zentriert über dem Boss
                soul_y = self.y + self.height // 2 - 15
                self.soul = BossSoul(soul_x, soul_y)
            
            # Seele aktualisieren
            if self.soul:
                self.soul.update()
            
            return  # Keine weiteren Updates wenn tot
        
        # Schaden-Blink-Timer
        if self.damaged_timer > 0:
            self.damaged_timer -= 1
        
        # Schaden-Cooldown Timer
        if self.damage_cooldown > 0:
            self.damage_cooldown -= 1
        
        # Laser aktualisieren
        for laser in self.lasers[:]:  # Kopie für sicheres Entfernen
            laser.update()
            if not laser.active:
                self.lasers.remove(laser)
        
        # Bomben aktualisieren
        for bomb in self.bombs[:]:  # Kopie für sicheres Entfernen
            bomb.update()
            if not bomb.active:
                self.bombs.remove(bomb)
        
        # Schwerkraft anwenden
        if not self.on_ground:
            self.velocity_y += self.gravity
            if self.velocity_y > 15:
                self.velocity_y = 15
        
        # Vertikale Bewegung
        self.y += self.velocity_y
        
        # Kollisionen mit Plattformen prüfen
        self.check_platform_collisions(platforms)
        
        # Boss AI
        if not self.is_attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.start_attack(player)
            else:
                # Normale Bewegung
                self.move_towards_player(player)
        else:
            self.execute_attack(player)
        
        # Bildschirmgrenzen
        if self.x < 0:
            self.x = 0
            self.direction_x = 1
        elif self.x + self.width > 800:
            self.x = 800 - self.width
            self.direction_x = -1
        
        # Hitbox aktualisieren
        self.rect.x = self.x
        self.rect.y = self.y
    
    def move_towards_player(self, player):
        """Bewegt den Boss zum Spieler"""
        distance_to_player = abs(self.x - player.x)
        
        if distance_to_player > 50:  # Näher kommen
            if player.x < self.x:
                self.x -= self.speed
                self.direction_x = -1
            else:
                self.x += self.speed
                self.direction_x = 1
    
    def start_attack(self, player):
        """Startet einen zufälligen Angriff"""
        self.is_attacking = True
        self.attack_type = random.choice([1, 2, 3, 4])  # Laser, Sprung, Wut-Modus, Bomben
        
        if self.attack_type == 1:  # Laser-Angriff
            self.laser_active = True
            self.laser_timer = self.laser_duration + self.laser_charge_time
        elif self.attack_type == 2:  # Sprung-Angriff
            if self.on_ground:
                self.velocity_y = self.jump_strength
                self.on_ground = False
        elif self.attack_type == 4:  # Bomben-Angriff
            # Bomben über Spieler werfen (mit Warnstrahl)
            target_x = player.x + random.randint(-50, 50)  # Etwas ungenau
            bomb_x = target_x  # Bombe startet über dem Ziel
            bomb_y = self.y - 50  # Bombe startet über dem Boss
            new_bomb = Bomb(bomb_x, bomb_y)
            new_bomb.target_x = target_x  # Ziel für Warnstrahl
            self.bombs.append(new_bomb)
        # attack_type 3 = Wut-Modus (schnelle Bewegung)
    
    def execute_attack(self, player):
        """Führt den aktuellen Angriff aus"""
        if self.attack_type == 1:  # Laser
            # Laser schießen
            if self.laser_timer == self.laser_duration:  # Beim Start
                direction = 1 if player.x > self.x else -1
                laser_x = self.x + self.width // 2
                laser_y = self.y + self.height // 2
                self.lasers.append(Laser(laser_x, laser_y, direction))
            
            self.laser_timer -= 1
            if self.laser_timer <= 0:
                self.laser_active = False
                self.is_attacking = False
                self.attack_timer = self.attack_cooldown
        
        elif self.attack_type == 2:  # Sprung
            if self.on_ground:  # Gelandet
                self.is_attacking = False
                self.attack_timer = self.attack_cooldown
        
        elif self.attack_type == 3:  # Wut-Modus
            # Schnelle Bewegung für kurze Zeit
            self.move_towards_player(player)
            if player.x < self.x:
                self.x -= self.speed * 2
            else:
                self.x += self.speed * 2
            
            self.attack_timer -= 1
            if self.attack_timer <= -99:  # 99 Frames Wut (angepasst für 165 FPS)
                self.is_attacking = False
                self.attack_timer = self.attack_cooldown
        
        elif self.attack_type == 4:  # Bomben-Angriff
            # Bomben-Angriff ist sofort fertig
            self.is_attacking = False
            self.attack_timer = self.attack_cooldown
    
    def check_platform_collisions(self, platforms):
        """Kollisionen mit Plattformen"""
        self.on_ground = False
        for platform in platforms:
            if self.rect.colliderect(platform.rect):
                if self.velocity_y > 0:
                    self.y = platform.y - self.height
                    self.velocity_y = 0
                    self.on_ground = True
                    self.rect.y = self.y
                    break
    
    def take_damage(self, damage=10):
        """Boss nimmt Schaden (mit Cooldown)"""
        if self.damage_cooldown > 0 or self.is_dead:
            return False  # Noch im Cooldown oder bereits tot, kein Schaden
        
        self.health -= damage
        self.damaged_timer = 33  # Blink-Effekt (angepasst für 165 FPS)
        self.damage_cooldown = 99  # 99 Frames Cooldown (0.6 Sekunden bei 165 FPS)
        
        if self.health <= 0:
            # Boss stirbt!
            self.is_dead = True
            self.health = 0
            self.death_timer = 0
            self.fall_velocity = 0
            # Alle Angriffe stoppen
            self.is_attacking = False
            self.laser_active = False
            self.lasers.clear()
            self.bombs.clear()
            return True  # Boss besiegt
        return False
    
    def get_laser_rect(self):
        """Gibt Laser-Hitbox zurück"""
        if self.laser_active and self.laser_timer < self.laser_duration:
            # Laser geht horizontal über ganzen Bildschirm
            laser_y = self.y + self.height // 2 - 5
            return pygame.Rect(0, laser_y, 800, 10)
        return None
    
    def draw(self, screen):
        """Zeichnet den Boss"""
        # Boss-Farbe (blinkt bei Schaden oder wird grau wenn tot)
        if self.is_dead:
            boss_color = (80, 80, 80)  # Grau wenn tot
        else:
            boss_color = (255, 100, 100) if self.damaged_timer > 0 else self.color
        
        # Boss-Körper
        pygame.draw.rect(screen, boss_color, (self.x, self.y, self.width, self.height))
        pygame.draw.rect(screen, (30, 30, 30), (self.x, self.y, self.width, self.height), 4)
        
        # Boss-Kopf
        head_size = 40
        head_x = self.x + (self.width - head_size) // 2
        head_y = self.y - 10
        pygame.draw.rect(screen, boss_color, (head_x, head_y, head_size, head_size))
        pygame.draw.rect(screen, (30, 30, 30), (head_x, head_y, head_size, head_size), 3)
        
        # Augen (rot wenn tot, sonst orange)
        eye_size = 8
        left_eye_x = head_x + 8
        right_eye_x = head_x + head_size - 8 - eye_size
        eye_y = head_y + 12
        
        eye_color = (100, 100, 100) if self.is_dead else self.eye_color
        
        pygame.draw.circle(screen, eye_color, (left_eye_x + eye_size//2, eye_y + eye_size//2), eye_size//2)
        pygame.draw.circle(screen, eye_color, (right_eye_x + eye_size//2, eye_y + eye_size//2), eye_size//2)
        
        if not self.is_dead:
            pygame.draw.circle(screen, (255, 255, 255), (left_eye_x + eye_size//2, eye_y + eye_size//2), 2)
            pygame.draw.circle(screen, (255, 255, 255), (right_eye_x + eye_size//2, eye_y + eye_size//2), 2)
        
        # Arme
        arm_width = 15
        arm_height = 40
        left_arm_x = self.x - arm_width
        right_arm_x = self.x + self.width
        arm_y = self.y + 20
        
        pygame.draw.rect(screen, boss_color, (left_arm_x, arm_y, arm_width, arm_height))
        pygame.draw.rect(screen, boss_color, (right_arm_x, arm_y, arm_width, arm_height))
        
        # Laser-Angriff zeichnen (nur wenn nicht tot)
        if not self.is_dead and self.laser_active:
            laser_rect = self.get_laser_rect()
            if laser_rect:
                if self.laser_timer > self.laser_duration:
                    # Lade-Phase (blinkend)
                    if (self.laser_timer // 5) % 2:
                        pygame.draw.rect(screen, (255, 200, 0), laser_rect)
                else:
                    # Aktiver Laser
                    pygame.draw.rect(screen, (255, 0, 0), laser_rect)
                    pygame.draw.rect(screen, (255, 255, 255), (laser_rect.x, laser_rect.y + 3, laser_rect.width, 4))
        
        # Laser-Projektile zeichnen
        for laser in self.lasers:
            laser.draw(screen)
        
        # Bomben zeichnen
        for bomb in self.bombs:
            bomb.draw(screen)
        
        # Seele zeichnen (falls vorhanden)
        if self.soul:
            self.soul.draw(screen)
        
        # Health Bar (nur wenn nicht tot)
        if not self.is_dead:
            bar_width = self.width
            bar_height = 8
            bar_x = self.x
            bar_y = self.y - 20
            
            # Hintergrund
            pygame.draw.rect(screen, (100, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            
            # Gesundheit
            health_width = int(bar_width * (self.health / self.max_health))
            pygame.draw.rect(screen, (0, 255, 0), (bar_x, bar_y, health_width, bar_height))
            
            # Rahmen
            pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)


class Bird:
    """Böser Vogel-Gegner der fliegt und den Spieler verfolgt"""
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 15
        self.speed = 1.2  # Etwas schneller als Roboter
        self.color = (80, 40, 120)  # Dunkelviolett
        self.wing_color = (100, 60, 140)  # Helleres Violett für Flügel
        self.eye_color = (255, 255, 0)  # Gelbe Augen
        
        # AI Verhalten
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.choice([-1, 1])
        self.patrol_distance = 120
        self.start_x = x
        self.start_y = y
        self.chase_range = 120  # Größerer Verfolgungsbereich als Roboter
        self.chase_speed = 2.0
        
        # Flugverhalten
        self.wing_flap_timer = 0
        self.wing_flap_speed = 0.3  # Wie schnell die Flügel schlagen
        self.vertical_float = 0  # Für das Schweben
        self.float_speed = 0.05
        
        # Hitbox für Kollisionen
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self, player, platforms):
        """Aktualisiert den Vogel (AI, Flugverhalten, etc.)"""
        # Distanz zum Spieler berechnen
        distance_to_player = math.sqrt((self.x - player.x)**2 + (self.y - player.y)**2)
        
        # AI Verhalten: Verfolgen oder Patrouillieren
        if distance_to_player < self.chase_range:
            # Spieler verfolgen (in beide Richtungen)
            if player.x < self.x:
                self.x -= self.chase_speed
            elif player.x > self.x:
                self.x += self.chase_speed
                
            if player.y < self.y:
                self.y -= self.chase_speed * 0.7  # Etwas langsamer vertikal
            elif player.y > self.y:
                self.y += self.chase_speed * 0.7
        else:
            # Patrouillieren
            self.x += self.direction_x * self.speed
            self.y += self.direction_y * self.speed * 0.5  # Langsamere vertikale Bewegung
            
            # Richtung ändern wenn zu weit vom Startpunkt entfernt
            if abs(self.x - self.start_x) > self.patrol_distance:
                self.direction_x *= -1
            if abs(self.y - self.start_y) > self.patrol_distance // 2:
                self.direction_y *= -1
        
        # Schweben-Effekt hinzufügen
        self.vertical_float += self.float_speed
        self.y += math.sin(self.vertical_float) * 0.5
        
        # Flügelschlag-Animation
        self.wing_flap_timer += self.wing_flap_speed
        
        # Bildschirmgrenzen
        if self.x < 0:
            self.x = 0
            self.direction_x = 1
        elif self.x + self.width > 800:
            self.x = 800 - self.width
            self.direction_x = -1
            
        if self.y < 50:  # Nicht zu hoch fliegen
            self.y = 50
            self.direction_y = 1
        elif self.y > 500:  # Nicht zu tief fliegen
            self.y = 500
            self.direction_y = -1
        
        # Hitbox aktualisieren
        self.rect.x = self.x
        self.rect.y = self.y
        
        # Vogel respawnen wenn er zu weit weg ist
        if self.y > 650:
            self.respawn()
    
    def respawn(self):
        """Lässt den Vogel an einer sicheren Position respawnen"""
        self.x = self.start_x
        self.y = self.start_y
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.choice([-1, 1])
    
    def collides_with(self, other):
        """Prüft Kollision mit einem anderen Objekt"""
        return self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet den Vogel mit Flügelschlag-Animation"""
        # Körper (Oval)
        body_rect = pygame.Rect(self.x + 4, self.y + 3, self.width - 8, self.height - 6)
        pygame.draw.ellipse(screen, self.color, body_rect)
        
        # Flügel (animiert)
        wing_offset = int(math.sin(self.wing_flap_timer * 8) * 3)  # Flügelschlag
        
        # Linker Flügel
        left_wing_points = [
            (self.x + 2, self.y + 5 + wing_offset),
            (self.x - 2, self.y + 2 + wing_offset),
            (self.x + 6, self.y + 8 + wing_offset)
        ]
        pygame.draw.polygon(screen, self.wing_color, left_wing_points)
        
        # Rechter Flügel
        right_wing_points = [
            (self.x + self.width - 2, self.y + 5 + wing_offset),
            (self.x + self.width + 2, self.y + 2 + wing_offset),
            (self.x + self.width - 6, self.y + 8 + wing_offset)
        ]
        pygame.draw.polygon(screen, self.wing_color, right_wing_points)
        
        # Kopf
        head_size = 8
        head_x = self.x + (self.width - head_size) // 2
        head_y = self.y - 2
        pygame.draw.circle(screen, self.color, (head_x + head_size//2, head_y + head_size//2), head_size//2)
        
        # Augen
        eye_size = 2
        left_eye_x = head_x + 2
        right_eye_x = head_x + head_size - 2 - eye_size
        eye_y = head_y + 2
        
        pygame.draw.circle(screen, self.eye_color, (left_eye_x, eye_y), eye_size)
        pygame.draw.circle(screen, self.eye_color, (right_eye_x, eye_y), eye_size)
        
        # Schnabel
        beak_points = [
            (self.x + self.width // 2, head_y + head_size),
            (self.x + self.width // 2 - 2, head_y + head_size + 3),
            (self.x + self.width // 2 + 2, head_y + head_size + 3)
        ]
        pygame.draw.polygon(screen, (255, 165, 0), beak_points)  # Orange Schnabel
        
        # Schweif
        tail_points = [
            (self.x + self.width // 2, self.y + self.height),
            (self.x + self.width // 2 - 3, self.y + self.height + 4),
            (self.x + self.width // 2 + 3, self.y + self.height + 4)
        ]
        pygame.draw.polygon(screen, self.wing_color, tail_points)