# UFO game adapted from Flappy by Free Python Games.

from math import sin
from random import Random, randrange
from turtle import *

from freegames import vector


# Store the UFO's position and the current run's state.
bird = vector(0, 0)
vertical_speed = 0
started = False
paused = False
game_over = False
score = 0
energy = 10
shield_active = False
high_score = 0

# Meteors store their position and diameter. Drones and mines store
# their type, position, and starting height.
balls = []
coins = []
shooting_stars = []
special_obstacles = []

# Store the countdown and height of the next shooting-star warning.
star_warning_frames = 0
star_warning_y = 0


def tap(x=None, y=None):
    """Start, boost, or retry using the mouse or keyboard."""
    global vertical_speed, started, game_over, score
    global star_warning_frames, energy, shield_active

    if paused:
        return

    if game_over:
        # Reset the run while keeping the session's best score.
        bird.x = 0
        bird.y = 0
        balls.clear()
        coins.clear()
        shooting_stars.clear()
        special_obstacles.clear()
        score = 0
        energy = 10
        shield_active = False
        star_warning_frames = 0
        game_over = False
        started = False

    vertical_speed = 7.0

    # Start the timer loop only on the first input of a run.
    if not started:
        started = True
        move()


def activate_shield():
    """Spend three energy to arm a shield during an active run."""
    global energy, shield_active

    if started and not paused and not game_over and not shield_active and energy >= 3:
        energy -= 3
        shield_active = True


def inside(point):
    """Check whether a point is strictly inside the play area."""
    return -200 < point.x < 200 and -200 < point.y < 200


def draw_space_background():
    """Draw a stationary star field behind the game."""
    bgcolor("#080f24")

    # A separate Turtle keeps the background visible between frames.
    stars = Turtle()
    stars.hideturtle()
    stars.penup()

    # Use the same star pattern each time the game opens.
    star_random = Random(7)

    for _ in range(55):
        x = star_random.randint(-195, 195)
        y = star_random.randint(-195, 195)
        stars.goto(x, y)
        stars.dot(star_random.choice([2, 2, 3]), "#7f98bc")


