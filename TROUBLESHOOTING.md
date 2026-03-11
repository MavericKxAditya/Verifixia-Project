# Firebase & API Quick Troubleshooting Guide

## Quick Diagnosis

Run these commands to identify issues:

### 1. Check Backend is Running
```bash
# Test backend availability
curl http://localhost:3001/api/health

# Expected: {"status": "healthy", "firebase_enabled": true/false, ...}
# If fails: Backend not running - start with: python Backend/app.py
```

### 2. Check Firebase Configuration
```bash
# Check backend firebase status
python -c "from firebase_service import FirebaseService; f=FirebaseService(); print('Firebase ENABLED' if f.enabled else 'Firebase DISABLED')"

# If DISABLED: Check Backend/.env for FIREBASE_CREDENTIALS_PATH or FIREBASE_CREDENTIALS_JSON
```

### 3. Check Frontend Configuration
```bash
# List Firebase env variables
grep VITE_FIREBASE Frontend/.env

# Should show 8 variables, none empty
```

### 4. Check CORS
```bash
# Test CORS headers
curl -i http://localhost:3001/api/logs | grep -i access-control

# Expected: access-control-allow-origin: http://localhost:5173 (or *)
```

---

## Common Errors & Solutions

### ❌ "firebase-admin not installed"

**Error Message:**
```
ModuleNotFoundError: No module named 'firebase_admin'
ImportError: cannot import name 'credentials' from 'firebase_admin'
```

**Solution:**
```bash
cd Backend
pip install firebase-admin==7.1.0
# Verify
python -c "import firebase_admin; print('✓ OK')"
```

---

### ❌ "FIREBASE_CREDENTIALS_PATH=firebase-key.json (Line: X, Error: FileNotFoundError)"

**Error Message:**
```
Failed to initialize Firebase: [Errno 2] No such file or directory: 'firebase-key.json'
```

**Solution:**

Option A: File-based credentials
```bash
# 1. Download service account key
#    Go to Firebase Console → Project Settings → Service Accounts
#    Click "Generate New Private Key"
# 2. Save to Backend/firebase-key.json
# 3. Verify file exists:
ls -la Backend/firebase-key.json

# 4. Ensure Backend/.env has:
echo "FIREBASE_CREDENTIALS_PATH=firebase-key.json" >> Backend/.env
```

Option B: Environment variable (CI/CD)
```bash
# If file can't be used, convert to env var:
# 1. Read the entire JSON file
cat Backend/firebase-key.json

# 2. Copy output and paste into Backend/.env:
FIREBASE_CREDENTIALS_JSON={"type":"service_account","project_id":"..."}

# 3. Comment out file path:
# FIREBASE_CREDENTIALS_PATH=firebase-key.json
```

---

### ❌ "CORS Error: Access-Control-Allow-Origin"

**Error Message:**
```
Access to XMLHttpRequest at 'http://localhost:3001/api/upload' 
from origin 'http://localhost:5173' has been blocked by CORS policy:
Response to preflight request doesn't have required header.
```

**Solution:**

1. **Check Backend .env:**
```bash
grep CORS_ORIGINS Backend/.env

# Should include your frontend URL:
CORS_ORIGINS=http://localhost:5173,http://localhost:8085
```

2. **Restart Backend:**
```bash
# Kill old process
pkill -f "python Backend/app.py"

# Restart
python Backend/app.py
```

3. **Clear Browser Cache:**
```
Ctrl+Shift+Delete → Clear all cookies and cache
Then reload http://localhost:5173
```

---

### ❌ "Connection Refused: port 3001"

**Error Message:**
```
Backend error: Failed to fetch
fetch failed to connect to http://localhost:3001/api/logs
Connection refused
```

**Solution:**

1. **Check if backend is running:**
```bash
curl http://localhost:3001/api/health
# If fails, start backend:
python Backend/app.py
```

2. **Check port is correct:**
```bash
# Verify port 3001 in use
netstat -an | grep 3001

# If not running, check for conflicts
netstat -an | grep :3001
```

3. **Check Frontend .env:**
```bash
grep VITE_API_BASE_URL Frontend/.env
# Should be: VITE_API_BASE_URL=http://localhost:3001
```

---

### ❌ "Firebase not configured" on Frontend

**Error Message:**
```
Firebase configuration missing
Error: Firebase config incomplete, please check .env
```

**Solution:**

1. **Verify Frontend .env exists:**
```bash
ls Frontend/.env
# If not: cp Frontend/.env.example Frontend/.env
```

