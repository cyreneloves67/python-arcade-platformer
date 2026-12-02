import arcade
from baseconfig import WINDOW_HEIGHT, WINDOW_WIDTH
from StartScreen import StartScreen
game = arcade.Window(width= WINDOW_WIDTH, height=WINDOW_HEIGHT, title= "Top Down Game" )

game.show_view(StartScreen())

arcade.run()