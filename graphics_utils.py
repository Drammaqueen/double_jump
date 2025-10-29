import pygame
import math
import random

class GraphicsUtils:
    """Utilities für schönere Grafiken und Effekte"""
    
    @staticmethod
    def draw_gradient_rect(surface, color1, color2, rect, vertical=True):
        """Zeichnet ein Rechteck mit Farbverlauf"""
        if vertical:
            # Vertikaler Gradient
            for y in range(rect.height):
                ratio = y / rect.height
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                color = (r, g, b)
                pygame.draw.line(surface, color, 
                               (rect.x, rect.y + y), 
                               (rect.x + rect.width, rect.y + y))
        else:
            # Horizontaler Gradient
            for x in range(rect.width):
                ratio = x / rect.width
                r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
                g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
                b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
                color = (r, g, b)
                pygame.draw.line(surface, color, 
                               (rect.x + x, rect.y), 
                               (rect.x + x, rect.y + rect.height))
    
    @staticmethod
    def draw_rounded_rect(surface, color, rect, radius):
        """Zeichnet ein abgerundetes Rechteck"""
        pygame.draw.rect(surface, color, rect)
        
        # Ecken abrunden
        if radius > 0:
            # Entferne die Ecken
            corner_rect = pygame.Rect(0, 0, radius * 2, radius * 2)
            
            # Obere linke Ecke
            corner_rect.topleft = rect.topleft
            pygame.draw.rect(surface, (0, 0, 0, 0), corner_rect[:2] + (radius, radius))
            pygame.draw.circle(surface, color, (rect.x + radius, rect.y + radius), radius)
            
            # Obere rechte Ecke
            corner_rect.topright = rect.topright
            pygame.draw.rect(surface, (0, 0, 0, 0), (corner_rect.x, corner_rect.y, radius, radius))
            pygame.draw.circle(surface, color, (rect.x + rect.width - radius, rect.y + radius), radius)
            
            # Untere linke Ecke
            corner_rect.bottomleft = rect.bottomleft
            pygame.draw.rect(surface, (0, 0, 0, 0), (corner_rect.x, corner_rect.y, radius, radius))
            pygame.draw.circle(surface, color, (rect.x + radius, rect.y + rect.height - radius), radius)
            
            # Untere rechte Ecke
            corner_rect.bottomright = rect.bottomright
            pygame.draw.rect(surface, (0, 0, 0, 0), (corner_rect.x, corner_rect.y, radius, radius))
            pygame.draw.circle(surface, color, (rect.x + rect.width - radius, rect.y + rect.height - radius), radius)
    
    @staticmethod
    def draw_shadow(surface, color, rect, offset=(5, 5), blur=3):
        """Zeichnet einen Schatten für ein Rechteck"""
        shadow_color = (max(0, color[0] - 100), max(0, color[1] - 100), max(0, color[2] - 100))
        shadow_rect = pygame.Rect(rect.x + offset[0], rect.y + offset[1], rect.width, rect.height)
        
        # Mehrere Schichten für Blur-Effekt
        for i in range(blur):
            alpha = 50 - (i * 15)
            if alpha <= 0:
                break
            shadow_surface = pygame.Surface((shadow_rect.width, shadow_rect.height), pygame.SRCALPHA)
            shadow_surface.fill((*shadow_color, alpha))
            surface.blit(shadow_surface, (shadow_rect.x - i, shadow_rect.y - i))
    
    @staticmethod
    def draw_glow_circle(surface, color, center, radius, intensity=5):
        """Zeichnet einen leuchtenden Kreis"""
        for i in range(intensity):
            alpha = max(10, 100 - i * 20)
            glow_radius = radius + i * 3
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surface, (*color, alpha), (glow_radius, glow_radius), glow_radius)
            surface.blit(glow_surface, (center[0] - glow_radius, center[1] - glow_radius))
    
    @staticmethod
    def draw_3d_button(surface, color, rect, pressed=False, border_color=None):
        """Zeichnet einen 3D-Button"""
        if border_color is None:
            border_color = (max(0, color[0] - 50), max(0, color[1] - 50), max(0, color[2] - 50))
        
        if pressed:
            # Gedrückter Button
            darker_color = (max(0, color[0] - 30), max(0, color[1] - 30), max(0, color[2] - 30))
            pygame.draw.rect(surface, darker_color, rect)
            pygame.draw.rect(surface, border_color, rect, 2)
        else:
            # Normaler Button mit Highlights
            lighter_color = (min(255, color[0] + 30), min(255, color[1] + 30), min(255, color[2] + 30))
            
            # Hauptfarbe
            pygame.draw.rect(surface, color, rect)
            
            # Highlight oben und links
            pygame.draw.line(surface, lighter_color, rect.topleft, rect.topright, 2)
            pygame.draw.line(surface, lighter_color, rect.topleft, rect.bottomleft, 2)
            
            # Schatten unten und rechts
            pygame.draw.line(surface, border_color, rect.bottomleft, rect.bottomright, 2)
            pygame.draw.line(surface, border_color, rect.topright, rect.bottomright, 2)
    
    @staticmethod
    def create_particle_effect(x, y, color, count=10):
        """Erstellt Partikel für Effekte"""
        particles = []
        for _ in range(count):
            particle = {
                'x': x + random.randint(-5, 5),
                'y': y + random.randint(-5, 5),
                'vx': random.uniform(-2, 2),
                'vy': random.uniform(-3, -1),
                'life': 60,
                'color': color,
                'size': random.randint(2, 4)
            }
            particles.append(particle)
        return particles
    
    @staticmethod
    def update_particles(particles):
        """Aktualisiert Partikel"""
        for particle in particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vy'] += 0.1  # Schwerkraft
            particle['life'] -= 1
            
            if particle['life'] <= 0:
                particles.remove(particle)
    
    @staticmethod
    def draw_particles(surface, particles):
        """Zeichnet Partikel"""
        for particle in particles:
            alpha = max(0, int(255 * (particle['life'] / 60)))
            if alpha > 0:
                particle_surface = pygame.Surface((particle['size'] * 2, particle['size'] * 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surface, (*particle['color'], alpha), 
                                 (particle['size'], particle['size']), particle['size'])
                surface.blit(particle_surface, (int(particle['x']), int(particle['y'])))