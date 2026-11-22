#!/usr/bin/env python3
"""
Python Scripts Organizer
========================
Moves all Python scripts from the Desktop into a clean folder structure
inside:  Desktop/MIDI Library/Python/

Folder structure created:
  Genre_Generators/
    House/
    Disco_Eurodance/
    Punk_NewWave/
    UK_Garage/
    Other_Genres/
  Song_Generators/
    DFA_Numbered_Series/
    NewOrder_LCD_Radiohead/
    Other_Artists/
  Ambient_Slow/
  MIDI_Tools/
  Audio_Wavetable/
  Analysis/
  Downloaders/
  Animation_Visual/
  Other_Utils/

Source locations scanned:
  - Desktop/MIDI Library/Python/*.py  (and output/ subfolder)
  - Desktop/Midi Files/*.py         (the ambient "med" scripts)
  - Desktop/MidiNote_Quantizer.py

Run with DRY_RUN = True first to preview, then set False to execute.
"""

import shutil
from pathlib import Path

DRY_RUN = False

BASE     = Path("/Users/danoconnor/Desktop/MIDI Library/Python")
MIDI_SRC = Path("/sessions/eager-friendly-pasteur/mnt/Desktop/Midi Files")
DESK_SRC = Path("/sessions/eager-friendly-pasteur/mnt/Desktop")

# ── Skip these — they live in Midi Files/_Scripts and stay there ──────────
SKIP_NAMES = {"reorganize_midi_library.py", "midi_smart_rename.py",
              "MidiFile_Filter.py", "organize_scripts.py"}

# ─── FULL FILE MAP ────────────────────────────────────────────────────────────
# Format:  "original_filename.py": ("Subfolder/Path", "NewName.py")
# original_filename is looked up in source directories automatically.

