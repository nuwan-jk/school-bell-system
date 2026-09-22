# gui_app.py
# High-efficiency, 100% offline Desktop UI for School Bell & Announcement System.
# Built with Python's native Tkinter / ttk with zero external web or cloud dependencies.

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os
import threading

import audio_player
import sound_manager
from bell_engine import BellEngine

# Color Palette (Clean dark utility theme)
BG_MAIN     = "#121820"
BG_CARD     = "#1c2533"
BG_CARD_ALT = "#243142"
BG_ALERT    = "#4a3810"   # Golden/amber for <10 min warning
ACCENT_BLUE = "#3498db"
ACCENT_GOLD = "#f39c12"
COLOR_GREEN = "#27ae60"
COLOR_RED   = "#e74c3c"
TEXT_WHITE  = "#ffffff"
TEXT_LIGHT  = "#dce1e8"
TEXT_MUTED  = "#8a9ba8"

DAYS_NAMES = [
    (1, "Mon"), (2, "Tue"), (3, "Wed"), (4, "Thu"),
    (5, "Fri"), (6, "Sat"), (7, "Sun")
]


class SchoolBellGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("School Bell & Announcement System | පාසල් සීනු සහ නිවේදන පද්ධතිය")
        self.root.geometry("1120x760")
        self.root.minsize(980, 680)
        self.root.configure(bg=BG_MAIN)

        self.engine = BellEngine(
            on_event_fired=self._on_event_fired,
            on_tick=self._on_engine_tick
        )

        # UI State variables
        self.clock_var = tk.StringVar(value="--:--:--")
        self.date_var = tk.StringVar(value="")
        self.power_var = tk.StringVar(value="🟢 SYSTEM ACTIVE")
        self.next_name_var = tk.StringVar(value="No upcoming events today")
        self.next_time_var = tk.StringVar(value="--:--")
        self.countdown_var = tk.StringVar(value="--:--")
        self.skip_btn_var = tk.StringVar(value="⏭ Skip Next Bell")
        self.status_var = tk.StringVar(value="System Initialized & Ready.")

        self._next_event_ref = None
        self._is_near_alert = False

        self._setup_styles()
        self._build_layout()

        # Start the background engine
        self.engine.start()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("Treeview",
                        background=BG_CARD,
                        foreground=TEXT_LIGHT,
                        fieldbackground=BG_CARD,
                        rowheight=28,
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background=BG_CARD_ALT,
                        foreground=TEXT_WHITE,
                        font=("Segoe UI", 9, "bold"),
                        relief="flat")
        style.map("Treeview",
                  background=[("selected", ACCENT_BLUE)],
                  foreground=[("selected", TEXT_WHITE)])

    def _build_layout(self):
        # 1. Top Header & Master Controls
        self._build_top_bar()

        # 2. Upcoming Alert & Countdown Banner
        self._build_upcoming_card()

        # 3. Main Workspace: Table & Quick Actions
        main_frame = tk.Frame(self.root, bg=BG_MAIN)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=14, pady=6)

        self._build_timetable_section(main_frame)
        self._build_quick_soundboard(main_frame)

        # 4. Bottom Status Bar
        self._build_status_bar()

    # ── Top Bar ───────────────────────────────────────────────────────────────
    def _build_top_bar(self):
        bar = tk.Frame(self.root, bg=BG_CARD, padx=16, pady=10)
        bar.pack(fill=tk.X, side=tk.TOP)

        # Title & System Mode
        title_box = tk.Frame(bar, bg=BG_CARD)
        title_box.pack(side=tk.LEFT)
        tk.Label(title_box, text="SCHOOL BELL & ANNOUNCEMENT SYSTEM",
                 font=("Segoe UI", 13, "bold"), fg=TEXT_WHITE, bg=BG_CARD).pack(anchor="w")
        tk.Label(title_box, text="Offline Multi-Language Audio Scheduler (Sinhala / Tamil / English)",
                 font=("Segoe UI", 8), fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w")

        # Center: Master Power Toggle
        center_box = tk.Frame(bar, bg=BG_CARD)
        center_box.pack(side=tk.LEFT, expand=True)

        self.power_btn = tk.Button(center_box, textvariable=self.power_var,
                                   command=self._toggle_power,
                                   font=("Segoe UI", 10, "bold"),
                                   bg=COLOR_GREEN, fg=TEXT_WHITE,
                                   relief=tk.FLAT, padx=14, pady=6, cursor="hand2")
        self.power_btn.pack(side=tk.LEFT, padx=8)

        # Emergency & Global Stop
        tk.Button(center_box, text="🚨 EMERGENCY ALARM", command=self._trigger_emergency,
                  font=("Segoe UI", 9, "bold"), bg=COLOR_RED, fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=10, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=6)

        tk.Button(center_box, text="⏹ STOP AUDIO", command=self._stop_audio,
                  font=("Segoe UI", 9, "bold"), bg="#5a6577", fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=10, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=6)

        # Right: Live Clock
        clock_box = tk.Frame(bar, bg=BG_CARD)
        clock_box.pack(side=tk.RIGHT)
        tk.Label(clock_box, textvariable=self.clock_var, font=("Segoe UI", 18, "bold"),
                 fg=ACCENT_GOLD, bg=BG_CARD).pack(anchor="e")
        tk.Label(clock_box, textvariable=self.date_var, font=("Segoe UI", 8),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="e")

    # ── Upcoming Alert Card ───────────────────────────────────────────────────
    def _build_upcoming_card(self):
        self.alert_card = tk.Frame(self.root, bg=BG_CARD, padx=16, pady=8)
        self.alert_card.pack(fill=tk.X, padx=14, pady=(8, 2))

        left = tk.Frame(self.alert_card, bg=BG_CARD)
        left.pack(side=tk.LEFT, fill=tk.Y)

        self.alert_badge = tk.Label(left, text="NEXT SCHEDULED BELL",
                                    font=("Segoe UI", 8, "bold"),
                                    fg=ACCENT_BLUE, bg=BG_CARD)
        self.alert_badge.pack(anchor="w")

        name_box = tk.Frame(left, bg=BG_CARD)
        name_box.pack(anchor="w", pady=(2, 0))
        tk.Label(name_box, textvariable=self.next_name_var,
                 font=("Segoe UI", 12, "bold"), fg=TEXT_WHITE, bg=BG_CARD).pack(side=tk.LEFT)
        tk.Label(name_box, text=" at ", font=("Segoe UI", 11),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(side=tk.LEFT)
        tk.Label(name_box, textvariable=self.next_time_var,
                 font=("Segoe UI", 12, "bold"), fg=ACCENT_GOLD, bg=BG_CARD).pack(side=tk.LEFT)

        # Right side: Countdown and Skip button
        right = tk.Frame(self.alert_card, bg=BG_CARD)
        right.pack(side=tk.RIGHT)

        tk.Label(right, text="Countdown:", font=("Segoe UI", 9),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(side=tk.LEFT, padx=(0, 6))
        tk.Label(right, textvariable=self.countdown_var, font=("Segoe UI", 20, "bold"),
                 fg=COLOR_GREEN, bg=BG_CARD).pack(side=tk.LEFT, padx=(0, 14))

        self.skip_btn = tk.Button(right, textvariable=self.skip_btn_var,
                                  command=self._toggle_skip_next,
                                  font=("Segoe UI", 9, "bold"),
                                  bg="#d35400", fg=TEXT_WHITE,
                                  relief=tk.FLAT, padx=10, pady=4, cursor="hand2")
        self.skip_btn.pack(side=tk.LEFT)

    # ── Timetable Table Section ───────────────────────────────────────────────
    def _build_timetable_section(self, parent):
        table_container = tk.Frame(parent, bg=BG_CARD, padx=10, pady=10)
        table_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        # Header bar with Actions
        hdr = tk.Frame(table_container, bg=BG_CARD)
        hdr.pack(fill=tk.X, pady=(0, 8))

        tk.Label(hdr, text="SCHEDULE TIMETABLE", font=("Segoe UI", 10, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD).pack(side=tk.LEFT)

        btn_box = tk.Frame(hdr, bg=BG_CARD)
        btn_box.pack(side=tk.RIGHT)

        actions = [
            ("➕ Add Event", self._add_event_dialog, COLOR_GREEN),
            ("✏ Edit Event", self._edit_selected_event, ACCENT_BLUE),
            ("▶ Test Sound", self._test_selected_event, "#8e44ad"),
            ("🗑 Delete", self._delete_selected_event, COLOR_RED),
            ("💾 Save", self._save_timetable, "#2c3e50"),
        ]
        for txt, cmd, col in actions:
            tk.Button(btn_box, text=txt, command=cmd,
                      font=("Segoe UI", 8, "bold"), bg=col, fg=TEXT_WHITE,
                      relief=tk.FLAT, padx=8, pady=4, cursor="hand2").pack(side=tk.LEFT, padx=3)

        # Treeview Table
        cols = ("time", "name", "intro", "sinhala", "tamil", "english", "outro", "status")
        self.tree = ttk.Treeview(table_container, columns=cols, show="headings", selectmode="browse")

        col_defs = [
            ("time",    "Time",         65),
            ("name",    "Event Name",   190),
            ("intro",   "Intro Chime",  110),
            ("sinhala", "Sinhala (සිං)", 110),
            ("tamil",   "Tamil (தமி)",   110),
            ("english", "English",      110),
            ("outro",   "Outro",        90),
            ("status",  "Status",       60),
        ]
        for col, heading, w in col_defs:
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=w, minwidth=40)

        vsb = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree.bind("<Double-1>", lambda e: self._edit_selected_event())

        self._refresh_table()

    # ── Quick Trigger Soundboard ──────────────────────────────────────────────
    def _build_quick_soundboard(self, parent):
        board = tk.Frame(parent, bg=BG_CARD, padx=12, pady=10, width=220)
        board.pack(side=tk.RIGHT, fill=tk.Y)
        board.pack_propagate(False)

        tk.Label(board, text="MANUAL TRIGGER", font=("Segoe UI", 10, "bold"),
                 fg=ACCENT_GOLD, bg=BG_CARD).pack(anchor="w", pady=(0, 4))
        tk.Label(board, text="Instant bell triggers:", font=("Segoe UI", 8),
                 fg=TEXT_MUTED, bg=BG_CARD).pack(anchor="w", pady=(0, 8))

        triggers = [
            ("🔔 Single Period Bell", "sounds/bell_single.wav", ACCENT_BLUE),
            ("🔔🔔 Double Bell", "sounds/bell_double.wav", ACCENT_BLUE),
            ("🔔🔔🔔 Triple Bell", "sounds/bell_triple.wav", ACCENT_BLUE),
            ("🎵 Interval Recess Chime", "sounds/bell_interval.wav", "#16a085"),
            ("⚠️ Warning Ding", "sounds/bell_warning.wav", ACCENT_GOLD),
            ("📢 Ding-Dong Chime", "sounds/chime_dingdong.wav", "#2980b9"),
            ("🚨 Emergency Evacuation", "sounds/alarm_emergency.wav", COLOR_RED),
        ]

        for label, sound_path, color in triggers:
            tk.Button(board, text=label,
                      command=lambda p=sound_path: self._play_manual_sound(p),
                      font=("Segoe UI", 9, "bold"), bg=color, fg=TEXT_WHITE,
                      relief=tk.FLAT, pady=6, cursor="hand2", anchor="w", padx=10
                      ).pack(fill=tk.X, pady=3)

        tk.Label(board, text="Audio Control:", font=("Segoe UI", 9, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD).pack(anchor="w", pady=(16, 4))

        tk.Button(board, text="⏹ Stop All Sounds", command=self._stop_audio,
                  font=("Segoe UI", 9, "bold"), bg="#5a6577", fg=TEXT_WHITE,
                  relief=tk.FLAT, pady=6, cursor="hand2").pack(fill=tk.X)

    # ── Status Bar ────────────────────────────────────────────────────────────
    def _build_status_bar(self):
        bar = tk.Frame(self.root, bg=BG_CARD_ALT, padx=14, pady=4)
        bar.pack(fill=tk.X, side=tk.BOTTOM)

        tk.Label(bar, textvariable=self.status_var, font=("Segoe UI", 9),
                 fg=TEXT_LIGHT, bg=BG_CARD_ALT).pack(side=tk.LEFT)

        tk.Label(bar, text="Sri Lanka Standard Time (UTC+05:30) | 100% Offline",
                 font=("Segoe UI", 8), fg=TEXT_MUTED, bg=BG_CARD_ALT).pack(side=tk.RIGHT)

    # ── Table Refresh & Event Helpers ─────────────────────────────────────────
    def _refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        def _fmt(val):
            if not val:
                return "—"
            return os.path.basename(val)

        for ev in self.engine.events:
            sounds = ev.get("sounds", {})
            status = "✓ ON" if ev.get("enabled", True) else "✗ OFF"

            self.tree.insert("", "end", iid=str(ev["id"]), values=(
                ev.get("time", ""),
                ev.get("name", ""),
                _fmt(sounds.get("intro", "")),
                _fmt(sounds.get("sinhala", "")),
                _fmt(sounds.get("tamil", "")),
                _fmt(sounds.get("english", "")),
                _fmt(sounds.get("outro", "")),
                status
            ))

    def _get_selected_event(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select Event", "Please select an event row from the timetable.")
            return None
        ev_id = int(sel[0])
        for ev in self.engine.events:
            if ev["id"] == ev_id:
                return ev
        return None

    # ── Actions ───────────────────────────────────────────────────────────────
    def _toggle_power(self):
        active = not self.engine.system_active
        self.engine.set_system_active(active)
        if active:
            self.power_var.set("🟢 SYSTEM ACTIVE")
            self.power_btn.configure(bg=COLOR_GREEN)
            self.status_var.set("Schedule activated. Automatic bells will ring on time.")
        else:
            self.power_var.set("🔴 SYSTEM PAUSED")
            self.power_btn.configure(bg=COLOR_RED)
            self.status_var.set("System PAUSED. Automated bells are temporarily suspended.")

    def _toggle_skip_next(self):
        if self.engine.skipped_event_id:
            self.engine.unskip_bell()
            self.skip_btn_var.set("⏭ Skip Next Bell")
            self.skip_btn.configure(bg="#d35400")
            self.status_var.set("Skip cancelled. Bell will ring as scheduled.")
        else:
            skipped = self.engine.skip_next_bell()
            if skipped:
                self.skip_btn_var.set("↩ Unskip Bell")
                self.skip_btn.configure(bg="#7f8c8d")
                self.status_var.set(f"SKIPPED upcoming bell: {skipped.get('name', '')} ({skipped.get('time', '')})")

    def _trigger_emergency(self):
        path = sound_manager.resolve_sound_path("sounds/alarm_emergency.wav")
        audio_player.play_single(path)
        self.status_var.set("🚨 EMERGENCY ALARM TRIGGERED!")

    def _play_manual_sound(self, rel_path):
        resolved = sound_manager.resolve_sound_path(rel_path)
        if resolved:
            audio_player.play_single(resolved)
            self.status_var.set(f"Playing sound: {os.path.basename(resolved)}")

    def _stop_audio(self):
        audio_player.stop_all()
        self.status_var.set("Audio stopped.")

    def _test_selected_event(self):
        ev = self._get_selected_event()
        if not ev:
            return
        seq = self.engine.get_event_sound_sequence(ev)
        if not seq:
            messagebox.showinfo("No Sounds", f"No audio files are configured for '{ev.get('name', '')}'.")
            return

        names = " -> ".join([os.path.basename(p) for p in seq])
        self.status_var.set(f"Testing sequence for '{ev.get('name')}': {names}")
        audio_player.play_sequence(seq, gap_seconds=0.4,
                                   on_complete=lambda: self.status_var.set(f"Sequence complete for '{ev.get('name')}''"))

    def _delete_selected_event(self):
        ev = self._get_selected_event()
        if not ev:
            return
        if messagebox.askyesno("Delete Event", f"Permanently delete event '{ev.get('name')}' ({ev.get('time')})?"):
            self.engine.events = [e for e in self.engine.events if e["id"] != ev["id"]]
            self._refresh_table()
            self.engine.save_timetable()
            self.status_var.set(f"Deleted event: {ev.get('name')}")

    def _save_timetable(self):
        self.engine.save_timetable()
        messagebox.showinfo("Saved", "Timetable saved successfully.")
        self.status_var.set("Timetable configuration saved.")

    # ── Engine Callbacks (Main GUI Thread Synchronized) ───────────────────────
    def _on_engine_tick(self, now, next_ev, remaining_secs, is_skipped):
        def _gui_update():
            # Update Live Clock
            self.clock_var.set(now.strftime("%H:%M:%S"))
            day_str = now.strftime("%A, %Y-%m-%d")
            self.date_var.set(day_str)

            # Update Next Bell Info
            if next_ev and remaining_secs is not None:
                mins = remaining_secs // 60
                secs = remaining_secs % 60
                self.countdown_var.set(f"{mins:02d}:{secs:02d}")
                self.next_time_var.set(next_ev.get("time", "--:--"))

                if is_skipped:
                    self.next_name_var.set(f"{next_ev.get('name', '')} [SKIPPED]")
                    self.countdown_var.set("SKIPPED")
                    self.skip_btn_var.set("↩ Unskip Bell")
                    self.skip_btn.configure(bg="#7f8c8d")
                else:
                    self.next_name_var.set(next_ev.get("name", ""))
                    self.skip_btn_var.set("⏭ Skip Next Bell")
                    self.skip_btn.configure(bg="#d35400")

                # < 10 minute warning visual cue
                if remaining_secs <= 600 and not is_skipped:
                    if not self._is_near_alert:
                        self._is_near_alert = True
                        self.alert_card.configure(bg=BG_ALERT)
                        self.alert_badge.configure(text="⚠️ UPCOMING IN LESS THAN 10 MINUTES!", fg=ACCENT_GOLD, bg=BG_ALERT)
                else:
                    if self._is_near_alert:
                        self._is_near_alert = False
                        self.alert_card.configure(bg=BG_CARD)
                        self.alert_badge.configure(text="NEXT SCHEDULED BELL", fg=ACCENT_BLUE, bg=BG_CARD)
            else:
                self.countdown_var.set("--:--")
                self.next_name_var.set("No more bells scheduled today")
                self.next_time_var.set("--:--")
                if self._is_near_alert:
                    self._is_near_alert = False
                    self.alert_card.configure(bg=BG_CARD)

        self.root.after(0, _gui_update)

    def _on_event_fired(self, ev, skipped=False):
        def _gui_bell():
            if skipped:
                self.status_var.set(f"Bell was SKIPPED: {ev.get('name')} at {ev.get('time')}")
            else:
                self.status_var.set(f"🔔 RINGING NOW: {ev.get('name')} ({ev.get('time')})")
        self.root.after(0, _gui_bell)

    # ── Add / Edit Event Dialog ───────────────────────────────────────────────
    def _add_event_dialog(self):
        self._open_event_editor(None)

    def _edit_selected_event(self):
        ev = self._get_selected_event()
        if ev:
            self._open_event_editor(ev)

    def _open_event_editor(self, event):
        is_edit = (event is not None)
        dlg = tk.Toplevel(self.root)
        dlg.title("Edit Event" if is_edit else "Add New Event")
        dlg.geometry("740x680")
        dlg.minsize(700, 640)
        dlg.configure(bg=BG_MAIN)
        dlg.grab_set()

        # Event fields
        name_var = tk.StringVar(value=event.get("name", "") if is_edit else "Period")
        time_var = tk.StringVar(value=event.get("time", "08:00") if is_edit else "08:00")
        enabled_var = tk.BooleanVar(value=event.get("enabled", True) if is_edit else True)

        # Day checkboxes
        active_days = set(event.get("days", [1,2,3,4,5]) if is_edit else [1,2,3,4,5])
        day_vars = {}

        # Sounds slots dict: slot_key -> StringVar
        orig_sounds = event.get("sounds", {}) if is_edit else {}
        sound_vars = {
            "intro":   tk.StringVar(value=orig_sounds.get("intro", "")),
            "sinhala": tk.StringVar(value=orig_sounds.get("sinhala", "")),
            "tamil":   tk.StringVar(value=orig_sounds.get("tamil", "")),
            "english": tk.StringVar(value=orig_sounds.get("english", "")),
            "outro":   tk.StringVar(value=orig_sounds.get("outro", ""))
        }

        # ── Top Details Section ──
        details_frame = tk.Frame(dlg, bg=BG_CARD, padx=14, pady=10)
        details_frame.pack(fill=tk.X, padx=12, pady=(10, 6))

        # Row 1: Name and Time
        r1 = tk.Frame(details_frame, bg=BG_CARD)
        r1.pack(fill=tk.X, pady=2)

        tk.Label(r1, text="Event Name:", font=("Segoe UI", 9, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD).pack(side=tk.LEFT)
        tk.Entry(r1, textvariable=name_var, font=("Segoe UI", 10),
                 bg=BG_CARD_ALT, fg=TEXT_WHITE, relief=tk.FLAT, bd=4, width=32).pack(side=tk.LEFT, padx=(6, 16))

        tk.Label(r1, text="Time (HH:MM 24h):", font=("Segoe UI", 9, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD).pack(side=tk.LEFT)
        tk.Entry(r1, textvariable=time_var, font=("Segoe UI", 10),
                 bg=BG_CARD_ALT, fg=ACCENT_GOLD, relief=tk.FLAT, bd=4, width=8).pack(side=tk.LEFT, padx=6)

        tk.Checkbutton(r1, text="Active", variable=enabled_var,
                       font=("Segoe UI", 9, "bold"), bg=BG_CARD, fg=COLOR_GREEN,
                       selectcolor=BG_CARD_ALT, activebackground=BG_CARD).pack(side=tk.LEFT, padx=14)

        # Row 2: Days of week
        r2 = tk.Frame(details_frame, bg=BG_CARD)
        r2.pack(fill=tk.X, pady=(6, 0))
        tk.Label(r2, text="Days:", font=("Segoe UI", 9, "bold"),
                 fg=TEXT_WHITE, bg=BG_CARD).pack(side=tk.LEFT, padx=(0, 8))

        for day_num, day_name in DAYS_NAMES:
            d_var = tk.BooleanVar(value=(day_num in active_days))
            day_vars[day_num] = d_var
            tk.Checkbutton(r2, text=day_name, variable=d_var,
                           font=("Segoe UI", 8), bg=BG_CARD, fg=TEXT_LIGHT,
                           selectcolor=BG_CARD_ALT, activebackground=BG_CARD).pack(side=tk.LEFT, padx=3)

        # ── Audio Pipeline Section ──
        audio_frame = tk.Frame(dlg, bg=BG_CARD, padx=14, pady=10)
        audio_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=6)

        tk.Label(audio_frame, text="AUDIO PLAYBACK CHAIN (PLAYED IN SEQUENTIAL ORDER):",
                 font=("Segoe UI", 9, "bold"), fg=ACCENT_GOLD, bg=BG_CARD).pack(anchor="w", pady=(0, 4))
        tk.Label(audio_frame,
                 text="Select built-in bell or click 'Browse MP3/WAV' to import custom pre-recorded audio from your PC.\nEmpty slots will be automatically skipped.",
                 font=("Segoe UI", 8), fg=TEXT_MUTED, bg=BG_CARD, justify=tk.LEFT).pack(anchor="w", pady=(0, 8))

        slot_definitions = [
            ("intro",   "1. Intro Chime / Bell",   "Bell or chime sound before announcements"),
            ("sinhala", "2. Sinhala (සිංහල)",        "Sinhala voice announcement (MP3/WAV)"),
            ("tamil",   "3. Tamil (தமிழ்)",          "Tamil voice announcement (MP3/WAV - optional)"),
            ("english", "4. English Announcement", "English voice announcement (MP3/WAV)"),
            ("outro",   "5. Outro / Ending Chime", "Optional bell or chime after announcements"),
        ]

        # Helper to play single sound
        def _play_slot(slot_key):
            val = sound_vars[slot_key].get().strip()
            if not val:
                messagebox.showinfo("Empty Slot", "No audio file selected for this slot.", parent=dlg)
                return
            resolved = sound_manager.resolve_sound_path(val)
            if resolved:
                audio_player.play_single(resolved)
            else:
                messagebox.showerror("File Not Found", f"Cannot find audio file: {val}", parent=dlg)

        # Helper to browse and copy
        def _browse_slot(slot_key):
            fpath = filedialog.askopenfilename(
                parent=dlg,
                title="Select Audio File (MP3 or WAV)",
                filetypes=[
                    ("Audio Files (*.mp3;*.wav;*.wma)", "*.mp3;*.wav;*.wma"),
                    ("MP3 Files (*.mp3)", "*.mp3"),
                    ("WAV Files (*.wav)", "*.wav"),
                    ("All Files (*.*)", "*.*")
                ]
            )
            if fpath:
                copied_rel_path = sound_manager.import_sound_file(fpath)
                if copied_rel_path:
                    sound_vars[slot_key].set(copied_rel_path)

        # Built-in sounds quick picker
        builtin_sounds = sound_manager.get_available_sounds()

        for slot_key, slot_title, slot_desc in slot_definitions:
            s_row = tk.Frame(audio_frame, bg=BG_CARD_ALT, padx=8, pady=5)
            s_row.pack(fill=tk.X, pady=3)

            lbl_col = tk.Frame(s_row, bg=BG_CARD_ALT, width=170)
            lbl_col.pack(side=tk.LEFT)
            lbl_col.pack_propagate(False)
            tk.Label(lbl_col, text=slot_title, font=("Segoe UI", 9, "bold"),
                     fg=TEXT_WHITE, bg=BG_CARD_ALT, anchor="w").pack(fill=tk.X)
            tk.Label(lbl_col, text=slot_desc, font=("Segoe UI", 7),
                     fg=TEXT_MUTED, bg=BG_CARD_ALT, anchor="w").pack(fill=tk.X)

            # Entry / Combobox
            combo = ttk.Combobox(s_row, textvariable=sound_vars[slot_key],
                                 values=[""] + [f"sounds/{s}" for s in builtin_sounds],
                                 font=("Segoe UI", 9), width=30)
            combo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6)

            # Browse button
            tk.Button(s_row, text="📁 Browse MP3/WAV", command=lambda k=slot_key: _browse_slot(k),
                      font=("Segoe UI", 8), bg=ACCENT_BLUE, fg=TEXT_WHITE,
                      relief=tk.FLAT, padx=6, pady=2, cursor="hand2").pack(side=tk.LEFT, padx=3)

            # Play button
            tk.Button(s_row, text="▶ Play", command=lambda k=slot_key: _play_slot(k),
                      font=("Segoe UI", 8, "bold"), bg=COLOR_GREEN, fg=TEXT_WHITE,
                      relief=tk.FLAT, padx=6, pady=2, cursor="hand2").pack(side=tk.LEFT, padx=3)

            # Clear button
            tk.Button(s_row, text="✕", command=lambda k=slot_key: sound_vars[k].set(""),
                      font=("Segoe UI", 8), bg="#7f8c8d", fg=TEXT_WHITE,
                      relief=tk.FLAT, padx=5, pady=2, cursor="hand2").pack(side=tk.LEFT, padx=2)

        # ── Test Entire Sequence in Dialog ──
        test_frame = tk.Frame(audio_frame, bg=BG_CARD, pady=6)
        test_frame.pack(fill=tk.X, pady=(8, 0))

        def _test_dialog_sequence():
            seq = []
            for k in ["intro", "sinhala", "tamil", "english", "outro"]:
                val = sound_vars[k].get().strip()
                if val:
                    resolved = sound_manager.resolve_sound_path(val)
                    if resolved and os.path.isfile(resolved):
                        seq.append(resolved)
            if not seq:
                messagebox.showinfo("No Sounds", "No audio slots have been configured to test.", parent=dlg)
                return
            audio_player.play_sequence(seq, gap_seconds=0.4)

        tk.Button(test_frame, text="▶ Test Entire Audio Sequence (Intro -> Si -> Ta -> En -> Outro)",
                  command=_test_dialog_sequence,
                  font=("Segoe UI", 9, "bold"), bg="#8e44ad", fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=12, pady=6, cursor="hand2").pack(side=tk.LEFT)

        tk.Button(test_frame, text="⏹ Stop", command=audio_player.stop_all,
                  font=("Segoe UI", 9, "bold"), bg="#5a6577", fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=10, pady=6, cursor="hand2").pack(side=tk.LEFT, padx=6)

        # ── Bottom Save / Cancel ──
        bot_bar = tk.Frame(dlg, bg=BG_MAIN, padx=12, pady=10)
        bot_bar.pack(fill=tk.X, side=tk.BOTTOM)

        def _save_event_data():
            t_str = time_var.get().strip()
            # Validate time format
            try:
                parts = t_str.split(":")
                assert len(parts) == 2 and 0 <= int(parts[0]) <= 23 and 0 <= int(parts[1]) <= 59
                h = f"{int(parts[0]):02d}"
                m = f"{int(parts[1]):02d}"
                t_str = f"{h}:{m}"
            except Exception:
                messagebox.showerror("Invalid Time", "Please enter time as 24-hour HH:MM (e.g. 07:30 or 13:15).", parent=dlg)
                return

            chosen_days = [d for d, v in day_vars.items() if v.get()]
            if not chosen_days:
                messagebox.showwarning("No Days Selected", "Please select at least one day of the week.", parent=dlg)
                return

            target_sounds = {
                "intro":   sound_vars["intro"].get().strip(),
                "sinhala": sound_vars["sinhala"].get().strip(),
                "tamil":   sound_vars["tamil"].get().strip(),
                "english": sound_vars["english"].get().strip(),
                "outro":   sound_vars["outro"].get().strip(),
            }

            if is_edit:
                event["name"] = name_var.get().strip()
                event["time"] = t_str
                event["enabled"] = enabled_var.get()
                event["days"] = chosen_days
                event["sounds"] = target_sounds
            else:
                new_id = max([e.get("id", 0) for e in self.engine.events], default=0) + 1
                self.engine.events.append({
                    "id": new_id,
                    "name": name_var.get().strip(),
                    "time": t_str,
                    "enabled": enabled_var.get(),
                    "days": chosen_days,
                    "sounds": target_sounds
                })

            # Sort schedule chronologically
            self.engine.events.sort(key=lambda e: e.get("time", ""))
            self.engine.save_timetable()
            self._refresh_table()
            dlg.destroy()
            self.status_var.set(f"Event '{name_var.get()}' saved successfully.")

        tk.Button(bot_bar, text="Cancel", command=dlg.destroy,
                  font=("Segoe UI", 9), bg="#5a6577", fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=14, pady=5, cursor="hand2").pack(side=tk.RIGHT, padx=4)

        tk.Button(bot_bar, text="✓ Save Event", command=_save_event_data,
                  font=("Segoe UI", 10, "bold"), bg=COLOR_GREEN, fg=TEXT_WHITE,
                  relief=tk.FLAT, padx=18, pady=5, cursor="hand2").pack(side=tk.RIGHT, padx=4)

    def _on_close(self):
        self.engine.stop()
        audio_player.stop_all()
        self.root.destroy()
