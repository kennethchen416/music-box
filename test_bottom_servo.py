# Import RPi.GPIO library for controlling Raspberry Pi GPIO pins
import RPi.GPIO as GPIO
# Import time library for delays between servo movements
import time

# Set GPIO numbering mode to BCM (Broadcom chip numbering)
GPIO.setmode(GPIO.BCM)

# Configure GPIO pin 20 as output for servo control
GPIO.setup(20, GPIO.OUT)

# Create PWM (Pulse Width Modulation) object on pin 20 with 50Hz frequency (standard for servos)
# The 50Hz frequency matches the servo's update rate requirement
p = GPIO.PWM(20, 50)  # GPIO pin 20 for PWM with 50Hz frequency

# Start PWM with 7.5% duty cycle (middle position - approximately 90 degrees)
p.start(7.5) # Initialization - center servo position

# Start try block to handle keyboard interrupt for clean shutdown
try:
    # Infinite loop to cycle through servo positions
    while True:
        # Set duty cycle to 2.5% (approximately 0 degrees - first position/red)
        p.ChangeDutyCycle(2.5) # 0 degrees - red position
        # Wait 1 second at this position
        time.sleep(1)
        # Set duty cycle to 5% (approximately 60 degrees - second position/green)
        p.ChangeDutyCycle(5)  # 60 degrees - green position
        # Wait 1 second at this position
        time.sleep(1)
        # Set duty cycle to 8.16% (approximately 120 degrees - third position/blue)
        p.ChangeDutyCycle(8.16) # 120 degrees - blue position
        # Wait 1 second at this position
        time.sleep(1)
        # Set duty cycle to 11.5% (approximately 180 degrees - fourth position/white)
        p.ChangeDutyCycle(11.5) # 180 degrees - white position
        # Wait 2 seconds at this position before cycling back to the start
        time.sleep(2)
# Catch Ctrl+C keyboard interrupt to exit the loop gracefully
except KeyboardInterrupt:
    # Stop the PWM signal to release the servo
    p.stop()
    # Reset all GPIO pins to default state to prevent issues
    GPIO.cleanup()