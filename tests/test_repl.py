import os
import unittest
from src.main import dispatch_command, format_uniq_groups, parse_input
from src.vfs import VirtualFileSystem


class TestCommandsStageFour(unittest.TestCase):
    def test_parse_env_expansion(self) -> None:
        os.environ["TEST_VFS_VAR"] = "demo_folder"
        command, args = parse_input("ls $TEST_VFS_VAR")
        self.assertEqual(command, "ls")
        self.assertEqual(args, ["demo_folder"])

    def test_uniq_modes(self) -> None:
        lines = ["a", "a", "b", "c", "c", "c"]
        self.assertEqual(
            format_uniq_groups(lines, False, False, False), ["a", "b", "c"]
        )
        self.assertEqual(
            format_uniq_groups(lines, True, False, False),
            ["   2 a", "   1 b", "   3 c"],
        )
        self.assertEqual(
            format_uniq_groups(lines, False, True, False), ["a", "c"]
        )
        self.assertEqual(
            format_uniq_groups(lines, False, False, True), ["b"]
        )

    def test_stage_four_commands(self) -> None:
        vfs = VirtualFileSystem.from_xml_file("vfs_samples/deep_tree.xml")
        self.assertTrue(dispatch_command("whoami", [], vfs))
        self.assertTrue(dispatch_command("uptime", [], vfs))
        self.assertTrue(
            dispatch_command("uniq", ["home/student/logs.txt"], vfs)
        )
        self.assertFalse(dispatch_command("exit", [], vfs))


if __name__ == "__main__":
    unittest.main()
