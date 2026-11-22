from midiutil import MIDIFile
import random
import csv
import re
import os

# ─────────────────────────────────────────────────────────────────────────────
# CHORDONOMICON GENERATOR
# Randomly picks a permanent wave song from the chordonomicon CSV,
# reads its actual chord progression and song structure, and generates a MIDI.
#
# Track 0 (ch 0) : Arp        — cycles through chord tones in 8th notes
# Track 1 (ch 1) : Bass       — DFA-style syncopated root/fifth pattern
# Track 2 (ch 2) : Pad        — full chord block held per chord
# Track 3 (ch 9) : Drums      — 6-drum DFA kit (36,38,39,42,46,51)
#
# DFA Rules applied:
#   - Instruments 0-25 only
#   - 6-drum kit: kick(36), snare(38), clap(39), closed hat(42), open hat(46), ride(51)
#   - BPM: 108, 118, or 128
#   - Arp plays one octave below pad (DFA lead-down convention)
#   - Filename: [8chars][key][bpm].mid
#   - No CC automation
# ─────────────────────────────────────────────────────────────────────────────

# ── CHORD PARSING ─────────────────────────────────────────────────────────────

# Base MIDI note for each pitch name (octave 4, C4=60)
NOTE_MIDI = {
    'C': 60, 'Cs': 61, 'Db': 61, 'D': 62, 'Ds': 63, 'Eb': 63,
    'E': 64, 'F': 65, 'Fs': 66, 'Gb': 66, 'G': 67, 'Gs': 68,
    'Ab': 68, 'A': 69, 'As': 70, 'Bb': 70, 'B': 71
}

# Reverse map for key labelling
MIDI_NOTE_NAMES = {v: k for k, v in NOTE_MIDI.items()}

# Chord quality → intervals from root (in semitones)
CHORD_INTERVALS = {
    '':        [0, 4, 7],          # major
    'maj':     [0, 4, 7],
    'min':     [0, 3, 7],          # minor
    'm':       [0, 3, 7],
    '7':       [0, 4, 7, 10],      # dominant 7
    'maj7':    [0, 4, 7, 11],      # major 7
    'min7':    [0, 3, 7, 10],      # minor 7
    'm7':      [0, 3, 7, 10],
    'add9':    [0, 4, 7, 14],      # add 9
    'sus2':    [0, 2, 7],          # suspended 2
    'sus4':    [0, 5, 7],          # suspended 4
    'no3d':    [0, 7],             # power chord (no third)
    'dim':     [0, 3, 6],          # diminished
    'aug':     [0, 4, 8],          # augmented
    '6':       [0, 4, 7, 9],       # major 6
    'min6':    [0, 3, 7, 9],
    'm6':      [0, 3, 7, 9],
    '9':       [0, 4, 7, 10, 14],  # dominant 9
    'maj9':    [0, 4, 7, 11, 14],
    'min9':    [0, 3, 7, 10, 14],
    '11':      [0, 4, 7, 10, 14, 17],
    '13':      [0, 4, 7, 10, 14, 17, 21],
    'E7':      [0, 4, 7, 10],      # catch-all for E7 style notation
}


def parse_chord(token):
    """
    Parse a chord token like 'Amin', 'Csmin7', 'D/Fs', 'Bno3d', 'Cadd9'
    into (root_midi, intervals, bass_midi_or_None).
    Returns None if unparseable.
    """
    if not token or token.startswith('<'):
        return None

    # Handle slash chords: D/Fs, Amin7/G → split off bass note
    bass_midi = None
    if '/' in token:
        chord_part, bass_part = token.split('/', 1)
        # Parse bass note
        if len(bass_part) >= 2 and bass_part[:2] in NOTE_MIDI:
            bass_midi = NOTE_MIDI[bass_part[:2]]
        elif bass_part[:1] in NOTE_MIDI:
            bass_midi = NOTE_MIDI[bass_part[:1]]
        token = chord_part

    # Parse root note — try 2-char first (Cs, Fs, Bb, Eb etc.)
    root_midi = None
    quality = ''
    if len(token) >= 2 and token[:2] in NOTE_MIDI:
        root_midi = NOTE_MIDI[token[:2]]
        quality = token[2:]
    elif token[:1] in NOTE_MIDI:
        root_midi = NOTE_MIDI[token[:1]]
        quality = token[1:]

    if root_midi is None:
        return None

    intervals = CHORD_INTERVALS.get(quality, CHORD_INTERVALS[''])  # default major
    return (root_midi, intervals, bass_midi)


