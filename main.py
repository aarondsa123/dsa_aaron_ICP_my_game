# This file was created by: Aaron
# Code inspired by game dev Chris Bradfield who was inspired by Notch
 
import pygame as pg
from os import path
from settings import *
#importing settings to change colors and sizes of stuff on screen
from sprites import *
from utils import *
from math import floor
#

'''
Why are we making game a class?
why is it capitalized
what is init
what is pass

Data types: boolean, JSON, strings
Input (event): Keyboard, mouse, right click, voice, gyroscoping, location tracking
    
Process: cursor position, position of player, enemy position, aim in FPS, velocity

Output: Graphics, sound(gunfire, jump, walking, haptics)


GOALS: make money, commit crimes, own vehicles
RULES: Can't fly, cant shoot through walls, cant leave map
FEEDBACK:screen turns red when damaged, gun recoil, money counter
FREEDOM:


'''


'''
Need to add images from piskel for player mob and wall

'''

"Input (events)"

NEXT_LEVEL_COIN = 15
class Game:
    #initate the game, charactars, etc.
    def __init__(self):
        pg.init()
        pg.mixer.init()
        self.screen = pg.display.set_mode((WIDTH, HEIGHT))
        print("game initialized...")
        pg.display.set_caption(TITLE)
        self.running = True
        self.playing = True
        self.clock = pg.time.Clock()
        self.high_score = 0
        self.score = 0
        self.level = 'level1.txt'

    def load_data(self, map):
        self.game_dir = path.dirname(__file__)
        self.game_save_file = path.join(self.game_dir, "highscore.txt")
        self.img_dir = path.join(self.game_dir, 'images')
        # sound handling
        self.snd_dir = path.join(self.game_dir, 'audio')
        self.death_snd = pg.mixer.Sound(path.join(self.snd_dir, "death.wav"))
        #self.pickup_snd = pg.mixer.Sound(path.join(self.snd_dir, "fevereddream"))
        self.map = Map(path.join(self.game_dir, map))
        try:
            with open(self.game_save_file, 'x', encoding="utf-8") as file:
                file.write("hello world!")
            print("file created successfully!")

        except FileExistsError:
            print("File already exists")

        with open(self.game_save_file, 'r') as file:
            try:
                self.high_score = int(file.read())
            except:
                # self.high_score = 0
                print("high score not read...")
    


# starts a new level by reseting evething
    def new(self):
        self.dead = False
        self.slow_end = 0.1
        self.load_data(self.level)
        print(self.map.data)
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_mobs = pg.sprite.Group()
        self.all_particles = pg.sprite.Group()


#assigns sprite names to letters in level texts
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                if tile == 'M':
                    Mob(self, col, row)
                if tile == 'C':
                    Coin(self, col, row)
        for row, tiles in enumerate(self.map.data):
            for col, tile, in enumerate(tiles):
                if tile == 'P':
                    self.player = Player(self, col, row)

        #Background music
        pg.mixer.music.load(path.join(self.snd_dir,"background_audio.wav"))
        pg.mixer.music.play(loops=-1)

        


    def run(self):
        self.playing = True
        self.clock.tick()
        while self.playing:
            self.dt = self.clock.tick(FPS) / 1000
            self.events()
            self.update()
            self.draw()
 
    def events(self):
        for event in pg.event.get():
            if event.type == pg.QUIT:
                if self.score > self.high_score:
                    with open(path.join(self.game_dir, self.game_save_file), 'w') as f:
                        f.write(str(self.score))
                if self.playing:
                    self.playing = False
                self.running = False
    def draw_text(self, text, size, color, x, y):
        font_name = pg.font.match_font('arial')
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    #used claude opus for while loop and pg.display.flip meaning
    def show_death_screen(self):
        self.death_snd.play()
        self.screen.fill(BLACK)
        self.draw_text("GAME OVER", 48, RED, WIDTH/2, HEIGHT/3)
        pg.display.flip()
        start = pg.time.get_ticks()
        while pg.time.get_ticks() - start < 2000:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                    return

    #used claude opus 5.5 to figure out how to move to new tilemap when player reaches 25 coins
    def update(self):
        self.all_sprites.update()
        # go to level 2 when the player has 25 coins
        #loops back to first level when after 4
        if self.player.coins >= NEXT_LEVEL_COIN:
            if self.level == 'level1.txt':
                self.level = 'level2.txt'
            elif self.level == 'level2.txt':
                self.level = 'level3.txt'
            elif self.level == 'level3.txt':
                self.level = 'level4.txt'
            elif self.level == 'level4.txt':
                self.level = 'level1.txt'
            self.playing = False
    # creates an output for the screen color
    def draw(self):
        # the last lines in this method are drawn on top of everythign else before it
        self.screen.fill(BGCOLOR)
        self.all_sprites.draw(self.screen)
        self.draw_text(f"Frames per second:{floor(1/self.dt)}", 24, WHITE, WIDTH/2, HEIGHT/4)
        self.draw_text(f"Coins:{self.player.coins}", 24, WHITE, WIDTH/2, HEIGHT/7)
        self.draw_text(f"Score:{self.score}", 24, WHITE, WIDTH/2, HEIGHT/8)
        self.draw_text(f"High Score:{self.high_score}", 24, WHITE, WIDTH/2, HEIGHT/12)
        pg.display.flip()
    

    
#runs the game
if __name__ == "__main__":
    g = Game()


 
while g.running:
    g.new()
    g.run()
    if g.dead:
        g.show_death_screen()




'''
GOAL:Dont get caught by classmantes
RULES: No going off map, no hacking
FEEDBACK:Speed boosts, vehicle?
FREEDOM:Can go anywhere on mao, you can choose which charactar to UserWarning

'''