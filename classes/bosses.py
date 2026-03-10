import pygame
import random
import math

from .constants import WIDTH, HEIGHT


class Boss1(pygame.sprite.Sprite):

    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 6
        self.direction = random.choice([(-1, 0), (1, 0)])
        self.shoot_timer = 0
        self.shots_fired = 0

    def update(self, enemy_bullets_group, player):
        self.rect.x += math.sin(pygame.time.get_ticks() * 0.01) * 3
        self.rect.y += math.sin(pygame.time.get_ticks() * 0.01) * 3
        if self.shots_fired < 20:
            dx, dy = self.direction
            self.rect.x += dx * self.speed
            self.rect.y = max(self.rect.y, 50)

            if self.rect.left < 5:
                self.rect.left = 5
                self.direction = (1, 0)
            elif self.rect.right > WIDTH - 5:
                self.rect.right = WIDTH - 5
                self.direction = (-1, 0)

            self.shoot_timer += 1
            if self.shoot_timer >= 60:
                bullet1 = Boss1Bullet(self.rect.centerx - 20, self.rect.bottom)
                bullet2 = Boss1Bullet(self.rect.centerx + 20, self.rect.bottom)
                bullet3 = Boss1Bullet(self.rect.centerx, self.rect.bottom)
                enemy_bullets_group.add(bullet1, bullet2, bullet3)
                self.shoot_timer = 0
                self.shots_fired += 1
        else:
            self.speed = 10
            dx = player.rect.centerx - self.rect.centerx
            dy = player.rect.centery - self.rect.centery
            direction = pygame.math.Vector2(dx, dy).normalize()

            self.rect.x += direction.x * self.speed
            self.rect.y += direction.y * self.speed


class Boss1Bullet(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bulletboss1.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y + 10
        self.speed = 10
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/boss1shoot.mp3')
        self.shoot_sound.set_volume(0.4)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(0, self.speed)
        if self.rect.top > HEIGHT:
            self.kill()


class Boss2(pygame.sprite.Sprite):

    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 8
        self.shoot_timer = 0
        self.angle = 0

    def update(self, enemy_bullets_group, player):
        self.angle += 2
        self.rect.x += math.sin(math.radians(self.angle)) * 2
        
        self.shoot_timer += 1
        if self.shoot_timer >= 40:
            for angle in range(0, 360, 45):
                bullet = Boss2Bullet(self.rect.centerx, self.rect.centery, angle)
                enemy_bullets_group.add(bullet)
            self.shoot_timer = 0


class Boss2Bullet(pygame.sprite.Sprite):

    def __init__(self, x, y, angle):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bulletboss2.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = 6
        self.angle = angle
        self.dx = math.sin(math.radians(angle)) * self.speed
        self.dy = math.cos(math.radians(angle)) * self.speed
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/boss2shoot.mp3')
        self.shoot_sound.set_volume(0.3)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(self.dx, self.dy)
        if (self.rect.top > HEIGHT or self.rect.bottom < 0 or 
            self.rect.left < 0 or self.rect.right > WIDTH):
            self.kill()


class Boss3(pygame.sprite.Sprite):

    def __init__(self, x, y, image):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 5
        self.shoot_timer = 0
        self.laser_timer = 0
        self.laser_active = False

    def update(self, enemy_bullets_group, player):
        self.rect.x += math.sin(pygame.time.get_ticks() * 0.005) * 4
        
        self.shoot_timer += 1
        if self.shoot_timer >= 50:
            bullet = Boss3Bullet(self.rect.centerx, self.rect.bottom)
            enemy_bullets_group.add(bullet)
            self.shoot_timer = 0
        
        self.laser_timer += 1
        if self.laser_timer >= 200:
            self.laser_active = not self.laser_active
            self.laser_timer = 0


class Boss3Bullet(pygame.sprite.Sprite):

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.image.load('images/bullets/bulletboss3.png').convert_alpha()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y + 10
        self.speed = 12
        self.shoot_sound = pygame.mixer.Sound('game_sounds/shooting/boss3shoot.mp3')
        self.shoot_sound.set_volume(0.4)
        self.shoot_sound.play()

    def update(self):
        self.rect.move_ip(0, self.speed)
        if self.rect.top > HEIGHT:
            self.kill()
