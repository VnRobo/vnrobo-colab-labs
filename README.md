# VnRobo · G1 Control Lab

**[Thử G1 trong 30 giây](https://app.vnrobo.com/lab-preview#height-task)** · Không cần tài khoản hay GPU. Đặt dung sai ở 30 mm rồi giảm từng 1 mm. Mức nhỏ nhất nào vẫn đạt ở cả hai tư thế trong lượt chạy đã ghi?

**[Try G1 in 30 seconds](https://app.vnrobo.com/en/lab-preview#height-task)** · No account or GPU needed. Set the tolerance to 30 mm, then lower it by 1 mm at a time. What is the smallest value that works for both recorded poses?

- **Lớp học · Classroom** — [G1 · 20 phút / 20 min](#lớp-g1-trong-20-phút--20-minute-g1-class) · [Walk to Grasp · 15 phút / 15 min](#dạy-trong-15-phút--15-minute-classroom-activity)
- **Fleet Monitor** — [Thử gửi heartbeat trên CPU · Try heartbeats on CPU](#fleet-monitor--cpu)
- **Huấn luyện · Training** — [Hướng dẫn GPU](#tiếng-việt) · [GPU setup](#try-g1-first) · [Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_locomotion_training.ipynb) · [Tải notebook / Download](https://app.vnrobo.com/notebooks/g1_locomotion_training.ipynb)

## Walk to Grasp · Chấm sáu lượt đặt hộp

[Download walk-score.html · Tải bài thực hành](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/walk-score-v2/walk-score.html)

**VI** · Mở tệp trong trình duyệt có JavaScript. Với giới hạn 10 mm và 5°, hãy chọn Đạt hoặc Trượt cho từng lượt rồi bấm Chấm bài. Bấm **So sánh giới hạn**, thử 11° rồi 12°. Bảng giữ mốc lúc chấm và chỉ ra lượt đổi kết quả. Bấm **Về giới hạn lúc chấm** để khôi phục cả hai thanh trượt. Vì sao lượt 3 đổi kết quả nhưng lượt 6 vẫn trượt? Bạn có thể in bài đã chấm. Dữ liệu giả lập, không cần tài khoản. Chỉ các liên kết cuối trang cần mạng.

**EN** · Open the file in a browser with JavaScript and choose English. At 10 mm and 5°, mark each placement Pass or Fail and check your answers. Select **Compare limits**, then try 11° and 12°. The table keeps your original limits and identifies each trial that changed. Select **Restore graded limits** to return both sliders to their starting values. Why does trial 3 change while trial 6 still fails? Print the results for discussion. The data is synthetic. No sign-in is needed. Only the links at the bottom use the network.

### Dạy trong 15 phút · 15-minute classroom activity

[**Gói học viên · Student ZIP**](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/walk-student.zip) · [**Gói giáo viên · Teacher ZIP**](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/walk-teacher.zip)

**Thử thêm trong cả hai gói** · Mở `student/walk-target.html`. Kéo tâm hộp trên bản đồ để so sánh giới hạn 10 mm theo từng trục và theo bán kính, rồi tự chấm 5 lượt mới. Chọn **Xem phiếu tự chấm** để xem lại điểm sai trên bản đồ, tải phiếu .txt hoặc in một trang A4. Phiếu không tự gửi đi.

**Bonus in both ZIPs** · Open `student/walk-target.html`. Drag the box centre to compare a 10 mm limit per axis with a 10 mm radius, then predict five new placements. Select **Review my answers** to revisit mistakes on the map, save a .txt report or print one A4 page. No answers are sent automatically.

Giải nén để dùng ngoại tuyến. Gói học viên gồm bài HTML và phiếu A4 song ngữ. Trong gói giáo viên, mở `walk-votes.html` để đếm phiếu Đạt ở 10 mm và 5°, tìm lượt dễ nhầm và soạn yêu cầu hỗ trợ lớp. Giữ riêng đáp án. Chỉ phát thư mục `student` sau khi thảo luận theo cặp.
Sau khi thảo luận, hỏi lại cùng nhóm về lượt dễ nhầm. Nhập số phiếu Đạt lần hai để so sánh số phiếu đúng. Giữ nguyên số liệu lần đầu.

Extract before use. The student pack includes the offline lab and A4 sheets in Vietnamese and English. Open `walk-votes.html` in the teacher pack to tally Pass votes at 10 mm and 5°, identify common mistakes and draft a class request. Keep the keys separate. Share only the `student` folder after pair discussion.
After discussion, repeat a difficult trial with the same group. Enter the new Pass count to compare correct votes. Leave the first round unchanged.

| A4 · PDF | Tiếng Việt | English |
| --- | --- | --- |
| 01 | [Phiếu học viên](classroom/walk-student-vi.pdf) | [Student sheet](classroom/walk-student-en.pdf) |
| 02 | [Hướng dẫn và đáp án](classroom/walk-teacher-vi.pdf) | [Instructor guide and key](classroom/walk-teacher-en.pdf) |

In phiếu 01 cho từng người. Thảo luận theo cặp trước khi mở tệp HTML hoặc phát đáp án. [Trao đổi về lớp học](https://vnrobo.com/contact?interest=classes-projects#name).

Print sheet 01 for each student. Compare answers in pairs before opening the HTML or sharing the key. [Discuss a class](https://vnrobo.com/en/contact?interest=classes-projects#name).

<details>
<summary>Chấm xong mới mở · Vì sao cùng 3 mm và 2° mà kết quả khác nhau?</summary>

Ở mức 10 mm và 5°, **bạn có thể chấm đúng 6/6 dù robot chỉ đạt 1/6**. Thử che hai cột sai số rồi giải thích từng quyết định.

| Lượt | Điều cần kiểm tra | Đọc tiếp |
| --- | --- | --- |
| 1, 2 | Lượt 1 đạt. Ở lượt 2, tay vẫn chạm hộp và hộp còn dịch chuyển. Hai số đo giống lượt 1 chưa đủ để kết luận. | [14 · Đo sau khi rút tay](https://vnrobo.com/blog/wbm-walk-to-grasp-14-rl-precision-release) |
| 3 | Giữ 10 mm, đổi 11° lên 12°. Sai số 12° vừa chạm giới hạn nên lượt 3 đạt. Tổng tăng lên 2/6 dù robot vẫn làm y như cũ. | [9 · Đo tư thế hộp](https://vnrobo.com/blog/wbm-walk-to-grasp-9-precision-placement) |
| 4, 5 | Người vận hành giúp ở lượt 4. Robot làm rơi hộp khi mang ở lượt 5. Cả hai vẫn tính vào sáu lượt thử tự động. | [5 · Chấm cả lượt](https://vnrobo.com/blog/wbm-walk-to-grasp-5-benchmark-full-pipeline) |
| 6 | Thiếu số đo vị trí. Ghi là thiếu, đừng điền 0 mm. Lượt này không đủ bằng chứng để tính đạt. | [30 · Kiểm tra bằng chứng](https://vnrobo.com/blog/wbm-walk-to-grasp-30-field-release-evidence) |

**Thử thêm** · Nếu bỏ lượt 4 và 5, tỷ lệ ban đầu thành 1/4. Con số đó bỏ qua hai cách robot có thể thất bại. Khi so hai phiên bản, hãy giữ cùng tiêu chí và tính cả sáu lượt.

[Đọc đủ 30 phần Walk to Grasp](https://vnrobo.com/series/wholebody-walk-to-grasp)

</details>

<details>
<summary>Open after scoring · How can identical readings of 3 mm and 2° lead to different outcomes?</summary>

At 10 mm and 5°, **you can score 6/6 while the robot passes only 1/6**. Cover the two error columns and explain each decision.

| Trial | What to check | Read next |
| --- | --- | --- |
| 1, 2 | Trial 1 passes. In trial 2 the hand still touches the moving box. Matching trial 1’s readings is insufficient. | [14 · Measure after withdrawal](https://vnrobo.com/en/blog/wbm-walk-to-grasp-14-rl-precision-release) |
| 3 | Keep 10 mm and move from 11° to 12°. The 12° error now sits exactly on the limit. The total rises to 2/6 with no change in robot behavior. | [9 · Measure box pose](https://vnrobo.com/en/blog/wbm-walk-to-grasp-9-precision-placement) |
| 4, 5 | An operator helped in trial 4. The robot dropped the box in transit in trial 5. Both count toward the six attempts at autonomous placement. | [5 · Score the entire run](https://vnrobo.com/en/blog/wbm-walk-to-grasp-5-benchmark-full-pipeline) |
| 6 | The position error is missing. Leave it missing instead of entering 0 mm. There is too little evidence to award a pass. | [30 · Review the evidence](https://vnrobo.com/en/blog/wbm-walk-to-grasp-30-field-release-evidence) |

**Try this** · Dropping trials 4 and 5 changes the original rate to 1/4. That hides two ways the robot can fail. When comparing versions, keep the criteria fixed and count all six attempts.

[Read all 30 parts of Walk to Grasp](https://vnrobo.com/en/series/wholebody-walk-to-grasp)

</details>

## Lớp G1 trong 20 phút · 20-minute G1 class

[Tải gói ngoại tuyến · Download the offline kit (ZIP)](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/g1-class-guide.zip)

Trong gói ZIP, kế hoạch soạn sẵn yêu cầu hướng dẫn theo số học viên, ngôn ngữ và số máy. Bạn quyết định có sao chép và dán vào trang liên hệ hay không.

The ZIP planner drafts a guide request using class size, worksheet languages and device availability. You choose whether to copy it into the contact form. · [Chỉ lấy công cụ · Planner only](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/g1-class-v1)

Giải nén cả thư mục rồi mở `g1-class.html`. Nhập số học viên dùng từng ngôn ngữ và số máy có mạng. Nếu không có mạng, nhập 0 máy. Mở hai phiếu Việt, Anh và trang thẻ song ngữ ngay trong kế hoạch để in theo số lượng đã tính.

Extract all four files together and open `g1-class.html`. Enter the learner count for each language and the number of connected devices. Enter zero devices for a paper class. Open the Vietnamese and English worksheets and bilingual cards from the plan to print the suggested quantities.

## Start with two readings · Bắt đầu với hai số đo

[Thử ngưỡng ±16 mm trên hai mốc G1](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_sampling.ipynb#scrollTo=g1-limit) · [Does an average error below 16 mm mean both checkpoints pass?](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_sampling.ipynb#scrollTo=g1-limit)

[Vì sao thêm 1 ms lại mất kết quả ở giây thứ 10?](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_sampling.ipynb#scrollTo=g1-ten) · [Why can one more millisecond leave the ten-second reading blank?](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_sampling.ipynb#scrollTo=g1-ten)

[Open the sampling experiment in Colab · Mở bài lấy mẫu trong Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_sampling.ipynb) · [Download for Jupyter · Tải cho Jupyter](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/g1_sampling.ipynb)

[Tải hai bài G1 ngoại tuyến · Download both offline G1 exercises](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/g1-sampling-v2/g1-sampling.html)

**ZIP · 15 phút / 15 minutes** · [Học viên / Student](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/g1-student.zip) · [Giáo viên có đáp án / Teacher with keys](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/classroom/g1-teacher.zip)

Giải nén rồi mở `session.html` trong gói giáo viên để tính số phiếu, chia nhóm và soạn yêu cầu tư vấn cho bài lấy mẫu 15 phút. Chỉ chia sẻ thư mục `student` với học viên. Trong đó có bài HTML và phiếu PDF tiếng Việt, tiếng Anh.

Extract the teacher ZIP and open `session.html` to plan copies, form groups and draft a support request for the 15-minute sampling lesson. Share only the `student` folder with learners. It contains the HTML lab and both Vietnamese and English worksheets.

**Thực hành trên giấy · Paper lab (15 min)**

| G1 · A4 | Tiếng Việt | English |
| --- | --- | --- |
| 01 | [Phiếu học viên](classroom/sampling-student-vi.pdf) | [Student sheet](classroom/sampling-student-en.pdf) |
| 02 | [Đáp án và thang điểm](classroom/sampling-teacher-vi.pdf) | [Answer key and scoring](classroom/sampling-teacher-en.pdf) |

In phiếu 01 cho mỗi người. Làm theo cặp, so sánh ba lịch lấy mẫu rồi tính chiều cao ở giây thứ 10. Có thể làm trọn bài không cần máy. Giữ riêng đáp án 02 đến khi thảo luận.

Print sheet 01 for each learner. In pairs, compare three sampling schedules and estimate base height at ten seconds. No device is needed. Save key 02 for the discussion.

**Thử thêm 1 ms · One more millisecond**

Ở bài 02, giữ mẫu trước ở chế độ đứng. Dự đoán xem có thể tính chiều cao đế robot ở giây thứ 10 khi mẫu mới trễ 150 ms hay không. Bấm **+1 ms** và thử lại. Điều gì thay đổi khi mẫu trước bị thiếu?

In exercise 02, keep the previous sample at Standing. Predict whether you can report base height at ten seconds if the new sample arrives 150 ms late. Press **+1 ms** and try again. What changes if the previous reading is missing?

**VI** · Không dùng Colab? Tải tệp HTML rồi mở bằng trình duyệt có JavaScript. Bạn có thể ngắt mạng sau khi tải. Nếu điện thoại chỉ hiện bản xem trước, hãy mở tệp bằng trình duyệt trên máy tính.

**EN** · Prefer to work offline? Save the HTML file and open it in a browser with JavaScript enabled. You can disconnect after downloading. If your phone only shows a preview, open the file in a desktop browser.

How can a sensor miss a 20 mm deviation? Predict the largest deviation in `prediction_mm`, then change the sampling interval on a synthetic trace. The notebook shows when the first peak was observed. Compare the result with the two checkpoints in [G1 Preview](https://app.vnrobo.com/en/lab-preview#lab-preview-worksheet). Python 3, CPU only. Colab may require Google sign-in.

Vì sao cảm biến có thể bỏ sót sai lệch 20 mm? Dự đoán độ lệch lớn nhất ở `prediction_mm`, thử đổi bước lấy mẫu trên dữ liệu giả lập rồi xem thời điểm đầu tiên đạt đỉnh. Đối chiếu với hai mốc trong [G1 Preview tiếng Việt](https://app.vnrobo.com/lab-preview#lab-preview-worksheet). Chỉ cần Python 3 và CPU. Colab có thể yêu cầu đăng nhập Google.

## Try an ONNX import without a GPU · Thử nhập ONNX không cần GPU

**1 · [Run the CPU exercise in Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_parity.ipynb) · [Thử trên CPU trong Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_parity.ipynb)**

Compare 98 samples before training. Change one reference action and see when the error crosses the limit. Then find two swapped joint columns and check your repair against all 98 samples. The exercise uses an untrained model and synthetic inputs. No VnRobo account needed. Google may require sign-in. You can also [download the notebook](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/g1_parity.ipynb) for Jupyter.

Đối chiếu 98 mẫu trước khi huấn luyện. Thay một giá trị tham chiếu để xem khi nào sai số vượt ngưỡng. Sau đó tìm hai cột khớp bị đảo vị trí và kiểm tra cách sửa trên cả 98 mẫu. Bài tập dùng mô hình chưa huấn luyện và dữ liệu giả lập. Không cần tài khoản VnRobo. Google có thể yêu cầu đăng nhập. Bạn cũng có thể [tải notebook](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/g1_parity.ipynb) để chạy trong Jupyter.

**2 · Try the same model in the browser · Thử cùng mô hình trong trình duyệt**

- Sign in to [Control Lab](https://app.vnrobo.com/en/dashboard/control-lab). Under **Check your exported policy**, choose **Try the sample model**. Look for **Actor check passed**, 98 samples and an actor SHA-256 starting with `93bde0db`. Choose **Open custom policy scene** to explore the simulation.
- Đăng nhập [Control Lab tiếng Việt](https://app.vnrobo.com/dashboard/control-lab). Trong **Kiểm tra policy đã xuất**, chọn **Thử với mô hình mẫu**. Tìm dòng **Actor đạt kiểm tra**, 98 mẫu và SHA-256 bắt đầu bằng `93bde0db`. Chọn **Mở scene cho policy riêng** để thử mô phỏng.

The robot may fall. Use only in simulation. Never deploy to hardware. Robot có thể ngã. Chỉ dùng trong mô phỏng, không dùng trên robot thật.

**Optional · Tùy chọn** — [Download the G1 demo ZIP · Tải ZIP mẫu G1](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/demo/g1-import-demo.zip) (9 KB). To practice manual import, extract it and select the [four files](#four-files) in `onnx-export` together. Để tập nhập thủ công, giải nén và chọn cùng lúc [bốn tệp](#four-files) trong `onnx-export`.

[How the demo works · Cách tạo bộ mẫu](demo/README.md)

## Fleet Monitor · CPU

[Ước tính số heartbeat trong một ca](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-shift) · [Plan heartbeat traffic for a shift](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-shift)

**VI** · Nếu mất 4 heartbeat liên tiếp, chu kỳ 60 giây khiến hai lần nhận cách nhau đúng 300 giây. Trong ô tính theo ca, chọn `missed_reports = 4` rồi tăng `extra_delay_s` từ 0 lên 1. So sánh số lượt cần thêm để tránh vượt ngưỡng ngoại tuyến.

**EN** · Four consecutive lost heartbeats at a 60-second interval put arrivals exactly 300 seconds apart. In the shift planner set `missed_reports = 4`, then raise `extra_delay_s` from 0 to 1. Compare how many more sends it takes to stay within the timeout.

**VI** · Bài tập chọn gói trên Colab so sánh 3 robot gửi mỗi 60 giây với mỗi 30 giây. Đặt giới hạn 3.000 lượt trong 8 giờ rồi bật `prefer_speed` để xem khi nào cần nâng gói.

**EN** · Compare three robots reporting every 60 or 30 seconds in Colab. Set a budget of 3,000 sends over eight hours, then enable `prefer_speed` to see when a higher tier is needed.

**VI** · [Ước tính ngay trên web](https://app.vnrobo.com/#pricing) không cần đăng nhập. Nhập 75 robot và mở phần ước tính theo ca. Trên Colab, thử tìm chu kỳ nhanh nhất cho ca 8 giờ với tối đa 40.000 lượt gửi. Nếu mỗi robot cần gửi ít nhất một lần trong 30 giây, bạn cần thêm bao nhiêu lượt?

**EN** · [Estimate on the web](https://app.vnrobo.com/en#pricing) without signing in. Enter 75 robots and expand the shift estimate. In Colab, find the fastest reporting interval for an 8-hour shift capped at 40,000 sends. How many more sends do you need if each robot must report at least once every 30 seconds?

[Thử mất phản hồi sau khi gửi heartbeat](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-receipt) · [Simulate a lost heartbeat reply](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-receipt)

[Hướng dẫn gửi một lần bằng Python](https://github.com/VnRobo/vnrobo-agent/blob/main/BAT-DAU.md) · [Send once from your computer](https://github.com/VnRobo/vnrobo-agent/blob/main/README.md)


[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

[Thử ba heartbeat trên Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-samples). Đổi một tín hiệu bị mất thành trạng thái offline và xem vì sao tỷ lệ mẫu online giảm từ 100% xuống 67%. Chạy riêng ô này, không cần token.

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

[Try three heartbeats in Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-samples). Replace a missing message with an offline report to see why the online sample share drops from 100% to 67%. Run this cell on its own without a token.

**Ba cảnh báo, mấy đợt pin yếu?** [Thử trên Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-runs) với năm số đo giả lập. Chạy ô cảnh báo trước, sau đó đổi `trial_limit` từ 25 sang 15 và chạy lại ô đếm. Tải `battery.csv` trong kết quả và chọn lần đo 3 trong trình đọc bên dưới.

**Three alerts, how many low battery episodes?** [Try five readings in Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-runs). Run the alert cell first, then compare `trial_limit` values of 25 and 15 in the counting cell. Download `battery.csv` from the output and select reading 3 in the viewer below.

[Xem biểu đồ và các đợt pin yếu từ CSV](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v4) · [Chart a local CSV and find low battery episodes](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v4)

Thử đổi ngưỡng 20% thành 25% trong bảng mô phỏng. Với mẫu có sẵn, cảnh báo đầu tiên chuyển từ lần đo 6 sang lần đo 5. Fleet vẫn dùng 20%.

Compare 20% with 25% in the simulation. On the sample, the first alert moves from reading 6 to reading 5. Fleet still uses 20%.

Dùng dữ liệu mẫu hoặc CSV của bạn để lọc cảnh báo trên trình duyệt, ngay cả khi ngoại tuyến. Chọn lần đo thứ 8 của mẫu (9%) và so sánh 5:00 với 5:01. CSV không có dấu thời gian nên bạn tự đặt thời gian giả lập.

Explore the sample or filter alerts in your own CSV offline in a browser. For sample reading 8 (9%), compare 5:00 with 5:01. You set the simulated time because the CSV has no timestamps.

[Tải bài xếp cảnh báo ngoại tuyến](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-triage-v2/fleet-triage.html) · Mở tệp HTML bằng trình duyệt có JavaScript. Chọn một trong ba robot rồi thử thay đổi mức pin và thời gian. Mở lại số đo AMR-01 trong Fleet hoặc chạy thử bằng Python. Không cần tài khoản.

[Download the offline Fleet lab](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-triage-v2/fleet-triage.html) · Open the HTML file in a browser with JavaScript enabled. Pick one of three robots and change its battery reading and age. Replay AMR-01 in Fleet or with Python. No sign-in needed.

[Thử gửi hai tín hiệu pin](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb) trong trình duyệt. Dùng CPU, không cần robot hoặc tài khoản Fleet. Tín hiệu chỉ đi trong phiên Colab. Ở bài tập tiếp theo, thử đổi tuổi tín hiệu từ 6 phút về 5 phút khi pin còn 9% và so sánh cảnh báo. Sau đó dự đoán robot nào đứng đầu danh sách cảnh báo và thử gửi tín hiệu mới trong mô phỏng ba robot.

[Try two battery readings](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb) in a CPU runtime. No robot or Fleet account is required. Both heartbeats stay inside the runtime. In the next exercise, compare alerts at 9% battery when the reading is six minutes old versus five. Then predict which alert comes first in a three-robot fleet and simulate a fresh heartbeat. You can also [download the notebook](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/fleet_trial.ipynb) and open it in Jupyter with Python 3 and requests.

## Try G1 first

[Explore a sample run](https://app.vnrobo.com/en/lab-preview) in your browser without signing in or using a GPU. To train your own policy, open [the training notebook](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_locomotion_training.ipynb). If Colab cannot load it, download the notebook and upload it to Colab.

1. Select a GPU runtime with Python 3.11 or later. Check your Colab limits and charges before starting. Run setup and inspect the environment first. After a requested restart, resume at the runtime check.
2. Start PPO training when ready. To use the resulting checkpoint in Control Lab, run **Evaluate the checkpoint**, then **Export the actor to ONNX**. Run the download cell again after export, before disconnecting.
3. Keep the evidence ZIP private. It can contain logs, local paths and checkpoints. Prepare just the [four files](#four-files) below.
4. Sign in to [Control Lab](https://app.vnrobo.com/en/dashboard/control-lab). Under **Check your exported policy**, select all four files together. After the browser verifies them, choose **Open custom policy scene**.

An interrupted run may still produce a ZIP for diagnosis. If the export is missing, check the training and evaluation results. The Playground scene differs from the built-in Unitree scene. A successful import does not establish that the robot can walk or that a policy is safe on hardware.

## Tiếng Việt

[Xem lượt chạy G1 mẫu](https://app.vnrobo.com/lab-preview) ngay trên trình duyệt, không cần đăng nhập hay GPU. Để tự huấn luyện, [mở Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/g1_locomotion_training.ipynb). Nếu Colab không mở được từ GitHub, [tải notebook](https://app.vnrobo.com/notebooks/g1_locomotion_training.ipynb) rồi tải lên Colab.

1. Chọn GPU và Python từ 3.11. Kiểm tra hạn mức và chi phí Colab trước khi chạy. Cài đặt rồi kiểm tra môi trường. Nếu Colab yêu cầu khởi động lại, tiếp tục từ ô kiểm tra runtime.
2. Khi sẵn sàng, chạy ô huấn luyện PPO. Để dùng kết quả trong Lab, chạy lần lượt **Evaluate the checkpoint** và **Export the actor to ONNX**. Chạy lại ô tải ZIP sau khi xuất và trước khi ngắt kết nối.
3. Giữ riêng tệp ZIP vì có thể chứa nhật ký, đường dẫn trên máy và checkpoint. Chuẩn bị [bốn tệp](#four-files) bên dưới.
4. Đăng nhập [Control Lab tiếng Việt](https://app.vnrobo.com/dashboard/control-lab). Trong **Kiểm tra policy đã xuất**, chọn cùng lúc cả bốn tệp. Sau khi trình duyệt kiểm tra xong, chọn **Mở scene cho policy riêng**.

Lượt chạy bị ngắt vẫn có thể tạo ZIP để tìm lỗi. Nếu thiếu tệp xuất, hãy xem lại kết quả huấn luyện và đánh giá. Cảnh Playground khác cảnh Unitree tích hợp. Nhập thành công chưa chứng minh robot đi được hoặc đủ an toàn để chạy trên phần cứng.

## Four files

| File · Tệp | Purpose · Nội dung |
| --- | --- |
| `actor.onnx` | Policy network · Mạng điều khiển |
| `manifest.json` | Model details and hashes · Thông tin và mã băm |
| `control-contract.json` | Sensor and action order · Thứ tự cảm biến và hành động |
| `parity-vectors.json` | 98 reference samples · 98 mẫu đối chiếu |

Select the files in `onnx-export` after extracting your own ZIP, or [save prepare_lab.py](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/prepare_lab.py) beside the ZIP and run this offline command with Python 3.10 or later.

Chọn các tệp trên trong thư mục `onnx-export` sau khi giải nén ZIP của bạn. Hoặc [lưu prepare_lab.py](https://raw.githubusercontent.com/VnRobo/vnrobo-colab-labs/main/prepare_lab.py) cạnh ZIP và chạy lệnh ngoại tuyến sau với Python từ 3.10.

```bash
python3 prepare_lab.py --check-only vnrobo-g1-training-evidence.zip
python3 prepare_lab.py vnrobo-g1-training-evidence.zip
```

The first command checks your ZIP without writing files. It checks sizes, both hashes, the pinned G1 scene and control contract, joint order, and all 98 samples. Each sample must contain 103 observations and 29 actions. If you see `Sample 98, actions`, the last sample failed. Export and download again from the current notebook. Keep your original ZIP private.

Run the second command to repeat the checks and copy just the four inputs to a new `g1-lab-…` folder beside the ZIP. The tool never runs the actor. Control Lab still needs to compare the model outputs with the reference actions.

Lệnh đầu kiểm tra ZIP mà không ghi tệp. Công cụ kiểm tra dung lượng, hai mã băm, cảnh G1, cấu hình điều khiển, thứ tự khớp và cả 98 mẫu. Mỗi mẫu cần 103 giá trị quan sát và 29 giá trị hành động. Nếu thấy `Sample 98, actions`, phần hành động của mẫu cuối có lỗi. Hãy xuất và tải lại từ notebook hiện tại. Giữ riêng ZIP gốc.

Chạy lệnh thứ hai để kiểm tra lại và chép đúng bốn tệp vào thư mục mới `g1-lab-…` cạnh ZIP. Công cụ không chạy mô hình. Control Lab vẫn cần đối chiếu đầu ra của mô hình với các hành động tham chiếu.
