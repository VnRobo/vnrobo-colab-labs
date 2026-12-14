[**Tải trình đọc CSV · Download the offline CSV viewer**](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-battery-v1/fleet-battery.html) · `fleet-battery.html`

### Tiếng Việt

[Đếm đợt pin yếu và xem lần phục hồi với bản 2](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v2)

Mở tệp vừa tải trong trình duyệt có JavaScript. Bạn có thể ngắt mạng ngay sau khi tải. Xem mẫu hoặc chọn CSV để vẽ biểu đồ pin và lọc cảnh báo. Không cần cài Python, tạo tài khoản hay tải dữ liệu lên máy chủ.

Tệp CSV UTF-8 gồm một cột `batteryLevel`, từ 1 đến 200 số nguyên 0–100, tối đa 8192 byte. Mỗi dòng là một tín hiệu mới của robot trực tuyến. Số dòng cảnh báo có thể khác số sự cố.

[Thử tín hiệu cũ](https://app.vnrobo.com/#fleet-sample)

[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

### English

[See low battery episodes and recoveries in version 2](https://github.com/VnRobo/vnrobo-colab-labs/releases/tag/fleet-battery-v2)

Open the downloaded file in a browser with JavaScript enabled. You can disconnect after downloading. Use the sample or choose a CSV to chart battery readings and filter alerts. No Python, account or upload required.

Use a single UTF-8 column called `batteryLevel` with 1–200 whole percentages from 0 to 100, up to 8192 bytes. Each row represents a fresh reading from an online robot. Several alerts can describe the same incident.

[Try a stale reading](https://app.vnrobo.com/en#fleet-sample)

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

```csv
batteryLevel
20
10
9
45
```

SHA-256 `a525f5f1518e54a4cf4ef927db74974618802f07bb818772648b6e46ae30fa6b`