def draw(alive):
    """Draw the play area, objects, and on-screen text."""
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

    # Draw a blue ring behind the UFO when its shield is active.
    if alive and shield_active:
        goto(bird.x, bird.y - 14)
        setheading(0)
        pencolor("#6ee7ff")
        pensize(2)
        pendown()
        circle(14)
        penup()

    # Draw the cockpit, which turns red when the run ends.
    goto(bird.x, bird.y + 4)
    dot(12, "#223d65")
    dot(9, "#6ee7ff" if alive else "#ff6677")
    goto(bird.x - 2, bird.y + 6)
    dot(3, "#f3fbff")

    # Draw the saucer hull using points relative to the UFO's center.
    color("#7892b5", "#cedcf1")
    pensize(1)
    goto(bird.x - 12, bird.y - 1)
    pendown()
    begin_fill()

    for dx, dy in [(-7, 2), (7, 2), (12, -1), (7, -5), (-7, -5), (-12, -1)]:
        goto(bird.x + dx, bird.y + dy)

    end_fill()
    penup()

    for dx in (-6, 0, 6):
        goto(bird.x + dx, bird.y - 2)
        dot(3, "#287cb5")

    # Scale the highlights and craters to match each meteor's diameter.
    for ball, diameter in balls:
        scale = diameter / 20

        goto(ball.x, ball.y)
        dot(diameter, "#8b776d")

        goto(ball.x - 3 * scale, ball.y + 3 * scale)
        dot(round(9 * scale), "#b09a8a")

        goto(ball.x + 3 * scale, ball.y + 2 * scale)
        dot(round(5 * scale), "#4d3f3b")

        goto(ball.x - 3 * scale, ball.y - 4 * scale)
        dot(round(4 * scale), "#5e4d46")

    # Draw the trail to the right because shooting stars travel left.
    for star in shooting_stars:
        goto(star.x + 36, star.y)
        dot(4, "#a63d12")
        goto(star.x + 25, star.y)
        dot(7, "#ff681f")
        goto(star.x + 14, star.y)
        dot(12, "#ffb347")
        goto(star.x, star.y)
        dot(20, "#fff4dc")

    # Draw drones as purple fighters and mines as red circles.
    for kind, position, _ in special_obstacles:
        goto(position.x, position.y)

        if kind == "drone":
            x, y = position.x, position.y
            penup()
            goto(x - 10, y)
            color("#a78bfa", "#4c1d95")
            pensize(1)
            pendown()
            begin_fill()

            for dx, dy in [(5, 9), (9, 5), (5, 0), (9, -5), (5, -9), (-10, 0)]:
                goto(x + dx, y + dy)

            end_fill()
            penup()

            goto(x - 3, y)
            dot(6, "#c4b5fd")
            for dy in (-4, 4):
                goto(x + 5, y + dy)
                dot(3, "#f0abfc")
        else:
            dot(20, "#a52a44")
            dot(12, "#ff5269")
            dot(5, "#ffe0e5")

    # Draw each coin's rim, face, and center mark.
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

    # Flash an orange marker where the next shooting star will enter.
    if star_warning_frames > 0 and (star_warning_frames // 5) % 2 == 0:
        goto(186, star_warning_y)
        dot(14, "#ff681f")

    # Display the scores, energy, and shield status outside the play area.
    pencolor("white")
    goto(0, 215)
    score_text = "Score: " + str(score) + "    Best: " + str(high_score)
    write(score_text, align="center", font=("Arial", 16, "bold"))

    goto(-185, -225)
    pencolor("#ffd448")
    write("Energy: " + str(energy), align="left", font=("Arial", 12, "bold"))

    goto(185, -225)
    pencolor("#6ee7ff" if shield_active else "lightgray")
    shield_text = "Shield: ACTIVE" if shield_active else "Shield: OFF"
    write(shield_text, align="right", font=("Arial", 12, "bold"))

    goto(0, -242)
    pencolor("lightgray")
    write("Press E to activate shield (3 energy)",
          align="center", font=("Arial", 10, "normal"))
    pencolor("white")

    # Show the message for the current game state.
    if not started:
        goto(0, 125)
        write("UFO MAYHEM", align="center", font=("Arial", 26, "bold"))

        goto(0, 94)
        write(
            "Click, Space, or Up Arrow to start and boost",
            align="center",
            font=("Arial", 12, "normal"),
        )

        goto(0, 71)
        write(
            "Pass an obstacle for +1. Coins give +5 and 1 energy",
            align="center",
            font=("Arial", 11, "normal"),
        )

        goto(0, 53)
        write(
            "Press E to spend 3 energy on a one-hit shield",
            align="center",
            font=("Arial", 11, "normal"),
        )

        goto(0, 35)
        write(
            "50 points: Shooting stars. Watch for the orange flash!",
            align="center",
            font=("Arial", 11, "normal"),
        )

        goto(0, 17)
        write(
            "100 points: Weaving drones and slow mines",
            align="center",
            font=("Arial", 11, "normal"),
        )
    elif paused:
        goto(0, 60)
        write("PAUSED", align="center", font=("Arial", 24, "bold"))
        goto(0, 30)
        write("Press Esc to resume", align="center", font=("Arial", 14, "normal"))
    elif not alive:
        goto(0, 60)
        write("Game over", align="center", font=("Arial", 24, "bold"))
        goto(0, 30)
        write(
            "Click, Space, or Up Arrow to retry",
            align="center",
            font=("Arial", 14, "normal"),
        )

    # Display the completed frame all at once.
    update()


def spawn_spot_is_clear(position):
    """Check whether a new object has enough room to spawn."""
    special_positions = [
        hazard_position for _, hazard_position, _ in special_obstacles
    ]
    meteor_positions = [ball for ball, _ in balls]

    # A 30-unit gap leaves room for two large meteors.
    for obj in meteor_positions + shooting_stars + coins + special_positions:
        if abs(position - obj) < 30:
            return False

    return True


def toggle_pause():
    """Pause or resume an active run."""
    global paused

    if started and not game_over:
        paused = not paused
        draw(True)


def move():
    """Update movement, scoring, and collisions for one frame."""
    global vertical_speed, score, game_over, high_score
    global star_warning_frames, star_warning_y, energy, shield_active

    if paused:
        # Keep the timer running while freezing the game state.
        ontimer(move, 20)
        return

    # Apply stronger gravity near the top of the UFO's arc.
    bird.y += vertical_speed
    if -2 < vertical_speed < 2:
        vertical_speed -= 1.2
    else:
        vertical_speed -= 0.65

    if not inside(bird):
        game_over = True
        draw(False)
        return

    # Increase obstacle speed every 50 points.
    level = score // 50
    ball_speed = 3 + level * 0.5
    star_speed = ball_speed * 6
    star_spawn_range = max(50, 160 - level * 20)

    for ball, diameter in balls:
        previous_x = ball.x
        ball.x -= ball_speed

        # Award one point when the whole meteor passes the UFO's hitbox.
        pass_x = bird.x - (5 + diameter / 2)
        if previous_x > pass_x >= ball.x:
            score += 1

    # The oldest meteors are at the front of the list.
    while balls and not inside(balls[0][0]):
        balls.pop(0)

    for star in shooting_stars[:]:
        previous_x = star.x
        star.x -= star_speed

        # Check the full path so a fast star cannot skip over the UFO.
        closest_x = max(star.x, min(bird.x, previous_x))
        closest_point = vector(closest_x, star.y)
        if abs(closest_point - bird) < 15:
            # Use up the shield and remove the star that hit it.
            if shield_active:
                shield_active = False
                shooting_stars.remove(star)
                continue

            high_score = max(high_score, score)
            game_over = True
            draw(False)
            return

        if previous_x > bird.x - 15 >= star.x:
            score += 1

        if not inside(star):
            shooting_stars.remove(star)

    # Shooting stars unlock at 50 points and give 25 frames of warning.
    if star_warning_frames > 0:
        star_warning_frames -= 1
        if star_warning_frames == 0:
            star = vector(199, star_warning_y)
            if spawn_spot_is_clear(star):
                shooting_stars.append(star)
    elif score >= 50 and randrange(star_spawn_range) == 0:
        star_warning_y = randrange(-150, 151)
        star_warning_frames = 25

    # Pick a diameter when each regular meteor spawns.
    if randrange(12) == 0:
        ball = vector(199, randrange(-199, 199))
        if spawn_spot_is_clear(ball):
            diameter = (14, 20, 28)[randrange(3)]
            balls.append((ball, diameter))

    if randrange(160) == 0:
        coin = vector(199, randrange(-150, 151))
        if spawn_spot_is_clear(coin):
            coins.append(coin)

    # Drones and mines unlock at 100 points and have equal spawn chances.
    if score >= 100 and randrange(80) == 0:
        kind = "drone" if randrange(2) == 0 else "mine"
        start_y = randrange(-145, 146)
        position = vector(199, start_y)

        if spawn_spot_is_clear(position):
            special_obstacles.append((kind, position, start_y))

    for hazard in special_obstacles[:]:
        kind, position, start_y = hazard
        previous_x = position.x

        # Drones weave around their starting height. Mines drift straight.
        if kind == "drone":
            position.x -= ball_speed
            position.y = start_y + 35 * sin((199 - position.x) / 30)
        else:
            position.x -= ball_speed * 0.55

        if abs(position - bird) < 15:
            if shield_active:
                shield_active = False
                special_obstacles.remove(hazard)
                continue

            high_score = max(high_score, score)
            game_over = True
            draw(False)
            return

        if previous_x > bird.x - 15 >= position.x:
            score += 1

        if not inside(position):
            special_obstacles.remove(hazard)

    # Coins award five points and restore one energy.
    for coin in coins[:]:
        coin.x -= ball_speed

        if abs(coin - bird) < 17:
            coins.remove(coin)
            score += 5
            energy += 1
        elif not inside(coin):
            coins.remove(coin)

    high_score = max(high_score, score)

    for meteor in balls[:]:
        ball, diameter = meteor

        # Collision distance is the sum of the two hitbox radii.
        if abs(ball - bird) < 5 + diameter / 2:
            if shield_active:
                shield_active = False
                balls.remove(meteor)
                continue

            game_over = True
            draw(False)
            return

    draw(True)
    ontimer(move, 20)


setup(420, 500, 370, 0)
hideturtle()
penup()
tracer(False)

draw_space_background()

# Bind the controls and give the game window keyboard focus.
onscreenclick(tap)
onkey(tap, "space")
onkey(tap, "Up")
onkey(toggle_pause, "Escape")
onkey(activate_shield, "e")
listen()

# Show the start screen and wait for input.
draw(True)
done()