import sys
import random

import pygame
import pygame.mixer

from classes.constants import WIDTH, HEIGHT, BLACK, WHITE, RED
from classes.save_system import SaveSlotManager


class IMenuState:
    def handle_input(self, event, menu):
        raise NotImplementedError
    
    def render(self, screen, menu):
        raise NotImplementedError


class MainMenuState(IMenuState):
    def __init__(self):
        self.selected_button = 0
        self.buttons = ['New Game', 'Load Game', 'Exit']
    
    def handle_input(self, event, menu):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_button = (self.selected_button - 1) % len(self.buttons)
            elif event.key == pygame.K_DOWN:
                self.selected_button = (self.selected_button + 1) % len(self.buttons)
            elif event.key == pygame.K_RETURN:
                return self._select_button(menu)
        
        if menu.joystick and event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:
                return self._select_button(menu)
        elif menu.joystick and event.type == pygame.JOYHATMOTION:
            if event.value[1] == 1:
                self.selected_button = (self.selected_button - 1) % len(self.buttons)
            elif event.value[1] == -1:
                self.selected_button = (self.selected_button + 1) % len(self.buttons)
        
        return None
    
    def _select_button(self, menu):
        if self.selected_button == 0:
            menu.explosion_sound.play()
            menu.set_state(SlotSelectState(is_new_game=True))
        elif self.selected_button == 1:
            menu.set_state(SlotSelectState(is_new_game=False))
        elif self.selected_button == 2:
            pygame.quit()
            sys.exit()
        return None
    
    def render(self, screen, menu):
        screen.blit(menu.mainmenu_img, (0, 0))
        screen.blit(menu.logo_img, (menu.logo_x, menu.logo_y))
        
        font = pygame.font.SysFont('Comic Sans MS', 40)
        start_y = HEIGHT // 2 - 50
        
        for i, button_text in enumerate(self.buttons):
            button_rect = pygame.Rect(WIDTH // 2 - 100, start_y + i * 75, 205, 50)
            text = font.render(button_text, True, WHITE)
            pygame.draw.rect(screen, BLACK, button_rect, border_radius=10)
            if self.selected_button == i:
                pygame.draw.rect(screen, RED, button_rect, border_radius=10, width=4)
            text_rect = text.get_rect(center=button_rect.center)
            screen.blit(text, text_rect)


class SlotSelectState(IMenuState):
    def __init__(self, is_new_game=True):
        self.is_new_game = is_new_game
        self.selected_slot = 0
        self.slot_manager = SaveSlotManager()
        self.slots_info = self.slot_manager.get_slots_info()
    
    def handle_input(self, event, menu):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_slot = (self.selected_slot - 1) % 4
            elif event.key == pygame.K_DOWN:
                self.selected_slot = (self.selected_slot + 1) % 4
            elif event.key == pygame.K_RETURN:
                return self._select_slot(menu)
            elif event.key == pygame.K_ESCAPE:
                menu.set_state(MainMenuState())
            elif event.key == pygame.K_DELETE or event.key == pygame.K_BACKSPACE:
                self._delete_slot()
        
        if menu.joystick and event.type == pygame.JOYBUTTONDOWN:
            if event.button == 0:
                return self._select_slot(menu)
            elif event.button == 1:
                menu.set_state(MainMenuState())
        elif menu.joystick and event.type == pygame.JOYHATMOTION:
            if event.value[1] == 1:
                self.selected_slot = (self.selected_slot - 1) % 4
            elif event.value[1] == -1:
                self.selected_slot = (self.selected_slot + 1) % 4
        
        return None
    
    def _select_slot(self, menu):
        if self.selected_slot == 3:
            menu.set_state(MainMenuState())
            return None
        
        slot_id = self.selected_slot + 1
        slot_info = self.slots_info[self.selected_slot]
        
        if self.is_new_game:
            menu.explosion_sound.play()
            menu.animate_screen()
            return ('new_game', slot_id)
        else:
            if slot_info['exists']:
                menu.explosion_sound.play()
                menu.animate_screen()
                return ('load_game', slot_id)
        
        return None
    
    def _delete_slot(self):
        if self.selected_slot < 3:
            slot_id = self.selected_slot + 1
            if self.slots_info[self.selected_slot]['exists']:
                self.slot_manager.delete_slot(slot_id)
                self.slots_info = self.slot_manager.get_slots_info()
    
    def render(self, screen, menu):
        screen.blit(menu.mainmenu_img, (0, 0))
        
        font_large = pygame.font.SysFont('Impact', 48)
        font_medium = pygame.font.SysFont('Comic Sans MS', 30)
        font_small = pygame.font.SysFont('Comic Sans MS', 20)
        
        title = "SELECT SLOT - NEW GAME" if self.is_new_game else "SELECT SLOT - LOAD GAME"
        title_text = font_large.render(title, True, (255, 215, 0))
        title_rect = title_text.get_rect(centerx=WIDTH // 2, y=50)
        screen.blit(title_text, title_rect)
        
        start_y = 150
        slot_height = 120
        slot_width = 500
        start_x = (WIDTH - slot_width) // 2
        
        for i, slot_info in enumerate(self.slots_info):
            rect = pygame.Rect(start_x, start_y + i * slot_height, slot_width, slot_height - 10)
            
            if self.selected_slot == i:
                pygame.draw.rect(screen, (60, 60, 100), rect, border_radius=10)
                pygame.draw.rect(screen, (255, 215, 0), rect, width=3, border_radius=10)
            else:
                pygame.draw.rect(screen, (20, 20, 50), rect, border_radius=10)
            
            slot_text = font_medium.render(f"Slot {i + 1}", True, WHITE)
            screen.blit(slot_text, (rect.x + 20, rect.y + 15))
            
            if slot_info['exists']:
                info_text = f"Wave: {slot_info['waves_completed']} | Hi-Score: {slot_info['hi_score']} | Coins: {slot_info['coins']}"
                info_surface = font_small.render(info_text, True, (200, 200, 200))
                screen.blit(info_surface, (rect.x + 20, rect.y + 55))
                
                if slot_info.get('timestamp'):
                    time_text = font_small.render(f"Last played: {slot_info['timestamp']}", True, (150, 150, 150))
                    screen.blit(time_text, (rect.x + 20, rect.y + 80))
            else:
                empty_text = font_small.render("Empty Slot", True, (100, 100, 100))
                screen.blit(empty_text, (rect.x + 20, rect.y + 55))
        
        back_rect = pygame.Rect(start_x, start_y + 3 * slot_height, slot_width, 50)
        if self.selected_slot == 3:
            pygame.draw.rect(screen, (60, 60, 100), back_rect, border_radius=10)
            pygame.draw.rect(screen, (255, 215, 0), back_rect, width=3, border_radius=10)
        else:
            pygame.draw.rect(screen, (20, 20, 50), back_rect, border_radius=10)
        
        back_text = font_medium.render("Back", True, WHITE)
        back_text_rect = back_text.get_rect(center=back_rect.center)
        screen.blit(back_text, back_text_rect)
        
        hint_text = font_small.render("DEL: Delete Slot | ESC: Back", True, (150, 150, 150))
        hint_rect = hint_text.get_rect(centerx=WIDTH // 2, y=HEIGHT - 40)
        screen.blit(hint_text, hint_rect)


class MenuManager:
    def __init__(self):
        pygame.mixer.init()
        pygame.init()
        pygame.mixer.music.load('game_sounds/menu.mp3')
        pygame.mixer.music.set_volume(0.25)
        pygame.mixer.music.play(-1)
        pygame.mixer.set_num_channels(20)
        for i in range(20):
            channel = pygame.mixer.Channel(i)
            channel.set_volume(0.25)
        
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Main Menu")
        self.clock = pygame.time.Clock()
        
        self.mainmenu_img = pygame.image.load('images/mainmenu.jpg').convert()
        self.mainmenu_img = pygame.transform.scale(self.mainmenu_img, (WIDTH, HEIGHT))
        
        self.logo_img = pygame.image.load('images/ch.png').convert_alpha()
        self.logo_x = (WIDTH - self.logo_img.get_width()) // 2
        self.logo_y = 50
        
        self.explosion_sound = pygame.mixer.Sound('game_sounds/explosions/explosion1.wav')
        self.explosion_sound.set_volume(0.25)
        
        self.joystick = None
        if pygame.joystick.get_count() > 0:
            self.joystick = pygame.joystick.Joystick(0)
            self.joystick.init()
        
        self._state = MainMenuState()
    
    def set_state(self, state):
        self._state = state
    
    def animate_screen(self):
        for i in range(0, 20):
            self.screen.blit(self.mainmenu_img, (0, 0))
            pygame.display.flip()
            pygame.time.wait(10)
            self.screen.blit(self.mainmenu_img, (random.randint(-5, 5), random.randint(-5, 5)))
            pygame.display.flip()
            pygame.time.wait(10)
    
    def run(self):
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                result = self._state.handle_input(event, self)
                if result:
                    return result
            
            self._state.render(self.screen, self)
            pygame.display.flip()
            self.clock.tick(60)


def main():
    menu = MenuManager()
    return menu.run()


if __name__ == "__main__":
    result = main()
    if result:
        action, slot_id = result
        print(f"Action: {action}, Slot: {slot_id}")
