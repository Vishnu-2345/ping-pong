import pygame
from .paddle import Paddle
from .ball import Ball

WHITE = (255, 255, 255)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # --- Objects ---
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # --- Scores ---
        self.player_score = 0
        self.ai_score = 0
        self.target_score = 5  # Game-over limit

        # --- Fonts ---
        self.font = pygame.font.SysFont("Arial", 30)

        # --- Sounds (safe load) ---
        try:
            pygame.mixer.init()
            self.hit_sound = pygame.mixer.Sound("game/hit.wav")
            self.wall_sound = pygame.mixer.Sound("game/wall.wav")
            self.score_sound = pygame.mixer.Sound("game/score.wav")
        except Exception:
            # fallback dummy objects so .play() never crashes
            class _Noop:
                def play(self): pass
            self.hit_sound = self.wall_sound = self.score_sound = _Noop()

    # ----------------------------------------------------------------------

    def on_paddle_hit(self):
        """Speed up ball slightly + play hit sound"""
        self.hit_sound.play()
        self.ball.speed_x *= 1.03
        self.ball.speed_y *= 1.03

    # ----------------------------------------------------------------------

    def update(self):
        """Handles all movement and collisions."""
        prev_vy = self.ball.speed_y
        self.ball.move()

        # wall bounce sound
        if self.ball.speed_y != prev_vy:
            self.wall_sound.play()

        # paddle collisions (uses sweep check in Ball)
        self.ball.sweep_collide_paddles(self.player.rect(), self.ai.rect(),
                                        hit_callback=lambda: self.on_paddle_hit())

        # scoring
        if self.ball.x <= 0:
            self.ai_score += 1
            self.score_sound.play()
            pygame.time.delay(400)
            self.ball.reset()
        elif self.ball.x >= self.width:
            self.player_score += 1
            self.score_sound.play()
            pygame.time.delay(400)
            self.ball.reset()

        # simple AI tracking (for 1-player mode)
        self.ai.auto_track(self.ball, self.height)

        # paddle bounds
        self.player.y = max(0, min(self.player.y, self.height - self.player.height))
        self.ai.y = max(0, min(self.ai.y, self.height - self.ai.height))

    # ----------------------------------------------------------------------

    def check_game_over(self, screen):
        """Display winner banner when target score reached."""
        winner = None
        if self.player_score >= self.target_score:
            winner = "Player"
        elif self.ai_score >= self.target_score:
            winner = "AI"

        if winner:
            msg = f"{winner} Wins!"
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            text = self.font.render(msg, True, WHITE)
            screen.blit(text, (self.width // 2 - text.get_width() // 2,
                               self.height // 3))
            pygame.display.flip()
            return True
        return False

    # ----------------------------------------------------------------------

    def render(self, screen):
        """Draw everything each frame."""
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0),
                           (self.width // 2, self.height))

        # draw scores
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))
