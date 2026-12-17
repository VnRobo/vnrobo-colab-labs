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


WALK_GUIDE = """Walk to Grasp · 15 phút
1. Chọn phiếu walk-student-vi.pdf. Đánh giá sáu lượt đặt hộp ở 10 mm và 5°.
2. So sánh với bạn cùng nhóm. Khi nào hai số đo vẫn chưa đủ để kết luận?
3. Giải nén rồi mở walk-score.html trong trình duyệt có JavaScript.
   Nhập sáu lựa chọn và bấm Chấm bài. Chọn So sánh giới hạn.
4. Giữ 10 mm, đổi 11° thành 12°. Giải thích vì sao có lượt đổi kết quả.
Thử thêm: mở walk-target.html và kéo tâm hộp. Nếu X và Y cùng lệch 8 mm,
hộp có nằm trong bán kính 10 mm không? Dự đoán kết quả của 5 lượt mới.
Chọn Xem phiếu tự chấm để thử lại từng điểm trên bản đồ và tải phiếu .txt
hoặc in một trang A4. Lưu trước khi làm bài mới hoặc đóng trang.
Không có máy? Khoanh lượt đổi kết quả trên giấy. Dữ liệu giả lập.

Walk to Grasp · 15 minutes
1. Use walk-student-en.pdf. Grade six placements at 10 mm and 5°.
2. Compare in pairs. When are two measurements insufficient to decide?
3. Extract the files. Open walk-score.html in a browser with JavaScript.
   Choose English, enter six decisions, select Check answers, then Compare limits.
4. Keep 10 mm and move from 11° to 12°. Explain what made a result change.
Optional: open walk-target.html and drag the box centre. If X and Y are both
8 mm off, is the centre within a 10 mm radius? Predict five new placements.
Select Review my answers to revisit a point on the map and save a .txt report
or print one A4 page. Save it before starting again or closing the page.
On paper, circle the trial whose outcome changes. All data is synthetic.
"""
WALK_TEACHER = """Walk to Grasp · Hướng dẫn đứng lớp / Instructor notes

Mở walk-votes.html sau khi cả lớp trả lời để tìm lượt dễ nhầm và soạn yêu cầu hỗ trợ.
Sau khi thảo luận, hỏi lại cùng nhóm về lượt dễ nhầm. Nhập số phiếu Đạt lần hai để so sánh số phiếu đúng. Giữ nguyên số liệu lần đầu.
In phiếu trong student và giữ đáp án trong teacher. Sau phần thảo luận
theo cặp, chỉ chia sẻ thư mục student để cả lớp tự kiểm tra.
0–3 phút   Thống nhất cách đo sau khi tay rời hộp.
3–9 phút   Chấm riêng rồi thảo luận theo cặp.
9–15 phút  So sánh hai giới hạn góc. Phân biệt điểm người chấm với số lượt robot đạt.
Trao đổi về lớp học khi có mạng: https://vnrobo.com/contact?interest=classes-projects#name

Open walk-votes.html after voting to find common mistakes and draft a class request.
After discussion, repeat a difficult trial with the same group. Enter the new Pass count to compare correct votes. Leave the first round unchanged.
Print the sheets in student. Keep the keys in teacher.
Share only the student folder after pair discussion so learners can self-check.
0–3 min    Agree on how to measure after the hand withdraws.
3–9 min    Grade individually and compare in pairs.
9–15 min   Compare angle limits. Separate grading accuracy from robot success.
Discuss a class when online: https://vnrobo.com/en/contact?interest=classes-projects#name

"""


def bundle(*, teacher):
    return _pack(teacher=teacher, lab="g1-sampling.html", prefix="sampling",
                 guide=GUIDE, instructions=TEACHER, tool="session.html")


def walk_bundle(*, teacher):
    return _pack(teacher=teacher, lab="walk-score.html", prefix="walk",
                 guide=WALK_GUIDE, instructions=WALK_TEACHER, tool="walk-votes.html", extra="walk-target.html")


def _pack(*, teacher, lab, prefix, guide, instructions, tool, extra=None):
    data = BytesIO()
    with ZipFile(data, "w") as archive:
        def add(name, content):
            # Fixed ZIP metadata and stored bytes give reproducible archives.
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content)

        add("student/README.txt", guide.encode())
        add(f"student/{lab}", (HERE.parent / lab).read_bytes())
        if extra:
            add(f"student/{extra}", (HERE / extra).read_bytes())
        if teacher:
            add(tool, (HERE / tool).read_bytes())
            add("README.txt", (instructions + guide).encode())
        for role in ("student", "teacher") if teacher else ("student",):
            for language in ("vi", "en"):
                pdf = HERE / f"{prefix}-{role}-{language}.pdf"
                add(f"{role}/{pdf.name}", pdf.read_bytes())
    return data.getvalue()


if __name__ == "__main__":
    for role in ("student", "teacher"):
        (HERE / f"g1-{role}.zip").write_bytes(bundle(teacher=role == "teacher"))
        (HERE / f"walk-{role}.zip").write_bytes(walk_bundle(teacher=role == "teacher"))
