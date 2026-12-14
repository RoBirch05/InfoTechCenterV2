from datetime import datetime
import io
import math
import os
import platform
import random
import shutil
import struct
import subprocess
import tempfile
import threading
import time
import tkinter as tk
import wave

VERSION = "v1.4"

try:
    import winsound  # type: ignore

    HAS_WINSOUND = True
except ImportError:
    winsound = None
    HAS_WINSOUND = False

# 1999 Toyota 4Runner TRD dark theme
BG_MAIN = "#0E0F12"
BG_CARD = "#17191F"
BG_CARD_ALT = "#1D2028"
BORDER_SUBTLE = "#2A2E39"
TOYOTA_RED = "#EB0A1E"
TOYOTA_RED_DARK = "#B50717"
TEXT_PRIMARY = "#F8FAFC"
TEXT_MUTED = "#94A3B8"
ACCENT_BLUE = "#38BDF8"
GREEN_OK = "#22C55E"
AMBER_WARN = "#F59E0B"

SAMPLE_RATE = 22050

NOTE_SEMITONES = {
    "C": -9,
    "C#": -8,
    "Db": -8,
    "D": -7,
    "D#": -6,
    "Eb": -6,
    "E": -5,
    "F": -4,
    "F#": -3,
    "Gb": -3,
    "G": -2,
    "G#": -1,
    "Ab": -1,
    "A": 0,
    "A#": 1,
    "Bb": 1,
    "B": 2,
}


def note_to_freq(note: str | None) -> float:
    if not note or note == "-":
        return 0.0
    pitch = note[:-1]
    octave = int(note[-1])
    semitone_from_a4 = NOTE_SEMITONES[pitch] + (octave - 4) * 12
    return 440.0 * (2.0 ** (semitone_from_a4 / 12.0))


