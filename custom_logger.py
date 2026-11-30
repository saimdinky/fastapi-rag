import logging
import uuid
from fastapi import Depends

from services.current_user_service import get_current_user
from error_handling import ColoredFormatter

_APP_LOG_FORMAT = (
    '%(asctime)s %(levelname)s %(filename)s:%(lineno)d %(currentUser)s %(ip)s %(requestId)s %(message)s'
)

_root_configured = False


def _ensure_root_handler():
    global _root_configured
    if _root_configured:
        return
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    # passlib spams debug logs on startup
    logging.getLogger("passlib").setLevel(logging.WARNING)
    if not root.handlers:
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        ch.setFormatter(ColoredFormatter(_APP_LOG_FORMAT))
        root.addHandler(ch)
    _root_configured = True


def get_logger_no_request(name: str = None):
    if name is None:
        name = "app"
    _ensure_root_handler()
    logger = logging.getLogger(name)
    extra = {
        "currentUser": "System",
        "requestId": str(uuid.uuid4()),
        "ip": "NO_IP",
    }
    return logging.LoggerAdapter(logger, extra)


def get_logger(currentUser=Depends(get_current_user)):
    _ensure_root_handler()
    logger = logging.getLogger(__name__)
    ip = getattr(currentUser, 'ip', "NO_IP")
    if isinstance(ip, tuple):
        ip = ip[0] if ip else "NO_IP"
    extra = {
        "currentUser": getattr(currentUser, 'email', "System"),
        "requestId": str(uuid.uuid4()),
        "ip": ip,
    }
    return logging.LoggerAdapter(logger, extra)
