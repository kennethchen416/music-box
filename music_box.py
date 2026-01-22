# Import tkinter for GUI creation and display
import tkinter as tk
# Import messagebox for showing popup dialogs to the user
from tkinter import messagebox
# Import threading to run music playback without freezing the GUI
import threading
# Import time for delays and timing control
import time
# Import RPi.GPIO for controlling Raspberry Pi GPIO pins (buzzer, servos, color sensor)
import RPi.GPIO as GPIO

# --- Visual Styling Constants ---
# Define the color scheme and fonts for the GUI interface
THEME_BG = "#1A1A1A"        # Deep Charcoal - main background color for dark theme
THEME_FG = "#FFFFFF"        # Pure White - main text color for high contrast
THEME_ACCENT = "#2D2D2D"    # Lighter Slate - used for panel backgrounds and sections
FONT_MAIN = ("Verdana", 10)  # Standard font for regular text labels and buttons
FONT_BOLD = ("Verdana", 12, "bold")  # Bold font for emphasized buttons and labels
FONT_TITLE = ("Verdana", 20, "bold")  # Large bold font for screen titles
FONT_DIGITAL = ("Courier New", 12, "bold")  # Monospaced font for the sequence display

# --- Configuration & Constants ---
# GPIO pin assignments for hardware components
BUZZER_PIN = 18  # GPIO pin 18 controls the piezo buzzer for playing music
TOP_SERVO = 16   # GPIO pin 16 controls the top servo motor (moves sensor arm down)
BOTTOM_SERVO = 20  # GPIO pin 20 controls the bottom servo (rotates to different color positions)

# Color sensor GPIO pin assignments - each pin detects a specific color
RED, GREEN, BLUE, WHITE = 6, 13, 19, 26  # GPIO pins for color detection
COLOR_PINS = [RED, GREEN, BLUE, WHITE]  # Array of all color sensor input pins
COLOR_HEX = ["#FF5733", "#33FF57", "#3357FF", "#E0E0E0"]  # Hex color codes for GUI display

# Musical note assignments - each color maps to a specific note
NOTES = ["C4", "D4", "E4", "REST"]  # Red=C4, Green=D4, Blue=E4, White=REST (silence)
# Pre-programmed song names for the jukebox mode
SONG_NAMES = ["Mozart", "Mary Had a Little Lamb", "Baby Shark", "Scale"]
# BPM (beats per minute) tempo settings for each pre-programmed song
SONG_TEMPO = [300, 150, 400, 150]  # Controls how fast each song plays
# Servo duty cycle positions (2.5-12.5%) to align with each color sensor
BOTTOM_SERVO_POSITIONS = [2.5, 5, 8.16, 11.5]  # Corresponds to Red, Green, Blue, White positions

# Pre-programmed song library - each song is stored as a sequence of note strings
SONG_LIBRARY = {
    0: ["G4", "REST", "REST", "D4", "G4", "REST", "REST", "D4", "G4", "D4", "G4", "B4", "D5", "REST", "REST", "REST", "C5", "REST", "REST", "A4", "C5", "REST", "REST", "A4", "C5", "A4", "F#4", "A4", "D4"],  # Song 0: Mozart melody
    1: ["E4", "D4", "C4", "D4", "E4", "E4", "E4", "REST"],  # Song 1: Mary Had a Little Lamb
    2: ["D4", "REST", "REST", "REST", "E4", "REST", "REST", "REST", "G4", "REST", "G4", "REST", "G4", "REST", "G4", "G4", "REST", "G4", "G4", "REST", "D4", "REST", "E4", "REST", "G4", "REST", "G4", "REST", "G4", "REST", "G4", "G4", "REST", "G4", "G4", "REST", "D4", "REST", "E4", "REST", "G4", "REST", "G4", "REST", "G4", "REST", "G4", "G4", "REST", "G4", "G4", "REST", "G4", "REST", "G4", "REST", "F#4"],  # Song 2: Baby Shark
    3: ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]  # Song 3: Musical scale for testing
}

# Note frequency mapping - converts note names to frequencies in Hertz for the buzzer
NOTE_FREQS = {
    "G3": 196, "G#3": 208, "A3": 220, "A#3": 233, "B3": 247,  # G3 octave frequencies
    "C4": 262, "C#4": 277, "D4": 294, "D#4": 311, "E4": 330,  # C4 octave frequencies (middle C)
    "F4": 349, "F#4": 370, "G4": 392, "G#4": 415, "A4": 440,  # F4-A4 frequencies (A4 = concert pitch)
    "A#4": 466, "B4": 494, "C5": 523, "C#5": 554, "D5": 587,  # High octave frequencies
    "D#5": 622, "E5": 659, "F5": 698, "F#5": 740, "G5": 784,  # Very high frequencies
    "REST": 0  # REST means silence - frequency of 0 Hz (no sound)
}