# Each song uses 4 bars of 16 steps (64 eighth-note steps) with distinct guitar,
# bassline, and drum patterns—no synth/beep waveforms, just string/pluck guitar,
# upright/electric bass, and acoustic-style drum hits.
# Guitar tokens:
#   - single note like "E4" -> plucked string
#   - chord tuple/list like ("E3", "B3", "E4") -> strummed/arpeggiated guitar voicing
#   - "-" -> let ring / mute pause
BUILT_IN_SONGS = [
    {
        "name": "Front Porch Fingerpick",
        "bpm": 96,
        "guitar_feel": "fingerpick",
        "bass_feel": "warm",
        "bars": 4,
        "guitar": [
            # Bar 1: G major fingerpicking
            ("G3", "B3", "D4"), "G4", "D4", "B3", ("G3", "B3", "D4"), "G4", "B3", "D4",
            ("G3", "B3", "D4"), "G4", "D4", "B3", "A3", "B3", "D4", "-",
            # Bar 2: Em7 fingerpicking
            ("E3", "B3", "G4"), "B4", "G4", "E4", ("E3", "B3", "G4"), "B4", "G4", "D4",
            ("E3", "B3", "G4"), "B4", "G4", "E4", "D4", "B3", "G3", "-",
            # Bar 3: C major fingerpicking
            ("C3", "G3", "E4"), "G4", "E4", "C4", ("C3", "G3", "E4"), "G4", "E4", "C4",
            ("C3", "G3", "E4"), "G4", "E4", "D4", "C4", "B3", "A3", "-",
            # Bar 4: D major turnaround into G
            ("D3", "A3", "F#4"), "A4", "F#4", "D4", ("D3", "A3", "F#4"), "A4", "F#4", "E4",
            ("D3", "A3", "F#4"), "A4", "F#4", "D4", "B3", "A3", "G3", "-",
        ],
        "bass": [
            "G2", "-", "-", "D2", "G2", "-", "B2", "-",
            "G2", "-", "-", "D2", "G2", "A2", "B2", "-",
            "E2", "-", "-", "B1", "E2", "-", "G2", "-",
            "E2", "-", "-", "B1", "E2", "D2", "B1", "-",
            "C2", "-", "-", "G1", "C2", "-", "E2", "-",
            "C2", "-", "-", "G1", "C2", "B1", "A1", "-",
            "D2", "-", "-", "A1", "D2", "-", "F#2", "-",
            "D2", "-", "-", "A1", "D2", "C2", "B1", "A1",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "SH", "KH", "SH",
        ],
    },
    {
        "name": "Texas Shuffle Riffs",
        "bpm": 124,
        "guitar_feel": "blues_riff",
        "bass_feel": "walk",
        "bars": 4,
        "guitar": [
            # Bar 1: A blues shuffle riff
            ("A3", "E4"), "-", ("A3", "E4"), ("C4", "G4"),
            ("D4", "A4"), "-", ("C4", "G4"), ("A3", "E4"),
            ("A3", "E4"), "C4", "D4", "E4",
            "G4", "E4", "D4", "C4",
            # Bar 2: D blues shuffle riff
            ("D3", "A3"), "-", ("D3", "A3"), ("F3", "C4"),
            ("G3", "D4"), "-", ("F3", "C4"), ("D3", "A3"),
            ("D3", "A3"), "F3", "G3", "A3",
            "C4", "A3", "G3", "F3",
            # Bar 3: Back to A with lively double-stops
            ("A3", "E4"), "G4", "A4", "G4",
            ("E4", "C4"), "D4", "E4", "-",
            ("A3", "E4"), "-", ("A3", "E4"), ("C4", "G4"),
            ("D4", "A4"), "C4", "A3", "-",
            # Bar 4: E7 to D7 turnaround
            ("E3", "B3"), "-", ("E3", "B3"), ("G3", "D4"),
            ("E3", "B3"), "D4", "B3", "G3",
            ("D3", "A3"), "-", ("D3", "A3"), ("F3", "C4"),
            ("E3", "B3"), "G#3", "B3", "E4",
        ],
        "bass": [
            "A1", "C2", "E2", "F#2", "G2", "F#2", "E2", "C2",
            "A1", "C2", "E2", "F#2", "G2", "E2", "C2", "A1",
            "D2", "F2", "A2", "B2", "C3", "B2", "A2", "F2",
            "D2", "F2", "A2", "B2", "C3", "A2", "F2", "D2",
            "A1", "C2", "E2", "F#2", "G2", "F#2", "E2", "C2",
            "A1", "C2", "E2", "F#2", "G2", "E2", "C2", "A1",
            "E2", "G#2", "B2", "D3", "E2", "G#2", "B2", "E2",
            "D2", "F#2", "A2", "C3", "E2", "F2", "F#2", "G#2",
        ],
        "drums": [
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "KO", "SH", "KO",
            "KH", "KO", "SH", "KO", "KH", "SH", "KH", "SH",
        ],
    },
    {
        "name": "Canyon Campfire Strum",
        "bpm": 88,
        "guitar_feel": "strum",
        "bass_feel": "warm",
        "bars": 4,
        "guitar": [
            # Bar 1: C major open strum
            ("C3", "G3", "C4", "E4"), "-", ("C3", "G3", "C4", "E4"), "G4",
            ("C3", "G3", "C4", "E4"), "E4", ("C3", "G3", "C4", "E4"), "D4",
            # Bar 2: Am7 strum
            ("A2", "E3", "C4", "E4"), "-", ("A2", "E3", "C4", "E4"), "G4",
            ("A2", "E3", "C4", "E4"), "E4", ("A2", "E3", "C4", "E4"), "C4",
            # Bar 3: F major strum
            ("F2", "C3", "F3", "A3"), "-", ("F2", "C3", "F3", "A3"), "C4",
            ("F2", "C3", "F3", "A3"), "A3", ("F2", "C3", "F3", "A3"), "G3",
            # Bar 4: G major to C
            ("G2", "D3", "G3", "B3"), "-", ("G2", "D3", "G3", "B3"), "D4",
            ("G2", "D3", "G3", "B3"), "B3", ("C3", "G3", "E4"), "-",
        ],
        "bass": [
            "C2", "-", "-", "G1", "C2", "-", "E2", "-",
            "C2", "-", "-", "G1", "C2", "-", "G1", "-",
            "A1", "-", "-", "E1", "A1", "-", "C2", "-",
            "A1", "-", "-", "E1", "A1", "-", "E1", "-",
            "F1", "-", "-", "C1", "F1", "-", "A1", "-",
            "F1", "-", "-", "C1", "F1", "-", "C1", "-",
            "G1", "-", "-", "D1", "G1", "-", "B1", "-",
            "G1", "-", "D1", "G1", "C2", "-", "G1", "-",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KH",
        ],
    },
    {
        "name": "Highway Power Groove",
        "bpm": 134,
        "guitar_feel": "power_chord",
        "bass_feel": "punch",
        "bars": 4,
        "guitar": [
            # Bar 1: E5 power chug & lead fill
            ("E3", "B3", "E4"), ("E3", "B3", "E4"), "-", ("E3", "B3", "E4"),
            ("G3", "D4", "G4"), "-", ("A3", "E4", "A4"), "-",
            ("E3", "B3", "E4"), ("E3", "B3", "E4"), "G4", "A4",
            "B4", "A4", "G4", "E4",
            # Bar 2: C5 -> D5 power chords
            ("C3", "G3", "C4"), ("C3", "G3", "C4"), "-", ("C3", "G3", "C4"),
            ("C3", "G3", "C4"), "D4", "E4", "G4",
            ("D3", "A3", "D4"), ("D3", "A3", "D4"), "-", ("D3", "A3", "D4"),
            "E4", "D4", "B3", "A3",
            # Bar 3: G5 -> D5 -> E5
            ("G2", "D3", "G3"), ("G2", "D3", "G3"), "-", ("G2", "D3", "G3"),
            ("D3", "A3", "D4"), ("D3", "A3", "D4"), "-", ("D3", "A3", "D4"),
            ("E3", "B3", "E4"), ("E3", "B3", "E4"), "B4", "A4",
            "G4", "E4", "D4", "B3",
            # Bar 4: Rock cadence
            ("C3", "G3", "C4"), "-", ("D3", "A3", "D4"), "-",
            ("E3", "B3", "E4"), "G4", "A4", "B4",
            ("D3", "A3", "D4"), "-", ("B2", "F#3", "B3"), "-",
            ("E3", "B3", "E4"), "-", ("E3", "B3", "E4"), "-",
        ],
        "bass": [
            "E2", "E2", "E2", "E2", "G2", "G2", "A2", "A2",
            "E2", "E2", "E2", "E2", "E2", "G2", "A2", "B2",
            "C2", "C2", "C2", "C2", "C2", "C2", "D2", "E2",
            "D2", "D2", "D2", "D2", "D2", "D2", "B1", "A1",
            "G1", "G1", "G1", "G1", "D2", "D2", "D2", "D2",
            "E2", "E2", "E2", "E2", "E2", "D2", "B1", "A1",
            "C2", "C2", "D2", "D2", "E2", "E2", "G2", "A2",
            "D2", "D2", "B1", "B1", "E2", "-", "E2", "-",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "KH", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "KH", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "KH", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "KO", "KH", "H", "SH", "KO",
            "KH", "KH", "SH", "KO", "KH", "SH", "KS", "KH",
        ],
    },
    {
        "name": "Funky 4x4 Guitar",
        "bpm": 108,
        "guitar_feel": "funk_chop",
        "bass_feel": "funk_bass",
        "bars": 4,
        "guitar": [
            # Bar 1: Em7 / A7 syncopated chops
            ("E3", "G3", "B3", "D4"), "-", "-", ("E3", "G3", "B3", "D4"),
            "-", ("E3", "G3", "B3", "D4"), "G4", "A4",
            ("A3", "G4", "C#5"), "-", "-", ("A3", "G4", "C#5"),
            "-", "E4", "D4", "C#4",
            # Bar 2: Dm7 / G7 chops
            ("D3", "F3", "A3", "C4"), "-", "-", ("D3", "F3", "A3", "C4"),
            "-", ("D3", "F3", "A3", "C4"), "F4", "G4",
            ("G3", "F4", "B4"), "-", "-", ("G3", "F4", "B4"),
            "-", "D4", "C4", "B3",
            # Bar 3: Cmaj7 -> Bm7 -> Am7
            ("C3", "E3", "G3", "B3"), "-", "E4", "G4",
            "-", "E4", "D4", "B3",
            ("B2", "F#3", "A3", "D4"), "-", "F#4", "A4",
            ("A2", "E3", "G3", "C4"), "-", "E4", "D4",
            # Bar 4: Turnaround
            ("G2", "D3", "F3", "B3"), "-", "D4", "F4",
            ("F#2", "C#3", "E3", "A3"), "-", "C#4", "E4",
            ("E3", "G3", "B3", "D4"), "-", ("A3", "G4", "C#5"), "-",
            ("E3", "G3", "B3", "D4"), "-", "-", "-",
        ],
        "bass": [
            "E1", "-", "E2", "E1", "G1", "-", "E1", "G1",
            "A1", "-", "A2", "A1", "G1", "F#1", "E1", "D1",
            "D2", "-", "D3", "D2", "F2", "-", "D2", "F2",
            "G1", "-", "G2", "G1", "F1", "E1", "D1", "B1",
            "C2", "-", "C3", "C2", "G1", "-", "E2", "D2",
            "B1", "-", "B2", "B1", "A1", "-", "A2", "G1",
            "G1", "-", "G2", "F#1", "F#1", "-", "F#2", "E1",
            "E2", "-", "A1", "-", "E2", "G1", "E2", "-",
        ],
        "drums": [
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "H", "KH", "SH", "KO",
            "KH", "H", "SH", "KH", "KH", "SH", "KH", "SH",
        ],
    },
    {
        "name": "Blue Ridge Waltz",
        "bpm": 102,
        "guitar_feel": "fingerpick",
        "bass_feel": "warm",
        "bars": 4,
        "guitar": [
            # Bar 1: D major picking
            ("D3", "A3", "F#4"), "A4", "F#4", ("D3", "A3", "F#4"), "A4", "F#4",
            "E4", "F#4", "G4", "A4", "F#4", "D4", "A3", "-",
            # Bar 2: Bm picking
            ("B2", "F#3", "D4"), "F#4", "D4", ("B2", "F#3", "D4"), "F#4", "D4",
            "C#4", "D4", "E4", "F#4", "D4", "B3", "F#3", "-",
            # Bar 3: G major picking
            ("G2", "D3", "B3"), "D4", "B3", ("G2", "D3", "B3"), "D4", "B3",
            "A3", "B3", "C4", "D4", "B3", "G3", "D3", "-",
            # Bar 4: A7 to D
            ("A2", "E3", "C#4"), "E4", "C#4", ("A2", "E3", "C#4"), "E4", "C#4",
            "G4", "F#4", "E4", "D4", ("D3", "A3", "F#4"), "-", "-", "-",
        ],
        "bass": [
            "D2", "-", "A1", "D2", "-", "F#2", "A2", "-",
            "D2", "-", "A1", "D2", "-", "A1", "D2", "-",
            "B1", "-", "F#1", "B1", "-", "D2", "F#2", "-",
            "B1", "-", "F#1", "B1", "-", "F#1", "B1", "-",
            "G1", "-", "D1", "G1", "-", "B1", "D2", "-",
            "G1", "-", "D1", "G1", "-", "D1", "G1", "-",
            "A1", "-", "E1", "A1", "-", "C#2", "E2", "-",
            "A1", "-", "E1", "A1", "D2", "-", "A1", "D2",
        ],
        "drums": [
            "KH", "H", "SH", "KH", "H", "SH", "KH", "H",
            "SH", "KH", "H", "SH", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KH", "H", "SH", "KH", "H",
            "SH", "KH", "H", "SH", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KH", "H", "SH", "KH", "H",
            "SH", "KH", "H", "SH", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KH", "H", "SH", "KH", "H",
            "SH", "KH", "H", "SH", "KH", "SH", "KH", "-",
        ],
    },
    {
        "name": "Overland Country Rock",
        "bpm": 120,
        "guitar_feel": "strum",
        "bass_feel": "walk",
        "bars": 4,
        "guitar": [
            # Bar 1: G major country strum & lick
            ("G3", "B3", "D4"), "B3", "D4", "E4", "G4", "E4", "D4", "B3",
            ("G3", "B3", "D4"), "B3", "A3", "G3", "A3", "B3", "D4", "-",
            # Bar 2: C major country strum & lick
            ("C3", "E3", "G4"), "E4", "G4", "A4", "C5", "A4", "G4", "E4",
            ("C3", "E3", "G4"), "E4", "D4", "C4", "A3", "G3", "A3", "-",
            # Bar 3: D7 country strum & lick
            ("D3", "F#3", "C4"), "A3", "C4", "D4", "F#4", "E4", "D4", "C4",
            ("D3", "F#3", "C4"), "A3", "G3", "F#3", "E3", "D3", "F#3", "-",
            # Bar 4: Back to G
            ("G3", "B3", "D4"), "B3", "D4", "G4", "B4", "A4", "G4", "E4",
            "D4", "B3", "A3", "G3", ("G2", "D3", "G3", "B3"), "-", "-", "-",
        ],
        "bass": [
            "G2", "B2", "D3", "B2", "G2", "D2", "B1", "D2",
            "G2", "B2", "D3", "B2", "G2", "A2", "B2", "D3",
            "C2", "E2", "G2", "E2", "C2", "G1", "E1", "G1",
            "C2", "E2", "G2", "E2", "C2", "B1", "A1", "G1",
            "D2", "F#2", "A2", "F#2", "D2", "A1", "F#1", "A1",
            "D2", "F#2", "A2", "F#2", "D2", "C2", "B1", "A1",
            "G2", "B2", "D3", "B2", "G2", "E2", "D2", "B1",
            "G1", "B1", "D2", "G2", "G1", "-", "D1", "G1",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KO", "KH", "SH", "KH", "SH",
        ],
    },
    {
        "name": "Late Night Minor Blues",
        "bpm": 84,
        "guitar_feel": "blues_riff",
        "bass_feel": "warm",
        "bars": 4,
        "guitar": [
            # Bar 1: Am minor blues phrase
            ("A3", "C4", "E4"), "-", "G4", "E4", "D4", "C4", "A3", "-",
            "C4", "D4", "E4", "G4", "A4", "G4", "E4", "-",
            # Bar 2: Dm7 phrase
            ("D3", "F3", "A3"), "-", "F4", "E4", "D4", "C4", "A3", "-",
            "D4", "E4", "F4", "A4", "G4", "F4", "E4", "-",
            # Bar 3: Am phrase
            ("A3", "C4", "E4"), "-", "A4", "G4", "E4", "C4", "A3", "-",
            "G4", "E4", "D4", "C4", "D4", "E4", "A3", "-",
            # Bar 4: E7#9 to Am
            ("E3", "G#3", "D4", "G4"), "-", "F4", "E4", "D4", "B3", "G#3", "-",
            "E3", "G#3", "B3", "E4", ("A2", "E3", "A3", "C4"), "-", "-", "-",
        ],
        "bass": [
            "A1", "-", "E2", "-", "A1", "-", "G1", "E1",
            "A1", "-", "E2", "-", "A1", "G1", "E1", "C1",
            "D2", "-", "A2", "-", "D2", "-", "C2", "A1",
            "D2", "-", "A2", "-", "D2", "C2", "B1", "G#1",
            "A1", "-", "E2", "-", "A1", "-", "G1", "E1",
            "A1", "-", "E2", "-", "A1", "G1", "F1", "E1",
            "E2", "-", "B2", "-", "E2", "-", "D2", "B1",
            "E2", "-", "G#2", "B2", "A1", "-", "E1", "A1",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "KO", "KH", "SH", "KH", "-",
        ],
    },
    {
        "name": "Red Dirt Driving Beat",
        "bpm": 126,
        "guitar_feel": "power_chord",
        "bass_feel": "punch",
        "bars": 4,
        "guitar": [
            # Bar 1: D5 -> G5 driving rhythm
            ("D3", "A3", "D4"), ("D3", "A3", "D4"), "F#4", "A4",
            ("G2", "D3", "G3"), ("G2", "D3", "G3"), "B4", "A4",
            ("D3", "A3", "D4"), ("D3", "A3", "D4"), "F#4", "E4",
            "D4", "B3", "A3", "F#3",
            # Bar 2: Bm -> G -> A
            ("B2", "F#3", "B3"), ("B2", "F#3", "B3"), "D4", "F#4",
            ("G2", "D3", "G3"), ("G2", "D3", "G3"), "B3", "D4",
            ("A2", "E3", "A3"), ("A2", "E3", "A3"), "C#4", "E4",
            "F#4", "E4", "D4", "C#4",
            # Bar 3: G -> A -> D
            ("G2", "D3", "G3"), ("G2", "D3", "G3"), "A3", "B3",
            ("A2", "E3", "A3"), ("A2", "E3", "A3"), "B3", "C#4",
            ("D3", "A3", "D4"), ("D3", "A3", "D4"), "E4", "F#4",
            "G4", "F#4", "E4", "D4",
            # Bar 4: Driving finish
            ("G2", "D3", "G3"), "-", ("A2", "E3", "A3"), "-",
            ("D3", "A3", "D4"), "F#4", "A4", "D5",
            ("G2", "D3", "G3"), "-", ("A2", "E3", "A3"), "-",
            ("D3", "A3", "D4"), "-", ("D3", "A3", "D4"), "-",
        ],
        "bass": [
            "D2", "D2", "D2", "D2", "G1", "G1", "G1", "G1",
            "D2", "D2", "D2", "D2", "D2", "C2", "B1", "A1",
            "B1", "B1", "B1", "B1", "G1", "G1", "G1", "G1",
            "A1", "A1", "A1", "A1", "A1", "G1", "F#1", "E1",
            "G1", "G1", "G1", "G1", "A1", "A1", "A1", "A1",
            "D2", "D2", "D2", "D2", "D2", "E2", "F#2", "G2",
            "G1", "G1", "A1", "A1", "D2", "D2", "F#2", "A2",
            "G1", "G1", "A1", "A1", "D2", "-", "D2", "-",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KO",
            "KH", "H", "SH", "KO", "KH", "H", "SH", "KO",
            "KH", "KH", "SH", "KO", "KH", "SH", "KS", "KH",
        ],
    },
    {
        "name": "Coastline Clean Arpeggio",
        "bpm": 104,
        "guitar_feel": "fingerpick",
        "bass_feel": "warm",
        "bars": 4,
        "guitar": [
            # Bar 1: Fmaj7 clean plucked voicing
            ("F2", "C3", "A3", "E4"), "C4", "A3", "E4",
            ("F2", "C3", "A3", "E4"), "G4", "E4", "C4",
            ("F2", "C3", "A3", "E4"), "A3", "C4", "E4",
            "G4", "A4", "G4", "E4",
            # Bar 2: Em7 clean plucked voicing
            ("E2", "B2", "G3", "D4"), "B3", "G3", "D4",
            ("E2", "B2", "G3", "D4"), "E4", "D4", "B3",
            ("E2", "B2", "G3", "D4"), "G3", "B3", "D4",
            "E4", "D4", "B3", "G3",
            # Bar 3: Dm7 clean plucked voicing
            ("D2", "A2", "F3", "C4"), "A3", "F3", "C4",
            ("D2", "A2", "F3", "C4"), "D4", "C4", "A3",
            ("D2", "A2", "F3", "C4"), "F3", "A3", "C4",
            "E4", "D4", "C4", "A3",
            # Bar 4: Cmaj7 -> G6 -> Fmaj7
            ("C2", "G2", "E3", "B3"), "G3", "E3", "B3",
            ("G2", "D3", "B3", "E4"), "D4", "B3", "G3",
            ("F2", "C3", "A3", "E4"), "C4", "A3", "G3",
            ("C3", "G3", "E4", "B4"), "-", "-", "-",
        ],
        "bass": [
            "F1", "-", "-", "C1", "F1", "-", "A1", "-",
            "F1", "-", "-", "C1", "F1", "-", "C1", "-",
            "E1", "-", "-", "B0", "E1", "-", "G1", "-",
            "E1", "-", "-", "B0", "E1", "-", "B0", "-",
            "D1", "-", "-", "A0", "D1", "-", "F1", "-",
            "D1", "-", "-", "A0", "D1", "-", "A0", "-",
            "C1", "-", "-", "G0", "G1", "-", "D1", "G1",
            "F1", "-", "C1", "F1", "C2", "-", "G1", "C1",
        ],
        "drums": [
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "H",
            "KH", "H", "SH", "H", "KH", "H", "SH", "KH",
        ],
    },
]


