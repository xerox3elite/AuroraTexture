import logging
import os

# Crée un dossier logs
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/aurora.log",
    level=logging.ERROR,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def log_error(err):
    logging.error(str(err))