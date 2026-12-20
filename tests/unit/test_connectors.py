import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from packages.connectors.documents import inspect_document
from packages.connectors.applications import discover

class ConnectorTests(unittest.TestCase):
    def test_document_scope(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with ZipFile(root / "report.xlsx", "w") as archive:
                archive.writestr("[Content_Types].xml", "")
                archive.writestr("xl/worksheets/sheet1.xml", "")
            self.assertEqual(inspect_document(root, "report.xlsx")["sheets"], 1)
            with self.assertRaises(PermissionError):
                inspect_document(root, root.parent)

    def test_discovery(self):
        found = discover(lambda name: "git" if name == "git" else None)
        self.assertEqual(found["git"], "git")
        self.assertIsNone(found["matlab"])
