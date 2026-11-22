"""
peek_chordonomicon.py
---------------------
Quick diagnostic — shows the first 100 rows of the Chordonomicon CSV
so we can see what the ID columns actually contain.
"""

import pandas as pd

CSV_PATH = "/Users/danoconnor/Desktop/MIDI Library/Python/chordonomicon_v2.csv"

df = pd.read_csv(CSV_PATH, low_memory=False, nrows=100)

print("=== COLUMNS ===")
print(list(df.columns))
print()

print("=== FIRST 100 ROWS — ID-RELATED COLUMNS ===")
for idx, row in df.iterrows():
    print(f"--- Row {idx} ---")
    print(f"  id               : {row.get('id', 'N/A')}")
    print(f"  artist_id        : {row.get('artist_id', 'N/A')}")
    print(f"  spotify_song_id  : {row.get('spotify_song_id', 'N/A')}")
    print(f"  spotify_artist_id: {row.get('spotify_artist_id', 'N/A')}")
    print(f"  chords (preview) : {str(row.get('chords', ''))[:80]}")
    print()
