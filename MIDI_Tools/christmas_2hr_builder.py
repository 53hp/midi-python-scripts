"""
christmas_2hr_builder.py

Builds long 5-channel Christmas and hymn MIDI files for the Disting NT.

Two playlists:
  FULL  - Christmas songs from 01_Working_5Track_ByBand plus the carols
          downloaded into 07_Web_Carols (MFiles + Mutopia). MFiles and the
          pop songs are NOT cleared for commercial / monetized use.
  PD    - Public-domain / free-license Mutopia carols only, safe to post.
          The set is short, so it repeats (in a rotating order) to fill
          the target length.

Per song, the tracks are re-ordered:
  Channel 1 = busiest non-drum part (most notes)
  Channel 2 = second busiest non-drum part
  Channel 3+ = the rest of the non-drum parts, busiest first
  Drum parts (MIDI channel 10 in the source) always go last.
A song with only one melodic part (a solo piano file) is first split into
melody (top note), bass (bottom note) and middle voices.

Library songs get their original tempo maps back from 03_Archive_Originals
(the 5-track crunch stripped them; tick resolution matches). Web carols keep
their own tempo maps. Everything is then scaled by one factor so the total
runs TARGET_MINUTES.

Output: Type 1, 5 tracks, 96 TPQN, notes only, tempo map on track 1,
plus ~30 minute parts in case the full file is too big for the player.

Run with: /usr/bin/python3 christmas_2hr_builder.py
"""

import os
import tarfile
import io
import mido

LIB = os.path.expanduser("~/Desktop/MIDI Library")
SRC = os.path.join(LIB, "01_Working_5Track_ByBand")
WEB = LIB   # web paths below are relative to the library root
ARCHIVE = os.path.join(
    LIB, "03_Archive_Originals",
    "Original MIDI Database (2199 bands, 17256 songs, full multitrack).tar.gz")
OUT_DIR = os.path.join(LIB, "04_My_Own_MIDI", "Disting_NT", "Christmas_2hr")
HYMN_DIR = os.path.join(LIB, "04_My_Own_MIDI", "Disting_NT", "Hymns")
MERGED_DIR = os.path.join(LIB, "04_My_Own_MIDI", "Disting_NT", "Christmas_and_Hymns")

TARGET_MINUTES = 120
OUT_TPB = 96
GAP_SECONDS = 2          # gap between songs (before tempo scaling)
SHARED_KEY = True        # move every song to one key (KEY_MAJOR / its relative minor)
KEY_MAJOR = 9            # 9 = A major / F# minor (warmer, 3 below C). 0 = C / A minor
MAX_UP = 3               # songs move up at most this many semitones, else down
LOWEST_NOTE = 28         # E1: lower notes fold up an octave so the bass stays clear
                         # (same notes), so the drone and bass always fit
MAX_REST = 5.0           # seconds: longer silences inside a song are cut to this,
                         # with the chord before the rest held through it
LEGATO_CHANNELS = [2]    # like Ableton's Legato: each note on these channels
                         # lasts until the next note starts
OCTAVE_DOWN_ABOVE = {2: 60}   # channel: MIDI note. Notes above it drop one octave
                              # (60 = C3 in Ableton, middle C). Channel 2 only.
CEILING = 84             # C5 in Ableton: on every non-drum channel, notes above
MAX_DROPS = 2            # this drop an octave, and again if still above (max 2)
DRONE_GAP = True         # hold each song's lowest final note through the gap
                         # until the next song's first note
PART_MINUTES = 30


def lib(rel, orig=None, bpm=None):
    """A 5-track library song; orig = archive file holding its tempo map."""
    return ("lib", rel, orig, bpm)


def web(rel):
    """A downloaded carol under 07_Web_Carols."""
    return ("web", rel, None, None)


MF = "07_Web_Carols/MFiles_NonCommercial/"
MU = "07_Web_Carols/Mutopia_PublicDomain/"
HY = "08_Web_Hymns/Mutopia/"

