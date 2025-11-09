import logging
import sys

handler = logging.StreamHandler(sys.stdout)
logging.basicConfig(
    level=logging.INFO,
    handlers=[handler],
    format="%(asctime)s  %(message)s"
)
logger = logging.getLogger("app")
