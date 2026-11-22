import folium
from folium import plugins
import pandas as pd

# Create a DataFrame with the mining locations and their coordinates
mining_data = {
    'Location': [
        'Elko, NV', 'Lead, SD',  # Gold
        'Wallace, ID', 'Tonopah, NV',  # Silver
        'Morenci, AZ', 'Bingham Canyon, UT',  # Copper
        'Hibbing, MN', 'Marquette, MI',  # Iron
        'Salt Lake City, UT', 'Syracuse, NY',  # Salt
        'Lakeland, FL', 'Soda Springs, ID',  # Phosphate
        'Bedford, IN', 'Springfield, MO',  # Limestone
        'Gillette, WY', 'Charleston, WV'  # Coal
    ],
    'Mineral': [
        'Gold', 'Gold',
        'Silver', 'Silver',
        'Copper', 'Copper',
        'Iron', 'Iron',
        'Salt', 'Salt',
        'Phosphate', 'Phosphate',
        'Limestone', 'Limestone',
        'Coal', 'Coal'
    ],
    'Latitude': [
        40.8324, 44.3522,  # Gold
        47.4743, 38.0692,  # Silver
        33.0497, 40.5622,  # Copper
        47.4272, 46.5436,  # Iron
        40.7608, 43.0481,  # Salt
        28.0395, 42.6544,  # Phosphate
        38.8611, 37.2090,  # Limestone
        44.2910, 38.3498   # Coal
    ],
    'Longitude': [
        -115.7631, -103.7656,  # Gold
        -115.9291, -117.2308,  # Silver
        -109.3561, -112.0830,  # Copper
        -92.9377, -87.3954,    # Iron
        -111.8910, -76.1474,   # Salt
        -81.9498, -111.6047,   # Phosphate
        -86.4872, -93.2923,    # Limestone
        -105.5022, -81.6326    # Coal
    ]
}

df = pd.DataFrame(mining_data)

# Create a color dictionary for different minerals
color_dict = {
    'Gold': 'gold',
    'Silver': 'lightgray',
    'Copper': 'orange',
    'Iron': 'darkred',
    'Salt': 'white',
    'Phosphate': 'green',
    'Limestone': 'beige',
    'Coal': 'black'
}

# Create base map centered on US
m = folium.Map(location=[39.8283, -98.5795], zoom_start=4)

# Add markers for each mining location
for idx, row in df.iterrows():
    # Create custom HTML popup
    popup_html = f"""
    <strong>{row['Mineral']}</strong><br>
    Location: {row['Location']}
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
m.save('us_mining_map.html')