import logging
from pathlib import Path


def setup_logger(name: str = "product_collector") -> logging.Logger:

    #Find the project root directory
    project_root = Path(__file__).resolve().parent.parent

    #Create logs directory if it does not exist
    log_directory = project_root / "logs"
    log_directory.mkdir(parents=True, exist_ok=True)

    #Define log file path
    log_file = log_directory / "collector.log"

    #Create logger
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    #Prevent duplicate messages from parent loggers
    logger.propagate = False

    #Avoid adding duplicate handlers
    if logger.handlers:
        return logger

    #Define log message format
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s ",
        datefmt="| %Y-%m-%d | %H:%M:%S |"
    )

    #Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    #File handler
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    #Attach handler to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)

    return logger
