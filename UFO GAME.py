# UFO game adapted from Flappy by Free Python Games.

from random import Random, randrange
from turtle import *

from freegames import vector


# Store the UFO's position and the current run's state.
bird = vector(0, 0)
vertical_speed = 0
started = False
game_over = False
score = 0
high_score = 0
energy = 10
shield_active = False

# Store the positions of objects currently in play.
balls = []
coins = []
shooting_stars = []

def add_score(points):
    """Increase the current score and update the high score."""
    global score, high_score
    score += points
    high_score = max(high_score, score)

def add_energy(amount):
    global energy
    energy += amount

def spend_energy(spent_amount):
    global energy
    if energy >= spent_amount:
        energy = energy - spent_amount
        return True
    if energy < spent_amount:
        return False

def activate_shield():
    global shield_active
    if started:
        if not game_over:
            if not shield_active and spend_energy(3) == True:
                    shield_active = True

def tap(x=None, y=None):
    """Start, boost, or retry using the mouse or keyboard."""
    global vertical_speed, started, game_over, score, energy, shield_active

    if game_over:
        # Clear the old run while keeping the session's high score.
        bird.x = 0
        bird.y = 0
        balls.clear()
        coins.clear()
        shooting_stars.clear()
        score = 0
        energy = 10
        game_over = False
        started = False
        shield_active = 0

    # Give the UFO the same upward boost for each input.
    vertical_speed = 5.5

    # Start the timer loop only on the first input of a run.
    if not started:
        started = True
        move()


def inside(point):
    """Return True if the point is within the play area."""
    # A point exactly on a boundary counts as outside.
    return -200 < point.x < 200 and -200 < point.y < 200


def draw_space_background():
    """Draw a stationary star field behind the game."""
    bgcolor("#080f24")

    # Use a separate Turtle so clearing each frame leaves the stars visible.
    stars = Turtle()
    stars.hideturtle()
    stars.penup()

    # A separate random generator keeps the star pattern consistent.
    star_random = Random(7)

    for _ in range(55):
        x = star_random.randint(-195, 195)
        y = star_random.randint(-195, 195)
        stars.goto(x, y)
        stars.dot(star_random.choice([2, 2, 3]), "#7f98bc")


def draw(alive):
    """Draw the play area, objects, and on-screen text."""
    # Erase the previous frame before drawing objects in their new positions.
    clear()

    # Mark the top and bottom of the play area.
    pencolor("lightgray")
    pensize(2)

    for y in (200, -200):
        penup()
        goto(-200, y)
        pendown()
        goto(200, y)

    penup()

    # Draw a protective ring around the UFO.
    if shield_active and alive:
        penup()
        goto(bird.x, bird.y - 16)
        setheading(0)
        pencolor("#6ee7ff")
        pensize(2)
        pendown()
        circle(16)
        penup()

    # Turn the cockpit red when the run ends.
    goto(bird.x, bird.y + 4)
    dot(10, "#6ee7ff" if alive else "#ff6677")

    # Draw the UFO's hull across the bottom of the cockpit.
    goto(bird.x - 10, bird.y)
    color("#8298ad", "#c8d8e8")
    begin_fill()
    pendown()
    goto(bird.x + 10, bird.y)
    goto(bird.x + 6, bird.y - 4)
    goto(bird.x - 6, bird.y - 4)
    goto(bird.x - 10, bird.y)
    end_fill()
    penup()

    # Add a lighter patch and two craters to each regular meteor.
    for ball in balls:
        goto(ball.x, ball.y)
        dot(20, "#8b776d")
        goto(ball.x - 3, ball.y + 3)
        dot(9, "#b09a8a")
        goto(ball.x + 3, ball.y + 2)
        dot(5, "#4d3f3b")
        goto(ball.x - 3, ball.y - 4)
        dot(4, "#5e4d46")

    # Draw each shooting star's orange trail behind its bright head.
    for star in shooting_stars:
        goto(star.x + 36, star.y)
        dot(4, "#a63d12")
        goto(star.x + 25, star.y)
        dot(7, "#ff681f")
        goto(star.x + 14, star.y)
        dot(12, "#ffb347")
        goto(star.x, star.y)
        dot(20, "#fff4dc")

    # Give each coin a dark rim, a bright face, and a center mark.
    for coin in coins:
        goto(coin.x, coin.y)
        dot(24, "#a86a00")
        dot(19, "#ffd448")

        pencolor("#a86a00")
        pensize(2)
        goto(coin.x, coin.y - 4)
        pendown()
        goto(coin.x, coin.y + 4)
        penup()

    # Display the scores above the play area.
    pencolor("white")
    goto(0, 215)
    score_text = "Score: " + str(score) + "    Best: " + str(high_score)
    write(score_text, align="center", font=("Arial", 16, "bold"))

    # Display the current energy.
    pencolor("#ffd448")
    goto(-185, -225)
    write(
        "Energy: " + str(energy),
        align="left",
        font=("Arial", 12, "bold")
    )

    # Display the current shield status.
    goto(185, -225)

    if shield_active:
        pencolor("#6ee7ff")
        shield_text = "Shield: ACTIVE"
    else:
        pencolor("lightgray")
        shield_text = "Shield: OFF"

    write(
        shield_text,
        align="right",
        font=("Arial", 12, "bold")
    )

    # Display the shield activation instruction.
    pencolor("lightgray")
    goto(0, -242)
    write(
        "Press E to activate shield (3 Energy)",
        align="center",
        font=("Arial", 10, "normal")
    )

    # Show instructions before the first run or after a crash.
    if not started:
        goto(0, 90)
        write("UFO GAME", align="center", font=("Arial", 26, "bold"))
        goto(0, 55)
        write("Click, Space, or Up Arrow to start and fly",
              align="center", font=("Arial", 13, "normal"))
        goto(0, 28)
        write("Dodge meteors and shooting stars",
              align="center", font=("Arial", 12, "normal"))
        goto(0, 4)
        write("Pass an obstacle: +1    Collect a coin: +5",
              align="center", font=("Arial", 12, "normal"))
        goto(0, -20)
        write(
            "Collect a coin to gain 1 Energy",
            align="center",
            font=("Arial", 11, "normal")
        )
        goto(0, -44)
        write(
            "Press E to activate a shield (3 Energy)",
            align="center",
            font=("Arial", 11, "normal")
        )
    elif not alive:
        goto(0, 60)
        write("Game over", align="center", font=("Arial", 24, "bold"))
        goto(0, 30)
        write("Click, Space, or Up Arrow to retry",
              align="center", font=("Arial", 14, "normal"))

    # Show the completed frame once everything has been drawn.
    update()