# Gentle opening, livelier middle, gentle close.
FULL = [
    lib("Enya/No Holly For Miss Quinn_15.mid", "Enya/No Holly For Miss Quinn.mid"),
    web(MF + "the-wexford-carol-piano.mid"),
    lib("Chip Davis/The Holly And The Ivy_15.mid", "Chip Davis/The Holly And The Ivy.mid"),
    web(MU + "es_ist_ein_ros.mid"),
    lib("Nat King Cole/Christmas Song_15.mid", "Nat King Cole/Christmas Song.mid"),
    web(MF + "away-in-a-manger.mid"),
    lib("Claude Debussy/Children's Corner - IV. The Snow is Dancing_11.mid",
        "Claude Debussy/Children's Corner - IV. The Snow is Dancing.mid"),
    web(MF + "greensleeves.mid"),
    lib("Berlin Irving/White Christmas_15.mid", "Berlin Irving/White Christmas.mid"),
    web(MF + "the-huron-carol-piano.mid"),
    lib("Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger_14.mid",
        "Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger.mid"),
    web(MF + "coventry-carol-keyboard.mid"),
    lib("Mariah Carey/Miss You Most (At Christmas Time)_15.mid",
        "Mariah Carey/Miss You Most (At Christmas Time).mid"),
    web(MF + "oh-little-town-of-bethlehem.mid"),
    lib("Shakatak/The Christmas Song_15.mid", "Shakatak/The Christmas Song.mid"),
    web(MU + "first_noel.mid"),
    lib("Elvis Presley/Blue Christmas_15.mid", "Elvis Presley/Blue Christmas.mid"),
    web(MF + "rocking-carol-piano.mid"),
    lib("Eagles/Please Come Home for Christmas_15.mid",
        "Eagles/Please Come Home for Christmas.mid"),
    web(MF + "o-christmas-tree.mid"),
    lib("Grant & Forsyth/White Christmas_15.mid", "Grant & Forsyth/White Christmas.mid"),
    web(MF + "we-three-kings-keyboard.mid"),
    lib("Bryan Adams/Christmas Time_15.mid", "Bryan Adams/Christmas Time.mid"),
    web(MF + "sans-day-carol-piano.mid"),
    lib("Neil Diamond/Happy Christmas_15.mid", "Neil Diamond/Happy Christmas.mid"),
    web(MF + "carol-of-the-bells.mid"),
    web(MF + "god-rest-you-merry-gentlemen.mid"),
    lib("Emerson, Lake & Palmer/I Believe in Father Christmas_15.mid",
        "Emerson, Lake & Palmer/I Believe in Father Christmas.mid"),
    web(MU + "In_dulci_jubilo.mid"),
    web(MF + "good-king-wenceslas.mid"),
    web(MF + "the-seven-joys-of-mary.mid"),
    web(MF + "joy-to-the-world.mid"),
    web(MU + "Nuz_my_dzis_krzescijani.mid"),
    web(MF + "hark-the-herald-angels-sing.mid"),
    lib("Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You)_15.mid",
        "Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You).mid"),
    web(MF + "o-come-all-ye-faithful-keyboard.mid"),
    lib("Crosby Bing/White Christmas.1_15.mid", "Crosby Bing/White Christmas.1.mid"),
    web(MU + "Puer_natus_est.mid"),
    web(MF + "cradled-in-a-manger-meanly.mid"),
    lib("Gounod Charles/Ave Maria_12.mid", "Gounod Charles/Ave Maria.mid"),
    web(MU + "bortniansky-xmas-kontakion.mid"),
    web(MU + "carol.mid"),
    lib("Cash Johnny/Silent Night_15.mid", "Cash Johnny/Silent Night.mid"),
    web(MF + "silent-night.mid"),
    lib("Mariah Carey/Silent Night.1_15.mid", "Mariah Carey/Silent Night.1.mid"),
]

# Too upbeat for the soothing set. Move a line back into FULL to use it;
# the slow-down adjusts so the total still runs TARGET_MINUTES.
UPBEAT_EXTRAS = [
    lib("_Workbench_and_Favorites/2_Processed_5Tracks__Last Christmas (Karaoke)_15.mid", bpm=107),
    lib("Band Aid/Do They Know It's Christmas_15.mid", "Band Aid/Do They Know It's Christmas.mid"),
    web(MF + "deck-the-halls.mid"),
    lib("Mariah Carey/All I Want for Christmas Is You_15.mid",
        "Mariah Carey/All I Want for Christmas Is You.mid"),
    web(MF + "jingle-bells-keyboard.mid"),
    lib("Jose Feliciano/Feliz Navidad.2_15.mid", "Jose Feliciano/Feliz Navidad.2.mid"),
    lib("Haggard. Merle/Rudolph the Red-Nosed Reindeer_15.mid",
        "Haggard. Merle/Rudolph the Red-Nosed Reindeer.mid"),
    lib("Rogers Kenny/Medley: Winter Wonderland_15.mid", "Rogers Kenny/Medley: Winter Wonderland.mid"),
    lib("Pat Boone/We Wish You a Merry Christmas_15.mid", "Pat Boone/We Wish You a Merry Christmas.mid"),
]

