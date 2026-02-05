"""
Flask Backend for NBA Sports Application - Security Enhanced Version
Main application entry point with comprehensive security measures
"""
from flask import Flask, jsonify, request, abort
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import json
import os
import time
import re
import logging
from functools import wraps
from datetime import datetime

# Configure logging for security events
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('security.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)
security_logger = logging.getLogger('security')

app = Flask(__name__)

# Security: Disable debug mode in production
app.config['DEBUG'] = False
app.config['PROPAGATE_EXCEPTIONS'] = True

# Security: Configure CORS with specific origins (not *)
CORS(app, resources={
    r"/api/*": {
        "origins": [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001"
        ],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization", "X-API-Key"],
        "max_age": 3600
    }
})

# Security: Implement rate limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Security: API Key configuration (in production, use environment variables)
API_KEYS = {
    'dev-key-123': {'name': 'Development', 'permissions': ['read', 'write']},
    'read-only-456': {'name': 'ReadOnly', 'permissions': ['read']}
}

# Security: Input validation constants
MAX_NAME_LENGTH = 100
MAX_TEAM_LENGTH = 100
MAX_POSITION_LENGTH = 50
ALLOWED_POSITIONS = ['Guard', 'Forward', 'Center', 'Shooting Guard', 'Point Guard', 'Power Forward', 'Small Forward']

# Security: Input sanitization functions
def sanitize_string(value, max_length=100, field_name="field"):
    """Sanitize and validate string input"""
    if not value or not isinstance(value, str):
        raise ValueError(f"{field_name} must be a non-empty string")
    
    # Remove leading/trailing whitespace
    value = value.strip()
    
    # Check length
    if len(value) > max_length:
        raise ValueError(f"{field_name} exceeds maximum length of {max_length} characters")
    
    # Allow only alphanumeric, spaces, hyphens, apostrophes, and periods
    if not re.match(r"^[a-zA-Z0-9\s\-'.]+$", value):
        raise ValueError(f"{field_name} contains invalid characters")
    
    return value

def validate_player_data(data):
    """Validate player data before processing"""
    errors = []
    
    # Validate name (required)
    if 'name' not in data or not data['name']:
        errors.append("Name is required")
    else:
        try:
            data['name'] = sanitize_string(data['name'], MAX_NAME_LENGTH, "Name")
        except ValueError as e:
            errors.append(str(e))
    
    # Validate team (optional but sanitize if provided)
    if 'team' in data and data['team']:
        try:
            data['team'] = sanitize_string(data['team'], MAX_TEAM_LENGTH, "Team")
        except ValueError as e:
            errors.append(str(e))
    
    # Validate position (optional but check against whitelist)
    if 'position' in data and data['position']:
        try:
            data['position'] = sanitize_string(data['position'], MAX_POSITION_LENGTH, "Position")
            if data['position'] not in ALLOWED_POSITIONS:
                logger.warning(f"Position '{data['position']}' not in whitelist but allowed")
        except ValueError as e:
            errors.append(str(e))
    
    # Validate height and weight (optional, limit length)
    if 'height' in data and data['height']:
        try:
            data['height'] = sanitize_string(data['height'], 20, "Height")
        except ValueError as e:
            errors.append(str(e))
    
    if 'weight' in data and data['weight']:
        try:
            data['weight'] = sanitize_string(data['weight'], 20, "Weight")
        except ValueError as e:
            errors.append(str(e))
    
    return errors, data

# Security: Authentication decorator
def require_api_key(permission='read'):
    """Decorator to require API key authentication"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            api_key = request.headers.get('X-API-Key')
            
            if not api_key:
                security_logger.warning(f"Missing API key for {request.path} from {request.remote_addr}")
                return jsonify({'error': 'API key required'}), 401
            
            if api_key not in API_KEYS:
                security_logger.warning(f"Invalid API key attempt for {request.path} from {request.remote_addr}")
                return jsonify({'error': 'Invalid API key'}), 401
            
            # Check permissions
            if permission not in API_KEYS[api_key]['permissions']:
                security_logger.warning(f"Insufficient permissions for {request.path} from {request.remote_addr}")
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            # Log successful authentication
            security_logger.info(f"Authenticated request to {request.path} from {request.remote_addr}")
            
            return f(*args, **kwargs)
        return wrapper
    return decorator

# Security: Request validation decorator
def validate_json(*required_fields):
    """Decorator to validate JSON request data"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            # Check Content-Type
            if not request.is_json:
                return jsonify({'error': 'Content-Type must be application/json'}), 400
            
            # Check if JSON is valid
            if not request.json:
                return jsonify({'error': 'Request body must be valid JSON'}), 400
            
            # Check required fields
            missing_fields = [field for field in required_fields if field not in request.json]
            if missing_fields:
                return jsonify({'error': f'Missing required fields: {", ".join(missing_fields)}'}), 400
            
            return f(*args, **kwargs)
        return wrapper
    return decorator

# Security: Safe file loading with validation
def load_json_file(filename):
    """Helper function to safely load JSON data files"""
    try:
        # Validate filename to prevent path traversal
        if not re.match(r'^[a-zA-Z0-9_-]+\.json$', filename):
            logger.error(f"Invalid filename pattern: {filename}")
            return None
        
        file_path = os.path.join(os.path.dirname(__file__), 'data', filename)
        
        # Ensure file is within data directory
        if not os.path.abspath(file_path).startswith(os.path.abspath(os.path.join(os.path.dirname(__file__), 'data'))):
            logger.error(f"Path traversal attempt detected: {filename}")
            return None
        
        with open(file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        logger.warning(f"File not found: {filename}")
        return None
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in file: {filename}")
        return None
    except Exception as e:
        logger.error(f"Error loading file {filename}: {str(e)}")
        return None

# NBA Games data (public endpoint with rate limiting)
@app.route('/api/nba-results', methods=['GET'])
@limiter.limit("30 per minute")
def get_nba_results():
    """Get NBA game results - Rate limited public endpoint"""
    try:
        nba_games = load_json_file('nba-games.json')
        if nba_games is None:
            logger.error("Failed to load NBA games data")
            return jsonify({'error': 'Failed to load NBA data'}), 500
        
        logger.info(f"NBA results requested from {request.remote_addr}")
        return jsonify({'result': nba_games}), 200
    except Exception as e:
        logger.error(f'Error serving NBA data: {str(e)}')
        return jsonify({'error': 'Failed to load NBA data'}), 500

# Stadiums data (public endpoint with rate limiting)
@app.route('/api/stadiums', methods=['GET'])
@limiter.limit("30 per minute")
def get_stadiums():
    """Get NBA stadiums information - Rate limited public endpoint"""
    try:
        stadiums = load_json_file('stadiums.json')
        if stadiums is None:
            logger.error("Failed to load stadiums data")
            return jsonify({'error': 'Failed to load stadiums data'}), 500
        
        logger.info(f"Stadiums data requested from {request.remote_addr}")
        return jsonify(stadiums), 200
    except Exception as e:
        logger.error(f'Error serving stadiums data: {str(e)}')
        return jsonify({'error': 'Failed to load stadiums data'}), 500

# Player info data (public endpoint with rate limiting)
@app.route('/api/player-info', methods=['GET'])
@limiter.limit("30 per minute")
def get_player_info():
    """Get NBA player information - Rate limited public endpoint"""
    try:
        players = load_json_file('player-info.json')
        if players is None or len(players) == 0:
            return jsonify({'error': 'No player data available'}), 404
        
        # Security: Filter response to only include necessary fields
        filtered_players = [
            {
                'id': player['id'],
                'name': player['name'],
                'team': player['team'],
                'weight': player['weight'],
                'height': player['height'],
                'position': player['position']
            }
            for player in players
        ]
        
        logger.info(f"Player info requested from {request.remote_addr}")
        return jsonify(filtered_players), 200
    except Exception as e:
        logger.error(f'Error fetching player info: {str(e)}')
        return jsonify({'error': 'Failed to fetch player information'}), 500

# Create player endpoint (protected with API key and rate limiting)
@app.route('/api/players', methods=['POST'])
@limiter.limit("10 per minute")
@require_api_key(permission='write')
@validate_json('name')
def create_player():
    """Create a new player - Protected endpoint"""
    try:
        # Security: Validate and sanitize input data
        errors, validated_data = validate_player_data(request.json)
        
        if errors:
            logger.warning(f"Invalid player data from {request.remote_addr}: {errors}")
            return jsonify({'error': 'Validation failed', 'details': errors}), 400
        
        players = load_json_file('player-info.json')
        if players is None:
            players = []
        
        # Security: Validate ID generation
        new_id = players[-1]['id'] + 1 if players else 1
        if new_id > 1000000:  # Reasonable upper limit
            logger.error("Player ID limit exceeded")
            return jsonify({'error': 'Maximum players reached'}), 500
        
        new_player = {
            'id': new_id,
            'name': validated_data.get('name'),
            'position': validated_data.get('position', 'N/A'),
            'team': validated_data.get('team', 'N/A'),
            'height': validated_data.get('height', 'N/A'),
            'weight': validated_data.get('weight', 'N/A'),
            'birthDate': 'N/A',  # Don't accept from user input
            'stats': {
                'pointsPerGame': 0.0,
                'assistsPerGame': 0.0,
                'reboundsPerGame': 0.0
            }
        }
        
        players.append(new_player)
        
        # Security: Safe file writing with error handling
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'player-info.json')
        try:
            with open(file_path, 'w') as file:
                json.dump(players, file, indent=2)
        except IOError as e:
            logger.error(f"Failed to write player data: {str(e)}")
            return jsonify({'error': 'Failed to save player data'}), 500
        
        security_logger.info(f"Player created: {new_player['name']} by {request.remote_addr}")
        return jsonify(new_player), 201
        
    except ValueError as e:
        logger.warning(f"Validation error: {str(e)}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f'Error creating player: {str(e)}', exc_info=True)
        return jsonify({'error': 'Failed to create player'}), 500

# Coaches API (all endpoints with rate limiting)
@app.route('/api/coaches', methods=['GET'])
@limiter.limit("30 per minute")
def get_coaches():
    """Get all NBA coaches - Rate limited"""
    try:
        coaches = load_json_file('coaches.json')
        if coaches is None:
            return jsonify({'error': 'Failed to load coaches data'}), 500
        
        logger.info(f"Coaches data requested from {request.remote_addr}")
        return jsonify(coaches), 200
    except Exception as e:
        logger.error(f'Error serving coaches data: {str(e)}')
        return jsonify({'error': 'Failed to load coaches data'}), 500

# Health check endpoint (no authentication required)
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'NBA Backend API',
        'timestamp': datetime.utcnow().isoformat()
    }), 200

# Security: Global error handlers with safe error messages
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    logger.warning(f"404 error: {request.path} from {request.remote_addr}")
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    logger.error(f"500 error: {str(error)}", exc_info=True)
    # Security: Don't expose internal error details
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(429)
def ratelimit_handler(e):
    """Handle rate limit exceeded"""
    security_logger.warning(f"Rate limit exceeded from {request.remote_addr} for {request.path}")
    return jsonify({'error': 'Rate limit exceeded', 'message': str(e.description)}), 429

@app.errorhandler(400)
def bad_request(error):
    """Handle 400 errors"""
    logger.warning(f"400 error: {request.path} from {request.remote_addr}")
    return jsonify({'error': 'Bad request'}), 400

# Security: Add security headers
@app.after_request
def add_security_headers(response):
    """Add security headers to all responses"""
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'DENY'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return response

if __name__ == '__main__':
    # Security: Disable debug mode in production
    # Use environment variable for port configuration
    port = int(os.environ.get('PORT', 8080))
    
    logger.info(f"Starting NBA Backend API on port {port}")
    logger.warning("Running with debug=False for security")
    
    # In production, use a production WSGI server like gunicorn
    app.run(debug=False, host='0.0.0.0', port=port)
