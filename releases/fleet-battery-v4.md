[**Tải trình đọc CSV v4 · Download the offline CSV viewer**](https://github.com/VnRobo/vnrobo-colab-labs/releases/download/fleet-battery-v4/fleet-battery.html)

### Tiếng Việt

Mở tệp HTML bằng trình duyệt có JavaScript. Trong bảng **So sánh ngưỡng pin yếu**, chọn 25%. Với dữ liệu mẫu, cảnh báo đầu tiên đến ở lần đo 5 thay vì 6. Đổi sang 15% rồi xem số lần đo có cảnh báo và số đợt pin yếu thay đổi ra sao.

Thử tệp CSV UTF-8 có một cột `batteryLevel`, gồm 20, 10, 9 và 45 trên bốn dòng riêng. Dưới 20% có hai số đo, dưới 25% có ba. Cả hai cách đều cho một đợt pin yếu. Tệp được đọc trên máy, tối đa 200 số nguyên từ 0 đến 100 và 8192 byte. Mô phỏng không đổi cấu hình Fleet.

Khi có mạng, thử ngưỡng thực tế với [pin 20%](https://app.vnrobo.com/#fleet-sample/20/0) và [pin 19%](https://app.vnrobo.com/#fleet-sample/19/0).

[Thiết lập robot thử](https://app.vnrobo.com/onboarding/robot) · [Yêu cầu báo giá Fleet](https://vnrobo.com/contact?interest=fleet-quote#name)

### English

Open the HTML file in a browser with JavaScript enabled. Choose English. In **Compare low battery thresholds**, select 25%. The sample gives its first alert at reading 5 instead of 6. Try 15% and compare the numbers of flagged readings and low battery episodes.

Try a UTF-8 CSV with one column named `batteryLevel` and four rows containing 20, 10, 9 and 45. Two readings fall below 20%, three below 25%. Both thresholds produce one episode. Files stay on your device. Use up to 200 integers from 0 to 100 and at most 8192 bytes. The simulation leaves Fleet settings unchanged.

When online, check the actual threshold with [20% charge](https://app.vnrobo.com/en#fleet-sample/20/0) and [19% charge](https://app.vnrobo.com/en#fleet-sample/19/0).

[Set up a test robot](https://app.vnrobo.com/en/onboarding/robot) · [Request a Fleet quote](https://vnrobo.com/en/contact?interest=fleet-quote#name)

SHA-256 `d64b611dca677d6d5a150df00ddc64b6fcd10de18cbade8f6b47a19151be3fbe`
