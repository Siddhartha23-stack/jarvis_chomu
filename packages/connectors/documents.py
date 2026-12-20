"""Read-only inspection of Office Open XML documents."""
from pathlib import Path
from zipfile import ZipFile

def inspect_document(root, relative):
    base = Path(root).resolve(strict=True)
    path = (base / relative).resolve(strict=True)
    if not path.is_relative_to(base) or not path.is_file() or path.suffix.lower() not in {".docx", ".xlsx", ".pptx"}:
        raise PermissionError("Document outside scope or unsupported")
    with ZipFile(path) as archive:
        names = archive.namelist()
        if "[Content_Types].xml" not in names:
            raise ValueError("Invalid Office package")
        return {"name": path.name, "parts": len(names),
                "sheets": sum(n.startswith("xl/worksheets/sheet") and n.endswith(".xml") for n in names),
                "slides": sum(n.startswith("ppt/slides/slide") and n.endswith(".xml") for n in names)}
