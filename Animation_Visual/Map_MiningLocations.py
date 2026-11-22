import folium
from folium import plugins
import pandas as pd

# Create a DataFrame with corrected primary mining locations
mining_data = {
    'Location': [
        'Elko (Carlin), NV', 'Lead, SD', 'Round Mountain, NV',     # Gold
        'Wallace, ID', 'Tonopah, NV', 'Lovelock, NV',              # Silver
        'Morenci, AZ', 'Salt Lake City, UT', 'Ray, AZ',            # Copper
        'Hibbing, MN', 'Marquette, MI', 'Birmingham, AL',          # Iron
        'Syracuse, NY', 'Detroit, MI', 'Hutchinson, KS',           # Salt
        'Lakeland, FL', 'Soda Springs, ID', 'Aurora, NC',          # Phosphate
        'Bedford, IN', 'Springfield, MO', 'Lithonia, GA',          # Limestone
        'Gillette, WY', 'Charleston, WV', 'Price, UT',             # Coal
        'Elberton, GA', 'Barre, VT', 'Mount Airy, NC',            # Granite
        'Green River, WY', 'Searles Valley, CA', 'Trona, CA',      # Trona
        'Silver Peak, NV', 'Clayton Valley, NV', 'Boron, CA'       # Lithium/Minerals
    ],
    'Mineral': [
        'Gold', 'Gold', 'Gold',
        'Silver', 'Silver', 'Silver',
        'Copper', 'Copper', 'Copper',
        'Iron', 'Iron', 'Iron',
        'Salt', 'Salt', 'Salt',
        'Phosphate', 'Phosphate', 'Phosphate',
        'Limestone', 'Limestone', 'Limestone',
        'Coal', 'Coal', 'Coal',
        'Granite', 'Granite', 'Granite',
        'Trona', 'Trona', 'Trona',
        'Lithium', 'Lithium', 'Lithium'
    ],
    'Latitude': [
        40.8324, 44.3522, 38.7024,    # Gold
        47.4743, 38.0692, 40.1790,    # Silver
        33.0497, 40.7608, 33.2865,    # Copper
        47.4272, 46.5436, 33.5186,    # Iron
        43.0481, 42.3314, 38.0608,    # Salt
        28.0395, 42.6544, 35.2271,    # Phosphate
        38.8611, 37.2090, 33.7490,    # Limestone
        44.2910, 38.3498, 39.6000,    # Coal
        34.1154, 44.1970, 36.4993,    # Granite
        41.5917, 35.7633, 35.7633,    # Trona
        37.8266, 37.8266, 35.0486     # Lithium
    ],
    'Longitude': [
        -115.7631, -103.7656, -117.0674,  # Gold
        -115.9291, -117.2308, -118.4742,  # Silver
        -109.3561, -111.8910, -111.3465,  # Copper
        -92.9377, -87.3954, -86.8104,     # Iron
        -76.1474, -83.0458, -97.8855,     # Salt
        -81.9498, -111.6047, -76.7851,    # Phosphate
        -86.4872, -93.2923, -84.1147,     # Limestone
        -105.5022, -81.6326, -110.8000,   # Coal
        -82.8687, -72.5020, -80.6237,     # Granite
        -109.4884, -117.3703, -117.3703,  # Trona
        -117.6342, -117.6342, -117.6912   # Lithium
    ]
}

df = pd.DataFrame(mining_data)

# Updated color dictionary for different minerals
color_dict = {
    'Gold': 'gold',
    'Silver': 'lightgray',
    'Copper': 'orange',
    'Iron': 'darkred',
    'Salt': 'white',
    'Phosphate': 'green',
    'Limestone': 'beige',
    'Coal': 'black',
    'Granite': 'pink',
    'Trona': 'purple',
    'Lithium': 'cyan'
}

# Create base map centered on US
m = folium.Map(location=[39.8283, -98.5795], zoom_start=4)

# Add markers for each mining location
for idx, row in df.iterrows():
    # Create custom HTML popup with more detailed information
    popup_html = f"""
    <strong>{row['Mineral']}</strong><br>
    Location: {row['Location']}<br>
    """
    
    # Add marker with custom icon
    folium.CircleMarker(
        location=[row['Latitude'], row['Longitude']],
        radius=8,
        popup=popup_html,
        color='black',
        fill=True,
        fill_color=color_dict[row['Mineral']],
        fill_opacity=0.7
    ).add_to(m)

# Add a legend
legend_html = '''
<div style="position: fixed; 
            bottom: 50px; right: 50px; 
            border:2px solid grey; z-index:9999; 
            background-color:white;
            padding:10px;
            font-size:14px;
            ">
<p><strong>Primary Mining Products</strong></p>
'''

for mineral, color in color_dict.items():
    legend_html += f'''
    <div>
        <span style="background-color: {color};
                     width: 15px;
                     height: 15px;
                     display: inline-block;
                     margin-right: 5px;
                     border: 1px solid black;">
        </span>
        {mineral}
    </div>
    '''
legend_html += '</div>'

m.get_root().html.add_child(folium.Element(legend_html))

# Save the map
m.save('primary_mining_locations.html')