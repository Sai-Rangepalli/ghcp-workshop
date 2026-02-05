"""
Flask Backend for NBA Sports Application
Main application entry point
"""
from flask import Flask, jsonify, request, abort
from flask_cors import CORS
import json
import os
import time
import hashlib
import secrets
from datetime import datetime, timedelta

app = Flask(__name__)

# Enable CORS for frontend communication
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# In-memory session storage (in production, use Redis or database)
active_sessions = {}

# Hardcoded users for testing (in production, use a database with hashed passwords)
USERS = {
    "admin@nba.com": {
        "password": "admin123",  # In production, this should be hashed
        "name": "Admin User",
        "role": "admin"
    },
    "demo@nba.com": {
        "password": "demo123",
        "name": "Demo User",
        "role": "user"
    },
    "test@example.com": {
        "password": "test1234",
        "name": "Test User",
        "role": "user"
    }
}

# Load data files
def load_json_file(filename):
    """Helper function to load JSON data files"""
    try:
        file_path = os.path.join(os.path.dirname(__file__), 'data', filename)
        with open(file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return None
    except json.JSONDecodeError:
        return None

def generate_token():
    """Generate a secure random token for session management"""
    return secrets.token_urlsafe(32)

def verify_token(token):
    """Verify if a token is valid and not expired"""
    if token not in active_sessions:
        return None
    
    session = active_sessions[token]
    if datetime.now() > session['expires']:
        # Token expired, remove it
        del active_sessions[token]
        return None
    
    return session

# Authentication Routes

@app.route('/api/auth/login', methods=['POST'])
def login():
    """
    User login endpoint
    
    Authenticates user credentials and returns a session token.
    Expected JSON body: { "email": "user@example.com", "password": "password123" }
    Returns:
        JSON response with token and user info if successful.
        Error message with 401 status if credentials are invalid.
    """
    try:
        data = request.json
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        
        if not email or not password:
            return jsonify({'error': 'Email and password are required'}), 400
        
        # Check if user exists and password matches
        if email in USERS and USERS[email]['password'] == password:
            # Generate session token
            token = generate_token()
            
            # Store session with 24 hour expiry
            active_sessions[token] = {
                'email': email,
                'name': USERS[email]['name'],
                'role': USERS[email]['role'],
                'expires': datetime.now() + timedelta(hours=24),
                'created': datetime.now()
            }
            
            return jsonify({
                'success': True,
                'token': token,
                'user': {
                    'email': email,
                    'name': USERS[email]['name'],
                    'role': USERS[email]['role']
                }
            }), 200
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
            
    except Exception as e:
        print(f'Login error: {e}')
        return jsonify({'error': 'Login failed. Please try again.'}), 500

@app.route('/api/auth/verify', methods=['POST'])
def verify_session():
    """
    Verify session token
    
    Checks if a session token is valid and returns user info.
    Expected JSON body: { "token": "session_token_here" }
    Returns:
        JSON response with user info if token is valid.
        Error message with 401 status if token is invalid or expired.
    """
    try:
        data = request.json
        token = data.get('token', '')
        
        session = verify_token(token)
        
        if session:
            return jsonify({
                'valid': True,
                'user': {
                    'email': session['email'],
                    'name': session['name'],
                    'role': session['role']
                }
            }), 200
        else:
            return jsonify({'valid': False, 'error': 'Invalid or expired session'}), 401
            
    except Exception as e:
        print(f'Verification error: {e}')
        return jsonify({'valid': False, 'error': 'Verification failed'}), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """
    User logout endpoint
    
    Invalidates the session token.
    Expected JSON body: { "token": "session_token_here" }
    Returns:
        JSON response confirming logout.
    """
    try:
        data = request.json
        token = data.get('token', '')
        
        if token in active_sessions:
            del active_sessions[token]
        
        return jsonify({'success': True, 'message': 'Logged out successfully'}), 200
        
    except Exception as e:
        print(f'Logout error: {e}')
        return jsonify({'error': 'Logout failed'}), 500

# NBA Games data
@app.route('/api/nba-results', methods=['GET'])
def get_nba_results():
    """
    Get NBA game results
    
    Endpoint to retrieve NBA game results.
    Returns:
        JSON response containing NBA game results if successful.
        On failure, returns a JSON error message with appropriate HTTP status code.
    """
    try:
        nba_games = load_json_file('nba-games.json')
        if nba_games is None:
            return jsonify({'error': 'Failed to load NBA data'}), 500
        
        return jsonify({'result': nba_games}), 200
    except Exception as e:
        print(f'Error serving NBA data: {e}')
        return jsonify({'error': 'Failed to load NBA data. Please try again later.'}), 500

# Stadiums data
@app.route('/api/stadiums', methods=['GET'])
def get_stadiums():
    """
    Get NBA stadiums information
    
    Endpoint to retrieve NBA stadiums information.
    Returns:
        JSON response containing a list of NBA stadiums on success (HTTP 200).
        On failure, returns a JSON error message with HTTP 500 status code.
    """
    try:
        stadiums = load_json_file('stadiums.json')
        if stadiums is None:
            return jsonify({'error': 'Failed to load stadiums data'}), 500
        
        return jsonify(stadiums), 200
    except Exception as e:
        print(f'Error serving stadiums data: {e}')
        return jsonify({'error': 'Failed to load stadiums data. Please try again later.'}), 500

# Player info data
@app.route('/api/player-info', methods=['GET'])
def get_player_info():
    """Get NBA player information"""
    try:
        players = load_json_file('player-info.json')
        if players is None or len(players) == 0:
            return jsonify({'error': 'No player data available'}), 404
        
        # Filter only required properties for each player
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
        
        return jsonify(filtered_players), 200
    except Exception as e:
        print(f'Error fetching player info: {e}')
        return jsonify({'error': 'Failed to fetch player information'}), 500

# Players API - Create player endpoint
# TODO: This endpoint is intentionally broken for Task 1.7 workshop exercise
# Students should use GitHub Copilot to identify and fix this issue
@app.route('/api/players', methods=['POST'])  # FIXED: Changed from /api/player to /api/players
def create_player():
    """Create a new player"""
    try:
        if not request.json or 'name' not in request.json:
            return jsonify({'error': 'Name is required'}), 400
        
        players = load_json_file('player-info.json')
        if players is None:
            players = []
        
        new_id = players[-1]['id'] + 1 if players else 1
        new_player = {
            'id': new_id,
            'name': request.json.get('name'),
            'position': request.json.get('position'),
            'team': request.json.get('team'),
            'height': request.json.get('height', 'N/A'),
            'weight': request.json.get('weight', 'N/A'),
            'birthDate': request.json.get('birthDate', 'N/A'),
            'stats': request.json.get('stats', {
                'pointsPerGame': 0.0,
                'assistsPerGame': 0.0,
                'reboundsPerGame': 0.0
            })
        }
        
        players.append(new_player)
        
        # Save to file
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'player-info.json')
        with open(file_path, 'w') as file:
            json.dump(players, file, indent=2)
        
        return jsonify(new_player), 201
    except Exception as e:
        print(f'Error creating player: {e}')
        return jsonify({'error': 'Failed to create player'}), 500

