from app.config import Settings
from app.persistence.db import Store
from app.modelpassport.passport import verify

if __name__ == "__main__":
    result = verify(Store(Settings()), tamper=True)
    print(result)
    raise SystemExit(0 if not result["valid"] else 1)
