# Import RPi.GPIO library for controlling and reading Raspberry Pi GPIO pins
import RPi.GPIO as GPIO
# Import time library for adding delays in the monitoring loop
import time

# --- Configuration ---
# Define GPIO pin numbers for each color input from Arduino/sensor
RED = 6      # GPIO pin 6 receives red color signal
GREEN = 13   # GPIO pin 13 receives green color signal
BLUE = 19    # GPIO pin 19 receives blue color signal
WHITE = 26   # GPIO pin 26 receives white color signal

# Set GPIO numbering mode to BCM (Broadcom chip numbering, not physical pin numbers)
GPIO.setmode(GPIO.BCM)
# Configure red pin as input to receive signals
GPIO.setup(RED, GPIO.IN)
# Configure green pin as input to receive signals
GPIO.setup(GREEN, GPIO.IN)
# Configure blue pin as input to receive signals
GPIO.setup(BLUE, GPIO.IN)
# Configure white pin as input to receive signals
GPIO.setup(WHITE, GPIO.IN)



# Start try block to handle keyboard interrupt for clean exit
try:
    # Display instructions to user
    print("Monitoring GPIO pins for input. Press Ctrl+C to exit.")
    # Infinite loop to continuously monitor GPIO pins
    while True:
        # Check if red pin is HIGH (button pressed or signal detected)
        if GPIO.input(RED):
            print("Red button pressed!")
        # Check if green pin is HIGH
        if GPIO.input(GREEN):
            print("Green button pressed!")
        # Check if blue pin is HIGH
        if GPIO.input(BLUE):
            print("Blue button pressed!")
        # Check if white pin is HIGH
        if GPIO.input(WHITE):
            print("White button pressed!")
        # If none of the pins are HIGH, print no input detected
        else:
            print("No button pressed.")
        # Wait 0.1 seconds before next check to avoid overloading CPU with constant checking
        time.sleep(0.1)  # Small delay to avoid busy-waiting
# Catch Ctrl+C keyboard interrupt to exit gracefully
except KeyboardInterrupt:
    print("Exiting program.")

# Finally block always executes, even if error occurs or interrupt is caught
finally:
    # Reset all GPIO pins to default state to prevent issues with future programs
    GPIO.cleanup()
    print("GPIO Cleanup complete.")