# Every Christmas song once, one version of each title, no time target.
ALL_SPEED = 1.0   # 1.0 = original tempo; 0.8 = 80% speed, and so on
ALL = [
    lib("Enya/No Holly For Miss Quinn_15.mid", "Enya/No Holly For Miss Quinn.mid"),
    web(MF + "the-wexford-carol-piano.mid"),
    lib("Chip Davis/The Holly And The Ivy_15.mid", "Chip Davis/The Holly And The Ivy.mid"),
    web(MU + "es_ist_ein_ros.mid"),
    lib("Nat King Cole/Christmas Song_15.mid", "Nat King Cole/Christmas Song.mid"),
    web(MF + "greensleeves.mid"),
    lib("Claude Debussy/Children's Corner - IV. The Snow is Dancing_11.mid",
        "Claude Debussy/Children's Corner - IV. The Snow is Dancing.mid"),
    web(MF + "the-huron-carol-piano.mid"),
    lib("Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger_14.mid",
        "Renee Rosnes/It Came Upon a Midnight Clear   Away in a Manger.mid"),
    web(MF + "coventry-carol-keyboard.mid"),
    lib("Mariah Carey/Miss You Most (At Christmas Time)_15.mid",
        "Mariah Carey/Miss You Most (At Christmas Time).mid"),
    web(MF + "oh-little-town-of-bethlehem.mid"),
    lib("Elvis Presley/Blue Christmas_15.mid", "Elvis Presley/Blue Christmas.mid"),
    web(MU + "first_noel.mid"),
    lib("Eagles/Please Come Home for Christmas_15.mid",
        "Eagles/Please Come Home for Christmas.mid"),
    web(MF + "rocking-carol-piano.mid"),
    lib("Crosby Bing/White Christmas.1_15.mid", "Crosby Bing/White Christmas.1.mid"),
    web(MF + "o-christmas-tree.mid"),
    lib("Bryan Adams/Christmas Time_15.mid", "Bryan Adams/Christmas Time.mid"),
    web(MF + "we-three-kings-keyboard.mid"),
    lib("Neil Diamond/Happy Christmas_15.mid", "Neil Diamond/Happy Christmas.mid"),
    web(MF + "sans-day-carol-piano.mid"),
    lib("_Workbench_and_Favorites/2_Processed_5Tracks__Last Christmas (Karaoke)_15.mid", bpm=107),
    web(MF + "carol-of-the-bells.mid"),
    lib("Emerson, Lake & Palmer/I Believe in Father Christmas_15.mid",
        "Emerson, Lake & Palmer/I Believe in Father Christmas.mid"),
    web(MF + "god-rest-you-merry-gentlemen.mid"),
    lib("Band Aid/Do They Know It's Christmas_15.mid", "Band Aid/Do They Know It's Christmas.mid"),
    web(MF + "deck-the-halls.mid"),
    lib("Mariah Carey/All I Want for Christmas Is You_15.mid",
        "Mariah Carey/All I Want for Christmas Is You.mid"),
    web(MF + "jingle-bells-keyboard.mid"),
    lib("Jose Feliciano/Feliz Navidad.2_15.mid", "Jose Feliciano/Feliz Navidad.2.mid"),
    web(MF + "good-king-wenceslas.mid"),
    lib("Haggard. Merle/Rudolph the Red-Nosed Reindeer_15.mid",
        "Haggard. Merle/Rudolph the Red-Nosed Reindeer.mid"),
    web(MF + "the-seven-joys-of-mary.mid"),
    lib("Rogers Kenny/Medley: Winter Wonderland_15.mid", "Rogers Kenny/Medley: Winter Wonderland.mid"),
    web(MF + "joy-to-the-world.mid"),
    lib("Pat Boone/We Wish You a Merry Christmas_15.mid", "Pat Boone/We Wish You a Merry Christmas.mid"),
    web(MU + "Nuz_my_dzis_krzescijani.mid"),
    web(MF + "hark-the-herald-angels-sing.mid"),
    lib("Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You)_15.mid",
        "Grant & Forsyth/It's Gonna Be a Cold, Cold Christmas (Without You).mid"),
    web(MF + "o-come-all-ye-faithful-keyboard.mid"),
    web(MU + "In_dulci_jubilo.mid"),
    web(MU + "Puer_natus_est.mid"),
    web(MF + "cradled-in-a-manger-meanly.mid"),
    lib("Gounod Charles/Ave Maria_12.mid", "Gounod Charles/Ave Maria.mid"),
    web(MU + "bortniansky-xmas-kontakion.mid"),
    lib("Mariah Carey/Silent Night.1_15.mid", "Mariah Carey/Silent Night.1.mid"),
]

# Catholic / sacred set, its own file. Each piece once, no time target.
HYMN_SPEED = 1.0   # 1.0 = original tempo
HYMNS = [
    web(HY + "veniemma.mid"),                     # O Come, O Come, Emmanuel
    web(HY + "minuit_chretiens.mid"),             # O Holy Night (Adam)
    web(HY + "Sheep.mid"),                        # Sheep May Safely Graze (Bach)
    web(HY + "lobe_den_Herren.mid"),              # Praise to the Lord, the Almighty
    web(HY + "AveverumM.mid"),                    # Ave Verum Corpus (Mozart)
    web(HY + "StColumba.mid"),                    # The King of Love My Shepherd Is
    lib("Cesar Franck/Panis Angelicus_15.mid", "Cesar Franck/Panis Angelicus.mid"),
    web(HY + "Pange_Lingua-2e_verset.mid"),       # Pange Lingua (Titelouze, organ)
    web(HY + "tantum_ergo.mid"),                  # Tantum Ergo (Haydn)
    web(HY + "lauda_anima.mid"),                  # Praise, My Soul, the King of Heaven
    web(HY + "SchubertF-D839_AveMaria.mid"),      # Ave Maria (Schubert)
    web(HY + "Salve_Regina.mid"),                 # Salve Regina (Monteverdi)
    web(HY + "Old100-orig.mid"),                  # Old Hundredth
    lib("Bach Johann Sebastian/Jesus bleibet meine Freude (Herz und Mund und Tat und Leben BWV. 147).1_15.mid",
        "Bach Johann Sebastian/Jesus bleibet meine Freude (Herz und Mund und Tat und Leben BWV. 147).1.mid"),
    web(HY + "Veni_Creator-1er_verset.mid"),      # Veni Creator Spiritus (Titelouze, organ)
    web(HY + "Diademata.mid"),                    # Crown Him with Many Crowns
    web(HY + "benoit_magnificat.mid"),            # Magnificat (Benoit)
    web(HY + "SchubertF-D962-TantumErgo.mid"),    # Tantum Ergo (Schubert)
    web(HY + "Lully-Salve_Regina.mid"),           # Salve Regina (Lully)
    web(HY + "benoit_ave_maria.mid"),             # Ave Maria (Benoit)
    web(HY + "amazing-mutopia.mid"),              # Amazing Grace
]

