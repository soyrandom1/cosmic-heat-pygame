"""
Shop interface for purchasing weapon upgrades between waves.
"""

import pygame
from .constants import WIDTH, HEIGHT
from .weapons import WeaponType, WeaponConfig


class ShopItem:
    """Represents a purchasable item in the shop."""
    
    def __init__(self, weapon_type, name, description, base_cost, is_unlock=False):
        self.weapon_type = weapon_type
        self.name = name
        self.description = description
        self.base_cost = base_cost
        self.is_unlock = is_unlock
    
    def get_cost(self, current_level):
        """Calculate cost based on current level (upgrades cost more at higher levels)."""
        if self.is_unlock:
            return self.base_cost
        return int(self.base_cost * (1.5 ** (current_level - 1)))
    
    def get_description(self, current_level):
        if self.is_unlock:
            return self.description
        config = WeaponConfig.get_config(self.weapon_type, current_level)
        next_config = WeaponConfig.get_config(self.weapon_type, current_level + 1)
        return f"DMG: {config['damage']} -> {next_config['damage']}"


class Shop:
    """Shop interface for between-wave upgrades."""
    
    # Color scheme
    BG_COLOR = (10, 10, 30)
    PANEL_COLOR = (20, 20, 50)
    HIGHLIGHT_COLOR = (60, 60, 100)
    TEXT_COLOR = (220, 220, 220)
    GOLD_COLOR = (255, 215, 0)
    LOCKED_COLOR = (100, 100, 100)
    GREEN_COLOR = (100, 255, 100)
    RED_COLOR = (255, 100, 100)
    CYAN_COLOR = (0, 255, 255)
    ORANGE_COLOR = (255, 165, 0)
    
    WEAPON_ITEMS = {
        WeaponType.BASIC: ShopItem(
            WeaponType.BASIC,
            "Basic Blaster",
            "Standard rapid-fire weapon",
            200
        ),
        WeaponType.SPREAD: ShopItem(
            WeaponType.SPREAD,
            "Spread Shot",
            "Fires multiple bullets in a cone",
            500
        ),
        WeaponType.LASER: ShopItem(
            WeaponType.LASER,
            "Laser Beam",
            "Fast, piercing energy beam",
            600
        ),
        WeaponType.HOMING: ShopItem(
            WeaponType.HOMING,
            "Homing Missiles",
            "Lock-on projectiles that track enemies",
            800
        ),
    }
    
    UNLOCK_COSTS = {
        WeaponType.SPREAD: 1000,
        WeaponType.LASER: 1500,
        WeaponType.HOMING: 2000,
    }
    
    def __init__(self, screen, weapon_system):
        self.screen = screen
        self.weapon_system = weapon_system
        self.font_large = pygame.font.SysFont('Impact', 48)
        self.font_medium = pygame.font.SysFont('Impact', 28)
        self.font_small = pygame.font.SysFont('Impact', 20)
        self.selected_index = 0
        self.items = list(self.WEAPON_ITEMS.keys())
        self.message = ""
        self.message_timer = 0
        self.message_color = self.TEXT_COLOR
        
    def draw(self, points, wave_number):
        """Draw the shop interface."""
        self.screen.fill(self.BG_COLOR)
        
        # Title
        title = self.font_large.render("UPGRADE SHOP", True, self.GOLD_COLOR)
        title_rect = title.get_rect(centerx=WIDTH // 2, y=30)
        self.screen.blit(title, title_rect)
        
        # Wave info
        wave_text = self.font_medium.render(f"Wave {wave_number} Complete!", True, self.GREEN_COLOR)
        wave_rect = wave_text.get_rect(centerx=WIDTH // 2, y=85)
        self.screen.blit(wave_text, wave_rect)
        
        # Points display
        points_text = self.font_medium.render(f"Points: {points}", True, self.GOLD_COLOR)
        points_rect = points_text.get_rect(topright=(WIDTH - 40, 30))
        self.screen.blit(points_text, points_rect)
        
        # Draw weapon items
        start_y = 140
        item_height = 140
        item_width = 500
        start_x = (WIDTH - item_width) // 2
        
        for i, weapon_type in enumerate(self.items):
            item = self.WEAPON_ITEMS[weapon_type]
            current_level = self.weapon_system.get_weapon_level(weapon_type)
            is_unlocked = current_level > 0
            is_selected = i == self.selected_index
            is_maxed = current_level >= 5
            
            # Item background
            rect = pygame.Rect(start_x, start_y + i * item_height, item_width, item_height - 10)
            bg_color = self.HIGHLIGHT_COLOR if is_selected else self.PANEL_COLOR
            pygame.draw.rect(self.screen, bg_color, rect, border_radius=10)
            
            if is_selected:
                pygame.draw.rect(self.screen, self.GOLD_COLOR, rect, width=3, border_radius=10)
            
            # Weapon name and level
            name_color = self._get_weapon_color(weapon_type) if is_unlocked else self.LOCKED_COLOR
            name_text = self.font_medium.render(item.name, True, name_color)
            self.screen.blit(name_text, (rect.x + 20, rect.y + 15))
            
            if is_unlocked:
                level_text = self.font_small.render(f"Level {current_level}/5", True, self.TEXT_COLOR)
                self.screen.blit(level_text, (rect.right - 100, rect.y + 18))
                
                # Level bar
                bar_rect = pygame.Rect(rect.x + 20, rect.y + 50, 200, 12)
                pygame.draw.rect(self.screen, (40, 40, 60), bar_rect, border_radius=3)
                fill_width = int((current_level / 5) * 196)
                fill_rect = pygame.Rect(rect.x + 22, rect.y + 52, fill_width, 8)
                pygame.draw.rect(self.screen, self._get_weapon_color(weapon_type), fill_rect, border_radius=2)
                
                # Description
                desc_text = self.font_small.render(item.description, True, self.TEXT_COLOR)
                self.screen.blit(desc_text, (rect.x + 20, rect.y + 70))
                
                # Cost or max level
                if is_maxed:
                    max_text = self.font_medium.render("MAX LEVEL", True, self.GREEN_COLOR)
                    self.screen.blit(max_text, (rect.x + 20, rect.y + 95))
                else:
                    cost = item.get_cost(current_level)
                    cost_color = self.GREEN_COLOR if points >= cost else self.RED_COLOR
                    cost_text = self.font_medium.render(f"Upgrade: {cost} pts", True, cost_color)
                    self.screen.blit(cost_text, (rect.x + 20, rect.y + 95))
                    
                    # Upgrade preview
                    preview = item.get_description(current_level)
                    preview_text = self.font_small.render(preview, True, self.TEXT_COLOR)
                    self.screen.blit(preview_text, (rect.x + 250, rect.y + 100))
            else:
                # Locked weapon
                locked_text = self.font_small.render("LOCKED", True, self.LOCKED_COLOR)
                self.screen.blit(locked_text, (rect.right - 90, rect.y + 18))
                
                desc_text = self.font_small.render(item.description, True, self.LOCKED_COLOR)
                self.screen.blit(desc_text, (rect.x + 20, rect.y + 55))
                
                unlock_cost = self.UNLOCK_COSTS.get(weapon_type, 0)
                cost_color = self.GREEN_COLOR if points >= unlock_cost else self.RED_COLOR
                unlock_text = self.font_medium.render(f"Unlock: {unlock_cost} pts", True, cost_color)
                self.screen.blit(unlock_text, (rect.x + 20, rect.y + 85))
        
        # Message display
        if self.message and pygame.time.get_ticks() - self.message_timer < 2000:
            msg_text = self.font_medium.render(self.message, True, self.message_color)
            msg_rect = msg_text.get_rect(centerx=WIDTH // 2, y=HEIGHT - 120)
            self.screen.blit(msg_text, msg_rect)
        
        # Instructions
        instructions = [
            "UP/DOWN: Select | ENTER: Purchase | TAB: Switch Weapon | SPACE: Continue"
        ]
        for i, inst in enumerate(instructions):
            inst_text = self.font_small.render(inst, True, self.TEXT_COLOR)
            inst_rect = inst_text.get_rect(centerx=WIDTH // 2, y=HEIGHT - 60 + i * 25)
            self.screen.blit(inst_text, inst_rect)
        
        # Current weapon indicator
        current = self.weapon_system.current_weapon
        current_name = self.WEAPON_ITEMS[current].name
        current_text = self.font_small.render(f"Active Weapon: {current_name}", True, self.CYAN_COLOR)
        self.screen.blit(current_text, (40, HEIGHT - 40))
        
        pygame.display.flip()
    
    def _get_weapon_color(self, weapon_type):
        colors = {
            WeaponType.BASIC: self.TEXT_COLOR,
            WeaponType.SPREAD: self.ORANGE_COLOR,
            WeaponType.LASER: self.CYAN_COLOR,
            WeaponType.HOMING: self.GREEN_COLOR,
        }
        return colors.get(weapon_type, self.TEXT_COLOR)
    
    def handle_input(self, event, points):
        """Handle shop input, return (new_points, should_close)."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_index = (self.selected_index - 1) % len(self.items)
            elif event.key == pygame.K_DOWN:
                self.selected_index = (self.selected_index + 1) % len(self.items)
            elif event.key == pygame.K_RETURN:
                return self._purchase(points)
            elif event.key == pygame.K_TAB:
                self.weapon_system.switch_weapon()
                self._show_message(f"Switched to {self.WEAPON_ITEMS[self.weapon_system.current_weapon].name}", self.CYAN_COLOR)
            elif event.key == pygame.K_SPACE or event.key == pygame.K_ESCAPE:
                return points, True
        
        return points, False
    
    def _purchase(self, points):
        """Attempt to purchase the selected item."""
        weapon_type = self.items[self.selected_index]
        current_level = self.weapon_system.get_weapon_level(weapon_type)
        
        if current_level == 0:
            # Unlock weapon
            cost = self.UNLOCK_COSTS.get(weapon_type, 0)
            if points >= cost:
                self.weapon_system.unlock_weapon(weapon_type)
                self._show_message(f"Unlocked {self.WEAPON_ITEMS[weapon_type].name}!", self.GREEN_COLOR)
                return points - cost, False
            else:
                self._show_message("Not enough points!", self.RED_COLOR)
        elif current_level < 5:
            # Upgrade weapon
            item = self.WEAPON_ITEMS[weapon_type]
            cost = item.get_cost(current_level)
            if points >= cost:
                self.weapon_system.upgrade_weapon(weapon_type)
                self._show_message(f"Upgraded to Level {current_level + 1}!", self.GREEN_COLOR)
                return points - cost, False
            else:
                self._show_message("Not enough points!", self.RED_COLOR)
        else:
            self._show_message("Already at max level!", self.ORANGE_COLOR)
        
        return points, False
    
    def _show_message(self, text, color):
        self.message = text
        self.message_color = color
        self.message_timer = pygame.time.get_ticks()
    
    def run(self, points, wave_number):
        """Run the shop loop, return remaining points."""
        clock = pygame.time.Clock()
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    import sys
                    sys.exit()
                
                points, should_close = self.handle_input(event, points)
                if should_close:
                    running = False
            
            self.draw(points, wave_number)
            clock.tick(60)
        
        return points