def parse_sections(chords_str):
    """
    Parse the chord column into a list of (section_name, [chord_tokens]).
    Handles section tags like <intro_1>, <verse_1>, <chorus_2> etc.
    """
    sections = []
    current_section = 'verse_1'
    current_chords = []

    for token in chords_str.split():
        if token.startswith('<') and token.endswith('>'):
            if current_chords:
                sections.append((current_section, current_chords))
            current_section = token[1:-1]
            current_chords = []
        else:
            current_chords.append(token)

    if current_chords:
        sections.append((current_section, current_chords))

    return sections


# ── ENERGY & HELPERS ──────────────────────────────────────────────────────────

def section_energy(section_name):
    """Return 0.0–1.0 energy multiplier based on section type."""
    name = section_name.lower()
    if 'intro' in name:         return 0.45
    if 'pre' in name:           return 0.70
    if 'chorus' in name:        return 1.00
    if 'verse' in name:         return 0.65
    if 'bridge' in name:        return 0.72
    if 'breakdown' in name:     return 0.50
    if 'build' in name:         return 0.80
    if 'solo' in name:          return 0.85
    if 'instrumental' in name:  return 0.75
    if 'interlude' in name:     return 0.55
    if 'outro' in name:         return 0.45
    return 0.65


def clamp(v, lo=0, hi=127):
    return max(lo, min(hi, int(v)))


def make_note_safe(active, midi, track, channel, note, start, duration, velocity):
    """Add a note only if it won't overlap a held note on the same pitch."""
    note = clamp(note)
    velocity = clamp(velocity)
    key = (track, note)
    if key in active and active[key] > start + 0.01:
        return
    midi.addNote(track, channel, note, start, duration, velocity)
    active[key] = start + duration


# ── PATTERNS ─────────────────────────────────────────────────────────────────

# Bass: 8 steps of 16th notes over 2 beats
# 0 = root only, -1 = rest — no fifths
BASS_PATTERN = [0, 0, 0, 0, 0, 0, 0, 0]

# Alternate bass pattern for chorus (more motion, still root only)
BASS_PATTERN_CHORUS = [0, 0, 0, 0, 0, 0, 0, 0]

# ── ARP VARIATIONS ───────────────────────────────────────────────────────────
# Each variation is a dict with:
#   name       : label printed at runtime
#   step       : beat duration per arp note (0.5 = 8th note, 0.25 = 16th note)
#   dur        : note duration (slightly less than step for staccato feel)
#   pattern    : index sequence into arp_notes list
#                arp_notes = [root, 3rd, 5th, root+oct]  (indices 0-3)
#   chorus_pat : optional different pattern for chorus sections

