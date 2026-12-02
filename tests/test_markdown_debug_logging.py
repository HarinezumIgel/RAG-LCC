import logging

from Configuration import Config_Global
from Helpers.FileUtils import FileUtils


def test_markdown_debug_level_is_available() -> None:
    assert Config_Global._ALLOWED_DEBUG_LEVELS["Markdown"] == 15000


def test_markdown_logger_is_gated_by_debug_setting() -> None:
    logger = logging.getLogger("markdown_it")
    previous_level = logger.level
    try:
        FileUtils.configure_markdown_debug(False)
        assert logger.level == logging.WARNING

        FileUtils.configure_markdown_debug(True)
        assert logger.level == logging.DEBUG
    finally:
        logger.setLevel(previous_level)
