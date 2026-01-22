# Import RPi.GPIO library for controlling Raspberry Pi GPIO pins
import RPi.GPIO as GPIO
# Import time library for delays between servo movements
import time

# Set GPIO numbering mode to BCM (Broadcom chip numbering)
GPIO.setmode(GPIO.BCM)

# Configure GPIO pin 16 as output for servo control
GPIO.setup(16, GPIO.OUT)

# Create PWM (Pulse Width Modulation) object on pin 16 with 50Hz frequency (standard for servos)
# The 50Hz frequency matches the servo's update rate requirement
p = GPIO.PWM(16, 50)  # GPIO 16 for PWM with 50Hz frequency

# Start PWM with 7.5% duty cycle (middle position - approximately 90 degrees)
p.start(7.5) # Initialization - center servo position

# Start try block to handle keyboard interrupt for clean shutdown
try:
    # Infinite loop to cycle through servo positions
    while True:
        # Set duty cycle to 7.5% (approximately 90 degrees - neutral/middle position)
        p.ChangeDutyCycle(7.5)  # Neutral position (90 degrees)
        time.sleep(1)
        # Set duty cycle to 2.5% (approximately 0 degrees - down position)
        p.ChangeDutyCycle(2.5)  # 0 degree - servo fully down
        # Wait 2 seconds at this position (longer to observe the movement)
        time.sleep(2)
        # Set duty cycle to 12.5% (approximately 180 degrees - up position)
        p.ChangeDutyCycle(12.5) # 180 degree - servo fully up
        # Wait 1 second at this position before returning to neutral
        time.sleep(1)
# Catch Ctrl+C keyboard interrupt to exit the loop gracefully
except KeyboardInterrupt:
    # Stop the PWM signal to release the servo
    p.stop()
    # Reset all GPIO pins to default state to prevent issues
    GPIO.cleanup()