# Coaches API
@app.route('/api/coaches', methods=['GET'])
def get_coaches():
    """Get all NBA coaches"""
    try:
        coaches = load_json_file('coaches.json')
        if coaches is None:
            return jsonify({'error': 'Failed to load coaches data'}), 500
        
        return jsonify(coaches), 200
    except Exception as e:
        print(f'Error serving coaches data: {e}')
        return jsonify({'error': 'Failed to load coaches data. Please try again later.'}), 500

@app.route('/api/coaches/<int:coach_id>', methods=['GET'])
def get_coach(coach_id):
    """Get a specific coach by ID"""
    try:
        coaches = load_json_file('coaches.json')
        if coaches is None:
            return jsonify({'error': 'Failed to load coaches data'}), 500
        
        coach = next((c for c in coaches if c['id'] == coach_id), None)
        if coach is None:
            return jsonify({'error': 'Coach not found'}), 404
        
        return jsonify(coach), 200
    except Exception as e:
        print(f'Error fetching coach: {e}')
        return jsonify({'error': 'Failed to fetch coach'}), 500

@app.route('/api/coaches', methods=['POST'])
def create_coach():
    """Create a new coach"""
    try:
        if not request.json or 'name' not in request.json:
            return jsonify({'error': 'Name is required'}), 400
        
        coaches = load_json_file('coaches.json')
        if coaches is None:
            coaches = []
        
        new_id = coaches[-1]['id'] + 1 if coaches else 1
        new_coach = {
            'id': new_id,
            'name': request.json.get('name'),
            'age': request.json.get('age'),
            'team': request.json.get('team'),
            'history': request.json.get('history', [])
        }
        
        coaches.append(new_coach)
        
        # Save to file
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'coaches.json')
        with open(file_path, 'w') as file:
            json.dump(coaches, file, indent=2)
        
        return jsonify(new_coach), 201
    except Exception as e:
        print(f'Error creating coach: {e}')
        return jsonify({'error': 'Failed to create coach'}), 500

