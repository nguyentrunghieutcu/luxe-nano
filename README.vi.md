<img src="demo/logo.svg" width="96" alt="">

# Luxe Nano

**Model 18 MB, biến câu lệnh ngắn tiếng Việt và tiếng Anh thành hành động có cấu trúc, chạy ngay trong trình duyệt.**

**[Dùng thử ngay trong trình duyệt](https://nguyentrunghieutcu.github.io/luxe-nano/)**, tải model trên [Hugging Face](https://huggingface.co/hieuhoccode/luxe-nano) hoặc đọc bản [English](README.md).

```text
"5 rưỡi chiều mai đón con, nhắc trước nửa tiếng"

intent     create_task
tên việc   "đón con"
khi nào    "5 rưỡi chiều mai"
nhắc       "trước nửa tiếng"
```

- **Chạy trên máy người dùng.** Không cần API key, máy chủ hay card đồ hoạ. Khoảng 5 mili giây mỗi câu trên một luồng CPU.
- **Chỉ trích chữ, không tự viết.** Model chỉ vào đúng chữ người dùng đã gõ nên không bịa ra tên việc hay ngày giờ.
- **23 lệnh.** Việc cần làm, nhắc nhở, ghi chú, tập trung, hẹn giờ, nhạc, thời tiết, hình nền, mở trang web và tìm kiếm.
- **Hiểu cách gõ thật.** Tiếng Việt có dấu, không dấu, từ vùng miền, tiếng Anh và kiểu viết tắt như "9h", "45p".
- **Hợp với extension.** Một module ES và ONNX Runtime Web, chạy được với Manifest V3.

## Dùng khi nào

Hợp với ô thêm việc nhanh, thanh lệnh, trợ lý cho việc cần làm, nhắc nhở, ghi chú và hẹn giờ. Model **không** trò chuyện, trả lời câu hỏi, viết hay tóm tắt.

## Cài và chạy

```bash
npm install github:nguyentrunghieutcu/luxe-nano onnxruntime-web
```

```js
import * as ort from "onnxruntime-web";
import { createLuxeNano } from "luxe-nano";

// Chép hai file trong node_modules/luxe-nano/model/ tới nơi trang của bạn tải được.
const model = new Uint8Array(await (await fetch("luxe-nano.onnx")).arrayBuffer());
const vocab = await (await fetch("vocab.json")).json();

const nano = await createLuxeNano({ ort, model, vocab });
await nano.parse("mai 9h nhắc mình gọi khách");
```

Ngày giờ được trả về đúng như người dùng viết ("mai 9h"); đổi ra thời điểm cụ thể là việc của code bạn. Cách dùng trong Chrome extension và bảng đầy đủ các intent nằm ở [README tiếng Anh](README.md#in-a-chrome-extension).

## Độ chính xác

Một câu chỉ tính đúng khi intent, mọi thuộc tính và mọi đoạn trích đều đúng hoàn toàn.

| Đề | Số câu | Đúng hoàn toàn |
|---|---|---|
| `eval/test.tsv`, đề thi: người viết không thấy dữ liệu huấn luyện, lỗi không được xem | 159 | **83,0%** |
| `eval/people.tsv`, nửa còn lại của đề đó, có dùng lúc phát triển | 183 | 90,7% |
| `eval/commands.tsv`, có dùng lúc phát triển | 139 | 96,4% |
| `eval/blind.tsv`, có dùng ở giai đoạn cuối | 78 | 85,9% |
| `eval/notes.tsv`, từng dòng ghi chú có phải việc cần làm không | 32 | 93,8% |

Trên đề thi, model nhận đúng loại lệnh 95,6% số câu; phần lớn lỗi còn lại là trích thừa hoặc thiếu một chữ. Khi `sure` là true (83% số câu), cả câu trả lời đúng 89%.

Trên 1.681 câu tiếng Việt do người dịch trong phần kiểm tra của bộ MASSIVE (Amazon), model nhận đúng loại lệnh 93,5%.

Đề thi do một model ngôn ngữ viết theo giọng nhiều kiểu người khác nhau, nên con số trên câu thật của người dùng có thể khác.

## Giới hạn

- **`sure` không phải bảo đảm.** Khoảng một phần mười câu model tự tin vẫn có chỗ sai. Hãy cho người dùng xem trước, và hỏi lại trước khi xoá hay sửa dữ liệu.
- **Đoạn trích có thể lệch một chữ**, nhất là khi tên việc chứa số hoặc ngày.
- **Phần lớn dữ liệu huấn luyện do máy ghép từ mẫu câu**, nên tiếng lóng, từ địa phương và lỗi gõ chỉ được phủ một phần.

## Tự huấn luyện

Mở [notebook Colab](https://colab.research.google.com/github/nguyentrunghieutcu/luxe-nano/blob/main/train/luxe_nano_colab.ipynb) rồi chọn Run all, mất khoảng một tiếng rưỡi trên GPU T4 miễn phí. Muốn thêm intent hoặc cách nói mới, sửa mẫu câu trong `data/generate.py` và nhãn trong `train/common.py`.

## Giấy phép

[MIT](LICENSE) cho cả code và model. Model phát triển từ [Multilingual-MiniLM-L12-H384](https://huggingface.co/microsoft/Multilingual-MiniLM-L12-H384) của Microsoft, cũng theo giấy phép MIT. Quá trình huấn luyện có dùng một phần bộ dữ liệu [MASSIVE 1.1](https://github.com/alexa/massive) của Amazon (CC BY 4.0). Xem [NOTICE](NOTICE).
