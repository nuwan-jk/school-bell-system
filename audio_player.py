# audio_player.py
# Offline audio engine for Windows supporting WAV, MP3, and WMA.
# Uses Windows Multimedia MCI (winmm.dll) for non-blocking chained playback.

import ctypes
import os
import threading
import time

_lock = threading.Lock()
_stop_flag = threading.Event()
_is_playing = False
_current_alias = "school_bell_mci"


def _get_short_path(path):
    """Convert long Windows paths with spaces/unicode to safe 8.3 short paths."""
    buf = ctypes.create_unicode_buffer(512)
    ret = ctypes.windll.kernel32.GetShortPathNameW(path, buf, 512)
    if ret > 0 and buf.value:
        return buf.value
    return path


def _mci_send(command):
    """Send an MCI command string to winmm.dll."""
    try:
        winmm = ctypes.windll.winmm
        buf = ctypes.create_unicode_buffer(256)
        ret = winmm.mciSendStringW(command, buf, 256, 0)
        return ret, buf.value
    except Exception:
        return -1, ""


def is_playing():
    """Return True if an audio sequence is currently playing."""
    return _is_playing


def stop_all():
    """Immediately stop all currently playing audio."""
    global _is_playing
    _stop_flag.set()
    _is_playing = False
    _mci_send(f"stop {_current_alias}")
    _mci_send(f"close {_current_alias}")
    _mci_send("close all")


def play_single(filepath, on_complete=None):
    """Play a single WAV or MP3 file asynchronously."""
    play_sequence([filepath], gap_seconds=0, on_complete=on_complete)


def play_sequence(filepaths, gap_seconds=0.4, on_complete=None, on_track_start=None):
    """
    Play an ordered list of audio files sequentially.
    filepaths: list of file paths (WAV, MP3, etc.)
    gap_seconds: pause between consecutive files
    on_complete: callback when all files finish
    on_track_start: callback(filename) when each track starts
    """
    global _is_playing
    stop_all()

    # Filter out empty paths or missing files
    valid_files = [f for f in filepaths if f and os.path.isfile(f)]
    if not valid_files:
        if on_complete:
            on_complete()
        return

    _stop_flag.clear()

    def _worker():
        global _is_playing
        _is_playing = True
        try:
            for file in valid_files:
                if _stop_flag.is_set():
                    break

                if on_track_start:
                    try:
                        on_track_start(os.path.basename(file))
                    except Exception:
                        pass

                abs_path = os.path.abspath(file)
                short_path = _get_short_path(abs_path)

                _mci_send(f"close {_current_alias}")
                open_cmd = f'open "{short_path}" alias {_current_alias}'
                ret, _ = _mci_send(open_cmd)

                if ret == 0:
                    # Play synchronously on this worker thread
                    _mci_send(f"play {_current_alias} wait")
                    _mci_send(f"close {_current_alias}")
                else:
                    # Fallback for WAV using winsound
                    if abs_path.lower().endswith(".wav"):
                        try:
                            import winsound
                            winsound.PlaySound(abs_path, winsound.SND_FILENAME)
                        except Exception:
                            pass

                # Gap between sounds
                if not _stop_flag.is_set() and gap_seconds > 0:
                    time.sleep(gap_seconds)
        finally:
            _is_playing = False
            _mci_send(f"close {_current_alias}")
            if on_complete:
                try:
                    on_complete()
                except Exception:
                    pass

    thread = threading.Thread(target=_worker, daemon=True)
    thread.start()
