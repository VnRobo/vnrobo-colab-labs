[Thử ngưỡng pin khác với bản v4 · Compare thresholds in v4](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v4)

[**Tải trình đọc CSV · Download the offline CSV viewer**](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-battery-v3/fleet-battery.html)

### Tiếng Việt

Mở tệp HTML bằng trình duyệt có JavaScript. Chọn lần đo thứ 8 của mẫu. Robot báo pin 9% rồi ngừng gửi. Chọn **5:00** để thấy cảnh báo pin khẩn cấp, rồi **5:01** để thấy cảnh báo mất tín hiệu. Lúc này 9% chỉ là số đo cuối. Hãy kiểm tra kết nối trước khi kết luận về pin hiện tại.

Thử CSV UTF-8 của bạn với một cột `batteryLevel`, 1–200 số nguyên từ 0 đến 100, tối đa 8192 byte. Thời gian do bạn đặt vì tệp không có dấu thời gian. Biểu đồ và các đợt pin yếu giữ nguyên. Tệp ở lại trên máy.

Khi có mạng, so sánh mẫu Fleet [5 phút](https://app.vnrobo.com/#fleet-sample/9/5) và [6 phút](https://app.vnrobo.com/#fleet-sample/9/6).

[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

### English

Open the HTML file in a browser with JavaScript. Select sample reading 8. The robot reported 9% and went silent. Choose **5:00** for a critical battery alert, then **5:01** for a missing heartbeat. The last report still says 9%. Check connectivity before drawing conclusions about the current charge.

Try a UTF-8 CSV with one `batteryLevel` column, 1–200 whole numbers from 0 to 100 and at most 8192 bytes. Set the simulated time yourself because the file contains no timestamps. The chart and low battery episodes stay unchanged. The file stays on your device.

When online, compare the Fleet sample at [five minutes](https://app.vnrobo.com/en#fleet-sample/9/5) and [six minutes](https://app.vnrobo.com/en#fleet-sample/9/6).

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

SHA-256 `814c5e7006fecf4907e0cf54a0c4f2b59a3dc26b81ba74019fe874de2b596c18`
