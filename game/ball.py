# game/ball.py
import pygame
import random
import math

WHITE = (255, 255, 255)

class Ball:
    def __init__(self, x, y, radius, speed, width, height):
        self.x = x
        self.y = y
        self.radius = radius
        # speed is a scalar; start in a random direction
        self.speed_x = random.choice([-speed, speed])
        self.speed_y = random.choice([-speed, speed])
        self.width = width
        self.height = height

    # convenience
    @property
    def pos(self):
        return (self.x, self.y)

    def rect(self):
        return pygame.Rect(int(self.x - self.radius),
                           int(self.y - self.radius),
                           self.radius * 2, self.radius * 2)

    def move(self):
        """move with wall bounces (no paddle logic here)."""
        prev_x, prev_y = self.x, self.y
        self.x += self.speed_x
        self.y += self.speed_y

        # top/bottom walls
        if self.y - self.radius <= 0:
            self.y = self.radius
            self.speed_y *= -1
        elif self.y + self.radius >= self.height:
            self.y = self.height - self.radius
            self.speed_y *= -1

        # we do NOT handle left/right scoring here (engine does)

    def sweep_collide_paddles(self, player_rect: pygame.Rect, ai_rect: pygame.Rect, hit_callback=None):
        """
        Prevent tunneling at high speed: test the travel segment against both paddles.
        If we intersect, place ball at the contact edge and reflect X velocity.
        """
        # travel line of ball center this frame
        start = (self.x - self.speed_x, self.y - self.speed_y)
        end   = (self.x, self.y)

        # expand paddles horizontally so the circle is approximated
        inflate = self.radius
        pr = player_rect.inflate(inflate*2, 0)
        ar = ai_rect.inflate(inflate*2, 0)

        hit = False
        # check vs player
        if pr.clipline(start, end):
            # place ball just to the right of the paddle edge
            self.x = pr.right + self.radius + 0.1
            self.speed_x = abs(self.speed_x)  # reflect toward right
            hit = True

        # check vs ai
        elif ar.clipline(start, end):
            # place ball just to the left of the paddle edge
            self.x = ar.left - self.radius - 0.1
            self.speed_x = -abs(self.speed_x)  # reflect toward left
            hit = True

        if hit and hit_callback:
            hit_callback()

    def reset(self):
        self.x = self.width // 2
        self.y = self.height // 2
        # randomize new serve direction
        speed = abs(self.speed_x)  # keep current magnitude
        if speed < 4:  # in case it slowed down earlier
            speed = 7
        self.speed_x = random.choice([-speed, speed])
        self.speed_y = random.choice([-speed, speed])