2. **Check all Firebase variables are set:**
```bash
grep -c VITE_FIREBASE Frontend/.env
# Should output: 8

# Check each one:
grep VITE_FIREBASE Frontend/.env | grep -v "="
# Should see NO empty lines
```

3. **Fill in missing variables:**
```bash
# Get from Firebase Console:
# Settings (gear icon) → Project Settings → Your Apps → Web app config

# Edit Frontend/.env and fill in:
VITE_FIREBASE_API_KEY=AIzaSy...
VITE_FIREBASE_AUTH_DOMAIN=project.firebaseapp.com
# ... etc
```

4. **Restart Vite dev server:**
```bash
cd Frontend
npm run dev
# Hard refresh browser: Ctrl+Shift+R
```

---

### ❌ "Token verification failed"

**Error Message:**
```
Token verification failed: Could not verify token
401 Unauthorized
```

**Solution:**

1. **Check Firebase SDK version match:**
```bash
# Backend
pip show firebase-admin | grep Version

# Should be: 7.1.0 (or close to frontend version)
```

2. **Verify token is being sent:**
```bash
# Check browser DevTools → Network
# Look at request headers for Authorization: Bearer <token>
```

3. **Check token isn't expired:**
```javascript
// In browser console:
firebase.auth().currentUser.getIdToken().then(token => console.log(token))
// Copy token and decode at jwt.io to check exp time
```

---

### ❌ "Firestore write failed"

**Error Message:**
```
Error saving forensic log to Firebase: Failed to write to Firestore
```

**Solution:**

1. **Check Firestore Rules are in Test Mode (dev):**
```
Firebase Console → Firestore Database → Rules
Should show: allow read, write: if true;
```

2. **Check Firestore is enabled:**
```
Firebase Console → Build → Firestore Database
Should show: "✓ Active"
```

3. **Verify collection exists:**
```
Firebase Console → Firestore Database → Collections
Should have: "forensic_logs" and "users" collections (or will auto-create)
```

4. **Check database location matches:**
```bash
# In firebase_service.py, verify:
self._firestore = firestore.client()  # Uses default region from service account
```

---

### ❌ "ModuleNotFoundError: No module named 'Pillow'"

**Error Message:**
```
ModuleNotFoundError: No module named 'PIL'
```

**Solution:**
```bash
pip install Pillow==12.1.0
```

---

### ❌ "ModuleNotFoundError: No module named 'torch'"

**Error Message:**
```
ModuleNotFoundError: No module named 'torch'
ImportError: torch not available
```

**Solution:**

This is normal if PyTorch isn't needed. The app falls back to scikit-learn or heuristics.

To install PyTorch:
```bash
# CPU version (recommended for development)
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

# Or use pre-installed GPU if available
# Check: python -c "import torch; print(torch.cuda.is_available())"
```

---

### ❌ "Database Connection Error"

**Error Message:**
```
psycopg.OperationalError: could not connect to server
DATABASE_URL not configured
```

**Solution:**

1. **Check Backend .env has DATABASE_URL:**
```bash
grep DATABASE_URL Backend/.env

# Should be:
DATABASE_URL=postgresql://user:pass@host:port/dbname
```

2. **For development (optional):**
If using Neon PostgreSQL, copy NETLIFY_DATABASE_URL:
```bash
# In Backend/.env:
DATABASE_URL=$NETLIFY_DATABASE_URL

# Or manually set for local PostgreSQL:
DATABASE_URL=postgresql://postgres:password@localhost:5432/verifixia
```

3. **Test connection:**
```bash
python neon_db.py
# If works: should print "✓ Tables created successfully"
```

---

### ❌ "No module named 'dotenv'"

**Error Message:**
```
ModuleNotFoundError: No module named 'dotenv'
```

**Solution:**
```bash
pip install python-dotenv==1.2.1
```

---

## API Test Commands

### Test Detection Upload
```bash
# 1. Get any image file
# 2. Run:
curl -X POST http://localhost:3001/api/upload \
  -F "image=@/path/to/image.jpg"

# Expected response:
# {
#   "prediction": "Fake" or "Real",
#   "confidence": 85.5,
#   "id": "uuid-xxx",
#   ...
# }
```

### Fetch Detection Logs
```bash
curl http://localhost:3001/api/logs

# Expected:
# {
#   "items": [...],
#   "total": 5,
#   "page": 1,
#   "page_size": 50
# }
```

### Delete Specific Log
```bash
curl -X DELETE http://localhost:3001/api/logs/LOG_ID_HERE

# Expected: {"deleted": 1}
```

### Clear All Logs
```bash
curl -X DELETE http://localhost:3001/api/logs

# Expected: {"deleted": 5}
```

