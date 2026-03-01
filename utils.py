# utils.py

import logging
from config import LOG_FILE


def setup_logger():
    logger = logging.getLogger("simulation")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        # file handler
        fh = logging.FileHandler(LOG_FILE, mode="w")
        fh.setLevel(logging.INFO)

        # console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)

        formatter = logging.Formatter("%(message)s")
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)

        logger.addHandler(fh)
        logger.addHandler(ch)

    return logger


logger = setup_logger()


def log(message):
    logger.info(message)
