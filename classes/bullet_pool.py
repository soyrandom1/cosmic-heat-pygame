import pygame
import math
from .constants import WIDTH, HEIGHT


class IBulletFactory:
    def create(self, x, y, **kwargs):
        raise NotImplementedError


class IPoolable:
    def reset(self, x, y, **kwargs):
        raise NotImplementedError
    
    def deactivate(self):
        raise NotImplementedError
    
    def is_active(self):
        raise NotImplementedError


class PooledBullet(pygame.sprite.Sprite, IPoolable):
    def __init__(self):
        super().__init__()
        self._active = False
        self.damage = 10
        self.speed = 10
        self.pierce_count = 0
        self.max_pierce = 0
        self.image = None
        self.rect = None
    
    def is_active(self):
        return self._active
    
    def deactivate(self):
        self._active = False
        if self.groups():
            self.kill()
    
    def reset(self, x, y, **kwargs):
        self._active = True
        self.damage = kwargs.get('damage', 10)
        self.speed = kwargs.get('speed', 10)
        self.pierce_count = 0
        self.max_pierce = kwargs.get('max_pierce', 0)


class PooledBasicBullet(PooledBullet):
    _shared_image = None
    _shared_sound = None
    
    @classmethod
    def _load_resources(cls):
        if cls._shared_image is None:
            cls._shared_image = pygame.image.load('images/bullets/bullet1.png').convert_alpha()
        if cls._shared_sound is None:
            cls._shared_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
            cls._shared_sound.set_volume(0.3)
    
    def __init__(self):
        super().__init__()
        PooledBasicBullet._load_resources()
        self.image = PooledBasicBullet._shared_image
        self.rect = self.image.get_rect()
    
    def reset(self, x, y, **kwargs):
        super().reset(x, y, **kwargs)
        offset_x = kwargs.get('offset_x', 0)
        self.rect.centerx = x + offset_x
        self.rect.bottom = y - 10
        if kwargs.get('play_sound', True):
            PooledBasicBullet._shared_sound.play()
    
    def update(self):
        if not self._active:
            return
        self.rect.move_ip(0, -self.speed)
        if self.rect.bottom < 0:
            self.deactivate()


class PooledSpreadBullet(PooledBullet):
    _shared_image = None
    
    @classmethod
    def _load_resources(cls):
        if cls._shared_image is None:
            cls._shared_image = pygame.image.load('images/bullets/bullet2.png').convert_alpha()
    
    def __init__(self):
        super().__init__()
        PooledSpreadBullet._load_resources()
        self.image_orig = PooledSpreadBullet._shared_image
        self.image = self.image_orig
        self.rect = self.image.get_rect()
        self.angle = 0
        self.vx = 0
        self.vy = 0
    
    def reset(self, x, y, **kwargs):
        super().reset(x, y, **kwargs)
        self.angle = kwargs.get('angle', 0)
        self.image = pygame.transform.rotate(self.image_orig, -self.angle)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.vx = math.sin(math.radians(self.angle)) * self.speed
        self.vy = -math.cos(math.radians(self.angle)) * self.speed
    
    def update(self):
        if not self._active:
            return
        self.rect.x += self.vx
        self.rect.y += self.vy
        if self.rect.bottom < 0 or self.rect.right < 0 or self.rect.left > WIDTH:
            self.deactivate()


