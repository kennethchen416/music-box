import RPi.GPIO as GPIO
import time

# --- Configuration ---
RED = 6
GREEN = 13
BLUE = 19
WHITE = 26

GPIO.setmode(GPIO.BCM)
GPIO.setup(RED, GPIO.IN)
GPIO.setup(GREEN, GPIO.IN)
GPIO.setup(BLUE, GPIO.IN)
GPIO.setup(WHITE, GPIO.IN)



try:
    print("Monitoring GPIO pins for input. Press Ctrl+C to exit.")
    while True:
        if GPIO.input(RED):
            print("Red button pressed!")
        if GPIO.input(GREEN):
            print("Green button pressed!")
        if GPIO.input(BLUE):
            print("Blue button pressed!")
        if GPIO.input(WHITE):
            print("White button pressed!")
        else:
            print("No button pressed.")
        time.sleep(0.1)  # Small delay to avoid busy-waiting
except KeyboardInterrupt:
    print("Exiting program.")

finally:
    # Cleanup resets the GPIO pins to a safe state
    GPIO.cleanup()
    print("GPIO Cleanup complete.")