@app.route('/api/coaches/<int:coach_id>', methods=['PUT'])
def update_coach(coach_id):
    """Update an existing coach"""
    try:
        coaches = load_json_file('coaches.json')
        if coaches is None:
            return jsonify({'error': 'Failed to load coaches data'}), 500
        
        coach = next((c for c in coaches if c['id'] == coach_id), None)
        if coach is None:
            return jsonify({'error': 'Coach not found'}), 404
        
        if not request.json:
            return jsonify({'error': 'Invalid data'}), 400
        
        coach['name'] = request.json.get('name', coach['name'])
        coach['age'] = request.json.get('age', coach['age'])
        coach['team'] = request.json.get('team', coach['team'])
        coach['history'] = request.json.get('history', coach['history'])
        
        # Save to file
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'coaches.json')
        with open(file_path, 'w') as file:
            json.dump(coaches, file, indent=2)
        
        return jsonify(coach), 200
    except Exception as e:
        print(f'Error updating coach: {e}')
        return jsonify({'error': 'Failed to update coach'}), 500

@app.route('/api/coaches/<int:coach_id>', methods=['DELETE'])
def delete_coach(coach_id):
    """Delete a coach"""
    try:
        coaches = load_json_file('coaches.json')
        if coaches is None:
            return jsonify({'error': 'Failed to load coaches data'}), 500
        
        coach = next((c for c in coaches if c['id'] == coach_id), None)
        if coach is None:
            return jsonify({'error': 'Coach not found'}), 404
        
        coaches.remove(coach)
        
        # Save to file
        file_path = os.path.join(os.path.dirname(__file__), 'data', 'coaches.json')
        with open(file_path, 'w') as file:
            json.dump(coaches, file, indent=2)
        
        return jsonify({'result': True}), 200
    except Exception as e:
        print(f'Error deleting coach: {e}')
        return jsonify({'error': 'Failed to delete coach'}), 500

# Optimize endpoint - OPTIMIZED for better performance
@app.route('/api/optimize', methods=['GET'])
def optimize():
    """Optimize endpoint for token counting demonstration - OPTIMIZED VERSION"""
    # Track start time for execution measurement
    start_time = time.time()
    
    # Concise, focused prompt for NBA game tracking
    prompt = """NBA Game Tracker: Real-time scores, player stats, team analytics, and game predictions for basketball fans."""
    
    # OPTIMIZED FUNCTIONS with memoization and efficiency improvements
    
    # Memoization cache for fibonacci
    fib_cache = {}
    
    def optimized_fibonacci(n):
        """Efficient fibonacci with memoization"""
        if n in fib_cache:
            return fib_cache[n]
        if n <= 1:
            return n
        fib_cache[n] = optimized_fibonacci(n - 1) + optimized_fibonacci(n - 2)
        return fib_cache[n]
    
    def optimized_factorial(n):
        """Efficient iterative factorial - no recursion or string operations"""
        if n <= 1:
            return 1
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result
    
    # Execute optimized computations
    # Calculate fibonacci(36) - now runs instantly with memoization
    fib_result = optimized_fibonacci(36)
    
    # Calculate factorial iteratively - much faster
    factorial_result = optimized_factorial(500)
    
    # Removed unnecessary string operations loop
    
    # Calculate execution time in seconds
    execution_time_seconds = time.time() - start_time
    
    # Simplified token count (approximation: ~4 chars per token)
    token_count = len(prompt) // 4
    
    return jsonify({
        'prompt': prompt,
        'tokenCount': token_count,
        'executionTime': f'{execution_time_seconds:.4f}',
        'optimizations': {
            'fibonacci': 'Added memoization to cache results',
            'factorial': 'Changed from recursive to iterative approach',
            'prompt': 'Reduced from 3000+ chars to concise 100 chars',
            'removed': 'Eliminated unnecessary string operations loop'
        }
    }), 200

# Summarize endpoint - placeholder
@app.route('/api/summarize', methods=['POST'])
def summarize():
    """Summarize endpoint (placeholder for OpenAI integration)"""
    data = request.get_json()
    transcription = data.get('transcription', '')
    
    # Placeholder response
    return jsonify({}), 200

# Press conferences endpoint - placeholder
@app.route('/api/press-conferences', methods=['GET'])
def get_press_conferences():
    """Get press conferences (placeholder)"""
    return jsonify([]), 200

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'service': 'NBA Backend API'}), 200

# Error handlers
@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Run the Flask application
    app.run(debug=True, host='0.0.0.0', port=8080)
