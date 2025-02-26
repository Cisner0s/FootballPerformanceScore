import logging
import os
from logging.handlers import RotatingFileHandler


def setup_logger(name, log_file, level=logging.INFO):
    """
    Configures and returns a logger instance with rotating file handler.

    Args:
        name (str): The name of the logger.
        log_file (str): File path to save the log (relative to 'logs' directory).
        level (int): Logging level (e.g., logging.INFO, logging.ERROR).

    Returns:
        logging.Logger: Configured logger instance.
    """
    # Ensure the logs directory exists
    log_dir = os.path.abspath('logs')
    os.makedirs(log_dir, exist_ok=True)

    # Configure logger
    logger = logging.getLogger(name)
    if not logger.handlers:  # Avoid duplicate handlers
        log_path = os.path.join(log_dir, log_file)

        # Rotating file handler configuration
        handler = RotatingFileHandler(log_path, encoding='utf-8', maxBytes=5 * 1024 * 1024, backupCount=5)  # 5 MB per file, 5 backups
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)

        # Set logging level and add handler
        logger.setLevel(level)
        logger.addHandler(handler)

    return logger
