import RPi.GPIO as GPIO
import time

# --- Configuration ---
BUZZER_PIN = 18  # BCM pin 18 (Physical pin 12)
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)

# Initialize PWM on the pin at 2048Hz (the resonant frequency)
buzzer = GPIO.PWM(BUZZER_PIN, 2048)

# Define some frequencies (in Hz)
tones = {
    "C": 261,
    "D": 293,  # Optimal volume for CT12E-05T204-8
    "E": 329,
    "F": 349
}

try:
    print("Playing multiple pitches... Press Ctrl+C to stop.")
    
    # Start PWM with 50% duty cycle (makes the sound)
    buzzer.start(50) 

    for name, freq in tones.items():
        print(f"Playing {name} pitch at {freq}Hz")
        buzzer.ChangeFrequency(freq)
        time.sleep(1.0) # Play each tone for 1 second

    # Stop the sound
    buzzer.stop()

finally:
    # Cleanup resets the GPIO pins to a safe state
    GPIO.cleanup()
    print("GPIO Cleanup complete.")