# Christmas + hymns in one evening-shaped set. Each section is ordered by
# energy (notes per second) so neighbours sit close together:
#   rise = calm to busier, fall = busier to calm, arch = up to a peak and down,
#   fixed = as listed.
MERGED_TARGET_MINUTES = 121   # drop songs from MERGED_CUTS until under this
MERGED = [
    ("Opening", "fixed", ["SchubertF-D839_AveMaria"]),
    ("Quiet carols", "rise", [
        "veniemma", "the-wexford-carol", "coventry-carol", "MU:es_ist_ein_ros",
        "the-huron-carol", "MF:greensleeves", "rocking-carol", "sans-day-carol",
        "cradled-in-a-manger", "oh-little-town", "first_noel", "No Holly For Miss Quinn",
        "The Snow is Dancing", "The Holly And The Ivy", "o-christmas-tree",
        "the-seven-joys-of-mary", "we-three-kings"]),
    ("Warm ballads", "rise", [
        "Christmas Song_15", "White Christmas.1", "Blue Christmas", "Please Come Home",
        "Midnight Clear", "Miss You Most", "Happy Christmas", "Bryan Adams",
        "Cold, Cold Christmas", "Father Christmas"]),
    ("Gentle lift", "arch", [
        "Last Christmas", "Do They Know", "All I Want", "Feliz Navidad", "Rudolph",
        "Winter Wonderland", "We Wish You", "jingle-bells", "deck-the-halls",
        "carol-of-the-bells", "god-rest-you", "good-king-wenceslas", "joy-to-the-world",
        "hark-the-herald", "o-come-all-ye-faithful", "Nuz_my_dzis"]),
    ("Into midnight Mass", "fall", [
        "minuit_chretiens", "Panis Angelicus", "Gounod Charles/Ave Maria", "AveverumM",
        "HY:tantum_ergo", "SchubertF-D962", "lobe_den_Herren", "StColumba", "lauda_anima",
        "Jesus bleibet", "Sheep.mid", "In_dulci_jubilo", "Puer_natus_est",
        "bortniansky", "Old100", "Diademata", "/Salve_Regina", "Lully-Salve",
        "benoit_magnificat", "benoit_ave_maria", "Veni_Creator", "Pange_Lingua"]),
    ("Close", "fixed", ["Silent Night.1", "amazing-mutopia"]),
]
# Least fitting first; removed one by one until the set fits the target.
MERGED_CUTS = [
    "Lully-Salve", "benoit_magnificat", "benoit_ave_maria", "/Salve_Regina",
    "Veni_Creator", "Pange_Lingua", "Winter Wonderland", "We Wish You", "Rudolph",
    "Feliz Navidad", "Old100", "Diademata", "Do They Know", "the-seven-joys-of-mary",
    "SchubertF-D962",
]


def pick(key):
    """Find the one ALL/HYMNS entry whose path contains key.
    Prefix MU:, MF: or HY: to limit the search to that web folder."""
    pool = ALL + HYMNS
    pref = {"MU:": MU, "MF:": MF, "HY:": HY}
    for k, folder in pref.items():
        if key.startswith(k):
            key = key[len(k):]
            pool = [e for e in pool if e[1].startswith(folder)]
    hits = [e for e in pool if key in e[1]]
    seen, uniq = set(), []
    for e in hits:
        if e[1] not in seen:
            seen.add(e[1])
            uniq.append(e)
    if len(uniq) != 1:
        raise ValueError(f"MERGED key {key!r} matched {len(uniq)} songs")
    return uniq[0]


def energy(s):
    notes = sum(1 for t in s["tracks"] for e in t if e[1] == "note_on")
    return notes / max(1.0, s["secs"])


def order_section(songs, mode):
    if mode == "fixed":
        return songs
    by = sorted(songs, key=energy)
    if mode == "rise":
        return by
    if mode == "fall":
        return by[::-1]
    up, down = by[0::2], by[1::2]          # arch: climb, peak, come back down
    return up + down[::-1]


