# Full Python tracebacks were too noisy in the terminal, so errors get logged
# as a single line instead: "ErrorType: message at file.py:42".
import logging
import os
import sys
from pathlib import Path


def _should_use_color() -> bool:
    if os.environ.get("FORCE_COLOR", "").strip().lower() in ("1", "true", "yes"):
        return True
    if getattr(sys.stderr, "isatty", lambda: False)():
        return True
    term = os.environ.get("TERM", "")
    return term in ("xterm", "xterm-256color", "screen", "screen-256color") or term.startswith("xterm") or term.startswith("screen")


def _short_location(tb):
    if tb is None:
        return "?:?"
    frame = tb.tb_frame
    path = frame.f_code.co_filename
    try:
        path = str(Path(path).relative_to(Path.cwd()))
    except ValueError:
        path = Path(path).name
    return f"{path}:{tb.tb_lineno}"


def format_exception_short(exc: BaseException) -> str:
    tb = getattr(exc, "__traceback__", None)
    location = _short_location(tb) if tb else "?:?"
    err_type = type(exc).__name__
    msg = str(exc).strip() or "(no message)"
    # SQLAlchemy errors span several lines, the first one is all we need
    if msg.startswith("(pymysql.err.") or msg.startswith("(psycopg2.") or "Background on this error" in msg:
        msg = msg.split("\n")[0].strip()
    return f"{err_type}: {msg} at {location}"


def _root_message(exc: BaseException) -> str:
    err = exc
    while getattr(err, "__cause__", None) is not None:
        err = err.__cause__
    return str(err).strip()


_RESET = "\033[0m"
_GREEN = "\033[32m"
_YELLOW = "\033[33m"
_RED = "\033[31m"
_BOLD_RED = "\033[1;31m"


def _color_for_level(levelno: int) -> str:
    if levelno >= logging.CRITICAL:
        return _BOLD_RED
    if levelno >= logging.ERROR:
        return _RED
    if levelno >= logging.WARNING:
        return _YELLOW
    if levelno >= logging.INFO:
        return _GREEN
    return _RESET


class ColoredFormatter(logging.Formatter):
    # Library loggers don't pass these fields, and the format string would
    # raise KeyError without them, so fill them in with "-".
    _EXTRA_DEFAULTS = ("currentUser", "ip", "requestId")

    def format(self, record: logging.LogRecord) -> str:
        for key in self._EXTRA_DEFAULTS:
            if not hasattr(record, key):
                setattr(record, key, "-")
        out = super().format(record)
        if _should_use_color():
            out = f"{_color_for_level(record.levelno)}{out}{_RESET}"
        return out


class MinimalTracebackFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        out = super().format(record)
        if _should_use_color():
            color = _color_for_level(record.levelno)
            out = f"{color}{out}{_RESET}"
        return out

    def formatException(self, exc_info):
        if exc_info and exc_info[0] and exc_info[1]:
            exc = exc_info[1]
            tb = exc_info[2]
            location = _short_location(tb) if tb else "?:?"
            err_type = type(exc).__name__
            msg = _root_message(exc) or str(exc)
            return f"  {err_type}: {msg} at {location}"
        return super().formatException(exc_info)


UVICORN_LOG_FORMAT = "%(asctime)s %(levelname)s %(filename)s:%(lineno)d %(message)s"
UVICORN_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"


class ColoredDetailedFormatter(MinimalTracebackFormatter):
    def __init__(self, fmt=UVICORN_LOG_FORMAT, datefmt=UVICORN_DATE_FORMAT, **kwargs):
        super().__init__(fmt=fmt, datefmt=datefmt, **kwargs)


def setup_minimal_errors():
    formatter = ColoredDetailedFormatter()
    for name in ("", "uvicorn", "uvicorn.error", "uvicorn.access"):
        log = logging.getLogger(name) or logging.root
        for h in log.handlers:
            h.setFormatter(formatter)
    # Without this every uvicorn line got printed twice. Only do it on the parent
    # logger: setting it on uvicorn.error / uvicorn.access makes their logs disappear.
    logging.getLogger("uvicorn").propagate = False


def register_unhandled_exception_handler(app):
    from fastapi.responses import JSONResponse
    from fastapi import HTTPException

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request, exc: HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.detail if isinstance(exc.detail, dict) else {"detail": exc.detail},
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request, exc: Exception):
        if isinstance(exc, HTTPException):
            return JSONResponse(
                status_code=exc.status_code,
                content=exc.detail if isinstance(exc.detail, dict) else {"detail": exc.detail},
            )
        short = format_exception_short(exc)
        _uvicorn_err = logging.getLogger("uvicorn.error")
        _uvicorn_err.error(short)
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )
