
from fastapi import FastAPI
app=FastAPI(title="AI Doc Agent")
@app.get("/health")
def health():
    return {"status":"ok"}
