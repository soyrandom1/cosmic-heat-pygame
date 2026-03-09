from typing import List, Tuple
import pygame
from .constants import WIDTH, HEIGHT, BLACK, WHITE, RED
from .weapons import WeaponType, WeaponSystem


class UpgradeOption:
    def __init__(
        self,
        name: str,
        description: str,
        cost: int,
        weapon_type: str,
        is_unlock: bool = False,
    ):
        self.name = name
        self.description = description
        self.cost = cost
        self.weapon_type = weapon_type
        self.is_unlock = is_unlock


class UpgradeShop:
    UNLOCK_COSTS = {
        WeaponType.SPREAD: 500,
        WeaponType.LASER: 800,
        WeaponType.HOMING: 1000,
    }

    UPGRADE_BASE_COSTS = {
        WeaponType.BASIC: 200,
        WeaponType.SPREAD: 300,
        WeaponType.LASER: 400,
        WeaponType.HOMING: 500,
    }

    WEAPON_NAMES = {
        WeaponType.BASIC: "Basic Blaster",
        WeaponType.SPREAD: "Spread Shot",
        WeaponType.LASER: "Laser Beam",
        WeaponType.HOMING: "Homing Missiles",
    }

    WEAPON_DESCRIPTIONS = {
        WeaponType.BASIC: "Standard weapon. Balanced damage and fire rate.",
        WeaponType.SPREAD: "Fires multiple projectiles in a spread pattern.",
        WeaponType.LASER: "High damage, fast beam. Pierces through enemies.",
        WeaponType.HOMING: "Missiles that track enemies. Never miss!",
    }

    def __init__(self, weapon_system: WeaponSystem):
        self.weapon_system = weapon_system
        self.selected_index = 0
        self.options: List[UpgradeOption] = []
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self.is_active = False
        self._init_fonts()

    def _init_fonts(self):
        pygame.font.init()
        self.font_large = pygame.font.SysFont("Impact", 48)
        self.font_medium = pygame.font.SysFont("Comic Sans MS", 28)
        self.font_small = pygame.font.SysFont("Comic Sans MS", 20)

    def refresh_options(self):
        self.options = []
        weapon_types = [
            WeaponType.BASIC,
            WeaponType.SPREAD,
            WeaponType.LASER,
            WeaponType.HOMING,
        ]

        for wtype in weapon_types:
            if not self.weapon_system.is_weapon_unlocked(wtype):
                cost = self.UNLOCK_COSTS.get(wtype, 500)
                self.options.append(
                    UpgradeOption(
                        f"Unlock {self.WEAPON_NAMES[wtype]}",
                        self.WEAPON_DESCRIPTIONS[wtype],
                        cost,
                        wtype,
                        is_unlock=True,
                    )
                )
            else:
                level = self.weapon_system.get_weapon_level(wtype)
                if level < 5:
                    base_cost = self.UPGRADE_BASE_COSTS.get(wtype, 200)
                    cost = base_cost * level
                    self.options.append(
                        UpgradeOption(
                            f"Upgrade {self.WEAPON_NAMES[wtype]} (Lv.{level} -> {level + 1})",
                            f"+Damage, +Speed. Current: Lv.{level}",
                            cost,
                            wtype,
                            is_unlock=False,
                        )
                    )
                else:
                    self.options.append(
                        UpgradeOption(
                            f"{self.WEAPON_NAMES[wtype]} (MAX)",
                            "Maximum level reached!",
                            0,
                            wtype,
                            is_unlock=False,
                        )
                    )

        self.options.append(
            UpgradeOption("Continue to Next Wave", "Exit shop and continue playing", 0, "", False)
        )
        self.selected_index = min(self.selected_index, len(self.options) - 1)

    def open(self):
        self.is_active = True
        self.refresh_options()
        self.selected_index = 0

    def close(self):
        self.is_active = False

    def handle_event(self, event: pygame.event.Event, points: int) -> Tuple[bool, int]:
        if not self.is_active:
            return False, points

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % len(self.options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return self._purchase(points)
            elif event.key == pygame.K_ESCAPE:
                self.close()
                return True, points

        elif event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:
                return self._purchase(points)
            elif event.button == 1:
                self.close()
                return True, points

        elif event.type == pygame.JOYHATMOTION:
            if event.value[1] == 1:
                self.selected_index = (self.selected_index - 1) % len(self.options)
            elif event.value[1] == -1:
                self.selected_index = (self.selected_index + 1) % len(self.options)

        return False, points

    def _purchase(self, points: int) -> Tuple[bool, int]:
        if self.selected_index >= len(self.options):
            return False, points

        option = self.options[self.selected_index]

        if option.name == "Continue to Next Wave":
            self.close()
            return True, points

        if option.cost == 0:
            return False, points

        if points < option.cost:
            return False, points

        if option.is_unlock:
            if self.weapon_system.unlock_weapon(option.weapon_type):
                points -= option.cost
                self.refresh_options()
        else:
            if self.weapon_system.upgrade_weapon(option.weapon_type):
                points -= option.cost
                self.refresh_options()

        return False, points

    def draw(self, screen: pygame.Surface, points: int, wave: int):
        if not self.is_active:
            return

        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        panel_width = 700
        panel_height = 550
        panel_x = (WIDTH - panel_width) // 2
        panel_y = (HEIGHT - panel_height) // 2

        pygame.draw.rect(
            screen, (20, 20, 40), (panel_x, panel_y, panel_width, panel_height), border_radius=15
        )
        pygame.draw.rect(
            screen, (100, 100, 150), (panel_x, panel_y, panel_width, panel_height), 3, border_radius=15
        )

        title = self.font_large.render("UPGRADE SHOP", True, (255, 215, 0))
        title_rect = title.get_rect(centerx=WIDTH // 2, top=panel_y + 20)
        screen.blit(title, title_rect)

        wave_text = self.font_medium.render(f"Wave {wave} Complete!", True, (100, 255, 100))
        wave_rect = wave_text.get_rect(centerx=WIDTH // 2, top=panel_y + 70)
        screen.blit(wave_text, wave_rect)

        points_text = self.font_medium.render(f"Points: {points}", True, (255, 255, 100))
        points_rect = points_text.get_rect(centerx=WIDTH // 2, top=panel_y + 105)
        screen.blit(points_text, points_rect)

        option_start_y = panel_y + 150
        option_height = 60

        for i, option in enumerate(self.options):
            option_y = option_start_y + i * option_height
            option_rect = pygame.Rect(
                panel_x + 30, option_y, panel_width - 60, option_height - 5
            )

            if i == self.selected_index:
                pygame.draw.rect(screen, (60, 60, 100), option_rect, border_radius=8)
                pygame.draw.rect(screen, (255, 215, 0), option_rect, 2, border_radius=8)
            else:
                pygame.draw.rect(screen, (30, 30, 50), option_rect, border_radius=8)

            is_maxed = option.cost == 0 and option.name != "Continue to Next Wave"
            is_continue = option.name == "Continue to Next Wave"
            can_afford = points >= option.cost or is_continue

            if is_maxed:
                name_color = (150, 150, 150)
            elif not can_afford:
                name_color = (255, 100, 100)
            else:
                name_color = WHITE

            name_text = self.font_medium.render(option.name, True, name_color)
            screen.blit(name_text, (option_rect.x + 15, option_rect.y + 5))

            if option.cost > 0:
                cost_color = (100, 255, 100) if can_afford else (255, 100, 100)
                cost_text = self.font_small.render(f"{option.cost} pts", True, cost_color)
                screen.blit(
                    cost_text, (option_rect.right - 80, option_rect.y + 10)
                )

            desc_text = self.font_small.render(option.description, True, (180, 180, 180))
            screen.blit(desc_text, (option_rect.x + 15, option_rect.y + 32))

        controls_text = self.font_small.render(
            "↑↓ Navigate | ENTER/SPACE Select | ESC Exit", True, (150, 150, 150)
        )
        controls_rect = controls_text.get_rect(
            centerx=WIDTH // 2, bottom=panel_y + panel_height - 15
        )
        screen.blit(controls_text, controls_rect)

        self._draw_weapon_selector(screen, panel_x, panel_y + panel_height + 20)

    def _draw_weapon_selector(self, screen: pygame.Surface, x: int, y: int):
        selector_text = self.font_small.render(
            "Current Weapon: " + self.WEAPON_NAMES.get(self.weapon_system.current_weapon, "Unknown"),
            True,
            (200, 200, 200),
        )
        selector_rect = selector_text.get_rect(centerx=WIDTH // 2, top=y)
        screen.blit(selector_text, selector_rect)

        hint_text = self.font_small.render("Press 1-4 to switch weapons", True, (150, 150, 150))
        hint_rect = hint_text.get_rect(centerx=WIDTH // 2, top=y + 25)
        screen.blit(hint_text, hint_rect)
