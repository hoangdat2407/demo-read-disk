import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt


# =========================
# Helper
# =========================

def get_direction(previous, start):
    if start > previous:
        return "up"
    elif start < previous:
        return "down"
    return "up"


def total_movement(path):
    return sum(abs(path[i] - path[i - 1]) for i in range(1, len(path)))


def parse_requests(text):
    text = text.replace("\n", ",").replace(" ", ",")
    parts = [p.strip() for p in text.split(",") if p.strip()]
    if not parts:
        raise ValueError("Danh sách request không được rỗng.")
    return [int(p) for p in parts]


# =========================
# Thuật toán
# =========================

def fcfs(requests, start):
    path = [start] + requests
    return path, []


def sstf(requests, start):
    pending = requests.copy()
    current = start
    path = [start]

    while pending:
        # nếu bằng nhau thì ưu tiên trục rãnh nhỏ hơn cho ổn định
        nearest = min(pending, key=lambda r: (abs(r - current), r))
        path.append(nearest)
        pending.remove(nearest)
        current = nearest

    return path, []


def scan(requests, start, disk_min, disk_max, direction):
    left = sorted([r for r in requests if r < start], reverse=True)
    right = sorted([r for r in requests if r >= start])

    if direction == "up":
        path = [start] + right + [disk_max] + left
    else:
        path = [start] + left + [disk_min] + right

    return path, []


def c_scan(requests, start, disk_min, disk_max, direction):
    left_asc = sorted([r for r in requests if r < start])
    right_asc = sorted([r for r in requests if r >= start])

    if direction == "up":
        path = [start] + right_asc
        path.append(disk_max)

        jump_idx = len(path) - 1   # đoạn disk_max -> disk_min là nét đứt
        path.append(disk_min)

        path += left_asc
        return path, [jump_idx]

    else:
        left_desc = sorted([r for r in requests if r < start], reverse=True)
        right_desc = sorted([r for r in requests if r >= start], reverse=True)

        path = [start] + left_desc
        path.append(disk_min)

        jump_idx = len(path) - 1   # đoạn disk_min -> disk_max là nét đứt
        path.append(disk_max)

        path += right_desc
        return path, [jump_idx]


def look(requests, start, direction):
    left = sorted([r for r in requests if r < start], reverse=True)
    right = sorted([r for r in requests if r >= start])

    if direction == "up":
        path = [start] + right + left
    else:
        path = [start] + left + right

    return path, []


def c_look(requests, start, direction):
    left_asc = sorted([r for r in requests if r < start])
    right_asc = sorted([r for r in requests if r >= start])

    if direction == "up":
        path = [start] + right_asc
        if left_asc:
            jump_idx = len(path) - 1   # max_request -> min_request là nét đứt
            path += left_asc
            return path, [jump_idx]
        return path, []

    else:
        left_desc = sorted([r for r in requests if r < start], reverse=True)
        right_desc = sorted([r for r in requests if r >= start], reverse=True)

        path = [start] + left_desc
        if right_desc:
            jump_idx = len(path) - 1
            path += right_desc
            return path, [jump_idx]
        return path, []


# =========================
# Vẽ giống ảnh mẫu:
# - Trục ngang: trục rãnh
# - Trục dọc: thứ tự bước
# - Đi từ trên xuống dưới
# =========================
def plot_path(name, path, jump_indices, disk_min, disk_max, requests):
    fig, ax = plt.subplots(figsize=(15, 7))

    steps = list(range(len(path)))
    req_set = set(requests)

    ax.set_facecolor("#d3d3d3")

    # =========================
    # Xác định điểm biên được chèn thêm
    # =========================
    boundary_indices = set()

    for i, x in enumerate(path):
        if x in (disk_min, disk_max) and x not in req_set:
            boundary_indices.add(i)

    # =========================
    # Vẽ đường đi
    # =========================
    for i in range(len(path) - 1):
        x1, y1 = path[i], steps[i]
        x2, y2 = path[i + 1], steps[i + 1]

        if i in jump_indices:
            ax.plot(
                [x1, x2],
                [y1, y2],
                linestyle="--",
                linewidth=2.0,
                color="#2b83d3",
                zorder=2
            )
        else:
            ax.annotate(
                "",
                xy=(x2, y2),
                xytext=(x1, y1),
                arrowprops=dict(
                    arrowstyle="->",
                    lw=2.0,
                    color="black",
                    shrinkA=4,
                    shrinkB=4
                ),
                zorder=3
            )

    # =========================
    # Vẽ điểm
    # =========================
    normal_x, normal_y = [], []
    boundary_x, boundary_y = [], []

    for i, (x, y) in enumerate(zip(path, steps)):
        if i in boundary_indices:
            boundary_x.append(x)
            boundary_y.append(y)
        else:
            normal_x.append(x)
            normal_y.append(y)

    # request/start thật
    ax.scatter(
        normal_x,
        normal_y,
        s=60,
        color="#1f77b4",
        zorder=5
    )

    # điểm biên chèn thêm: marker khác để khỏi nhầm request
    ax.scatter(
        boundary_x,
        boundary_y,
        s=80,
        marker="s",
        facecolors="white",
        edgecolors="#d97706",
        linewidths=2,
        zorder=6
    )

    # =========================
    # Ghi nhãn điểm, nhưng bớt rối
    # =========================
    for i, (x, y) in enumerate(zip(path, steps)):
        if i == 0:
            text = f"Start {x}"
            dx, dy = 12, 0
            ha = "left"

        elif i in boundary_indices:
            text = f"Biên {x}"

            if x >= disk_max - (disk_max - disk_min) * 0.08:
                dx, dy = -12, 14
                ha = "right"
            elif x <= disk_min + (disk_max - disk_min) * 0.08:
                dx, dy = 12, 14
                ha = "left"
            else:
                dx, dy = 12, 14
                ha = "left"

        else:
            text = str(x)

            # gần mép phải thì đẩy nhãn sang trái
            if x >= disk_max - (disk_max - disk_min) * 0.08:
                dx, dy = -12, 0
                ha = "right"
            else:
                dx = 10
                dy = -10 if i % 2 == 0 else 10
                ha = "left"

        ax.annotate(
            text,
            xy=(x, y),
            xytext=(dx, dy),
            textcoords="offset points",
            ha=ha,
            va="center",
            fontsize=8.5,
            bbox=dict(
                boxstyle="round,pad=0.15",
                fc="white",
                ec="none",
                alpha=0.8
            ),
            zorder=10
        )

    # =========================
    # Trục X: trục rãnh
    # =========================
    margin = (disk_max - disk_min) * 0.05
    ax.set_xlim(disk_min - margin, disk_max + margin)

    ax.xaxis.tick_top()
    ax.set_xticks(sorted(set(path + [disk_min, disk_max])))
    ax.set_xticklabels([])
    ax.tick_params(axis="x", length=5)

    xticks = sorted(set(path + [disk_min, disk_max]))
    draw_top_labels_leader(ax, xticks, min_gap=230)

    # =========================
    # Trục Y
    # =========================
    ax.set_ylim(-0.5, len(path) - 0.5)
    ax.invert_yaxis()
    ax.set_yticks([])
    ax.set_ylabel("")

    # =========================
    # Bố cục title riêng, KHÔNG dùng ax.set_title nữa
    # =========================
    fig.suptitle(
        f"{name} | Total movement = {total_movement(path)}",
        fontsize=15,
        fontweight="bold",
        y=0.97
    )

    fig.text(
        0.5,
        0.91,
        "Trục rãnh",
        ha="center",
        va="center",
        fontsize=12,
        fontweight="bold"
    )

    # bỏ viền dưới/phải
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_visible(False)

    # CHỖ QUAN TRỌNG: đẩy vùng vẽ xuống, chừa chỗ cho title + trục
    fig.subplots_adjust(
        top=0.78,
        left=0.06,
        right=0.98,
        bottom=0.08
    )

    plt.show()
def draw_top_labels_stagger(ax, xticks):
    """
    Vẽ label so le nhiều hàng phía trên trục.
    """
    base_y = 1.04
    levels = [0.00, 0.05, 0.10]   # 3 hàng
    trans = ax.get_xaxis_transform()  # x theo data, y theo axes

    for i, x in enumerate(xticks):
        y = base_y + levels[i % len(levels)]
        ax.text(
            x, y, str(x),
            transform=trans,
            ha="center", va="bottom",
            fontsize=9,
            clip_on=False
        )


def draw_top_labels_leader(ax, xticks, min_gap=230):
    """
    Vẽ nhãn trục phía trên bằng leader line.
    Chừa khoảng riêng để không đè title.
    """
    trans = ax.get_xaxis_transform()
    xticks = sorted(xticks)
    label_x = xticks.copy()

    # Dãn nhãn nếu sát nhau
    for i in range(1, len(label_x)):
        if label_x[i] - label_x[i - 1] < min_gap:
            label_x[i] = label_x[i - 1] + min_gap

    x_min, x_max = ax.get_xlim()

    overflow = label_x[-1] - x_max
    if overflow > 0:
        label_x = [x - overflow for x in label_x]

    underflow = x_min - label_x[0]
    if underflow > 0:
        label_x = [x + underflow for x in label_x]

    # Nhãn chỉ nằm quanh 1.05 -> 1.15, KHÔNG đẩy quá cao nữa
    levels = [1.04, 1.10, 1.16]

    for i, (real_x, text_x) in enumerate(zip(xticks, label_x)):
        top = levels[i % len(levels)]

        # nét dọc
        ax.plot(
            [real_x, real_x],
            [1.00, top - 0.015],
            transform=trans,
            color="black",
            linewidth=0.8,
            clip_on=False
        )

        # nét ngang nếu label bị dịch
        ax.plot(
            [real_x, text_x],
            [top - 0.015, top - 0.015],
            transform=trans,
            color="black",
            linewidth=0.8,
            clip_on=False
        )

        ax.text(
            text_x,
            top,
            str(real_x),
            transform=trans,
            ha="center",
            va="bottom",
            fontsize=9,
            clip_on=False
        )

# =========================
# Input / Validation
# =========================

def get_input_data():
    try:
        disk_min = int(entry_disk_min.get())
        disk_max = int(entry_disk_max.get())
        start = int(entry_start.get())
        previous = int(entry_previous.get())
        requests = parse_requests(entry_requests.get())

        if disk_min >= disk_max:
            raise ValueError("Disk min phải nhỏ hơn disk max.")

        if not (disk_min <= start <= disk_max):
            raise ValueError("Vị trí hiện tại nằm ngoài phạm vi ổ đĩa.")

        if not (disk_min <= previous <= disk_max):
            raise ValueError("Vị trí trước đó nằm ngoài phạm vi ổ đĩa.")

        for r in requests:
            if not (disk_min <= r <= disk_max):
                raise ValueError(f"Request {r} nằm ngoài phạm vi ổ đĩa.")

        return disk_min, disk_max, start, previous, requests

    except ValueError as e:
        messagebox.showerror("Lỗi nhập liệu", str(e))
        return None


# =========================
# Run
# =========================