def _pluck_string(
    freq: float, step_pos: float, step_dur: float, feel: str, string_index: int = 0
) -> float:
    """Karplus-Strong style damped plucked string (no square/saw synth buzz)."""
    if freq <= 0.0:
        return 0.0

    # Slight human timing/strum stagger across chord notes
    stagger = max(0.0, string_index) * 0.014
    t = step_pos - stagger
    if t < 0.0:
        return 0.0

    # Pick transient click + harmonic string decay
    attack = min(1.0, t / 0.0025)
    decay_rate = {
        "fingerpick": 3.4,
        "strum": 2.4,
        "blues_riff": 4.2,
        "power_chord": 3.0,
        "funk_chop": 7.5,
    }.get(feel, 3.5)

    env = attack * math.exp(-decay_rate * t)
    # Higher harmonics decay faster like a real vibrating string
    h1 = math.sin(2.0 * math.pi * freq * t)
    h2 = (0.55 * math.exp(-4.0 * t)) * math.sin(2.0 * math.pi * freq * 2.0 * t)
    h3 = (0.28 * math.exp(-7.0 * t)) * math.sin(2.0 * math.pi * freq * 3.0 * t)
    h4 = (0.14 * math.exp(-11.0 * t)) * math.sin(2.0 * math.pi * freq * 4.0 * t)

    string_wave = h1 + h2 + h3 + h4
    if feel == "power_chord":
        string_wave = math.tanh(string_wave * 1.45)

    gain = {
        "fingerpick": 0.22,
        "strum": 0.16,
        "blues_riff": 0.21,
        "power_chord": 0.17,
        "funk_chop": 0.18,
    }.get(feel, 0.20)

    return gain * env * string_wave


