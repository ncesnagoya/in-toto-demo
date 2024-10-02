"""

"""
import unittest
from step_verify import (
    verify_command,
)
from unittest.mock import patch



class TestVerifyCommand(unittest.TestCase):
    """Test step_verify.verify_command(command, expected_command)"""

    def setUp(self):
        self.command = ["vi", "file1", "file2"]

    def test_commands_align(self):
        """Cmd and expected cmd are equal, passes."""
        expected_command = ["vi", "file1", "file2"]
        verify_command(self.command, expected_command)

    def test_commands_do_not_fully_align_log_warning(self):
        """Cmd and expected cmd differ slightly."""
        expected_command = ["/usr/bin/vi", "file1", "file2"]

        with patch("in_toto.verifylib.LOG") as mock_logging:
            verify_command(self.command, expected_command)
            mock_logging.warning.assert_called_with(
                "Run command '%s' differs from expected command '%s'",
                self.command,
                expected_command,
            )

    def test_commands_do_not_align_at_all_log_warning(self):
        """Cmd and expected cmd differ completely."""
        expected_command = ["make install"]

        with patch("in_toto.verifylib.LOG") as mock_logging:
            verify_command(self.command, expected_command)
            mock_logging.warning.assert_called_with(
                "Run command '%s' differs from expected command '%s'",
                self.command,
                expected_command,
            )
