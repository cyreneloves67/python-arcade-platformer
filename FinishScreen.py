import arcade
from baseconfig import WINDOW_HEIGHT, WINDOW_WIDTH



class FinishScreen(arcade.View):
     def __init__(self, window = None, background_color = None, mode="Game Over"):
            super().__init__(window, background_color)
            texture_path = 'Assets/victory.png' if mode == "Victory" else "Assets/Game-Over.png"
            self.icon = arcade.load_texture(texture_path)

            victory_sfx = ':resources:/sounds/upgrade3.wav'
            gameover_sfx = ':resources:/sounds/gameover1.wav'
            arcade.load_sound(victory_sfx if mode == 'Victory' else gameover_sfx).play()
            
            arcade.set_background_color(arcade.color.BRILLIANT_LAVENDER)
    
     def on_draw(self):
        self.clear()
        arcade.draw_texture_rect(self.icon, arcade.XYWH(WINDOW_WIDTH / 2, WINDOW_HEIGHT/ 2 + 150, 360/1.5, 360/1.5))
        arcade.draw_text(text="Press Q to quit. Press R  to restart", x=WINDOW_WIDTH/2, y=WINDOW_HEIGHT/2, anchor_x='center', color=arcade.color.BLUE_VIOLET, font_size=18)
        return super().on_draw()


     def on_key_press(self, symbol, modifiers):
          if (symbol == arcade.key.Q):
               from FinishScreen import FinishScreen
               arcade.close_window()

          if (symbol == arcade.key.R):
               from Gameplay import Gameplay
               gameplay = Gameplay()
               self.window.show_view(gameplay)
          return super().on_key_press(symbol, modifiers)