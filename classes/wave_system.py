"""
Wave-based enemy spawning system.
Manages progressive difficulty and triggers shop between waves.
"""

import pygame
import random
from .constants import WIDTH, HEIGHT


class WaveConfig:
    """Configuration for each wave's enemy spawns."""
    
    # Wave definitions: (enemy_type, count, spawn_delay_frames)
    # enemy_type: 1 = Enemy1, 2 = Enemy2, 3 = Meteors2
    WAVES = {
        1: [("enemy1", 10, 60), ("meteor2", 5, 90)],
        2: [("enemy1", 15, 50), ("meteor2", 8, 80)],
        3: [("enemy1", 20, 45), ("enemy2", 2, 200), ("meteor2", 10, 70)],
        4: [("enemy1", 15, 40), ("enemy2", 4, 150), ("meteor2", 12, 60)],
        5: [("enemy1", 20, 35), ("enemy2", 6, 120), ("boss1", 1, 0)],
        6: [("enemy1", 25, 35), ("enemy2", 8, 100), ("meteor2", 15, 50)],
        7: [("enemy1", 30, 30), ("enemy2", 10, 90), ("meteor2", 18, 45)],
        8: [("enemy1", 25, 30), ("enemy2", 8, 80), ("meteor", 10, 60)],
        9: [("enemy1", 30, 25), ("enemy2", 12, 70), ("meteor", 12, 50)],
        10: [("enemy1", 35, 25), ("enemy2", 10, 60), ("boss2", 1, 0)],
        11: [("enemy1", 40, 20), ("enemy2", 15, 50), ("meteor", 15, 45), ("meteor2", 20, 40)],
        12: [("enemy1", 45, 20), ("enemy2", 18, 45), ("meteor", 18, 40)],
        13: [("enemy1", 50, 18), ("enemy2", 20, 40), ("meteor", 20, 35)],
        14: [("enemy1", 55, 15), ("enemy2", 22, 35), ("meteor", 22, 30)],
        15: [("enemy1", 60, 15), ("enemy2", 15, 30), ("boss3", 1, 0)],
    }
    
    @classmethod
    def get_wave_config(cls, wave_number):
        """Get config for a wave, scaling for waves beyond defined."""
        if wave_number <= 15:
            return cls.WAVES.get(wave_number, cls.WAVES[1])
        
        # Scale difficulty for endless waves
        base_wave = ((wave_number - 1) % 15) + 1
        base_config = cls.WAVES[base_wave]
        multiplier = 1 + ((wave_number - 1) // 15) * 0.3
        
        scaled = []
        for enemy_type, count, delay in base_config:
            new_count = int(count * multiplier)
            new_delay = max(10, int(delay / multiplier))
            scaled.append((enemy_type, new_count, new_delay))
        
        return scaled


class WaveState:
    WAITING = "waiting"      # Before wave starts
    ACTIVE = "active"        # Enemies spawning/fighting
    COMPLETE = "complete"    # All enemies defeated
    SHOP = "shop"            # Shop open between waves


class WaveSystem:
    """Manages wave-based gameplay."""
    
    def __init__(self):
        self.current_wave = 0
        self.state = WaveState.WAITING
        self.spawn_queue = []
        self.spawn_timers = {}
        self.enemies_remaining = 0
        self.enemies_spawned = 0
        self.wave_score = 0
        self.wave_start_time = 0
        self.wave_complete_time = 0
        self.show_wave_banner = False
        self.banner_start_time = 0
        
    def start_new_wave(self):
        """Begin the next wave."""
        self.current_wave += 1
        self.state = WaveState.ACTIVE
        self.wave_score = 0
        self.enemies_spawned = 0
        self.wave_start_time = pygame.time.get_ticks()
        
        # Setup spawn queue from wave config
        config = WaveConfig.get_wave_config(self.current_wave)
        self.spawn_queue = []
        self.spawn_timers = {}
        self.enemies_remaining = 0
        
        for enemy_type, count, delay in config:
            self.spawn_queue.append({
                "type": enemy_type,
                "remaining": count,
                "delay": delay,
            })
            self.spawn_timers[enemy_type] = 0
            self.enemies_remaining += count
        
        self.show_wave_banner = True
        self.banner_start_time = pygame.time.get_ticks()
    
    def update(self, frame_count):
        """Update spawn timers, return list of enemies to spawn."""
        if self.state != WaveState.ACTIVE:
            return []
        
        to_spawn = []
        
        for spawn_info in self.spawn_queue:
            enemy_type = spawn_info["type"]
            if spawn_info["remaining"] <= 0:
                continue
            
            self.spawn_timers[enemy_type] = self.spawn_timers.get(enemy_type, 0) + 1
            
            if self.spawn_timers[enemy_type] >= spawn_info["delay"]:
                # Add randomness to spawn timing
                if random.random() < 0.3 or spawn_info["delay"] == 0:
                    to_spawn.append(enemy_type)
                    spawn_info["remaining"] -= 1
                    self.spawn_timers[enemy_type] = 0
                    self.enemies_spawned += 1
        
        return to_spawn
    
    def enemy_killed(self, points):
        """Called when an enemy is destroyed."""
        self.enemies_remaining -= 1
        self.wave_score += points
        
        if self.enemies_remaining <= 0 and self.all_spawned():
            self.complete_wave()
    
    def all_spawned(self):
        """Check if all enemies have been spawned."""
        for spawn_info in self.spawn_queue:
            if spawn_info["remaining"] > 0:
                return False
        return True
    
    def complete_wave(self):
        """Mark wave as complete."""
        self.state = WaveState.COMPLETE
        self.wave_complete_time = pygame.time.get_ticks()
    
    def open_shop(self):
        """Transition to shop state."""
        self.state = WaveState.SHOP
    
    def close_shop(self):
        """Close shop and prepare for next wave."""
        self.state = WaveState.WAITING
    
    def get_wave_bonus(self):
        """Calculate bonus points for completing wave."""
        base_bonus = self.current_wave * 100
        time_bonus = max(0, 500 - (pygame.time.get_ticks() - self.wave_start_time) // 100)
        return base_bonus + time_bonus
    
    def draw_wave_banner(self, screen):
        """Draw wave announcement banner."""
        if not self.show_wave_banner:
            return
        
        elapsed = pygame.time.get_ticks() - self.banner_start_time
        if elapsed > 3000:
            self.show_wave_banner = False
            return
        
        # Fade in/out effect
        alpha = 255
        if elapsed < 500:
            alpha = int((elapsed / 500) * 255)
        elif elapsed > 2500:
            alpha = int(((3000 - elapsed) / 500) * 255)
        
        font = pygame.font.SysFont('Impact', 60)
        text = font.render(f"WAVE {self.current_wave}", True, (255, 215, 0))
        text.set_alpha(alpha)
        
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
        screen.blit(text, text_rect)
        
        # Sub-text for boss waves
        if self.current_wave in [5, 10, 15] or self.current_wave % 5 == 0:
            sub_font = pygame.font.SysFont('Impact', 30)
            sub_text = sub_font.render("BOSS WAVE!", True, (255, 100, 100))
            sub_text.set_alpha(alpha)
            sub_rect = sub_text.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 50))
            screen.blit(sub_text, sub_rect)
    
    def draw_wave_complete(self, screen, bonus_points):
        """Draw wave completion message."""
        if self.state != WaveState.COMPLETE:
            return
        
        elapsed = pygame.time.get_ticks() - self.wave_complete_time
        if elapsed > 2000:
            return
        
        alpha = 255
        if elapsed > 1500:
            alpha = int(((2000 - elapsed) / 500) * 255)
        
        font = pygame.font.SysFont('Impact', 50)
        text = font.render(f"WAVE {self.current_wave} COMPLETE!", True, (100, 255, 100))
        text.set_alpha(alpha)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 3))
        screen.blit(text, text_rect)
        
        bonus_font = pygame.font.SysFont('Impact', 30)
        bonus_text = bonus_font.render(f"+{bonus_points} BONUS POINTS", True, (255, 215, 0))
        bonus_text.set_alpha(alpha)
        bonus_rect = bonus_text.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 50))
        screen.blit(bonus_text, bonus_rect)
    
    def draw_hud(self, screen):
        """Draw wave information on HUD."""
        font = pygame.font.SysFont('Impact', 22)
        
        # Wave number
        wave_text = font.render(f"Wave: {self.current_wave}", True, (255, 255, 255))
        screen.blit(wave_text, (WIDTH - 150, 60))
        
        # Enemies remaining
        enemies_text = font.render(f"Enemies: {self.enemies_remaining}", True, (255, 200, 200))
        screen.blit(enemies_text, (WIDTH - 150, 85))
    
    def should_open_shop(self):
        """Check if shop should open (wave complete + delay passed)."""
        if self.state != WaveState.COMPLETE:
            return False
        return pygame.time.get_ticks() - self.wave_complete_time > 2500
    
    def get_state(self):
        return self.state
    
    def is_active(self):
        return self.state == WaveState.ACTIVE
    
    def reset(self):
        """Reset wave system for new game."""
        self.current_wave = 0
        self.state = WaveState.WAITING
        self.spawn_queue = []
        self.spawn_timers = {}
        self.enemies_remaining = 0
        self.enemies_spawned = 0
        self.wave_score = 0
        self.show_wave_banner = False
