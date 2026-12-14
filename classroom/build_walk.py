"""Generate four standalone A4 sheets. Python 3, ReportLab 3.6.8 and DejaVu Sans."""
from pathlib import Path

from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

OUT = Path(__file__).resolve().parent
FONTS = Path("/usr/share/fonts/truetype/dejavu")
W, H = A4
LEFT, RIGHT = 37, W - 37
INK, TEAL, GRAY, RULE, TINT = map(HexColor, (
    "#112f43", "#006559", "#42596b", "#93a8af", "#eaf4f2"))
for name, suffix in (("Body", ""), ("Bold", "-Bold")):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / f"DejaVuSans{suffix}.ttf")))

# Same order and synthetic measurements as walk-score.html.
TRIALS = (
    ("3", "2", "steady"),
    ("3", "2", "moving"),
    ("3", "12", "steady"),
    ("3", "2", "help"),
    ("—", "—", "drop"),
    ("—", "2", "steady"),
)


def build(language, teacher):
    def t(vi, en):
        return vi if language == "vi" else en

    role = "teacher" if teacher else "student"
    dest = OUT / f"walk-{role}-{language}.pdf"
    pdf = Canvas(str(dest), pagesize=A4, invariant=1)
    pdf.setAuthor("VnRobo")
    title = (t("Hướng dẫn chấm bài", "Instructor guide") if teacher else
             t("Lượt đặt hộp nào đạt yêu cầu?", "Does the placement pass?"))
    pdf.setTitle(f"Walk to Grasp · {title}")

    def line(y, start=LEFT, end=RIGHT):
        pdf.setLineWidth(0.65)
        pdf.setStrokeColor(RULE)
        pdf.line(start, H-y, end, H-y)

    def text(x, y, value, size=10, bold=False, color=INK, end=RIGHT):
        font = "Bold" if bold else "Body"
        width = pdfmetrics.stringWidth(value, font, size)
        if x + width > end + 0.01:
            raise ValueError(f"Text too wide by {x + width - end:.1f} pt: {value}")
        pdf.setFillColor(color)
        pdf.setFont(font, size)
        pdf.drawString(x, H-y, value)

    def para(y, message, x=LEFT, end=RIGHT, size=10, step=15):
        row = ""
        for word in message.split():
            more = (row + " " + word).strip()
            if pdfmetrics.stringWidth(more, "Body", size) > end-x:
                text(x, y, row, size, end=end)
                y += step
                row = word
            else:
                row = more
        text(x, y, row, size, end=end)
        return y

    def heading(y, value):
        text(LEFT, y, value, 12, True, TEAL)

    text(LEFT, 44, "VnRobo   /   Walk to Grasp", 12, True, TEAL)
    kind = t("GIẢNG VIÊN", "INSTRUCTOR") if teacher else t("HỌC VIÊN", "STUDENT")
    text(390, 44, f"{kind}    /    {language.upper()}   ·   15 min", 9, True)
    line(57)
    text(LEFT, 93, title, 23, True)
    if teacher:
        intro = t(
            "Dữ liệu giả lập. Chỉ phát phiếu học viên trước khi chấm. Mỗi người cần một bút và một phiếu. Không cần mạng, tài khoản hay robot.",
            "Synthetic trials. Hand out only the student sheets before grading. Each student needs a pen and a sheet. No internet, account or hardware required.")
        heading(163, t("Tổ chức trong 15 phút", "Run the activity in 15 minutes"))
        schedule = [
            ("0–3", t("Chốt hai giới hạn. Đo hộp sau khi rút tay. Không bỏ lượt thiếu dữ liệu.",
                      "Agree on the limits. Measure the box after withdrawal. Keep missing data in the count.")),
            ("3–9", t("Chấm riêng từng lượt, sau đó so sánh theo cặp. Yêu cầu nêu bằng chứng.",
                      "Grade individually, then compare in pairs. Ask for evidence behind each decision.")),
            ("9–15", t("Thử ngưỡng mới. Phân biệt số lượt robot đạt với số câu học viên chấm đúng.",
                       "Change the limit. Distinguish successful placements from correct student answers.")),
        ]
        for i, (time, task) in enumerate(schedule):
            y = 186 + 24*i
            text(LEFT, y, time, 10, True)
            assert para(y, task, LEFT+50, size=9.5) == y
        heading(270, t("Đáp án   /   10 mm và 5°", "Answer key   /   10 mm and 5°"))
        reasons = [
            t("Hộp ổn định sau khi tay rút. Cả hai sai số đều trong giới hạn.",
              "The box is stable after withdrawal. Both errors are within limits."),
            t("Tay còn chạm hộp và hộp chưa đứng yên.",
              "The hand still touches the box and the box is moving."),
            t("Sai số góc 12° lớn hơn 5°.", "The angular error of 12° exceeds 5°."),
            t("Có người giúp đặt hộp. Lượt này vẫn nằm trong mẫu số.",
              "An operator assisted. This attempt stays in the denominator."),
            t("Hộp rơi khi mang. Lượt thử dừng trước bước đặt.",
              "The box fell in transit, before placement."),
            t("Thiếu sai số vị trí. Không được thay số đo thiếu bằng 0.",
              "Position error is missing. A missing value cannot be assumed to be zero."),
        ]
        for i, why in enumerate(reasons):
            y = 295 + i*25
            text(LEFT, y, str(i+1), 10, True, GRAY)
            text(LEFT+24, y, t("Trượt", "Fail") if i else t("Đạt", "Pass"), 10, True)
            text(LEFT+81, y, why, 9.7)
            line(y+8)
        heading(461, t("Hai câu thảo luận", "Discussion key"))
        answers = [
            t("Chỉ 1/6 lượt đạt, dù 4 lượt tự thực hiện đến bước đặt. Lượt 2, 3 và 6 không đủ điều kiện xác nhận kết quả cuối. Cần đo vật sau khi tay rút.",
              "Only 1/6 passes, although four attempts reached placement unaided. Trials 2, 3 and 6 fail final verification. Measure the object after withdrawal."),
            t("Ở 11° vẫn là 1/6. Ở 12° là 2/6 vì lượt 3 nằm đúng biên cho phép. Lượt 6 vẫn thiếu số đo vị trí. Chỉ đổi cách chấm, không chạy lại robot.",
              "At 11° the result is still 1/6. At 12° it becomes 2/6 because trial 3 lies on the inclusive boundary. Trial 6 still lacks position data. Only the rule changed."),
        ]
        for i, answer in enumerate(answers):
            y = 484 + 50*i
            text(LEFT, y, "AB"[i], 10, True, TEAL)
            assert para(y, answer, LEFT+23) <= y+30
        heading(596, t("Thang điểm   /   10 điểm", "Marking   /   10 points"))
        assert para(618, t(
            "Mỗi lượt đúng kết luận và lý do được 1 điểm. Câu A được 1 điểm cho 1/6 và 1 điểm cho giải thích. Câu B được 1 điểm cho cả hai tỷ lệ mới và 1 điểm cho giải thích lượt 3 và 6.",
            "Award one point per correct verdict with reason. For A, give one point for 1/6 and one for explaining why. For B, give one for both new fractions and one for explaining trials 3 and 6.")) <= 664
    else:
        intro = t(
            "Sáu lượt giả lập. Chỉ tính đạt khi robot tự mang và đặt hộp, tay đã rút, hộp đứng yên và đủ hai số đo. Sai số của hộp phải ≤ 10 mm và ≤ 5°. Dấu — nghĩa là thiếu số đo.",
            "Six synthetic attempts. To pass, the robot must carry and place the box unaided. The hand must withdraw and the box stay still. Both box errors must be measured and be ≤ 10 mm and ≤ 5°. A dash means missing data.")
        heading(175, t("Ghi Đạt hoặc Trượt và lý do vào cột cuối", "Write Pass or Fail and a reason in the last column"))
        labels = t(["Lượt", "Quan sát", "Vị trí", "Góc", "Kết luận và lý do"],
                   ["Trial", "Observation", "Position", "Angle", "Verdict and reason"])
        columns = [LEFT+5, LEFT+42, LEFT+240, LEFT+299, LEFT+350]
        pdf.setFillColor(TINT)
        pdf.rect(LEFT, H-212, RIGHT-LEFT, 23, fill=1, stroke=0)
        for x, label in zip(columns, labels):
            text(x, 205, label, 9, True)
        observations = {
            "steady": t("Robot tự đặt. Hộp đứng yên sau khi tay rút.", "Unaided. The box stayed still after the hand withdrew."),
            "moving": t("Tay vẫn chạm hộp. Hộp còn di chuyển.", "The hand still touches the box. The box is moving."),
            "help": t("Có người giúp đặt. Hộp đứng yên sau khi tay rút.", "An operator helped place the box. It stayed still after withdrawal."),
            "drop": t("Gắp được hộp nhưng làm rơi khi mang.", "The robot grasped the box but dropped it in transit."),
        }
        for i, (mm, deg, state) in enumerate(TRIALS):
            y = 230 + 45*i
            text(columns[0], y+5, str(i+1), 10, True)
            assert para(y, observations[state], columns[1], columns[2]-9, 9.5, 13) <= y+13
            text(columns[2], y+5, mm if mm == "—" else mm+" mm", 10)
            text(columns[3], y+5, deg if deg == "—" else deg+"°", 10)
            line(y+27)
        heading(512, t("A   Có bao nhiêu lượt đạt?   ____ / 6", "A   How many trials pass?   ____ / 6"))
        text(LEFT, 534, t("Vì sao chỉ đếm số lần robot tự đặt được hộp là chưa đủ?",
                          "Why is counting only unaided placements insufficient?"), 10)
        line(561)
        line(585)
        heading(615, t("B   Giữ 10 mm và đổi giới hạn góc", "B   Keep 10 mm and change the angle limit"))
        text(LEFT, 637, t("11°   ____ / 6       12°   ____ / 6       So sánh lượt 3 và 6. Giải thích kết quả.",
                          "11°   ____ / 6       12°   ____ / 6       Compare trials 3 and 6. Explain your results."), 10)
        line(661)
        line(685)

    assert para(117, intro, size=10.5) <= 147
    line(708)
    prefix = "" if language == "vi" else "/en"
    if teacher:
        url = f"https://vnrobo.com{prefix}/contact?interest=classes-projects#name"
        label = t("Trao đổi về lớp học", "Discuss a class")
        note = t("Nếu muốn tổ chức buổi thực hành, cho biết số học viên, lịch dự kiến và thiết bị sẵn có. Không gửi thông tin cá nhân của học viên.",
                 "For help running a session, share class size, timing and available devices. Leave out student personal information.")
    else:
        url = f"https://app.vnrobo.com{prefix}/lab-preview#height-task"
        label = t("Thử thêm với G1", "Try the G1 exercise")
        note = t("Khi có mạng, quét mã hoặc bấm liên kết để thử đổi giới hạn sai số độ cao. Dữ liệu G1 khác với sáu lượt đặt hộp trên phiếu.",
                 "When online, scan or click to change a height tolerance. This G1 exercise uses different data from the six placements above.")
    text(LEFT, 737, label + "   ↗", 12, True, TEAL)
    assert para(759, note, end=RIGHT-116, size=9.7) <= 789
    qr = QrCodeWidget(url, barWidth=96, barHeight=96, barBorder=4)
    drawing = Drawing(96, 96)
    drawing.add(qr)
    renderPDF.draw(drawing, pdf, RIGHT-96, H-810)
    pdf.linkURL(url, (LEFT, H-810, RIGHT, H-716), relative=0, thickness=0)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    for locale in ("vi", "en"):
        for instructor in (False, True):
            build(locale, instructor)
