# Training Log

Upload Garmin Connect run exports and see weekly mileage and pace trends on a dashboard.

## Run the backend

From the `backend` folder (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000. Check http://127.0.0.1:8000/health, or open http://127.0.0.1:8000/docs for the interactive API docs.

## Run the tests

From the `backend` folder, with the virtual environment activated:

```powershell
pytest
```
