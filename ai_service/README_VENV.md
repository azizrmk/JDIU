# Python Virtual Environment Setup

## Problem
You were trying to activate `.env` but your virtual environment is actually in the `venv` folder.

## Solution

### Option 1: Use the Batch File (Easiest)
1. Double-click `ACTIVATE_VENV.bat` in the `ai_service` folder
2. The virtual environment will activate automatically
3. Run your Python script: `python ai_asistant.py`

### Option 2: Manual Activation
Open Command Prompt in the `ai_service` folder and run:

```cmd
venv\Scripts\activate
```

You should see `(venv)` appear in your prompt instead of `(.env)`.

Then run your script:
```cmd
python ai_asistant.py
```

### Option 3: Recreate Virtual Environment (If Still Having Issues)

If the venv is corrupted, recreate it:

```cmd
# Remove old venv
rmdir /s /q venv

# Create new venv
python -m venv venv

# Activate it
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Quick Commands

**Activate venv:**
```cmd
cd C:\JDIU-APP\ai_service
venv\Scripts\activate
```

**Deactivate venv:**
```cmd
deactivate
```

**Run your AI assistant:**
```cmd
python ai_asistant.py
```

## Common Issues

### "failed to locate pyvenv.cfg"
- You're activating the wrong folder (`.env` instead of `venv`)
- Solution: Use `venv\Scripts\activate` instead

### "python is not recognized"
- Python is not in your PATH
- Solution: Use full path to Python or add Python to PATH

### "No module named 'xyz'"
- Dependencies not installed
- Solution: `pip install -r requirements.txt`

## Checking if venv is Active

When activated correctly, your command prompt should show:
```
(venv) C:\JDIU-APP\ai_service>
```

NOT:
```
(.env) C:\JDIU-APP\ai_service>
```
