# G1 import demo · Bộ mẫu nhập G1

The small ONNX graph selects observation indices 12 through 40, multiplies each value by −0.125 and applies tanh. It has no learned weights. The 98 inputs are synthetic. The first is all zeros and the other 97 exercise different nonzero values. Passing this check demonstrates file compatibility and numerical agreement on these inputs. It says nothing about balance or walking.

Mô hình ONNX lấy các giá trị quan sát từ chỉ số 12 đến 40, nhân từng giá trị với −0,125 rồi áp dụng hàm tanh. Mô hình không có trọng số đã học. Mẫu đầu chứa toàn số 0, 97 mẫu còn lại dùng các giá trị khác nhau. Kiểm tra thành công cho thấy các tệp tương thích và kết quả tính toán khớp trên bộ mẫu này. Khả năng giữ thăng bằng và đi bộ chưa được đánh giá.

## Rebuild locally · Tạo lại trên máy

Use a disposable Python 3.12 environment in the repository root. These steps rebuild the ZIP without training, a GPU or a Fleet account. Extract the resulting ZIP for [the import exercise](../README.md).

Dùng môi trường Python 3.12 riêng và chạy ở thư mục gốc của kho mã. Các lệnh này tạo lại ZIP mà không cần huấn luyện, GPU hoặc tài khoản Fleet. Giải nén ZIP để [thử nhập tệp](../README.md).

```sh
python -m pip install onnx==1.19.1
python demo/build.py
python prepare_lab.py --check-only demo/g1-import-demo.zip
python -m unittest test_prepare_lab
```

The [control contract](control-contract.json) records the scene, joint order, timing and asset hashes used by the [notebook exporter](../g1_locomotion_training.ipynb). The ZIP contains no meshes, training logs or checkpoints. The archive is for simulation only.

[Tệp cấu hình](control-contract.json) ghi lại cảnh, thứ tự khớp, thời gian và mã băm tài nguyên theo [ô xuất của notebook](../g1_locomotion_training.ipynb). ZIP không chứa lưới 3D, nhật ký huấn luyện hoặc checkpoint. Chỉ dùng ZIP cho mô phỏng.

- [MuJoCo Playground G1 source](https://github.com/google-deepmind/mujoco_playground/tree/4057c147714b6ac09b395377f1a1724bbeacc4d3/mujoco_playground/_src/locomotion/g1)
- [MuJoCo Menagerie Unitree G1 source](https://github.com/google-deepmind/mujoco_menagerie/tree/1b86ece576591213e2b666ebf59508454200ca97/unitree_g1)

## What happens after import? · Sau khi nhập thì sao?

Predict whether passing all 98 checks means the robot will stand. Open the custom scene, press **Run**, and note the simulated time and stop reason. In a reference run with the Control Lab controller and MuJoCo WASM 3.3.8, the robot tipped over after 69 steps (1.38 simulated seconds). The graph matched the reference calculations, but it never learned balance. Your timing may vary.

Hãy dự đoán liệu robot có đứng vững sau khi vượt qua 98 lần kiểm tra. Mở cảnh mô phỏng, cho chạy rồi ghi lại thời gian mô phỏng và lý do dừng. Trong lần thử với bộ điều khiển Control Lab và MuJoCo WASM 3.3.8, robot ngã sau 69 bước (1,38 giây mô phỏng). Phép tính của mô hình khớp với kết quả tham chiếu nhưng mô hình chưa học giữ thăng bằng. Thời điểm dừng của bạn có thể khác.
