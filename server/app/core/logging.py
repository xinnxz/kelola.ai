"""
Kelola.AI — Structured Logging Configuration
================================================
Setup logging yang terstruktur untuk development dan production.

📚 PENJELASAN:
- Development: log berwarna, mudah dibaca manusia
- Production: log format JSON, mudah di-parse tools (Sentry, CloudWatch, etc.)

🔧 CARA PAKAI:
```python
from app.core.logging import get_logger

logger = get_logger(__name__)
logger.info("Transaction created", transaction_id=str(trx.id), amount=150000)
```

Output (development):
  2026-05-17 10:00:00 [info] Transaction created  transaction_id=abc-123 amount=150000

Output (production JSON):
  {"event": "Transaction created", "transaction_id": "abc-123", "amount": 150000, "timestamp": "..."}
"""

import logging
import sys
from typing import Any

import structlog
from app.core.config import get_settings


def setup_logging() -> None:
    """
    Konfigurasi logging untuk seluruh aplikasi.
    Panggil ini SEKALI saat app startup (di main.py).
    """
    settings = get_settings()
    
    # Log level: DEBUG saat development, INFO saat production
    log_level = logging.DEBUG if settings.DEBUG else logging.INFO
    
    # ─── Shared processors (dipakai dev & prod) ────────────
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]
    
    if settings.DEBUG:
        # Development: colorful, human-readable
        renderer = structlog.dev.ConsoleRenderer(colors=True)
    else:
        # Production: JSON format untuk log aggregation tools
        renderer = structlog.processors.JSONRenderer()
    
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    
    # ─── Configure stdlib logging ─────────────────────────
    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            renderer,
        ],
    )
    
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)
    
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)
    
    # Reduce noise dari library logs
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.INFO if settings.DEBUG else logging.WARNING
    )


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Get a structured logger instance.
    
    📚 CARA PAKAI:
    ```python
    logger = get_logger(__name__)
    logger.info("user.login", user_id="abc", ip="1.2.3.4")
    logger.warning("stock.low", product_id="xyz", quantity=3)
    logger.error("payment.failed", error="timeout", amount=50000)
    ```
    """
    return structlog.get_logger(name)
