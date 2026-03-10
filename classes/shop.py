import pygame
from .constants import WIDTH, HEIGHT
from .weapons import WeaponType, WeaponConfig


class IShopItem:
    def get_cost(self, current_level):
        raise NotImplementedError
    
    def get_description(self, current_level):
        raise NotImplementedError
    
    def can_purchase(self, coins, current_level):
        raise NotImplementedError


class WeaponShopItem(IShopItem):
    def __init__(self, weapon_type, name, description, base_cost, is_unlock=False):
        self.weapon_type = weapon_type
        self.name = name
        self.description = description
        self.base_cost = base_cost
        self.is_unlock = is_unlock
    
    def get_cost(self, current_level):
        if self.is_unlock:
            return self.base_cost
        return int(self.base_cost * (1.5 ** (current_level - 1)))
    
    def get_description(self, current_level):
        if self.is_unlock:
            return self.description
        config = WeaponConfig.get_config(self.weapon_type, current_level)
        next_config = WeaponConfig.get_config(self.weapon_type, current_level + 1)
        return f"DMG: {config['damage']} -> {next_config['damage']}"
    
    def can_purchase(self, coins, current_level):
        if current_level >= 5:
            return False
        return coins >= self.get_cost(current_level)


class ShopRenderer:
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
    COIN_COLOR = (255, 223, 0)
    
    def __init__(self, screen):
        self._screen = screen
        self._font_large = pygame.font.SysFont('Impact', 48)
        self._font_medium = pygame.font.SysFont('Impact', 28)
        self._font_small = pygame.font.SysFont('Impact', 20)
    
    def get_weapon_color(self, weapon_type):
        colors = {
            WeaponType.BASIC: self.TEXT_COLOR,
            WeaponType.SPREAD: self.ORANGE_COLOR,
            WeaponType.LASER: self.CYAN_COLOR,
            WeaponType.HOMING: self.GREEN_COLOR,
        }
        return colors.get(weapon_type, self.TEXT_COLOR)
    
    def render(self, shop_state):
        self._screen.fill(self.BG_COLOR)
        self._draw_title(shop_state['wave_number'])
        self._draw_currency(shop_state['coins'], shop_state['score'])
        self._draw_items(shop_state)
        self._draw_message(shop_state)
        self._draw_instructions()
        self._draw_current_weapon(shop_state['current_weapon_name'])
        pygame.display.flip()
    
    def _draw_title(self, wave_number):
        title = self._font_large.render("UPGRADE SHOP", True, self.GOLD_COLOR)
        title_rect = title.get_rect(centerx=WIDTH // 2, y=30)
        self._screen.blit(title, title_rect)
        
        wave_text = self._font_medium.render(f"Wave {wave_number} Complete!", True, self.GREEN_COLOR)
        wave_rect = wave_text.get_rect(centerx=WIDTH // 2, y=85)
        self._screen.blit(wave_text, wave_rect)
    
    def _draw_currency(self, coins, score):
        coins_text = self._font_medium.render(f"Coins: {coins}", True, self.COIN_COLOR)
        coins_rect = coins_text.get_rect(topright=(WIDTH - 40, 30))
        self._screen.blit(coins_text, coins_rect)
        
        score_text = self._font_small.render(f"Score: {score}", True, self.TEXT_COLOR)
        score_rect = score_text.get_rect(topright=(WIDTH - 40, 60))
        self._screen.blit(score_text, score_rect)
    
    def _draw_items(self, shop_state):
        start_y = 140
        item_height = 140
        item_width = 500
        start_x = (WIDTH - item_width) // 2
        
        for i, item_data in enumerate(shop_state['items']):
            is_selected = i == shop_state['selected_index']
            rect = pygame.Rect(start_x, start_y + i * item_height, item_width, item_height - 10)
            
            bg_color = self.HIGHLIGHT_COLOR if is_selected else self.PANEL_COLOR
            pygame.draw.rect(self._screen, bg_color, rect, border_radius=10)
            
            if is_selected:
                pygame.draw.rect(self._screen, self.GOLD_COLOR, rect, width=3, border_radius=10)
            
            self._draw_item(rect, item_data, shop_state['coins'])
    
    def _draw_item(self, rect, item_data, coins):
        is_unlocked = item_data['level'] > 0
        is_maxed = item_data['level'] >= 5
        
        name_color = self.get_weapon_color(item_data['weapon_type']) if is_unlocked else self.LOCKED_COLOR
        name_text = self._font_medium.render(item_data['name'], True, name_color)
        self._screen.blit(name_text, (rect.x + 20, rect.y + 15))
        
        if is_unlocked:
            level_text = self._font_small.render(f"Level {item_data['level']}/5", True, self.TEXT_COLOR)
            self._screen.blit(level_text, (rect.right - 100, rect.y + 18))
            
            bar_rect = pygame.Rect(rect.x + 20, rect.y + 50, 200, 12)
            pygame.draw.rect(self._screen, (40, 40, 60), bar_rect, border_radius=3)
            fill_width = int((item_data['level'] / 5) * 196)
            fill_rect = pygame.Rect(rect.x + 22, rect.y + 52, fill_width, 8)
            pygame.draw.rect(self._screen, self.get_weapon_color(item_data['weapon_type']), fill_rect, border_radius=2)
            
            desc_text = self._font_small.render(item_data['description'], True, self.TEXT_COLOR)
            self._screen.blit(desc_text, (rect.x + 20, rect.y + 70))
            
            if is_maxed:
                max_text = self._font_medium.render("MAX LEVEL", True, self.GREEN_COLOR)
                self._screen.blit(max_text, (rect.x + 20, rect.y + 95))
            else:
                cost = item_data['upgrade_cost']
                cost_color = self.GREEN_COLOR if coins >= cost else self.RED_COLOR
                cost_text = self._font_medium.render(f"Upgrade: {cost} coins", True, cost_color)
                self._screen.blit(cost_text, (rect.x + 20, rect.y + 95))
                
                preview_text = self._font_small.render(item_data['upgrade_preview'], True, self.TEXT_COLOR)
                self._screen.blit(preview_text, (rect.x + 250, rect.y + 100))
        else:
            locked_text = self._font_small.render("LOCKED", True, self.LOCKED_COLOR)
            self._screen.blit(locked_text, (rect.right - 90, rect.y + 18))
            
            desc_text = self._font_small.render(item_data['description'], True, self.LOCKED_COLOR)
            self._screen.blit(desc_text, (rect.x + 20, rect.y + 55))
            
            cost_color = self.GREEN_COLOR if coins >= item_data['unlock_cost'] else self.RED_COLOR
            unlock_text = self._font_medium.render(f"Unlock: {item_data['unlock_cost']} coins", True, cost_color)
            self._screen.blit(unlock_text, (rect.x + 20, rect.y + 85))
    
    def _draw_message(self, shop_state):
        if shop_state['message'] and pygame.time.get_ticks() - shop_state['message_timer'] < 2000:
            msg_text = self._font_medium.render(shop_state['message'], True, shop_state['message_color'])
            msg_rect = msg_text.get_rect(centerx=WIDTH // 2, y=HEIGHT - 120)
            self._screen.blit(msg_text, msg_rect)
    
    def _draw_instructions(self):
        instructions = "UP/DOWN: Select | ENTER: Purchase | TAB: Switch Weapon | SPACE: Continue"
        inst_text = self._font_small.render(instructions, True, self.TEXT_COLOR)
        inst_rect = inst_text.get_rect(centerx=WIDTH // 2, y=HEIGHT - 60)
        self._screen.blit(inst_text, inst_rect)
    
    def _draw_current_weapon(self, weapon_name):
        current_text = self._font_small.render(f"Active Weapon: {weapon_name}", True, self.CYAN_COLOR)
        self._screen.blit(current_text, (40, HEIGHT - 40))


class ShopInputHandler:
    def __init__(self, shop):
        self._shop = shop
    
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                return ('navigate', -1)
            elif event.key == pygame.K_DOWN:
                return ('navigate', 1)
            elif event.key == pygame.K_RETURN:
                return ('purchase', None)
            elif event.key == pygame.K_TAB:
                return ('switch_weapon', None)
            elif event.key == pygame.K_SPACE or event.key == pygame.K_ESCAPE:
                return ('close', None)
        return (None, None)


class Shop:
    WEAPON_ITEMS = {
        WeaponType.BASIC: WeaponShopItem(
            WeaponType.BASIC,
            "Basic Blaster",
            "Standard rapid-fire weapon",
            200
        ),
        WeaponType.SPREAD: WeaponShopItem(
            WeaponType.SPREAD,
            "Spread Shot",
            "Fires multiple bullets in a cone",
            500
        ),
        WeaponType.LASER: WeaponShopItem(
            WeaponType.LASER,
            "Laser Beam",
            "Fast, piercing energy beam",
            600
        ),
        WeaponType.HOMING: WeaponShopItem(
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
    
    def __init__(self, screen, weapon_system, game_progress=None):
        self._screen = screen
        self._weapon_system = weapon_system
        self._game_progress = game_progress
        self._renderer = ShopRenderer(screen)
        self._input_handler = ShopInputHandler(self)
        self._selected_index = 0
        self._items = list(self.WEAPON_ITEMS.keys())
        self._message = ""
        self._message_timer = 0
        self._message_color = ShopRenderer.TEXT_COLOR
        
    def _get_shop_state(self, coins, score, wave_number):
        items_data = []
        for weapon_type in self._items:
            item = self.WEAPON_ITEMS[weapon_type]
            level = self._weapon_system.get_weapon_level(weapon_type)
            items_data.append({
                'weapon_type': weapon_type,
                'name': item.name,
                'description': item.description,
                'level': level,
                'upgrade_cost': item.get_cost(level) if level > 0 else 0,
                'unlock_cost': self.UNLOCK_COSTS.get(weapon_type, 0),
                'upgrade_preview': item.get_description(level) if level > 0 else "",
            })
        
        return {
            'coins': coins,
            'score': score,
            'wave_number': wave_number,
            'selected_index': self._selected_index,
            'items': items_data,
            'message': self._message,
            'message_timer': self._message_timer,
            'message_color': self._message_color,
            'current_weapon_name': self.WEAPON_ITEMS[self._weapon_system.current_weapon].name,
        }
    
    def _navigate(self, direction):
        self._selected_index = (self._selected_index + direction) % len(self._items)
    
    def _purchase(self, coins):
        weapon_type = self._items[self._selected_index]
        current_level = self._weapon_system.get_weapon_level(weapon_type)
        
        if current_level == 0:
            cost = self.UNLOCK_COSTS.get(weapon_type, 0)
            if coins >= cost:
                self._weapon_system.unlock_weapon(weapon_type)
                self._show_message(f"Unlocked {self.WEAPON_ITEMS[weapon_type].name}!", ShopRenderer.GREEN_COLOR)
                return cost
            else:
                self._show_message("Not enough coins!", ShopRenderer.RED_COLOR)
        elif current_level < 5:
            item = self.WEAPON_ITEMS[weapon_type]
            cost = item.get_cost(current_level)
            if coins >= cost:
                self._weapon_system.upgrade_weapon(weapon_type)
                self._show_message(f"Upgraded to Level {current_level + 1}!", ShopRenderer.GREEN_COLOR)
                return cost
            else:
                self._show_message("Not enough coins!", ShopRenderer.RED_COLOR)
        else:
            self._show_message("Already at max level!", ShopRenderer.ORANGE_COLOR)
        
        return 0
    
    def _switch_weapon(self):
        self._weapon_system.switch_weapon()
        self._show_message(
            f"Switched to {self.WEAPON_ITEMS[self._weapon_system.current_weapon].name}",
            ShopRenderer.CYAN_COLOR
        )
    
    def _show_message(self, text, color):
        self._message = text
        self._message_color = color
        self._message_timer = pygame.time.get_ticks()
    
    def run(self, score, coins, wave_number):
        clock = pygame.time.Clock()
        running = True
        
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    import sys
                    sys.exit()
                
                action, value = self._input_handler.handle_event(event)
                
                if action == 'navigate':
                    self._navigate(value)
                elif action == 'purchase':
                    spent = self._purchase(coins)
                    coins -= spent
                    if self._game_progress:
                        self._game_progress.coins = coins
                elif action == 'switch_weapon':
                    self._switch_weapon()
                elif action == 'close':
                    running = False
            
            state = self._get_shop_state(coins, score, wave_number)
            self._renderer.render(state)
            clock.tick(60)
        
        return score, coins
