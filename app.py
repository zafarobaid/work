import os
from flask import Flask, request, render_template
import requests
import pgeocode

app = Flask(__name__)

def get_weather_icon(code):
    if code == 0: return '☀️', 'Clear sky'
    elif code in [1, 2, 3]: return '⛅', 'Partly cloudy'
    elif code in [45, 48]: return '🌫️', 'Fog'
    elif code in [51, 53, 55, 56, 57]: return '🌧️', 'Drizzle'
    elif code in [61, 63, 65, 66, 67]: return '🌧️', 'Rain'
    elif code in [71, 73, 75, 77]: return '❄️', 'Snow'
    elif code in [80, 81, 82]: return '🌦️', 'Rain showers'
    elif code in [85, 86]: return '🌨️', 'Snow showers'
    elif code in [95, 96, 99]: return '⛈️', 'Thunderstorm'
    else: return '🌡️', 'Unknown'

@app.route('/', methods=['GET', 'POST'])
def index():
    weather = None
    error = None
    if request.method == 'POST':
        zip_code = request.form.get('zipcode')
        if zip_code:
            try:
                # Get latitude and longitude for the US zip code
                nomi = pgeocode.Nominatim('us')
                location = nomi.query_postal_code(zip_code)
                
                if str(location.latitude) != 'nan':
                    lat = location.latitude
                    lon = location.longitude
                    
                    # Fetch weather from open-meteo (no API key required)
                    weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&temperature_unit=fahrenheit"
                    response = requests.get(weather_url)
                    data = response.json()
                    
                    if 'current_weather' in data:
                        current = data['current_weather']
                        icon, condition = get_weather_icon(current.get('weathercode', -1))
                        weather = {
                            'temp': current['temperature'],
                            'windspeed': current['windspeed'],
                            'city': location.place_name,
                            'state': location.state_code,
                            'icon': icon,
                            'condition': condition
                        }
                    else:
                        error = "Could not fetch weather data from the weather service."
                else:
                    error = "Invalid US ZIP Code."
            except Exception as e:
                error = f"An error occurred: {str(e)}"
    
    return render_template('index.html', weather=weather, error=error)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
