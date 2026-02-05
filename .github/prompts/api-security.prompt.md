````prompt
# API Security Prompt

This prompt helps identify and implement security best practices for API endpoints in the NBA Copilot workshop application.

## Context
You are reviewing and securing API endpoints for an NBA statistics application with a Flask backend and Next.js frontend. The application handles player data, game statistics, and user interactions.

## Task
Analyze API endpoints for security vulnerabilities and implement industry-standard security measures.

## Security Categories

### 1. Input Validation
- **Sanitize all user inputs** to prevent injection attacks
- **Validate data types** (strings, numbers, arrays)
- **Enforce length limits** on string inputs
- **Whitelist allowed characters** for specific fields
- **Reject malformed requests** early

### 2. Authentication & Authorization
- **Implement API key authentication** for sensitive endpoints
- **Use JWT tokens** for stateful operations
- **Validate token expiration** on each request
- **Check user permissions** before allowing actions
- **Implement rate limiting** to prevent abuse

### 3. Data Protection
- **Never expose sensitive data** in API responses
- **Filter response data** to include only necessary fields
- **Sanitize error messages** (avoid leaking implementation details)
- **Use HTTPS** for all API communications
- **Implement CORS properly** with specific origins

### 4. SQL/NoSQL Injection Prevention
- **Use parameterized queries** for database operations
- **Validate JSON structure** before processing
- **Escape special characters** in user input
- **Use ORM/ODM frameworks** when possible
- **Never concatenate user input** into queries

### 5. Error Handling
- **Return generic error messages** to clients
- **Log detailed errors** server-side only
- **Use appropriate HTTP status codes**
- **Avoid stack traces** in production responses
- **Implement global error handlers**

### 6. Rate Limiting & DoS Prevention
- **Limit requests per IP address**
- **Implement request throttling**
- **Set maximum payload sizes**
- **Use connection pooling**
- **Monitor for suspicious patterns**

## Common Vulnerabilities to Check

### Injection Attacks
```python
# ❌ VULNERABLE
query = f"SELECT * FROM players WHERE name = '{user_input}'"

# ✅ SECURE
query = "SELECT * FROM players WHERE name = ?"
cursor.execute(query, (user_input,))
```

### Missing Input Validation
```python
# ❌ VULNERABLE
@app.route('/api/player/<player_id>')
def get_player(player_id):
    return load_player(player_id)  # No validation

# ✅ SECURE
@app.route('/api/player/<int:player_id>')
def get_player(player_id):
    if player_id < 1 or player_id > 10000:
        return jsonify({'error': 'Invalid player ID'}), 400
    return load_player(player_id)
```

### Information Disclosure
```python
# ❌ VULNERABLE
except Exception as e:
    return jsonify({'error': str(e), 'stack': traceback.format_exc()}), 500

# ✅ SECURE
except Exception as e:
    logger.error(f'Error: {e}', exc_info=True)
    return jsonify({'error': 'Internal server error'}), 500
```

### Insecure CORS Configuration
```python
# ❌ VULNERABLE
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ✅ SECURE
CORS(app, resources={
    r"/api/*": {
        "origins": ["http://localhost:3000", "https://yourdomain.com"],
        "methods": ["GET", "POST"],
        "allow_headers": ["Content-Type"]
    }
})
```

## Security Checklist

### Input Validation
- [ ] All user inputs are validated before processing
- [ ] String length limits are enforced
- [ ] Data types are verified
- [ ] Special characters are handled safely
- [ ] File uploads are restricted and validated

### Authentication
- [ ] Sensitive endpoints require authentication
- [ ] Tokens are validated on each request
- [ ] Session timeouts are implemented
- [ ] Failed login attempts are tracked
- [ ] Password requirements are enforced (if applicable)

### Authorization
- [ ] User permissions are checked before actions
- [ ] API keys are not exposed in client code
- [ ] Rate limiting is configured
- [ ] Access control lists are enforced
- [ ] Least privilege principle is followed

