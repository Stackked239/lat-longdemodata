"""
Simple Flask API for 3-Mile Radius Demographics
Wraps the radius_demographics.py functionality into an easy-to-use REST API.

Usage:
    python radius_api.py
    
    Then call:
    GET http://localhost:5000/demographics?lat=28.5383&lon=-81.5317&radius=3
"""

from flask import Flask, request, jsonify
from radius_demographics_fast import get_radius_demographics
import os

app = Flask(__name__)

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

@app.route('/health', methods=['GET'])
def health_check():
    """Simple health check endpoint."""
    return jsonify({'status': 'ok'})

@app.route('/', methods=['GET'])
def home():
    """API documentation."""
    return jsonify({
        'name': '3-Mile Radius Demographics API',
        'version': '1.0',
        'endpoints': {
            '/demographics': {
                'method': 'GET',
                'description': 'Get demographics within a radius',
                'parameters': {
                    'lat': 'Latitude (required)',
                    'lon': 'Longitude (required)',
                    'radius': 'Radius in miles (optional, default: 3)'
                },
                'example': '/demographics?lat=28.5383&lon=-81.5317&radius=3'
            },
            '/health': {
                'method': 'GET',
                'description': 'Health check'
            }
        }
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
