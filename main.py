"""
Spearfishing Simulator - Track 0 Capstone Project
ENSTAS DFI-MI2 - Physics/Computer Vision Module
Academic Year 2025-2026

Author: Student Implementation
Physics: Inverse Plane Diopter Function (Refraction)
"""

import pygame
import math
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# Physics Constants
N_AIR = 1.0        # Refractive index of air
N_WATER = 1.33     # Refractive index of water
WATER_LEVEL = 200  # Y-coordinate where water starts

# Colors
SKY_BLUE = (135, 206, 235)
WATER_BLUE = (0, 105, 148)
WATER_SURFACE = (64, 164, 223)
DARK_WATER = (0, 50, 100)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)

# Fonts
TITLE_FONT = pygame.font.Font(None, 48)
FONT = pygame.font.Font(None, 32)
SMALL_FONT = pygame.font.Font(None, 24)


class Fish:
    """Represents a fish in the underwater environment"""
    
    def __init__(self, x, y, speed):
        self.real_x = x
        self.real_y = y
        self.speed = speed
        self.direction = random.choice([-1, 1])
        self.size = random.randint(30, 50)
        self.color = random.choice([
            (255, 140, 0),   # Orange
            (255, 215, 0),   # Gold
            (255, 69, 0),    # Red-Orange
            (255, 20, 147),  # Deep Pink
        ])
        self.alive = True
        
    def update(self):
        """Update fish position"""
        if self.alive:
            self.real_x += self.speed * self.direction
            
            # Bounce off walls
            if self.real_x < 50 or self.real_x > SCREEN_WIDTH - 50:
                self.direction *= -1
                
    def draw(self, screen):
        """Draw the fish"""
        if self.alive:
            # Draw fish body (ellipse)
            pygame.draw.ellipse(screen, self.color, 
                              (self.real_x - self.size, self.real_y - self.size//2, 
                               self.size * 2, self.size))
            
            # Draw tail
            tail_points = [
                (self.real_x - self.size, self.real_y),
                (self.real_x - self.size - 15, self.real_y - 10),
                (self.real_x - self.size - 15, self.real_y + 10)
            ]
            pygame.draw.polygon(screen, self.color, tail_points)
            
            # Draw eye
            eye_x = self.real_x + self.size//2 if self.direction > 0 else self.real_x - self.size//2
            pygame.draw.circle(screen, BLACK, (int(eye_x), int(self.real_y - self.size//4)), 5)
            pygame.draw.circle(screen, WHITE, (int(eye_x + 2), int(self.real_y - self.size//4 - 2)), 2)


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Spearfishing Simulator - Physics Refraction Demo")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Game state
        self.score = 0
        self.misses = 0
        self.fishes = []
        self.spawn_fish()
        
        # Ray visualization
        self.show_ray = False
        self.click_pos = None
        self.real_pos = None
        self.ray_timer = 0
        self.hit_result = None
        
    def spawn_fish(self):
        """Spawn fish at random positions underwater"""
        for _ in range(5):
            x = random.randint(100, SCREEN_WIDTH - 100)
            y = random.randint(WATER_LEVEL + 100, SCREEN_HEIGHT - 100)
            speed = random.uniform(0.5, 2.0)
            self.fishes.append(Fish(x, y, speed))
    
    def calculate_real_position(self, click_x, click_y):
        """
        Calculate real fish position using inverse plane diopter function
        Physics: y_real = y_click * (n_water / n_air)
        
        This corrects for refraction at the water-air boundary
        """
        # Only apply refraction if clicking below water
        if click_y > WATER_LEVEL:
            # Distance from water surface
            h_apparent = click_y - WATER_LEVEL
            
            # Apply inverse plane diopter function
            h_real = h_apparent * (N_WATER / N_AIR)
            
            # Real position
            real_y = WATER_LEVEL + h_real
            
            # X position doesn't change (assuming perpendicular view)
            real_x = click_x
            
            return real_x, real_y
        
        return click_x, click_y
    
    def draw_refraction_ray(self, screen):
        """Draw the broken line of sight ray showing refraction"""
        if self.show_ray and self.click_pos and self.real_pos:
            click_x, click_y = self.click_pos
            real_x, real_y = self.real_pos
            
            # Player position (above water, center)
            player_x = SCREEN_WIDTH // 2
            player_y = 50
            
            # Draw ray from player to water surface
            surface_x = click_x
            surface_y = WATER_LEVEL
            
            # Ray in air (straight line to water surface)
            pygame.draw.line(screen, YELLOW, (player_x, player_y), 
                           (surface_x, surface_y), 3)
            
            # Ray in water (bent line to real position)
            pygame.draw.line(screen, ORANGE, (surface_x, surface_y), 
                           (int(real_x), int(real_y)), 3)
            
            # Draw apparent position (where player clicked)
            pygame.draw.circle(screen, RED, (int(click_x), int(click_y)), 8, 2)
            label = SMALL_FONT.render("Apparent Position", True, RED)
            screen.blit(label, (click_x + 15, click_y - 10))
            
            # Draw real position
            pygame.draw.circle(screen, GREEN, (int(real_x), int(real_y)), 8, 2)
            label = SMALL_FONT.render("Real Position", True, GREEN)
            screen.blit(label, (real_x + 15, real_y - 10))
            
            # Draw player
            pygame.draw.circle(screen, WHITE, (player_x, player_y), 10)
            pygame.draw.polygon(screen, WHITE, [
                (player_x, player_y - 15),
                (player_x - 8, player_y),
                (player_x + 8, player_y)
            ])
    
    def check_hit(self, real_x, real_y):
        """Check if spear hit a fish at real position"""
        for fish in self.fishes:
            if fish.alive:
                distance = math.sqrt((fish.real_x - real_x)**2 + (fish.real_y - real_y)**2)
                if distance < fish.size:
                    fish.alive = False
                    self.score += 10
                    return True
        return False
    
    def handle_click(self, pos):
        """Handle mouse click - calculate refraction and check hit"""
        click_x, click_y = pos
        
        # Only process clicks in water
        if click_y > WATER_LEVEL:
            # Calculate real position using physics
            real_x, real_y = self.calculate_real_position(click_x, click_y)
            
            # Store for visualization
            self.click_pos = (click_x, click_y)
            self.real_pos = (real_x, real_y)
            self.show_ray = True
            self.ray_timer = 180  # Show ray for 3 seconds
            
            # Check if hit a fish
            hit = self.check_hit(real_x, real_y)
            if hit:
                self.hit_result = "HIT!"
            else:
                self.hit_result = "MISS!"
                self.misses += 1
    
    def draw_background(self, screen):
        """Draw sky and water with gradient"""
        # Sky
        screen.fill(SKY_BLUE)
        
        # Water with gradient effect
        for y in range(WATER_LEVEL, SCREEN_HEIGHT, 5):
            alpha = (y - WATER_LEVEL) / (SCREEN_HEIGHT - WATER_LEVEL)
            color = (
                int(WATER_BLUE[0] * (1 - alpha) + DARK_WATER[0] * alpha),
                int(WATER_BLUE[1] * (1 - alpha) + DARK_WATER[1] * alpha),
                int(WATER_BLUE[2] * (1 - alpha) + DARK_WATER[2] * alpha)
            )
            pygame.draw.rect(screen, color, (0, y, SCREEN_WIDTH, 5))
        
        # Water surface line
        pygame.draw.line(screen, WATER_SURFACE, (0, WATER_LEVEL), 
                        (SCREEN_WIDTH, WATER_LEVEL), 4)
        
        # Add some waves
        for x in range(0, SCREEN_WIDTH, 40):
            wave_y = WATER_LEVEL + math.sin(x * 0.05 + pygame.time.get_ticks() * 0.003) * 3
            pygame.draw.circle(screen, LIGHT_BLUE, (x, int(wave_y)), 8)
    
    def draw_ui(self, screen):
        """Draw user interface elements"""
        # Title
        title = TITLE_FONT.render("Spearfishing Simulator", True, WHITE)
        screen.blit(title, (SCREEN_WIDTH//2 - title.get_width()//2, 10))
        
        # Score
        score_text = FONT.render(f"Score: {self.score}", True, WHITE)
        screen.blit(score_text, (20, 20))
        
        # Misses
        miss_text = FONT.render(f"Misses: {self.misses}", True, WHITE)
        screen.blit(miss_text, (20, 60))
        
        # Instructions
        inst_bg = pygame.Surface((400, 160))
        inst_bg.set_alpha(200)
        inst_bg.fill(BLACK)
        screen.blit(inst_bg, (SCREEN_WIDTH - 420, 20))
        
        instructions = [
            "Instructions:",
            "• Click on fish underwater",
            "• Game calculates real position",
            "• Uses refraction physics:",
            f"  y_real = y_click × ({N_WATER}/{N_AIR})",
            "• Aim for real position!"
        ]
        
        for i, line in enumerate(instructions):
            text = SMALL_FONT.render(line, True, YELLOW if i == 0 else WHITE)
            screen.blit(text, (SCREEN_WIDTH - 410, 30 + i * 25))
        
        # Hit/Miss feedback
        if self.hit_result and self.ray_timer > 0:
            color = GREEN if self.hit_result == "HIT!" else RED
            result_text = TITLE_FONT.render(self.hit_result, True, color)
            screen.blit(result_text, (SCREEN_WIDTH//2 - result_text.get_width()//2, 
                                     SCREEN_HEIGHT//2 - 100))
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Event handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.running = False
                    elif event.key == pygame.K_r:
                        # Reset game
                        self.score = 0
                        self.misses = 0
                        self.fishes = []
                        self.spawn_fish()
            
            # Update
            for fish in self.fishes:
                fish.update()
            
            # Respawn fish if all caught
            alive_count = sum(1 for fish in self.fishes if fish.alive)
            if alive_count == 0:
                self.fishes = []
                self.spawn_fish()
            
            # Update ray timer
            if self.ray_timer > 0:
                self.ray_timer -= 1
                if self.ray_timer == 0:
                    self.show_ray = False
                    self.hit_result = None
            
            # Draw
            self.draw_background(self.screen)
            
            # Draw fish
            for fish in self.fishes:
                fish.draw(self.screen)
            
            # Draw refraction ray
            self.draw_refraction_ray(self.screen)
            
            # Draw UI
            self.draw_ui(self.screen)
            
            # Update display
            pygame.display.flip()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()