# FIX: Python Not Found Error

## 🚨 Problem
```
Python was not found; run without arguments to install from the Microsoft Store
```

## ✅ Quick Solution

You have Python installed (we know this from your test), but Windows can't find it because it's not in your PATH.

---

## 🎯 **FASTEST FIX - Use the Custom Script**

I created a script with YOUR exact Python path:

```cmd
cd D:\My-Documents\Cibus\Cibus\scripts
SETUP-NOW.bat
```

**This script uses:**
`C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe`

**Just double-click it!** It will work without needing to fix PATH.

---

## Alternative: Manual Setup with Full Path

Since your Python isn't in PATH, use the **full path** to Python:

```cmd
cd D:\My-Documents\Cibus\Cibus\scripts

REM Use full path to create venv
C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe -m venv venv

REM Activate venv
venv\Scripts\activate.bat

REM Now pip works
pip install -r requirements.txt

REM Test
python dns_migration.py --help
```

---

## Permanent Fix: Add Python to PATH

To make `python` command work everywhere:

### **Option 1: Reinstall Python (Recommended)**

1. Download Python from: https://www.python.org/downloads/
2. Run installer
3. ✅ **IMPORTANT:** Check "Add Python to PATH"
4. Click Install

### **Option 2: Add to PATH Manually**

1. Press `Windows + X` → System
2. Click "Advanced system settings"
3. Click "Environment Variables"
4. Under "User variables", select "Path"
5. Click "Edit"
6. Click "New"
7. Add: `C:\Users\s35461\AppData\Local\Programs\Python\Python310`
8. Click "New" again
9. Add: `C:\Users\s35461\AppData\Local\Programs\Python\Python310\Scripts`
10. Click OK on all windows
11. **Close and reopen your terminal**

### **Option 3: Disable Windows Store Python Alias**

1. Open Settings
2. Go to: Apps → Apps & features → App execution aliases
3. Find "python.exe" and "python3.exe"
4. Turn OFF both toggles
5. Restart terminal

---

## 🚀 Recommended Actions (Choose One)

### **Quick Solution (Works Now - 2 min)**
```cmd
cd D:\My-Documents\Cibus\Cibus\scripts
SETUP-NOW.bat
```
✅ Uses your exact Python path  
✅ No PATH changes needed  
✅ Works immediately

### **Proper Solution (Better Long-term - 5 min)**
1. Add Python to PATH (see Option 2 above)
2. Close and reopen PowerShell
3. Run: `python --version` (should work now)
4. Run original setup script: `setup-venv.bat`

---

## 📊 After Running SETUP-NOW.bat

You should see:

```
================================================
Python Virtual Environment Setup
================================================

Using Python: C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe
Python 3.10.x

[1/3] Creating virtual environment...
✓ Created

[2/3] Activating virtual environment...

[3/3] Installing dependencies...
✓ Installed

================================================
Setup Complete!
================================================

Testing DNS migration script...
usage: dns_migration.py [-h] --inventory INVENTORY ...

✓ Success! Virtual environment is ready.
```

Then test the solution:
```cmd
cd D:\My-Documents\Cibus\Cibus
C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe test-solution.py --skip-docker
```

---

## 🎓 Understanding the Issue

**What happened:**
1. Python IS installed on your computer
2. But Windows doesn't know where to find it (not in PATH)
3. Windows shows the Store placeholder instead

**The fix:**
- Use the full path to Python.exe
- OR add Python to your PATH environment variable

---

## ✅ Verification

After running `SETUP-NOW.bat`, verify:

```cmd
cd D:\My-Documents\Cibus\Cibus\scripts

REM Activate venv
venv\Scripts\activate.bat

REM Should show (venv) in prompt
REM Test Python works
python --version

REM Test pip works
pip --version

REM Test the DNS script
python dns_migration.py --help
```

All should work! ✅

---

## 🆘 If SETUP-NOW.bat Doesn't Work

The Python path might be different. Find your actual path:

```powershell
# In PowerShell
Get-Command python -ErrorAction SilentlyContinue | Select-Object Source
```

Or check these locations manually:
- `C:\Users\s35461\AppData\Local\Programs\Python\Python310\python.exe`
- `C:\Users\s35461\AppData\Local\Programs\Python\Python311\python.exe`
- `C:\Program Files\Python310\python.exe`
- `C:\Python310\python.exe`

Once you find it, update `SETUP-NOW.bat` line 14:
```batch
set PYTHON_PATH=YOUR_ACTUAL_PYTHON_PATH_HERE
```

---

**TL;DR: Run `SETUP-NOW.bat` - it uses your exact Python path!** 🎉
