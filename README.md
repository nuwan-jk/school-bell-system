# School Bell & Announcement System

A **100% offline Windows desktop application** for automating school bells and multi-language audio announcements (Sinhala / Tamil / English). Built with the pure Python standard library (`tkinter`, `winmm.dll` MCI, `wave`, `math`) — zero external runtime dependencies required.

![School Bell & Announcement System Dashboard](screenshots/school-bell-dashboard.png)

---

## Features

- **Second-Accurate Automatic Scheduling** — Monitors the system clock every second and triggers bells automatically on selected weekdays.
- **Multi-Language Audio Chains** — Each scheduled event supports an ordered playback sequence: `Intro Chime -> Sinhala -> Tamil -> English -> Outro`.
- **Editable Timetable GUI** — Add, edit, enable/disable, test, delete, and save events directly inside the desktop app (stored in `timetable.json`).
- **Live Clock & Countdown** — Digital clock, upcoming bell card, live `MM:SS` countdown, and one-click **Skip Next Bell** control.
- **Instant Manual Soundboard** — Trigger Single Period Bell, Double Bell, Triple Bell, Interval Recess Chime, Warning Ding, Ding-Dong Chime, Emergency Evacuation Alarm, or **Stop All Sounds** immediately.
- **Built-In Sound Synthesizer** — Generates realistic brass bell chimes, ding-dong announcements, and emergency siren WAV files automatically on first run via `sound_generator.py`.
- **Custom Audio Import** — Import `.wav`, `.mp3`, `.wma`, or `.ogg` announcements; files are copied into `sounds/` automatically so the project stays portable.
- **100% Offline & Lightweight** — Uses Windows Multimedia MCI (`winmm.dll`) with a `winsound` fallback for WAV playback. No internet, no database server, and no admin privileges required.

---

## Default School Timetable

| Time  | Event            | Default Sound       |
|-------|------------------|---------------------|
| 07:25 | Warning Bell     | `bell_warning.wav`  |
| 07:30 | Morning Assembly | `bell_triple.wav`   |
| 07:50 | Period 1         | `bell_single.wav`   |
| 08:30 | Period 2         | `bell_single.wav`   |
| 09:10 | Period 3         | `bell_single.wav`   |
| 09:50 | Period 4         | `bell_single.wav`   |
| 10:30 | Interval / Recess | `bell_interval.wav` |
| 10:50 | Interval Warning | `bell_warning.wav`  |
| 10:55 | Period 5         | `bell_single.wav`   |
| 11:35 | Period 6         | `bell_single.wav`   |
| 12:15 | Period 7         | `bell_single.wav`   |
| 12:55 | Period 8         | `bell_single.wav`   |
| 13:30 | School Dismissal | `bell_double.wav`   |

> You can customize all event names, times, weekdays, and audio tracks directly inside the GUI or by editing `timetable.json`.

---

## Quick Start (Run from Source)

### Requirements
- **Windows 10 / 11**
- **Python 3.8+** (with Tkinter included — enabled by default in the official Windows Python installer)
- No `pip install` packages required.

### Run
```bash
git clone https://github.com/nuwan-jk/school-bell-system.git
cd school-bell-system
python main.py
```

---

## How to Compile as a Windows `.exe`

To bundle the app into a standalone Windows executable using **PyInstaller**:

```bash
pip install pyinstaller

pyinstaller --noconfirm --windowed --onefile ^
  --name "SchoolBellSystem" ^
  --add-data "sounds;sounds" ^
  --add-data "timetable.json;." ^
  main.py
```

After building:
- The executable is generated at **`dist/SchoolBellSystem.exe`**.
- To keep `timetable.json` and `sounds/` easily editable next to the app on school PCs, use `--onedir` instead of `--onefile`, or place editable copies of `timetable.json` and `sounds/` beside `SchoolBellSystem.exe`.

---

## Regenerating Built-In Sounds

```bash
python sound_generator.py
```

This generates 16-bit 44.1 kHz PCM WAV files in `sounds/`:
- `bell_single.wav`, `bell_double.wav`, `bell_triple.wav`
- `bell_interval.wav`, `bell_warning.wav`
- `chime_dingdong.wav`, `chime_triad.wav`
- `alarm_emergency.wav`

---

## Project Structure

```text
school-bell-system/
├── main.py                  # Entry point (checks/generates default sounds, launches GUI)
├── gui_app.py               # Native Tkinter / ttk desktop interface
├── bell_engine.py           # Background clock scheduler & audio sequence engine
├── audio_player.py          # Windows MCI (winmm.dll) offline audio playback
├── sound_manager.py         # Audio file import & portable path resolution
├── sound_generator.py       # Pure-Python bell, chime & siren WAV synthesizer
├── timetable.json           # Editable schedule configuration (Mon–Sun, multi-language)
├── sounds/                  # Built-in & imported WAV/MP3 audio files
└── screenshots/
    └── school-bell-dashboard.png
```

---

## License

Released under the [MIT License](LICENSE). Free to use, modify, and distribute.
