import RPi.GPIO as GPIO
import time

GPIO.setmode(GPIO.BCM)

GPIO.setup(20, GPIO.OUT)

p = GPIO.PWM(20, 50)  # GPIO 16 for PWM with 50Hz

p.start(7.5) # Initialization

try:
    while True:
        p.ChangeDutyCycle(3) # 0 - red
        time.sleep(1)
        p.ChangeDutyCycle(5)  # 60 - green
        time.sleep(1)
        p.ChangeDutyCycle(8.16) # 120 - blue
        time.sleep(1)
        p.ChangeDutyCycle(11.5) # 180 - white
        time.sleep(2)
except KeyboardInterrupt:
    p.stop()
    GPIO.cleanup()