FILE_MAP = {

    # ── Genre_Generators / House ──────────────────────────────────────────
    "house.py":              ("Genre_Generators/House", "House_MultiStyle.py"),
    "hiphouse.py":           ("Genre_Generators/House", "House_Funky_HipHouse.py"),
    "houseBEST.py":          ("Genre_Generators/House", "House_90sTechno.py"),
    "houseBESTupdated.py":   ("Genre_Generators/House", "House_90sTechno_v2.py"),
    "basshouse.py":          ("Genre_Generators/House", "House_Bass_DFA.py"),
    "basshouseupdate.py":    ("Genre_Generators/House", "House_Bass_DFA_v2.py"),
    "basshouseupdate2.py":   ("Genre_Generators/House", "House_Bass_DFA_v3.py"),
    "divahouse.py":          ("Genre_Generators/House", "House_Diva_Soulful.py"),
    "house90.py":            ("Genre_Generators/House", "House_90sChic.py"),
    "microhouse.py":         ("Genre_Generators/House", "House_Micro_Minimal.py"),
    "minhouse.py":           ("Genre_Generators/House", "House_Minimal.py"),
    "nudisco.py":            ("Genre_Generators/House", "House_NuDisco_Funky.py"),
    "housedfa.py":           ("Genre_Generators/House", "House_ImOnFire_Remix.py"),
    "housejames.py":         ("Genre_Generators/House", "House_Temptation_Remix_v2.py"),
    "HouseTemplate.py":      ("Genre_Generators/House", "House_Temptation_Template.py"),
    "HouseGuide.py":         ("Genre_Generators/House", "House_Remix_Guide.py"),
    "basic.py":              ("Genre_Generators/House", "House_BasicPattern.py"),
    "basicupdate.py":        ("Genre_Generators/House", "House_BasicPattern_v2.py"),
    "shakegroove.py":        ("Genre_Generators/House", "House_ShakeYourGroove.py"),
    "boogie.py":             ("Genre_Generators/House", "House_Boogie.py"),
    "boogieupdatesd.py":     ("Genre_Generators/House", "House_Boogie_v2.py"),
    "indiesoul.py":          ("Genre_Generators/House", "House_IndieSoul.py"),
    "indielec.py":           ("Genre_Generators/House", "House_IndieElectronica.py"),
    "indieelectronica.py":   ("Genre_Generators/House", "House_IndieElectronica_Multi.py"),
    "housedfamedi.py":       ("Genre_Generators/House", "House_ImOnFire_Remix_v2.py"),
    "timetime.py":           ("Genre_Generators/House", "House_TimePattern.py"),

    # ── Genre_Generators / Disco_Eurodance ────────────────────────────────
    "disco.py":              ("Genre_Generators/Disco_Eurodance", "Disco_DFA_Extended.py"),
    "discofever.py":         ("Genre_Generators/Disco_Eurodance", "Disco_Fever_DFA.py"),
    "discofeverupdated.py":  ("Genre_Generators/Disco_Eurodance", "Disco_Fever_DFA_v2.py"),
    "70disco.py":            ("Genre_Generators/Disco_Eurodance", "Disco_70s.py"),
    "70discoupdate.py":      ("Genre_Generators/Disco_Eurodance", "Disco_70s_v2.py"),
    "eurodance.py":          ("Genre_Generators/Disco_Eurodance", "EuroDance.py"),
    "DFAlong.py":            ("Genre_Generators/Disco_Eurodance", "Disco_DFA_Long.py"),
    "discodfa2.py":          ("Genre_Generators/Disco_Eurodance", "Disco_DFA_v2.py"),
    "80spopfunk.py":         ("Genre_Generators/Disco_Eurodance", "PopFunk_80s.py"),
    "shimpop.py":            ("Genre_Generators/Disco_Eurodance", "Shimmer_Pop.py"),
    "midisongs.py":          ("Genre_Generators/Disco_Eurodance", "Lofi_Generator.py"),
    "midisong.py":           ("Genre_Generators/Disco_Eurodance", "NewOrder_ConsoleStyle.py"),
    "fielddisc.py":          ("Genre_Generators/Disco_Eurodance", "TheField_OJays_Disco.py"),

    # ── Genre_Generators / Punk_NewWave ───────────────────────────────────
    "punk80s.py":            ("Genre_Generators/Punk_NewWave", "Punk_80s.py"),
    "postpunk.py":           ("Genre_Generators/Punk_NewWave", "PostPunk.py"),
    "postpunkLCD.py":        ("Genre_Generators/Punk_NewWave", "LCDSoundSystem_PostPunk.py"),
    "punkgen.py":            ("Genre_Generators/Punk_NewWave", "Punk_Generator.py"),
    "punkpop90s.py":         ("Genre_Generators/Punk_NewWave", "PunkPop_90s.py"),
    "poppunk.py":            ("Genre_Generators/Punk_NewWave", "PopPunk.py"),
    "indierock.py":          ("Genre_Generators/Punk_NewWave", "IndieRock.py"),
    "modernrock.py":         ("Genre_Generators/Punk_NewWave", "ModernRock.py"),
    "modrock.py":            ("Genre_Generators/Punk_NewWave", "ModernRock_v2.py"),
    "newwave.py":            ("Genre_Generators/Punk_NewWave", "NewWave.py"),
    "newwave80s.py":         ("Genre_Generators/Punk_NewWave", "NewWave_80s.py"),
    "discpnk.py":            ("Genre_Generators/Punk_NewWave", "DiscoPunk_EighthNote.py"),
    "discopunk.py":          ("Genre_Generators/Punk_NewWave", "Cure_JustLikeHeaven_DiscoPunk.py"),
    "discopunktemp.py":      ("Genre_Generators/Punk_NewWave", "DiscoPunk_Template.py"),

    # ── Genre_Generators / UK_Garage ─────────────────────────────────────
    "ukgarage.py":           ("Genre_Generators/UK_Garage", "UKGarage.py"),
    "ukgaragunnupdated.py":  ("Genre_Generators/UK_Garage", "UKGarage_DFA_v2.py"),
    "UKGDFAgreat5.py":       ("Genre_Generators/UK_Garage", "Radiohead_Crosseyed_DarkUKGarage.py"),
    "futuregarage.py":       ("Genre_Generators/UK_Garage", "FutureGarage.py"),

    # ── Genre_Generators / Other_Genres ──────────────────────────────────
    "jazzrap.py":            ("Genre_Generators/Other_Genres", "JazzRap.py"),
    "nineties_rap.py":       ("Genre_Generators/Other_Genres", "NinetiesRap.py"),
    "jambands90s.py":        ("Genre_Generators/Other_Genres", "JamBands_90s.py"),
    "gypsy.py":              ("Genre_Generators/Other_Genres", "Gypsy_MinorKey.py"),
    "clouds.py":             ("Genre_Generators/Other_Genres", "JazzHipHop.py"),
    "songmaker.py":          ("Genre_Generators/Other_Genres", "SongMaker_Template.py"),

    # ── Song_Generators / DFA_Numbered_Series ────────────────────────────
    "DFAgreat.py":              ("Song_Generators/DFA_Numbered_Series", "DFA_01_SisterSavior.py"),
    "DFAgreat1.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_02_BeatConnection.py"),
    "DFAgreat2.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_03_TerjeCosmic.py"),
    "DFAgreat3.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_04_ElectronicDisco.py"),
    "DFAgreat4.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_05_CaveStyle.py"),
    "DFAgreat5.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_06_Radiohead_Crosseyed.py"),
    "DFAgreat6.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_07_UnknownZone.py"),
    "DFAgreat6unknmupdate.py":  ("Song_Generators/DFA_Numbered_Series", "DFA_07_UnknownZone_v2.py"),
    "DFAgreat7.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_08_FrenchHornRebellion.py"),
    "DFAgreat7beachupdate.py":  ("Song_Generators/DFA_Numbered_Series", "DFA_08_FrenchHornRebellion_Beach.py"),
    "DFAgreat8.py":             ("Song_Generators/DFA_Numbered_Series", "DFA_09_ArcadeFire.py"),
    "DFblocs.py":               ("Song_Generators/DFA_Numbered_Series", "DFA_RobinS_ShowMeLove.py"),
    "DFblocsshowupdated.py":    ("Song_Generators/DFA_Numbered_Series", "DFA_RobinS_ShowMeLove_v2.py"),
    "DFdogs.py":                ("Song_Generators/DFA_Numbered_Series", "DFA_U2_AllIWantIsYou.py"),
    "DFArcade.py":              ("Song_Generators/DFA_Numbered_Series", "DFA_Florence_DogDays.py"),
    "dfatests.py":              ("Song_Generators/DFA_Numbered_Series", "DFA_WAV_Converter_GUI.py"),
    "song - fest1.py":          ("Song_Generators/DFA_Numbered_Series", "DFA_Festival_SisterSavior.py"),
    "Song - greatsong.py":      ("Song_Generators/DFA_Numbered_Series", "DFA_Rapture_SisterSavior.py"),

    # ── Song_Generators / NewOrder_LCD_Radiohead ─────────────────────────
    "bluemonday.py":         ("Song_Generators/NewOrder_LCD_Radiohead", "NewOrder_BlueMonday.py"),
    "bluemonupadted.py":     ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_WeirdFishes_DFA_v2.py"),
    "LCDhome.py":            ("Song_Generators/NewOrder_LCD_Radiohead", "NewOrder_AgeOfConsent.py"),
    "LCDhome2.py":           ("Song_Generators/NewOrder_LCD_Radiohead", "NewOrder_AgeOfConsent_v2.py"),
    "wierd.py":              ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_WeirdFishes_DFA.py"),
    "wierdupdate.py":        ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_WeirdFishes_DFA_v3.py"),
    "apart.py":              ("Song_Generators/NewOrder_LCD_Radiohead", "JoyDivision_Apart_DFA.py"),
    "apartupdate.py":        ("Song_Generators/NewOrder_LCD_Radiohead", "JoyDivision_Apart_DFA_v2.py"),
    "radioheadgreat.py":     ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_NationalAnthem.py"),
    "nationalanth.py":       ("Song_Generators/NewOrder_LCD_Radiohead", "NationalAnthem_DrumSynth.py"),
    "goodradio.py":          ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_NationalAnthem_DFA.py"),
    "goodradioupdated.py":   ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_NationalAnthem_DFA_v2.py"),
    "mightbe.py":            ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_Angular_DFA.py"),
    "mightbeupdated.py":     ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_Angular_DFA_v2.py"),
    "need.py":               ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_AllINeed.py"),
    "letdown.py":            ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_LetDown.py"),
    "knives.py":             ("Song_Generators/NewOrder_LCD_Radiohead", "Radiohead_KnivesOut.py"),

    # ── Song_Generators / Other_Artists ──────────────────────────────────
    "HouseGood.py":          ("Song_Generators/Other_Artists", "SoftCell_TaintedLove_House.py"),
    "BlisstoEX.py":          ("Song_Generators/Other_Artists", "James_SaySomething_House.py"),
    "mrjones.py":            ("Song_Generators/Other_Artists", "CountingCrows_MrJones_DFA.py"),
    "mrjonesupdated.py":     ("Song_Generators/Other_Artists", "CountingCrows_MrJones_DFA_v2.py"),
    "bronski.py":            ("Song_Generators/Other_Artists", "BronskiBeat_PerfectBeat_DFA.py"),
    "bronskiupdate.py":      ("Song_Generators/Other_Artists", "BronskiBeat_PerfectBeat_DFA_v2.py"),
    "chic.py":               ("Song_Generators/Other_Artists", "HotChip_ReadyForFloor_House.py"),
    "cutcopy.py":            ("Song_Generators/Other_Artists", "CutCopy_TimeStands_DFA.py"),
    "cutcopyupdated.py":     ("Song_Generators/Other_Artists", "CutCopy_TimeStands_DFA_v2.py"),
    "broken.py":             ("Song_Generators/Other_Artists", "BrokenSocialScene_AllToAll_DFA.py"),
    "brokenupdated.py":      ("Song_Generators/Other_Artists", "BrokenSocialScene_AllToAll_DFA_v2.py"),
    "takeonmedisco.py":      ("Song_Generators/Other_Artists", "AHa_TakeOnMe_DiscoPunk.py"),
    "takeonmediscoupdate.py":("Song_Generators/Other_Artists", "AHa_TakeOnMe_DiscoPunk_v2.py"),
    "country.py":            ("Song_Generators/Other_Artists", "BigCountry_InABigCountry_House.py"),
    "offsprdfa.py":          ("Song_Generators/Other_Artists", "Offspring_DFA.py"),
    "leddfa.py":             ("Song_Generators/Other_Artists", "LedZeppelin_DFA.py"),
    "oogie.py":              ("Song_Generators/Other_Artists", "TasteOfHoney_BoogieOogie_House.py"),
    "drivingbass.py":        ("Song_Generators/Other_Artists", "Doves_Pounding_DFA.py"),
    "song - trip hop.py":    ("Song_Generators/Other_Artists", "Cure_Heaven_TripHop.py"),
    "with.py":               ("Song_Generators/Other_Artists", "U2_WithOrWithoutYou_House.py"),
    "withorwithout.py":      ("Song_Generators/Other_Artists", "U2_WithOrWithoutYou_DFA.py"),
    "discopunk.py":          ("Song_Generators/Other_Artists", "Cure_JustLikeHeaven_DiscoPunk.py"),
    "flthouse.py":           ("Song_Generators/Other_Artists", "TheField_Hypnotic_House.py"),
    "eyesgood.py":           ("Song_Generators/Other_Artists", "BrokenSocial_Swimmers_DFA.py"),
    "carsgood.py":           ("Song_Generators/Other_Artists", "TheCars_EyesWithoutFace_DFA.py"),
    "cars5.py":              ("Song_Generators/Other_Artists", "TheCars_Drive_Atmospheric.py"),
    "foutetthom5.py":        ("Song_Generators/Other_Artists", "FourTet_Burial_DFA.py"),
    "foutetthom5updated.py": ("Song_Generators/Other_Artists", "FourTet_Burial_DFA_v2.py"),
    "foutburialgood.py":     ("Song_Generators/Other_Artists", "FourTet_Burial_DFA_v3.py"),
    "rancid.py":             ("Song_Generators/Other_Artists", "Rancid_Detroit_Disco.py"),
    "rancidupdated.py":      ("Song_Generators/Other_Artists", "Rancid_Detroit_Disco_v2.py"),
    "borntobe.py":           ("Song_Generators/Other_Artists", "BornAlive_DFA.py"),
    "borntobeupdated.py":    ("Song_Generators/Other_Artists", "BornAlive_DFA_v2.py"),
    "4onflorr.py":           ("Song_Generators/Other_Artists", "Rancid_Detroit_House.py"),
    "Song - love.py":        ("Song_Generators/Other_Artists", "UKGarage_YourLove_DFA.py"),
    "song - dept.py":        ("Song_Generators/Other_Artists", "DFA_Deceptacon.py"),
    "Song - surrender.py":   ("Song_Generators/Other_Artists", "DFA_Surrender.py"),
    "Song - Rallygreat.py":  ("Song_Generators/Other_Artists", "DFA_Rally_House.py"),
    "Song - offon.py":       ("Song_Generators/Other_Artists", "DFA_OFFON.py"),
    "minecomp.py":           ("Song_Generators/Other_Artists", "Mining_Competitions_Map.py"),
    "goodbass.py":           ("Song_Generators/Other_Artists", "PunkDFA_Bassline.py"),
    "ready.py":              ("Song_Generators/Other_Artists", "HotChip_ReadyForFloor_v2.py"),
    "eyes.py":               ("Song_Generators/Other_Artists", "TheCars_EyesWithoutFace.py"),
    "gypsy.py":              ("Genre_Generators/Other_Genres", "Gypsy_MinorKey.py"),

    # ── Ambient_Slow (the "med" files from Desktop/Midi Files) ───────────
    "med1.py":               ("Ambient_Slow", "BrokenSocialScene_AllToAll_Ambient.py"),
    "med2.py":               ("Ambient_Slow", "Radiohead_AllINeed_Ambient.py"),
    "med3.py":               ("Ambient_Slow", "BrokenSocialScene_AllToAll_Ambient_v2.py"),
    "med4.py":               ("Ambient_Slow", "BronskiBeat_PerfectBeat_Ambient.py"),
    "lfoomed.py":            ("Ambient_Slow", "HotChip_ReadyForFloor_Ambient.py"),
    "fieldmed.py":           ("Ambient_Slow", "TheField_ILoveMusic_Ambient.py"),
    "greatmed.py":           ("Ambient_Slow", "BigCountry_InABigCountry_Ambient.py"),
    "dfamed.py":             ("Ambient_Slow", "DFA_AmbientDrone.py"),
    "boogmed.py":            ("Ambient_Slow", "TasteOfHoney_BoogieOogie_Ambient.py"),
    "boogwmed.py":           ("Ambient_Slow", "EarthWindFire_BoogieWonderland_Ambient.py"),
    "floormed.py":           ("Ambient_Slow", "HotChip_ReadyForFloor_Ambient_v2.py"),
    "u2med1.py":             ("Ambient_Slow", "U2_WithOrWithoutYou_Ambient.py"),
    "90med.py":              ("Ambient_Slow", "Nineties_Techno_Ambient.py"),
    "goodmend.py":           ("Ambient_Slow", "Doves_Pounding_Ambient.py"),

    # ── MIDI_Tools ────────────────────────────────────────────────────────
    "csvtomidi.py":          ("MIDI_Tools", "CSV_to_MIDI_Chords.py"),
    "csvtomidifile.py":      ("MIDI_Tools", "CSV_to_MIDI_Clustered.py"),
    "midi0to1.py":           ("MIDI_Tools", "MIDI_Arpeggio_Processor.py"),
    "midi2midi.py":          ("MIDI_Tools", "MIDI_Arpeggiator.py"),
    "combine_drums.py":      ("MIDI_Tools", "MIDI_Combine_Drums.py"),
    "styleseq.py":           ("MIDI_Tools", "MIDI_Dynamic_StyleSequencer.py"),
    "MidiNote_Quantizer.py": ("MIDI_Tools", "MIDI_NoteQuantizer_GUI.py"),

    # ── Audio_Wavetable ───────────────────────────────────────────────────
    "wavetable.py":                ("Audio_Wavetable", "Wavetable_Creator.py"),
    "WavetableCreate.py":          ("Audio_Wavetable", "Wavetable_Keyframe_Interp.py"),
    "WavetableCreatorMulti.py":    ("Audio_Wavetable", "Wavetable_Flexible_Builder.py"),
    "wavconvertmono.py":           ("Audio_Wavetable", "WAV_Convert_Mono.py"),
    "eboconvert.py":               ("Audio_Wavetable", "Video_Convert_HAP.py"),
    "convert300.py":               ("Audio_Wavetable", "Image_Convert_300DPI.py"),

    # ── Analysis ──────────────────────────────────────────────────────────
    "Song analysis.py":            ("Analysis", "Song_Audio_Analyzer.py"),
    "MP3 Bass analysis .py":       ("Analysis", "MP3_Bass_Analyzer.py"),
    "MP3 Song looker Great.py":    ("Analysis", "MP3_Song_Analyzer_Complete.py"),

    # ── Downloaders ───────────────────────────────────────────────────────
    "YTdownload.py":               ("Downloaders", "YouTube_Downloader.py"),
    "YTdownload45.py":             ("Downloaders", "YouTube_Segment_Downloader.py"),
    "datascrape.py":               ("Downloaders", "Website_Scraper.py"),
    "netflixlook.py":              ("Downloaders", "Netflix_Search.py"),
    "insta.py":                    ("Downloaders", "Instagram_Downloader.py"),

    # ── Animation_Visual ──────────────────────────────────────────────────
    "solar_system.py":             ("Animation_Visual", "Manim_SolarSystem.py"),
    "froth_flotation.py":          ("Animation_Visual", "Manim_FrothFlotation.py"),
    "groin_animation.py":          ("Animation_Visual", "Manim_CoastalGroin.py"),
    "dispersed_map.py":            ("Animation_Visual", "Map_MiningLocations.py"),
    "resourcemap.py":              ("Animation_Visual", "Map_MiningResources.py"),
    "sand_comparison.py":          ("Animation_Visual", "Manim_SandComparison.py"),

    # ── Other_Utils ───────────────────────────────────────────────────────
    "mdtodoc.py":                  ("Other_Utils", "Markdown_to_Docx.py"),
    "pdfbreak.py":                 ("Other_Utils", "PDF_Chapter_Splitter.py"),
}