def build_merged():
    """Load MERGED, drop MERGED_CUTS until it fits, order each section."""
    keys = [k for _, _, ks in MERGED for k in ks]
    flat = [pick(k) for k in keys]
    if len({e[1] for e in flat}) != len(flat):
        raise ValueError("a song is listed twice in MERGED")
    loaded = dict(zip(keys, load_songs(flat)))
    total = lambda ks: sum(loaded[k]["secs"] + GAP_SECONDS for k in ks) / 60
    keep = list(keys)
    cut = []
    for c in MERGED_CUTS:
        if total(keep) <= MERGED_TARGET_MINUTES:
            break
        keep.remove(c)
        cut.append(loaded[c]["name"])
    playlist = []
    for name, mode, ks in MERGED:
        sec = [loaded[k] for k in ks if k in keep]
        for song in sec:
            song["section"] = name
        playlist += order_section(sec, mode)
    return playlist, cut

# Public domain / free license only (Mutopia). One version of each carol.
PD = [
    web(MU + "es_ist_ein_ros.mid"),
    web(MU + "greensleeves.mid"),
    web(MU + "first_noel.mid"),
    web(MU + "Puer_natus_est.mid"),
    web(MU + "carol.mid"),
    web(MU + "thehollyandtheivy.mid"),
    web(MU + "GoodKingWenceslas.mid"),
    web(MU + "In_dulci_jubilo.mid"),
    web(MU + "Nuz_my_dzis_krzescijani.mid"),
    web(MU + "bortniansky-xmas-kontakion.mid"),
    web(MU + "adeste_fideles.mid"),
    web(MU + "stille-orig.mid"),
    web(MU + "stille-nacht.mid"),
]
PD_SPEED = 0.70   # PD carols play at 70% speed; the set repeats to fill time


def tempo_map(mid):
    tick, tm = 0, []
    for msg in mido.merge_tracks(mid.tracks):
        tick += msg.time
        if msg.type == "set_tempo":
            tm.append((tick, msg.tempo))
    return tm


def load_archive_maps(entries):
    wanted = {"clean_midi/" + e[2] for e in entries if e[0] == "lib" and e[2]}
    maps = {}
    if not wanted:
        return maps
    with tarfile.open(ARCHIVE, "r:gz") as tar:
        for member in tar:
            if member.name in wanted:
                mid = mido.MidiFile(file=io.BytesIO(tar.extractfile(member).read()))
                maps[member.name[len("clean_midi/"):]] = tempo_map(mid)
    return maps


def split_voices(ev):
    """Split one polyphonic part into melody / middle / bass by chord position."""
    ons = {}
    for e in ev:
        if e[1] == "note_on":
            ons.setdefault(e[0], []).append(e[2])
    role = {}   # (tick, note) -> 0 melody, 1 middle, 2 bass
    for t, notes in ons.items():
        hi, lo = max(notes), min(notes)
        for n in notes:
            role[(t, n)] = 0 if n == hi else (2 if n == lo else 1)
    out = [[], [], []]
    held = {}   # note -> stack of voices currently sounding it
    for e in ev:
        if e[1] == "note_on":
            v = role[(e[0], e[2])]
            held.setdefault(e[2], []).append(v)
            out[v].append(e)
        else:
            stack = held.get(e[2])
            if stack:
                out[stack.pop(0)].append(e)
    return [o for o in out if any(x[1] == "note_on" for x in o)]


def song_events(path, tm):
    """Return (5 tracks of (tick, type, note, vel), tempos, length, roles) at OUT_TPB."""
    mid = mido.MidiFile(path)
    scale = OUT_TPB / mid.ticks_per_beat
    parts = []
    for trk in mid.tracks:
        tick, by_ch = 0, {}
        for msg in trk:
            tick += msg.time
            if msg.type not in ("note_on", "note_off"):
                continue
            on = msg.type == "note_on" and msg.velocity > 0
            by_ch.setdefault(msg.channel, []).append(
                (round(tick * scale), "note_on" if on else "note_off",
                 msg.note, msg.velocity if on else 0))
        for ch, ev in by_ch.items():
            n = sum(1 for e in ev if e[1] == "note_on")
            if n:
                parts.append([ch == 9, n, ev])
    seen, uniq = set(), []
    for p in parts:                      # drop exact duplicate parts
        key = tuple(p[2])
        if key not in seen:
            seen.add(key)
            uniq.append(p)
    melodic = [p for p in uniq if not p[0]]
    drums = [p for p in uniq if p[0]]
    if len(melodic) == 1:
        melodic = [[False, sum(1 for e in v if e[1] == "note_on"), v]
                   for v in split_voices(melodic[0][2])]
    melodic.sort(key=lambda p: -p[1])
    drums.sort(key=lambda p: -p[1])
    ordered = (melodic + drums)[:5]
    tracks = [p[2] for p in ordered] + [[] for _ in range(5 - len(ordered))]
    length = max((e[0] for t in tracks for e in t), default=0)
    tempos = [(round(t * scale), tp) for t, tp in tm] or [(0, 500000)]
    tempos = [tempos[0]] + [x for x in tempos[1:] if x[0] < length]
    if tempos[0][0] != 0:
        tempos.insert(0, (0, tempos[0][1]))
    roles = ["drums" if p[0] else "melodic" for p in ordered]
    tracks, tempos, length = shorten_rests(tracks, tempos, length)
    key = detect_key([t for t, r in zip(tracks, roles) if r != "drums"])
    shift = 0
    if SHARED_KEY:
        tonic, mode, _ = key
        shift = (home_pc(mode) - tonic) % 12
        if shift > MAX_UP:
            shift -= 12          # lean lower: down up to 8, up at most MAX_UP
        tracks = [transpose(t, shift) if r != "drums" else t
                  for t, r in zip(tracks, roles)] + tracks[len(roles):]
    for ch, top in OCTAVE_DOWN_ABOVE.items():
        if ch - 1 < len(roles) and roles[ch - 1] != "drums":
            tracks[ch - 1] = [(tk, ty, n - 12 if n > top else n, v)
                              for tk, ty, n, v in tracks[ch - 1]]
    def under_ceiling(n):
        for _ in range(MAX_DROPS):
            if n > CEILING:
                n -= 12
        return n
    tracks = [[(tk, ty, under_ceiling(n), v) for tk, ty, n, v in t] if r != "drums" else t
              for t, r in zip(tracks, roles)] + tracks[len(roles):]
    for ch in LEGATO_CHANNELS:
        if ch - 1 < len(roles) and roles[ch - 1] != "drums":
            tracks[ch - 1] = legato(tracks[ch - 1])
    return tracks, tempos, length, roles, key, shift


