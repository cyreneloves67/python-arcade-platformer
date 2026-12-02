import arcade
from arcade import Camera2D

from PlayerCharacter import PlayerCharacter
from baseconfig import PLAYER_SPEED, WINDOW_HEIGHT

class Gameplay(arcade.View):
    def __init__(self, window = None, background_color = None):
        super().__init__(window, background_color)

        map = arcade.load_tilemap(map_file='Map1.tmj')
        self.scene = arcade.Scene.from_tilemap(map)

        self.cloud_horizontal = self.scene['CloudHorizontal']
        self.portal = self.scene['Portal']
        self.just_teleported = False
        self.portal_by_ids = {portal.properties['ID']: portal for portal in self.portal}
        self.bumper = self.scene['Bumper']
        self.regenHp = self.scene['RegenHP']
        self.coins = self.scene['Coins']
        self.doors = self.scene['Doors']
        self.keys = self.scene['Keys']
        self.keys_obtained = 0

        self.lives = 3
        self.score = 0

        self.player_sprite = PlayerCharacter()
        self.player_sprite.center_x = self.scene['SpawnLocation'][0].center_x
        self.player_sprite.center_y = self.scene['SpawnLocation'][0].center_y

        # Checkpoint Data
        self.checkpoint_x = self.player_sprite.center_x
        self.checkpoint_y = self.player_sprite.center_y

        self.scene.add_sprite('Player', self.player_sprite)

        self.camera = Camera2D(zoom=0.5)
        self.ui_cam = Camera2D()

        self.walls = self.scene['Ground']
        self.walls.extend(self.scene['Floating'])
        self.player_engine = arcade.PhysicsEnginePlatformer(self.player_sprite, gravity_constant=1, walls=self.walls, platforms=[self.cloud_horizontal])
        self.player_door = arcade.PhysicsEngineSimple(self.player_sprite, self.doors)

        # Turret Data
        self.turret_bullets = arcade.SpriteList()
        self.turret_up = self.scene['TurretUp']
        self.flying_shooter = self.scene['FlyingEnemies']
        self.bullet = arcade.Sprite('./kenney_platformer-art-deluxe/Request pack/Tiles/laserRedBurst.png')
        self.bird_poop = arcade.Sprite('kenney_platformer-art-deluxe/Request pack/Tiles/dirtCaveRockSmall.png')
        self.turret_up_timer = 0
        self.flying_shooter_timer = 0
        # Flying Enemies
        for enemy in self.scene['FlyingEnemies']:
            enemy.change_x = -2

        # Cloud Horizontal Setup
        for cloud in self.cloud_horizontal:
            cloud.change_x = 1
            cloud.boundary_left = cloud.left - 200
            cloud.boundary_right = cloud.right + 400

        # Sound Effects
        self.jump_sfx = arcade.load_sound(':resources:/sounds/jump4.wav')
        self.checkpoint_sfx = arcade.load_sound(':resources:/sounds/fall3.wav')
        self.turret_bullets_sfx = arcade.load_sound(':resources:/sounds/explosion1.wav')
        self.coins_sfx = arcade.load_sound(':resources:/sounds/coin3.wav')
        self.regenHp_sfx = arcade.load_sound(':resources:/sounds/upgrade3.wav')
        self.dooropen_sfx = arcade.load_sound(':resources:/sounds/secret4.wav')
        self.keys_sfx = arcade.load_sound(':resources:/sounds/coin4.wav')
        self.respawn_sfx = arcade.load_sound(':resources:/sounds/secret2.wav')
    def on_draw(self):

        self.clear()
        self.camera.use()
        self.scene.draw()
        self.turret_bullets.draw()
        self.ui_cam.use()
        

        arcade.Text(f"Score: {self.score}", x=0, y=WINDOW_HEIGHT - 20, font_size=14).draw()
        arcade.Text(f"Lives: {self.lives}", x=0, y=WINDOW_HEIGHT-30, font_size=14).draw()
        return super().on_draw()

    def on_update(self, delta_time):
        self.player_engine.update()
        self.center_camera()
        self.scene.update_animation(delta_time)

        hit = arcade.check_for_collision_with_list(self.player_sprite, self.coins)
        for coin in hit:
            arcade.play_sound(self.coins_sfx)
            self.score += 1
            coin.remove_from_sprite_lists()

        hit = arcade.check_for_collision_with_lists(self.player_sprite, [self.scene['Spikes'], self.scene['FlyingEnemies'], self.turret_bullets])
        if hit:
            self.respawn_player()

        hit = arcade.check_for_collision_with_list(self.player_sprite, self.scene['Checkpoints'])
        for checkpoint in hit:
            self.checkpoint_x = checkpoint.center_x
            self.checkpoint_y = checkpoint.center_y
            checkpoint.remove_from_sprite_lists()
            arcade.play_sound(self.checkpoint_sfx)

        for enemy in self.scene['FlyingEnemies']:
            enemy.center_x += enemy.change_x
            hit = arcade.check_for_collision_with_list(enemy, self.scene['Ground'])
            if hit:
                enemy.change_x *= -1
                enemy.scale_x *= -1
        if self.player_sprite.center_x < 0 or self.player_sprite.center_y < 0:
            self.respawn_player()

        self.turret_up_update(delta_time)
        self.flying_shooter_update(delta_time)
        self.turret_bullets.update(delta_time)

        key_hit = arcade.check_for_collision_with_list(self.player_sprite, self.keys)
        for key in key_hit:
            arcade.play_sound(self.keys_sfx)
            self.keys_obtained += 2
            key.remove_from_sprite_lists()

        door_hit = arcade.check_for_collision_with_list(self.player_sprite, self.doors)
        for door in door_hit:
            arcade.play_sound(self.dooropen_sfx)
            if self.keys_obtained >= 1:
                self.keys_obtained -= 1
                door.remove_from_sprite_lists()
                
        print(self.player_sprite.center_x, self.player_sprite.center_y)
        hit = arcade.check_for_collision_with_list(self.player_sprite, self.regenHp )
        for sprite in hit:
            arcade.play_sound(self.regenHp_sfx)
            sprite.remove_from_sprite_lists()
            self.lives += 1

        for projectile in self.turret_bullets:
            poop_hit = arcade.check_for_collision_with_list(projectile, self.walls)
            for poop in poop_hit:
            
                projectile.remove_from_sprite_lists()

        bumper_hit = arcade.check_for_collision_with_list(self.player_sprite, self.bumper)
        if bumper_hit:
            if self.player_sprite.change_x > 0:
                self.player_sprite.change_x = min(-8, self.player_sprite.change_x)
            if self.player_sprite.change_x < 0:
                self.player_sprite.change_x = max(8, self.player_sprite.change_x)
            if self.player_sprite.change_y > 0:
                self.player_sprite.change_y = min(-8, self.player_sprite.change_y)
            if self.player_sprite.change_y < 0:
                self.player_sprite.change_y = max(8, self.player_sprite.change_y)

        portal_hit = arcade.check_for_collision_with_list(self.player_sprite, self.portal)
        if not portal_hit:
            self.just_teleported = False
        
        elif not self.just_teleported:
            destination_id = portal_hit[0].properties.get('Target')
            destination_portal = self.portal_by_ids.get(destination_id)

            if destination_portal:
                self.player_sprite.center_x = destination_portal.center_x
                self.player_sprite.center_y = destination_portal.center_y
                self.just_teleported = True

        for cloud in self.cloud_horizontal:
            if cloud.center_x > cloud.boundary_right:
                cloud.change_x *= -1
            if cloud.center_x < cloud.boundary_left:
                cloud.change_x *= -1

        finish_hit = arcade.check_for_collision_with_list(self.player_sprite, self.scene['Finish'])
        if finish_hit:
            from FinishScreen import FinishScreen
            self.window.show_view(FinishScreen(mode="Victory"))
            
        self.player_door.update()
        return super().on_update(delta_time)

    def flying_shooter_update(self, delta_time):
        self.flying_shooter_timer += delta_time
        if self.flying_shooter_timer > 5:
            self.flying_shooter_timer = 0
            for turret in self.flying_shooter:
                bullet = arcade.Sprite('kenney_platformer-art-deluxe/Request pack/Tiles/dirtCaveRockSmall.png')
                self.turret_bullets.append(bullet)
                bullet.center_x = turret.center_x
                bullet.center_y = turret.center_y

                bullet.change_y = -5

                
    def turret_up_update(self, delta_time):
        self.turret_up_timer += delta_time
        if self.turret_up_timer > 5:
            self.turret_up_timer = 0
            for turret in self.turret_up:
                arcade.play_sound(self.turret_bullets_sfx)
                bullet = arcade.Sprite('./kenney_platformer-art-deluxe/Request pack/Tiles/laserRedBurst.png')
                self.turret_bullets.append(bullet)
                bullet.center_x = turret.center_x
                bullet.center_y = turret.center_y

                bullet.change_y = 5

    def respawn_player(self):
        arcade.play_sound(self.respawn_sfx)
        self.player_sprite.center_x = self.checkpoint_x
        self.player_sprite.center_y = self.checkpoint_y

        self.lives -= 1
        if self.lives == 0:
            from FinishScreen import FinishScreen
            self.window.show_view(FinishScreen())

    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.D:
            self.player_sprite.change_x = PLAYER_SPEED
        if symbol == arcade.key.A:
            self.player_sprite.change_x = -PLAYER_SPEED
        if symbol == arcade.key.SPACE:
            if self.player_engine.can_jump():
                arcade.play_sound(self.jump_sfx)
            self.player_sprite.change_y = 15
        return super().on_key_press(symbol, modifiers)

    def on_key_release(self, symbol, modifiers):
        if symbol == arcade.key.D:
            self.player_sprite.change_x = 0
        if symbol == arcade.key.A:
            self.player_sprite.change_x = 0
        if symbol == arcade.key.SPACE:
            self.player_sprite.change_y = 20
        return super().on_key_press(symbol, modifiers)

    def center_camera(self):
        target_x = self.player_sprite.center_x
        target_y = self.player_sprite.center_y

        cam_x = arcade.math.lerp(self.camera.position[0], target_x, 0.1)
        cam_y = arcade.math.lerp(self.camera.position[1], target_y, 0.1)

        self.camera.position = (cam_x, cam_y)