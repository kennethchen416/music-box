# Import RPi.GPIO library for reading GPIO pins from the Raspberry Pi
import RPi.GPIO as GPIO
# Import time library for adding delays in the detection loop
import time

# Define GPIO pin numbers for each color sensor input
RED = 6      # GPIO pin 6 reads red color sensor
GREEN = 13   # GPIO pin 13 reads green color sensor
BLUE = 19    # GPIO pin 19 reads blue color sensor
WHITE = 26   # GPIO pin 26 reads white color sensor
# Create list of all color pins for easy iteration (0=RED, 1=GREEN, 2=BLUE, 3=WHITE)
COLOR_PINS = [RED, GREEN, BLUE, WHITE]  # Order: 0, 1, 2, 3

# Set GPIO numbering mode to BCM (Broadcom chip numbering, not physical pin numbers)
GPIO.setmode(GPIO.BCM)
# Configure all color sensor pins as inputs to read color detection signals
for pin in COLOR_PINS:
    GPIO.setup(pin, GPIO.IN)

# Infinite loop to continuously monitor color sensors
while True:
    # Check if red pin is HIGH (red color detected)
    if GPIO.input(RED):
        print("Red detected")
    # Check if green pin is HIGH (green color detected) - only checked if red is not active
    elif GPIO.input(GREEN):
        print("Green detected")
    # Check if blue pin is HIGH (blue color detected) - only checked if red and green are not active
    elif GPIO.input(BLUE):
        print("Blue detected")
    # Check if white pin is HIGH (white color detected) - only checked if other colors are not active
    elif GPIO.input(WHITE):
        print("White detected")
    # If none of the color pins are HIGH, no color is being detected
    else:
        print("No color detected")
    # Wait 0.1 seconds before next check to avoid overloading CPU and reduce output spam
    time.sleep(0.1)