---

## Enable Debug Logging

### Backend
```bash
# Set Flask debug mode
FLASK_DEBUG=true python Backend/app.py

# Shows detailed error traces and auto-reloading
```

### Frontend
```bash
# In browser console:
localStorage.setItem('debug', 'verifixia:*')

# Reload page to see detailed logs
```

### Firebase
```python
# In Backend/firebase_service.py, add:
import logging
logging.getLogger('firebase_admin').setLevel(logging.DEBUG)
```

---

## Quick Start Script

Save as `quick_verify.sh`:

```bash
#!/bin/bash
set -e

echo "=== Verifixia Quick Verification ==="
echo ""

# Check Python
echo "1. Python version..."
python --version

# Check Firebase Admin
echo "2. Firebase Admin SDK..."
python -c "import firebase_admin; print('✓ Installed')"

# Check if .env exists
echo "3. Backend configuration..."
if [ -f Backend/.env ]; then
  echo "✓ Backend/.env exists"
else
  echo "⚠ Backend/.env missing - copy from Backend/.env.example"
fi

# Check Firebase credentials
echo "4. Firebase credentials..."
if grep -q "FIREBASE_CREDENTIALS" Backend/.env; then
  echo "✓ Firebase credentials configured"
else
  echo "✗ Firebase credentials missing in Backend/.env"
fi

# Try to start backend (timeout after 5 seconds)
echo "5. Backend connectivity..."
timeout 5 python Backend/app.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
sleep 3

if curl -s http://localhost:3001/api/health > /dev/null 2>&1; then
  echo "✓ Backend responding"
else
  echo "✗ Backend not responding"
  cat /tmp/backend.log
fi

kill $BACKEND_PID 2>/dev/null || true

# Check Frontend
echo "6. Frontend configuration..."
if grep -q "VITE_FIREBASE_API_KEY" Frontend/.env; then
  echo "✓ Frontend/.env configured"
else
  echo "⚠ Frontend/.env missing - copy from Frontend/.env.example"
fi

echo ""
echo "=== Verification Complete ==="
echo "Next steps:"
echo "1. Start Backend:  python Backend/app.py"
echo "2. Start Frontend: cd Frontend && npm run dev"
echo "3. Open browser:   http://localhost:5173"
```

Run with: `bash quick_verify.sh`

---

## When All Else Fails

### Nuclear Option: Reset Everything
```bash
# Backend
cd Backend
rm firebase-key.json  2>/dev/null || true
rm -rf __pycache__ .pytest_cache 2>/dev/null || true
cp .env.example .env
# Edit Backend/.env manually

# Frontend
cd ../Frontend
rm -rf node_modules package-lock.json
npm install
cp .env.example .env
# Edit Frontend/.env manually

# Restart
python Backend/app.py &  # Terminal 1
cd Frontend && npm run dev  # Terminal 2
```

### Get Help
1. Check error in browser DevTools (F12)
2. Check Backend logs: tail last 50 lines
3. Check Firebase Console for auth/database errors
4. Run verification script: `bash verify.sh`
5. Read FIREBASE_SETUP.md for detailed setup

---

## Contact Support
For issues:
- Firebase Docs: https://firebase.google.com/docs
- Flask Docs: https://flask.palletsprojects.com
- React Docs: https://react.dev
- Firebase Console: https://console.firebase.google.com

---

## Known Issues

### ⚠️ PyTorch Takes Time to Download (First Run)
- First detection might be slow (downloading model)
- Subsequent detections are fast
- See Backend logs for progress

### ⚠️ Firestore Test Mode is Insecure
- For development only
- Must update rules before production (see FIREBASE_SETUP.md)

### ⚠️ Bearer Tokens Expire
- Firebase tokens last 1 hour
- Automatically refreshed by Firebase SDK
- Manual refresh: `firebase.auth().currentUser.getIdToken(true)`

---

## Frequently Asked Questions

**Q: Why can't I see my logs?**
A: Check Firebase is enabled (`/api/health`), Firestore has "forensic_logs" collection, and database rules allow read access.

**Q: Why is upload slow?**
A: Model inference takes 1-3 seconds. Check `/api/health` for `model_loaded: true`.

**Q: Can I run without Firebase?**
A: Yes! App falls back to local PostgreSQL for logs. Firebase is optional for auth.

**Q: What database should I use?**
A: For development: Local PostgreSQL. For production: Neon (easy setup with Netlify).

**Q: How do I deploy this?**
A: Backend to Heroku/Railway, Frontend to Netlify, Firebase Console stays as-is with rules updated.

---

Last Updated: 2025-03-11
