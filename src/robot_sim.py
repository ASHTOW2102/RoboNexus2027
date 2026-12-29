import pygame
from pygame.locals import *
import serial
import math

# Kinematics of mecanum wheels detailed here: https://ecam-eurobot.github.io/Tutorials/mechanical/mecanum.html

METRE_TO_PIXEL_CONVERSION = 300
WHEEL_RADIUS = 0.028 * METRE_TO_PIXEL_CONVERSION
MAX_PWM = 1  # motor values sent by arduino are normalised
MAX_WHEEL_SPEED = 20  # rad/s: 0.6 m/s velocity
WHEEL_THICKNESS = 0.02 * METRE_TO_PIXEL_CONVERSION
BASE_WIDTH = 0.12 * METRE_TO_PIXEL_CONVERSION
BASE_LENGTH = 0.18 * METRE_TO_PIXEL_CONVERSION
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
RED = (255, 0, 0)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


def forward_kinematics(fl, fr, bl, br):
    # angular velocity as fraction of max wheel angular velocity
    fl = fl / MAX_PWM * MAX_WHEEL_SPEED
    fr = fr / MAX_PWM * MAX_WHEEL_SPEED
    bl = bl / MAX_PWM * MAX_WHEEL_SPEED
    br = br / MAX_PWM * MAX_WHEEL_SPEED

    lx = BASE_WIDTH / 2 + WHEEL_THICKNESS / 2
    ly = BASE_LENGTH / 3

    vy = (fl + fr + bl + br) * WHEEL_RADIUS / 4  # Velocity along y
    vx = (fl - fr - bl + br) * WHEEL_RADIUS / 4  # Velocity along x
    wz = (
        (fl - fr + bl - br) * WHEEL_RADIUS / (4 * (lx + ly))
    )  # Angular velocity around base z-axis

    return vx, vy, wz


esp32 = serial.Serial("COM8", baudrate=115200, timeout=0)
if esp32:
    print("esp32 connected")

buffer = b""  # sequence of bytes

# Position of centre of base. Note that conventionally in pygame, top left of screen is 0,0
# However, we are treating the x and y variables as world coordinates where 0,0 is the origin
# You can think about this as x and y being displacements from origin.
x = 0
y = 0
theta = 0

fl = fr = bl = br = 0.0

pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Mecanum sim")

clock = pygame.time.Clock()
running = True

robot_surface = pygame.Surface(
    (BASE_WIDTH, BASE_LENGTH), pygame.SRCALPHA
)  # SRCALPHA makes rest of bounding box transparent
robot_surface.fill(RED)

# Draw a line indicating the front of the robot
pygame.draw.line(
    robot_surface, BLACK, (BASE_WIDTH / 2, BASE_LENGTH / 2), (BASE_WIDTH / 2, 0), 2
)

while running:
    dt = clock.tick(60) / 1000
    buffer += esp32.read(esp32.in_waiting)  # Read waiting bytes

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    while b"\n" in buffer:  # Read until buffer is empty
        line, buffer = buffer.split(b"\n", 1)
        try:
            fl, fr, bl, br = map(float, line.decode().strip().split(","))

            if not all(math.isfinite(v) for v in (fl, fr, bl, br)):  # Check not NaN
                # print("Motor command invalid")
                fl = fr = bl = br = 0
        except (ValueError, UnicodeError) as e:
            print("Error ", e)
            pass

    vx, vy, wz = forward_kinematics(fl, fr, bl, br)
    print(vx, vy)

    # Update world position. Note that when theta is 0, x = vx*dt and y = vy*dt as expected
    x += (vx * math.cos(theta) - vy * math.sin(theta)) * dt
    y += (vx * math.sin(theta) + vy * math.cos(theta)) * dt

    # Update orientation
    theta = (theta + wz * dt) % (2 * math.pi)  # Keep between 0 and 2pi

    # Rotate the original robot surface
    # note that this function rotates positive theta anticlockwise, which is against our conventions so we negate theta
    rotated_robot = pygame.transform.rotate(robot_surface, -math.degrees(theta))

    screen_x = SCREEN_WIDTH / 2 + x
    screen_y = (
        SCREEN_HEIGHT / 2 - y
    )  # Note minus sign due to pygame treating top left as (0,0)

    # Calculate a bounding box over rotated screen (dimensions of this bounding box change as screen is rotated)
    robot_rect = rotated_robot.get_rect(center=(round(screen_x), round(screen_y)))

    # Fill screen with white
    screen.fill(WHITE)
    screen.blit(
        rotated_robot, robot_rect
    )  # Put rotated robot screen on to main Screen based on bounding box location
    pygame.display.flip()

esp32.close()
pygame.quit()
