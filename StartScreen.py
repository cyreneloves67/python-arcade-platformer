import arcade
from Gameplay import Gameplay
from baseconfig import WINDOW_WIDTH as SCREEN_WIDTH, WINDOW_HEIGHT as SCREEN_HEIGHT


class StartScreen(arcade.View):
    def __init__(self, window = None, background_color = None):
        super().__init__(window, background_color)
        self.icon = arcade.load_texture('./Assets/icon.new.png')

        self.button_list = arcade.SpriteList()
        self.start_button = arcade.Sprite(':resources:/input_prompt/xbox/button_start.png')
        self.button_list.append(self.start_button)

        self.start_button.center_x = SCREEN_WIDTH  / 2
        self.start_button.center_y = SCREEN_HEIGHT / 2 - 150
        arcade.set_background_color(arcade.color.BABY_PINK)

        bgm = arcade.load_sound('Assets/bgm.mp3')
        self.bgm_player = arcade.play_sound(bgm, loop=True, volume=0.5)

    def on_draw(self):
        self.clear()
        arcade.draw_texture_rect(self.icon, arcade.XYWH(SCREEN_WIDTH / 2, SCREEN_HEIGHT/ 2 + 100, 764/1.5, 327/1.5))
        arcade.draw_text(text="Welcome to our game!", x=SCREEN_WIDTH/2, y=SCREEN_HEIGHT/2-100, anchor_x='center', color=arcade.color.RED, font_size=18)
        self.button_list.draw()
        return super().on_draw()

    def on_mouse_press(self, x, y, button, modifiers):
              clicked_sprites = arcade.get_sprites_at_point((x, y), self.button_list)
    
              if self.start_button in clicked_sprites:
                     gameplay = Gameplay()
                     self.window.show_view(gameplay)
              return super().on_mouse_press(x, y, button, modifiers)

    def on_key_press(self, symbol, modifiers):
          if(symbol == arcade.key.SPACE):
             gameplay = Gameplay()
             self.window.show_view(gameplay)

          return super().on_key_press(symbol, modifiers)