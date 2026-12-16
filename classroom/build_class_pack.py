"""Run python3 classroom/build_class_pack.py DIR with the three public G1 PDFs in DIR."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
PACK = HERE / "g1-class-20min.zip"
ORIGIN = "https://app.vnrobo.com/worksheets/g1/"
PDFS = {
    "phieu-hoc-vien-vi.pdf": "7b87fee2062c164ee2359bc1728d5b9839074a2f93eb80fa9a0faec565490fd1",
    "student-worksheet-en.pdf": "0ecc8ed9318ad1a8460666486cf9ffcb079210e67731a4b0054d8bd61157f340",
    "du-lieu-g1-vi-en.pdf": "916f5fcde5a332edbd1824eeab057538a9beefbad1dd893aaeeb4f7129568aac",
}


def local_planner():
    page = (HERE.parent / "g1-class.html").read_text(encoding="utf-8")
    replacements = {
        "Tải PDF khi có mạng.": "Mở PDF ngay trong thư mục đã giải nén.",
        "Download the PDFs while online.": "Open the PDFs in the extracted folder.",
        "Liên kết cần mạng.": "Chỉ G1 Preview và trang liên hệ cần mạng.",
        "Links require internet access.": "Only G1 Preview and the contact page need internet access.",
    }
    for name in PDFS:
        replacements[f'href="{ORIGIN}{name}"'] = f'href="{name}"'
    for original, replacement in replacements.items():
        if page.count(original) != 1:
            raise ValueError(f"Review changed planner text or link: {original}")
        page = page.replace(original, replacement)
    return page.encode()


def build(read_pdf):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        def add(name, content):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content)

        add("g1-class.html", local_planner())
        for name, digest in PDFS.items():
            content = read_pdf(name)
            if sha256(content).hexdigest() != digest:
                raise ValueError(f"Unexpected worksheet: {name}")
            add(name, content)
    return data.getvalue()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    directory = parser.parse_args().directory
    PACK.write_bytes(build(lambda name: (directory / name).read_bytes()))
