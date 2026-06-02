"""
SIMPLIFIED 3-MILE RADIUS DEMOGRAPHICS
Single function - easy to copy/paste into Make.com Python modules or other scripts.

Usage:
    result = get_radius_demographics(28.5383, -81.5317, 3)
    print(result['summary']['total_population'])
    print(result['summary']['weighted_median_household_income'])
"""

import requests
import math
import json
import os

# The Census data API now requires a free API key. Sign up at
# https://api.census.gov/data/key_signup.html and set CENSUS_API_KEY.
CENSUS_API_KEY = os.environ.get("CENSUS_API_KEY", "").strip()

def get_radius_demographics(lat, lon, radius_miles=3):
    """
    Get population and median household income within a radius.
    
    Args:
        lat: Latitude (float)
        lon: Longitude (float)
        radius_miles: Radius in miles (default: 3)
    
    Returns:
        dict: {
            'success': True/False,
            'summary': {
                'total_population': int,
                'weighted_median_household_income': int,
                'number_of_tracts': int
            },
            'tracts': [list of tract details]
        }
    """
    
    # Constants
    CENSUS_API = "https://api.census.gov/data/2022/acs/acs5"
    GEOCODE_API = "https://geocoding.geo.census.gov/geocoder/geographies/coordinates"
    EARTH_RADIUS = 3959  # miles
    
    def distance(lat1, lon1, lat2, lon2):
        """Calculate distance in miles between two points."""
        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        return EARTH_RADIUS * 2 * math.asin(math.sqrt(a))
    
    def get_tract(lat, lon):
        """Get census tract for a coordinate."""
        try:
            r = requests.get(GEOCODE_API, params={
                'x': lon, 'y': lat,
                'benchmark': 'Public_AR_Current',
                'vintage': 'Current_Current',
                'format': 'json'
            }, timeout=10)
            data = r.json()
            t = data['result']['geographies']['Census Tracts'][0]
            return {
                'state': t['STATE'],
                'county': t['COUNTY'],
                'tract': t['TRACT'],
                'geoid': f"{t['STATE']}{t['COUNTY']}{t['TRACT']}"
            }
        except:
            return None
    
    def get_demographics(state, county, tract):
        """Get population and income for a tract."""
        try:
            census_params = {
                'get': 'B01003_001E,B19013_001E',
                'for': f'tract:{tract}',
                'in': f'state:{state} county:{county}'
            }
            if CENSUS_API_KEY:
                census_params['key'] = CENSUS_API_KEY
            r = requests.get(CENSUS_API, params=census_params, timeout=10)
            values = r.json()[1]
            pop = int(values[0]) if values[0] not in ['-666666666', None] else 0
            inc = int(values[1]) if values[1] not in ['-666666666', None] else None
            return {'population': pop, 'income': inc}
        except:
            return None
    
    # Find tracts in radius
    tracts = {}
    
    # Sample points in a grid
    angles = [0, 45, 90, 135, 180, 225, 270, 315]
    distances = [0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    
    for dist in distances:
        for angle in angles:
            angle_rad = math.radians(angle)
            new_lat = lat + (dist / 69.0) * math.cos(angle_rad)
            new_lon = lon + (dist / (69.0 * math.cos(math.radians(lat)))) * math.sin(angle_rad)
            
            if distance(lat, lon, new_lat, new_lon) <= radius_miles:
                tract = get_tract(new_lat, new_lon)
                if tract and tract['geoid'] not in tracts:
                    demo = get_demographics(tract['state'], tract['county'], tract['tract'])
                    if demo:
                        weight = 1.0 - (distance(lat, lon, new_lat, new_lon) / radius_miles)
                        tracts[tract['geoid']] = {**tract, **demo, 'weight': weight}
    
    if not tracts:
        return {'success': False, 'error': 'No tracts found'}
    
    # Calculate weighted averages
    tract_list = list(tracts.values())
    total_pop = sum(t['population'] for t in tract_list)
    
    income_tracts = [t for t in tract_list if t['income'] is not None]
    if income_tracts:
        weighted_income = int(sum(t['income'] * t['weight'] for t in income_tracts) / 
                              sum(t['weight'] for t in income_tracts))
    else:
        weighted_income = None
    
    return {
        'success': True,
        'query': {'lat': lat, 'lon': lon, 'radius_miles': radius_miles},
        'summary': {
            'total_population': total_pop,
            'weighted_median_household_income': weighted_income,
            'number_of_tracts': len(tract_list)
        },
        'tracts': tract_list
    }


# EXAMPLE USAGE
if __name__ == "__main__":
    # Test it
    result = get_radius_demographics(28.5383, -81.5317, 3)
    
    if result['success']:
        print(f"Population: {result['summary']['total_population']:,}")
        print(f"Median HHI: ${result['summary']['weighted_median_household_income']:,}")
        print(f"Tracts: {result['summary']['number_of_tracts']}")
    else:
        print(f"Error: {result['error']}")
