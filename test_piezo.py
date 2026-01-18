import time

import RPi.GPIO as GPIO

# Setup
GPIO.setmode(GPIO.BCM)
GPIO.setup(18, GPIO.OUT)
pwm = GPIO.PWM(18, 1000)  # 1000 Hz initial frequency
pwm.start(50)  # 50% duty cycle

try:
    # Test sequence with different pitches
    pitches = [
        (262, 0.5),   # C4
        (294, 0.5),   # D4
        (330, 0.5),   # E4
        (349, 0.5),   # F4
        (392, 0.5),   # G4
        (440, 0.5),   # A4
        (494, 0.5),   # B4
        (523, 0.5),   # C5
    ]
    
    for frequency, duration in pitches:
        pwm.ChangeFrequency(frequency)
        time.sleep(duration)
    
    # Silent pause
    pwm.stop()
    time.sleep(0.5)
    
    print("Piezo test complete!")
    
except KeyboardInterrupt:
    print("Test interrupted")
finally:
    pwm.stop()
    GPIO.cleanup()