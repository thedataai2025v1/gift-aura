import logging
import sys
from datetime import datetime, timezone
from pathlib import Path

LOGS_DIR = Path(__file__).resolve().parents[2] / "logs"
_SESSION_STARTED_AT = datetime.now(timezone.utc)

_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)s | request_id=%(request_id)s | %(message)s"


class _DefaultRequestId(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = "-"
        return True


def session_log_file() -> Path:
    stamp = _SESSION_STARTED_AT.strftime("%Y%m%d_%H%M%S")
    return LOGS_DIR / f"giftaura_{stamp}.log"


def configure_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    if root.handlers:
        return

    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(fmt=_FORMAT)
    request_id_filter = _DefaultRequestId()

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(request_id_filter)

    file_handler = logging.FileHandler(session_log_file(), encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.addFilter(request_id_filter)

    root.addHandler(console_handler)
    root.addHandler(file_handler)
    root.setLevel(level)

    logging.getLogger("giftaura").info(
        "Logging session started, writing to %s", session_log_file()
    )
