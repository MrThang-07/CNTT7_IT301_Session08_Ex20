# Phân tích và thiết kế: nút "Hoàn tác"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code`: str, `title`: str (xóa khoảng trắng hai đầu, `code` chuyển chữ hoa) | `"Đã thêm: ZM001 - Bình minh trên phố"` (str) | Bẫy 1: mã đã có → `"Bài ZM001 đã có trong danh sách phát."`, danh sách giữ nguyên, **không** ghi nhật ký |
| `remove_song(code)` | `code`: str (xóa khoảng trắng, chữ hoa) | `"Đã bỏ: ZM001 - Bình minh trên phố"` (str) | Bẫy 1: không có mã → `"Không tìm thấy bài ZM999 trong danh sách phát."`, **không** ghi nhật ký |
| `undo()` | không có | `"Đã hoàn tác thêm: ZM003 - Đường về nhà"` hoặc `"Đã hoàn tác bỏ: ZM001 - Bình minh trên phố (về vị trí 1)"` | Bẫy 3 và 4: nhật ký rỗng (chưa có, đã hoàn tác hết, hoặc thao tác cũ đã bị cắt vì vượt `limit`) → `"Không còn thao tác nào để hoàn tác."`; không báo lỗi. Bẫy 2: bỏ bài ở đầu/giữa/cuối đều trả về đúng vị trí, sửa đúng `head`/`tail`. Bẫy 5: đan xen nhiều thao tác vẫn đúng |
| `to_lines()` | không có | list str đánh số từ 1: `["1. ZM001 - ...", ...]` | Danh sách trống → `["Danh sách phát đang trống."]` |

## 2. Thiết kế nhật ký thao tác

| Câu hỏi thiết kế | Quyết định | Lý do |
|---|---|---|
| Mỗi thao tác ghi những thông tin gì? | Một `LogEntry` gồm: `kind` (`"add"`/`"remove"`), `value` (chuỗi `"MÃ - TÊN"`), `position` (vị trí từ 1 của bài: vị trí vừa thêm, hoặc vị trí trước khi bỏ), `next` | Đủ để đảo lại thao tác và để in đúng thông báo `(về vị trí k)`; `value` giữ nguyên tên bài nên không phải tìm lại |
| Các thao tác nối với nhau thế nào? | Danh sách liên kết đơn: `log_head` → thao tác mới nhất → ... → thao tác cũ nhất → `None`, kèm biến đếm `log_size` | Đề yêu cầu nhật ký là danh sách liên kết tự viết; chỉ cần `next` một chiều |
| Thao tác mới thêm ở đầu nào, lấy ra ở đầu nào? | Thêm ở **đầu** (`log_head`), lấy ra cũng ở **đầu** | Thao tác gần nhất phải hoàn tác trước (vào sau, ra trước) và cả hai việc đều O(1) |
| Bỏ thao tác cũ nhất thế nào khi vượt limit? | Khi `log_size > limit`: đi từ `log_head` tới thao tác thứ `limit`, đặt `.next = None` để cắt phần cũ hơn, gán `log_size = limit` | Danh sách đơn không có con trỏ lùi nên phải đi tới node đứng trước thao tác cũ nhất; chỉ đi `limit - 1` bước |

Hình vẽ nhật ký sau ba thao tác ở bẫy 5 (bỏ ZM002, thêm ZM004, bỏ ZM001; danh sách lúc đó là ZM003, ZM004):

```
log_head
   │
   ▼
┌───────────────────────┐   ┌───────────────────────┐   ┌───────────────────────┐
│ kind: remove          │   │ kind: add             │   │ kind: remove          │
│ value: ZM001 - Bình...│──▶│ value: ZM004 - Phố cũ │──▶│ value: ZM002 - Mưa đêm│──▶ ... ──▶ None
│ position: 1           │   │ position: 3           │   │ position: 2           │
└───────────────────────┘   └───────────────────────┘   └───────────────────────┘
   mới nhất (undo lấy trước)                                  cũ hơn
```

(Với `limit = 5` phía sau còn thêm hai thao tác "add ZM003" và "add ZM002" của lúc dựng danh sách; thao tác "add ZM001" đã bị cắt.)

