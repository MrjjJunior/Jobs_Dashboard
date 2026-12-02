"""
Runner script for the Python backend.
Usage:
    python run_backend.py
"""
import uvicorn
import os

if __name__ == "__main__":
    port= int(os.environ.get("PORT", 8000))
    print("Starting Jobs Dashboard Python Backend at http://127.0.0.1:8000 ...")
    print("API Documentation available at: http://127.0.0.1:8000/docs")
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=True)
