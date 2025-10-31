"""
Vercel-compatible API for 3-Mile Radius Demographics
"""

from flask import Flask, request, jsonify
import sys
import os

# Add parent directory to path to import radius_demographics
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from radius_demographics_fast import get_radius_demographics

app = Flask(__name__)

@app.route('/api', methods=['GET'])
@app.route('/api/', methods=['GET'])
@app.route('/', methods=['GET'])
def home():
    """API documentation."""
    return jsonify({
        'name': '3-Mile Radius Demographics API',
        'version': '1.0',
        'endpoints': {
            '/api/demographics': {
                'method': 'GET',
                'description': 'Get demographics within a radius',
                'parameters': {
                    'lat': 'Latitude (required)',
                    'lon': 'Longitude (required)',
                    'radius': 'Radius in miles (optional, default: 3)'
                },
                'example': '/api/demographics?lat=28.5383&lon=-81.5317&radius=3'
            },
            '/api/health': {
                'method': 'GET',
                'description': 'Health check'
            }
        }
    })

@app.route('/api/demographics', methods=['GET'])
@app.route('/demographics', methods=['GET'])
def get_demographics():
    """
    Get demographics within a radius of a point.
    
    Query Parameters:
        lat (float, required): Latitude
        lon (float, required): Longitude  
        radius (float, optional): Radius in miles (default: 3)
    
    Returns:
        JSON with population and median household income data
    """
    try:
        # Get parameters
        lat = request.args.get('lat', type=float)
        lon = request.args.get('lon', type=float)
        radius = request.args.get('radius', default=3, type=float)
        
        # Validate
        if lat is None or lon is None:
            return jsonify({
                'error': 'Missing required parameters: lat and lon'
            }), 400
        
        if not (-90 <= lat <= 90):
            return jsonify({
                'error': 'Latitude must be between -90 and 90'
            }), 400
            
        if not (-180 <= lon <= 180):
            return jsonify({
                'error': 'Longitude must be between -180 and 180'
            }), 400
        
        if radius <= 0 or radius > 50:
            return jsonify({
                'error': 'Radius must be between 0 and 50 miles'
            }), 400
        
        # Get demographics
        result = get_radius_demographics(lat, lon, radius)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'error': str(e)
        }), 500

@app.route('/api/health', methods=['GET'])
@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({'status': 'ok'})

# For Vercel, we need to export the app
# Don't use app.run() here - Vercel handles that