def _guitar_token_sample(
    token: str | tuple[str, ...] | list[str] | None,
    step_pos: float,
    step_dur: float,
    feel: str,
) -> float:
    if not token or token == "-":
        return 0.0
    if isinstance(token, (tuple, list)):
        notes = list(token)
    else:
        notes = [token]

    total = 0.0
    for idx, n in enumerate(notes):
        freq = note_to_freq(n)
        if freq > 0.0:
            total += _pluck_string(freq, step_pos, step_dur, feel, idx)
    return total


def _bass_sample(
    freq: float, step_pos: float, step_dur: float, feel: str
) -> float:
    """Warm plucked bassline (fundamental + soft octave/fifth)."""
    if freq <= 0.0:
        return 0.0

    attack = min(1.0, step_pos / 0.005)
    decay = 5.2 if feel == "funk_bass" else 3.2
    env = attack * math.exp(-decay * step_pos)

    f1 = math.sin(2.0 * math.pi * freq * step_pos)
    f2 = (0.32 * math.exp(-5.0 * step_pos)) * math.sin(2.0 * math.pi * freq * 2.0 * step_pos)
    f3 = (0.12 * math.exp(-9.0 * step_pos)) * math.sin(2.0 * math.pi * freq * 3.0 * step_pos)

    gain = 0.36 if feel in ("funk_bass", "punch") else 0.32
    return gain * env * (f1 + f2 + f3)


