# 🔐 Authentication System - NBA Workshop

## Overview
The application now has a complete authentication system. Users must login before accessing any dashboard features.

## 🎯 Login Flow

1. **Application Start** → Redirects to `/login`
2. **User Enters Credentials** → Backend validates
3. **Successful Login** → Receives token, redirects to dashboard
4. **Dashboard Access** → All pages require authentication
5. **Logout** → Clears session, returns to login

## 👤 Test Credentials

### Admin Account
- **Email**: `admin@nba.com`
- **Password**: `admin123`
- **Role**: Admin
- **Name**: Admin User

### Demo Account
- **Email**: `demo@nba.com`
- **Password**: `demo123`
- **Role**: User
- **Name**: Demo User

### Test Account
- **Email**: `test@example.com`
- **Password**: `test1234`
- **Role**: User
- **Name**: Test User

## 🚀 How to Use

### Starting the Application

1. **Start Backend** (Port 8080):
```powershell
cd ghcp-workshop\backend
python app.py
```

2. **Start Frontend** (Port 3000):
```powershell
cd ghcp-workshop\frontend
npm run dev
```

3. **Open Browser**:
```
http://localhost:3000
```

You will be automatically redirected to the login page.

### Logging In

1. Navigate to `http://localhost:3000` (will redirect to `/login`)
2. Enter one of the test credentials above
3. Click "Sign In"
4. You'll be redirected to the dashboard

### Logging Out

Click the "Logout" button in the top right corner of the navbar.

## 🔧 Technical Implementation

### Backend (`backend/app.py`)

#### New Authentication Endpoints:

1. **POST `/api/auth/login`**
   - Validates email and password
   - Returns session token (24-hour expiry)
   - Example:
   ```json
   Request:
   {
     "email": "admin@nba.com",
     "password": "admin123"
   }
   
   Response:
   {
     "success": true,
     "token": "secure_token_here",
     "user": {
       "email": "admin@nba.com",
       "name": "Admin User",
       "role": "admin"
     }
   }
   ```

2. **POST `/api/auth/verify`**
   - Validates session token
   - Returns user info if valid
   - Example:
   ```json
   Request:
   {
     "token": "secure_token_here"
   }
   
   Response:
   {
     "valid": true,
     "user": {
       "email": "admin@nba.com",
       "name": "Admin User",
       "role": "admin"
     }
   }
   ```

3. **POST `/api/auth/logout`**
   - Invalidates session token
   - Example:
   ```json
   Request:
   {
     "token": "secure_token_here"
   }
   
   Response:
   {
     "success": true,
     "message": "Logged out successfully"
   }
   ```

#### Session Management:
- In-memory storage (active_sessions dictionary)
- 24-hour token expiry
- Automatic cleanup of expired sessions

### Frontend

#### New Files Created:

1. **`src/contexts/AuthContext.tsx`**
   - Global authentication state
   - Token verification on app load
   - Automatic redirect logic
   - Login/logout functions

2. **`src/app/login/page.tsx`** (moved from dashboard)
   - Login form UI
   - Calls `/api/auth/login`
   - Stores token in localStorage
   - Redirects to dashboard on success

#### Modified Files:

1. **`src/app/layout.tsx`**
   - Wrapped with `<AuthProvider>`
   - Enables global auth state

2. **`src/app/(dashboard)/layout.tsx`**
   - Added authentication check
   - Shows loading spinner during auth verification
   - Returns null if not authenticated (triggers redirect)

3. **`src/components/navbar.tsx`**
   - Displays logged-in user info
   - Added logout button
   - Shows user name and email

4. **`src/components/navigation.tsx`**
   - Removed login link (no longer needed)

## 🔒 Security Features

### Current Implementation:

✅ Session token authentication
✅ 24-hour token expiry
✅ Automatic token verification
✅ Secure logout (server-side session invalidation)
✅ Protected routes (require authentication)
✅ CORS configuration for localhost
✅ Client-side token storage (localStorage)

### Production Recommendations:

⚠️ **For Production Use, Implement:**

1. **Password Hashing**
   ```python
   import bcrypt
   hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
   ```

2. **Database Storage**
   - Store users in PostgreSQL/MySQL
   - Store sessions in Redis

3. **HTTPS Only**
   - Never send tokens over HTTP
   - Use secure cookies

4. **JWT Tokens**
   - More scalable than server-side sessions
   - Can include user claims

5. **Rate Limiting**
   - Already implemented in `app_secure.py`
   - Prevents brute force attacks

6. **Environment Variables**
   ```env
   SECRET_KEY=your_secret_key_here
   DATABASE_URL=postgresql://...
   REDIS_URL=redis://...
   ```

## 📋 Authentication Flow Diagram

