"""Build single-page G1 printouts with the same fonts and palette as the Walk lab."""
from build_walk import (
    A4, OUT, H, LEFT, RIGHT, INK, TEAL, GRAY, RULE, TINT, Canvas, Drawing,
    QrCodeWidget, pdfmetrics, renderPDF,
)

RELEASE = "https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/g1-sampling-v2"


def build(locale, teacher):
    def t(vi, en):
        return vi if locale == "vi" else en

    role = "teacher" if teacher else "student"
    pdf = Canvas(str(OUT / f"sampling-{role}-{locale}.pdf"), pagesize=A4, invariant=1)
    pdf.setAuthor("VnRobo")
    title = t("Camera đã bỏ lỡ điều gì?", "What did the camera miss?")
    label = t("Giáo viên", "Teacher") if teacher else t("Học viên", "Student")
    pdf.setTitle(f"G1 · {label} · {title}")

    def text(x, y, value, size=10, bold=False, color=INK, end=RIGHT):
        font = "Bold" if bold else "Body"
        if x + pdfmetrics.stringWidth(value, font, size) > end + 0.01:
            raise ValueError(value)
        pdf.setFont(font, size)
        pdf.setFillColor(color)
        pdf.drawString(x, H-y, value)

    def rule(y, x=LEFT, end=RIGHT):
        pdf.setStrokeColor(RULE)
        pdf.setLineWidth(0.6)
        pdf.line(x, H-y, end, H-y)

    def table(top, widths, rows):
        for i, row in enumerate(rows):
            y = top + 31*i
            if i == 0:
                pdf.setFillColor(TINT)
                pdf.rect(LEFT, H-y-31, RIGHT-LEFT, 31, stroke=0, fill=1)
            x = LEFT
            for width, cell in zip(widths, row, strict=True):
                text(x+7, y+20, cell, 9.5, i == 0, TEAL if i == 0 else INK, x+width-4)
                x += width
            rule(y+31)

    text(LEFT, 43, f"VnRobo    /    G1     •     {label}     /     15 min", 11, True, TEAL)
    text(LEFT, 79, title, 22, True)
    text(LEFT, 103, t("Dữ liệu mô phỏng. Làm theo cặp trên giấy, sau đó kiểm tra bằng bài G1 v2.",
                      "Synthetic data. Work in pairs on paper, then check with the G1 v2 lab."), 10, color=GRAY)
    rule(119)
    text(LEFT, 147, t("01    Cùng chuyển động, ba cách đo", "01    One motion, three sampling schedules"), 14, True)
    text(LEFT, 169, t("Độ lệch = chiều cao đế − 700 mm. Từ 400 đến 800 ms, chuyển động lặp lại.",
                      "Deviation = base height − 700 mm. The motion repeats from 400 to 800 ms."))
    table(183, [110]+[51]*8, [
        [t("Thời điểm (ms)", "Time (ms)")] + [str(i*50) for i in range(8)],
        [t("Độ lệch (mm)", "Deviation (mm)")] + "0 +10 +20 +10 0 −10 −20 −10".split(),
    ])
    text(LEFT, 268, t("Ghi các thời điểm camera đo cho từng hàng trong 400 ms đầu (không tính mốc 400 ms).",
                      "List each row’s sample times in the first cycle, excluding the 400 ms endpoint."))
    text(LEFT, 285, t("Ghi độ lệch lớn nhất theo trị tuyệt đối. Vì sao hàng A dễ gây hiểu lầm?",
                      "Record the largest absolute deviation. Why could row A mislead you?"))
    schedules = [("A", "200", "0", "0, 200", "0 mm"),
                 ("B", "100", "0", "0, 100, 200, 300", "20 mm"),
                 ("C", "100", "50", "50, 150, 250, 350", "10 mm")]
    table(298, [48, 92, 88, 163, 130], [
        ["", t("Bước (ms)", "Step (ms)"), t("Bắt đầu (ms)", "Start (ms)"),
         t("Mốc đo (ms)", "Sample times (ms)"), t("Độ lệch lớn nhất", "Peak magnitude")],
        *[[a, b, c, d if teacher else "", e if teacher else ""] for a, b, c, d, e in schedules],
    ])
    if teacher:
        text(LEFT, 444, t("A chỉ đo lúc đế đi qua 700 mm. Hỏi lớp vì sao B và C cùng bước đo mà khác kết quả.",
                          "A only sees crossings of 700 mm. Ask why B and C differ despite equal intervals."))
    else:
        rule(449)
    text(LEFT, 481, t("02    Đế cao bao nhiêu ở giây thứ 10?", "02    How high was the base at 10 seconds?"), 14, True)
    text(LEFT, 505, t("Lượt khác, robot đứng. Mẫu trước mốc 10 s là 680 mm, sớm 50 ms. Mẫu sau là 720 mm.",
                      "New standing trial. A reading 50 ms before 10 s is 680 mm. The next one is 720 mm."))
    text(LEFT, 522, t("Chỉ nội suy giữa hai mẫu đứng cách nhau tối đa 200 ms. Gọi khoảng cách đó là D (ms).",
                      "Only interpolate between standing readings at most 200 ms apart. Call that gap D (ms)."))
    text(LEFT, 539, t("Nếu đủ điều kiện, tính 680 + (720 − 680) × 50 / D. Nếu không, ghi lý do.",
                      "If allowed, calculate 680 + (720 − 680) × 50 / D. Otherwise give a reason."))
    table(553, [145, 100, 276], [
        [t("Mẫu sau trễ", "Later sample delay"), "D (ms)", t("Kết quả hoặc lý do", "Result or reason")],
        ["150 ms", "200" if teacher else "", t("690 mm · nội suy", "690 mm · estimated") if teacher else ""],
        ["151 ms", "201" if teacher else "", t("Không xác định · 201 > 200", "Unavailable · 201 > 200") if teacher else ""],
    ])
    text(LEFT, 670, t("Nếu chỉ có mẫu 720 mm đúng lúc 10 s, bạn báo gì? Vì sao?",
                      "What if the only sample is 720 mm at exactly 10 s? Why?"), bold=True)
    if teacher:
        text(LEFT, 692, t("720 mm đo trực tiếp. Cho 1 điểm mỗi hàng đúng và 1 điểm cho câu cuối (tổng 6).",
                          "720 mm, directly measured. Give one point per correct row and one for this answer (6 total)."))
    else:
        rule(697)
    rule(718)
    if teacher:
        prefix = "/en" if locale == "en" else ""
        url = f"https://vnrobo.com{prefix}/contact?interest=classes-projects#name"
        heading = t("Tổ chức lớp G1", "Plan a G1 class")
        lines = [t("5 phút chọn mẫu, 5 phút tính, 5 phút đối chiếu theo cặp.",
                   "Allow 5 minutes each for sampling, calculation and pair review."),
                 t("Cần hỗ trợ? Gửi sĩ số, thiết bị và lịch dự kiến qua mã bên cạnh.",
                   "For help, share class size, available devices and timing.")]
    else:
        url = RELEASE
        heading = t("Kiểm tra sau khi làm", "Check your work")
        lines = [t("Khi có mạng, quét mã hoặc bấm vào đây. Trong Assets, tải",
                   "When online, scan or click here. Under Assets, download"),
                 t("g1-sampling.html rồi mở bằng trình duyệt. Thử cả hai bài.",
                   "g1-sampling.html and open it in a browser. Try both exercises.")]
    text(LEFT, 747, heading + "   ↗", 12, True, TEAL, RIGHT-105)
    for i, message in enumerate(lines):
        text(LEFT, 770+16*i, message, 10, end=RIGHT-105)
    drawing = Drawing(94, 94)
    drawing.add(QrCodeWidget(url, barWidth=94, barHeight=94, barBorder=4))
    renderPDF.draw(drawing, pdf, RIGHT-94, H-816)
    pdf.linkURL(url, (LEFT, H-816, RIGHT, H-722), thickness=0)
    pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    for language in ("vi", "en"):
        for instructor in (False, True):
            build(language, instructor)
