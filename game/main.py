import pygame
from game.game_engine import GameEngine  # Import the game engine class

# Initialize pygame
pygame.init()

# --- Screen setup ---
WIDTH, HEIGHT = 800, 600
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ping Pong - Pygame Version")

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# --- Clock ---
clock = pygame.time.Clock()
FPS = 60

# --- Create Game Engine ---
engine = GameEngine(WIDTH, HEIGHT)


# --------------------------------------------------------------------------
# 🎮 Replay Menu (Best of 3 / 5 / 7 or Exit)
# --------------------------------------------------------------------------
def show_replay_menu(screen, engine):
    """Display replay options and wait for user input."""
    font = pygame.font.SysFont("Arial", 28)
    screen.fill(BLACK)

    lines = [
        "Game Over!",
        "Press 3 for Best of 3",
        "Press 5 for Best of 5",
        "Press 7 for Best of 7",
        "Press ESC to Exit",
    ]
    y = HEIGHT // 3
    for line in lines:
        text = font.render(line, True, WHITE)
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, y))
        y += 48
    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "exit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "exit"
                if event.key == pygame.K_3:
                    engine.target_score = 2
                    engine.player_score = engine.ai_score = 0
                    engine.ball.reset()
                    return "play"
                if event.key == pygame.K_5:
                    engine.target_score = 3
                    engine.player_score = engine.ai_score = 0
                    engine.ball.reset()
                    return "play"
                if event.key == pygame.K_7:
                    engine.target_score = 4
                    engine.player_score = engine.ai_score = 0
                    engine.ball.reset()
                    return "play"


# --------------------------------------------------------------------------
# 🧠 Main Game Loop
# --------------------------------------------------------------------------
def main():
    running = True
    MOVE_SPEED = 10

    while running:
        SCREEN.fill(BLACK)

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # --- Player Input (W/S for left, ↑/↓ for right) ---
        keys = pygame.key.get_pressed()

        # Left paddle (Player 1)
        if keys[pygame.K_w]:
            engine.player.move(-MOVE_SPEED, HEIGHT)
        if keys[pygame.K_s]:
            engine.player.move(MOVE_SPEED, HEIGHT)

        # Right paddle (Player 2 manual)
        if keys[pygame.K_UP]:
            engine.ai.move(-MOVE_SPEED, HEIGHT)
        if keys[pygame.K_DOWN]:
            engine.ai.move(MOVE_SPEED, HEIGHT)

        # --- Ball Movement, Collision, and Scoring ---
        prev_vy = engine.ball.speed_y
        engine.ball.move()

        # Play wall sound if direction flips vertically
        if engine.ball.speed_y != prev_vy:
            engine.wall_sound.play()

        # Paddle hit collision (uses sweep logic)
        engine.ball.sweep_collide_paddles(
            engine.player.rect(),
            engine.ai.rect(),
            hit_callback=lambda: engine.on_paddle_hit()
        )

        # Score check
        if engine.ball.x <= 0:
            engine.ai_score += 1
            engine.score_sound.play()
            pygame.time.delay(400)
            engine.ball.reset()
        elif engine.ball.x >= WIDTH:
            engine.player_score += 1
            engine.score_sound.play()
            pygame.time.delay(400)
            engine.ball.reset()

        # --- Rendering ---
        engine.render(SCREEN)

        # --- Game Over Check ---
        if engine.check_game_over(SCREEN):
            pygame.time.delay(1200)
            mode = show_replay_menu(SCREEN, engine)
            if mode == "exit":
                break

        # --- Refresh Screen ---
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


# --------------------------------------------------------------------------
if __name__ == "__main__":
    main()
