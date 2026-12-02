import arcade

BASE_PATH = ":resources:/images/animated_characters/female_adventurer/femaleAdventurer"


class PlayerCharacter(arcade.Sprite):
    def __init__(self, path_or_texture = None, scale = 1, center_x = 0, center_y = 0, angle = 0, **kwargs):
        super().__init__(path_or_texture, scale, center_x, center_y, angle, **kwargs)

        self.player_idle_texture = arcade.load_texture(f"{BASE_PATH}_idle.png")
        self.texture = self.player_idle_texture

        self.player_walk_textures = []
        self.animation_timer = 0
        self.current_texture_index = 0

        self.load_player_walk_textures()

    def load_player_walk_textures(self):
        for i in range(8):
            texture_path = f"{BASE_PATH}_walk{i}.png"
            texture = arcade.load_texture(texture_path)
            self.player_walk_textures.append(texture)

    def update_animation(self, delta_time=1 / 60):
        if self.change_x == 0 and self.change_y == 0:
            self.texture = self.player_idle_texture
            return

        if self.change_x < 0:
            self.scale_x = -abs(self.scale_x)

        if self.change_x > 0:
            self.scale_x = abs(self.scale_x)

        self.animation_timer += delta_time
        if self.animation_timer >= 0.08:
            self.animation_timer = 0
            self.current_texture_index = (self.current_texture_index + 1) % len(self.player_walk_textures)
            self.texture = self.player_walk_textures[self.current_texture_index]