def legato(track):
    """Stretch every note to the start of the next note (chords move together).
    The song's last notes keep their own length."""
    notes, held = [], {}
    for tk, ty, n, v in track:
        if ty == "note_on":
            held.setdefault(n, []).append((tk, v))
        elif held.get(n):
            on, v0 = held[n].pop(0)
            notes.append([on, tk, n, v0])
    onsets = sorted({x[0] for x in notes})
    nxt = {a: b for a, b in zip(onsets, onsets[1:])}
    for x in notes:
        if x[0] in nxt:
            x[1] = nxt[x[0]]
    out = []
    for on, off, n, v in notes:
        out.append((on, "note_on", n, v))
        out.append((off, "note_off", n, 0))
    out.sort(key=lambda e: (e[0], 0 if e[1] == "note_off" else 1))
    return out


def shorten_rests(tracks, tempos, length):
    """Cut any silence inside the song (nothing sounding on any track) longer
    than MAX_REST seconds down to MAX_REST, and hold the chord that ended
    the music right up to the next note, so the rest is a ringing chord."""
    while True:
        ev = sorted(((e[0], 0 if e[1] == "note_off" else 1) for t in tracks for e in t))
        held, ss, span = 0, None, None
        for tk, on in ev:
            if on:
                if held == 0 and ss is not None and tk > ss:
                    tp = max((x for x in tempos if x[0] <= ss), default=tempos[0])[1]
                    tps = OUT_TPB * 1e6 / tp              # ticks per second
                    if (tk - ss) / tps > MAX_REST + 0.01:
                        span = (ss, tk, round(MAX_REST * tps))
                        break
                held += 1
            else:
                held -= 1
                if held == 0:
                    ss = tk
        if not span:
            return tracks, tempos, length
        ss, ts, keep = span
        cut = (ts - ss) - keep
        new_tracks = []
        for t in tracks:
            out = []
            for tk, ty, n, v in t:
                if tk >= ts:
                    tk -= cut
                elif ty == "note_off" and ss - OUT_TPB <= tk <= ss:
                    tk = ss + keep                         # hold the last chord
                out.append((tk, ty, n, v))
            out.sort(key=lambda e: (e[0], 0 if e[1] == "note_off" else 1))
            new_tracks.append(out)
        tracks = new_tracks
        tempos = [(t - cut if t >= ts else min(t, ss), tp) for t, tp in tempos]
        length -= cut


NOTE_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]


def detect_key(tracks):
    """Krumhansl-Schmuckler key finding on duration-weighted pitch classes.
    Returns (tonic pitch class, 'major' or 'minor', correlation)."""
    hist = [0.0] * 12
    for t in tracks:
        held = {}
        for tk, ty, n, v in t:
            if ty == "note_on":
                held.setdefault(n, []).append(tk)
            elif held.get(n):
                hist[n % 12] += max(1, tk - held[n].pop(0))
    if not any(hist):
        return (0, "major", 0.0)

    def corr(a, b):
        ma, mb = sum(a) / 12, sum(b) / 12
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
        return num / den if den else 0.0

    best = (0, "major", -2.0)
    for tonic in range(12):
        rot = hist[tonic:] + hist[:tonic]
        for mode, prof in (("major", MAJOR), ("minor", MINOR)):
            r = corr(rot, prof)
            if r > best[2]:
                best = (tonic, mode, r)
    return best