# ─── SOURCE SEARCH PATHS ─────────────────────────────────────────────────────
# Directories to look for original files (in order of priority)
SOURCE_DIRS = [
    BASE,
    BASE / "output" / "Use for projects",
    BASE / "output" / "improve",
    MIDI_SRC,
    BASE / "Wavetable Create",   # wait, this is a sibling of Python Files
    Path("/sessions/eager-friendly-pasteur/mnt/Desktop/53hp/Wavetable Create"),
    DESK_SRC,
]

# ─── HELPERS ─────────────────────────────────────────────────────────────────

moved = skipped = errors = 0

def do_move(src: Path, dst: Path):
    global moved, skipped, errors
    if not src.exists():
        print(f"  [MISSING] {src}")
        errors += 1
        return
    if dst.exists():
        print(f"  [EXISTS]  {dst.name} already there, skipping")
        skipped += 1
        return
    action = "[DRY RUN]" if DRY_RUN else "MOVE"
    print(f"  {action}  {src.name}")
    print(f"           → {dst.relative_to(BASE)}")
    if not DRY_RUN:
        try:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            moved += 1
        except Exception as e:
            print(f"  [ERROR]   {e}")
            errors += 1
    else:
        moved += 1

# ─── MAIN ─────────────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("PYTHON SCRIPTS ORGANIZER")
    print(f"Destination: {BASE}")
    print(f"Mode: {'DRY RUN' if DRY_RUN else 'LIVE'}")
    print("=" * 70)

    for original_name, (subfolder, new_name) in FILE_MAP.items():
        if original_name in SKIP_NAMES:
            continue

        # Find the source file
        src = None
        for search_dir in SOURCE_DIRS:
            candidate = search_dir / original_name
            if candidate.exists():
                src = candidate
                break

        if src is None:
            print(f"\n  [NOT FOUND] {original_name}")
            continue

        dst = BASE / subfolder / new_name
        print()
        do_move(src, dst)

    # Move this script itself to Other_Utils at the end
    if not DRY_RUN:
        this = Path(__file__)
        dst = BASE / "Other_Utils" / "organize_scripts.py"
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(this), str(dst))

    print(f"\n{'='*70}")
    print(f"{'DRY RUN COMPLETE' if DRY_RUN else 'DONE'}")
    print(f"  Moved:   {moved}")
    print(f"  Skipped: {skipped}")
    print(f"  Errors:  {errors}")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
