import RPi.GPIO as GPIO
import time

RED = 6
GREEN = 13
BLUE = 19
WHITE = 26
COLOR_PINS = [RED, GREEN, BLUE, WHITE]  # Order: 0, 1, 2, 3

GPIO.setmode(GPIO.BCM)
for pin in COLOR_PINS:
    GPIO.setup(pin, GPIO.IN)

while True:
    if GPIO.input(RED):
        print("Red detected")
    elif GPIO.input(GREEN):
        print("Green detected")
    elif GPIO.input(BLUE):
        print("Blue detected")
    elif GPIO.input(WHITE):
        print("White detected")
    else:
        print("No color detected")
    time.sleep(0.1)