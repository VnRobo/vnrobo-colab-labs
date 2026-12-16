"""Run python3 classroom/build_bundles.py after changing the lab or its PDFs."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
GUIDE = """Lấy mẫu G1 · 15 phút
In một phiếu tiếng Việt (-vi) hoặc tiếng Anh (-en) cho mỗi học viên.
Làm theo cặp. Ghi dự đoán trên giấy trước khi chạy thử.
Mở g1-sampling.html bằng trình duyệt có JavaScript sau khi giải nén.
Nếu không có máy, dùng bảng số liệu trên phiếu. Bài dùng dữ liệu giả lập.

G1 sampling · 15 minutes
Print one Vietnamese (-vi) or English (-en) sheet per learner.
Work in pairs. Write down your prediction before running the lab.
Extract the ZIP and open g1-sampling.html in a browser with JavaScript.
Without a device, use the table on the sheet. The data is synthetic.
"""
TEACHER = """Mở session.html để chia nhóm và soạn yêu cầu hỗ trợ cho bài 15 phút.
Open session.html to plan groups and draft a support request for this 15-minute lesson.
Chỉ phát thư mục student cho học viên. Giữ lại đáp án trong teacher.
Share only the student folder with learners. Keep the teacher keys separate.

"""


def bundle(*, teacher):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        def add(name, content):
            # Fixed ZIP metadata and stored bytes give reproducible archives.
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content)

        add("student/README.txt", GUIDE.encode())
        add("student/g1-sampling.html", (HERE.parent / "g1-sampling.html").read_bytes())
        if teacher:
            add("session.html", (HERE / "session.html").read_bytes())
            add("README.txt", (TEACHER + GUIDE).encode())
        for role in ("student", "teacher") if teacher else ("student",):
            for language in ("vi", "en"):
                pdf = HERE / f"sampling-{role}-{language}.pdf"
                add(f"{role}/{pdf.name}", pdf.read_bytes())
    return data.getvalue()


if __name__ == "__main__":
    for role in ("student", "teacher"):
        (HERE / f"g1-{role}.zip").write_bytes(bundle(teacher=role == "teacher"))
