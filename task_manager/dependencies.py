from fastapi import Depends,HTTPException
from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from auth import verify_token

security = HTTPBearer()
def get_current_user(credentials:HTTPAuthorizationCredentials=Depends(security)):
    return verify_token(credentials.credentials)
def admin_only(user=Depends(get_current_user)):
    if user.get("role") != "admin":
        return HTTPException(status_code=403, detail = "admin_only")
    return user