def run_algorithm():
    data = get_input_data()
    if data is None:
        return

    disk_min, disk_max, start, previous, requests = data
    direction = get_direction(previous, start)
    selected = combo_algorithm.get()

    algorithms = {
        "FCFS": fcfs(requests, start),
        "SSTF": sstf(requests, start),
        "SCAN": scan(requests, start, disk_min, disk_max, direction),
        "C-SCAN": c_scan(requests, start, disk_min, disk_max, direction),
        "LOOK": look(requests, start, direction),
        "C-LOOK": c_look(requests, start, direction),
    }

    result_text.delete("1.0", tk.END)

    if selected == "Tất cả":
        for name, (path, jumps) in algorithms.items():
            result_text.insert(tk.END, f"{name}\n")
            result_text.insert(tk.END, "Path: " + " -> ".join(map(str, path)) + "\n")
            result_text.insert(tk.END, f"Total movement: {total_movement(path)}\n")
            if jumps:
                result_text.insert(tk.END, f"Jump segment index: {jumps}\n")
            result_text.insert(tk.END, "\n")

            plot_path(name, path, jumps, disk_min, disk_max, requests)
    else:
        path, jumps = algorithms[selected]
        result_text.insert(tk.END, f"{selected}\n")
        result_text.insert(tk.END, "Path: " + " -> ".join(map(str, path)) + "\n")
        result_text.insert(tk.END, f"Total movement: {total_movement(path)}\n")
        if jumps:
            result_text.insert(tk.END, f"Jump segment index: {jumps}\n")

        plot_path(selected, path, jumps, disk_min, disk_max, requests)


# =========================
# GUI
# =========================

root = tk.Tk()
root.title("Disk Scheduling Demo")
root.geometry("820x620")

title_label = tk.Label(
    root,
    text="Demo Disk Scheduling: FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK",
    font=("Arial", 14, "bold")
)
title_label.pack(pady=10)

frame_input = tk.Frame(root)
frame_input.pack(pady=5)

tk.Label(frame_input, text="Disk min:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
entry_disk_min = tk.Entry(frame_input, width=15)
entry_disk_min.grid(row=0, column=1, padx=5, pady=5)
entry_disk_min.insert(0, "0")

tk.Label(frame_input, text="Disk max:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
entry_disk_max = tk.Entry(frame_input, width=15)
entry_disk_max.grid(row=0, column=3, padx=5, pady=5)
entry_disk_max.insert(0, "4999")

tk.Label(frame_input, text="Vị trí hiện tại:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
entry_start = tk.Entry(frame_input, width=15)
entry_start.grid(row=1, column=1, padx=5, pady=5)
entry_start.insert(0, "2150")

tk.Label(frame_input, text="Vị trí trước đó:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
entry_previous = tk.Entry(frame_input, width=15)
entry_previous.grid(row=1, column=3, padx=5, pady=5)
entry_previous.insert(0, "1085")

tk.Label(root, text="Danh sách request (ngăn cách bằng dấu phẩy hoặc dấu cách):").pack(pady=5)

entry_requests = tk.Entry(root, width=100)
entry_requests.pack(pady=5)
entry_requests.insert(0, "2069, 1212, 2296, 2800, 544, 1618, 356, 1523, 4965, 3681")

frame_algo = tk.Frame(root)
frame_algo.pack(pady=10)

tk.Label(frame_algo, text="Chọn thuật toán:").grid(row=0, column=0, padx=5)

combo_algorithm = ttk.Combobox(
    frame_algo,
    values=["FCFS", "SSTF", "SCAN", "C-SCAN", "LOOK", "C-LOOK", "Tất cả"],
    state="readonly",
    width=15
)
combo_algorithm.grid(row=0, column=1, padx=5)
combo_algorithm.set("Tất cả")

btn_run = tk.Button(
    frame_algo,
    text="Chạy và vẽ",
    command=run_algorithm,
    width=15,
    bg="#4CAF50",
    fg="white"
)
btn_run.grid(row=0, column=2, padx=10)

tk.Label(root, text="Kết quả:").pack(pady=5)

result_text = tk.Text(root, width=100, height=18)
result_text.pack(pady=5)

note_label = tk.Label(
    root,
    text="Mũi tên = di chuyển bình thường | Nét đứt = jump của C-SCAN / C-LOOK | Trục ngang = trục rãnh",
    fg="gray"
)
note_label.pack(pady=5)

root.mainloop()