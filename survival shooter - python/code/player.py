
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, pos, groups, collision_sprites, character='player'):
        super().__init__(groups)

        self.character = character
        self.load_images()

        self.state = 'down'
        self.frame_index = 0

        self.image = self.frames['down'][0]
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-60, -90)

        self.speed = 500
        self.direction = pygame.Vector2(1, 0)
        self.collision_sprites = collision_sprites

        self.damage_time = 0
        self.invulnerable = False
        self.visible = True
        self.blink_duration = 1000
        self.blink_interval = 300

    def load_images(self):
        self.frames = {
            'left': [],
            'right': [],
            'up': [],
            'down': []
        }

        for state in self.frames.keys():
            for folder_path, sub_folders, file_names in walk(
                join('images', self.character, state)
            ):
                if file_names:
                    for file_name in sorted(
                        file_names,
                        key=lambda name: int(name.split('.')[0])
                    ):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.frames[state].append(surf)

    def input(self):
        keys = pygame.key.get_pressed()

        self.direction.x = (
            int(keys[pygame.K_RIGHT] or keys[pygame.K_d])
            - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
        )

        self.direction.y = (
            int(keys[pygame.K_DOWN] or keys[pygame.K_s])
            - int(keys[pygame.K_UP] or keys[pygame.K_w])
        )

        self.direction = self.direction.normalize() if self.direction else self.direction

    def move(self, dt):
        self.hitbox_rect.x += self.direction.x * self.speed * dt
        self.collision('horizontal')

        self.hitbox_rect.y += self.direction.y * self.speed * dt
        self.collision('vertical')

        self.rect.center = self.hitbox_rect.center

    def collision(self, direction):
        for sprite in self.collision_sprites:
            if sprite.rect.colliderect(self.hitbox_rect):
                if direction == 'horizontal':
                    if self.direction.x > 0:
                        self.hitbox_rect.right = sprite.rect.left
                    if self.direction.x < 0:
                        self.hitbox_rect.left = sprite.rect.right
                else:
                    if self.direction.y < 0:
                        self.hitbox_rect.top = sprite.rect.bottom
                    if self.direction.y > 0:
                        self.hitbox_rect.bottom = sprite.rect.top

    def animate(self, dt):
        if self.direction.x != 0:
            self.state = 'right' if self.direction.x > 0 else 'left'

        if self.direction.y != 0:
            self.state = 'down' if self.direction.y > 0 else 'up'

        self.frame_index = self.frame_index + 5 * dt if self.direction else 0

        self.image = self.frames[self.state][
            int(self.frame_index) % len(self.frames[self.state])
        ]

    def get_damage(self):
        if not self.invulnerable:
            self.damage_time = pygame.time.get_ticks()
            self.invulnerable = True

    def blink(self):
        if self.invulnerable:
            current_time = pygame.time.get_ticks()
            elapsed_time = current_time - self.damage_time

            if elapsed_time >= self.blink_duration:
                self.invulnerable = False
                self.visible = True
            else:
                self.visible = (elapsed_time // self.blink_interval) % 2 == 0
        else:
            self.visible = True

    def update(self, dt):
        self.input()
        self.move(dt)
        self.animate(dt)
        self.blink()

        self.image.set_alpha(255 if self.visible else 0)
