import tkinter as tk
from tkinter import messagebox
import threading
import time
import RPi.GPIO as GPIO  # Import Raspberry Pi GPIO library

# --- Configuration & Constants ---
BUZZER_PIN = 18
RED = 6
GREEN = 13
BLUE = 19
WHITE = 26
COLOR_IDX = {"RED": 0, "GREEN": 1, "BLUE": 2, "WHITE": 3}
COLOR_PINS = [RED, GREEN, BLUE, WHITE]  # RED, GREEN, BLUE, WHITE
NOTES = ["C4", "D4", "E4", "REST"]
COLOR_HEX = ["#FF5733", "#33FF57", "#3357FF", "#FFFFFF"]  # Red, Green, Blue, White

# Frequencies for the notes (Scale of C Major approx 4th octave)
# NOTE_FREQS = {
#     "C": 261,
#     "D": 294,
#     "E": 329,
#     "REST": 0
# }

NOTE_FREQS = {
    "G3": 196, "G#3": 208, "A3": 220, "A#3": 233, "B3": 247,
    "C4": 262, "C#4": 277, "D4": 294, "D#4": 311, "E4": 330,
    "F4": 349, "F#4": 370, "G4": 392, "G#4": 415, "A4": 440,
    "A#4": 466, "B4": 494, "C5": 523, "C#5": 554, "D5": 587,
    "D#5": 622, "E5": 659, "F5": 698, "F#5": 740, "G5": 784,
    "REST": 0
}

SONG_NAMES = ["Twinkle Twinkle", "Mary Had a Little Lamb", "Star Wars Opening", "Scale"]
SONG_TEMPO = [150, 150, 150, 150]  # BPM for each song

SONG_LIBRARY = {
    0: ["C4", "C4", "G4", "G4", "A4", "A4", "G4", "REST"], # Twinkle Twinkle (Red)
    1: ["E4", "D4", "C4", "D4", "E4", "E4", "E4", "REST"], # Mary Had a Little Lamb (Green)
    2: ["G4", "G4", "G4", "C4", "G4", "F4", "E4", "D4", "C5"], # Star Wars Opening (Blue)
    3: ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]     # Scale (White)
}

# Color mapping for the interface buttons
NOTE_COLORS = {
    "C4": "#FF5733",  # Red
    "D4": "#33FF57",  # Green
    "E4": "#3357FF",  # Blue
    "REST": "#FFFFFF" # White
}


class MusicReaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Colour Sheet Music Reader (Buzzer Edition)")
        self.root.geometry("600x500")
        
        # --- GPIO Setup ---
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(BUZZER_PIN, GPIO.OUT)
        for pin in COLOR_PINS:
            GPIO.setup(pin, GPIO.IN)
        # GPIO.setup(RED, GPIO.IN)
        # GPIO.setup(GREEN, GPIO.IN)
        # GPIO.setup(BLUE, GPIO.IN)
        # GPIO.setup(WHITE, GPIO.IN)
        # Initialize PWM with 0 duty cycle (silent)
        self.pwm = GPIO.PWM(BUZZER_PIN, 440) 
        self.pwm.start(0) 
        
        # Program State Variables
        self.sequence = []
        self.bpm = tk.IntVar(value=60)
        self.max_notes = tk.IntVar(value=8)
        self.is_playing = False

        # --- Frame Management ---
        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)
        self.frames = {}
        
        self.create_home_screen()
        self.create_input_screen()
        self.create_play_screen()
        self.show_frame("Home")

        # Handle clean exit when closing the window
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_home_screen(self):
        frame = tk.Frame(self.container, bg="#f0f0f0")
        self.frames["Home"] = frame

        tk.Label(frame, text="Colour Sheet Music Reader", font=("Arial", 24, "bold"), bg="#f0f0f0").pack(pady=50)

        tk.Button(frame, text="Compose", font=("Arial", 14), width=15, bg="#4CAF50", fg="black",
                  command=lambda: self.show_frame("Input")).pack(pady=20)
        tk.Button(frame, text="Jukebox", font=("Arial", 14), width=15, bg="#2196F3", fg="black",
                  command=lambda: self.show_frame("Play")).pack(pady=20)
        tk.Button(frame, text="Exit", font=("Arial", 14), width=15, bg="#f44336", fg="white",
                  command=self.on_closing).pack(pady=10)

    def create_play_screen(self):
        frame = tk.Frame(self.container)
        self.frames["Play"] = frame

        tk.Label(frame, text="Jukebox - Select a Song", font=("Arial", 18, "bold")).pack(pady=20)

        for idx, (song_id, notes) in enumerate(SONG_LIBRARY.items()):
            song_name = f"{idx + 1}: {SONG_NAMES[song_id]}"
            tk.Button(frame, text=song_name, font=("Arial", 14), width=20, bg=COLOR_HEX[idx],
                      command=lambda n=notes: self.start_playback_thread(n)).pack(pady=10)

        tk.Button(frame, text="< Back", command=lambda: self.show_frame("Home")).pack(pady=20)

    def create_input_screen(self):
        frame = tk.Frame(self.container)
        self.frames["Input"] = frame

        # --- CENTERED CONTROL PANEL ---
        # We use a container frame to hold the labels and entries
        control_panel = tk.Frame(frame, pady=10)
        control_panel.pack() # This packs the panel into the center of the screen

        # BPM Section
        tk.Label(control_panel, text="BPM:").grid(row=0, column=0, padx=5, pady=5)
        tk.Entry(control_panel, textvariable=self.bpm, width=5).grid(row=0, column=1, padx=5, pady=5)
        
        # Max Notes Section
        tk.Label(control_panel, text="Max Notes:").grid(row=0, column=2, padx=(20, 5), pady=5)
        tk.Entry(control_panel, textvariable=self.max_notes, width=5).grid(row=0, column=3, padx=5, pady=5)
        # ------------------------------

        # Note Buttons Area
        btn_frame = tk.Frame(frame, pady=20)
        btn_frame.pack()
        
        tk.Label(btn_frame, text="Input Notes:", font=("Arial", 12, "bold")).pack(pady=5)
        grid_frame = tk.Frame(btn_frame)
        grid_frame.pack()

        col_counter = 0
        for note in NOTES:
            btn = tk.Button(grid_frame, text=note, bg=NOTE_COLORS[note], width=5, height=2,
                            command=lambda n=note: self.add_note(n))
            btn.grid(row=0, column=col_counter, padx=5)
            col_counter += 1

        # Sequence Display
        self.lbl_sequence = tk.Label(frame, text="Sequence: []", font=("Courier", 12), 
                                     wraplength=550, bg="#e0e0e0", relief="sunken", height=4)
        self.lbl_sequence.pack(fill="x", padx=20, pady=20)

        # Read Sensor Button
        tk.Button(frame, text="Read Sensor Input", font=("Arial", 12), bg="#2196F3", fg="white",
                  command=self.read_sensor_input).pack(pady=10)

        # Bottom Action Buttons
        action_frame = tk.Frame(frame, pady=20)
        action_frame.pack(fill="x", side="bottom")

        tk.Button(action_frame, text="< Back", command=self.reset_and_home).pack(side="left", padx=20)
        tk.Button(action_frame, text="Clear All", command=self.clear_sequence).pack(side="left", padx=20)
        tk.Button(action_frame, text="Delete Last", command=self.delete_last_note).pack(side="left", padx=20)
        
        self.btn_play = tk.Button(action_frame, text="PLAY ♫", bg="#4CAF50", fg="white", 
                                  font=("Arial", 14, "bold"), command=self.start_playback_thread)
        self.btn_play.pack(side="right", padx=20)

    def show_frame(self, frame_name):
        frame = self.frames[frame_name]
        frame.tkraise()
        frame.place(x=0, y=0, relwidth=1, relheight=1)

    # --- Logic Handling ---
    def read_sensor_input(self):
        # Reads the GPIO pins and adds corresponding notes to the sequence
        exists_color = False
        color_count = [0,0,0,0]  # RED, GREEN, BLUE, WHITE
        start = time.time()
        while time.time() - start < 1:  # Read for 1 second
            for idx, pin in enumerate(COLOR_PINS):
                if GPIO.input(pin):
                    color_count[idx] += 1
                    exists_color = True

        if not exists_color:
            messagebox.showinfo("No Input", "No colors detected from the sensor.")
            return
    
        max_count = max(color_count)
        max_index = color_count.index(max_count)
        note = NOTES[max_index]
        self.add_note(note)        

    def add_note(self, note):
        try:
            limit = int(self.max_notes.get())
        except ValueError:
            limit = 8 
        if len(self.sequence) < limit:
            self.sequence.append(note)
            self.update_display()
        else:
            messagebox.showwarning("Limit Reached", f"Maximum of {limit} notes allowed.")

    def delete_last_note(self):
        """Removes the last note added to the sequence."""
        if self.sequence:
            self.sequence.pop() # Removes the last item
            self.update_display()

    def clear_sequence(self):
        self.sequence = []
        self.update_display()

    def update_display(self):
        self.lbl_sequence.config(text=f"Sequence: {self.sequence}")

    def reset_and_home(self):
        self.clear_sequence()
        self.show_frame("Home")
        
    def on_closing(self):
        """Cleanup GPIO and destroy window"""
        self.pwm.stop()
        GPIO.cleanup()
        self.root.destroy()

    # --- Playback Logic ---
    def start_playback_thread(self, sequence=None):
        seq = sequence if sequence is not None else self.sequence

        if not seq:
            messagebox.showinfo("Empty", "Please add notes before playing.")
            return
        if self.is_playing:
            return

        playback_thread = threading.Thread(target=self.play_music_logic, args=(seq,))
        playback_thread.daemon = True 
        playback_thread.start()

    # def play_music_logic(self, sequence):
    #     self.is_playing = True
    #     self.btn_play.config(state="disabled", text="Playing...")

    #     try:
    #         self.btn_play.config(state="disabled", text="Playing...")
    #     except:
    #         pass

    #     try:
    #         bpm_val = self.bpm.get() if sequence == self.sequence else SONG_TEMPO[SONG_LIBRARY.keys().index(next(key for key, val in SONG_LIBRARY.items() if val == sequence))]
    #         if bpm_val <= 0: raise ValueError
            
    #         beat_duration = 60.0 / bpm_val
    #         # Play sounds slightly shorter than the full beat so distinct notes don't bleed together
    #         note_duration = beat_duration * 0.9 
    #         gap_duration = beat_duration * 0.1

    #         for note in sequence: # DOUBLECHECK
    #             freq = NOTE_FREQS.get(note, 0)

    #             if note == "REST" or freq == 0:
    #                 self.pwm.ChangeDutyCycle(0) # Silence
    #                 time.sleep(beat_duration)
    #             else:
    #                 self.pwm.ChangeFrequency(freq)
    #                 self.pwm.ChangeDutyCycle(50) # Turn on sound (50% duty is standard square wave)
    #                 time.sleep(note_duration)
                    
    #                 # Brief silence between notes to separate them clearly
    #                 self.pwm.ChangeDutyCycle(0)
    #                 time.sleep(gap_duration)

    #         # Ensure silence at end
    #         self.pwm.ChangeDutyCycle(0)

    #     except ValueError:
    #         messagebox.showerror("Error", "Invalid BPM.")
    #     except Exception as e:
    #         print(f"Playback Error: {e}")
    #     finally:
    #         self.is_playing = False
    #         self.root.after(0, lambda: self.btn_play.config(state="normal", text="PLAY ♫"))

    def play_music_logic(self, sequence):
        self.is_playing = True
        
        # 1. Safely handle the 'Playing' status on the Compose button
        try:
            self.btn_play.config(state="disabled", text="Playing...")
        except (AttributeError, tk.TclError):
            pass # Ignore if we are in Jukebox mode and btn_play doesn't exist

        try:
            # 2. Determine BPM
            if sequence == self.sequence:
                # Use the manual input from the Compose screen
                bpm_val = self.bpm.get()
            else:
                # It's a Jukebox song. Find the ID by matching the sequence.
                song_id = next((k for k, v in SONG_LIBRARY.items() if v == sequence), 0)
                bpm_val = SONG_TEMPO[song_id]
            
            if bpm_val <= 0: raise ValueError
            
            # 3. Calculate Timings
            beat_duration = 60.0 / bpm_val
            note_duration = beat_duration * 0.9 
            gap_duration = beat_duration * 0.1

            # 4. Play the Loop
            for note in sequence:
                freq = NOTE_FREQS.get(note, 0)
                if note == "REST" or freq == 0:
                    self.pwm.ChangeDutyCycle(0)
                    time.sleep(beat_duration)
                else:
                    self.pwm.ChangeFrequency(freq)
                    self.pwm.ChangeDutyCycle(50)
                    time.sleep(note_duration)
                    self.pwm.ChangeDutyCycle(0)
                    time.sleep(gap_duration)

        except Exception as e:
            print(f"Playback Error: {e}")
        finally:
            self.is_playing = False
            self.pwm.ChangeDutyCycle(0)
            try:
                self.root.after(0, lambda: self.btn_play.config(state="normal", text="PLAY ♫"))
            except:
                pass

# --- Main Entry Point ---
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = MusicReaderApp(root)
        root.mainloop()
    except KeyboardInterrupt:
        GPIO.cleanup()