"""
techno_beat.py
Generates an 8-bar techno beat MIDI file at 138 BPM.
- Four-on-the-floor kick with ghost kicks
- Clap on 2 and 4 with velocity variation
- Shuffled hi-hats: ghost notes, alternating velocities, occasional 16th fills

Run it multiple times — gets a slightly different feel each time.

OUTPUT: techno_beat.mid in the same folder as this script.
"""

import mido
from mido import MidiFile, MidiTrack, Message, MetaMessage
import random
import os

# ── Settings ──────────────────────────────────────────────────
BPM        = 138
BARS       = 8
TPB        = 96          # ticks per beat
OUTPUT     = os.path.join(os.path.dirname(os.path.abspath(__file__)), "techno_beat.mid")
# ─────────────────────────────────────────────────────────────

# GM Drum notes
KICK  = 36
CLAP  = 39
SNARE = 38
HAT_C = 42   # closed hi-hat

BEAT    = TPB           # 1 beat = 96 ticks
EIGHTH  = TPB // 2      # 48 ticks
SIXTEENTH = TPB // 4    # 24 ticks

BEATS_PER_BAR = 4
TOTAL_BEATS   = BARS * BEATS_PER_BAR
TOTAL_TICKS   = TOTAL_BEATS * BEAT

def tempo_from_bpm(bpm):
    return int(60_000_000 / bpm)

def build_events():
    """
    Returns list of (tick, note, velocity) for all drum hits.
    """
    events = []

    for bar in range(BARS):
        bar_start = bar * BEATS_PER_BAR * BEAT

        for beat in range(BEATS_PER_BAR):
            beat_tick = bar_start + beat * BEAT

            # ── Kick ──────────────────────────────────────────
            # Main kick on every beat (4-on-the-floor)
            kick_vel = random.randint(110, 127)
            events.append((beat_tick, KICK, kick_vel))

            # Ghost kick — occasional 16th note before beat 3
            if beat == 2 and random.random() < 0.3:
                events.append((beat_tick - SIXTEENTH, KICK, random.randint(30, 50)))

            # Extra offbeat kick on the "and" of beat 4 occasionally
            if beat == 3 and random.random() < 0.25:
                events.append((beat_tick + EIGHTH, KICK, random.randint(40, 60)))

            # ── Clap/Snare ────────────────────────────────────
            # Clap on beats 2 and 4
            if beat in (1, 3):
                clap_vel = random.randint(90, 115)
                events.append((beat_tick, CLAP, clap_vel))
                # Ghost snare just before clap occasionally
                if random.random() < 0.2:
                    events.append((beat_tick - SIXTEENTH, SNARE, random.randint(15, 35)))

            # ── Hi-hats ───────────────────────────────────────
            # Eighth note backbone with alternating velocities
            for eighth in range(2):
                hat_tick = beat_tick + eighth * EIGHTH

                # Alternate loud/soft — on-beat loud, offbeat softer
                if eighth == 0:
                    # On the beat — medium-loud
                    vel = random.randint(70, 110)
                else:
                    # Offbeat — softer
                    vel = random.randint(40, 80)

                events.append((hat_tick, HAT_C, vel))

                # Ghost note just before this hat hit
                if random.random() < 0.35:
                    ghost_tick = hat_tick - random.randint(6, 14)
                    if ghost_tick >= 0:
                        events.append((ghost_tick, HAT_C, random.randint(3, 18)))

                # Occasional 16th note fill AFTER this hit
                # More likely on offbeats, not every bar
                if eighth == 1 and random.random() < 0.2:
                    fill_tick = hat_tick + SIXTEENTH
                    # Make sure it doesn't clash with next beat
                    if fill_tick < beat_tick + BEAT:
                        events.append((fill_tick, HAT_C, random.randint(25, 65)))

    return events

def events_to_track(events):
    """Convert absolute tick events to a MIDI track with delta times."""
    # Sort by tick, then by note (kick before hat at same tick)
    events.sort(key=lambda e: (e[0], e[1]))
    # Remove any events with negative ticks
    events = [(t, n, v) for t, n, v in events if t >= 0]

    track = MidiTrack()
    track.append(MetaMessage('track_name', name='Techno Beat', time=0))
    track.append(MetaMessage('time_signature',
        numerator=4, denominator=4,
        clocks_per_click=24, notated_32nd_notes_per_beat=8, time=0))

    prev_tick = 0
    for tick, note, vel in events:
        delta = max(0, tick - prev_tick)
        track.append(Message('note_on',  channel=9, note=note, velocity=vel, time=delta))
        track.append(Message('note_off', channel=9, note=note, velocity=0,   time=2))
        prev_tick = tick + 2

    # End of track
    total_end = TOTAL_TICKS - prev_tick
    track.append(MetaMessage('end_of_track', time=max(0, total_end)))
    return track

def main():
    mid = MidiFile(type=1, ticks_per_beat=TPB)

    # Tempo track
    tempo_track = MidiTrack()
    tempo_track.append(MetaMessage('set_tempo', tempo=tempo_from_bpm(BPM), time=0))
    mid.tracks.append(tempo_track)

    # Build and add drum track
    events = build_events()
    drum_track = events_to_track(events)
    mid.tracks.append(drum_track)

    mid.save(OUTPUT)
    print(f"Saved: {OUTPUT}")
    print(f"BPM: {BPM} | Bars: {BARS} | Events: {len(events)}")
    print("Run again for a different variation!")

if __name__ == "__main__":
    main()
