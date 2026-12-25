from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class ApiError(HTTPException):
    def __init__(self, status_code: int, code: str, message: str, details=None):
        super().__init__(status_code=status_code, detail={"code": code, "message": message, "details": details or []})


def error_payload(request: Request, status_code: int, code: str, message: str, details=None):
    return {
        "error": {
            "code": code,
            "message": message,
            "details": details or [],
            "request_id": request.headers.get("x-request-id", ""),
        }
    }


async def http_exception_handler(request: Request, exc: HTTPException):
    if isinstance(exc.detail, dict) and "code" in exc.detail:
        body = error_payload(request, exc.status_code, exc.detail["code"], exc.detail["message"], exc.detail.get("details"))
    else:
        body = error_payload(request, exc.status_code, "INTERNAL_ERROR", str(exc.detail))
    return JSONResponse(status_code=exc.status_code, content=body)
