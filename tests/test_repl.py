import os
import unittest
from src.main import dispatch_command, parse_input


class TestReplStageOne(unittest.TestCase):
    def test_parse_env_expansion(self) -> None:
        os.environ["TEST_VFS_VAR"] = "demo_folder"
        command, args = parse_input("ls $TEST_VFS_VAR")
        self.assertEqual(command, "ls")
        self.assertEqual(args, ["demo_folder"])

    def test_exit_command(self) -> None:
        self.assertFalse(dispatch_command("exit", []))

    def test_unknown_command(self) -> None:
        self.assertTrue(dispatch_command("pwd", []))


if __name__ == "__main__":
    unittest.main()
