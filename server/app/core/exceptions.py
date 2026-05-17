"""
Kelola.AI — Custom Exception Classes
========================================
Exceptions standar untuk seluruh API Kelola.AI.

📚 KENAPA CUSTOM EXCEPTIONS:
Tanpa ini, error response tidak konsisten:
  - Kadang return {"detail": "..."} (FastAPI default)
  - Kadang return {"message": "..."} (custom)
  - Kadang return string biasa

Dengan custom exceptions, SEMUA error punya format yang sama:
{
    "error": {
        "code": "RESOURCE_NOT_FOUND",
        "message": "Transaction with id 'xxx' not found",
        "field": null
    }
}

🔧 CARA PAKAI:
```python
from app.core.exceptions import NotFoundError, ConflictError

# Di service layer:
raise NotFoundError("Transaction", transaction_id)
raise ConflictError("Inventory already initialized for this product")
```
"""


class AppError(Exception):
    """
    Base exception untuk semua custom errors Kelola.AI.
    
    📚 Semua error punya:
    - code: string identifier (e.g., "RESOURCE_NOT_FOUND")
    - message: human-readable description
    - status_code: HTTP status code
    - field: optional field name (untuk validation errors)
    """
    
    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        status_code: int = 500,
        field: str | None = None,
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.field = field
        super().__init__(self.message)


class NotFoundError(AppError):
    """
    Resource tidak ditemukan (404).
    
    📚 KAPAN PAKAI:
    - GET /transactions/{id} tapi id tidak ada
    - Atau id ada tapi milik business lain (jangan expose!)
    
    Contoh: raise NotFoundError("Transaction", "abc-123")
    """
    
    def __init__(self, resource: str, resource_id: str | None = None):
        msg = f"{resource} not found"
        if resource_id:
            msg = f"{resource} with id '{resource_id}' not found"
        super().__init__(
            message=msg,
            code="RESOURCE_NOT_FOUND",
            status_code=404,
        )


class ForbiddenError(AppError):
    """
    User tidak punya akses (403).
    
    📚 KAPAN PAKAI:
    - User coba akses resource milik business lain
    - User dengan role "staff" coba delete transaction (hanya owner bisa)
    """
    
    def __init__(self, message: str = "You do not have permission to perform this action"):
        super().__init__(
            message=message,
            code="FORBIDDEN",
            status_code=403,
        )


class ConflictError(AppError):
    """
    Konflik data (409).
    
    📚 KAPAN PAKAI:
    - Coba initialize inventory untuk product yang sudah punya inventory
    - Duplicate entry (e.g., email sudah terdaftar)
    """
    
    def __init__(self, message: str):
        super().__init__(
            message=message,
            code="CONFLICT",
            status_code=409,
        )


class ValidationError(AppError):
    """
    Input tidak valid secara business logic (422).
    
    📚 PERBEDAAN DARI PYDANTIC VALIDATION:
    - Pydantic: validasi FORMAT (tipe data, required fields)
    - Custom ValidationError: validasi BUSINESS RULE
    
    Contoh: "Stock adjustment would result in negative quantity"
    """
    
    def __init__(self, message: str, field: str | None = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=422,
            field=field,
        )


class InsufficientStockError(ValidationError):
    """
    Stok tidak cukup untuk adjustment (422).
    
    📚 KAPAN PAKAI:
    - adjust_stock(type="out", qty=100) tapi stok cuma 50
    - Phase 03 (Inventory API)
    """
    
    def __init__(self, current: float, requested: float):
        super().__init__(
            message=f"Insufficient stock: current={current}, requested={requested}",
            field="quantity",
        )
        self.code = "INSUFFICIENT_STOCK"