def _drum_sample(
    pattern_token: str, step_pos: float, rng: random.Random
) -> float:
    """Acoustic-style kick, snare, and hi-hat."""
    val = 0.0
    if "K" in pattern_token and step_pos < 0.16:
        # Warm thump kick
        pitch = 115.0 * math.exp(-28.0 * step_pos) + 46.0
        amp = 0.46 * math.exp(-19.0 * step_pos)
        val += amp * math.sin(2.0 * math.pi * pitch * step_pos)
    if "S" in pattern_token and step_pos < 0.14:
        # Snare drum with shell tone + brush/snare wire noise
        amp = 0.27 * math.exp(-24.0 * step_pos)
        wire = rng.uniform(-1.0, 1.0)
        shell = math.sin(2.0 * math.pi * 175.0 * step_pos)
        val += amp * (0.72 * wire + 0.28 * shell)
    if "O" in pattern_token and step_pos < 0.16:
        amp = 0.11 * math.exp(-16.0 * step_pos)
        val += amp * rng.uniform(-1.0, 1.0)
    elif "H" in pattern_token and step_pos < 0.045:
        amp = 0.09 * math.exp(-55.0 * step_pos)
        val += amp * rng.uniform(-1.0, 1.0)
    return val


def get_song_duration(song: dict) -> float:
    bpm = max(60, int(song.get("bpm", 110)))
    bars = max(1, int(song.get("bars", 4)))
    step_dur = 30.0 / bpm
    steps_per_bar = len(song["guitar"]) // bars
    return step_dur * steps_per_bar * bars


