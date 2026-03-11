# Quick Start - Firebase & API Integration ⚡

## 🎬 Get Running in 5 Minutes

### 1️⃣ Clone/Setup Backend Credentials (2 min)

```bash
# From project root:
cd Backend

# Copy example config
cp .env.example .env

# Add Firebase credentials to Backend/.env:
# Option A: File path (if you have firebase-key.json)
echo "FIREBASE_CREDENTIALS_PATH=firebase-key.json" >> .env

# Option B: Inline JSON (paste from Firebase Console)
# FIREBASE_CREDENTIALS_JSON={entire-json-here}
```

**Get Firebase credentials:**
1. Go to https://console.firebase.google.com
2. Select your project
3. Settings (gear) → Service Accounts
4. Click "Generate New Private Key"
5. Save as `Backend/firebase-key.json`

### 2️⃣ Setup Frontend (1 min)

```bash
cd Frontend
cp .env.example .env

# Note: Don't edit .env yet - just copy
# (We'll need values from Firebase Console)
```

**Get Firebase config:**
1. https://console.firebase.google.com
2. Project Settings → Your Apps → Web app
3. Copy ALL values to `Frontend/.env`:
   - VITE_FIREBASE_API_KEY
   - VITE_FIREBASE_AUTH_DOMAIN
   - VITE_FIREBASE_PROJECT_ID
   - VITE_FIREBASE_STORAGE_BUCKET
   - VITE_FIREBASE_MESSAGING_SENDER_ID
   - VITE_FIREBASE_APP_ID
   - VITE_FIREBASE_MEASUREMENT_ID
   - VITE_FIREBASE_DATABASE_URL

### 3️⃣ Install Dependencies (1 min)

```bash
# Backend
cd Backend
pip install -r requirements.txt

# Frontend
cd Frontend
npm install
```

### 4️⃣ Start Services

**Terminal 1 - Backend:**
```bash
cd Backend
python app.py
# Expected: * Running on http://0.0.0.0:3001
```

**Terminal 2 - Frontend:**
```bash
cd Frontend
npm run dev
# Expected: Local: http://localhost:5173
```

### 5️⃣ Test Integration

1. Open http://localhost:5173 in browser
2. Go to Dashboard
3. Upload an image
4. See detection result ✅

---

## ✅ Verify It's Working

### Quick Checks

```bash
# Backend health
curl http://localhost:3001/api/health

# Should show:
# {"status": "healthy", "firebase_enabled": true/false, ...}

# Test upload
curl -X POST http://localhost:3001/api/upload \
  -F "image=@test-image.jpg"

# Fetch logs
curl http://localhost:3001/api/logs
```

### In Browser Console
```javascript
// Check Firebase is loaded
firebase.apps.length > 0  // Should be true

// Check current user
firebase.auth().currentUser  // Updates after login
```

---

## ❌ Common Issues & Fixes

### "Firebase not initialized"
```bash
# Check .env exists
ls Backend/.env

# Verify credentials
grep FIREBASE Backend/.env | head -1
# Should show FIREBASE_CREDENTIALS_PATH or FIREBASE_CREDENTIALS_JSON
```

### "CORS Error"
```bash
# Check CORS_ORIGINS in Backend/.env
grep CORS_ORIGINS Backend/.env
# Should include: http://localhost:5173
```

### "Cannot connect to localhost:3001"
```bash
# Check backend is running
curl http://localhost:3001/api/health

# If fails, restart:
# Kill: pkill -f "python app.py"
# Start: python Backend/app.py
```

### "Firebase config incomplete"
```bash
# Count variables in Frontend/.env
grep VITE_FIREBASE Frontend/.env | wc -l
# Should be 8

# Check none are empty
grep "=$" Frontend/.env
# Should show nothing
```

---

## 📚 Full Documentation

- **Detailed Setup:** Read `FIREBASE_SETUP.md`
- **Troubleshooting:** Read `TROUBLESHOOTING.md`
- **Version Check:** Read `COMPATIBILITY_CHECKLIST.md`
- **All Changes:** Read `FIXES_APPLIED.md`

---

## 🎯 Next Steps

### Development
- ✅ Backend running on 3001
- ✅ Frontend running on 5173
- ✅ Test upload/detection
- ✅ Check Firestore in Firebase Console

### Before Production
- [ ] Update Firestore Rules (see FIREBASE_SETUP.md Part 5)
- [ ] Set strong SECRET_KEY
- [ ] Use Neon PostgreSQL (not local)
- [ ] Test with production Firebase credentials
- [ ] Set FLASK_DEBUG=false

---

## 🆘 Still Having Issues?

1. **Check Backend logs:**
   ```bash
   tail -f Backend/detection_logs.jsonl
   ```

2. **Check Browser console (F12):**
   - Network tab: Check API calls
   - Console: Check JavaScript errors

3. **Run full verification:**
   ```bash
   # See COMPATIBILITY_CHECKLIST.md section 13
   bash verify.sh
   ```

4. **Read detailed troubleshooting:**
   - See `TROUBLESHOOTING.md` for 12+ specific issues

---

## 📞 Support

| Issue | Resource |
|-------|----------|
| Firebase setup | https://firebase.google.com/docs |
| Flask errors | https://flask.palletsprojects.com |
| React errors | https://react.dev |
| Integration | See `FIREBASE_SETUP.md` |
| Errors | See `TROUBLESHOOTING.md` |

---

## ⏱️ Time Estimates

| Step | Time |
|------|------|
| Setup credentials | 5 min |
| Install dependencies | 3 min |
| Start services | 1 min |
| Test integration | 2 min |
| **Total** | **11 min** |

---

**You're ready to go! 🚀**

Next: Upload an image on Dashboard to test everything.

For issues, see `TROUBLESHOOTING.md` or `FIREBASE_SETUP.md`
