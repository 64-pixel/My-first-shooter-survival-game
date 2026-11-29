from settings import *
from player import Player
from sprites import * 
from random import randint, choice
from pytmx.util_pygame import load_pygame
from groups import AllSprites
import os
from menu import *
from end import *



class ShieldBoost(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            self.game.start_shield()
            self.game.pickup_sound.play()
            self.kill()


class SpeedBoost(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            self.game.start_speed_boost()
            self.game.pickup_sound.play()
            self.kill()


class Ammo(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-10,-10)

        self.player = player
        self.game = game
        

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            if self.game.current_ammo != self.game.max_ammo:
                self.game.current_ammo = min(self.game.current_ammo + 5, self.game.max_ammo)
                self.game.pickup_sound.play()
                self.kill()

class Heartss(pygame.sprite.Sprite):
    def __init__(self,pos, surf, groups, player,game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5, -5)

        self.player = player
        self.game = game

    def update(self, dt):
            if self.hitbox_rect.colliderect(self.player.hitbox_rect):
                if self.game.max_health != self.game.max_max_health:
                    self.game.max_health += 1
                    self.game.current_health = self.game.max_health
                    self.game.pickup_sound.play()
                    self.kill()

class Reload(pygame.sprite.Sprite):
    def __init__(self,pos, surf, groups, player,game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5, -5)

        self.player = player
        self.game = game

    def update(self, dt):
            if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            
                if self.game.max_gun_cooldown >= 300:
                    self.game.gun_cooldown -= 50
                    self.game.max_ammo += 1
                    self.game.current_ammo = self.game.max_ammo
                    self.game.pickup_sound.play()
                    self.kill()

class Hearts(pygame.sprite.Sprite):
    def __init__(self, pos, surf, groups, player, game):
        super().__init__(groups)

        self.image = surf
        self.rect = self.image.get_frect(center=pos)
        self.hitbox_rect = self.rect.inflate(-5,-5)

        self.player = player
        self.game = game

    def update(self, dt):
        if self.hitbox_rect.colliderect(self.player.hitbox_rect):
            if self.game.current_health != self.game.max_health:
                if self.game.current_health != self.game.max_max_health:
                    self.game.current_health = min(self.game.current_health + 1, self.game.max_health)
                    self.game.pickup_sound.play()
                    self.kill()



class Game:
    def __init__(self, display_surface, music_vol, sound_vol, character='player', gun='gun.png'):
        pygame.init()
        self.display_surface = display_surface
        pygame.display.set_caption("Survival Shooter")
        self.clock = pygame.time.Clock()
        self.running = True
        self.character = character
        self.gun_type = gun
        self.load_images()
        self.best_time_file = os.path.join(os.path.dirname(__file__), 'best_time.txt')
        self.best_kill_counter_file = os.path.join(os.path.dirname(__file__), 'best_kill_counter.txt')

        try:
            with open(self.best_kill_counter_file, 'r') as file:
                self.best_kill_counter = int(file.read())
        except (FileNotFoundError, ValueError):
            self.best_kill_counter = 0
        
        try:
            with open(self.best_time_file, 'r') as file:
                self.best_time = int(file.read())
        except (FileNotFoundError, ValueError):
            self.best_time = 0

        self.all_sprites = AllSprites()
        self.collision_sprites = pygame.sprite.Group()
        self.bullet_sprites = pygame.sprite.Group()
        self.enemy_sprites = pygame.sprite.Group()
        self.ammo_sprites = pygame.sprite.Group()
        self.health_sprites = pygame.sprite.Group()
        self.reload_sprites = pygame.sprite.Group()
        self.heartss_sprites = pygame.sprite.Group()
        self.speed_boost_sprites = pygame.sprite.Group()
        self.shield_sprites = pygame.sprite.Group()



        self.health = 3
        self.max_health = 3
        self.max_max_health = 6
        self.current_health = 3
        self.font = pygame.font.Font(None, 40)
        self.damage_time = 0
        self.damage_cooldown = 1000

        self.count_kills = 0

        self.current_ammo = 15
        self.max_ammo = 15

        self.hit_counter = 0
        self.max_hit_counter = 1

        self.can_shoot = True
        self.shoot_time = 0
        self.gun_cooldown = 600
        self.max_gun_cooldown = 300

        self.spawn_time = 1000


        self.shield_positions = []
        self.shield_event = pygame.event.custom_type()
        pygame.time.set_timer(self.shield_event, 35000)

        self.shield_active = False
        self.shield_duration = 7000
        self.shield_end_time = 0

        self.speed_boost_positions = []
        self.speed_boost_event = pygame.event.custom_type()
        pygame.time.set_timer(self.speed_boost_event, 30000)

        self.speed_boost_active = False
        self.speed_boost_duration = 5000
        self.speed_boost_end_time = 0
        self.speed_multiplier = 1.7

        self.enemy_event = pygame.event.custom_type()
        pygame.time.set_timer(self.enemy_event, self.spawn_time)
        self.spawn_positions = []

        self.ammo_positions = []
        self.ammo_event = pygame.event.custom_type()
        pygame.time.set_timer(self.ammo_event, 7000)

        self.heartss_positions = []
        self.heartss_event = pygame.event.custom_type()
        pygame.time.set_timer(self.heartss_event, 20000)

        self.reload_positions = []
        self.reload_event = pygame.event.custom_type()
        pygame.time.set_timer(self.reload_event, 25000)

        self.health_positions = []
        self.health_event = pygame.event.custom_type()
        pygame.time.set_timer(self.health_event, 7000)

        pygame.mixer.stop()

        self.shoot_sound = pygame.mixer.Sound(join('audio', 'shoot.wav'))
        self.shoot_sound.set_volume(sound_vol)
        self.impact_sound = pygame.mixer.Sound(join('audio', 'impact.ogg'))
        self.impact_sound.set_volume(sound_vol)
        self.hit_sound = pygame.mixer.Sound(join('audio', 'hitHurt (6).wav'))
        self.hit_sound.set_volume(sound_vol)
        self.music = pygame.mixer.Sound(join('audio', 'music.wav'))
        self.hover_sound = pygame.mixer.Sound(join('audio', 'hover.ogg'))
        self.hover_sound.set_volume(sound_vol)
        self.pickup_sound = pygame.mixer.Sound(join('audio', 'pickupCoin.ogg'))
        self.pickup_sound.set_volume(sound_vol)
        self.death_sound = pygame.mixer.Sound(join('audio', 'death_sound.ogg'))
        self.death_sound.set_volume(sound_vol)
        self.lightning_sound = pygame.mixer.Sound(join('audio', 'lightning.wav'))
        self.lightning_sound.set_volume(sound_vol)
        self.music.set_volume(music_vol)
        self.music.play(loops=-1)



        self.setup()

    def display_health(self):
        self.heart_surf = pygame.image.load(join('images', 'icons', 'heart.png')).convert_alpha()
        pygame.transform.scale2x(self.heart_surf)
        pygame.transform.scale2x(self.heart_surf)
        self.heart_surf.set_colorkey('white')

        if self.current_health == 6:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))
            self.display_surface.blit(self.heart_surf, (140,20))
            self.display_surface.blit(self.heart_surf, (170,20))
        elif self.current_health == 5:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))
            self.display_surface.blit(self.heart_surf, (140,20))

        elif self.current_health == 4:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))
            self.display_surface.blit(self.heart_surf, (110,20))

        elif self.current_health == 3: 
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))
            self.display_surface.blit(self.heart_surf, (80,20))

        elif self.current_health == 2:
            self.display_surface.blit(self.heart_surf, (20,20))
            self.display_surface.blit(self.heart_surf, (50,20))

        elif self.current_health == 1:
            self.display_surface.blit(self.heart_surf, (20,20))

    def get_elapsed_seconds(self):
        end_time = getattr(self, 'end_time', pygame.time.get_ticks())
        return (end_time - self.start_time) // 1000

    def get_elapsed_time(self):
        end_time = getattr(self, 'end_time', pygame.time.get_ticks())
        elapsed_time = (end_time - self.start_time) // 1000
        minutes = elapsed_time //60
        seconds = elapsed_time % 60

        return f"{minutes:02}:{seconds:02}"
    
    def display_time(self):
        time_text = self.get_elapsed_time()
        text_surf = self.font.render(time_text, True, 'black')
        self.display_surface.blit(text_surf, (WINDOW_WIDTH //2 - 60, 20))

    def display_kills(self):
         self.skull_surf = pygame.image.load(join('images', 'icons', 'skull.png')).convert_alpha()
         self.skull_surf.set_colorkey('white')
         text_surf = self.font.render(str(self.count_kills), True, 'black')
         self.display_surface.blit(self.skull_surf, (1100, 20))
         self.display_surface.blit(text_surf, (1140, 20))

    def display_bullets(self):
        self.bull_surf = pygame.image.load(join('images', 'icons', 'bullet.png')).convert_alpha()
        self.bull_surf.set_colorkey('white')
        text_surf = self.font.render(str(self.current_ammo), True, 'black')
        self.display_surface.blit(self.bull_surf, (1100, 50))
        self.display_surface.blit(text_surf, (1140, 50))

    def start_speed_boost(self):
        if not self.speed_boost_active:
            self.player.speed = self.normal_player_speed * self.speed_multiplier

        self.speed_boost_active = True
        self.speed_boost_end_time = pygame.time.get_ticks() + self.speed_boost_duration

    def update_speed_boost(self):
        if self.speed_boost_active:
            if pygame.time.get_ticks() >= self.speed_boost_end_time:
                self.player.speed = self.normal_player_speed
                self.speed_boost_active = False

    def display_speed_boost(self):
        if self.speed_boost_active:
            remaining = max(0, self.speed_boost_end_time - pygame.time.get_ticks())
            seconds = remaining / 1000

            text = self.font.render(f"SPEED: {seconds:.1f}", True, 'blue')
            self.display_surface.blit(text, (20,60))
         

    def load_images(self):
         self.bullet_surf = pygame.image.load(join('images', 'gun', 'bullet.png')).convert_alpha()
         self.ammo_surf = pygame.image.load(join('images', 'icons', 'bullet.png')).convert_alpha()
         self.health_surf = pygame.image.load(join('images', 'icons', 'heart.png')).convert_alpha()
         self.reload_surf = pygame.image.load(join('images', 'icons', 'reload.png')).convert_alpha()
         self.heartss_surf = pygame.image.load(join('images', 'icons', 'heartss.png')).convert_alpha()
         self.speed_boost_surf = pygame.image.load(join('images', 'icons', 'speed_boost.png')).convert_alpha()
         self.shield_surf = pygame.image.load(join('images', 'icons', 'shield.png')).convert_alpha()
         self.shield_surf.set_colorkey('white')
         self.speed_boost_surf.set_colorkey('white')
         self.reload_surf.set_colorkey('white')
         self.heartss_surf.set_colorkey('white')
         self.health_surf.set_colorkey('white')
         self.ammo_surf.set_colorkey('white')

         folders = list(walk(join('images', 'enemies')))[0][1]
         self.enemy_frames = {}
         for folder in folders:
              for folder_path, _, file_names in walk(join('images', 'enemies', folder)):
                   self.enemy_frames[folder] = []
                   for file_name in sorted(file_names, key = lambda name: int(name.split('.')[0])):
                        full_path = join(folder_path, file_name)
                        surf = pygame.image.load(full_path).convert_alpha()
                        self.enemy_frames[folder].append(surf)

    def input(self):
        if pygame.mouse.get_pressed()[0] and self.can_shoot and self.current_ammo != 0:
             self.shoot_sound.play()
             self.current_ammo -= 1
             pos = self.gun.rect.center + self.gun.player_direction *  50
             Bullet(self.bullet_surf, pos, self.gun.player_direction, (self.all_sprites, self.bullet_sprites))
             self.can_shoot = False
             self.shoot_time = pygame.time.get_ticks()
        if self.current_ammo == 0:
            self.can_shoot = self.current_ammo >0

    def gun_timer(self):
         if not self.can_shoot:
              current_time = pygame.time.get_ticks()
              if current_time - self.shoot_time >= self.gun_cooldown:
                   self.can_shoot = True

    def play_transition(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        clock = pygame.time.Clock()
        flash = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))

        def handle_events():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

        bolt_points = []

        self.lightning_sound.play()
        for y in range(0, WINDOW_HEIGHT + 100, 50):
            handle_events()
            bolt_points.append((randint(-20,20),y))
        for x in range(-150, WINDOW_WIDTH + 150, 12):
            handle_events()
            self.display_surface.fill('black')
            points = [(x + px, py) for px,py in bolt_points]

            flash.fill((255,255,255))
            flash.set_alpha(35)
            self.display_surface.blit(flash, (0,0))

            if len(points) >1:
                pygame.draw.lines(self.display_surface, (100,100,255), False, points, 18)
                pygame.draw.lines(self.display_surface, (255,255,255), False, points, 6)

            pygame.display.flip()
            clock.tick(120)

        for alpha in range(255, -1, -3):
            handle_events()
            self.display_surface.fill('black')

            self.all_sprites.draw(self.player.rect.center)

            overlay.fill((0,0,0))
            overlay.set_alpha(alpha)
            self.display_surface.blit(overlay, (0,0))

            pygame.display.flip()
            clock.tick(60)

        title_font = pygame.font.Font(None, 150)

        title = title_font.render("SURVIVE", True, (139,0,0))
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))

        start = pygame.time.get_ticks()

        while pygame.time.get_ticks() - start < 4000:
            handle_events()
            elapsed = pygame.time.get_ticks() - start
            

            text_alpha = min(255, elapsed * 2)
            title.set_alpha(text_alpha)

            self.display_surface.blit(title, title_rect)

            pygame.display.flip()
            clock.tick(60)

    def death_transition(self):
        clock = pygame.time.Clock()

        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.fill((0,0,0))

        for alpha in range(0, 256, 3):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return False

            overlay.set_alpha(alpha)
            self.display_surface.blit(overlay,(0,0))

            pygame.display.flip()
            clock.tick(60)

        channel = self.death_sound.play()

        while channel and channel.get_busy():
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return False

            pygame.display.flip()
            clock.tick(60)
        return True


    def setup(self):
        map = load_pygame(join('data', 'maps', 'world.tmx'))
        

        for x,y, image in map.get_layer_by_name('Ground').tiles():
            Sprite((x * TILE_SIZE,y * TILE_SIZE), image, self.all_sprites)

        for obj in map.get_layer_by_name('Objects'):
                    CollisionSprite((obj.x, obj.y), obj.image, (self.all_sprites, self.collision_sprites))

        for col in map.get_layer_by_name('Collisions'):
            CollisionSprite((col.x, col.y), pygame.Surface((col.width, col.height)), self.collision_sprites)

        for obj in map.get_layer_by_name('Entities'):
            if obj.name == 'Player':
                 self.player = Player((obj.x, obj.y), self.all_sprites, self.collision_sprites, self.character)
                 self.gun = Gun(self.player, self.all_sprites, self.gun_type)
                 self.normal_player_speed = self.player.speed
            elif obj.name == 'Ammo':
                self.ammo_positions.append((obj.x, obj.y))
            elif obj.name == 'Heart':
                self.health_positions.append((obj.x, obj.y))
            elif obj.name == 'Heartss':
                self.heartss_positions.append((obj.x, obj.y))
            elif obj.name == 'Reload':
                self.reload_positions.append((obj.x, obj.y))
            elif obj.name == 'SpeedBoost':
                self.speed_boost_positions.append((obj.x, obj.y))
            elif obj.name == 'Shield':
                self.shield_positions.append((obj.x, obj.y))
            else:
                 self.spawn_positions.append((obj.x, obj.y))

    def start_shield(self):
        self.shield_active = True
        self.shield_end_time = pygame.time.get_ticks() + self.shield_duration

    def update_shield(self):
        if self.shield_active:
            if pygame.time.get_ticks() >= self.shield_end_time:
                self.shield_active = False

    def bullet_collision(self):
         if self.bullet_sprites:
              for bullet in self.bullet_sprites:
                collision_sprites = pygame.sprite.spritecollide(bullet, self.enemy_sprites, False, pygame.sprite.collide_mask)
                if collision_sprites:
                    self.impact_sound.play()
                    for sprite in collision_sprites:
                         sprite.health -= 1
                         sprite.get_damage()
                         if sprite.health <= 0:
                            sprite.destroy()
                            self.count_kills += 1
                         if self.count_kills % 50 == 0:
                            if self.reload_positions and len(self.reload_sprites) == 0:
                                Reload(
                                    choice(self.reload_positions),
                                    self.reload_surf,
                                    (self.all_sprites, self.reload_sprites),
                                    self.player,
                                    self
                                )

                            if self.heartss_positions and len(self.heartss_sprites) == 0:
                                Heartss(
                                    choice(self.heartss_positions),
                                    self.heartss_surf,
                                    (self.all_sprites, self.heartss_sprites),
                                    self.player,
                                    self
                                )
                         if self.count_kills % 10 == 0:
                            self.spawn_time -= 50
                    bullet.kill()     

    def display_shield(self):
        if self.shield_active:
            remaining = max(0, self.shield_end_time - pygame.time.get_ticks())
            seconds = remaining / 1000

            text = self.font.render(f"SHIELD: {seconds:.1f}s", True, (0,150,255))

            self.display_surface.blit(text, (20,60))
                

    def player_collision(self):
        if not self.shield_active:
            if pygame.sprite.spritecollide(self.player, self.enemy_sprites, False, pygame.sprite.collide_mask):
                current_time = pygame.time.get_ticks()
                if current_time - self.damage_time >= self.damage_cooldown:
                    if not self.player.invulnerable:
                        self.player.get_damage()
                        self.hit_sound.play()
                        self.current_health -= 1
                        self.damage_time = current_time

                        if self.current_health <= 0:
                            self.end_time = pygame.time.get_ticks()

                            current_time = self.get_elapsed_seconds()

                            if self.count_kills > self.best_kill_counter:
                                self.best_kill_counter = self.count_kills

                                with open(self.best_kill_counter_file, 'w') as file:
                                    file.write(str(self.best_kill_counter))

                            if current_time > self.best_time:
                                self.best_time = current_time

                                with open(self.best_time_file, 'w') as file:
                                    file.write(str(self.best_time))
                            self.music.stop()
                            self.running = False
                        

    def run(self):
        self.start_time = pygame.time.get_ticks()
        while self.running:
            

            dt = self.clock.tick() / 1000

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                if event.type == self.enemy_event:
                    enemy = Enemy(choice(self.spawn_positions), choice(list(self.enemy_frames.values())), (self.all_sprites, self.enemy_sprites), self.player, self.collision_sprites)
                    enemy.health = (self.count_kills // 200) + 1
                if event.type == self.ammo_event:
                    if self.ammo_positions and len(self.ammo_sprites) <= 1:
                        Ammo(choice(self.ammo_positions), self.ammo_surf, (self.all_sprites, self.ammo_sprites), self.player, self)

                if event.type == self.health_event:
                    if self.health_positions and len(self.health_sprites) <= 1:
                        Hearts(choice(self.health_positions), self.health_surf, (self.all_sprites, self.health_sprites), self.player, self)
                if event.type == self.speed_boost_event:
                    if self.speed_boost_positions and len(self.speed_boost_sprites) == 0:
                        SpeedBoost(choice(self.speed_boost_positions), self.speed_boost_surf, (self.all_sprites, self.speed_boost_sprites), self.player, self)
                if event.type == self.shield_event:
                    if self.shield_positions and len(self.shield_sprites) == 0:
                        ShieldBoost(choice(self.shield_positions), self.shield_surf, (self.all_sprites, self.shield_sprites), self.player, self)

            
            self.gun_timer()
            self.update_shield()
            self.update_speed_boost()
            self.input()
            self.all_sprites.update(dt)
            
            self.bullet_collision()
            self.player_collision()


            self.display_surface.fill('black')
            self.all_sprites.draw(self.player.rect.center)
            self.display_health()
            self.display_kills()
            self.display_bullets()
            self.display_time()
            self.display_speed_boost()
            self.display_shield()
            pygame.display.update()






if __name__ == '__main__':
    pygame.init()

    display_surface = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))

    pygame.display.set_caption('Survival Shooter')

    menu = Menu(display_surface)

    result = menu.run()

    while result != 'quit':

        if result == 'play':
            game = Game(display_surface, menu.music_vol, menu.sound_vol, menu.selected_character, menu.selected_gun)
            game.play_transition()
            game.run()

            if game.current_health <= 0:
                if game.death_transition():
                    end = End_menu(display_surface, game.get_elapsed_time(), game.best_time, game.count_kills, game.best_kill_counter)
                    result = end.run()
            else:
                result = 'quit'

        elif result == 'menu':
            result = menu.run()

    pygame.quit()