### Data Protection
- [ ] Sensitive data is never logged
- [ ] API responses only include necessary data
- [ ] Passwords are hashed (if applicable)
- [ ] Personal information is encrypted
- [ ] HTTPS is enforced in production

### Error Handling
- [ ] Generic error messages for clients
- [ ] Detailed logging server-side
- [ ] No stack traces exposed
- [ ] Appropriate HTTP status codes used
- [ ] Global error handlers implemented

### Configuration
- [ ] Debug mode disabled in production
- [ ] Secure headers configured (CSP, X-Frame-Options)
- [ ] CORS properly restricted
- [ ] Environment variables for secrets
- [ ] Regular security updates applied

## NBA-Specific Security Considerations

### Player Data
- Validate player IDs are integers
- Limit player name length (e.g., 100 characters)
- Sanitize team names and positions
- Prevent duplicate player creation
- Validate statistics are numeric

### Game Statistics
- Ensure scores are non-negative
- Validate date formats for games
- Limit historical data queries
- Prevent unauthorized data modification
- Validate team codes against whitelist

### File Operations
- Validate JSON file structure
- Implement file lock mechanisms
- Backup data before modifications
- Limit concurrent file access
- Validate file paths to prevent traversal

## Implementation Examples

### Input Sanitization
```python
import re

def sanitize_player_name(name):
    """Sanitize and validate player name"""
    if not name or not isinstance(name, str):
        raise ValueError("Name must be a non-empty string")
    
    # Remove leading/trailing whitespace
    name = name.strip()
    
    # Limit length
    if len(name) > 100:
        raise ValueError("Name too long (max 100 characters)")
    
    # Allow only letters, spaces, hyphens, apostrophes
    if not re.match(r"^[a-zA-Z\s\-']+$", name):
        raise ValueError("Name contains invalid characters")
    
    return name
```

### Request Validation Decorator
```python
from functools import wraps
from flask import request, jsonify

def validate_json(*required_fields):
    """Decorator to validate JSON request data"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not request.json:
                return jsonify({'error': 'Request must be JSON'}), 400
            
            for field in required_fields:
                if field not in request.json:
                    return jsonify({'error': f'Missing required field: {field}'}), 400
            
            return f(*args, **kwargs)
        return wrapper
    return decorator

@app.route('/api/players', methods=['POST'])
@validate_json('name', 'team', 'position')
def create_player():
    # Implementation
    pass
```

### Rate Limiting
```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/players', methods=['POST'])
@limiter.limit("10 per minute")
def create_player():
    # Implementation
    pass
```

## Testing Security

### Security Test Cases
- Test with SQL injection payloads
- Attempt XSS attacks in inputs
- Send malformed JSON
- Test with extremely long inputs
- Attempt unauthorized access
- Test rate limiting effectiveness
- Verify error message safety
- Check CORS enforcement

### Automated Security Testing
```bash
# Run security linters
bandit -r backend/

# Check dependencies for vulnerabilities
pip-audit

# Static analysis
pylint backend/app.py
```

## Best Practices

1. **Defense in Depth**: Implement multiple layers of security
2. **Fail Securely**: Default to denying access on errors
3. **Keep It Simple**: Complex security is harder to maintain
4. **Principle of Least Privilege**: Grant minimum necessary permissions
5. **Security by Design**: Consider security from the start
6. **Regular Updates**: Keep dependencies current
7. **Security Audits**: Regular code reviews for vulnerabilities
8. **Logging & Monitoring**: Track security events
9. **Incident Response**: Have a plan for security breaches
10. **Education**: Train team on security best practices

## Resources

- OWASP Top 10 Web Application Security Risks
- Flask Security Best Practices
- Next.js Security Headers
- CORS Configuration Guide
- API Security Checklist

---

Ensure all security measures serve as learning examples for workshop attendees and demonstrate production-ready security practices.
````

Secure REST API review:
- Ensure all endpoints are protected by authentication and authorization
- Validate all user inputs and sanitize data
- Implement rate limiting and throttling
- Implement logging and monitoring for security events