# Color-to-note visual mapping for GUI buttons - matches hardware color sensor
NOTE_COLORS = {"C4": "#FF5733", "D4": "#33FF57", "E4": "#3357FF", "REST": "#FFFFFF"}  # Red, Green, Blue, White

# Main application class that handles the GUI and hardware control
class MusicReaderApp:
    def __init__(self, root):
        # Store reference to the main tkinter window
        self.root = root
        # Set the window title displayed in the title bar
        self.root.title("Colour Music Reader")
        # Set window dimensions: 600 pixels wide by 520 pixels tall
        self.root.geometry("600x520")
        # Apply the dark theme background color to the main window
        self.root.configure(bg=THEME_BG)
        
        # Initialize GPIO library using BCM pin numbering (GPIO numbers, not physical pins)
        GPIO.setmode(GPIO.BCM)
        # Configure buzzer pin as output for playing tones
        GPIO.setup(BUZZER_PIN, GPIO.OUT)
        # Configure all color sensor pins as inputs to read color detection
        for pin in COLOR_PINS: GPIO.setup(pin, GPIO.IN)
        # Configure top servo pin as output to control vertical arm movement
        GPIO.setup(TOP_SERVO, GPIO.OUT)
        # Configure bottom servo pin as output to control rotational position
        GPIO.setup(BOTTOM_SERVO, GPIO.OUT)
        
        # Create PWM object for top servo at 50Hz (standard servo frequency)
        self.top_servo = GPIO.PWM(TOP_SERVO, 50)
        # Start top servo at 12.5% duty cycle (raised/up position)
        self.top_servo.start(12.5)
        # Create PWM object for bottom servo at 50Hz
        self.bottom_servo = GPIO.PWM(BOTTOM_SERVO, 50) 
        # Start bottom servo at 2.5% duty cycle (first color position)
        self.bottom_servo.start(2.5)
        # Create PWM object for buzzer starting at 440Hz (A4 note)
        self.pwm = GPIO.PWM(BUZZER_PIN, 440) 
        # Start buzzer PWM with 0% duty cycle (silent initially)
        self.pwm.start(0) 
        
        # Initialize empty list to store the sequence of notes entered by user
        self.sequence = []
        # Create tkinter variable for BPM (beats per minute), default is 60 BPM
        self.bpm = tk.IntVar(value=60)
        # Create tkinter variable for maximum notes allowed in sequence, default is 8
        self.max_notes = tk.IntVar(value=8)
        # Boolean flag to track if music is currently playing (prevents overlapping playback)
        self.is_playing = False

        # Create main container frame to hold all screen frames
        self.container = tk.Frame(self.root, bg=THEME_BG)
        # Make container fill entire window and expand with window resizing
        self.container.pack(fill="both", expand=True)
        # Dictionary to store references to all screen frames (Home, Input, Play)
        self.frames = {}
        
        # Create all three main screens of the application
        self.create_home_screen()  # Main menu with navigation buttons
        self.create_input_screen()  # Compose mode for creating music sequences
        self.create_play_screen()  # Jukebox mode for playing pre-programmed songs
        # Show the home screen first when application starts
        self.show_frame("Home")

        # Set up window close handler to properly clean up GPIO before exiting
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_home_screen(self):
        frame = tk.Frame(self.container, bg=THEME_BG)
        self.frames["Home"] = frame
        
        tk.Label(frame, text="COLOUR SHEET MUSIC", font=FONT_TITLE, fg=THEME_FG, bg=THEME_BG).pack(pady=(60, 10))
        tk.Label(frame, text="Buzzer Edition v2.0", font=FONT_MAIN, fg="#888888", bg=THEME_BG).pack(pady=(0, 40))

        btn_style = {"font": FONT_BOLD, "width": 18, "height": 1, "relief": "flat", "activeforeground": "white"}
        
        tk.Button(frame, text="COMPOSE", bg="#4CAF50", fg="white", activebackground="#388E3C",
                  command=lambda: self.show_frame("Input"), **btn_style).pack(pady=10)
        
        tk.Button(frame, text="JUKEBOX", bg="#2196F3", fg="white", activebackground="#1976D2",
                  command=lambda: self.show_frame("Play"), **btn_style).pack(pady=10)
        
        tk.Button(frame, text="EXIT", bg="#f44336", fg="white", activebackground="#D32F2F",
                  command=self.on_closing, **btn_style).pack(pady=30)

    def create_input_screen(self):
        # Create frame for the compose/input screen where users create music
        frame = tk.Frame(self.container, bg=THEME_BG)
        # Store frame reference for navigation between screens
        self.frames["Input"] = frame
        
        # --- Control Header ---
        # Create header section with darker accent color for BPM and note limit controls
        header = tk.Frame(frame, bg=THEME_ACCENT, pady=15)
        # Make header stretch across full width of window
        header.pack(fill="x")
        
        # Label for BPM (beats per minute) control
        tk.Label(header, text="BPM:", font=FONT_MAIN, fg=THEME_FG, bg=THEME_ACCENT).pack(side="left", padx=(20, 5))
        # Entry field for user to set playback tempo (linked to self.bpm variable)
        tk.Entry(header, textvariable=self.bpm, width=4, font=FONT_MAIN, bg="#444", fg="white", insertbackground="white", relief="flat").pack(side="left", padx=5)
        
        # Label for note limit control
        tk.Label(header, text="LIMIT:", font=FONT_MAIN, fg=THEME_FG, bg=THEME_ACCENT).pack(side="left", padx=(20, 5))
        # Entry field for max notes allowed in sequence (linked to self.max_notes variable)
        tk.Entry(header, textvariable=self.max_notes, width=4, font=FONT_MAIN, bg="#444", fg="white", insertbackground="white", relief="flat").pack(side="left", padx=5)

        # --- Note Input Section ---
        # Create frame to contain the note selection buttons
        note_frame = tk.Frame(frame, bg=THEME_BG, pady=20)
        note_frame.pack()
        
        # Instruction label telling user how to add notes
        tk.Label(note_frame, text="TAP TO ADD NOTE", font=FONT_MAIN, fg="#888", bg=THEME_BG).pack(pady=5)
        # Inner frame to hold the grid of note buttons
        grid_inner = tk.Frame(note_frame, bg=THEME_BG)
        grid_inner.pack()

        # Create a colored button for each available note (C4, D4, E4, REST)
        for idx, note in enumerate(NOTES):
            # Create button with color matching the note and hardware sensor color
            btn = tk.Button(grid_inner, text=note, bg=NOTE_COLORS[note], font=FONT_BOLD, width=6, height=2,
                            relief="flat", command=lambda n=note: self.add_note(n))
            # Arrange buttons horizontally in a single row with spacing
            btn.grid(row=0, column=idx, padx=8)

        # --- Sequence Display ---
        # Digital display showing the current sequence of notes in monospaced font
        self.lbl_sequence = tk.Label(frame, text="[]", font=FONT_DIGITAL, fg="#33FF57", bg="#000000", 
                                     wraplength=500, height=4, relief="flat", padx=10)  # Green text on black background
        # Make display stretch horizontally with margins on sides
        self.lbl_sequence.pack(fill="x", padx=30, pady=10)

        # --- Hardware Action ---
        # Orange button to trigger color sensor scanning and add detected note to sequence
        tk.Button(frame, text="SCAN HARDWARE INPUT", font=FONT_BOLD, bg="#FFA500", fg="black",
                  relief="flat", command=self.handle_compose_scan).pack(pady=10)

        # --- Footer Actions ---
        # Create footer frame at bottom of screen for navigation and control buttons
        footer = tk.Frame(frame, bg=THEME_BG)
        # Position footer at bottom and stretch full width
        footer.pack(fill="x", side="bottom", pady=20)
        
        # BACK button (gray) - clears sequence and returns to home screen
        tk.Button(footer, text="BACK", bg="#555", fg="white", font=FONT_MAIN, width=8, relief="flat", command=self.reset_and_home).pack(side="left", padx=30)
        # CLEAR button (red) - removes all notes from current sequence
        tk.Button(footer, text="CLEAR", bg="#D32F2F", fg="white", font=FONT_MAIN, width=8, relief="flat", command=self.clear_sequence).pack(side="left", padx=5)
        
        # PLAY button (green) - starts playback of current sequence in separate thread
        # Store reference to update button state during playback
        self.btn_play = tk.Button(footer, text="PLAY MUSIC ♫", bg="#4CAF50", fg="white", font=FONT_BOLD, 
                                  width=15, relief="flat", command=self.start_playback_thread)
        self.btn_play.pack(side="right", padx=30)

    def create_play_screen(self):
        # Create frame for the jukebox/play screen with pre-programmed songs
        frame = tk.Frame(self.container, bg=THEME_BG)
        # Store frame reference for screen navigation
        self.frames["Play"] = frame

        # Display "JUKEBOX" title at top of screen
        tk.Label(frame, text="JUKEBOX", font=FONT_TITLE, fg=THEME_FG, bg=THEME_BG).pack(pady=20)
        
        # Purple button to scan color sensor and automatically play corresponding song
        tk.Button(frame, text="SCAN & AUTO-PLAY", font=FONT_BOLD, bg="#9C27B0", fg="white", width=20, height=2,
                  relief="flat", command=self.handle_jukebox_scan).pack(pady=10)

        # Separator text between auto-scan and manual selection options
        tk.Label(frame, text="--- OR SELECT MANUALLY ---", font=FONT_MAIN, fg="#555", bg=THEME_BG).pack(pady=15)

        # Create a colored button for each pre-programmed song in the library
        for idx, (song_id, notes) in enumerate(SONG_LIBRARY.items()):
            # Button color matches the color sensor that would trigger this song
            song_btn = tk.Button(frame, text=SONG_NAMES[song_id].upper(), font=FONT_BOLD, width=28, 
                                 bg=COLOR_HEX[idx], fg="black" if idx==3 else "white", relief="flat",
                                 command=lambda n=notes: self.start_playback_thread(n))  # Play song when clicked
            song_btn.pack(pady=5)

        # BACK button at bottom to return to home screen
        tk.Button(frame, text="BACK TO HOME", font=FONT_MAIN, bg=THEME_BG, fg="#888", relief="flat", 
                  command=lambda: self.show_frame("Home")).pack(side="bottom", pady=20)

    # --- DISPLAY UPDATE LOGIC ---
    def update_display(self):
        # Update the digital display to show current note sequence
        # Join notes with " > " separator for visual flow, or show prompt if empty
        seq_text = " > ".join(self.sequence) if self.sequence else "READY TO RECORD..."
        # Update the label text with formatted sequence
        self.lbl_sequence.config(text=seq_text)

    # --- SCREEN NAVIGATION LOGIC ---
    def show_frame(self, frame_name):
        # Switch to the specified screen (Home, Input, or Play)
        frame = self.frames[frame_name]  # Get frame by name from dictionary
        frame.tkraise()  # Bring frame to front (above other frames)
        # Position frame to fill entire container window
        frame.place(x=0, y=0, relwidth=1, relheight=1)

    def scan_color_sensor(self):
        # Move top servo to middle position (7.5% duty cycle) to approach sensor
        self.top_servo.ChangeDutyCycle(7.5)
        # Wait for servo to complete movement
        time.sleep(0.5)
        # Initialize color detection counters for each color, timer, and input flag
        color_count, start, has_input = [0, 0, 0, 0], time.time(), False
        # Scan for 2 seconds, counting how many times each color pin goes HIGH
        while time.time() - start < 2.0:
            # Check each color sensor pin (Red, Green, Blue, White)
            for idx, pin in enumerate(COLOR_PINS):
                if GPIO.input(pin):  # If this color is detected (HIGH)
                    color_count[idx] += 1  # Increment counter for this color
                    has_input = True  # Flag that we detected something
        # If no color was detected during scan, return servo to up position and exit
        if not has_input:
            self.top_servo.ChangeDutyCycle(12.5)  # Raise servo arm
            return None  # Return None to indicate no detection
        # Move bottom servo to position corresponding to the most detected color
        self.bottom_servo.ChangeDutyCycle(BOTTOM_SERVO_POSITIONS[color_count.index(max(color_count))])
        # Wait for bottom servo to reach position
        time.sleep(1)
        # Move top servo all the way down (2.5% duty cycle) to press/read color
        self.top_servo.ChangeDutyCycle(2.5)
        # Wait for top servo to complete downward movement
        time.sleep(1)
        # Raise top servo back to up position (12.5%)
        self.top_servo.ChangeDutyCycle(12.5)
        # Return the index of the most detected color (0=Red, 1=Green, 2=Blue, 3=White)
        return color_count.index(max(color_count))

    def handle_compose_scan(self):
        # Scan color sensor and get detected color index (or None if nothing detected)
        idx = self.scan_color_sensor()
        # If color was detected, add corresponding note to sequence
        if idx is not None: self.add_note(NOTES[idx])  # Convert color index to note (C4/D4/E4/REST)
        # If nothing detected, show informational popup to user
        else: messagebox.showinfo("Sensor", "No object detected.")

    def handle_jukebox_scan(self):
        # Don't allow scanning if music is already playing
        if self.is_playing: return
        # Scan color sensor to determine which song to play
        idx = self.scan_color_sensor()
        # If color detected, play the corresponding pre-programmed song from library
        if idx is not None: self.start_playback_thread(SONG_LIBRARY[idx])

    def add_note(self, note):
        # Get the current note limit from the user-set value
        limit = self.max_notes.get()
        # Only add note if we haven't reached the maximum limit
        if len(self.sequence) < limit:
            self.sequence.append(note)  # Add note to end of sequence
            self.update_display()  # Refresh the display to show new note
        # If limit reached, show warning popup to user
        else: messagebox.showwarning("Limit", "Max notes reached!")

    def delete_last_note(self):
        # Remove last note from sequence if sequence is not empty
        if self.sequence: self.sequence.pop(); self.update_display()

    def clear_sequence(self):
        # Remove all notes from sequence (reset to empty list)
        self.sequence = []; self.update_display()

    def reset_and_home(self):
        # Clear the note sequence and return to home screen
        self.clear_sequence(); self.show_frame("Home")

    def start_playback_thread(self, sequence=None):
        # Use provided sequence (from jukebox), or user's composed sequence if none provided
        seq = sequence if sequence is not None else self.sequence
        # Don't start playback if sequence is empty
        if not seq: return
        # Only start new playback if not already playing (prevent overlapping)
        if not self.is_playing:
            # Start music playback in separate thread to avoid freezing GUI
            threading.Thread(target=self.play_music_logic, args=(seq,), daemon=True).start()

    def play_music_logic(self, sequence):
        # Set playing flag to prevent concurrent playback
        self.is_playing = True
        # Try to disable play button and update text (wrapped in try/except for safety)
        try: self.btn_play.config(state="disabled", text="PLAYING...")
        except: pass  # Ignore errors if button doesn't exist
        try:
            # Determine BPM: use user setting for composed sequences, or preset tempo for songs
            if sequence == self.sequence: bpm_val = self.bpm.get()  # User's custom BPM
            else:
                # Find which song this is and use its preset tempo
                song_id = next((k for k, v in SONG_LIBRARY.items() if v == sequence), 0)
                bpm_val = SONG_TEMPO[song_id]  # Pre-programmed BPM for this song
            # Calculate beat duration in seconds from BPM
            beat = 60.0 / bpm_val
            # Play each note in the sequence
            for note in sequence:
                # Look up frequency for this note (returns 0 for REST)
                freq = NOTE_FREQS.get(note, 0)
                if freq > 0:  # If not a REST note
                    self.pwm.ChangeFrequency(freq)  # Set buzzer to note's frequency
                    self.pwm.ChangeDutyCycle(50)  # Turn on buzzer at 50% duty cycle
                    time.sleep(beat * 0.9)  # Play for 90% of beat duration
                else: time.sleep(beat * 0.9)  # For REST, just wait silently
                # Silence between notes: turn off buzzer and wait 10% of beat
                self.pwm.ChangeDutyCycle(0); time.sleep(beat * 0.1)
        finally:
            # Always reset playing flag when done (even if error occurred)
            self.is_playing = False
            # Schedule button reset on main GUI thread (thread-safe)
            self.root.after(0, self.reset_play_button)

    def reset_play_button(self):
        # Re-enable play button and restore original text after playback finishes
        try: self.btn_play.config(state="normal", text="PLAY MUSIC ♫")
        except: pass  # Ignore errors if button doesn't exist

    def on_closing(self):
        # Clean shutdown sequence when user closes the application
        self.pwm.stop()  # Stop buzzer PWM signal
        GPIO.cleanup()  # Reset all GPIO pins to safe state
        self.root.destroy()  # Close and destroy the tkinter window

# Application entry point - only runs if this file is executed directly (not imported)
if __name__ == "__main__":
    root = tk.Tk()  # Create main tkinter window
    app = MusicReaderApp(root)  # Initialize application with window
    root.mainloop()  # Start GUI event loop (keeps window open and responsive)