import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

GPIO.setup(16, GPIO.OUT)

p = GPIO.PWM(16, 50)  # GPIO 16 for PWM with 50Hz

p.start(7.5) # Initialization

try:
    while True:
        p.ChangeDutyCycle(7.5)  # Neutral position
        time.sleep(1)
        p.ChangeDutyCycle(12.5) # Turn right
        time.sleep(1)
        p.ChangeDutyCycle(2.5)  # Turn left
        time.sleep(1)
except KeyboardInterrupt:
    p.stop()
    GPIO.cleanup()