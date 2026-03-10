import pygame
import random
from .constants import WIDTH, HEIGHT


class IWaveGenerator:
    def generate_wave(self, wave_number):
        raise NotImplementedError


class ProceduralWaveGenerator(IWaveGenerator):
    BASE_CONFIGS = {
        'enemy1': {'base_count': 10, 'base_delay': 60, 'min_delay': 15},
        'enemy2': {'base_count': 0, 'base_delay': 200, 'min_delay': 40, 'start_wave': 3},
        'meteor': {'base_count': 0, 'base_delay': 60, 'min_delay': 20, 'start_wave': 8},
        'meteor2': {'base_count': 5, 'base_delay': 90, 'min_delay': 25},
        'boss1': {'base_count': 0, 'interval': 5, 'start_wave': 5},
        'boss2': {'base_count': 0, 'interval': 5, 'start_wave': 10},
        'boss3': {'base_count': 0, 'interval': 5, 'start_wave': 15},
    }
    
    def generate_wave(self, wave_number):
        config = []
        difficulty_mult = 1 + (wave_number - 1) * 0.15
        
        for enemy_type, params in self.BASE_CONFIGS.items():
            if enemy_type.startswith('boss'):
                if wave_number >= params.get('start_wave', 999):
                    if (wave_number - params['start_wave']) % params['interval'] == 0:
                        config.append((enemy_type, 1, 0))
                continue
            
            start_wave = params.get('start_wave', 1)
            if wave_number < start_wave:
                continue
            
            waves_active = wave_number - start_wave + 1
            count = int(params['base_count'] + waves_active * difficulty_mult * 1.5)
            delay = max(
                params['min_delay'],
                int(params['base_delay'] / (1 + wave_number * 0.1))
            )
            
            if count > 0:
                config.append((enemy_type, count, delay))
        
        return config


class WaveState:
    WAITING = "waiting"
    ACTIVE = "active"
    COMPLETE = "complete"
    SHOP = "shop"


class WaveSystem:
    def __init__(self, wave_generator=None):
        self._generator = wave_generator or ProceduralWaveGenerator()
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
        self.current_wave += 1
        self.state = WaveState.ACTIVE
        self.wave_score = 0
        self.enemies_spawned = 0
        self.wave_start_time = pygame.time.get_ticks()
        
        config = self._generator.generate_wave(self.current_wave)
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
        if self.state != WaveState.ACTIVE:
            return []
        
        to_spawn = []
        
        for spawn_info in self.spawn_queue:
            enemy_type = spawn_info["type"]
            if spawn_info["remaining"] <= 0:
                continue
            
            self.spawn_timers[enemy_type] = self.spawn_timers.get(enemy_type, 0) + 1
            
            if self.spawn_timers[enemy_type] >= spawn_info["delay"]:
                if random.random() < 0.3 or spawn_info["delay"] == 0:
                    to_spawn.append(enemy_type)
                    spawn_info["remaining"] -= 1
                    self.spawn_timers[enemy_type] = 0
                    self.enemies_spawned += 1
        
        return to_spawn
    
    def enemy_killed(self, points):
        self.enemies_remaining -= 1
        self.wave_score += points
        
        if self.enemies_remaining <= 0 and self.all_spawned():
            self.complete_wave()
    
    def all_spawned(self):
        for spawn_info in self.spawn_queue:
            if spawn_info["remaining"] > 0:
                return False
        return True
    
    def complete_wave(self):
        self.state = WaveState.COMPLETE
        self.wave_complete_time = pygame.time.get_ticks()
    
    def open_shop(self):
        self.state = WaveState.SHOP
    
    def close_shop(self):
        self.state = WaveState.WAITING
    
    def get_wave_bonus(self):
        base_bonus = self.current_wave * 100
        time_bonus = max(0, 500 - (pygame.time.get_ticks() - self.wave_start_time) // 100)
        return base_bonus + time_bonus
    
    def draw_wave_banner(self, screen):
        if not self.show_wave_banner:
            return
        
        elapsed = pygame.time.get_ticks() - self.banner_start_time
        if elapsed > 3000:
            self.show_wave_banner = False
            return
        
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
        
        if self.current_wave % 5 == 0:
            sub_font = pygame.font.SysFont('Impact', 30)
            sub_text = sub_font.render("BOSS WAVE!", True, (255, 100, 100))
            sub_text.set_alpha(alpha)
            sub_rect = sub_text.get_rect(center=(WIDTH // 2, HEIGHT // 3 + 50))
            screen.blit(sub_text, sub_rect)
    
    def draw_wave_complete(self, screen, bonus_points):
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
        font = pygame.font.SysFont('Impact', 22)
        
        wave_text = font.render(f"Wave: {self.current_wave}", True, (255, 255, 255))
        screen.blit(wave_text, (WIDTH - 150, 60))
        
        enemies_text = font.render(f"Enemies: {self.enemies_remaining}", True, (255, 200, 200))
        screen.blit(enemies_text, (WIDTH - 150, 85))
    
    def should_open_shop(self):
        if self.state != WaveState.COMPLETE:
            return False
        return pygame.time.get_ticks() - self.wave_complete_time > 2500
    
    def get_state(self):
        return self.state
    
    def is_active(self):
        return self.state == WaveState.ACTIVE
    
    def reset(self):
        self.current_wave = 0
        self.state = WaveState.WAITING
        self.spawn_queue = []
        self.spawn_timers = {}
        self.enemies_remaining = 0
        self.enemies_spawned = 0
        self.wave_score = 0
        self.show_wave_banner = False
    
    def get_save_data(self):
        return {
            'current_wave': self.current_wave,
            'wave_score': self.wave_score,
        }
    
    def load_save_data(self, data):
        if data:
            self.current_wave = data.get('current_wave', 0)
            self.wave_score = data.get('wave_score', 0)
