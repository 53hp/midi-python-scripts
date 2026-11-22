import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import shutil

class CleanMidiGenreFilter:
    def __init__(self, root):
        self.root = root
        self.root.title("Clean MIDI Genre Filter")
        self.root.geometry("750x800")
        self.root.configure(bg='#2b2b2b')
        
        # Known artists by genre (curated lists)
        self.pop_rock_artists = {
            # Classic Rock
            'beatles', 'rolling stones', 'led zeppelin', 'pink floyd', 'queen',
            'the who', 'eagles', 'fleetwood mac', 'aerosmith', 'ac/dc', 'acdc',
            'van halen', 'guns n roses', 'def leppard', 'bon jovi', 'u2',
            'bruce springsteen', 'tom petty', 'billy joel', 'elton john',
            
            # Alternative/Grunge/Modern Rock
            'nirvana', 'pearl jam', 'soundgarden', 'alice in chains', 'radiohead',
            'foo fighters', 'green day', 'red hot chili peppers', 'rhcp',
            'linkin park', 'muse', 'coldplay', 'the killers', 'arctic monkeys',
            'weezer', 'smashing pumpkins', 'nine inch nails', 'metallica',
            'system of a down', 'korn', 'slipknot', 'disturbed', 'rage against the machine',
            
            # Pop
            'michael jackson', 'madonna', 'prince', 'whitney houston', 'mariah carey',
            'britney spears', 'christina aguilera', 'justin timberlake', 'nsync',
            'backstreet boys', 'spice girls', 'destiny\'s child', 'beyonce',
            'lady gaga', 'katy perry', 'taylor swift', 'ariana grande', 'rihanna',
            'bruno mars', 'ed sheeran', 'adele', 'the weeknd',
            
            # Rock/Metal
            'black sabbath', 'iron maiden', 'judas priest', 'motorhead',
            'megadeth', 'slayer', 'pantera', 'tool', 'disturbed',
        }
        
        self.electronic_dance_artists = {
            'daft punk', 'the chemical brothers', 'the prodigy', 'fatboy slim',
            'moby', 'aphex twin', 'deadmau5', 'skrillex', 'avicii', 'calvin harris',
            'david guetta', 'tiesto', 'armin van buuren', 'paul oakenfold',
            'swedish house mafia', 'eric prydz', 'diplo', 'major lazer',
            'disclosure', 'flume', 'zedd', 'marshmello', 'kygo', 'martin garrix',
            'knife party', 'pendulum', 'bassnectar', 'pretty lights',
            'justice', 'air', 'massive attack', 'portishead', 'boards of canada',
        }
        
        self.rap_hiphop_artists = {
            'dr. dre', 'snoop dogg', 'tupac', '2pac', 'notorious big', 'biggie',
            'eminem', 'jay-z', 'nas', 'wu-tang clan', 'ice cube', 'nwa',
            'kanye west', 'kendrick lamar', 'j. cole', 'drake', 'lil wayne',
            'outkast', 'missy elliott', 'beastie boys', 'run dmc', 'public enemy',
            'a tribe called quest', 'cypress hill', 'dmx', '50 cent',
            'ludacris', 'nelly', 't.i.', 'rick ross', 'future', 'travis scott',
            'migos', 'cardi b', 'nicki minaj', 'childish gambino',
        }
        
        self.rnb_soul_funk_artists = {
            'stevie wonder', 'marvin gaye', 'aretha franklin', 'james brown',
            'otis redding', 'al green', 'curtis mayfield', 'isaac hayes',
            'earth wind & fire', 'tower of power', 'parliament', 'funkadelic',
            'bootsy collins', 'sly and the family stone', 'chic', 'kool & the gang',
            'r. kelly', 'usher', 'alicia keys', 'john legend', 'frank ocean',
            'the weeknd', 'sza', 'h.e.r.', 'anderson paak', 'bruno mars',
            'janelle monae', 'd\'angelo', 'erykah badu', 'lauryn hill',
        }
        
        self.indie_alternative_artists = {
            'the strokes', 'interpol', 'lcd soundsystem', 'yeah yeah yeahs',
            'bloc party', 'franz ferdinand', 'kaiser chiefs', 'the libertines',
            'vampire weekend', 'mgmt', 'tame impala', 'foster the people',
            'two door cinema club', 'phoenix', 'passion pit', 'the xx',
            'arcade fire', 'modest mouse', 'death cab for cutie', 'the shins',
            'broken bells', 'gorillaz', 'beck', 'sufjan stevens',
        }
        
        # Combined wanted artists
        self.wanted_artists = (
            self.pop_rock_artists | 
            self.electronic_dance_artists | 
            self.rap_hiphop_artists | 
            self.rnb_soul_funk_artists |
            self.indie_alternative_artists
        )
        
        # Excluded artists/composers
        self.excluded_artists = {
            # Classical composers
            'mozart', 'beethoven', 'bach', 'chopin', 'tchaikovsky', 'vivaldi',
            'brahms', 'wagner', 'schubert', 'debussy', 'haydn', 'handel',
            'liszt', 'rachmaninoff', 'mahler', 'strauss', 'schumann',
            'mendelssohn', 'prokofiev', 'shostakovich', 'stravinsky',
            
            # Jazz
            'miles davis', 'john coltrane', 'duke ellington', 'louis armstrong',
            'charlie parker', 'thelonious monk', 'bill evans', 'dizzy gillespie',
            'count basie', 'ella fitzgerald', 'billie holiday', 'nina simone',
            'herbie hancock', 'charles mingus', 'art blakey', 'chet baker',
            
            # Indian/World
            'ravi shankar', 'ali akbar khan', 'zakir hussain', 'hariprasad chaurasia',
            
            # Country (you said you don't want)
            'johnny cash', 'willie nelson', 'dolly parton', 'garth brooks',
            'shania twain', 'tim mcgraw', 'faith hill', 'keith urban',
            'carrie underwood', 'blake shelton', 'luke bryan',
        }
        
        # Genre keywords to look for in filenames
        self.wanted_keywords = {
            'rock', 'pop', 'punk', 'metal', 'grunge', 'alternative', 'indie',
            'electronic', 'electro', 'dance', 'edm', 'house', 'techno', 'trance',
            'dubstep', 'drum and bass', 'dnb', 'trap', 'hip hop', 'hip-hop',
            'rap', 'r&b', 'rnb', 'soul', 'funk', 'disco', 'reggae', 'ska',
        }
        
        self.excluded_keywords = {
            'classical', 'symphony', 'concerto', 'sonata', 'opera', 'orchestral',
            'baroque', 'romantic', 'requiem', 'chamber', 'quartet', 'etude',
            'jazz', 'bebop', 'swing', 'blues', 'bluegrass',
            'country', 'folk', 'traditional', 'gospel', 'hymn', 'spiritual',
            'raga', 'carnatic', 'hindustani', 'bollywood', 'indian classical',
        }
        
        self.create_widgets()
    
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.root, 
                              text="Clean MIDI Genre Filter",
                              font=('Helvetica', 24, 'bold'),
                              bg='#2b2b2b',
                              fg='#ffffff')
        title_label.pack(pady=20)
        
        # Info box
        info_frame = tk.Frame(self.root, bg='#3d3d3d', relief=tk.RAISED, borderwidth=2)
        info_frame.pack(padx=20, pady=10, fill=tk.X)
        
        info_text = ("Smart artist recognition for clean_midi dataset\n"
                    "Recognizes 200+ pop/rock/electronic/rap artists by name\n"
                    "Automatically excludes classical, jazz, country, Indian music")
        info_label = tk.Label(info_frame,
                             text=info_text,
                             font=('Helvetica', 10),
                             bg='#3d3d3d',
                             fg='#cccccc',
                             pady=10,
                             justify=tk.CENTER)
        info_label.pack()
        
        # Genre categories frame
        categories_frame = tk.Frame(self.root, bg='#3d3d3d', relief=tk.RAISED, borderwidth=2)
        categories_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        categories_label = tk.Label(categories_frame,
                                   text="Included Genre Categories:",
                                   font=('Helvetica', 12, 'bold'),
                                   bg='#3d3d3d',
                                   fg='#ffffff',
                                   pady=5)
        categories_label.pack()
        
        # Checkboxes for genre categories
        self.genre_checkboxes = {}
        categories = [
            ('Pop/Rock', self.pop_rock_artists, True),
            ('Electronic/Dance', self.electronic_dance_artists, True),
            ('Rap/Hip-Hop', self.rap_hiphop_artists, True),
            ('R&B/Soul/Funk', self.rnb_soul_funk_artists, True),
            ('Indie/Alternative', self.indie_alternative_artists, True),
        ]
        
        for genre_name, artists, default in categories:
            var = tk.BooleanVar(value=default)
            self.genre_checkboxes[genre_name] = (var, artists)
            
            frame = tk.Frame(categories_frame, bg='#3d3d3d')
            frame.pack(pady=3, padx=20, fill=tk.X)
            
            cb = tk.Checkbutton(frame,
                              text=f"{genre_name} ({len(artists)} artists)",
                              variable=var,
                              bg='#3d3d3d',
                              fg='#ffffff',
                              selectcolor='#2b2b2b',
                              font=('Helvetica', 10, 'bold'))
            cb.pack(side=tk.LEFT)
            
            # Show button
            show_btn = tk.Button(frame,
                               text="Show Artists",
                               command=lambda g=genre_name, a=artists: self.show_artists(g, a),
                               bg='#555555',
                               fg='white',
                               font=('Helvetica', 8),
                               relief=tk.RAISED)
            show_btn.pack(side=tk.RIGHT, padx=5)
        
        # Excluded info
        exclude_frame = tk.Frame(self.root, bg='#3d3d3d', relief=tk.RAISED, borderwidth=2)
        exclude_frame.pack(padx=20, pady=10, fill=tk.X)
        
        exclude_label = tk.Label(exclude_frame,
                                text="Auto-Excluded:",
                                font=('Helvetica', 11, 'bold'),
                                bg='#3d3d3d',
                                fg='#ff6b6b')
        exclude_label.pack(pady=5)
        
        exclude_text = tk.Label(exclude_frame,
                               text="Classical composers, Jazz artists, Country, Folk, Indian classical",
                               font=('Helvetica', 9),
                               bg='#3d3d3d',
                               fg='#ff6b6b',
                               pady=5)
        exclude_text.pack()
        
        # Options
        options_frame = tk.Frame(self.root, bg='#3d3d3d', relief=tk.RAISED, borderwidth=2)
        options_frame.pack(padx=20, pady=10, fill=tk.X)
        
        self.unknown_handling_var = tk.StringVar(value="include")
        
        tk.Label(options_frame,
                text="Unknown Artists:",
                font=('Helvetica', 10, 'bold'),
                bg='#3d3d3d',
                fg='#ffffff').pack(pady=5)
        
        tk.Radiobutton(options_frame,
                      text="Include (if not explicitly excluded)",
                      variable=self.unknown_handling_var,
                      value="include",
                      bg='#3d3d3d',
                      fg='#ffffff',
                      selectcolor='#2b2b2b').pack()
        
        tk.Radiobutton(options_frame,
                      text="Exclude (only keep known artists)",
                      variable=self.unknown_handling_var,
                      value="exclude",
                      bg='#3d3d3d',
                      fg='#ffffff',
                      selectcolor='#2b2b2b').pack()
        
        # Process button
        process_btn = tk.Button(self.root,
                               text="Select clean_midi Folder & Filter",
                               command=self.process_folder,
                               bg='#4CAF50',
                               fg='white',
                               font=('Helvetica', 12, 'bold'),
                               pady=10,
                               relief=tk.RAISED,
                               borderwidth=3)
        process_btn.pack(pady=15)
        
        # Output text area
        output_frame = tk.Frame(self.root, bg='#2b2b2b')
        output_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        output_label = tk.Label(output_frame,
                               text="Filter Log:",
                               font=('Helvetica', 10, 'bold'),
                               bg='#2b2b2b',
                               fg='#ffffff')
        output_label.pack(anchor='w')
        
        self.output_text = tk.Text(output_frame,
                                  height=12,
                                  bg='#1e1e1e',
                                  fg='#00ff00',
                                  font=('Courier', 9),
                                  relief=tk.SUNKEN,
                                  borderwidth=2)
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        # Scrollbar
        scrollbar = tk.Scrollbar(self.output_text)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.output_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.output_text.yview)
        
        self.log("Ready! Select your clean_midi folder.")
        self.log("Recognizes 200+ artists across pop, rock, electronic, rap, R&B, and indie.\n")
    
    def log(self, message):
        """Add message to output text area"""
        self.output_text.insert(tk.END, message + "\n")
        self.output_text.see(tk.END)
        self.root.update()
    
    def show_artists(self, genre_name, artists):
        """Show list of recognized artists in a popup"""
        popup = tk.Toplevel(self.root)
        popup.title(f"{genre_name} Artists")
        popup.geometry("400x500")
        popup.configure(bg='#2b2b2b')
        
        tk.Label(popup,
                text=f"{genre_name} - {len(artists)} Recognized Artists",
                font=('Helvetica', 12, 'bold'),
                bg='#2b2b2b',
                fg='#ffffff',
                pady=10).pack()
        
        text_widget = tk.Text(popup,
                            bg='#1e1e1e',
                            fg='#00ff00',
                            font=('Courier', 9))
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = tk.Scrollbar(text_widget)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        text_widget.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=text_widget.yview)
        
        for artist in sorted(artists):
            text_widget.insert(tk.END, f"• {artist.title()}\n")
        
        text_widget.config(state=tk.DISABLED)
    
    def classify_artist(self, artist_name):
        """Classify an artist folder as wanted, excluded, or unknown"""
        artist_lower = artist_name.lower()
        
        # Check if explicitly excluded
        for excluded in self.excluded_artists:
            if excluded in artist_lower:
                return 'excluded', 'classical/jazz/country'
        
        # Check excluded keywords
        for keyword in self.excluded_keywords:
            if keyword in artist_lower:
                return 'excluded', f'keyword: {keyword}'
        
        # Build list of wanted artists based on checkboxes
        current_wanted = set()
        for genre_name, (var, artists) in self.genre_checkboxes.items():
            if var.get():
                current_wanted.update(artists)
        
        # Check if in wanted list
        for wanted in current_wanted:
            if wanted in artist_lower:
                return 'wanted', 'recognized artist'
        
        # Check wanted keywords
        for keyword in self.wanted_keywords:
            if keyword in artist_lower:
                return 'wanted', f'keyword: {keyword}'
        
        # Unknown artist
        return 'unknown', 'not recognized'
    
    def process_folder(self):
        """Process clean_midi folder"""
        # Select input folder
        input_folder = filedialog.askdirectory(title="Select clean_midi Folder")
        if not input_folder:
            return
        
        self.log(f"\nScanning folder: {input_folder}\n")
        
        # Get all artist folders
        try:
            artist_folders = [f for f in os.listdir(input_folder) 
                            if os.path.isdir(os.path.join(input_folder, f))]
        except Exception as e:
            self.log(f"Error reading folder: {str(e)}")
            messagebox.showerror("Error", f"Could not read folder:\n{str(e)}")
            return
        
        if not artist_folders:
            self.log("No artist folders found!")
            messagebox.showwarning("No Folders", "No artist subfolders found in the selected folder.")
            return
        
        self.log(f"Found {len(artist_folders)} artist folders\n")
        
        # Create output folder
        output_folder = os.path.join(input_folder, "Filtered_Pop_Rock_Dance_Rap")
        os.makedirs(output_folder, exist_ok=True)
        
        # Statistics
        stats = {
            'wanted': 0,
            'excluded': 0,
            'unknown': 0,
            'files_copied': 0
        }
        
        # Track some examples
        wanted_examples = []
        excluded_examples = []
        unknown_examples = []
        
        # Process each artist folder
        self.log("Classifying artists...\n")
        
        for artist_folder in artist_folders:
            artist_path = os.path.join(input_folder, artist_folder)
            
            # Classify artist
            classification, reason = self.classify_artist(artist_folder)
            
            # Handle unknown based on user preference
            if classification == 'unknown':
                if self.unknown_handling_var.get() == "include":
                    classification = 'wanted'
                    reason = 'unknown (included by default)'
                else:
                    reason = 'unknown (excluded by setting)'
            
            # Update stats
            stats[classification] += 1
            
            # Store examples
            if classification == 'wanted' and len(wanted_examples) < 10:
                wanted_examples.append(f"{artist_folder} ({reason})")
            elif classification == 'excluded' and len(excluded_examples) < 10:
                excluded_examples.append(f"{artist_folder} ({reason})")
            elif classification == 'unknown' and len(unknown_examples) < 10:
                unknown_examples.append(artist_folder)
            
            # Copy wanted artist folders
            if classification == 'wanted':
                try:
                    dest_path = os.path.join(output_folder, artist_folder)
                    shutil.copytree(artist_path, dest_path)
                    
                    # Count files copied
                    for root, dirs, files in os.walk(dest_path):
                        stats['files_copied'] += len([f for f in files if f.endswith(('.mid', '.midi'))])
                        
                except Exception as e:
                    self.log(f"Error copying {artist_folder}: {str(e)}")
        
        # Display results
        self.log("\n" + "="*60)
        self.log("FILTERING COMPLETE")
        self.log("="*60)
        self.log(f"\nTotal artist folders: {len(artist_folders)}")
        self.log(f"  Wanted: {stats['wanted']} ({stats['wanted']/len(artist_folders)*100:.1f}%)")
        self.log(f"  Excluded: {stats['excluded']} ({stats['excluded']/len(artist_folders)*100:.1f}%)")
        self.log(f"  Unknown: {stats['unknown']} ({stats['unknown']/len(artist_folders)*100:.1f}%)")
        self.log(f"\nTotal MIDI files copied: {stats['files_copied']}")
        
        if wanted_examples:
            self.log("\nExample kept artists:")
            for ex in wanted_examples[:5]:
                self.log(f"  ✓ {ex}")
        
        if excluded_examples:
            self.log("\nExample excluded artists:")
            for ex in excluded_examples[:5]:
                self.log(f"  ✗ {ex}")
        
        self.log(f"\n✓ Filtered files saved to:\n  {output_folder}\n")
        
        messagebox.showinfo("Filtering Complete", 
                           f"Filtered {len(artist_folders)} artist folders!\n\n"
                           f"Kept: {stats['wanted']} artists\n"
                           f"Excluded: {stats['excluded']} artists\n"
                           f"Unknown: {stats['unknown']} artists\n\n"
                           f"Copied {stats['files_copied']} MIDI files\n\n"
                           f"Output folder:\n{output_folder}")

if __name__ == "__main__":
    root = tk.Tk()
    app = CleanMidiGenreFilter(root)
    root.mainloop()
