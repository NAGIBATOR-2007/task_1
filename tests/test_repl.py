import os
import tempfile
import unittest
from pathlib import Path
from src.main import dispatch_command, parse_input, run_startup_script


class TestEmulatorStageTwo(unittest.TestCase):

    def test_parse_env_expansion(self) -> None:
        os.environ["TEST_VFS_VAR"] = "demo_folder"
        command, args = parse_input("ls $TEST_VFS_VAR")
        self.assertEqual(command, "ls")
        self.assertEqual(args, ["demo_folder"])

    def test_exit_command(self) -> None:
        self.assertFalse(dispatch_command("exit", []))

    def test_startup_script_skips_errors(self) -> None:
        content = 'unknown_cmd\nls "bad_quote\nls -l\n'
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write(content)
            tmp_path = tmp.name
        try:
            should_continue = run_startup_script(tmp_path)
            self.assertTrue(should_continue)
        finally:
            Path(tmp_path).unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
