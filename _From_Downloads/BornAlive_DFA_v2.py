from midiutil import MIDIFile
import random
import os

def create_born_alive_dfa_remix(output_file: str, length_minutes: float = 6.5, root_note: int = 55):
    """
    DFA-compliant disco remix — Born Alive style
    Fixed: removed CC automation, fixed kick_hit scope bug, single output file
    """

    tempo = 128
    midi  = MIDIFile(4, file_format=1)

    for track in range(4):
        midi.addTempo(track, 0, tempo)

    # Instruments 0-25 only
    midi.addProgramChange(0, 0, 0, 25)   # Track 0: Lead synth  (ch 1)
    midi.addProgramChange(1, 1, 0, 4)    # Track 1: Bass        (ch 2)
    midi.addProgramChange(2, 2, 0, 0)    # Track 2: Stabs       (ch 3)
    # Track 3: Drums ch 9 (device ch 10)

    total_bars = int((length_minutes * 60) / (4 * 60 / tempo))

    def safe_vol(vol):
        return max(0, min(127, int(vol)))

    def get_vol(pos, start=0, end=127):
        return int(start + (pos * (end - start)))

    # Chord progressions
    chord_progression = [
        [0, 4, 7],
        [5, 9, 12],
        [-5, -1, 2],
        [0, 4, 7]
    ]
    alt_chord_progression = [
        [0, 4, 7, 11],
        [5, 9, 12, 16],
        [-5, -1, 2, 5],
        [-2, 2, 5, 9]
    ]

    # Bass patterns
    bass_pattern = [
        0, 0, 0, 0, 7, 7, 5, 5,
        0, 0, 0, 0, 5, 5, 7, 7
    ]
    alt_bass_pattern = [
        0, 0, 0, 0, 7, 5, 4, 2,
        0, 0, 5, 7, 9, 7, 5, 0
    ]

    # Lead patterns
    lead_pattern = [
        7, 7, 9, 7, 12, 12, 11, 9,
        7, 5, 7, 9, 7, 4, 5, 7
    ]
    alt_lead_pattern = [
        7, 9, 12, 14, 12, 9, 7, 5,
        7, 7, 9, 7, 5, 4, 2, 0
    ]

    # Piano stab pattern
    piano_pattern = [
        1, 0, 0, 1, 0, 0, 1, 0,
        0, 1, 0, 0, 1, 0, 1, 0
    ]

    # Song sections by position
    sections = {
        "intro":     (0.0,  0.12),
        "groove1":   (0.12, 0.25),
        "build1":    (0.25, 0.35),
        "groove2":   (0.35, 0.48),
        "breakdown": (0.48, 0.60),
        "build2":    (0.60, 0.70),
        "peak":      (0.70, 0.85),
        "groove3":   (0.85, 0.95),
        "outro":     (0.95, 1.0)
    }

    def get_current_section(position):
        for section, (start, end) in sections.items():
            if start <= position < end:
                return section
        return "outro"

    for bar in range(total_bars):
        time     = bar * 4
        position = bar / total_bars
        section  = get_current_section(position)

        chord_index   = bar % len(chord_progression)
        current_chord = alt_chord_progression[chord_index] if section == "breakdown" else chord_progression[chord_index]

        # ── PIANO / STABS (Track 2, ch 2) ────────────────────────────────────
        for step in range(16):
            if piano_pattern[step] == 1:
                beat_time = time + step * 0.25

                if section == "intro":
                    piano_vol = safe_vol(get_vol(position, 75, 85))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)

                elif section in ["build1", "build2"]:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    piano_vol = safe_vol(get_vol(build_progress, 75, 95))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.2, note_vol)

                elif section in ["groove1", "groove2", "groove3", "peak"]:
                    piano_vol = safe_vol(get_vol(position, 80, 100))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol  = safe_vol(piano_vol - (note_idx * 5))
                            note_length = 0.15 if section == "peak" else 0.2
                            midi.addNote(2, 2, piano_note, beat_time, note_length, note_vol)

                elif section == "breakdown":
                    if step == 0:
                        piano_vol = safe_vol(get_vol(position, 65, 80))
                        for note_idx, note in enumerate(current_chord):
                            piano_note = root_note + note + 12 + (note_idx % 2) * 12
                            if 0 <= piano_note <= 127:
                                note_vol = safe_vol(piano_vol - (note_idx * 5))
                                midi.addNote(2, 2, piano_note, beat_time, 1.5, note_vol)

                elif section == "outro":
                    fade_factor = max(0.0, 1.0 - ((position - 0.95) / 0.05))
                    piano_vol = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    for note_idx, note in enumerate(current_chord):
                        piano_note = root_note + note + 12
                        if 0 <= piano_note <= 127:
                            note_vol = safe_vol(piano_vol - (note_idx * 5))
                            midi.addNote(2, 2, piano_note, beat_time, 0.25, note_vol)

        # ── PER 16TH NOTE — drums, bass, lead ────────────────────────────────
        for step in range(16):
            beat_time = time + step * 0.25

            # ── DRUMS (Track 3, ch 9) ─────────────────────────────────────────
            kick_hit = False

            # Kick — four on floor
            if step % 4 == 0:
                kick_vol = safe_vol(get_vol(position, 100, 120))
                if section == "breakdown":
                    if bar % 2 == 0 or step == 0:
                        midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol - 10)
                        kick_hit = True
                else:
                    midi.addNote(3, 9, 36, beat_time, 0.2, kick_vol)
                    kick_hit = True
                    if section == "peak" and step % 8 == 4:
                        midi.addNote(3, 9, 36, beat_time + 0.125, 0.1, kick_vol - 15)

            # Hats — continuous 16th notes with intensity pattern
            hihat_intensity = [1.0,0.7,0.9,0.7,1.0,0.7,0.9,0.7,
                               1.0,0.7,0.9,0.7,1.0,0.7,0.9,0.7]
            hat_vol = safe_vol(int(hihat_intensity[step] * get_vol(position, 70, 95)))
            midi.addNote(3, 9, 42, beat_time, 0.1, hat_vol)

            # Open hat
            if step % 4 == 2 and section != "breakdown":
                open_hat_vol = safe_vol(get_vol(position, 75, 90))
                midi.addNote(3, 9, 46, beat_time, 0.2, open_hat_vol)

            # Snare + clap
            if step in [4, 12]:
                snare_vol = safe_vol(get_vol(position, 90, 110))
                if section == "breakdown":
                    if bar % 2 == 0 and step == 4:
                        midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol - 5)
                else:
                    midi.addNote(3, 9, 38, beat_time, 0.2, snare_vol)
                    if section in ["groove1","groove2","groove3","build1","build2","peak"]:
                        midi.addNote(3, 9, 39, beat_time + 0.01, 0.2, snare_vol - 10)

            # Ride
            if section in ["groove2","peak"] and step % 8 == 6:
                ride_vol = safe_vol(get_vol(position, 70, 85))
                midi.addNote(3, 9, 51, beat_time, 0.1, ride_vol)

            # ── BASS (Track 1, ch 1) ──────────────────────────────────────────
            if section == "intro":
                if step % 2 == 0:
                    bass_vol = safe_vol(get_vol(position, 85, 100))
                    bass_idx = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    bass_note = root_note + (0 if bass_offset == 0 else bass_offset) - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)

            elif section in ["build1","build2"]:
                build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                if step % 2 == 0:
                    bass_idx    = step // 2 % len(bass_pattern)
                    bass_offset = bass_pattern[bass_idx]
                    bass_vol    = safe_vol(get_vol(position, 85 + int(build_progress * 10), 105))
                    bass_note   = root_note + (0 if bass_offset == 0 else bass_offset) - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.2, bass_vol)

            elif section in ["groove1","groove2","groove3","peak"]:
                if step % 2 == 0:
                    if section == "groove2" or bar % 2 == 1:
                        bass_idx    = step // 2 % len(alt_bass_pattern)
                        bass_offset = alt_bass_pattern[bass_idx]
                    else:
                        bass_idx    = step // 2 % len(bass_pattern)
                        bass_offset = bass_pattern[bass_idx]
                    bass_note = root_note + (0 if bass_offset == 0 else bass_offset) - 12
                    bass_vol  = safe_vol(get_vol(position, 90, 110))
                    if 0 <= bass_note <= 127:
                        note_length = 0.18 if section == "peak" else 0.22
                        midi.addNote(1, 1, bass_note, beat_time, note_length, bass_vol)

            elif section == "breakdown":
                if step % 4 == 0:
                    bass_vol  = safe_vol(get_vol(position, 75, 90))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.4, bass_vol)

            elif section == "outro":
                if step % 4 == 0:
                    fade_factor = max(0.0, 1.0 - ((position - 0.95) / 0.05))
                    bass_vol  = safe_vol(int(get_vol(position, 85, 100) * fade_factor))
                    bass_note = root_note + current_chord[0] - 12
                    if 0 <= bass_note <= 127:
                        midi.addNote(1, 1, bass_note, beat_time, 0.25, bass_vol)

            # ── LEAD SYNTH (Track 0, ch 0) ────────────────────────────────────
            if section == "intro":
                if step % 4 == 0:
                    synth_vol  = safe_vol(get_vol(position, 70, 85))
                    synth_idx  = step // 4 % 4
                    synth_note = root_note + lead_pattern[synth_idx * 4] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.3, synth_vol)

            elif section in ["build1","build2"]:
                if step % 4 == 0:
                    build_progress = (position - sections[section][0]) / (sections[section][1] - sections[section][0])
                    synth_vol  = safe_vol(get_vol(position, 70 + int(build_progress * 15), 90))
                    synth_idx  = (bar % 4 * 4 + step // 4) % len(lead_pattern)
                    synth_note = root_note + lead_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.3, synth_vol)

            elif section in ["groove1","groove2","groove3"]:
                if step % 2 == 0:
                    synth_vol = safe_vol(get_vol(position, 80, 95))
                    if bar % 2 == 0:
                        synth_idx  = step // 2 % len(lead_pattern)
                        synth_note = root_note + lead_pattern[synth_idx] + 12
                    else:
                        synth_idx  = step // 2 % len(alt_lead_pattern)
                        synth_note = root_note + alt_lead_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.25, synth_vol)

            elif section == "breakdown":
                if step % 8 == 0:
                    synth_vol  = safe_vol(get_vol(position, 70, 85))
                    synth_idx  = bar % 4
                    chord_tone = current_chord[synth_idx % len(current_chord)]
                    synth_note = root_note + chord_tone + 24
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 1.0, synth_vol)

            elif section == "peak":
                if step % 2 == 0:
                    synth_vol  = safe_vol(get_vol(position, 90, 105))
                    synth_idx  = step // 2 % len(lead_pattern)
                    synth_note = root_note + lead_pattern[synth_idx] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.2, synth_vol)
                    if step % 4 == 0:
                        higher_note = synth_note + 12
                        if 0 <= higher_note <= 127:
                            midi.addNote(0, 0, higher_note, beat_time, 0.2, synth_vol - 15)

            elif section == "outro":
                if step % 4 == 0:
                    fade_factor = max(0.0, 1.0 - ((position - 0.95) / 0.05))
                    synth_vol  = safe_vol(int(get_vol(position, 75, 90) * fade_factor))
                    synth_idx  = step // 4 % 4
                    synth_note = root_note + lead_pattern[synth_idx * 2] + 12
                    if 0 <= synth_note <= 127:
                        midi.addNote(0, 0, synth_note, beat_time, 0.4, synth_vol)

    with open(output_file, "wb") as f:
        midi.writeFile(f)

    print(f"Saved: {output_file}")
    return True

if __name__ == "__main__":
    output_dir = "/Users/danoconnor/Desktop/MIDI Library/Python/Output"
    os.makedirs(output_dir, exist_ok=True)

    rand_letter = random.choice('abcdefghijklmnopqrstuvwxyz')
    filename    = f"bornaliv_G128{rand_letter}.mid"
    out_path    = os.path.join(output_dir, filename)

    create_born_alive_dfa_remix(out_path, length_minutes=6.5, root_note=55)
    print(f"\nKey: G major | BPM: 128 | File: {filename}")