def build_song_wav_bytes(
    song: dict, volume_pct: int = 65, start_sec: float = 0.0
) -> tuple[bytes, float]:
    """Synthesize a guitar + bass + drums WAV starting at start_sec; returns (bytes, total_dur)."""
    master_gain = max(0.0, min(1.0, volume_pct / 100.0))
    bpm = max(60, int(song.get("bpm", 110)))
    bars = max(1, int(song.get("bars", 4)))
    g_feel = song.get("guitar_feel", "fingerpick")
    b_feel = song.get("bass_feel", "warm")

    step_dur = 30.0 / bpm
    total_steps = len(song["guitar"])
    total_duration = step_dur * total_steps

    clamped_start = max(0.0, min(start_sec, max(0.0, total_duration - 0.05)))
    first_step = min(total_steps - 1, int(clamped_start / step_dur))
    first_step_offset_sec = max(0.0, clamped_start - (first_step * step_dur))

    rng = random.Random(101)
    buf = io.BytesIO()

    with wave.open(buf, "wb") as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)

        samples_per_step = max(1, int(SAMPLE_RATE * step_dur))
        frames = bytearray()

        for step_idx in range(first_step, total_steps):
            g_tok = song["guitar"][step_idx]
            b_freq = note_to_freq(song["bass"][step_idx])
            d_tok = song["drums"][step_idx]

            start_sample = (
                int(SAMPLE_RATE * first_step_offset_sec)
                if step_idx == first_step
                else 0
            )
            for i in range(start_sample, samples_per_step):
                step_pos = i / SAMPLE_RATE
                mix = (
                    _guitar_token_sample(g_tok, step_pos, step_dur, g_feel)
                    + _bass_sample(b_freq, step_pos, step_dur, b_feel)
                    + _drum_sample(d_tok, step_pos, rng)
                ) * master_gain

                sat = math.tanh(mix * 1.2)
                frames.extend(
                    struct.pack("<h", int(max(-1.0, min(1.0, sat)) * 32767))
                )

        wav_file.writeframes(bytes(frames))

    return buf.getvalue(), total_duration


class SimpleSoundPlayer:
    """Plays generated WAV songs using built-in tools without extra packages."""

    def __init__(self):
        self._proc = None
        self._temp_path = None
        self._linux_cmd = None
        if not HAS_WINSOUND and platform.system() == "Linux":
            for cmd in ("paplay", "aplay"):
                if shutil.which(cmd):
                    self._linux_cmd = cmd
                    break

    def can_play(self) -> bool:
        if HAS_WINSOUND:
            return True
        if platform.system() == "Darwin" and shutil.which("afplay"):
            return True
        if self._linux_cmd:
            return True
        return False

    def stop(self):
        if HAS_WINSOUND and winsound is not None:
            try:
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass
        self._proc = None
        temp_path = self._temp_path
        self._temp_path = None
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except Exception:
                pass

    def play_wav_bytes(self, wav_bytes: bytes, loop: bool = False):
        self.stop()

        fd, path = tempfile.mkstemp(suffix=".wav")
        with os.fdopen(fd, "wb") as f:
            f.write(wav_bytes)
        self._temp_path = path

        if HAS_WINSOUND and winsound is not None:
            flags = winsound.SND_FILENAME | winsound.SND_ASYNC
            if loop:
                flags |= winsound.SND_LOOP
            winsound.PlaySound(path, flags)
            return

        def _run_subprocess():
            sys_name = platform.system()
            while True:
                if sys_name == "Darwin" and shutil.which("afplay"):
                    cmd = ["afplay", path]
                elif self._linux_cmd:
                    cmd = [self._linux_cmd, path]
                else:
                    break
                self._proc = subprocess.Popen(
                    cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
                )
                self._proc.wait()
                if not loop or self._temp_path != path:
                    break

        threading.Thread(target=_run_subprocess, daemon=True).start()


