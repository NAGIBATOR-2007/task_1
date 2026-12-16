import os
import tempfile
import unittest
from pathlib import Path
from src.main import dispatch_command, parse_input
from src.vfs import VfsError, VirtualFileSystem


class TestVfsStageThree(unittest.TestCase):
    def test_parse_env_expansion(self) -> None:
        os.environ["TEST_VFS_VAR"] = "demo_folder"
        command, args = parse_input("ls $TEST_VFS_VAR")
        self.assertEqual(command, "ls")
        self.assertEqual(args, ["demo_folder"])

    def test_deep_vfs_navigation_and_base64(self) -> None:
        vfs = VirtualFileSystem.from_xml_file("vfs_samples/deep_tree.xml")
        vfs.change_dir("home/student/projects/config_mgmt")
        self.assertEqual(vfs.get_pwd(), "/home/student/projects/config_mgmt")
        self.assertEqual(vfs.list_dir(), ["data.bin", "lab3.py"])
        bin_node = vfs.resolve_node("data.bin")
        self.assertEqual(bin_node.content, b"\x01\x02\x03\x04\x05\x06\x07\x08\t\n")

    def test_invalid_xml_raises_vfs_error(self) -> None:
        with tempfile.NamedTemporaryFile("w", delete=False, encoding="utf-8") as tmp:
            tmp.write("<vfs><unclosed></vfs>")
            tmp_path = tmp.name
        try:
            with self.assertRaises(VfsError):
                VirtualFileSystem.from_xml_file(tmp_path)
        finally:
            Path(tmp_path).unlink(missing_ok=True)

    def test_exit_command(self) -> None:
        vfs = VirtualFileSystem.from_xml_file("vfs_samples/minimal.xml")
        self.assertFalse(dispatch_command("exit", [], vfs))


if __name__ == "__main__":
    unittest.main()
