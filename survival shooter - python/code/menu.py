from settings import * 

class Menu:
    def __init__(self, display_surface):
        self.display_surface = display_surface
        self.dragging = False
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font(None, 80)
        self.button_font = pygame.font.Font(None, 45)
        self.small_font = pygame.font.Font(None, 30)

        self.state = 'main'

        self.music_vol = 0.2
        self.sound_vol = 0.4

        self.characters = [
            ('GREEN', 'player'),
            ('PURPLE', 'player2'),
            ('RED', 'player3')
        ]
        self.character_index = 0
        self.selected_character = self.characters[self.character_index][1]

        self.guns = [
            ('GUN1', 'gun.png'),
            ('GUN2', 'gun2.png')
        ]
        self.gun_index = 0
        self.selected_gun = self.guns[self.gun_index][1]

        self.left_arrow_rect = pygame.Rect(WINDOW_WIDTH //2 - 170, 520, 50, 50)
        self.right_arrow_rect = pygame.Rect(WINDOW_WIDTH //2 + 120, 520, 50, 50)

        self.left_gun_arrow_rect = pygame.Rect(WINDOW_WIDTH // 2 - 170, 565, 50,50)
        self.right_gun_arrow_rect = pygame.Rect(WINDOW_WIDTH // 2 + 120, 565, 50,50)

        self.music = pygame.mixer.Sound(join('audio', 'main_menu (3).wav'))
        self.music.set_volume(self.music_vol)
        self.hover_sound = pygame.mixer.Sound(join('audio', 'hover.ogg'))
        self.hover_sound.set_volume(self.sound_vol)

        self.buttons = {
            'play': pygame.Rect(490, 300, 300, 65),
            'options': pygame.Rect(490, 390, 300, 65),
            'quit': pygame.Rect(490, 480, 300, 65),
            'back': pygame.Rect(490, 640, 300, 55)
        }

        self.music_slider = pygame.Rect(490, 330, 300, 10)
        self.sound_slider = pygame.Rect(490, 460, 300, 10)

    def change_character(self, direction):
        self.character_index += direction

        if self.character_index >= len(self.characters):
            self.character_index = 0
        elif self.character_index < 0:
            self.character_index = len(self.characters) - 1

        self.selected_character = self.characters[self.character_index][1]

    def change_gun(self, direction):
        self.gun_index += direction

        if self.gun_index >= len(self.guns):
            self.gun_index = 0
        elif self.gun_index < 0:
            self.gun_index = len(self.guns) - 1

        self.selected_gun = self.guns[self.gun_index][1]

    def draw_button(self,text, rect):
        mouse_pos = pygame.mouse.get_pos()

        color='#454554' if rect.collidepoint(mouse_pos) else '#292929'

        pygame.draw.rect(self.display_surface, color, rect, border_radius=8)

        text_surf = self.button_font.render(text, True, 'white')
        text_rect = text_surf.get_rect(center=rect.center)

        self.display_surface.blit(text_surf, text_rect)

    def draw_slider(self,name, slider, volume):
        text = self.button_font.render(name, True, 'white')
        self.display_surface.blit(text, (slider.x, slider.y - 65))

        pygame.draw.rect(self.display_surface, '#555555', slider, border_radius=5)

        fill_width = int(slider.width * volume)

        fill_rect = pygame.Rect(
            slider.x, 
            slider.y,
            fill_width,
            slider.height
        )

        pygame.draw.rect(
            self.display_surface,
            '#3498db',
            fill_rect,
            border_radius=5
        )

        knob_x = slider.x + fill_width

        pygame.draw.circle(
            self.display_surface,
            'white',
            (knob_x, slider.centery),
            12
        )

        volume_text = self.small_font.render(
            f'{int(volume * 100)}%',
            True,
            'white'
        )
        self.display_surface.blit(
            volume_text,
            (slider.right + 30, slider.y - 10)
        )

    def update_slider(self, slider, mouse_x):
        volume = (mouse_x - slider.x) / slider.width
        self.hover_sound.set_volume(volume)
        self.music.set_volume(volume)
        return max(0, min(1, volume))

    def draw_main_menu(self):
        title = self.font.render('Survival Shooter', True, 'white')
        title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 180))

        self.display_surface.blit(title, title_rect)

        self.draw_button('PLAY', self.buttons['play'])
        self.draw_button('OPTIONS', self.buttons['options'])
        self.draw_button('QUIT', self.buttons['quit'])

    def draw_options(self):
        title = self.font.render('OPTIONS', True, 'white')
        title_rect = title.get_rect(center=(WINDOW_WIDTH //2, 180))

        self.display_surface.blit(title, title_rect)

        self.draw_slider('MUSIC VOLUME',
                         self.music_slider,
                         self.music_vol)
        
        self.draw_slider('SOUND EFFECT',
                         self.sound_slider,
                         self.sound_vol)
        
        self.draw_button('BACK', self.buttons['back'])

        character_name = self.characters[self.character_index][0]

        character_font = pygame.font.Font(None, 45)

        character_text = character_font.render(
            character_name, True, 'white'
        )

        self.display_surface.blit(
            character_text,
            character_text.get_rect(
                center=(WINDOW_WIDTH // 2, 545)
            )
        )

        pygame.draw.rect(
            self.display_surface,
            '#454554',
            self.left_arrow_rect,
            border_radius=8
        )

        pygame.draw.rect(
            self.display_surface,
            '#454554',
            self.right_arrow_rect,
            border_radius=8
        )

        left_arrow = character_font.render('<', True, 'white')
        right_arrow = character_font.render('>', True, 'white')

        self.display_surface.blit(
            left_arrow,
            left_arrow.get_rect(center=self.left_arrow_rect.center)
        )

        self.display_surface.blit(
            right_arrow,
            right_arrow.get_rect(center=self.right_arrow_rect.center)
        )

        gun_name = self.guns[self.gun_index][0]

        gun_font = pygame.font.Font(None, 45)
        gun_text = gun_font.render(gun_name, True, 'white')

        self.display_surface.blit(gun_text, gun_text.get_rect(center=(WINDOW_WIDTH // 2, 590)))

        pygame.draw.rect(self.display_surface, '#454545', self.left_gun_arrow_rect, border_radius=8)
        pygame.draw.rect(self.display_surface, '#454545', self.right_gun_arrow_rect, border_radius=8)

        left_arrow = gun_font.render('<', True, 'white')
        right_arrow = gun_font.render('>', True, 'white')

        self.display_surface.blit(left_arrow, left_arrow.get_rect(center=self.left_gun_arrow_rect.center))
        self.display_surface.blit(right_arrow, right_arrow.get_rect(center=self.right_gun_arrow_rect.center))

    def run(self):
        running = True

        while running:
            self.clock.tick(60)
            self.music.play(-1)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 'quit'

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_pos = event.pos
                    self.hover_sound.play()

                    if self.state == 'main':
                        if self.buttons['play'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            pygame.mixer.stop()
                            return 'play'

                        elif self.buttons['options'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'options'

                        elif self.buttons['quit'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            return 'quit'

                    elif self.state == 'options':
                        if self.buttons['back'].collidepoint(mouse_pos):
                            self.hover_sound.play()
                            self.state = 'main'
                        elif self.music_slider.inflate(0,25).collidepoint(mouse_pos):
                            self.dragging = 'music'
                            self.hover_sound.play()
                        elif self.sound_slider.inflate(0,25).collidepoint(mouse_pos):
                            self.dragging = 'sound'
                            self.hover_sound.play()
                        elif self.left_arrow_rect.collidepoint(mouse_pos):
                            self.change_character(-1)
                            self.hover_sound.play()
                        elif self.right_arrow_rect.collidepoint(mouse_pos):
                            self.change_character(1)
                            self.hover_sound.play()
                        elif self.left_gun_arrow_rect.collidepoint(mouse_pos):
                            self.change_gun(-1)
                            self.hover_sound.play()
                        elif self.right_gun_arrow_rect.collidepoint(mouse_pos):
                            self.change_gun(1)
                            self.hover_sound.play()

                if event.type == pygame.MOUSEBUTTONUP:
                    self.dragging = None

                if event.type == pygame.MOUSEMOTION:
                    if self.dragging == 'music':
                        self.music_vol = self.update_slider(self.music_slider, event.pos[0])
                        self.hover_sound.play()

                    elif self.dragging == 'sound':
                        self.sound_vol = self.update_slider(self.sound_slider, event.pos[0])
                        self.hover_sound.play()

            self.display_surface.fill('#151515')

            if self.state == 'main':
                self.draw_main_menu()
            elif self.state == 'options':
                self.draw_options()

            pygame.display.flip()
