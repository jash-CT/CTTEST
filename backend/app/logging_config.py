import logging
import sys

def configure_logging():
    # Basic structured logging configuration; in production forward logs to central collector
    fmt = "%(asctime)s %(levelname)s %(name)s %(message)s"
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(fmt))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not root.handlers:
        root.addHandler(handler)

def get_logger(name: str):
    configure_logging()
    return logging.getLogger(name)
