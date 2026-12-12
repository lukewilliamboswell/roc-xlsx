"""Verify the table example with independent ZIP and XML readers."""
from pathlib import Path
import posixpath
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile


def check(path):
    with ZipFile(path) as archive:
        assert archive.testzip() is None
        names = archive.namelist()
        assert len(set(names)) == len(names)
        parts = {name: ET.fromstring(archive.read(name)) for name in names
                 if name.endswith((".xml", ".rels", ".svg"))}
        for name, root in parts.items():
            if name.endswith(".rels"):
                directory = posixpath.dirname(posixpath.dirname(name))
                assert len({rel.get("Id") for rel in root}) == len(root)
                for rel in root:
                    target = posixpath.normpath(posixpath.join(directory, rel.attrib["Target"]))
                    assert target in names, (name, target)

        sheet = parts["xl/worksheets/sheet1.xml"]
        cells = {cell.get("r"): cell for cell in sheet.findall(".//{*}c")}
        assert cells["B2"].get("t") == "inlineStr" and cells["B2"].find("{*}f") is None
        assert "".join(cells["B2"].itertext()) == "=literal"
        assert cells["C2"].findtext("{*}v") == "-6.60"
        assert "C3" not in cells and "D3" not in cells
        styles = parts["xl/styles.xml"]
        style = styles.find("{*}cellXfs")[int(cells["C2"].get("s"))]
        assert any(fmt.get("numFmtId") == style.get("numFmtId") and fmt.get("formatCode") == "0.00"
                   for fmt in styles.find("{*}numFmts"))
        gaps = parts["xl/worksheets/sheet3.xml"].findall(".//{*}row")
        assert len(gaps) == 5
        assert ["".join(cell.itertext()) for cell in gaps[1]] == [
            "O'Brien East", "stock", "actual", "Missing", "Invoice"]
        assert ["".join(cell.itertext()) for cell in gaps[2]] == [
            "O'Brien East", "stock", "plan", "Suppressed", ""]

        chart = parts["xl/charts/chart1.xml"]
        series = chart.findall(".//{*}barChart/{*}ser")
        assert [s.findtext("{*}val/{*}numRef/{*}f") for s in series] == [
            "'O''Brien East'!$D$2:$D$3", "'O''Brien East'!$C$2:$C$3"]
        for s, value in zip(series, ["6.00", "-6.60"]):
            cache = s.find("{*}val/{*}numRef/{*}numCache")
            assert cache.find("{*}ptCount").get("val") == "2"
            point, = cache.findall("{*}pt")
            assert point.get("idx") == "0" and point.findtext("{*}v") == value
        assert parts["xl/charts/chart4.xml"].find(".//{*}lineChart") is not None
        drawing = parts["xl/drawings/drawing1.xml"]
        ids = {shape.get("name"): shape.get("id") for shape in drawing.findall(".//{*}cNvPr")}
        assert len(set(ids.values())) == len(ids) == 5
        assert drawing.find(".//{*}stCxn").get("id") == ids["stock"]
        assert drawing.find(".//{*}endCxn").get("id") == ids["freight"]
        assert drawing.find(".//{*}svgBlip") is not None
        assert archive.read("xl/media/preview3.png").startswith(b"\x89PNG\r\n\x1a\n")
        assert parts["xl/media/preview3.svg"].tag.endswith("}svg")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        example = Path(__file__).resolve().parents[1] / "examples" / "tables.roc"
        subprocess.run(["roc", str(example)], check=True, cwd=temp)
        check(Path(temp) / "example.xlsx")
    print("Verified editable charts, gaps, connected shapes, preview and cell formats.")