## 3. Hai phương án trả bài về chỗ cũ

| | Phương án 1 | Phương án 2 |
|---|---|---|
| Thông tin phải ghi | Vị trí (số thứ tự từ 1) của bài lúc bị bỏ | Node (hoặc mã) của bài đứng ngay trước nó lúc bị bỏ; `None` nếu bài từng đứng đầu |
| Cách đưa bài về chỗ cũ | Đi `position - 1` bước từ `head` tới node đứng trước rồi chèn; `position = 1` thì chèn vào đầu | Nếu ghi `None` thì chèn vào đầu; ngược lại chèn ngay sau node đã ghi |
| Chi phí | O(n) vì phải đi tới vị trí | O(1) để chèn, nhưng **vẫn cần O(n)** để biết vị trí in ra `(về vị trí k)` |
| Trường hợp dễ sai | Vị trí sai nếu danh sách đã đổi mà chưa đảo ngược theo đúng thứ tự; quên sửa `head` (vị trí 1) hoặc `tail` (vị trí size + 1) | Node đứng trước đã bị gỡ khỏi danh sách (nếu hoàn tác sai thứ tự); phải xử lý riêng trường hợp bài từng đứng đầu |

Phương án được chọn và lý do: **Phương án 1 (ghi vị trí)**. Thông báo của đề bắt buộc in `(về vị trí k)`, nên dù chọn phương án nào cũng cần biết vị trí; ghi luôn vị trí thì đơn giản nhất, ít trường hợp riêng hơn, và chi phí O(n) của `undo` không tệ hơn phương án 2.

Vì sao phương án này vẫn đúng khi hoàn tác nhiều thao tác đan xen: nhật ký là ngăn xếp nên thao tác được hoàn tác **theo đúng thứ tự ngược** với lúc thực hiện. Khi hoàn tác thao tác thứ k, tất cả thao tác sau nó đã được đảo lại, nên danh sách đang ở đúng trạng thái ngay sau thao tác k. Vị trí ghi lúc đó vì vậy khớp chính xác với danh sách hiện tại. Ví dụ bẫy 5: undo "bỏ ZM001" → danh sách về `ZM003, ZM004` + ZM001 ở vị trí 1; undo "thêm ZM004" → gỡ ở cuối; lúc này danh sách là `ZM001, ZM003` nên chèn ZM002 vào vị trí 2 là đúng. Thao tác bị cắt khỏi nhật ký (vượt `limit`) luôn là các thao tác **cũ nhất**, nên không làm lệch vị trí của các thao tác còn lại.

## 4. Mã giả của undo

```
undo():
    entry = log_head
    nếu entry là None:
        trả về "Không còn thao tác nào để hoàn tác."
    log_head = entry.next          # lấy ra khỏi đầu nhật ký
    log_size = log_size - 1

    nếu entry.kind == "add":       # đảo lại việc thêm = gỡ bài ở cuối
        gỡ node ở vị trí entry.position (đang là cuối; sửa tail nếu cần, head nếu danh sách thành trống)
        trả về "Đã hoàn tác thêm: " + entry.value
    ngược lại:                     # đảo lại việc bỏ = chèn lại đúng vị trí
        nếu entry.position == 1:
            node mới.next = head; head = node mới
            nếu tail là None: tail = node mới
        ngược lại:
            prev = đi từ head tới node thứ (position - 1)
            node mới.next = prev.next; prev.next = node mới
            nếu prev là tail: tail = node mới
        size = size + 1
        trả về "Đã hoàn tác bỏ: " + entry.value + " (về vị trí " + entry.position + ")"
```

(Việc hoàn tác không ghi vào nhật ký; trong code, entry được chuyển sang nhật ký "làm lại" ở phần mở rộng.)

## 5. Big-O thời gian

n là số bài trong danh sách phát; `limit` là hằng số cấu hình.

