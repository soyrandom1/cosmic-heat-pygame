import pygame


class WaveManager:
    def __init__(self):
        self.current_wave = 1
        self.enemies_per_wave_base = 5
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.wave_active = True
        self.wave_complete_time = 0
        self.show_wave_complete = False
        self.between_waves = False
        self.wave_complete_delay = 2000

    @property
    def enemies_required(self) -> int:
        return self.enemies_per_wave_base + (self.current_wave - 1) * 3

    @property
    def wave_complete(self) -> bool:
        return self.enemies_killed >= self.enemies_required

    def enemy_killed(self):
        self.enemies_killed += 1
        if self.wave_complete and not self.show_wave_complete:
            self.show_wave_complete = True
            self.wave_complete_time = pygame.time.get_ticks()
            self.wave_active = False

    def enemy_spawned(self):
        self.enemies_spawned += 1

    def can_spawn_enemy(self) -> bool:
        return self.wave_active and self.enemies_spawned < self.enemies_required

    def update(self) -> bool:
        if self.show_wave_complete:
            current_time = pygame.time.get_ticks()
            if current_time - self.wave_complete_time >= self.wave_complete_delay:
                self.show_wave_complete = False
                self.between_waves = True
                return True
        return False

    def start_next_wave(self):
        self.current_wave += 1
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.wave_active = True
        self.between_waves = False
        self.show_wave_complete = False

    def reset(self):
        self.current_wave = 1
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.wave_active = True
        self.show_wave_complete = False
        self.between_waves = False

    def set_wave(self, wave: int):
        self.current_wave = max(1, wave)
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.wave_active = True
        self.show_wave_complete = False
        self.between_waves = False

    def draw_wave_info(self, screen: pygame.Surface, width: int):
        font = pygame.font.SysFont("Comic Sans MS", 24)
        wave_text = font.render(
            f"Wave {self.current_wave} | Enemies: {self.enemies_killed}/{self.enemies_required}",
            True,
            (200, 200, 255),
        )
        wave_rect = wave_text.get_rect(centerx=width // 2, top=30)
        screen.blit(wave_text, wave_rect)

        if self.show_wave_complete:
            font_large = pygame.font.SysFont("Impact", 60)
            complete_text = font_large.render(
                f"WAVE {self.current_wave} COMPLETE!", True, (255, 215, 0)
            )
            complete_rect = complete_text.get_rect(
                center=(width // 2, screen.get_height() // 2)
            )
            overlay = pygame.Surface(
                (complete_rect.width + 40, complete_rect.height + 20), pygame.SRCALPHA
            )
            overlay.fill((0, 0, 0, 180))
            screen.blit(
                overlay, (complete_rect.x - 20, complete_rect.y - 10)
            )
            screen.blit(complete_text, complete_rect)

    @property
    def spawn_rate_modifier(self) -> float:
        return 1.0 + (self.current_wave - 1) * 0.1

    @property
    def enemy_health_modifier(self) -> float:
        return 1.0 + (self.current_wave - 1) * 0.15

    @property
    def enemy_speed_modifier(self) -> float:
        return 1.0 + (self.current_wave - 1) * 0.05