def home_pc(mode):
    """Home note pitch class in the shared key for a major or minor song."""
    return KEY_MAJOR if mode == "major" else (KEY_MAJOR - 3) % 12


def transpose(track, shift):
    """Shift every note; fold up an octave below LOWEST_NOTE (no mud)."""
    out = []
    for tk, ty, n, v in track:
        m = n + shift
        while m > 127:
            m -= 12
        while m < LOWEST_NOTE:
            m += 12
        out.append((tk, ty, m, v))
    return out


def seconds(tempos, end):
    total, pos, cur = 0.0, 0, tempos[0][1]
    for t, tp in tempos:
        if t >= end:
            break
        total += (t - pos) * cur / 1e6 / OUT_TPB
        pos, cur = t, tp
    return total + (end - pos) * cur / 1e6 / OUT_TPB


def load_songs(entries):
    maps = load_archive_maps(entries)
    songs = []
    for kind, rel, orig, bpm in entries:
        if kind == "lib":
            path = os.path.join(SRC, rel)
            tm = maps[orig] if orig else [(0, mido.bpm2tempo(bpm or 120))]
            name = os.path.basename(rel).rsplit("_", 1)[0].replace("2_Processed_5Tracks__", "")
            src = "library"
        else:
            path = os.path.join(WEB, rel)
            tm = tempo_map(mido.MidiFile(path))
            name = os.path.basename(rel)[:-4].replace("-", " ").replace("_", " ").title()
            src = "Mutopia (free license)" if "Mutopia" in rel else "MFiles (non-commercial)"
        tr, tempos, length, roles, key, shift = song_events(path, tm)
        songs.append(dict(name=name, src=src, tracks=tr, tempos=tempos, length=length,
                          secs=seconds(tempos, length + OUT_TPB), roles=roles,
                          key=key, shift=shift))
    return songs


def find_drone(tracks, start, s, offset, prefer=None):
    """Pick the note held through the gap: from the non-drum notes still
    sounding as the song ends (off in the last two beats of the non-drum
    parts), prefer the next song's home note, then any home note, then the
    lowest. Returns (track, index of
    that note_off) so build() can move the off to the next song's start."""
    # measure from the last non-drum note, so songs that end on drums still work
    last = max((x[0] for i, r in enumerate(s["roles"]) if r != "drums"
                for x in tracks[i][start[i]:] if x[1] == "note_off"), default=None)
    if last is None:
        return None
    tail = last - 2 * OUT_TPB
    home_set = {home_pc("major"), home_pc("minor")}
    best = None
    for i, role in enumerate(s["roles"]):
        if role == "drums":
            continue
        ev = tracks[i][start[i]:]
        for j, (tk, ty, n, v) in enumerate(ev):
            if ty != "note_off" or tk < tail:
                continue
            # skip if the same pitch is struck again after this off
            if any(x[2] == n and x[1] == "note_on" for x in ev[j + 1:]):
                continue
            # in a shared key, prefer the home notes C or A; then the lowest
            rank = ((n % 12 != prefer) if prefer is not None else False,
                    (n % 12 not in home_set) if SHARED_KEY else False, n)
            if best is None or rank < best[0]:
                best = (rank, i, start[i] + j)
    return (best[1], best[2]) if best else None


def build(songs, factor):
    """Lay songs end to end. factor > 1 slows everything down."""
    tracks = [[] for _ in range(5)]
    tempo_ev = []
    offset = 0
    gap_ticks = OUT_TPB * 4
    gap_tempo = int(GAP_SECONDS / 4 * 1e6 * factor)
    pending = None   # (track, index of the note_off to move) from the last song
    for idx, s in enumerate(songs):
        nxt = songs[idx + 1] if idx + 1 < len(songs) else s
        prefer = home_pc(nxt["key"][1]) if SHARED_KEY else None   # lead into next song
        first = min((e[0] for t in s["tracks"] for e in t), default=0)
        if pending:
            ti, k = pending
            tk, ty, n, v = tracks[ti][k]
            tracks[ti][k] = (offset + first, ty, n, v)
        start = [len(t) for t in tracks]
        for i, t in enumerate(s["tracks"]):
            tracks[i].extend((offset + e[0],) + e[1:] for e in t)
        pending = find_drone(tracks, start, s, offset, prefer) if DRONE_GAP else None
        tempo_ev.extend((offset + t, int(tp * factor)) for t, tp in s["tempos"])
        end = offset + s["length"] + OUT_TPB          # last notes ring a beat
        tempo_ev.append((end, gap_tempo))
        offset = end + gap_ticks
    if pending:                                       # last song: ring to the end
        ti, k = pending
        tk, ty, n, v = tracks[ti][k]
        tracks[ti][k] = (offset, ty, n, v)
    mid = mido.MidiFile(type=1, ticks_per_beat=OUT_TPB)
    for i in range(5):
        trk = mido.MidiTrack()
        trk.append(mido.MetaMessage("track_name", name=f"Ch{i + 1}", time=0))
        ev = [(t, 0 if ty == "note_off" else 2, mido.Message(ty, channel=i, note=n, velocity=v))
              for t, ty, n, v in tracks[i]]
        if i == 0:
            ev += [(t, 1, mido.MetaMessage("set_tempo", tempo=tp)) for t, tp in tempo_ev]
        ev.sort(key=lambda x: (x[0], x[1]))
        last = 0
        for t, _, msg in ev:
            trk.append(msg.copy(time=t - last))
            last = t
        trk.append(mido.MetaMessage("end_of_track", time=max(0, offset - last)))
        mid.tracks.append(trk)
    return mid


