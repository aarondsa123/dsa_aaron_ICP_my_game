import pygame as pg
from settings import *#star imports everything from settings
from pygame.sprite import Sprite
from utils import *
from random import randint


from os import path

vec = pg.math.Vector2

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)


def collide_with_walls(sprite, group, dir):
    #check for x collision
    if dir == 'x':
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're to the left of the wall
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                # reposition the player (sprite) to the left side of the wall
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
    if dir == 'y':
        # checking to see if we've collided with hitrects
        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            # this line checks to see if we're above the wall
            if hits[0].rect.centery > sprite.hit_rect.centery:
                # reposition the player (sprite) to the top of the wall
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y


    
    

TEMP_WALL_CHANCE = 7
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "player.png"))
        self.load_images()
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        # self.image.fill(WHITE)
        self.rect = self.image.get_rect()
        self.hit_rect = PLAYER_HIT_RECT
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.acc = vec(0,0)
        # animation stuff
        self.last_update = 0
        self.current_frame = 0
        self.dir = "none"
        self.coins = 0
        self.cofric = -0.1
        self.jumping = False
        print('player instantiated')
        print(self.pos)

        self.direction = -1

    def get_keys(self):
        # self.vel = vec(0,0)
        self.dir = "none"
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] or keys[pg.K_a]:
            self.dir = "left"
            self.acc.x = -PLAYER_ACC
        if keys[pg.K_RIGHT] or keys[pg.K_d]:
            self.dir = "right"
            self.acc.x = PLAYER_ACC
        if keys[pg.K_UP] or keys[pg.K_w]:
            self.acc.y = -PLAYER_ACC
        #claude opus 5.5 medium prompt: why does my player glitch when i go diagonally up?
        if keys[pg.K_DOWN] or keys[pg.K_s]:
            self.acc.y = PLAYER_ACC
        # if keys[pg.K_SPACE]:
        #     self.jump()

    #used claude opus 5.5 to help figure out where my bug was before 
    #changing animate as well as helping me write this block below
    def animate(self):
        # use the time element to get now
        # now = pg.time.get_ticks()
        # if now - self.last_update > 150:
        #     self.last_update = now
        #     # use running frames if moving left or right, otherwise standing frame
        #     if self.vel.x != 0:
        #         frames = self.run_frames
        #     else:
        #         frames = self.idle_frames
        #     self.current_frame = (self.current_frame + 1) % len(frames)
        #     bottom = self.rect.bottom
        #     self.image = frames[self.current_frame]
        #     self.image.set_colorkey(BLACK)
        #     self.rect = self.image.get_rect()
        #     self.rect.bottom = bottom

        
        for frame in self.idle_frames + self.run_frames:
            frame.set_colorkey(BLACK)
        now = pg.time.get_ticks()
        if self.dir == "none":
            if now - self.last_update > 100:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                if now - self.last_update > 150:
                    if self.direction == 1:
                     self.image = pg.transform.flip(self.image, True, False)
        elif self.dir == "left":
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
            if now - self.last_update > 150:
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                self.direction = -1
        elif self.dir == "right":
            if now - self.last_update > 1:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.run_frames)
                bottom = self.rect.bottom
                self.image = self.run_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
                new_image = pg.transform.flip(self.image, True, False)
                self.image = new_image
                self.direction = 1


#    goes through multiple pictures of sprite 
   
    
    def load_images(self):
        # standing still: just frame 1
        self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)]
        # running: frame 1 and frame 2
        self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                           self.spritesheet.get_image(32,0,TILESIZE, TILESIZE)]

    def jump(self):
        # jump only if standing on a platform
        self.rect.y += 2
        hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
        self.rect.y -= 2
        if hits and not self.jumping:
            # self.game.jump_sound.play()
            self.jumping = True
            self.vel.y = -PLAYER_JUMP
    
    def is_jumping(self):
        if self.vel.y > 0:
            hits = pg.sprite.spritecollide(self, self.game.all_walls, False)
            if hits:
                self.jumping = False
         
    def update(self):
        self.animate()
        self.is_jumping()
        self.acc = vec(0,PLAYER_GRAV)
        self.get_keys()
        self.acc.x += self.vel.x * PLAYER_FRIC
        self.acc.y += self.vel.y * PLAYER_FRIC
        self.vel += self.acc
        if abs(self.vel.x) < 0.1:
            self.vel.x = 0
        if abs(self.vel.y) < 0.1:
            self.vel.y = 0
        # self.rect.center = self.pos
        self.pos += self.vel + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt + 0.5 * self.acc
        # self.pos += self.vel * self.game.dt
       
        #claude opus 5.5 medium prompt: mobs are pushing player out of map where is this going wrong(pasted in self update)
        # makes player not go through mobs
        # move the player's hit box with its horizontal position
        self.hit_rect.centerx = self.pos.x
        # push player out of mobs after walls
        #so that when player hits wall and mob they cant be pushed
        collide_with_walls(self, self.game.all_mobs, 'x')
        collide_with_walls(self, self.game.all_walls, 'x')
        # move the player's hit box to its vertical position
        self.hit_rect.centery = self.pos.y
        # same order for up/down: mobs first, then walls
        collide_with_walls(self, self.game.all_mobs, 'y')
        if collide_with_walls(self, self.game.all_walls, 'y'):
            # landed on a wall, so the player can jump again
            self.jumping = False
        # line up the player's picture with its hit box
        self.rect.center = self.hit_rect.center
        hits = pg.sprite.spritecollide(self, self.game.all_coins, True)
        if hits:
            for i in range(25):
                p = Particle(self.game, hits[0].pos.x, hits[0].pos.y)
            self.coins += 1
            self.game.score += 1
            if randint(1, 2) == 1:
                self.game.slow_end = pg.time.get_ticks() + 3000
                #claude opus 5.5 medium prompt: i want a random respawn for my coins across the tile map but i dont know how to format it 
                # respawns coin in a random place after player gets one
                    # map itself is 32 tiles wide (0-31) and 24 tall (0-23)
                    # 1-30 and 1-22 keep the coin inside the border
            Coin(self.game, randint(1, 30), randint(1, 22))
                    # 1 in 10 chance to spawn a wall down the whole column of the coin for 5 seconds
            if randint(1, TEMP_WALL_CHANCE) == 1:
                col = int(hits[0].pos.x // TILESIZE)
                for row in range(1, 23):
                    TempWall(self.game, col, row)
                      # if a mob touches the player, reset the score to 0
#death screen
        if pg.sprite.spritecollide(self, self.game.all_mobs, False):
            self.game.score = 0
            self.coins = 0
            self.game.dead = True
            self.game.playing = False

        

class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.image = self.spritesheet.get_image(32,0,TILESIZE, TILESIZE)
        self.rect = self.image.get_rect()
        self.vx, self.vy = 0,0
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y

#used claude opus 5.5 to create the blnking walls to alert player where to move
class TempWall(Wall):
    # blinks for 2 seconds, then is a wall for 5 seconds
    def __init__(self, game, x, y):
        Wall.__init__(self, game, x, y)
        self.wall_image = self.image
        self.image = pg.image.load(path.join(game.img_dir, "warning.png"))
        self.remove(game.all_walls)
        self.start = pg.time.get_ticks()
    

    def update(self):
        temp_wall_time = pg.time.get_ticks() - self.start
        if temp_wall_time > 5000:
            self.kill()
        elif temp_wall_time > 2000:
            self.image = self.wall_image
            self.add(self.game.all_walls)
#For the first 2 seconds it turns the warning picture on and off every 200 milliseconds
        else:
            self.image.set_alpha(255 if temp_wall_time // 200 % 2 == 0 else 0)
        

class Particle(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_particles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/8, TILESIZE/8))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.vel = vec(randint(-180,180),randint(-180,180))
        self.pos = vec(x,y)
        self.speed = .5
        self.countdown = Timer()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)


    def update(self):
        print(self.countdown.get_delta())
        self.pos += self.vel * self.speed * self.game.dt
        if self.countdown.get_delta() > 2:
            self.kill()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y


