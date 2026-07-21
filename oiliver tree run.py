import pygame  # type: ignore
import sys
import os
import random

pygame.init()

try:
    pygame.mixer.init()
except:
    print("Audio unavailable")

WIDTH, HEIGHT = 1512, 900

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Oliver Tree Run")
clock = pygame.time.Clock()

BASE = os.path.dirname(os.path.abspath(__file__))


# --- LOAD ASSETS ---
def load_image(name, scale=None):
    path = os.path.join(BASE, name)

    try:
        img = pygame.image.load(path).convert_alpha()

        if scale:
            img = pygame.transform.scale(img, scale)

        return img

    except:
        print(f"MISSING IMAGE: {path}")
        return None


bg_img = load_image("background.jpg", (WIDTH, HEIGHT))
player_img = load_image("bird.png", (50, 50))
obstacle_img = load_image("pipe.jpg", (60, 100))


def load_sound(name):
    path = os.path.join(BASE, name)

    if os.path.exists(path):
        return pygame.mixer.Sound(path)

    return None


jump_sound = load_sound("jump.wav")
hit_sound = load_sound("hit.wav")


music = os.path.join(BASE, "Claude's Plan.mp3")

if os.path.exists(music):

    try:
        pygame.mixer.music.load(music)
        pygame.mixer.music.play(-1)

    except:
        pass



# --- PLAYER ---
player_rect = pygame.Rect(100, 300, 50, 50)

player_vel_y = 0

GRAVITY = 1
JUMP = -32

FLAP_COOLDOWN = 700
last_flap = 0



# --- OBSTACLES ---
obstacles = []
spikes = []

OBSTACLE_SPEED = 6

SPAWN_TIME = 2000

SPAWN_EVENT = pygame.USEREVENT + 1

pygame.time.set_timer(SPAWN_EVENT, SPAWN_TIME)
# --- TEXT ---
font = pygame.font.SysFont("Comic Sans MS", 24)

lyrics = """
YOU'RE GONNA FUCKING DIE!
"""

lyrics_text = lyrics.replace("\n", " ")

text_surface = font.render(
    lyrics_text,
    True,
    (0, 0, 0)
)

text_x = WIDTH
text_surface = font.render(
    lyrics.replace("\n", " "),
    True,
    (0, 0, 0)
)
lyrics_text = "   ".join(lyrics)

text_surface = font.render(
    lyrics_text,
    True,
    (0, 0, 0)
)

text_x = WIDTH



# --- GAME STATE ---
score = 0
best_score = 0

game_over = False

GROUND_Y = HEIGHT - 50



# --- FUNCTIONS ---
def spawn_obstacle():

    rect = pygame.Rect(
        WIDTH,
        HEIGHT - 100,
        60,
        100
    )

    obstacles.append(rect)



def spawn_spike():

    rect = pygame.Rect(
        WIDTH,
        GROUND_Y - 40,
        40,
        40
    )

    spikes.append(rect)



# --- MAIN LOOP ---
while True:

    now = pygame.time.get_ticks()


    for event in pygame.event.get():


        if event.type == pygame.QUIT:

            pygame.quit()
            sys.exit()



        if event.type == SPAWN_EVENT and not game_over:

            spawn_obstacle()

            if random.randint(0, 2) == 0:

                spawn_spike()



        if event.type == pygame.KEYDOWN:


            if event.key == pygame.K_SPACE:


                if not game_over:

                    if now - last_flap >= FLAP_COOLDOWN:

                        player_vel_y = JUMP

                        last_flap = now

                        if jump_sound:
                            jump_sound.play()


                else:

                    obstacles.clear()
                    spikes.clear()

                    player_rect.y = 300
                    player_vel_y = 0

                    OBSTACLE_SPEED = 6

                    score = 0

                    game_over = False

                    text_x = WIDTH




    if not game_over:


        # gravity

        player_vel_y += GRAVITY

        player_rect.y += player_vel_y


        if player_rect.bottom >= GROUND_Y:

            player_rect.bottom = GROUND_Y

            player_vel_y = 0



        # move obstacles

        for obs in obstacles:

            obs.x -= OBSTACLE_SPEED


        obstacles = [
            o for o in obstacles
            if o.right > 0
        ]



        # move spikes

        for spike in spikes:

            spike.x -= OBSTACLE_SPEED


        spikes = [
            s for s in spikes
            if s.right > 0
        ]



        # collision

        for obs in obstacles:

            if player_rect.colliderect(obs):

                game_over = True

                best_score = max(score, best_score)

                if hit_sound:
                    hit_sound.play()



        for spike in spikes:

            if player_rect.colliderect(spike):

                game_over = True

                best_score = max(score, best_score)

                if hit_sound:
                    hit_sound.play()



        # score

        score += 1


        if score % 200 == 0:

            OBSTACLE_SPEED += 1



        # scrolling text

        text_x -= 2


        if text_x < -text_surface.get_width():

            text_x = WIDTH





    # --- DRAW ---

    if bg_img:

        screen.blit(bg_img, (0,0))

    else:

        screen.fill((255,255,255))



    screen.blit(
        text_surface,
        (text_x,10)
    )



    pygame.draw.rect(
        screen,
        (0,0,0),
        (0,GROUND_Y,WIDTH,50)
    )



    if player_img:

        screen.blit(
            player_img,
            player_rect
        )

    else:

        pygame.draw.rect(
            screen,
            (200,0,0),
            player_rect
        )



    for obs in obstacles:

        if obstacle_img:

            screen.blit(
                obstacle_img,
                obs
            )

        else:

            pygame.draw.rect(
                screen,
                (0,0,0),
                obs
            )



    score_text = font.render(
        f"Aircraft Crashes Avoided: {score}   "
        f"Aircraft flights survived: {best_score}",
        True,
        (255,0,0)
    )

    screen.blit(
        score_text,
        (20,50)
    )



    if game_over:

        over_text = font.render(
            "YOU FUCKING DIED IN A HELICOPTER CRASH XD SAY HI TO YOU'RE NEW FANS! (larpers)",
            True,
            (0,0,0)
        )

        screen.blit(
            over_text,
            (WIDTH//2 - 300, HEIGHT//2)
        )



    pygame.display.flip()

    clock.tick(240)