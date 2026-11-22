# 🎚️ Genre Generators

MIDI generators organised by musical genre. Each script creates a full multi-track MIDI arrangement in its genre's style — drums, bass, chords, and melody — all ready to import into a DAW or feed into Eurorack.

Scripts are grouped into subfolders by genre:

---

## 📁 Subfolders

### [`Disco_Eurodance/`](Disco_Eurodance/)
Classic disco, Eurodance, lo-fi, and shimmer-pop generators. Influenced by DFA Records, Earth Wind & Fire, Hot Chip, and 70s/80s dance music.

| File | Style |
|------|-------|
| `Disco_70s.py` / `_v2` | 70s four-on-the-floor disco — string stabs, bass octaves, open hi-hats |
| `Disco_DFA_Extended.py` / `_Long.py` / `_v2` | Extended DFA-style disco — longer builds, more dynamic variation |
| `Disco_Fever_DFA.py` / `_v2` | High-energy disco fever with syncopated bass and horn stab chords |
| `EuroDance.py` | Classic 90s Eurodance — 4/4 kick, anthem leads, pumping bass |
| `Lofi_Generator.py` | Lo-fi hip-hop influenced beat — slower, dusty, swung rhythm |
| `NewOrder_ConsoleStyle.py` | New Order influenced — driving bass, sparse chords, that *Blue Monday* feel |
| `PopFunk_80s.py` | 80s pop-funk — slap bass lines, synth horns, punchy snares |
| `Shimmer_Pop.py` | Bright shimmer chords, airy pads, and light percussion — dreamy pop feel |
| `TheField_OJays_Disco.py` | Combines The Field's hypnotic looping with O'Jays-style disco grooves |

---

### [`House/`](House/)
House music generators ranging from minimal micro-house to soulful deep house and indie electronica. Most scripts output at **128 BPM**.

| File | Style |
|------|-------|
| `House_BasicPattern.py` / `_v2` | Clean, solid house foundation — kick, snare, hi-hat, bass, chords |
| `House_90sChic.py` | Chic-influenced 90s house — choppy guitar-style chord stabs, funky bass |
| `House_90sTechno.py` / `_v2` | Harder 90s techno-house — driving kick, minimalist chords |
| `House_Bass_DFA.py` / `_v2` / `_v3` | DFA-style bass-heavy house — deep, rolling bass lines with sparse tops |
| `House_Boogie.py` / `_v2` | Boogie house — funky bass, 70s-influenced chord movement |
| `House_Diva_Soulful.py` | Soulful house — gospel chord progressions, uplifting feel |
| `House_Funky_HipHouse.py` | Hip-house crossover — hip-hop influenced drums with house bass and chords |
| `House_ImOnFire_Remix.py` / `_v2` | Inspired by the feel of *I'm On Fire* — moody, atmospheric house rework |
| `House_IndieElectronica.py` / `_Multi` | Indie electronica house — complex chord voicings, electronic textures |
| `House_IndieSoul.py` | Soul-influenced indie house — warm harmonics, emotive progressions |
| `House_Micro_Minimal.py` | Minimal micro-house — tiny percussive elements, lots of space |
| `House_Minimal.py` | Stripped-back minimal house |
| `House_MultiStyle.py` | Generates multiple house styles in one run |
| `House_NuDisco_Funky.py` | Nu-disco / funky house crossover |
| `House_Remix_Guide.py` | Template for building a house remix from chord blocks |
| `House_TimePattern.py` | Experiments with unusual time patterns within house rhythm |
| `House_Temptation_Remix_v2.py` / `_Template.py` | *Temptation* (New Order) inspired house remix template |
| `House_ShakeYourGroove.py` | *Shake Your Groove Thing* inspired house arrangement |

---

### [`Punk_NewWave/`](Punk_NewWave/)
Post-punk, new wave, indie rock, and punk generators — angular guitars, driving bass, minimal chord structures.

| File | Style |
|------|-------|
| `Punk_80s.py` | Fast 80s hardcore punk — straight 8th note bass, snare on 2 & 4, power chords |
| `Punk_Generator.py` | General-purpose punk MIDI generator with configurable tempo and key |
| `PopPunk.py` | Pop-punk — melodic guitar lines over punk rhythm |
| `PunkPop_90s.py` | 90s pop-punk — Offspring/Green Day territory |
| `PostPunk.py` | Post-punk — angular, minimal, dark |
| `NewWave.py` | Classic new wave — synth leads, minimal bass, sharp drums |
| `NewWave_80s.py` | 80s new wave — more synth-forward, danceable |
| `NewWave_CloseDown_Pattern.py` | New wave pattern inspired by *Close (to the Edit)* style rhythms |
| `DiscoPunk_EighthNote.py` | Disco-punk crossover with 8th-note driven energy |
| `DiscoPunk_Template.py` | Reusable disco-punk template |
| `IndieRock.py` | Indie rock — jangly chord patterns, moderate tempo |
| `ModernRock.py` / `_v2` | Contemporary rock feel with electronic elements |
| `LCDSoundSystem_PostPunk.py` | LCD Soundsystem-influenced post-punk — repetitive, hypnotic, driving |

---

### [`UK_Garage/`](UK_Garage/)
UK garage and future garage generators — syncopated rhythms, shuffled bass, 2-step patterns.

| File | Style |
|------|-------|
| `UKGarage.py` | Classic 2-step UK garage — skippy snare, chopped bassline |
| `UKGarage_DFA_v2.py` | UK garage meets DFA records aesthetic |
| `FutureGarage.py` | Future garage — slower, more atmospheric, influenced by Burial |
| `Radiohead_Crosseyed_DarkUKGarage.py` | Radiohead's *Knives Out* / *Crosseyed* atmosphere meets dark UK garage rhythm |

---

### [`Other_Genres/`](Other_Genres/)

| File | Style |
|------|-------|
| `JamBands_90s.py` | 90s jam band feel — extended chord movement, fluid bass |
| `JazzHipHop.py` | Jazz hip-hop — swing rhythm, jazz chord voicings, sampler-style beats |
| `JazzRap.py` | Jazz-rap crossover — chromatic bass lines, hip-hop drums |
| `NinetiesRap.py` | 90s boom-bap rap beat — classic SP-1200 style drums and bass |
| `Gypsy_MinorKey.py` | Gypsy-influenced minor key composition — diminished chords, flamenco-style rhythm |
| `SongMaker_Template.py` | Blank template for building your own genre generator |

---

## How to Run

```bash
python House_BasicPattern.py
```

Output is saved as a `.mid` file in the same directory. Adjust BPM, key, or length variables at the top of each script before running.
