from dataclasses import asdict
from src.config import settings
from src.core.logger import getLogger


_logger = getLogger("root")
def _getSettings() -> None:
    for key, value in asdict(settings).items():
        _logger.info("%s = %s", key, value)


if __name__ == "__main__":
    _getSettings()
    _logger.info('\n')