ARP_VARIATIONS = [
    {
        'name':       'up',
        'step':       0.5,
        'dur':        0.42,
        'pattern':    [0, 1, 2, 3],          # root → 3rd → 5th → oct (classic up)
        'chorus_pat': [0, 1, 2, 3, 2, 1],    # longer cycle in chorus
    },
    {
        'name':       'down',
        'step':       0.5,
        'dur':        0.42,
        'pattern':    [3, 2, 1, 0],          # oct → 5th → 3rd → root
        'chorus_pat': [3, 2, 1, 0, 1, 2],
    },
    {
        'name':       'up_down',
        'step':       0.5,
        'dur':        0.40,
        'pattern':    [0, 1, 2, 1],          # root → 3rd → 5th → 3rd (bounce)
        'chorus_pat': [0, 1, 2, 3, 2, 1, 0, 1],
    },
    {
        'name':       'skip',
        'step':       0.5,
        'dur':        0.38,
        'pattern':    [0, 2, 1, 3],          # root → 5th → 3rd → oct (skips)
        'chorus_pat': [0, 2, 3, 1, 2, 0],
    },
    {
        'name':       'root_pulse',
        'step':       0.5,
        'dur':        0.40,
        'pattern':    [0, 0, 1, 2],          # root hits twice then moves up
        'chorus_pat': [0, 0, 2, 0, 0, 3],
    },
    {
        'name':       '16th_up',
        'step':       0.25,
        'dur':        0.20,
        'pattern':    [0, 1, 2, 3, 2, 1, 0, 1],   # 16th notes, up-down
        'chorus_pat': [0, 1, 2, 3, 3, 2, 1, 0],
    },
    {
        'name':       '16th_skip',
        'step':       0.25,
        'dur':        0.18,
        'pattern':    [0, 2, 1, 3, 0, 2, 3, 1],   # 16th notes, skipping
        'chorus_pat': [0, 3, 1, 2, 0, 3, 2, 1],
    },
]


# ── MAIN GENERATOR ────────────────────────────────────────────────────────────

