from fastapi import HTTPException, status


class AppException(HTTPException):
    """Consistent structured error response matching {"detail": {"code": ..., "message": ...}}."""

    def __init__(self, status_code: int, code: str, message: str) -> None:
        super().__init__(
            status_code=status_code,
            detail={"code": code, "message": message},
        )


def bad_request(code: str, message: str) -> AppException:
    return AppException(status.HTTP_400_BAD_REQUEST, code, message)


def unauthorized(message: str = "Invalid or missing authentication credentials.") -> AppException:
    return AppException(status.HTTP_401_UNAUTHORIZED, "UNAUTHORIZED", message)


def forbidden(message: str = "You do not have permission to perform this action.") -> AppException:
    return AppException(status.HTTP_403_FORBIDDEN, "FORBIDDEN", message)


def not_found(code: str, message: str) -> AppException:
    return AppException(status.HTTP_404_NOT_FOUND, code, message)


def conflict(code: str, message: str) -> AppException:
    return AppException(status.HTTP_409_CONFLICT, code, message)
