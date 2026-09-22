# School Bell & Announcement System
### පාසල් සීනු සහ නිවේදන පද්ධතිය

A **100% offline Windows desktop application** for automating school bells and multi-language audio announcements (**Sinhala / Tamil / English**). Built with pure Python standard library (`tkinter`, `winmm.dll` MCI, `wave`, `math`) — zero external runtime dependencies required.

![School Bell & Announcement System Dashboard](screenshots/school-bell-dashboard.png)

---

## Features

- **Second-Accurate Automatic Scheduling** — Monitors the system clock every second and triggers bells automatically on selected weekdays.
- **Multi-Language Audio Chains** — Each scheduled event supports an ordered playback sequence: `Intro Chime -> Sinhala -> Tamil -> English -> Outro`.
- **Editable Timetable GUI** — Add, edit, enable/disable, test, delete, and save events directly inside the desktop app (persisted in `timetable.json`).
- **Live Clock & Countdown** — Large digital clock, upcoming bell card, live `MM:SS` countdown, and one-click **Skip Next Bell** control.
- **Instant Manual Soundboard** — Trigger Single Period Bell, Double Bell, Triple Bell, Interval Recess Chime, Warning Ding, Ding-Dong Chime, Emergency Evacuation Alarm, or **Stop All Sounds** immediately.
- **Built-In Sound Synthesizer** — Automatically generates realistic brass bell chimes, ding-dong announcements, and emergency siren WAV files on first run via `sound_generator.py`.
- **Custom Audio Import** — Import your own `.wav`, `.mp3`, `.wma`, or `.ogg` announcements; files are copied into `sounds/` automatically so the whole project stays portable.
- **100% Offline & Lightweight** — Uses Windows Multimedia MCI (`winmm.dll`) with a `winsound` fallback for WAV playback. No internet, no database server, and no admin privileges required.

---

## Default Sri Lankan School Timetable

| Time  | Event                              | Default Sound       |
|-------|------------------------------------|---------------------|
| 07:25 | Warning Bell (පෙර සීනුව)           | `bell_warning.wav`  |
| 07:30 | Morning Assembly (උදෑසන රැස්වීම)   | `bell_triple.wav`   |
| 07:50 | Period 1 (1 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 08:30 | Period 2 (2 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 09:10 | Period 3 (3 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 09:50 | Period 4 (4 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 10:30 | Interval / Recess (විවේක කාලය)     | `bell_interval.wav` |
| 10:50 | Interval Warning (විවේකය අවසන්...) | `bell_warning.wav`  |
| 10:55 | Period 5 (5 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 11:35 | Period 6 (6 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 12:15 | Period 7 (7 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 12:55 | Period 8 (8 වන කාලච්ඡේදය)          | `bell_single.wav`   |
| 13:30 | School Dismissal (පාසල නිමාවිය)    | `bell_double.wav`   |

---

## Quick Start (Run from Source)

### Requirements
- **Windows 10 / 11**
- **Python 3.8+** (with Tkinter included — default on the official Windows Python installer)
- No `pip install` needed!

### Option 1: Run with Installed Python
```bash
git clone https://github.com/nuwan-jk/school-bell-system.git
cd school-bell-system
python main.py
```

### Option 2: Run Portable (Zero Install) with `START_BELL_SYSTEM.bat`
1. Download **WinPython dot edition** (or Python embeddable package with Tkinter) from [WinPython Releases](https://github.com/winpython/winpython/releases).
2. Extract it and place the `python` folder inside this project directory, renamed as **`python_portable`** (so `python_portable\pythonw.exe` exists).
3. Double-click **`START_BELL_SYSTEM.bat`** to launch silently without a console window.

---

## How to Compile / Package as a Windows `.exe`

You can build a standalone Windows executable using **PyInstaller**:

```bash
pip install pyinstaller

pyinstaller --noconfirm --windowed --onefile ^
  --name "SchoolBellSystem" ^
  --add-data "sounds;sounds" ^
  --add-data "timetable.json;." ^
  main.py
```

After the build finishes:
- Your executable will be created at **`dist/SchoolBellSystem.exe`**.
- To keep `timetable.json` and `sounds/` easily editable next to the executable (recommended for school PCs), use `--onedir` instead of `--onefile` or copy `timetable.json` and the `sounds/` folder beside `SchoolBellSystem.exe`.

> **Tip:** If you ever delete or customize default WAV files, run `python sound_generator.py` to regenerate the built-in bell and chime library cleanly.

---

## Regenerating Built-In Sounds

```bash
python sound_generator.py
```

This synthesizes 16-bit 44.1 kHz PCM WAV files inside `sounds/`:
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
├── START_BELL_SYSTEM.bat    # Portable launcher (expects python_portable/)
├── sounds/                  # Built-in & imported WAV/MP3 audio files
└── screenshots/
    └── school-bell-dashboard.png
```

---

## License

Released under the [MIT License](LICENSE). Free to use, modify, and distribute for schools and educational purposes.
