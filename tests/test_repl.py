import os
import unittest
from src.main import dispatch_command, format_uniq_groups, parse_input
from src.vfs import VfsError, VirtualFileSystem


class TestCommandsStageFive(unittest.TestCase):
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

    def test_mkdir_and_touch_in_memory(self) -> None:
        vfs = VirtualFileSystem.from_xml_file("vfs_samples/minimal.xml")
        vfs.make_dir("a/b/c", parents=True)
        vfs.touch_file("a/b/c/new_file.txt")
        self.assertEqual(vfs.list_dir("a/b/c"), ["new_file.txt"])
        with self.assertRaises(VfsError):
            vfs.make_dir("a", parents=False)
        with self.assertRaises(VfsError):
            vfs.touch_file("no_such_dir/file.txt")

    def test_stage_five_dispatch(self) -> None:
        vfs = VirtualFileSystem.from_xml_file("vfs_samples/minimal.xml")
        self.assertTrue(dispatch_command("mkdir", ["-p", "docs/api"], vfs))
        self.assertTrue(dispatch_command("touch", ["docs/api/spec.md"], vfs))
        self.assertEqual(vfs.list_dir("docs/api"), ["spec.md"])
        self.assertFalse(dispatch_command("exit", [], vfs))


if __name__ == "__main__":
    unittest.main()
