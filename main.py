# main.py
# Main launcher for the School Bell & Announcement System

import os
import sys

def check_and_prepare():
    """Ensure sounds directory and default sound files exist."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    sounds_dir = os.path.join(base_dir, "sounds")
    os.makedirs(sounds_dir, exist_ok=True)

    # If default sounds missing, synthesize them
    required = ["bell_single.wav", "bell_double.wav", "bell_triple.wav", "bell_interval.wav", "chime_dingdong.wav"]
    missing = [f for f in required if not os.path.isfile(os.path.join(sounds_dir, f))]
    if missing:
        import sound_generator
        sound_generator.generate_all_default_sounds()

if __name__ == "__main__":
    check_and_prepare()

    import tkinter as tk
    from gui_app import SchoolBellGUI

    root = tk.Tk()
    app = SchoolBellGUI(root)
    root.mainloop()