class PooledLaserBullet(PooledBullet):
    def __init__(self):
        super().__init__()
        self.width = 4
        self.hit_enemies = set()
        self._create_image()
    
    def _create_image(self):
        self.image = pygame.Surface((self.width, 20), pygame.SRCALPHA)
        pygame.draw.rect(self.image, (0, 255, 255), (0, 0, self.width, 20))
        pygame.draw.rect(self.image, (255, 255, 255), (self.width//4, 0, self.width//2, 20))
        self.rect = self.image.get_rect()
    
    def reset(self, x, y, **kwargs):
        super().reset(x, y, **kwargs)
        new_width = kwargs.get('width', 4)
        if new_width != self.width:
            self.width = new_width
            self._create_image()
        self.rect.centerx = x
        self.rect.bottom = y - 10
        self.hit_enemies.clear()
    
    def update(self):
        if not self._active:
            return
        self.rect.move_ip(0, -self.speed)
        if self.rect.bottom < 0:
            self.deactivate()
    
    def can_hit(self, enemy):
        enemy_id = id(enemy)
        if enemy_id in self.hit_enemies:
            return False
        self.hit_enemies.add(enemy_id)
        self.pierce_count += 1
        if self.pierce_count > self.max_pierce:
            self.deactivate()
        return True


class PooledHomingMissile(PooledBullet):
    _shared_image = None
    _shared_sound = None
    
    @classmethod
    def _load_resources(cls):
        if cls._shared_image is None:
            cls._shared_image = pygame.image.load('images/bullets/bullet3.png').convert_alpha()
        if cls._shared_sound is None:
            cls._shared_sound = pygame.mixer.Sound('game_sounds/shooting/shoot.mp3')
            cls._shared_sound.set_volume(0.2)
    
    def __init__(self):
        super().__init__()
        PooledHomingMissile._load_resources()
        self.image_orig = PooledHomingMissile._shared_image
        self.image = self.image_orig
        self.rect = self.image.get_rect()
        self.turn_rate = 3
        self.angle = 0
        self.target = None
        self.vx = 0
        self.vy = 0
        self.lifetime = 0
    
    def reset(self, x, y, **kwargs):
        super().reset(x, y, **kwargs)
        offset_x = kwargs.get('offset_x', 0)
        self.turn_rate = kwargs.get('turn_rate', 3)
        self.rect.centerx = x + offset_x
        self.rect.bottom = y - 10
        self.angle = 0
        self.target = None
        self.vx = 0
        self.vy = -self.speed
        self.lifetime = 0
        self.image = self.image_orig
        if kwargs.get('play_sound', True):
            PooledHomingMissile._shared_sound.play()
    
    def find_target(self, enemy_groups):
        nearest = None
        min_dist = float('inf')
        for group in enemy_groups:
            for enemy in group:
                dist = math.hypot(
                    enemy.rect.centerx - self.rect.centerx,
                    enemy.rect.centery - self.rect.centery
                )
                if dist < min_dist:
                    min_dist = dist
                    nearest = enemy
        self.target = nearest
    
    def update(self):
        if not self._active:
            return
        self.lifetime += 1
        
        if self.target and self.target.alive():
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            target_angle = math.degrees(math.atan2(dx, -dy))
            
            angle_diff = target_angle - self.angle
            while angle_diff > 180:
                angle_diff -= 360
            while angle_diff < -180:
                angle_diff += 360
            
            if abs(angle_diff) < self.turn_rate:
                self.angle = target_angle
            elif angle_diff > 0:
                self.angle += self.turn_rate
            else:
                self.angle -= self.turn_rate
        
        self.vx = math.sin(math.radians(self.angle)) * self.speed
        self.vy = -math.cos(math.radians(self.angle)) * self.speed
        
        self.rect.x += self.vx
        self.rect.y += self.vy
        
        self.image = pygame.transform.rotate(self.image_orig, -self.angle)
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center
        
        if (self.rect.bottom < 0 or self.rect.top > HEIGHT or 
            self.rect.right < 0 or self.rect.left > WIDTH or
            self.lifetime > 300):
            self.deactivate()


class BulletPool:
    def __init__(self, bullet_class, initial_size=50, grow_size=25):
        self._bullet_class = bullet_class
        self._grow_size = grow_size
        self._pool = []
        self._active_bullets = pygame.sprite.Group()
        self._expand(initial_size)
    
    def _expand(self, count):
        for _ in range(count):
            bullet = self._bullet_class()
            self._pool.append(bullet)
    
    def acquire(self, x, y, bullet_group=None, **kwargs):
        for bullet in self._pool:
            if not bullet.is_active():
                bullet.reset(x, y, **kwargs)
                if bullet_group is not None:
                    bullet_group.add(bullet)
                self._active_bullets.add(bullet)
                return bullet
        
        self._expand(self._grow_size)
        return self.acquire(x, y, bullet_group, **kwargs)
    
    def release(self, bullet):
        bullet.deactivate()
    
    def update(self):
        for bullet in list(self._active_bullets):
            if not bullet.is_active():
                self._active_bullets.remove(bullet)
    
    def get_active_count(self):
        return len([b for b in self._pool if b.is_active()])
    
    def get_pool_size(self):
        return len(self._pool)


class BulletPoolManager:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = BulletPoolManager()
        return cls._instance
    
    def __init__(self):
        self._pools = {}
    
    def get_pool(self, bullet_type):
        if bullet_type not in self._pools:
            pool_configs = {
                'basic': (PooledBasicBullet, 100, 50),
                'spread': (PooledSpreadBullet, 150, 75),
                'laser': (PooledLaserBullet, 50, 25),
                'homing': (PooledHomingMissile, 50, 25),
            }
            config = pool_configs.get(bullet_type, (PooledBasicBullet, 50, 25))
            self._pools[bullet_type] = BulletPool(config[0], config[1], config[2])
        return self._pools[bullet_type]
    
    def update_all(self):
        for pool in self._pools.values():
            pool.update()
    
    def get_stats(self):
        stats = {}
        for name, pool in self._pools.items():
            stats[name] = {
                'active': pool.get_active_count(),
                'total': pool.get_pool_size()
            }
        return stats
