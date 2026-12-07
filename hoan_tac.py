"""Danh sách phát có nút Hoàn tác: danh sách liên kết đơn cho các bài, và một nhật ký thao tác do bạn tự thiết kế."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LogEntry:
    """Một thao tác đã ghi trong nhật ký (cũng là một node của danh sách liên kết đơn)."""

    def __init__(self, kind, value, position, next=None):
        self.kind = kind          # "add" hoặc "remove"
        self.value = value        # chuỗi "MÃ - TÊN" của bài bị thao tác
        self.position = position  # vị trí (từ 1) của bài: lúc vừa thêm / lúc trước khi bỏ
        self.next = next          # thao tác cũ hơn kế tiếp


class UndoablePlaylist:
    def __init__(self, limit=3):
        self.head = None       # bài đầu danh sách phát
        self.tail = None       # bài cuối danh sách phát
        self.size = 0          # số bài
        self.limit = limit     # số thao tác gần nhất còn hoàn tác được
        # Nhật ký hoàn tác: ngăn xếp bằng danh sách liên kết đơn.
        # log_head = thao tác MỚI nhất (thêm/lấy ở đầu), cuối chuỗi = thao tác CŨ nhất.
        self.log_head = None
        self.log_size = 0
        # Nhật ký làm lại (redo): cùng cấu trúc, chứa các thao tác đã hoàn tác.
        self.redo_head = None

    # ---------- hàm phụ cho danh sách phát ----------
    @staticmethod
    def _code_of(value):
        return value.split(" - ", 1)[0]

    def _find(self, code):
        """Trả về vị trí (từ 1) của bài có mã code, hoặc 0 nếu không có."""
        current, position = self.head, 1
        while current is not None:
            if self._code_of(current.value) == code:
                return position
            current = current.next
            position += 1
        return 0

    def _insert_at(self, position, value):
        """Chèn bài vào vị trí `position` (1..size+1), giữ đúng head, tail, size."""
        new_node = Node(value)
        if position == self.size + 1 and self.tail is not None:
            self.tail.next = new_node          # thêm cuối: O(1) nhờ tail
            self.tail = new_node
        elif position == 1:
            new_node.next = self.head          # chèn đầu: sửa head
            self.head = new_node
            if self.tail is None:              # danh sách đang trống
                self.tail = new_node
        else:
            prev = self.head
            for _ in range(position - 2):      # đi tới node đứng trước vị trí cần chèn
                prev = prev.next
            new_node.next = prev.next
            prev.next = new_node
        self.size += 1

    def _remove_at(self, position):
        """Gỡ bài ở vị trí `position` (1..size), trả về value của bài đó."""
        if position == 1:
            node = self.head
            self.head = node.next              # gỡ đầu: sửa head
            if self.head is None:              # vừa gỡ bài duy nhất
                self.tail = None
        else:
            prev = self.head
            for _ in range(position - 2):      # đi tới node đứng trước node cần gỡ
                prev = prev.next
            node = prev.next
            prev.next = node.next              # nối vòng qua node bị gỡ
            if node is self.tail:              # gỡ cuối: tail lùi về prev
                self.tail = prev
        node.next = None
        self.size -= 1
        return node.value

    # ---------- hàm phụ cho nhật ký ----------
    def _push_log(self, kind, value, position):
        """Ghi một thao tác vào đầu nhật ký; nếu vượt limit thì cắt thao tác cũ nhất."""
        if self.limit <= 0:
            return
        self.log_head = LogEntry(kind, value, position, self.log_head)
        self.log_size += 1
        if self.log_size > self.limit:
            last_kept = self.log_head
            for _ in range(self.limit - 1):    # đi tới thao tác thứ `limit`
                last_kept = last_kept.next
            last_kept.next = None              # cắt phần cũ hơn ra khỏi nhật ký
            self.log_size = self.limit

    # ---------- bốn chức năng ----------
    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        code = code.strip().upper()
        title = title.strip()
        if self._find(code):
            return f"Bài {code} đã có trong danh sách phát."
        value = f"{code} - {title}"
        self._insert_at(self.size + 1, value)
        self._push_log("add", value, self.size)
        self.redo_head = None                  # có thao tác mới -> bỏ các thao tác "làm lại"
        return f"Đã thêm: {value}"

    def remove_song(self, code):
        """Bỏ bài có mã code. Trả về thông báo (xem đề, mục 2.2)."""
        code = code.strip().upper()
        position = self._find(code)
        if position == 0:
            return f"Không tìm thấy bài {code} trong danh sách phát."
        value = self._remove_at(position)
        self._push_log("remove", value, position)
        self.redo_head = None
        return f"Đã bỏ: {value}"

    def undo(self):
        """Hoàn tác thao tác gần nhất còn trong nhật ký. Trả về thông báo (xem đề, mục 2.3)."""
        entry = self.log_head
        if entry is None:
            return "Không còn thao tác nào để hoàn tác."
        self.log_head = entry.next             # pop khỏi đầu nhật ký
        self.log_size -= 1
        if entry.kind == "add":
            self._remove_at(entry.position)    # bài vừa thêm đang ở cuối -> gỡ ra
            message = f"Đã hoàn tác thêm: {entry.value}"
        else:
            self._insert_at(entry.position, entry.value)   # trả bài về đúng vị trí cũ
            message = f"Đã hoàn tác bỏ: {entry.value} (về vị trí {entry.position})"
        entry.next = self.redo_head            # chuyển sang nhật ký redo
        self.redo_head = entry
        return message

    def redo(self):
        """(Điểm cộng) Làm lại thao tác vừa hoàn tác."""
        entry = self.redo_head
        if entry is None:
            return "Không còn thao tác nào để làm lại."
        self.redo_head = entry.next
        if entry.kind == "add":
            self._insert_at(entry.position, entry.value)
            message = f"Đã làm lại thêm: {entry.value}"
        else:
            self._remove_at(entry.position)
            message = f"Đã làm lại bỏ: {entry.value}"
        entry.next = self.log_head             # đưa lại vào nhật ký hoàn tác
        self.log_head = entry
        self.log_size += 1
        return message

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]
        lines, current, index = [], self.head, 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines


if __name__ == "__main__":
    playlist = UndoablePlaylist(limit=3)
    print(playlist.undo())
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.add_song("zm001", "Bình minh trên phố"))
    print(playlist.remove_song("ZM999"))
    print(playlist.remove_song("zm001"))
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print(playlist.undo())
    print(playlist.add_song("ZM004", "Phố cũ"))
    print(playlist.remove_song("ZM004"))
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
