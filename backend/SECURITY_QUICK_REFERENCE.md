# API Security Quick Reference Guide

## 🔒 Security Implementation Summary

### Critical Security Features Added

1. **Authentication & Authorization** ✅
   - API key-based authentication
   - Permission-based access control (read/write)
   - Request validation and logging

2. **Input Validation** ✅
   - String sanitization with regex
   - Maximum length enforcement (100 chars for names)
   - Type validation
   - Special character filtering

3. **Rate Limiting** ✅
   - Global: 200/day, 50/hour
   - Write operations: 10/minute
   - Read operations: 30/minute

4. **Logging & Monitoring** ✅
   - Security events logged to `security.log`
   - Request source tracking
   - Authentication attempts logged
   - Error context captured

---

## 📋 Quick Start

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements-secure.txt
```

### 2. Run Secure Server
```bash
python app_secure.py
```

### 3. Test with API Key
```bash
# Public endpoint (no key needed)
curl http://localhost:8080/api/player-info

# Protected endpoint (requires API key)
curl -X POST http://localhost:8080/api/players \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{"name":"LeBron James","team":"Lakers","position":"Forward"}'
```

---

## 🔑 API Keys (Development)

### Available Keys
- **dev-key-123**: Full access (read + write)
- **read-only-456**: Read access only

### Frontend Integration
```typescript
const response = await fetch(`${apiUrl}/api/players`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-API-Key': 'dev-key-123'  // Add this header
  },
  body: JSON.stringify(playerData)
});
```

---

## 🛡️ Security Features by Endpoint

### Public Endpoints (Rate Limited)
- `GET /api/nba-results` - 30 req/min
- `GET /api/stadiums` - 30 req/min
- `GET /api/player-info` - 30 req/min
- `GET /api/coaches` - 30 req/min
- `GET /api/health` - No limit

### Protected Endpoints (API Key Required)
- `POST /api/players` - 10 req/min + API key with 'write' permission
- `PUT /api/coaches/:id` - API key required (if implemented)
- `DELETE /api/coaches/:id` - API key required (if implemented)

---

## ⚠️ Input Validation Rules

### Player Name
- Required field
- Max length: 100 characters
- Allowed: letters, spaces, hyphens, apostrophes, periods
- Example: `John O'Neal`, `Kareem Abdul-Jabbar`

### Team Name
- Optional
- Max length: 100 characters
- Same character restrictions as name

### Position
- Optional
- Max length: 50 characters
- Recommended values: Guard, Forward, Center, Point Guard, Shooting Guard, etc.

### Height/Weight
- Optional
- Max length: 20 characters
- Example: `6 ft 9 in`, `250 lbs`

---

## 📊 Monitoring

### View Security Logs
```bash
# Real-time monitoring
tail -f backend/security.log

# Count failed auth attempts
grep "Failed auth" backend/security.log | wc -l

# View recent player creations
grep "Player created" backend/security.log | tail -n 10
```

### Log Format
```
2026-02-05 10:30:45 - security - WARNING - Failed authentication from 192.168.1.100
2026-02-05 10:31:12 - security - INFO - Authenticated request to /api/players from 192.168.1.100
2026-02-05 10:31:13 - security - INFO - Player created: LeBron James by 192.168.1.100
```

---

## 🧪 Testing Security

### Test Authentication
```bash
# Without API key (should fail)
curl -X POST http://localhost:8080/api/players \
  -H "Content-Type: application/json" \
  -d '{"name":"Test"}'
# Expected: 401 Unauthorized

# With valid API key (should succeed)
curl -X POST http://localhost:8080/api/players \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{"name":"Test Player","team":"Test Team","position":"Guard"}'
# Expected: 201 Created
```

### Test Input Validation
```bash
# Invalid characters (should fail)
curl -X POST http://localhost:8080/api/players \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{"name":"<script>alert(1)</script>"}'
# Expected: 400 Bad Request

# Too long (should fail)
curl -X POST http://localhost:8080/api/players \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d "{\"name\":\"$(python3 -c 'print("A"*200)')\"}"
# Expected: 400 Bad Request
```

### Test Rate Limiting
```bash
# Rapid requests (should hit limit)
for i in {1..15}; do
  curl -X POST http://localhost:8080/api/players \
    -H "Content-Type: application/json" \
    -H "X-API-Key: dev-key-123" \
    -d "{\"name\":\"Player$i\",\"team\":\"Team\",\"position\":\"Guard\"}"
  sleep 1
done
# Expected: First 10 succeed, then 429 Rate Limit Exceeded
```

---

## 🚨 Common Issues

### Issue: Rate Limit Exceeded
```
Error: Rate limit exceeded
```
**Solution:** Wait for the rate limit window to reset or increase limits if legitimate traffic.

### Issue: Invalid API Key
```
Error: Invalid API key
```
**Solution:** Check that X-API-Key header is included and matches a valid key.

### Issue: Validation Failed
```
Error: Validation failed
Details: ["Name contains invalid characters"]
```
**Solution:** Ensure input follows validation rules (alphanumeric, max length, etc.).

---

## 🔧 Production Configuration

### Environment Variables
```bash
# .env file
PORT=8080
API_KEY_PRODUCTION=your-secure-random-key-here
FLASK_ENV=production
LOG_LEVEL=INFO
```

### Using Environment Variables
```python
import os
from dotenv import load_dotenv

load_dotenv()

API_KEYS = {
    os.environ.get('API_KEY_PRODUCTION'): {
        'name': 'Production',
        'permissions': ['read', 'write']
    }
}
```

### Production Deployment
```bash
# Use gunicorn for production
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:8080 app_secure:app

# Or with environment variables
gunicorn -w 4 -b 0.0.0.0:$PORT app_secure:app
```

---

## 📚 Security Best Practices

### DO:
✅ Always validate and sanitize user input  
✅ Use API keys for authentication  
✅ Implement rate limiting  
✅ Log security events  
✅ Return generic error messages to clients  
✅ Keep dependencies updated  
✅ Use HTTPS in production  
✅ Review logs regularly  

### DON'T:
❌ Run with debug=True in production  
❌ Expose API keys in client code  
❌ Trust user input without validation  
❌ Return detailed errors to clients  
❌ Skip rate limiting  
❌ Ignore security logs  
❌ Use weak or default credentials  

---

## 📖 Additional Resources

- **Full Security Audit:** See `SECURITY_AUDIT_REPORT.md`
- **API Security Prompt:** `.github/prompts/api-security.prompt.md`
- **Flask Security Docs:** https://flask.palletsprojects.com/en/latest/security/
- **OWASP Top 10:** https://owasp.org/www-project-top-ten/

---

## 🆘 Support

For security issues or questions:
1. Check `SECURITY_AUDIT_REPORT.md` for detailed explanations
2. Review logs in `security.log` and `flask.log`
3. Consult the API security prompt for best practices
4. Test with the provided curl commands

---

**Last Updated:** February 5, 2026  
**Version:** 1.0 (Secure)
