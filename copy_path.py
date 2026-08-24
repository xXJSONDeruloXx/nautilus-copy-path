"""Add a Copy Path item to Nautilus's file context menu."""

import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Nautilus", "4.1")

from gi.repository import Gdk, GObject, Nautilus


class CopyPathExtension(GObject.GObject, Nautilus.MenuProvider):
    """Copy selected local paths, or URIs for non-local locations."""

    @staticmethod
    def _path_for_file(file_info: Nautilus.FileInfo) -> str | None:
        location = file_info.get_location()
        path = location.get_path() if location is not None else None
        return path or file_info.get_uri()

    @classmethod
    def _make_menu_item(
        cls,
        paths: list[str],
    ) -> Nautilus.MenuItem | None:
        if not paths:
            return None

        item = Nautilus.MenuItem(
            name="CopyPathExtension::CopyPath",
            label="Copy Path",
        )
        item.connect("activate", cls._copy_paths, tuple(paths))
        return item

    @staticmethod
    def _copy_paths(_menu_item: Nautilus.MenuItem, paths: tuple[str, ...]) -> None:
        display = Gdk.Display.get_default()
        if display is None:
            return

        display.get_clipboard().set("\n".join(paths))

    def get_file_items(
        self,
        files: list[Nautilus.FileInfo],
    ) -> list[Nautilus.MenuItem]:
        paths = [self._path_for_file(file_info) for file_info in files]
        item = self._make_menu_item([path for path in paths if path])
        return [item] if item is not None else []

    def get_background_items(
        self,
        current_folder: Nautilus.FileInfo,
    ) -> list[Nautilus.MenuItem]:
        path = self._path_for_file(current_folder)
        item = self._make_menu_item([path] if path else [])
        return [item] if item is not None else []
