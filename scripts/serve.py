import os
import uvicorn
from scripts.setup import setup

if __name__ == "__main__":
    setup(os.getenv("DATA_DIR", "data"))
    uvicorn.run("app.main:app", host=os.getenv("BIND_HOST", "127.0.0.1"),
                port=int(os.getenv("API_PORT", "8000")), access_log=False)
