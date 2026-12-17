[**Tải bài ngoại tuyến · Download the offline lab**](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-triage-v2/fleet-triage.html) · `fleet-triage.html`

### Tiếng Việt

Ở bước 3, mở lại số đo AMR-01 trong Fleet hoặc chạy lệnh Python ngoại tuyến sau khi kiểm tra tệp.

Mở tệp đã tải bằng trình duyệt có JavaScript. Bài dùng dữ liệu giả lập, không cần tài khoản hay phần cứng. Dự đoán cảnh báo nào đứng đầu. Giữ pin ở 9% rồi đổi tuổi số đo từ 5 lên 6 phút.

[Xem biểu đồ pin từ CSV trên máy](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v3)

Kiểm tra riêng AMR-01 trong Fleet Monitor. So sánh mức pin 9% ở [phút thứ 5](https://app.vnrobo.com/#fleet-sample/9/5) và [phút thứ 6](https://app.vnrobo.com/#fleet-sample/9/6). Cảnh báo nào được ưu tiên ở mỗi thời điểm?

**Ba robot trực ca 8 giờ.** Mỗi robot gửi một heartbeat mỗi 30 giây, bắt đầu ngay đầu ca và dừng trước khi hết ca. Nếu không gửi lại, cả đội gửi bao nhiêu lượt?

<details>
<summary>Xem cách tính và thử đổi chu kỳ</summary>

Mỗi robot gửi 8 × 3.600 ÷ 30 = 960 lần. Cả đội gửi **2.880 lượt**. Đổi sang 60 giây thì còn **1.440 lượt**. Đây là số lượt gửi theo lịch.

</details>

[Kiểm tra trên bảng giá](https://app.vnrobo.com/#pricing) · Nhập 3 robot, chọn 30 giây và mở phần ước tính theo ca. Đổi sang 60 giây. Gói được gợi ý thay đổi thế nào?

[Thử đặt giới hạn lượt gửi trên Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-shift)

[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

Bạn có thể ngắt mạng sau khi lưu tệp. Nếu điện thoại chỉ hiện bản xem trước, hãy mở tệp bằng trình duyệt.

### English

In step 3, open the AMR-01 reading in Fleet or run the offline Python preview after verifying the file.

Open the saved file in a browser with JavaScript enabled and choose **English**. The exercise uses synthetic data. No sign-in or hardware is needed. Predict which alert comes first. Keep the battery at 9% and change the reading age from 5 to 6 minutes.

[Chart a local battery CSV](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v3)

Check AMR-01 on its own in Fleet Monitor. Compare 9% battery at [minute 5](https://app.vnrobo.com/en#fleet-sample/9/5) and [minute 6](https://app.vnrobo.com/en#fleet-sample/9/6). Which alert takes priority at each point?

**Three robots work an 8-hour shift.** Each sends a heartbeat every 30 seconds, starting at the beginning of the shift and stopping just before it ends. Without retries, how many sends does the fleet schedule?

<details>
<summary>Check the arithmetic and try another interval</summary>

Each robot sends 8 × 3,600 ÷ 30 = 960 heartbeats. The fleet schedules **2,880 sends**. At 60 seconds the total drops to **1,440 sends**.

</details>

[Check the pricing page](https://app.vnrobo.com/en#pricing) · Enter 3 robots, select 30 seconds and expand the shift estimate. Switch to 60 seconds. How does the suggested plan change?

[Set a send budget in Colab](https://colab.research.google.com/github/VnRobo/vnrobo-colab-labs/blob/main/fleet_trial.ipynb#scrollTo=fleet-shift)

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

You can disconnect after saving the file. If your phone shows a preview, open the file in a browser.

SHA-256 `589355f88a4ccfa29842b7d7dfd1584e5910e8d6e2dbbe5c934b237b7209e7e9`
