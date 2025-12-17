Minimal frontend demo (no build)

This is a tiny static demo that calls the backend API at http://localhost:8000.

How to run:
1. Start the backend (from `backend/`):

```powershell
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

2. Serve the `frontend/` folder on port 3000 to match backend CORS (the backend allows `http://localhost:3000` by default):

```powershell
# from backend/frontend
python -m http.server 3000
# then open http://localhost:3000 in your browser
```

3. Use the UI to register, login and list transactions. The demo stores the access token in localStorage.

Notes:
- This is a minimal demo for development. For a real frontend use a framework (React/Vite) and store refresh tokens in secure HttpOnly cookies.
- If you prefer a different port, update `app/main.py` CORS `origins` list or run the static server on `3000`.
