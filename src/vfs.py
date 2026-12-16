import base64
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path


class VfsError(Exception):
    pass


@dataclass
class VfsNode:
    name: str
    is_dir: bool
    content: bytes = b""
    children: dict[str, "VfsNode"] = field(default_factory=dict)


class VirtualFileSystem:
    def __init__(self, root: VfsNode) -> None:
        self.root = root
        self.cwd_parts: list[str] = []

    @classmethod
    def from_xml_file(cls, xml_path: str) -> "VirtualFileSystem":
        path = Path(xml_path)
        if not path.is_file():
            raise VfsError(f"файл VFS '{xml_path}' не найден")
        try:
            tree = ET.parse(path)
        except ET.ParseError as error:
            raise VfsError(f"неверный формат XML: {error}") from error
        xml_root = tree.getroot()
        if xml_root.tag != "vfs":
            raise VfsError("корневым тегом XML должен быть <vfs>")
        root_node = VfsNode(name="/", is_dir=True)
        cls._build_children(xml_root, root_node)
        return cls(root_node)

    @classmethod
    def _build_children(cls, xml_elem: ET.Element, parent: VfsNode) -> None:
        for child in xml_elem:
            name = child.attrib.get("name", "").strip()
            if not name or "/" in name:
                raise VfsError("узел VFS должен иметь корректный атрибут name")
            if child.tag == "dir":
                dir_node = VfsNode(name=name, is_dir=True)
                cls._build_children(child, dir_node)
                parent.children[name] = dir_node
            elif child.tag == "file":
                raw_data = cls._decode_file_content(child)
                parent.children[name] = VfsNode(
                    name=name, is_dir=False, content=raw_data
                )
            else:
                raise VfsError(f"неизвестный тег '{child.tag}' в XML")

    @staticmethod
    def _decode_file_content(file_elem: ET.Element) -> bytes:
        encoding = file_elem.attrib.get("encoding", "text")
        text = file_elem.text or ""
        if encoding == "base64":
            try:
                return base64.b64decode(text.strip())
            except ValueError as error:
                raise VfsError("ошибка декодирования base64 в файле") from error
        return text.encode("utf-8")

    def get_pwd(self) -> str:
        return "/" + "/".join(self.cwd_parts)

    def _normalize_parts(self, target_path: str) -> list[str]:
        parts = [] if target_path.startswith("/") else list(self.cwd_parts)
        for token in target_path.split("/"):
            if not token or token == ".":
                continue
            if token == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(token)
        return parts

    def resolve_node(self, target_path: str) -> VfsNode:
        parts = self._normalize_parts(target_path)
        current = self.root
        for part in parts:
            if not current.is_dir or part not in current.children:
                raise VfsError(f"путь '{target_path}' не найден")
            current = current.children[part]
        return current

    def change_dir(self, target_path: str) -> None:
        node = self.resolve_node(target_path)
        if not node.is_dir:
            raise VfsError(f"'{target_path}' не является директорией")
        self.cwd_parts = self._normalize_parts(target_path)

    def list_dir(self, target_path: str | None = None) -> list[str]:
        node = (
            self.resolve_node(target_path)
            if target_path
            else self.resolve_node(".")
        )
        if not node.is_dir:
            return [node.name]
        items: list[str] = []
        for name, child in sorted(node.children.items()):
            suffix = "/" if child.is_dir else ""
            items.append(f"{name}{suffix}")
        return items

    def read_file(self, target_path: str) -> str:
        node = self.resolve_node(target_path)
        if node.is_dir:
            raise VfsError(f"'{target_path}' является директорией")
        return node.content.decode("utf-8", errors="replace")

    def make_dir(self, target_path: str, parents: bool = False) -> None:
        parts = self._normalize_parts(target_path)
        if not parts:
            raise VfsError("невозможно создать корневую директорию")
        current = self.root
        for idx, part in enumerate(parts):
            is_last = idx == len(parts) - 1
            if part in current.children:
                existing = current.children[part]
                if not existing.is_dir:
                    raise VfsError(f"'{part}' не является директорией")
                if is_last and not parents:
                    raise VfsError(f"директория '{target_path}' уже существует")
                current = existing
            else:
                if not is_last and not parents:
                    raise VfsError(f"родительский путь для '{target_path}' не найден")
                new_dir = VfsNode(name=part, is_dir=True)
                current.children[part] = new_dir
                current = new_dir

    def touch_file(self, target_path: str) -> None:
        parts = self._normalize_parts(target_path)
        if not parts:
            raise VfsError("некорректное имя файла")
        current = self.root
        for part in parts[:-1]:
            if not current.is_dir or part not in current.children:
                raise VfsError(f"родительский путь для '{target_path}' не найден")
            current = current.children[part]
        if not current.is_dir:
            raise VfsError(f"'{current.name}' не является директорией")
        file_name = parts[-1]
        if file_name not in current.children:
            current.children[file_name] = VfsNode(name=file_name, is_dir=False)
