import pygame
import sys
import random
from PIL import Image, ImageDraw
import json
import os
import time

# -----------------------------
# Function to generate scenic background
# -----------------------------
def generate_scenic_background(filename, width, height):
    img = Image.new("RGB", (width, height), (135, 206, 235))  # sky blue
    draw = ImageDraw.Draw(img)

    # Mountains
    mountain_colors = [(34, 139, 34), (0, 100, 0), (85, 107, 47)]
    peaks = [(0, height//2 + 50), (width//4, height//4), 
             (width//2, height//2 + 50), (3*width//4, height//4), (width, height//2 + 50)]
    for i in range(len(peaks)-2):
        draw.polygon([peaks[i], peaks[i+1], peaks[i+2]], fill=mountain_colors[i % len(mountain_colors)])

    # River
    draw.rectangle([0, height*0.7, width, height], fill=(30, 144, 255))  # river blue

    # Grass/ground
    draw.rectangle([0, height*0.85, width, height], fill=(34, 139, 34))

    img.save(filename)

# -----------------------------
# Scoreboard Utilities
# -----------------------------
SCOREBOARD_FILE = "scoreboard.json"

def load_scoreboard():
    if os.path.exists(SCOREBOARD_FILE):
        with open(SCOREBOARD_FILE, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

def save_scoreboard(scoreboard):
    with open(SCOREBOARD_FILE, "w") as f:
        json.dump(scoreboard, f)

def add_score(username, score):
    scoreboard = load_scoreboard()
    scoreboard.append({"user": username, "score": score})
    scoreboard = sorted(scoreboard, key=lambda x: x["score"], reverse=True)[:10]  # Keep top 10
    save_scoreboard(scoreboard)
    return scoreboard

def render_scoreboard(surface, scoreboard, font, x, y):
    title = font.render("🏆 Scoreboard (Top 10)", True, (0,0,0))
    surface.blit(title, (x, y))
    for idx, entry in enumerate(scoreboard):
        line = font.render(f"{idx+1}. {entry['user']}: {entry['score']}", True, (0,0,0))
        surface.blit(line, (x, y + (idx+1)*40))

# -----------------------------
# Welcome/Title Screen
# -----------------------------
def show_welcome_screen(screen, font, WIDTH, HEIGHT):
    running = True
    big_font = pygame.font.SysFont("Arial Rounded MT Bold", int(WIDTH * 0.08), bold=True)
    small_font = pygame.font.SysFont("Arial", int(WIDTH * 0.035))
    bird_color = (255, 219, 77)
    bird_outline = (220, 170, 20)

    while running:
        # Gradient background
        for y in range(HEIGHT):
            color = (
                int(135 + (255-135)*y/HEIGHT),
                int(206 + (255-206)*y/HEIGHT),
                int(235 + (255-235)*y/HEIGHT)
            )
            pygame.draw.line(screen, color, (0, y), (WIDTH, y))
        # Ground
        pygame.draw.rect(screen, (34, 139, 34), [0, int(HEIGHT*0.85), WIDTH, int(HEIGHT*0.15)])

        # Project Title
        title = big_font.render("Flappy Bird Game", True, (0, 102, 204))
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//3))
        screen.blit(title, title_rect)

        # Cute bird icon (simple circle)
        bird_x, bird_y = WIDTH//2, HEIGHT//2 - 40
        pygame.draw.circle(screen, bird_color, (bird_x, bird_y), int(WIDTH*0.035))
        pygame.draw.circle(screen, bird_outline, (bird_x, bird_y), int(WIDTH*0.035), 4)
        # Bird wing
        pygame.draw.ellipse(screen, (255, 255, 255), (bird_x-15, bird_y, 20, 10))

        # Subtitle
        subtitle = small_font.render("Press Enter to start", True, (30,30,30))
        sub_rect = subtitle.get_rect(center=(WIDTH//2, HEIGHT//2 + 60))
        screen.blit(subtitle, sub_rect)

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                running = False

# -----------------------------
# Username Input Screen
# -----------------------------
def get_username(screen, font, WIDTH, HEIGHT):
    username = ""
    input_active = True
    big_font = pygame.font.SysFont("Arial Rounded MT Bold", int(WIDTH * 0.06), bold=True)
    panel_rect = pygame.Rect(WIDTH//2-350, HEIGHT//2-100, 700, 250)
    while input_active:
        screen.fill((200, 220, 255))
        # Panel
        pygame.draw.rect(screen, (255,255,255), panel_rect, border_radius=30)
        pygame.draw.rect(screen, (0,102,204), panel_rect, 4, border_radius=30)
        # Title
        title = big_font.render("Flappy Bird Game", True, (0, 102, 204))
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 70))
        screen.blit(title, title_rect)
        # Prompt
        prompt = font.render("Enter your name and press ENTER:", True, (0,0,0))
        rect = prompt.get_rect(center=(WIDTH//2, HEIGHT//2 - 10))
        screen.blit(prompt, rect)
        # User input
        user_text = font.render(username + "|", True, (20,20,20))
        user_rect = user_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 40))
        screen.blit(user_text, user_rect)
        # Hint
        hint_font = pygame.font.SysFont("Arial", int(WIDTH * 0.018))
        hint = hint_font.render("Max 12 chars. ESC to quit.", True, (80,80,80))
        hint_rect = hint.get_rect(center=(WIDTH//2, HEIGHT//2 + 100))
        screen.blit(hint, hint_rect)

        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and username.strip():
                    input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                elif len(username) < 12 and event.unicode.isprintable():
                    username += event.unicode
    return username.strip()

# -----------------------------
# Get Ready Countdown Screen
# -----------------------------
def show_get_ready(screen, font, WIDTH, HEIGHT, username):
    countdown_secs = 3
    start_time = time.time()
    big_font = pygame.font.SysFont("Arial Rounded MT Bold", int(WIDTH * 0.06), bold=True)
    while True:
        elapsed = int(time.time() - start_time)
        count = countdown_secs - elapsed
        if count <= 0:
            break
        screen.fill((200, 220, 255))
        # Title
        title = big_font.render("Flappy Bird Game", True, (0,102,204))
        title_rect = title.get_rect(center=(WIDTH//2, HEIGHT//2 - 120))
        screen.blit(title, title_rect)
        greet = font.render(f"Welcome, {username}!", True, (0,0,0))
        ready = font.render("Get Ready!", True, (0,0,0))
        countdown = font.render(f"Game starts in {count}...", True, (255,0,0))
        screen.blit(greet, (WIDTH//2 - greet.get_width()//2, HEIGHT//2 - 60))
        screen.blit(ready, (WIDTH//2 - ready.get_width()//2, HEIGHT//2))
        screen.blit(countdown, (WIDTH//2 - countdown.get_width()//2, HEIGHT//2 + 70))
        pygame.display.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                 




                 
                pygame.quit()
                sys.exit()
        time.sleep(0.03)

# -----------------------------
# Main Game
# -----------------------------
def main():
    pygame.init()
    pygame.mixer.init()

    # Fullscreen
    info = pygame.display.Info()
    WIDTH, HEIGHT = info.current_w, info.current_h
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
    pygame.display.set_caption("Flappy Bird Game")

    # Clock
    clock = pygame.time.Clock()
    FPS = 60

    # Generate & Load Background
    os.makedirs("assets", exist_ok=True)
    generate_scenic_background("assets/background-mountains.png", WIDTH, HEIGHT)
    bg_img = pygame.image.load("assets/background-mountains.png").convert()
    bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))

    # Load other assets
    ground_height = int(HEIGHT * 0.15)
    ground_img = pygame.image.load("assets/base.png").convert()
    ground_img = pygame.transform.scale(ground_img, (WIDTH, ground_height))

    bird_img = pygame.image.load("assets/yellowbird-downflap.png").convert_alpha()
    bird_img = pygame.transform.scale(bird_img, (int(WIDTH * 0.05), int(HEIGHT * 0.08)))

    game_over_img = pygame.image.load("assets/gameover.png").convert_alpha()
    game_over_img = pygame.transform.scale(game_over_img, (int(WIDTH * 0.5), int(HEIGHT * 0.1)))

    pipe_width = int(WIDTH * 0.07)
    pipe_height = int(HEIGHT * 0.7)
    pipe_gap = int(HEIGHT * 0.35)  # Increased pipe gap (was 0.25)
    pipe_img = pygame.image.load("assets/pipe-green.png").convert_alpha()
    pipe_img = pygame.transform.scale(pipe_img, (pipe_width, pipe_height))

    # Sounds
    try:
        pygame.mixer.music.load("assets/background.mp3")
        pygame.mixer.music.play(-1)
        pygame.mixer.music.set_volume(0.5)

        flap_sound = pygame.mixer.Sound("assets/wing.wav")
        hit_sound = pygame.mixer.Sound("assets/hit.ogg")
        point_sound = pygame.mixer.Sound("assets/point.ogg")
        die_sound = pygame.mixer.Sound("assets/die.wav")
        swoosh_sound = pygame.mixer.Sound("assets/swoosh.ogg")
    except:
        print("⚠️ Sound files missing, audio disabled.")
        flap_sound = hit_sound = point_sound = die_sound = swoosh_sound = None

    # Fonts
    font = pygame.font.SysFont("Arial", int(WIDTH * 0.04))
    small_font = pygame.font.SysFont("Arial", int(WIDTH * 0.03))
    button_font = pygame.font.SysFont("Arial Rounded MT Bold", int(WIDTH * 0.035), bold=True)

    while True:
        # 0. Show welcome/title screen first
        show_welcome_screen(screen, font, WIDTH, HEIGHT)

        # 1. Username input
        username = get_username(screen, font, WIDTH, HEIGHT)

        # 2. Get Ready countdown screen for 5 seconds
        show_get_ready(screen, font, WIDTH, HEIGHT, username)

        # 3. Game Variables
        ground_x = 0
        GROUND_SPEED = 5

        bird = pygame.Rect(WIDTH // 6, HEIGHT // 2, bird_img.get_width(), bird_img.get_height())
        gravity = 0.6
        bird_movement = 0

        pipe_list = []
        SPAWNPIPE = pygame.USEREVENT
        pygame.time.set_timer(SPAWNPIPE, 1500)

        score = 0
        passed_pipes = []

        # 4. Game Loop
        running = True
        game_active = True

        while running:
            screen.blit(bg_img, (0, 0))

            # Event Handling
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE and game_active:
                        bird_movement = -10
                        if flap_sound: flap_sound.play()
                    if event.key == pygame.K_SPACE and not game_active:
                        running = False  # restart with new username
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                if event.type == SPAWNPIPE and game_active:
                    random_pipe_height = random.randint(int(HEIGHT * 0.3), int(HEIGHT * 0.7))
                    bottom_pipe = pipe_img.get_rect(midtop=(WIDTH + 50, random_pipe_height))
                    top_pipe = pipe_img.get_rect(midbottom=(WIDTH + 50, random_pipe_height - pipe_gap))
                    pipe_list.extend([bottom_pipe, top_pipe])

            if game_active:
                bird_movement += gravity
                bird.y += bird_movement
                screen.blit(bird_img, bird)

                # Move pipes
                pipe_list = [pipe.move(-5, 0) for pipe in pipe_list if pipe.x > -100]
                for pipe in pipe_list:
                    if pipe.bottom >= HEIGHT - ground_height:  # bottom pipe
                        screen.blit(pipe_img, pipe)
                    else:
                        flipped_pipe = pygame.transform.flip(pipe_img, False, True)
                        screen.blit(flipped_pipe, pipe)

                # Collision
                hit = False
                for pipe in pipe_list:
                    if bird.colliderect(pipe):
                        hit = True
                if bird.top <= 0 or bird.bottom >= HEIGHT - ground_height:
                    hit = True
                if hit:
                    if hit_sound: hit_sound.play()
                    if die_sound: die_sound.play()
                    game_active = False
                    # Save score if game over
                    scoreboard = add_score(username, score)
                else:
                    # Score: Increment when bird passes a pipe
                    for pipe in pipe_list:
                        if pipe.bottom >= HEIGHT - ground_height:  # bottom pipe
                            if pipe not in passed_pipes and pipe.right < bird.left:
                                score += 1
                                passed_pipes.append(pipe)
                                if point_sound: point_sound.play()
                # Display score
                score_text = font.render(f"Score: {score}", True, (0,0,0))
                screen.blit(score_text, (20, 20))
            else:
                # Game Over
                screen.blit(game_over_img, (WIDTH // 2 - game_over_img.get_width() // 2, HEIGHT // 2 - 100))
                score_text = font.render(f"Score: {score}", True, (0,0,0))
                screen.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, HEIGHT // 2))
                # Show scoreboard
                scoreboard = load_scoreboard()
                render_scoreboard(screen, scoreboard, small_font, WIDTH//2 - 200, HEIGHT//2 + 60)

                # Label "Restart"
                restart_label = button_font.render("Restart", True, (255, 219, 77))
                restart_label_rect = restart_label.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 400))
                screen.blit(restart_label, restart_label_rect)
                
                # Also allow SPACE to restart, ESC to quit
                restart_text = small_font.render("Press SPACE to restart with a new name, ESC to quit.", True, (0,0,0))
                screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 430))

                # Mouse click on "Restart" label area
                mouse = pygame.mouse.get_pos()
                click = pygame.mouse.get_pressed()
                if restart_label_rect.collidepoint(mouse) and click[0]:
                    # Wait until mouse released to avoid accidental instant-restart
                    while pygame.mouse.get_pressed()[0]:
                        pygame.event.pump()
                        clock.tick(30)
                    running = False

            # Ground scrolling
            ground_x -= GROUND_SPEED
            if ground_x <= -WIDTH:
                ground_x = 0
            screen.blit(ground_img, (ground_x, HEIGHT - ground_height))
            screen.blit(ground_img, (ground_x + WIDTH, HEIGHT - ground_height))

            pygame.display.update()
            clock.tick(FPS)

if __name__ == "__main__":
    main()