| Việc | Big-O | Lý do |
|---|---|---|
| `add_song` | O(n) | Phải duyệt kiểm tra mã trùng; việc nối vào cuối chỉ O(1) nhờ `tail` |
| `remove_song` | O(n) | Duyệt tìm bài (và node đứng trước nó) rồi nối vòng qua |
| `undo` | O(n) | Thêm: tìm node đứng trước `tail` để gỡ; bỏ: đi tới vị trí cũ để chèn (chỉ riêng việc lấy thao tác là O(1)) |
| `to_lines` | O(n) | Duyệt một lần qua toàn bộ danh sách |
| Ghi một thao tác vào nhật ký | O(1), tối đa O(limit) | Chèn đầu là O(1); khi vượt `limit` phải đi `limit - 1` bước để cắt thao tác cũ nhất |
| Lấy thao tác gần nhất | O(1) | Đọc và dời `log_head` |
| Bỏ thao tác cũ nhất | O(limit) | Danh sách đơn không có con trỏ lùi nên phải đi từ đầu nhật ký tới thao tác thứ `limit`. Vì `limit` là hằng số nhỏ nên coi như O(1) |

## Nghiên cứu mở rộng

Stack là gì, push và pop, vì sao hoàn tác dùng stack; nhật ký của tôi khác stack thuần túy ở điểm:

Stack (ngăn xếp) là cấu trúc dữ liệu theo quy tắc vào sau, ra trước (LIFO): chỉ làm việc ở một đầu gọi là đỉnh. `push` đặt một phần tử lên đỉnh, `pop` lấy phần tử ở đỉnh ra. Hoàn tác cần đúng quy tắc đó vì thao tác vừa làm xong phải được đảo lại trước, rồi mới đến thao tác trước nó. Nhật ký của tôi khác stack thuần túy ở chỗ có **giới hạn dung lượng** (`limit`): khi đầy, push một thao tác mới sẽ phải **loại phần tử ở đáy** (thao tác cũ nhất). Stack thuần túy chỉ cho truy cập đỉnh, còn nhật ký này phải đụng tới đáy, nên thực chất giống một "stack có giới hạn" hay deque rút gọn. Ngoài ra, nhật ký còn đưa phần tử đã pop sang một stack khác (redo).

Thiết kế nút "Làm lại": cấu trúc cần thêm, thay đổi trong `undo`, điều xảy ra khi có thao tác mới:

- Cấu trúc cần thêm: một nhật ký thứ hai `redo_head` (cũng là ngăn xếp bằng danh sách liên kết đơn) chứa các thao tác đã bị hoàn tác.
- Thay đổi trong `undo`: sau khi pop một thao tác khỏi nhật ký hoàn tác và đảo lại nó, **đẩy chính thao tác đó vào `redo_head`** thay vì bỏ đi.
- Khi có thao tác mới (`add_song` hoặc `remove_song` thành công): **xóa sạch** nhật ký redo (`redo_head = None`), vì lịch sử đã rẽ sang nhánh khác, các thao tác "làm lại" cũ không còn khớp trạng thái danh sách. Thao tác không thành công (bẫy 1) không làm gì cả.

Mã giả của `redo`:

```
redo():
    entry = redo_head
    nếu entry là None:
        trả về "Không còn thao tác nào để làm lại."
    redo_head = entry.next
    nếu entry.kind == "add":
        chèn lại bài entry.value vào vị trí entry.position   # thực hiện lại việc thêm
    ngược lại:
        gỡ node ở vị trí entry.position                      # thực hiện lại việc bỏ
    đẩy entry lên đầu nhật ký hoàn tác (log_head), log_size = log_size + 1
    trả về thông báo "Đã làm lại ..."
```

Một ứng dụng có hoàn tác và một thao tác không hoàn tác được:

Trình soạn thảo văn bản (như Word, Google Docs) hoàn tác được việc gõ, xóa, định dạng. Còn thao tác **lưu rồi đóng tệp**, hoặc thao tác có tác dụng ra ngoài ứng dụng như **gửi email** (sau khi đã gửi), thì không hoàn tác được bằng nút Hoàn tác vì trạng thái đã nằm ngoài ứng dụng.

Nguồn đã đọc:

1. (điền nguồn bạn thực sự đã đọc, ví dụ tài liệu về stack/undo-redo)
2. (điền nguồn thứ hai)
