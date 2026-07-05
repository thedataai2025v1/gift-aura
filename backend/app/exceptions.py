class AppError(Exception):
    """Base class for domain errors mapped to a consistent API error shape."""

    status_code: int = 400
    code: str = "app_error"

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details
        super().__init__(message)


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ValidationError(AppError):
    status_code = 422
    code = "validation_error"


class UnauthorizedError(AppError):
    status_code = 401
    code = "unauthorized"


class ForbiddenError(AppError):
    status_code = 403
    code = "forbidden"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"


class InsufficientStockError(AppError):
    status_code = 409
    code = "insufficient_stock"


class PaymentError(AppError):
    status_code = 402
    code = "payment_error"