class SimpleAudioApp:
    """800x480 guitar, bass & drums player with seamless volume & auto-next song."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"1999 Toyota 4Runner - Cabin Audio ({VERSION})")
        self.root.geometry("800x480")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_MAIN)

        self.player = SimpleSoundPlayer()
        self.song_idx = 0
        self.volume = 65
        self.muted = False
        self.loop_song = False
        self.is_playing = False

        self._song_duration = get_song_duration(BUILT_IN_SONGS[0])
        self._segment_start_mono = 0.0
        self._segment_start_pos = 0.0

        self._clock_job = None
        self._advance_job = None

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._build_ui()
        self._update_clock()
        self._poll_next_song()

    def _current_pos_sec(self) -> float:
        if not self.is_playing:
            return self._segment_start_pos
        elapsed = max(0.0, time.monotonic() - self._segment_start_mono)
        pos = self._segment_start_pos + elapsed
        if self.loop_song and self._song_duration > 0:
            return pos % self._song_duration
        return min(pos, self._song_duration)

    def _build_ui(self):
        tk.Frame(self.root, bg=TOYOTA_RED, height=6).pack(fill="x", side="top")
        tk.Frame(self.root, bg=TOYOTA_RED, height=4).pack(fill="x", side="bottom")

        container = tk.Frame(self.root, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=24, pady=10)

        # Header
        hdr = tk.Frame(container, bg=BG_MAIN)
        hdr.pack(fill="x", pady=(0, 8))

        left = tk.Frame(hdr, bg=BG_MAIN)
        left.pack(side="left", anchor="w")

        tk.Label(
            left,
            text=f"1999 TOYOTA 4RUNNER  •  GUITAR / BASS / DRUMS {VERSION.upper()}",
            font=("Helvetica", 10, "bold"),
            fg=TOYOTA_RED,
            bg=BG_MAIN,
        ).pack(anchor="w")

        tk.Label(
            left,
            text="CABIN STRING & GROOVE PLAYER",
            font=("Helvetica", 19, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_MAIN,
        ).pack(anchor="w")

        badge_txt = "AUDIO READY" if self.player.can_play() else "VISUAL ONLY"
        badge_fg = GREEN_OK if self.player.can_play() else AMBER_WARN
        tk.Label(
            hdr,
            text=badge_txt,
            font=("Helvetica", 9, "bold"),
            fg=badge_fg,
            bg=BG_CARD,
            padx=12,
            pady=6,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        ).pack(side="right")

        # Main grid
        grid = tk.Frame(container, bg=BG_MAIN)
        grid.pack(fill="both", expand=True, pady=(0, 6))
        grid.columnconfigure(0, weight=2, uniform="s_cols")
        grid.columnconfigure(1, weight=3, uniform="s_cols")
        grid.rowconfigure(0, weight=1)

        # Left: Scrollable song list
        list_card = tk.Frame(
            grid,
            bg=BG_CARD,
            padx=10,
            pady=10,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        list_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        list_card.rowconfigure(1, weight=1)
        list_card.columnconfigure(0, weight=1)

        tk.Label(
            list_card,
            text=f"SONGS ({len(BUILT_IN_SONGS)} TRACKS — AUTO NEXT)",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))

        list_wrap = tk.Frame(list_card, bg=BG_CARD)
        list_wrap.grid(row=1, column=0, sticky="nsew")
        list_wrap.rowconfigure(0, weight=1)
        list_wrap.columnconfigure(0, weight=1)

        sb = tk.Scrollbar(list_wrap, orient="vertical")
        sb.grid(row=0, column=1, sticky="ns")

        self.song_listbox = tk.Listbox(
            list_wrap,
            bg=BG_CARD_ALT,
            fg=TEXT_PRIMARY,
            selectbackground=TOYOTA_RED,
            selectforeground="#FFFFFF",
            font=("Helvetica", 10, "bold"),
            relief="flat",
            highlightthickness=0,
            activestyle="none",
            yscrollcommand=sb.set,
        )
        self.song_listbox.grid(row=0, column=0, sticky="nsew", padx=(0, 4))
        sb.config(command=self.song_listbox.yview)

        for idx, song in enumerate(BUILT_IN_SONGS):
            self.song_listbox.insert(
                tk.END, f" {idx + 1}. {song['name']} ({song['bpm']} BPM)"
            )
        self.song_listbox.selection_set(0)
        self.song_listbox.bind("<<ListboxSelect>>", self._on_listbox_select)
        self.song_listbox.bind(
            "<Double-Button-1>", lambda _e: self._play_from_listbox()
        )

        # Right: Controls & Volume
        ctrl_card = tk.Frame(
            grid,
            bg=BG_CARD,
            padx=16,
            pady=14,
            highlightbackground=BORDER_SUBTLE,
            highlightthickness=1,
        )
        ctrl_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(
            ctrl_card,
            text="NOW PLAYING",
            font=("Helvetica", 9, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w")

        first_song = BUILT_IN_SONGS[self.song_idx]
        self.now_lbl = tk.Label(
            ctrl_card,
            text=first_song["name"],
            font=("Helvetica", 18, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
        )
        self.now_lbl.pack(anchor="w", pady=(4, 2))

        self.meta_lbl = tk.Label(
            ctrl_card,
            text=f"{first_song['bpm']} BPM  •  Guitar ({first_song['guitar_feel']}) + Bass + Drums",
            font=("Helvetica", 10),
            fg=ACCENT_BLUE,
            bg=BG_CARD,
        )
        self.meta_lbl.pack(anchor="w", pady=(0, 4))

        self.state_lbl = tk.Label(
            ctrl_card,
            text="Tap PLAY to start and auto-advance through songs",
            font=("Helvetica", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        )
        self.state_lbl.pack(anchor="w", pady=(0, 12))

        action_row = tk.Frame(ctrl_card, bg=BG_CARD)
        action_row.pack(fill="x", pady=(0, 14))
        action_row.columnconfigure(0, weight=2)
        action_row.columnconfigure(1, weight=1)
        action_row.columnconfigure(2, weight=1)
        action_row.columnconfigure(3, weight=1)

        tk.Button(
            action_row,
            text="▶ PLAY",
            font=("Helvetica", 11, "bold"),
            fg="#FFFFFF",
            bg=TOYOTA_RED,
            activebackground=TOYOTA_RED_DARK,
            activeforeground="#FFFFFF",
            relief="flat",
            pady=10,
            cursor="hand2",
            command=lambda: self.play_current(start_sec=0.0),
        ).grid(row=0, column=0, sticky="ew", padx=(0, 4))

        tk.Button(
            action_row,
            text="■ STOP",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.stop_sound,
        ).grid(row=0, column=1, sticky="ew", padx=3)

        tk.Button(
            action_row,
            text="⏭ NEXT",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=10,
            cursor="hand2",
            command=self.next_song,
        ).grid(row=0, column=2, sticky="ew", padx=3)

        self.loop_btn = tk.Button(
            action_row,
            text="REPEAT: OFF",
            font=("Helvetica", 8, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD_ALT,
            relief="flat",
            pady=12,
            cursor="hand2",
            command=self.toggle_loop,
        )
        self.loop_btn.grid(row=0, column=3, sticky="ew", padx=(4, 0))

        # Volume row
        vol_row = tk.Frame(ctrl_card, bg=BG_CARD)
        vol_row.pack(fill="x")

        tk.Label(
            vol_row,
            text="VOLUME:",
            font=("Helvetica", 10, "bold"),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(side="left", padx=(0, 8))

        tk.Button(
            vol_row,
            text="−",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.adjust_vol(-15),
        ).pack(side="left", padx=(0, 4))

        self.vol_lbl = tk.Label(
            vol_row,
            text=f"{self.volume}%",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD,
            width=6,
        )
        self.vol_lbl.pack(side="left")

        tk.Button(
            vol_row,
            text="+",
            font=("Helvetica", 12, "bold"),
            fg=TEXT_PRIMARY,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.adjust_vol(15),
        ).pack(side="left", padx=(4, 8))

        self.mute_btn = tk.Button(
            vol_row,
            text="MUTE",
            font=("Helvetica", 9, "bold"),
            fg=AMBER_WARN,
            bg=BG_CARD_ALT,
            relief="flat",
            padx=10,
            pady=6,
            cursor="hand2",
            command=self.toggle_mute,
        )
        self.mute_btn.pack(side="left")

        # Footer
        footer = tk.Frame(container, bg=BG_MAIN)
        footer.pack(fill="x", side="bottom")

        self.clock_lbl = tk.Label(
            footer, font=("Helvetica", 10), fg=TEXT_MUTED, bg=BG_MAIN
        )
        self.clock_lbl.pack(side="left")

        self._highlight_song()

    def _update_song_labels(self, song: dict):
        self.now_lbl.config(text=song["name"])
        self.meta_lbl.config(
            text=f"{song['bpm']} BPM  •  Guitar ({song['guitar_feel']}) + Bass + Drums"
        )

    def _highlight_song(self):
        self.song_listbox.selection_clear(0, tk.END)
        self.song_listbox.selection_set(self.song_idx)
        self.song_listbox.see(self.song_idx)

    def _on_listbox_select(self, _event):
        sel = self.song_listbox.curselection()
        if sel:
            idx = sel[0]
            if idx != self.song_idx:
                self.song_idx = idx
                self._update_song_labels(BUILT_IN_SONGS[self.song_idx])

    def _play_from_listbox(self):
        sel = self.song_listbox.curselection()
        if sel:
            self.song_idx = sel[0]
        self.play_current(start_sec=0.0)

    def next_song(self):
        self.song_idx = (self.song_idx + 1) % len(BUILT_IN_SONGS)
        self._highlight_song()
        self.play_current(start_sec=0.0)

    def play_current(self, start_sec: float = 0.0):
        song = BUILT_IN_SONGS[self.song_idx]
        self._update_song_labels(song)
        self._highlight_song()

        if not self.player.can_play():
            self.state_lbl.config(
                text="No system WAV player detected on this OS.", fg=AMBER_WARN
            )
            return

        eff_vol = 0 if self.muted else self.volume
        wav_data, total_dur = build_song_wav_bytes(
            song, volume_pct=eff_vol, start_sec=start_sec
        )
        self._song_duration = total_dur
        self._segment_start_pos = max(0.0, min(start_sec, total_dur))
        self._segment_start_mono = time.monotonic()

        self.player.play_wav_bytes(wav_data, loop=self.loop_song)
        self.is_playing = True

        mode_note = "Repeating track" if self.loop_song else "Auto-advancing to next track"
        self.state_lbl.config(
            text="Muted (0% sound)" if eff_vol == 0 else mode_note,
            fg=AMBER_WARN if eff_vol == 0 else GREEN_OK,
        )

    def stop_sound(self):
        self.player.stop()
        self.is_playing = False
        self._segment_start_pos = 0.0
        self.state_lbl.config(text="Stopped", fg=TEXT_MUTED)

    def toggle_loop(self):
        pos = self._current_pos_sec()
        self.loop_song = not self.loop_song
        self.loop_btn.config(
            text="REPEAT: ON" if self.loop_song else "REPEAT: OFF",
            fg=GREEN_OK if self.loop_song else TEXT_MUTED,
        )
        if self.is_playing:
            self.play_current(start_sec=pos)

    def adjust_vol(self, delta: int):
        pos = self._current_pos_sec()
        self.muted = False
        self.volume = max(0, min(100, self.volume + delta))
        self._refresh_vol_ui()
        if self.is_playing:
            self.play_current(start_sec=pos)

    def toggle_mute(self):
        pos = self._current_pos_sec()
        if not self.muted:
            self.muted = True
        else:
            self.muted = False
            if self.volume == 0:
                self.volume = 65
        self._refresh_vol_ui()
        if self.is_playing:
            self.play_current(start_sec=pos)

    def _refresh_vol_ui(self):
        if self.muted or self.volume == 0:
            self.vol_lbl.config(text="MUTED", fg=AMBER_WARN)
            self.mute_btn.config(text="UNMUTE", fg=GREEN_OK)
        else:
            self.vol_lbl.config(text=f"{self.volume}%", fg=TEXT_PRIMARY)
            self.mute_btn.config(text="MUTE", fg=AMBER_WARN)

    def _poll_next_song(self):
        if self.is_playing and not self.loop_song and self._song_duration > 0:
            elapsed = time.monotonic() - self._segment_start_mono
            if (self._segment_start_pos + elapsed) >= self._song_duration:
                self.next_song()
        self._advance_job = self.root.after(200, self._poll_next_song)

    def _update_clock(self):
        if self.clock_lbl.winfo_exists():
            self.clock_lbl.config(
                text=datetime.now().strftime("%I:%M %p   |   %a, %b %d")
            )
        self._clock_job = self.root.after(1000, self._update_clock)

    def on_close(self):
        for job in (self._clock_job, self._advance_job):
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except Exception:
                    pass
        self.player.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = SimpleAudioApp(root)
    root.mainloop()