def write_set(songs, factor, stem, label, tag="_2hr", out_dir=OUT_DIR):
    full_path = os.path.join(out_dir, f"{stem}{tag}_5ch.mid")
    build(songs, factor).save(full_path)
    parts, cur, acc = [], [], 0
    for s in songs:
        cur.append(s)
        acc += (s["secs"] + GAP_SECONDS) * factor
        if acc >= PART_MINUTES * 60 - 60:
            parts.append(cur)
            cur, acc = [], 0
    if cur:
        parts.append(cur)
    for i, p in enumerate(parts, 1):
        build(p, factor).save(os.path.join(out_dir, f"{stem}_Part{i}_5ch.mid"))

    lines = [label, f"Tempo: each song plays at {100 / factor:.0f}% of its original speed",
             f"Key: every song moved to {NOTE_NAMES[home_pc('major')]} major / "
             f"{NOTE_NAMES[home_pc('minor')]} minor (same notes); "
             "'?' = key guess less certain" if SHARED_KEY else "Key: original keys", ""]
    t = 0
    for s in songs:
        bpm = mido.tempo2bpm(s["tempos"][0][1]) / factor
        lines.append(f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}  "
                     + (f"<{s['section']}>  " if s.get("section") else "")
                     + f"{s['name']}  [{s['src']}]  ({bpm:.0f} BPM start)  "
                     f"ch1-{len(s['roles'])} = {', '.join(s['roles'])}  "
                     f"key {NOTE_NAMES[s['key'][0]]} {s['key'][1]}"
                     f"{'?' if s['key'][2] < 0.6 else ''}"
                     + (f", moved {s['shift']:+d}" if SHARED_KEY else ""))
        t += (s["secs"] + GAP_SECONDS) * factor
    lines.append(f"\nTotal: {int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}")
    with open(os.path.join(out_dir, f"{stem}_Tracklist.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("\n", os.path.basename(full_path), os.path.getsize(full_path), "bytes,",
          round(mido.MidiFile(full_path).length / 60, 1), "min")
    for i in range(1, len(parts) + 1):
        p = os.path.join(out_dir, f"{stem}_Part{i}_5ch.mid")
        print(" ", os.path.basename(p), os.path.getsize(p), "bytes,",
              round(mido.MidiFile(p).length / 60, 1), "min")
    print()


def main():
    for d in (OUT_DIR, HYMN_DIR, MERGED_DIR):
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):             # clear the previous build
            if old.endswith((".mid", ".txt")):
                os.remove(os.path.join(d, old))

    merged, cut = build_merged()
    write_set(merged, 1.0, "Christmas_and_Hymns",
              f"CHRISTMAS + HYMNS: {len(merged)} pieces, each once, shaped like an evening. "
              f"Left out to fit ~2 hours: {', '.join(cut) or 'none'}",
              tag="", out_dir=MERGED_DIR)

    hymns = load_songs(HYMNS)
    write_set(hymns, 1 / HYMN_SPEED, "Hymns",
              f"HYMNS: {len(hymns)} sacred pieces, each once. Mutopia files are free to "
              "post (credits in 08_Web_Hymns); the 2 library files are dataset arrangements.",
              tag="", out_dir=HYMN_DIR)

    allsongs = load_songs(ALL)
    write_set(allsongs, 1 / ALL_SPEED, "Christmas_AllSongs",
              f"ALL SONGS: {len(allsongs)} Christmas songs, each once (personal / non-commercial use)",
              tag="")

    full = load_songs(FULL)
    raw = sum(s["secs"] + GAP_SECONDS for s in full)
    write_set(full, TARGET_MINUTES * 60 / raw, "Christmas_Soothing",
              "FULL SET: library songs + MFiles + Mutopia carols (personal / non-commercial use)")

    pd = load_songs(PD)
    one_pass = sum(s["secs"] + GAP_SECONDS for s in pd) / PD_SPEED
    rounds = max(1, round(TARGET_MINUTES * 60 / one_pass))
    playlist = []
    for r in range(rounds):                   # rotate the order each round
        k = (r * 5) % len(pd)
        playlist += pd[k:] + pd[:k]
    raw = sum(s["secs"] + GAP_SECONDS for s in playlist)
    write_set(playlist, TARGET_MINUTES * 60 / raw, "Christmas_PublicDomain",
              f"PUBLIC DOMAIN SET: {len(pd)} Mutopia carols, {rounds} rounds in rotating order "
              "(safe to post / monetize; credit mutopiaproject.org)")


if __name__ == "__main__":
    main()
