"""Flappy, game inspired by Flappy Bird.

Exercises

1. Keep score.
2. Vary the speed.
3. Vary the size of the balls.
4. Allow the bird to move forward and back.
"""

#randrange helps decide when and where new obstacles appear.
#Turtle draws shapes on the game screen and handles mouse clicks.
from random import *
from turtle import *

#Uses vectors to store position of an object with x and y coordinates
from freegames import vector

#Bird starts at the origin or the center
bird = vector(0, 0)
vertical_speed = 0
started = False
score = 0
high_score = 0
game_over = False
#Empty list so balls/obstacles are not generated yet
balls = []
rings = []


def tap(x, y):
    """Start, flap, or retry when the player clicks."""
    global vertical_speed, started, game_over, score

    if game_over:
        # Reset the bird, obstacles, and score for the next run.
        bird.x = 0
        bird.y = 0
        balls.clear()
        score = 0
        game_over = False
        started = False

    vertical_speed = 5.5

    if not started:
        started = True
        move()


def inside(point):
    """Return True if point on screen."""
    # An object's x and y coordinate must in range of (-200,200) to be in the playing area
    return -200 < point.x < 200 and -200 < point.y < 200


def draw(alive):
    """Draw screen objects."""
    #Removes the previous frame so objects dont leave a trail of clones behind
    clear()
    
    pencolor("lightgray")
    pensize(2)

    for y in (200, -200):
        penup()
        goto(-200, y)
        pendown()
        goto(200, y)

    penup()

    for x, y in [(200, -200), (200, 200), (-200, 200), (-200, -200)]:
        goto(x, y)

    penup()
    
    # Draw the UFO's cockpit.
    penup()
    goto(bird.x, bird.y + 4)
    dot(10, "#6ee7ff" if alive else "#ff6677")

    # Draw the hull across the bottom of the cockpit.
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

    #Sets the obstacles as black balls with diameter of 20 units
    # Draw each meteor with a rocky surface and two craters.
    for ball in balls:
        goto(ball.x, ball.y)
        dot(20, "#8b776d")

        # Add a lighter patch on the upper-left side.
        goto(ball.x - 3, ball.y + 3)
        dot(9, "#b09a8a")

        # Add two dark craters.
        goto(ball.x + 3, ball.y + 2)
        dot(5, "#4d3f3b")
        goto(ball.x - 3, ball.y - 4)
        dot(4, "#5e4d46")
    

    # Draw each bonus coin with a gold face and a darker rim.
    penup()
    for ring in rings:
        goto(ring.x, ring.y)
        dot(24, "#a86a00")  # Dark gold rim
        dot(19, "#ffd448")  # Bright gold face

        # Add a short vertical mark in the center.
        pencolor("#a86a00")
        pensize(2)
        goto(ring.x, ring.y - 4)
        pendown()
        goto(ring.x, ring.y + 4)
        penup()

    pencolor("black")
    goto(0, 215)
    score_text = "Score: " + str(score) + "    Best: " + str(high_score)
    write(score_text, align="center", font=("Arial", 16, "bold"))

    goto(0, 60)
    if not started:
        write("Click to start", align="center", font=("Arial", 18, "bold"))
    elif not alive:
        write("Game over", align="center", font=("Arial", 24, "bold"))
        goto(0, 30)
        write("Click to retry", align="center", font=("Arial", 14, "normal"))

    update()


def move():
    """Update the game, check for game over, and draw the next frame."""
    global vertical_speed, score, game_over, high_score

    # Move the bird using its current speed, then apply gravity.
    bird.y += vertical_speed
    vertical_speed -= 0.45


    # Increase obstacle speed as the score goes up.
    ball_speed = 3 + (score // 50) * 0.5

    for ball in balls:
        previous_x = ball.x
        ball.x -= ball_speed

        # Award one point when a ball passes behind the bird.
        if previous_x > bird.x - 15 >= ball.x:
            score += 1
            high_score = max(high_score, score)

    # Each update has a 1-in-12 chance of spawning a ball.
    if randrange(12) == 0:
        # Start the ball near the right edge at a random height.
        y = randrange(-199, 199)
        ball = vector(199, y)
        balls.append(ball)


    # Occasionally spawn a gold ring on the right.
    if randrange(160) == 0:
        rings.append(vector(199, randrange(-150, 151)))

    # Move each ring and remove it when collected or off-screen.
    for ring in rings[:]:
        ring.x -= ball_speed

        if abs(ring - bird) < 17:
            rings.remove(ring)
            score += 5
            high_score = max(high_score, score)
        elif not inside(ring):
            rings.remove(ring)
    
    while len(balls) > 0 and not inside(balls[0]): # checks that the list balls is not empty to prevent an error and then finds the oldest obstacle that is still 'inside' or otherwise on the screen
        balls.pop(0) #removes the oldest ball from the list so that there are not unlimited obstacles 

    if not inside(bird):
        game_over = True
        draw(False)
        return

    for ball in balls:
        if abs(ball - bird) < 15:
            game_over = True
            draw(False)
            return

    draw(True) #keeps the game going otherwise
    ontimer(move, 20) #keeps the game moving


setup(420, 500, 370, 0) #create a 420x500 window at screen position (370, 0)
hideturtle() #hide the default turtle pointer
up() #prevent lines from being drawn between points
tracer(False) #
onscreenclick(tap) #call the functions
onscreenclick(tap)
draw(True)
done()
done()
