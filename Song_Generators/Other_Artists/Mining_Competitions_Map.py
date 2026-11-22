import folium
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import time

def get_coordinates(location):
    """Get coordinates for a location using geocoding."""
    geolocator = Nominatim(user_agent="mine_rescue_map")
    try:
        # Add ", USA" to ensure we get US locations
        location_data = geolocator.geocode(f"{location}, USA")
        if location_data:
            return (location_data.latitude, location_data.longitude)
        return None
    except GeocoderTimedOut:
        return None

# Define competition locations with dates
competitions = [
    ("Sevierville, Tennessee", "Mar 3-6", "Southern Regional Mine Rescue"),
    ("Winnemucca, Nevada", "Mar 10-13", "Nevada Underground Contest"),
    ("Farmington, Missouri", "Apr 15", "Missouri Regional Skills"),
    ("New Iberia, Louisiana", "Apr 28-May 1", "Southern Regional"),
    ("Sumiton, Alabama", "May 13-15", "Alabama Underground"),
    ("Madisonville, Kentucky", "May 21-22", "Western Kentucky Safety Days"),
    ("Cadiz, Ohio", "Jun 3-5", "Ohio Valley"),
    ("Fort Branch, Indiana", "Jun 4-5", "Indiana MRAI"),
    ("Tuscaloosa, Alabama", "Jun 9-13", "Surface First Responder"),
    ("Abingdon, Virginia", "Jun 10-12", "Overmountain Mine Rescue"),
    ("Ruidoso, New Mexico", "Jun 16-19", "Southwestern Regional"),
    ("Winnemucca, Nevada", "Jul 9-11", "Nevada Safety Olympiad"),
    ("Cumberland, Kentucky", "Jul 15-17", "Harlan County Safety Days"),
    ("Hutchinson, Kansas", "Jul 21-24", "Kansas Regional"),
    ("Loveland, Colorado", "Jul 28-31", "Colorado Regional"),
    ("Lexington, Kentucky", "Aug 11-14", "KMI Mine Rescue"),
    ("Rolla, Missouri", "Sep 15-18", "Missouri Regional"),
    ("Birmingham, Alabama", "Oct 28-31", "Southeast Safety & Health Conference")
]

# Create a map centered on the US
m = folium.Map(location=[39.8283, -98.5795], zoom_start=4)

# Add competition locations to the map
for location, date, name in competitions:
    coords = get_coordinates(location)
    if coords:
        # Create popup content with competition info
        popup_content = f"<b>{name}</b><br>{date}<br>{location}"
        
        # Add marker to map
        folium.Marker(
            coords,
            popup=popup_content,
            icon=folium.Icon(color='red', icon='info-sign')
        ).add_to(m)
    
    # Add delay to avoid overwhelming the geocoding service
    time.sleep(1)

# Save the map
m.save("2025_mine_rescue_competitions.html")

print("Map has been generated and saved as '2025_mine_rescue_competitions.html'")