```
User Access App
    ↓
Check localStorage for token
    ↓
Has Token? → Verify with Backend → Valid? → Dashboard
    ↓ No                              ↓ No
Redirect to Login              Clear Token & Redirect to Login
    ↓
User Enters Credentials
    ↓
POST /api/auth/login
    ↓
Valid? → Store Token → Redirect to Dashboard
   ↓ No
Show Error Message
```

## 🧪 Testing the Authentication

### Test 1: Login with Valid Credentials
```
1. Go to http://localhost:3000
2. Enter: admin@nba.com / admin123
3. Expected: Redirect to dashboard, see user info in navbar
```

### Test 2: Login with Invalid Credentials
```
1. Go to http://localhost:3000/login
2. Enter: wrong@email.com / wrongpass
3. Expected: Error message "Invalid email or password"
```

### Test 3: Protected Route Access
```
1. Clear localStorage (F12 → Application → Local Storage → Clear)
2. Try to access http://localhost:3000/players-info
3. Expected: Redirect to /login
```

### Test 4: Logout
```
1. Login successfully
2. Click "Logout" button in navbar
3. Expected: Redirect to /login, localStorage cleared
```

### Test 5: Token Persistence
```
1. Login successfully
2. Refresh the page (F5)
3. Expected: Still logged in, no redirect
```

### Test 6: Session Expiry
```
1. Login successfully
2. Wait 24 hours (or manually delete token from backend)
3. Refresh page
4. Expected: Redirect to login
```

## 🐛 Troubleshooting

### Issue: "Network error: Failed to connect to the server"
**Solution**: Make sure backend is running on port 8080
```powershell
cd ghcp-workshop\backend
python app.py
```

### Issue: Stuck on login page after successful login
**Solution**: Check browser console for errors, verify token is stored in localStorage

### Issue: Immediately logged out after login
**Solution**: Check backend console for verification errors, ensure sessions are stored correctly

### Issue: CORS errors in browser console
**Solution**: Backend CORS is configured for localhost:3000 and 3001, verify your frontend port

### Issue: Login form validation errors
**Solution**: 
- Email must contain '@'
- Password must be at least 6 characters

## 📊 Session Storage

### Current Storage (Development):
- **Location**: Python dictionary `active_sessions`
- **Lifetime**: 24 hours
- **Persistence**: Lost on server restart

### Production Storage Recommendation:
```python
# Use Redis for session storage
import redis
r = redis.Redis(host='localhost', port=6379, db=0)

# Store session
r.setex(token, timedelta(hours=24), json.dumps(session_data))

# Retrieve session
session = json.loads(r.get(token))
```

## 🎨 UI/UX Features

### Login Page:
- ✅ Beautiful gradient background
- ✅ Basketball emoji logo
- ✅ Email and password fields
- ✅ Show/hide password toggle
- ✅ Remember me checkbox (frontend only currently)
- ✅ Forgot password link (placeholder)
- ✅ Social login buttons (Google, GitHub - UI only)
- ✅ Sign up link (placeholder)
- ✅ Loading spinner during authentication
- ✅ Error alerts with icons
- ✅ Responsive design

### Navbar:
- ✅ User name and email display
- ✅ Logout button with icon
- ✅ Responsive (hides details on mobile)

### Loading State:
- ✅ Shows spinner while verifying authentication
- ✅ Prevents flash of unauthorized content

## 📝 Next Steps (Optional Enhancements)

- [ ] Implement forgot password functionality
- [ ] Add sign-up/registration page
- [ ] Implement social OAuth (Google, GitHub)
- [ ] Add profile page to edit user details
- [ ] Implement role-based access control (RBAC)
- [ ] Add two-factor authentication (2FA)
- [ ] Create admin panel for user management
- [ ] Add password change functionality
- [ ] Implement "remember me" on backend
- [ ] Add account lockout after failed attempts
- [ ] Create activity log for security events
- [ ] Add email verification for new accounts

## 🔐 Password Security Notes

**⚠️ IMPORTANT**: The current implementation uses **plain text passwords** for testing only!

**Never use this in production!**

For production, use bcrypt:
```python
import bcrypt

# Hash password when creating user
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

# Verify password during login
if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
    # Login successful
```

---

## ✅ Summary

- ✅ Complete authentication system implemented
- ✅ Backend: 3 auth endpoints + session management
- ✅ Frontend: Auth context + protected routes
- ✅ UI: Beautiful login page + logout button
- ✅ 3 test accounts available
- ✅ 24-hour session tokens
- ✅ Automatic redirect logic
- ✅ Ready for testing and development

**Ready to use!** 🚀

Just login with any of the test credentials above and start exploring the NBA Workshop dashboard!