def spawn_spot_is_clear(position):
    """Return True if the spawn spot is clear of other objects."""
    # Leave at least 26 units between object centers at spawn.
    for obj in balls + shooting_stars + coins:
        if abs(position - obj) < 26:
            return False

    return True


def move():
    """Update movement, scoring, and collisions for one frame."""
    global vertical_speed, score, game_over, high_score, shield_active

    # Move the UFO using its current speed, then apply gravity.
    bird.y += vertical_speed
    vertical_speed -= 0.45

    # Regular meteors gain 0.5 units of speed every 50 points.
    ball_speed = 3 + (score // 50) * 0.5

    for ball in balls:
        previous_x = ball.x
        ball.x -= ball_speed

        # Award one point when the meteor crosses behind the UFO.
        if previous_x > bird.x - 15 >= ball.x:
            add_score(1)

    # Shooting stars get faster and more frequent as the score rises.
    level = score // 50
    star_speed = ball_speed * 1.8 + level * 0.5
    star_spawn_range = max(50, 160 - level * 20)

    if randrange(star_spawn_range) == 0:
        star = vector(199, randrange(-150, 151))
        if spawn_spot_is_clear(star):
            shooting_stars.append(star)

    # Iterate over a copy so off-screen stars can be removed safely.
    for star in shooting_stars[:]:
        previous_x = star.x
        star.x -= star_speed

        if previous_x > bird.x - 15 >= star.x:
            add_score(1)

        if not inside(star):
            shooting_stars.remove(star)

    # Try to spawn a regular meteor or a coin near the right edge.
    if randrange(12) == 0:
        ball = vector(199, randrange(-199, 199))
        if spawn_spot_is_clear(ball):
            balls.append(ball)

    if randrange(160) == 0:
        coin = vector(199, randrange(-150, 151))
        if spawn_spot_is_clear(coin):
            coins.append(coin)

    # Collected coins give five points and disappear.
    for coin in coins[:]:
        coin.x -= ball_speed

        if abs(coin - bird) < 17:
            coins.remove(coin)
            add_score(5)
            add_energy(1)
        elif not inside(coin):
            coins.remove(coin)

    # The oldest regular meteors are at the front of the list.
    while balls and not inside(balls[0]):
        balls.pop(0)

    # End the run if the UFO leaves the play area or hits an obstacle.
    if not inside(bird):
        game_over = True
        draw(False)
        return

    # Check for collisions with meteors and shooting stars.
    for obstacle_list in (balls, shooting_stars):
        for obstacle in obstacle_list[:]:
            if abs(obstacle - bird) < 15:

                # Consume the shield and remove the obstacle.
                if shield_active:
                    shield_active = False
                    obstacle_list.remove(obstacle)

                # End the game if no shield is available.
                else:
                    game_over = True
                    draw(False)
                    return

    # Draw the frame and schedule another update.
    draw(True)
    ontimer(move, 20)


setup(420, 500, 370, 0)
hideturtle()
penup()
tracer(False)

draw_space_background()

# Use the same function for clicks, Space, and Up Arrow.
onscreenclick(tap)
onkey(tap, "space")
onkey(tap, "Up")
onkey(activate_shield, "e")
listen()

# Show the start screen and wait for the player's first input.
draw(True)
done()