def generate(csv_path, bpm=118, beats_per_chord=2):
    """
    Load a random song from the CSV, parse its chords and structure,
    and write a MIDI file following DFA conventions.
    """

    # ── Load songs from CSV ──────────────────────────────────────────────────
    songs = []
    with open(csv_path, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get('chords', '').strip():
                songs.append(row)

    if not songs:
        print("No songs found in CSV.")
        return None

    song = random.choice(songs)
    chords_str  = song.get('chords', '')
    artist_id   = song.get('artist_id', 'unknown')
    spotify_id  = song.get('spotify_song_id', '')
    genres      = song.get('genres', '')
    decade      = song.get('decade', '')

    print("=" * 60)
    print("CHORDONOMICON GENERATOR")
    print("=" * 60)
    print(f"  Artist ID   : {artist_id}")
    print(f"  Spotify ID  : {spotify_id}")
    print(f"  Genres      : {genres[:70]}")
    print(f"  Decade      : {decade}")
    print(f"  BPM         : {bpm}")

    # ── Parse sections ───────────────────────────────────────────────────────
    sections = parse_sections(chords_str)
    if not sections:
        print("Could not parse any sections.")
        return None

    print(f"\nSong structure ({len(sections)} sections):")
    for name, chords in sections:
        print(f"  <{name}> — {len(chords)} chords")

    # ── Build flat timeline ──────────────────────────────────────────────────
    # Each entry: (beat_position, chord_token, section_name)
    timeline = []
    t = 0.0
    for section_name, chords in sections:
        for chord in chords:
            timeline.append((t, chord, section_name))
            t += beats_per_chord

    total_beats = t
    duration_mins = total_beats / bpm * 60 / 4  # 4/4 time, bpm = quarter notes/min
    # Actually: total_beats already in quarter notes, so duration = total_beats / bpm * 60
    duration_mins = total_beats / bpm * 60 / 60  # seconds... let me redo
    duration_secs = total_beats / bpm * 60
    duration_mins = duration_secs / 60

    print(f"\nTotal: {len(timeline)} chords | "
          f"{total_beats:.0f} beats | "
          f"~{duration_mins:.1f} min at {bpm} BPM")

    # ── Pick a random arp variation ──────────────────────────────────────────
    arp = random.choice(ARP_VARIATIONS)
    print(f"  Arp style   : {arp['name']} ({'16th' if arp['step'] == 0.25 else '8th'} notes)")

    # ── Determine key from first parseable chord ─────────────────────────────
    key_label = 'X'
    for _, chord_token, _ in timeline:
        parsed = parse_chord(chord_token)
        if parsed:
            root_midi, intervals, _ = parsed
            note_name = MIDI_NOTE_NAMES.get(root_midi, 'C')
            is_minor = intervals[:2] == [0, 3]
            key_label = note_name + ('m' if is_minor else '')
            break

    # ── Setup MIDI ───────────────────────────────────────────────────────────
    midi = MIDIFile(4, file_format=1)
    for track in range(4):
        midi.addTempo(track, 0, bpm)

    # Instruments (0-25 only per DFA rules)
    midi.addProgramChange(0, 0, 0, 4)   # Arp  — Electric Piano 1
    midi.addProgramChange(1, 1, 0, 3)   # Bass — Honky-tonk Piano (DFA bass)
    midi.addProgramChange(2, 2, 0, 20)  # Pad  — Reed Organ
    # Track 3: Drums — channel 9, no program change needed

    active = {}  # overlap tracking: (track, note) → end_time

    # ── Generate notes ───────────────────────────────────────────────────────
    for i, (time, chord_token, section_name) in enumerate(timeline):

        parsed = parse_chord(chord_token)
        if parsed is None:
            continue

        root_midi, intervals, bass_override = parsed
        energy = section_energy(section_name)
        is_chorus = 'chorus' in section_name.lower()
        is_intro  = 'intro'  in section_name.lower()
        is_outro  = 'outro'  in section_name.lower()

        # ── Build chord voicings ─────────────────────────────────────────────
        # Pad range: octave 4–5 (MIDI 60–84)
        pad_notes = []
        for iv in intervals:
            n = root_midi + iv
            while n < 60: n += 12
            while n > 84: n -= 12
            pad_notes.append(n)
        pad_notes = sorted(set(pad_notes))

        # Arp range: one octave below pad (DFA lead-down convention)
        arp_notes = [n - 12 for n in pad_notes]
        arp_notes.append(arp_notes[0] + 12)   # add octave on top for cycling
        arp_notes = sorted(set(arp_notes))

        # Bass root: two octaves below middle C (MIDI 28–52)
        if bass_override is not None:
            bass_root = bass_override - 12    # slash chord bass, adjusted
        else:
            bass_root = root_midi - 24
        while bass_root < 28: bass_root += 12
        while bass_root > 52: bass_root -= 12

        # ── TRACK 0: ARP ────────────────────────────────────────────────────
        # Use the randomly chosen arp variation for this song.
        # In chorus sections, switch to the chorus pattern if defined.
        arp_vel     = clamp(energy * 85)
        arp_step    = arp['step']
        arp_dur     = arp['dur']
        arp_pattern = arp['chorus_pat'] if is_chorus and 'chorus_pat' in arp else arp['pattern']
        n_steps     = int(beats_per_chord / arp_step)  # how many arp notes fit in chord

        for step in range(n_steps):
            arp_time = time + step * arp_step
            idx  = step % len(arp_pattern)
            note = arp_notes[arp_pattern[idx] % len(arp_notes)]
            make_note_safe(active, midi, 0, 0, note, arp_time, arp_dur, arp_vel)

        # ── TRACK 1: BASS ───────────────────────────────────────────────────
        # DFA-style 16th-note pattern: root & fifth with rests
        bass_vel = clamp(energy * 105)
        pattern  = BASS_PATTERN_CHORUS if is_chorus else BASS_PATTERN
        step_dur = beats_per_chord / len(pattern)   # 0.25 beats per step

        for step, interval in enumerate(pattern):
            if interval == -1:
                continue
            bass_time = time + step * step_dur
            bass_note = bass_root + interval
            bass_note = clamp(bass_note, 28, 58)
            make_note_safe(active, midi, 1, 1, bass_note, bass_time,
                           step_dur * 0.80, bass_vel)

        # ── TRACK 2: PAD ────────────────────────────────────────────────────
        # Full chord block, held for duration of chord
        # Stays quiet in intro, builds through verse, full in chorus
        if not is_intro or i > len(sections[0][1]) // 2:
            pad_vel = clamp(energy * 70)
            for n in pad_notes:
                make_note_safe(active, midi, 2, 2, n, time,
                               beats_per_chord * 0.93, pad_vel)

        # ── TRACK 3: DRUMS ──────────────────────────────────────────────────
        # Use absolute 16th-note position so kick/snare land correctly in 4/4
        abs_16th = int(round(time * 4))   # global 16th note count

        for step in range(beats_per_chord * 4):   # 16th note grid
            drum_time = time + step * 0.25
            g = abs_16th + step   # global 16th note index

            # Kick: four-on-the-floor (every 4th 16th = every beat)
            if g % 4 == 0:
                kick_vel = clamp(energy * 112)
                make_note_safe(active, midi, 3, 9, 36, drum_time, 0.22, kick_vel)

            # Snare: beats 2 and 4 of each bar (16th steps 4 and 12 in each 16-step bar)
            if g % 16 in [4, 12] and not is_intro:
                snare_vel = clamp(energy * 98)
                make_note_safe(active, midi, 3, 9, 38, drum_time, 0.20, snare_vel)

            # Clap: doubles snare in chorus for extra energy
            if g % 16 in [4, 12] and is_chorus:
                clap_vel = clamp(energy * 85)
                make_note_safe(active, midi, 3, 9, 39, drum_time, 0.18, clap_vel)

            # Closed hi-hat: every 16th note
            hat_vel = clamp(energy * 72 + (8 if g % 2 == 0 else 0))
            make_note_safe(active, midi, 3, 9, 42, drum_time, 0.14, hat_vel)

            # Open hi-hat: on the off-beats in chorus (16th step 2 of each beat)
            if is_chorus and g % 4 == 2:
                open_vel = clamp(energy * 78)
                make_note_safe(active, midi, 3, 9, 46, drum_time, 0.20, open_vel)

            # Ride: in bridge, solo, instrumental sections
            if any(x in section_name.lower() for x in ['bridge', 'solo', 'instrumental']):
                if g % 4 == 2:
                    ride_vel = clamp(energy * 68)
                    make_note_safe(active, midi, 3, 9, 51, drum_time, 0.12, ride_vel)

    # ── Write MIDI file ──────────────────────────────────────────────────────
    os.makedirs('output', exist_ok=True)

    # Filename: [8chars][key][bpm].mid  (DFA format)
    id_part = re.sub(r'[^a-z0-9]', '', spotify_id.lower())[:8].ljust(8, 'x')
    filename = f"{id_part}{key_label}{bpm}.mid"
    output_path = os.path.join('output', filename)

    with open(output_path, 'wb') as f:
        midi.writeFile(f)

    print(f"\n✓ MIDI written: {output_path}")
    print(f"  Key: {key_label}  |  BPM: {bpm}  |  ~{duration_mins:.1f} min")
    print(f"  Tracks: Arp (ch0) | Bass (ch1) | Pad (ch2) | Drums (ch9)")
    return output_path


# ── RUN ───────────────────────────────────────────────────────────────────────

if __name__ == '__main__':

    # Point this at your permanent wave CSV (or the full chordonomicon)
    CSV_PATH = 'permanent_wave_tracks.csv'

    # DFA BPM options: 108, 118, 128
    BPM = 118

    # Beats per chord — 2 = half a bar each (most natural for rock/pop)
    BEATS_PER_CHORD = 8

    result = generate(CSV_PATH, bpm=BPM, beats_per_chord=BEATS_PER_CHORD)

    if result:
        print(f"\n🎵 Done! Open {result} in your DAW or send to Eurorack.")
    else:
        print("\n❌ Generation failed.")