class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "sprite_sheet.png"))
        self.load_images()
        # self.image = pg.Surface((TILESIZE, TILESIZE))
        # self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        # self.image.fill(RED)
        # pg.draw.circle(self.image, (YELLOW), (16, 16), 16)
        self.rect = self.image.get_rect()
        self.image.set_colorkey(BLACK)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        # self.x = x*TILESIZE
        # self.y = y*TILESIZE
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y
        self.last_update = 0
        self.current_frame = 0
        # print("wall initialized")
        print(self.rect.x)
        print(self.rect.y)
    def load_images(self):
               self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                            ]

    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if now - self.last_update > 350:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.image.set_colorkey(BLACK)
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update(self):
        self.animate()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

    
class Mob(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_mobs
        Sprite.__init__(self, self.groups)
        self.game = game
        self.spritesheet = Spritesheet(path.join(self.game.img_dir, "mob.png"))
        self.load_images()
        self.image = self.spritesheet.get_image(0,0,TILESIZE, TILESIZE)
        self.image.set_colorkey(BLACK)
        self.rect = self.image.get_rect()
        self.speed = 100
        self.vel = vec(0,0)
        self.pos = vec(x*TILESIZE,y*TILESIZE)
        self.x = x*TILESIZE
        self.y = y*TILESIZE
        self.rect.x = self.x
        self.rect.y = self.y
        self.dir = "none"
        self.last_update = 0
        self.current_frame = 0
        #gives each mob their own hit box
        #claude opus 5.5 medium prompt: how should i give each mob a seperate hitbox? (I pasted in mob sprite)
        self.hit_rect = MOB_HIT_RECT.copy()
        print("mob initialized")
    def load_images(self):
                self.idle_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                        ]
                self.run_frames = [self.spritesheet.get_image(0,0,TILESIZE, TILESIZE),
                       ]

    def animate(self):
            # use the time element to get now
            now = pg.time.get_ticks()
            if self.dir == "none":
                if now - self.last_update > 350:
                    self.last_update = now
                    self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                    bottom = self.rect.bottom
                    self.image = self.idle_frames[self.current_frame]
                    self.image.set_colorkey(BLACK)
                    self.rect = self.image.get_rect()
                    self.rect.bottom = bottom
            elif self.dir == "right":
                pass 

    def chase(self, obj):
        if self.pos.x < obj.pos.x:
            self.vel.x = self.speed
            self.dir = "right"
        elif self.pos.x > obj.pos.x:
            self.vel.x = -self.speed
            self.dir = "left"
        else:
            self.vel.x = 0

        if self.pos.y < obj.pos.y:
            self.vel.y = self.speed
        elif self.pos.y > obj.pos.y:
            self.vel.y = -self.speed
        else:
            self.vel.y = 0

    def update(self):
        self.animate()
        self.chase(self.game.player)
        if pg.time.get_ticks() < self.game.slow_end:
            self.vel *= 0.2
        self.rect.center = self.pos
        self.pos += self.vel * self.game.dt
        # keep mobs 5 pixels apart
        #claude opus 5.5 medium prompt: where and how can i add 5 tilesize difference between mobs? (pasted in all of mob)
        for mob in self.game.all_mobs:
            if mob != self:
                dist = self.pos - mob.pos
                if 0 < dist.length() < TILESIZE + 5:
                    self.pos += dist.normalize() * (TILESIZE + 5 - dist.length())
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center