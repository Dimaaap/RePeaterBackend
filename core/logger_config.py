import json
import logging
import logging.config
import re
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
TOKEN = re.compile(r"bot\d+:[\w-]+")

RESERVED = set(vars(logging.makeLogRecord({}))) | {"message", "asctime", "taskName", "color_message"}


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {
            "timestamp": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        data.update({k: v for k, v in vars(record).items() if k not in RESERVED})

        if record.exc_info:
            data["exception"] = self.formatException(record.exc_info)
        if record.stack_info:
            data["stack"] = self.formatStack(record.stack_info)

        return TOKEN.sub("bot<hidden>", json.dumps(data, ensure_ascii=False, default=str))


def below_info(record: logging.LogRecord) -> bool:
    return record.levelno < logging.INFO


def _file_handler(filename: str) -> dict:
    return {
        "class": "logging.handlers.RotatingFileHandler",
        "filename": str(LOG_DIR / filename),
        "maxBytes": 5 * 1024 * 1024,
        "backupCount": 5,
        "encoding": "utf-8",
        "formatter": "json",
    }


def _apply(handlers: dict, loggers: dict) -> None:
    LOG_DIR.mkdir(exist_ok=True)
    logging.config.dictConfig({
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {"json": {"()": JsonFormatter}},
        "filters": {"below_info": {"()": lambda: below_info}},
        "handlers": handlers,
        "loggers": loggers,
        "root": {"level": "INFO", "handlers": list(handlers)}
    })


def setup_bot_logging() -> None:
    _apply(
        handlers={"file": _file_handler("bot.log")},
        loggers={"httpx": {"level": "WARNING"}}
    )


def setup_site_logging(sql_echo: bool = False) -> None:
    loggers = {name: {"level": "INFO", "handlers": [], "propagate": True}
               for name in ("uvicorn", "uvicorn.error", "uvicorn.access")}
    loggers["sqlalchemy.engine"] = {"level": "INFO" if sql_echo else "WARNING"}

    _apply(
        handlers={
            "console": {
                "class": "logging.StreamHandler",
                "level": "ERROR",
                "formatter": "json",
            },
            "file": {**_file_handler("site.log"), "filters": ["below_info"]},
        },
        loggers=loggers,
    )