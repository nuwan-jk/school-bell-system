# bell_engine.py
# Core scheduling engine that monitors the system clock and triggers sequential audio chains.

import json
import threading
import time
import datetime
import os

import audio_player
import sound_manager

TIMETABLE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "timetable.json")


class BellEngine:
    def __init__(self, on_event_fired=None, on_tick=None):
        self.on_event_fired = on_event_fired
        self.on_tick = on_tick

        self.system_active = True
        self.events = []
        self.skipped_event_id = None
        self._fired_today = set()

        self._running = False
        self._thread = None

        self.load_timetable()

    def load_timetable(self):
        """Load schedule and settings from timetable.json."""
        if not os.path.isfile(TIMETABLE_FILE):
            self.events = []
            return

        try:
            with open(TIMETABLE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.system_active = data.get("system_active", True)
            self.events = data.get("events", [])
        except Exception as e:
            print(f"Error loading timetable: {e}")
            self.events = []

    def save_timetable(self):
        """Save current timetable back to timetable.json."""
        data = {
            "system_active": self.system_active,
            "events": self.events
        }
        with open(TIMETABLE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def set_system_active(self, active: bool):
        """Enable or pause the automatic schedule."""
        self.system_active = active
        self.save_timetable()

    def skip_next_bell(self):
        """Skip the immediately upcoming scheduled bell for today."""
        next_event, _, _ = self.get_next_event()
        if next_event:
            self.skipped_event_id = next_event["id"]
            return next_event
        return None

    def unskip_bell(self):
        """Cancel skip on the upcoming bell."""
        self.skipped_event_id = None

    def get_event_sound_sequence(self, event):
        """
        Extract the ordered list of existing audio files for an event.
        Order: intro -> sinhala -> tamil -> english -> outro
        """
        sounds = event.get("sounds", {})
        ordered_keys = ["intro", "sinhala", "tamil", "english", "outro"]
        sequence = []
        for key in ordered_keys:
            raw_path = sounds.get(key, "").strip()
            if raw_path:
                resolved = sound_manager.resolve_sound_path(raw_path)
                if resolved and os.path.isfile(resolved):
                    sequence.append(resolved)
        return sequence

    def play_event_now(self, event, on_complete=None):
        """Immediately play an event's full sound sequence (manual test or instant bell)."""
        seq = self.get_event_sound_sequence(event)
        if seq:
            audio_player.play_sequence(seq, gap_seconds=0.4, on_complete=on_complete)
        elif on_complete:
            on_complete()

    def get_next_event(self, now=None):
        """
        Find the next scheduled event for today.
        Returns: (event_dict or None, remaining_seconds or None, is_skipped bool)
        """
        if now is None:
            now = datetime.datetime.now()

        today_weekday = now.isoweekday()  # 1=Mon ... 7=Sun
        current_seconds = now.hour * 3600 + now.minute * 60 + now.second

        upcoming = []
        for ev in self.events:
            if not ev.get("enabled", True):
                continue
            days = ev.get("days", [1, 2, 3, 4, 5])
            if today_weekday not in days:
                continue
            time_str = ev.get("time", "")
            try:
                parts = time_str.split(":")
                h, m = int(parts[0]), int(parts[1])
                ev_seconds = h * 3600 + m * 60
                diff = ev_seconds - current_seconds
                if diff > 0:
                    upcoming.append((diff, ev))
            except Exception:
                continue

        if not upcoming:
            return None, None, False

        upcoming.sort(key=lambda x: x[0])
        next_event = upcoming[0][1]
        remaining = upcoming[0][0]
        is_skipped = (self.skipped_event_id == next_event["id"])
        return next_event, remaining, is_skipped

    def _loop(self):
        """Background thread monitoring the clock every second."""
        while self._running:
            now = datetime.datetime.now()
            today_str = now.strftime("%Y-%m-%d")
            today_weekday = now.isoweekday()

            # Next event info for tick callback
            next_ev, remaining_secs, is_skipped = self.get_next_event(now)
            if self.on_tick:
                try:
                    self.on_tick(now, next_ev, remaining_secs, is_skipped)
                except Exception:
                    pass

            # Check if any event triggers right now (at second 0)
            if now.second == 0:
                for ev in self.events:
                    if not ev.get("enabled", True):
                        continue
                    days = ev.get("days", [1, 2, 3, 4, 5])
                    if today_weekday not in days:
                        continue

                    time_str = ev.get("time", "")
                    try:
                        parts = time_str.split(":")
                        if int(parts[0]) == now.hour and int(parts[1]) == now.minute:
                            fire_key = (today_str, ev["id"])
                            if fire_key not in self._fired_today:
                                self._fired_today.add(fire_key)

                                # Check if this event was skipped
                                if self.skipped_event_id == ev["id"]:
                                    self.skipped_event_id = None
                                    if self.on_event_fired:
                                        self.on_event_fired(ev, skipped=True)
                                elif self.system_active:
                                    self.play_event_now(ev)
                                    if self.on_event_fired:
                                        self.on_event_fired(ev, skipped=False)
                    except Exception:
                        continue

            # Keep today's fire history clean
            self._fired_today = {k for k in self._fired_today if k[0] == today_str}

            time.sleep(1)

    def start(self):
        """Start the background scheduler."""
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the background scheduler."""
        self._running = False
