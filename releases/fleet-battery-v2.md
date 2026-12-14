[**Tải trình đọc CSV · Download the offline CSV viewer**](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-battery-v2/fleet-battery.html) · `fleet-battery.html`

### Tiếng Việt

Mở tệp vừa tải trong trình duyệt có JavaScript. Bạn có thể ngắt mạng ngay sau khi tải. Xem mẫu hoặc chọn CSV để vẽ biểu đồ pin và lọc cảnh báo. Không cần cài Python, tạo tài khoản hay tải dữ liệu lên máy chủ.

Tệp CSV UTF-8 gồm một cột `batteryLevel`, từ 1 đến 200 số nguyên 0–100, tối đa 8192 byte. Mỗi dòng là một tín hiệu mới của robot trực tuyến. Thử mẫu bên dưới. Lần đo 2 và 3 cùng dưới 20% nên chỉ tính một đợt, thấp nhất 9%. Pin phục hồi ở lần 4 rồi giảm ở lần 5. Tệp kết thúc trước khi ghi nhận lần phục hồi tiếp theo.

[Thử tín hiệu cũ](https://app.vnrobo.com/#fleet-sample)

[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

### English

Open the downloaded file in a browser with JavaScript enabled. You can disconnect after downloading. Use the sample or choose a CSV to chart battery readings and filter alerts. No Python, account or upload required.

Use a single UTF-8 column called `batteryLevel` with 1–200 whole percentages from 0 to 100, up to 8192 bytes. Each row represents a fresh reading from an online robot. Try the CSV below. Readings 2 and 3 form one episode below 20%, with a minimum of 9%. Reading 4 recovers. Reading 5 starts a second episode with no recovery in the file.

[Try a stale reading](https://app.vnrobo.com/en#fleet-sample)

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

```csv
batteryLevel
20
10
9
45
19
```

SHA-256 `ca4eea6d59d2d392a03234c2387344b5286a5ae4623180cbbfaeccc93d508bbe`
