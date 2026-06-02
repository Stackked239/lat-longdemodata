"""
FAST 3-Mile Radius Demographics Calculator
Optimized version with parallel API requests for 3-5x speed improvement.

Author: Austin / Stackked Tech
Date: 2025-10-31
"""

import requests
import math
import os
from typing import Dict, List, Tuple
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

# =============================================================================
# CONFIGURATION
# =============================================================================

# The Census data API now requires a free API key. Sign up here:
#   https://api.census.gov/data/key_signup.html
# Then set it as the CENSUS_API_KEY environment variable (e.g. in the Render
# dashboard under Environment). The geocoding API below does not need a key.
CENSUS_API_KEY = os.environ.get("CENSUS_API_KEY", "").strip()
CENSUS_API_BASE = "https://api.census.gov/data/2022/acs/acs5"
GEOCODING_API = "https://geocoding.geo.census.gov/geocoder/geographies/coordinates"

# Radius in miles
DEFAULT_RADIUS_MILES = 3

# Earth's radius in miles
EARTH_RADIUS_MILES = 3959

# Max parallel requests (be nice to Census API)
MAX_WORKERS = 10


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    Returns distance in miles.
    """
    # Convert to radians
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return EARTH_RADIUS_MILES * c


def get_census_tract_info(lat: float, lon: float) -> Dict:
    """Get census tract information for a coordinate."""
    params = {
        'x': lon,
        'y': lat,
        'benchmark': 'Public_AR_Current',
        'vintage': 'Current_Current',
        'format': 'json'
    }
    
    response = requests.get(GEOCODING_API, params=params, timeout=5)
    data = response.json()
    
    if not data.get('result', {}).get('geographies', {}).get('Census Tracts'):
        raise ValueError(f"Could not find census tract for coordinates {lat}, {lon}")
    
    tract_info = data['result']['geographies']['Census Tracts'][0]
    return {
        'state': tract_info['STATE'],
        'county': tract_info['COUNTY'],
        'tract': tract_info['TRACT'],
        'geoid': f"{tract_info['STATE']}{tract_info['COUNTY']}{tract_info['TRACT']}"
    }


def get_nearby_tracts(lat: float, lon: float, radius_miles: float = 3) -> List[Dict]:
    """
    Get census tracts within radius of a point using parallel requests.
    """
    tracts = {}
    
    # Get center tract first
    try:
        center_tract = get_census_tract_info(lat, lon)
        tracts[center_tract['geoid']] = {
            **center_tract,
            'distance': 0,
            'weight': 1.0
        }
    except Exception as e:
        print(f"Warning: Could not get center tract: {e}")
    
    # Sample points in a circle around the center
    angles = [0, 45, 90, 135, 180, 225, 270, 315]
    distances = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]
    
    # Create list of points to query
    points_to_query = []
    for distance in distances:
        for angle in angles:
            angle_rad = math.radians(angle)
            lat_offset = (distance / 69.0) * math.cos(angle_rad)
            lon_offset = (distance / (69.0 * math.cos(math.radians(lat)))) * math.sin(angle_rad)
            
            new_lat = lat + lat_offset
            new_lon = lon + lon_offset
            
            actual_distance = haversine_distance(lat, lon, new_lat, new_lon)
            if actual_distance <= radius_miles:
                points_to_query.append((new_lat, new_lon, actual_distance))
    
    # Query points in parallel
    def query_point(point_data):
        new_lat, new_lon, actual_distance = point_data
        try:
            tract_info = get_census_tract_info(new_lat, new_lon)
            weight = 1.0 - (actual_distance / radius_miles)
            return {
                **tract_info,
                'distance': actual_distance,
                'weight': weight
            }
        except Exception:
            return None
    
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(query_point, point): point for point in points_to_query}
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                geoid = result['geoid']
                if geoid not in tracts:
                    tracts[geoid] = result
    
    return list(tracts.values())


def get_tract_demographics(state: str, county: str, tract: str) -> Dict:
    """
    Query Census API for demographic data for a specific tract.
    Returns population and median household income.
    """
    variables = "B01003_001E,B19013_001E"
    
    params = {
        'get': variables,
        'for': f'tract:{tract}',
        'in': f'state:{state} county:{county}'
    }
    if CENSUS_API_KEY:
        params['key'] = CENSUS_API_KEY

    try:
        response = requests.get(CENSUS_API_BASE, params=params, timeout=5)
        response.raise_for_status()

        # Without a valid key the Census data API responds 200 but redirects to
        # an HTML "Missing Key" / "Invalid Key" page instead of JSON. Detect that
        # explicitly so the cause is obvious instead of a silent empty result.
        if 'json' not in response.headers.get('Content-Type', '').lower():
            raise RuntimeError(
                "Census data API did not return JSON. The CENSUS_API_KEY "
                "environment variable is missing or invalid. Get a free key at "
                "https://api.census.gov/data/key_signup.html"
            )

        data = response.json()

        if len(data) < 2:
            return None
        
        values = data[1]
        population = int(values[0]) if values[0] not in ['-666666666', None] else 0
        median_income = int(values[1]) if values[1] not in ['-666666666', None] else None
        
        return {
            'population': population,
            'median_household_income': median_income,
            'state': state,
            'county': county,
            'tract': tract
        }
    except Exception as e:
        print(f"Warning: Could not get demographics for tract {tract}: {e}")
        return None


def get_demographics_parallel(tracts: List[Dict]) -> List[Dict]:
    """Get demographics for multiple tracts in parallel."""
    def query_tract(tract):
        demographics = get_tract_demographics(
            tract['state'],
            tract['county'],
            tract['tract']
        )
        if demographics:
            return {**tract, **demographics}
        return None
    
    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(query_tract, tract): tract for tract in tracts}
        
        for future in as_completed(futures):
            result = future.result()
            if result:
                results.append(result)
    
    return results


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def get_radius_demographics(lat: float, lon: float, radius_miles: float = 3) -> Dict:
    """
    Get population and median household income within a radius of a point.
    OPTIMIZED VERSION with parallel API requests.
    
    Args:
        lat: Latitude
        lon: Longitude
        radius_miles: Radius in miles (default: 3)
    
    Returns:
        Dictionary with aggregated demographic data
    """
    print(f"Analyzing demographics within {radius_miles} miles of ({lat}, {lon})...")
    print("-" * 70)
    
    # Step 1: Find census tracts within radius (parallel)
    print("Step 1: Identifying census tracts within radius (parallel)...")
    tracts = get_nearby_tracts(lat, lon, radius_miles)
    print(f"Found {len(tracts)} census tracts within {radius_miles} miles")
    
    # Step 2: Query demographics for each tract (parallel)
    print("\nStep 2: Querying Census API for demographic data (parallel)...")
    tract_data = get_demographics_parallel(tracts)
    
    for tract in tract_data:
        print(f"  ✓ Tract {tract['geoid']}: Pop {tract['population']:,}, "
              f"Income ${tract['median_household_income']:,}" if tract['median_household_income'] else "Income N/A")
    
    if not tract_data:
        if not CENSUS_API_KEY:
            return {
                'success': False,
                'error': (
                    'No demographic data returned. The CENSUS_API_KEY environment '
                    'variable is not set, and the US Census data API now requires a '
                    'free API key. Get one at '
                    'https://api.census.gov/data/key_signup.html and set it as '
                    'CENSUS_API_KEY in your Render environment.'
                )
            }
        return {
            'success': False,
            'error': 'No demographic data found for any tracts in radius'
        }
    
    # Step 3: Calculate weighted averages
    print("\nStep 3: Calculating weighted averages...")
    
    total_population = sum(t['population'] for t in tract_data)
    
    # Weighted median household income (excluding None values)
    income_tracts = [t for t in tract_data if t['median_household_income'] is not None]
    if income_tracts:
        weighted_income = sum(
            t['median_household_income'] * t['weight'] 
            for t in income_tracts
        ) / sum(t['weight'] for t in income_tracts)
    else:
        weighted_income = None
    
    # Calculate some additional stats
    income_values = [t['median_household_income'] for t in income_tracts]
    min_income = min(income_values) if income_values else None
    max_income = max(income_values) if income_values else None
    
    result = {
        'success': True,
        'query': {
            'latitude': lat,
            'longitude': lon,
            'radius_miles': radius_miles
        },
        'summary': {
            'total_population': total_population,
            'weighted_median_household_income': int(weighted_income) if weighted_income else None,
            'number_of_tracts': len(tract_data),
            'income_range': {
                'min': min_income,
                'max': max_income
            } if min_income and max_income else None
        },
        'tracts': tract_data
    }
    
    return result


# =============================================================================
# EXAMPLE USAGE
# =============================================================================

if __name__ == "__main__":
    import time
    
    # Test with Apopka, FL coordinates
    test_lat = 28.5383
    test_lon = -81.5317
    
    print("=" * 70)
    print("FAST 3-MILE RADIUS DEMOGRAPHICS ANALYSIS")
    print("=" * 70)
    print()
    
    start_time = time.time()
    result = get_radius_demographics(test_lat, test_lon, radius_miles=3)
    end_time = time.time()
    
    if result['success']:
        print("\n" + "=" * 70)
        print("RESULTS")
        print("=" * 70)
        print(f"Location: {result['query']['latitude']}, {result['query']['longitude']}")
        print(f"Radius: {result['query']['radius_miles']} miles")
        print(f"\nCensus Tracts Analyzed: {result['summary']['number_of_tracts']}")
        print(f"Total Population: {result['summary']['total_population']:,}")
        
        if result['summary']['weighted_median_household_income']:
            print(f"Weighted Median Household Income: ${result['summary']['weighted_median_household_income']:,}")
            
            if result['summary']['income_range']:
                print(f"Income Range: ${result['summary']['income_range']['min']:,} - ${result['summary']['income_range']['max']:,}")
        
        print(f"\n⚡ Query completed in {end_time - start_time:.2f} seconds")
    else:
        print(f"\n✗ Error: {result['error']}")

