from fastapi import FastAPI

app = FastAPI(title="Training Log")


@app.get("/health")
def health():
    return {"status": "ok"}
