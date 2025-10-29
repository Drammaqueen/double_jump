import pygame
import math


class Arrow:
    """Pfeil-Projektil für den Bogen"""
    def __init__(self, x, y, direction_x, direction_y, speed):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 3
        self.velocity_x = direction_x * speed  # Horizontale Geschwindigkeit
        self.velocity_y = direction_y * speed  # Vertikale Geschwindigkeit
        self.gravity = 0.3  # Schwerkraft für realistische Flugbahn
        self.color = (160, 82, 45)  # Braun
        self.active = True
        self.stuck = False  # Pfeil bleibt in Plattform stecken
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def update(self):
        """Bewegt den Pfeil mit Schwerkraft"""
        if self.active and not self.stuck:
            # Schwerkraft anwenden
            self.velocity_y += self.gravity
            
            # Position aktualisieren
            self.x += self.velocity_x
            self.y += self.velocity_y
            self.rect.x = self.x
            self.rect.y = self.y
            
            # Pfeil löschen wenn außerhalb des Bildschirms oder Boden berührt
            if self.x < -50 or self.x > 850 or self.y > 650:
                self.active = False
    
    def stick_to_platform(self):
        """Lässt den Pfeil in einer Plattform stecken bleiben"""
        self.stuck = True
        self.velocity_x = 0
        self.velocity_y = 0
    
    def collides_with(self, other):
        """Prüft Kollision mit anderem Objekt"""
        return self.active and not self.stuck and self.rect.colliderect(other.rect)
    
    def draw(self, screen):
        """Zeichnet den Pfeil"""
        if self.active:
            # Pfeil-Körper
            pygame.draw.rect(screen, self.color, self.rect)
            # Pfeil-Spitze basierend auf Geschwindigkeit
            if self.velocity_x > 0:  # Nach rechts
                tip = (self.rect.right, self.rect.centery)
                pygame.draw.polygon(screen, (100, 50, 25), [
                    tip, 
                    (self.rect.right - 5, self.rect.top),
                    (self.rect.right - 5, self.rect.bottom)
                ])
            else:  # Nach links
                tip = (self.rect.left, self.rect.centery)
                pygame.draw.polygon(screen, (100, 50, 25), [
                    tip,
                    (self.rect.left + 5, self.rect.top),
                    (self.rect.left + 5, self.rect.bottom)
                ])


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 45  # Größer: von 30 auf 45
        self.height = 60  # Größer: von 40 auf 60
        self.velocity_x = 0
        self.velocity_y = 0
        self.speed = 5
        self.jump_strength = -15
        self.gravity = 1.2
        self.max_fall_speed = 20
        
        # Double Jump System
        self.on_ground = False
        self.jumps_available = 2  # Normaler Sprung + Double Jump
        self.max_jumps = 2
        
        # Schwert-Krieger System
        self.attacking = False
        self.attack_timer = 0
        self.attack_duration = 25  # Frames für Angriff (bei 100 FPS)
        self.facing_right = True  # Richtung in die der Krieger schaut
        
        # Bogen-System
        self.using_bow = False
        self.bow_charging = False
        self.bow_charge_time = 0
        self.max_bow_charge = 60  # Frames für vollen Bogen-Schuss
        self.arrows = []  # Liste aller aktiven Pfeile
        self.arrow_inventory = 5  # Anzahl verfügbarer Pfeile
        
        # Salto-System
        self.rotating = False
        self.rotation_angle = 0  # Aktuelle Rotation in Grad
        self.rotation_speed = 12  # Grad pro Frame (bei 100 FPS für gleiche Geschwindigkeit)
        self.rotation_duration = 30  # Frames für eine volle Rotation (360°)
        
        # Farben für den Krieger
        self.body_color = (100, 50, 25)  # Braune Rüstung
        self.skin_color = (255, 220, 177)  # Hautfarbe
        self.sword_color = (192, 192, 192)  # Silbernes Schwert
        self.cape_color = (150, 0, 0)  # Rotes Cape
        self.bow_color = (139, 69, 19)  # Brauner Bogen
        self.arrow_color = (160, 82, 45)  # Braune Pfeile
        
        # Sprite-Skin System
        self.sprite_skin = None  # Für Sprite-basierte Skins
        self.skin_type = 'color'  # 'color' oder 'sprite'
        
        # Hitbox für Kollisionen
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def apply_skin(self, skin: dict):
        """Wendet ein Skin-Set auf den Spieler an.

        Erwartet ein Dict mit optionalen Schlüsseln:
        - Für Farb-Skins: body_color, skin_color, sword_color, cape_color, bow_color, arrow_color
        - Für Sprite-Skins: type='sprite', sprite=pygame.Surface
        """
        if not skin:
            return
            
        skin_type = skin.get('type', 'color')
        self.skin_type = skin_type
        
        if skin_type == 'sprite':
            # Sprite-basierte Skin
            self.sprite_skin = skin.get('sprite')
        else:
            # Farb-basierte Skin (ursprüngliche Funktionalität)
            self.sprite_skin = None
            self.body_color = skin.get('body_color', self.body_color)
            self.skin_color = skin.get('skin_color', self.skin_color)
            self.sword_color = skin.get('sword_color', self.sword_color)
            self.cape_color = skin.get('cape_color', self.cape_color)
            self.bow_color = skin.get('bow_color', self.bow_color)
            self.arrow_color = skin.get('arrow_color', self.arrow_color)
    def handle_input(self):
        """Behandelt Spielereingaben"""
        keys = pygame.key.get_pressed()
        
        # Horizontale Bewegung
        self.velocity_x = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocity_x = -self.speed
            self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocity_x = self.speed
            self.facing_right = True
    
    def attack(self):
        """Führt einen Schwert-Angriff aus"""
        if not self.attacking and not self.bow_charging:
            self.attacking = True
            self.attack_timer = self.attack_duration
    
    def start_bow_charge(self):
        """Beginnt das Laden des Bogens"""
        if not self.attacking and not self.bow_charging and self.arrow_inventory > 0:
            self.bow_charging = True
            self.bow_charge_time = 0
    
    def release_bow(self):
        """Schießt einen Pfeil ab (alte Methode - horizontal)"""
        if self.bow_charging:
            self.bow_charging = False
            
            # Nur schießen wenn Pfeile verfügbar sind
            if self.arrow_inventory > 0:
                # Pfeil aus Inventar entfernen
                self.arrow_inventory -= 1
                
                # Pfeil-Geschwindigkeit basierend auf Ladezeit
                charge_ratio = min(self.bow_charge_time / self.max_bow_charge, 1.0)
                arrow_speed = 8 + (charge_ratio * 12)  # 8-20 Geschwindigkeit
                
                # Pfeil-Position
                arrow_x = self.x + (self.width if self.facing_right else 0)
                arrow_y = self.y + self.height // 2
                
                # Pfeil-Richtung
                direction_x = 1 if self.facing_right else -1
                direction_y = 0  # Horizontal schießen
                
                # Pfeil erstellen
                arrow = Arrow(arrow_x, arrow_y, direction_x, direction_y, arrow_speed)
                self.arrows.append(arrow)
            
            self.bow_charge_time = 0
    
    def release_bow_with_aim(self, mouse_pos):
        """Schießt einen Pfeil in Richtung der Mausposition"""
        if self.bow_charging:
            self.bow_charging = False
            
            # Nur schießen wenn Pfeile verfügbar sind
            if self.arrow_inventory > 0:
                # Pfeil aus Inventar entfernen
                self.arrow_inventory -= 1
                
                # Pfeil-Geschwindigkeit basierend auf Ladezeit
                charge_ratio = min(self.bow_charge_time / self.max_bow_charge, 1.0)
                arrow_speed = 8 + (charge_ratio * 12)  # 8-20 Geschwindigkeit
                
                # Pfeil-Position (Mitte des Spielers)
                arrow_x = self.x + self.width // 2
                arrow_y = self.y + self.height // 2
                
                # Richtung zur Maus berechnen
                import math
                dx = mouse_pos[0] - arrow_x
                dy = mouse_pos[1] - arrow_y
                distance = math.sqrt(dx**2 + dy**2)
                
                if distance > 0:  # Vermeiden von Division durch Null
                    # Richtungsvektor normalisieren
                    direction_x = dx / distance
                    direction_y = dy / distance
                else:
                    # Fallback: horizontal in Blickrichtung schießen
                    direction_x = 1 if self.facing_right else -1
                    direction_y = 0
                
                # Pfeil erstellen
                arrow = Arrow(arrow_x, arrow_y, direction_x, direction_y, arrow_speed)
                self.arrows.append(arrow)
            
            self.bow_charge_time = 0
    
    def collect_arrow(self, arrow):
        """Sammelt einen Pfeil auf"""
        if arrow.stuck and arrow.active:
            arrow.active = False  # Pfeil aus der Welt entfernen
            self.arrow_inventory += 1  # Pfeil zum Inventar hinzufügen
            return True
        return False
    
    def jump(self):
        """Führt einen Sprung oder Double Jump aus"""
        if self.jumps_available > 0:
            self.velocity_y = self.jump_strength
            self.jumps_available -= 1
            
            # Salto bei Double Jump (in der Luft)
            if not self.on_ground and not self.rotating:
                self.start_somersault()
            
            self.on_ground = False
    
    def start_somersault(self):
        """Startet eine Salto-Animation"""
        self.rotating = True
        self.rotation_angle = 0
    
    def apply_physics(self):
        """Wendet Physik (Schwerkraft) an"""
        # Schwerkraft anwenden - immer aktiv, auch auf dem Boden für realistischere Physik
        self.velocity_y += self.gravity
        
        # Maximale Fallgeschwindigkeit begrenzen
        if self.velocity_y > self.max_fall_speed:
            self.velocity_y = self.max_fall_speed
        
        # Wenn der Spieler nicht mehr auf dem Boden ist, Sprünge nicht zurücksetzen
        if self.velocity_y > 0:  # Fallend
            self.on_ground = False
    
    def update(self):
        """Aktualisiert den Spieler"""
        self.handle_input()
        self.apply_physics()
        
        # Angriffs-Timer aktualisieren
        if self.attacking:
            self.attack_timer -= 1
            if self.attack_timer <= 0:
                self.attacking = False
        
        # Bogen-Lade-Timer aktualisieren
        if self.bow_charging:
            # Bogen-Laden abbrechen wenn keine Pfeile vorhanden
            if self.arrow_inventory <= 0:
                self.bow_charging = False
                self.bow_charge_time = 0
            else:
                self.bow_charge_time += 1
                if self.bow_charge_time > self.max_bow_charge:
                    self.bow_charge_time = self.max_bow_charge
        
        # Pfeile aktualisieren
        for arrow in self.arrows[:]:  # Kopie für sicheres Entfernen
            arrow.update()
            if not arrow.active:
                self.arrows.remove(arrow)
        
        # Salto-Animation aktualisieren
        if self.rotating:
            self.rotation_angle += self.rotation_speed
            if self.rotation_angle >= 360:
                self.rotating = False
                self.rotation_angle = 0
        
        # Position aktualisieren
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Bildschirmgrenzen prüfen (horizontal)
        if self.x < 0:
            self.x = 0
        elif self.x + self.width > 800:  # WINDOW_WIDTH
            self.x = 800 - self.width
        
        # Bildschirmgrenzen prüfen (vertikal - obere Grenze)
        if self.y < 0:
            self.y = 0
            self.velocity_y = 0
        
        # Hitbox aktualisieren
        self.rect.x = self.x
        self.rect.y = self.y
    
    def land_on_platform(self, platform_top):
        """Lässt den Spieler auf einer Plattform landen"""
        # Nur landen wenn der Spieler von oben kommt
        if self.velocity_y > 0:  # Fallend
            self.y = platform_top - self.height
            self.velocity_y = 0
            self.on_ground = True
            self.jumps_available = self.max_jumps  # Sprünge zurücksetzen
            
            # Salto stoppen bei Landung
            self.rotating = False
            self.rotation_angle = 0
            
            self.rect.y = self.y
    
    def collides_with(self, other):
        """Prüft Kollision mit einem anderen Objekt"""
        return self.rect.colliderect(other.rect)
    
    def get_sword_rect(self):
        """Gibt die Hitbox des Schwerts zurück (nur während Angriff)"""
        if self.attacking:
            sword_width = 50   # Größer: von 35 auf 50
            sword_height = 15  # Größer: von 10 auf 15
            if self.facing_right:
                sword_x = self.x + self.width
                sword_y = self.y + self.height // 2 - sword_height // 2
            else:
                sword_x = self.x - sword_width
                sword_y = self.y + self.height // 2 - sword_height // 2
            return pygame.Rect(sword_x, sword_y, sword_width, sword_height)
        return None
    
    def get_arrows(self):
        """Gibt alle aktiven Pfeile zurück"""
        return [arrow for arrow in self.arrows if arrow.active]
    
    def rotate_point(self, point, center, angle):
        """Rotiert einen Punkt um ein Zentrum"""
        if angle == 0:
            return point
        
        cos_a = math.cos(math.radians(angle))
        sin_a = math.sin(math.radians(angle))
        
        # Punkt zum Ursprung verschieben
        x = point[0] - center[0]
        y = point[1] - center[1]
        
        # Rotation anwenden
        new_x = x * cos_a - y * sin_a
        new_y = x * sin_a + y * cos_a
        
        # Zurück verschieben
        return (new_x + center[0], new_y + center[1])
    
    def draw(self, screen):
        """Zeichnet den Schwert-Krieger"""
        
        # Wenn Sprite-Skin vorhanden, verwende diese
        if self.skin_type == 'sprite' and self.sprite_skin:
            self.draw_sprite(screen)
        else:
            # Normale Zeichnung mit Farben
            self.draw_colored(screen)
    
    def draw_sprite(self, screen):
        """Zeichnet den Spieler mit Sprite-Skin"""
        # Zentrum für Rotation
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        center = (center_x, center_y)
        
        if self.rotating:
            # Während Salto rotiere das Sprite
            rotated_sprite = pygame.transform.rotate(self.sprite_skin, self.rotation_angle)
            rotated_rect = rotated_sprite.get_rect(center=center)
            screen.blit(rotated_sprite, rotated_rect)
        else:
            # Normale Darstellung
            sprite_to_draw = self.sprite_skin
            
            # Spiegle das Sprite horizontal wenn nach links schauend
            if not self.facing_right:
                sprite_to_draw = pygame.transform.flip(self.sprite_skin, True, False)
            
            screen.blit(sprite_to_draw, (self.x, self.y))
        
        # Zeichne trotzdem Waffen und UI-Elemente
        if self.bow_charging and self.arrow_inventory > 0:
            self.draw_bow(screen)
        elif self.attacking:
            self.draw_sword(screen)
        
        # Alle Pfeile zeichnen
        for arrow in self.arrows:
            arrow.draw(screen)
        
        # Jump-Indikator
        for i in range(self.jumps_available):
            indicator_x = self.x + i * 8 + 5
            indicator_y = self.y - 15
            pygame.draw.circle(screen, (255, 255, 0), (indicator_x, indicator_y), 3)
        
        # Pfeil-Inventar anzeigen
        for i in range(self.arrow_inventory):
            arrow_x = self.x + i * 6 + 5
            arrow_y = self.y - 25
            pygame.draw.line(screen, self.arrow_color, 
                           (arrow_x, arrow_y), (arrow_x + 8, arrow_y), 2)
            pygame.draw.polygon(screen, (100, 50, 25), [
                (arrow_x + 8, arrow_y),
                (arrow_x + 6, arrow_y - 1),
                (arrow_x + 6, arrow_y + 1)
            ])
    
    def draw_colored(self, screen):
        """Zeichnet den Krieger mit Farben (ursprüngliche Methode)"""
        
        # Zentrum für Rotation
        center_x = self.x + self.width // 2
        center_y = self.y + self.height // 2
        center = (center_x, center_y)
        
        # Wenn rotierend, alle Punkte um das Zentrum drehen
        if self.rotating:
            self.draw_rotated(screen, center)
        else:
            self.draw_normal(screen)
    
    def draw_normal(self, screen):
        """Zeichnet den Krieger normal (ohne Rotation)"""
        
        # Cape (hinter dem Körper)
        cape_points = [
            (self.x + self.width//2, self.y + 5),  # Nacken
            (self.x - 8 if not self.facing_right else self.x + self.width + 8, self.y + 8),  # Seite
            (self.x - 5 if not self.facing_right else self.x + self.width + 5, self.y + self.height - 5),  # Unten
            (self.x + self.width//2, self.y + self.height - 10),  # Mitte unten
        ]
        pygame.draw.polygon(screen, self.cape_color, cape_points)
        
        # Körper (Rüstung)
        pygame.draw.rect(screen, self.body_color, (self.x, self.y + 8, self.width, self.height - 8))
        pygame.draw.rect(screen, (80, 40, 20), (self.x, self.y + 8, self.width, self.height - 8), 2)
        
        # Brust-Platte Details
        chest_x = self.x + 5
        chest_y = self.y + 12
        chest_w = self.width - 10
        chest_h = 15
        pygame.draw.rect(screen, (120, 60, 30), (chest_x, chest_y, chest_w, chest_h))
        pygame.draw.rect(screen, (80, 40, 20), (chest_x, chest_y, chest_w, chest_h), 1)
        
        # Kopf
        head_size = 16
        head_x = self.x + (self.width - head_size) // 2
        head_y = self.y - 2
        pygame.draw.circle(screen, self.skin_color, (head_x + head_size//2, head_y + head_size//2), head_size//2)
        
        # Helm
        helm_color = (60, 30, 15)
        pygame.draw.arc(screen, helm_color, (head_x, head_y, head_size, head_size), 0, 3.14159, 4)
        
        # Augen
        eye_y = head_y + 5
        if self.facing_right:
            eye_x = head_x + 6
        else:
            eye_x = head_x + 4
        pygame.draw.circle(screen, (0, 0, 0), (eye_x, eye_y), 2)
        
        # Beine
        leg_width = 6
        leg_height = 12
        left_leg_x = self.x + 6
        right_leg_x = self.x + self.width - 6 - leg_width
        leg_y = self.y + self.height - leg_height
        
        pygame.draw.rect(screen, (80, 40, 20), (left_leg_x, leg_y, leg_width, leg_height))
        pygame.draw.rect(screen, (80, 40, 20), (right_leg_x, leg_y, leg_width, leg_height))
        
        # Arme
        arm_width = 5
        arm_height = 15
        if self.facing_right:
            arm_x = self.x + self.width - arm_width
        else:
            arm_x = self.x
        arm_y = self.y + 12
        
        pygame.draw.rect(screen, self.skin_color, (arm_x, arm_y, arm_width, arm_height))
        
        # Waffen zeichnen
        if self.bow_charging and self.arrow_inventory > 0:
            self.draw_bow(screen)
        else:
            self.draw_sword(screen)
        
        # Alle Pfeile zeichnen
        for arrow in self.arrows:
            arrow.draw(screen)
        
        # Jump-Indikator (zeigt verfügbare Sprünge an)
        for i in range(self.jumps_available):
            indicator_x = self.x + i * 8 + 5
            indicator_y = self.y - 15
            pygame.draw.circle(screen, (255, 255, 0), (indicator_x, indicator_y), 3)
        
        # Pfeil-Inventar anzeigen
        for i in range(self.arrow_inventory):
            arrow_x = self.x + i * 6 + 5
            arrow_y = self.y - 25
            # Kleine Pfeil-Symbole
            pygame.draw.line(screen, self.arrow_color, 
                           (arrow_x, arrow_y), (arrow_x + 8, arrow_y), 2)
            # Pfeil-Spitze
            pygame.draw.polygon(screen, (100, 50, 25), [
                (arrow_x + 8, arrow_y),
                (arrow_x + 6, arrow_y - 1),
                (arrow_x + 6, arrow_y + 1)
            ])
    
    def draw_rotated(self, screen, center):
        """Zeichnet den Krieger rotiert (Salto)"""
        # Vereinfachte Darstellung während Salto
        radius = max(self.width, self.height) // 2
        
        # Rotierender Körper (Kreis)
        pygame.draw.circle(screen, self.body_color, (int(center[0]), int(center[1])), radius)
        pygame.draw.circle(screen, (80, 40, 20), (int(center[0]), int(center[1])), radius, 2)
        
        # Rotierendes Schwert (größer für größeren Spieler)
        sword_length = 35  # Größer: von 25 auf 35
        sword_angle = self.rotation_angle + (45 if self.facing_right else -45)
        
        sword_end_x = center[0] + math.cos(math.radians(sword_angle)) * sword_length
        sword_end_y = center[1] + math.sin(math.radians(sword_angle)) * sword_length
        
        pygame.draw.line(screen, self.sword_color, center, (sword_end_x, sword_end_y), 5)  # Dickere Linie
        
        # Rotations-Bewegungslinien für Effekt
        for i in range(3):
            trail_angle = self.rotation_angle - (i * 30)
            trail_length = radius + 5 + i * 3
            trail_x = center[0] + math.cos(math.radians(trail_angle)) * trail_length
            trail_y = center[1] + math.sin(math.radians(trail_angle)) * trail_length
            alpha = 255 - (i * 80)
            trail_color = (*self.cape_color, alpha) if len(self.cape_color) == 3 else self.cape_color
            pygame.draw.circle(screen, trail_color[:3], (int(trail_x), int(trail_y)), 2)
        
        # Jump-Indikator
        for i in range(self.jumps_available):
            indicator_x = center[0] + i * 8 - 8
            indicator_y = center[1] - radius - 20
            pygame.draw.circle(screen, (255, 255, 0), (int(indicator_x), int(indicator_y)), 3)
    
    def draw_sword(self, screen):
        """Zeichnet das Schwert"""
        if not self.attacking:  # Schwert nur beim Angriff zeigen
            return
            
        sword_length = 40  # Größer: von 30 auf 40
        sword_width = 5   # Dicker: von 4 auf 5
        
        if self.facing_right:
            # Schwert nach rechts
            sword_x = self.x + self.width
            sword_y = self.y + self.height // 2
            
            # Angriffs-Position (horizontal nach vorne)
            sword_end_x = sword_x + sword_length
            sword_end_y = sword_y
        else:
            # Schwert nach links
            sword_x = self.x
            sword_y = self.y + self.height // 2
            
            # Angriffs-Position (horizontal nach vorne)
            sword_end_x = sword_x - sword_length
            sword_end_y = sword_y
        
        # Schwert-Klinge
        pygame.draw.line(screen, self.sword_color, (sword_x, sword_y), (sword_end_x, sword_end_y), sword_width)
        
        # Schwert-Griff
        grip_length = 8
        if self.facing_right:
            grip_end_x = sword_x - grip_length
        else:
            grip_end_x = sword_x + grip_length
        
        pygame.draw.line(screen, (139, 69, 19), (sword_x, sword_y), (grip_end_x, sword_y), sword_width)
        
        # Schwert-Parierstange
        guard_length = 10
        guard_y1 = sword_y - guard_length // 2
        guard_y2 = sword_y + guard_length // 2
        pygame.draw.line(screen, self.sword_color, (sword_x, guard_y1), (sword_x, guard_y2), 3)
        
        # Schwert-Glanz-Effekt (bei Angriff)
        if self.attacking and self.attack_timer > self.attack_duration // 2:
            glint_x = sword_x + (sword_end_x - sword_x) * 0.7
            glint_y = sword_y + (sword_end_y - sword_y) * 0.7
            pygame.draw.circle(screen, (255, 255, 255), (int(glint_x), int(glint_y)), 3)
    
    def draw_bow(self, screen):
        """Zeichnet den Bogen"""
        bow_length = 35
        bow_thickness = 3
        
        if self.facing_right:
            bow_x = self.x + self.width + 5
            bow_y = self.y + self.height // 2
        else:
            bow_x = self.x - 5
            bow_y = self.y + self.height // 2
        
        # Bogen-Körper (gebogen)
        bow_points = [
            (bow_x, bow_y - bow_length // 2),
            (bow_x + (10 if self.facing_right else -10), bow_y - bow_length // 4),
            (bow_x + (15 if self.facing_right else -15), bow_y),
            (bow_x + (10 if self.facing_right else -10), bow_y + bow_length // 4),
            (bow_x, bow_y + bow_length // 2)
        ]
        
        # Bogen zeichnen
        if len(bow_points) > 1:
            for i in range(len(bow_points) - 1):
                pygame.draw.line(screen, self.bow_color, bow_points[i], bow_points[i + 1], bow_thickness)
        
        # Sehne
        string_color = (200, 200, 200)
        pygame.draw.line(screen, string_color, bow_points[0], bow_points[-1], 1)
        
        # Pfeil auf der Sehne (während Laden)
        if self.bow_charging:
            arrow_x = bow_x + (8 if self.facing_right else -8)
            arrow_y = bow_y
            arrow_length = 15
            
            # Pfeil-Schaft
            if self.facing_right:
                pygame.draw.line(screen, self.arrow_color, 
                               (arrow_x, arrow_y), (arrow_x + arrow_length, arrow_y), 2)
                # Pfeil-Spitze
                pygame.draw.polygon(screen, (100, 50, 25), [
                    (arrow_x + arrow_length, arrow_y),
                    (arrow_x + arrow_length - 5, arrow_y - 2),
                    (arrow_x + arrow_length - 5, arrow_y + 2)
                ])
            else:
                pygame.draw.line(screen, self.arrow_color, 
                               (arrow_x, arrow_y), (arrow_x - arrow_length, arrow_y), 2)
                # Pfeil-Spitze
                pygame.draw.polygon(screen, (100, 50, 25), [
                    (arrow_x - arrow_length, arrow_y),
                    (arrow_x - arrow_length + 5, arrow_y - 2),
                    (arrow_x - arrow_length + 5, arrow_y + 2)
                ])
            
            # Ladebalken
            charge_ratio = self.bow_charge_time / self.max_bow_charge
            bar_width = 30
            bar_height = 4
            bar_x = self.x + self.width // 2 - bar_width // 2
            bar_y = self.y - 15
            
            # Hintergrund
            pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))
            # Ladung
            charge_width = int(bar_width * charge_ratio)
            charge_color = (255, int(255 * (1 - charge_ratio)), 0)  # Rot zu Gelb
            pygame.draw.rect(screen, charge_color, (bar_x, bar_y, charge_width, bar_height))