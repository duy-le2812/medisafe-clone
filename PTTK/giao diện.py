import tkinter as tk
from tkinter import ttk, messagebox

def luu_phieu():
    # Giả lập hành động bấm nút lưu
    sdt = entry_sdt.get()
    ten_may = entry_tenmay.get()
    if sdt == "" or ten_may == "":
        messagebox.showwarning("Cảnh báo", "Vui lòng nhập đủ SĐT và Tên máy!")
    else:
        messagebox.showinfo("Thành công", f"Đã tạo phiếu tiếp nhận cho máy {ten_may}!")

# Tạo cửa sổ chính
root = tk.Tk()
root.title("Hệ thống Sửa chữa - Lập phiếu tiếp nhận")
root.geometry("600x450")
root.configure(padx=20, pady=20)

# Tiêu đề
lbl_title = tk.Label(root, text="TẠO PHIẾU TIẾP NHẬN MỚI", font=("Arial", 16, "bold"), fg="blue")
lbl_title.grid(row=0, column=0, columnspan=2, pady=(0, 20))

# Khung Thông tin Khách hàng (Cột Trái)
frame_kh = tk.LabelFrame(root, text="Thông tin Khách hàng", padx=10, pady=10, font=("Arial", 10, "bold"))
frame_kh.grid(row=1, column=0, sticky="nsew", padx=(0, 10))

tk.Label(frame_kh, text="Số điện thoại:").grid(row=0, column=0, sticky="w", pady=5)
entry_sdt = tk.Entry(frame_kh, width=25)
entry_sdt.grid(row=0, column=1, pady=5)

tk.Label(frame_kh, text="Họ tên khách:").grid(row=1, column=0, sticky="w", pady=5)
entry_hoten = tk.Entry(frame_kh, width=25)
entry_hoten.grid(row=1, column=1, pady=5)

# Khung Thông tin Thiết bị (Cột Phải)
frame_tb = tk.LabelFrame(root, text="Thông tin Thiết bị", padx=10, pady=10, font=("Arial", 10, "bold"))
frame_tb.grid(row=1, column=1, sticky="nsew")

tk.Label(frame_tb, text="Tên thiết bị:").grid(row=0, column=0, sticky="w", pady=5)
entry_tenmay = tk.Entry(frame_tb, width=25)
entry_tenmay.grid(row=0, column=1, pady=5)

tk.Label(frame_tb, text="Số IMEI/Serial:").grid(row=1, column=0, sticky="w", pady=5)
entry_imei = tk.Entry(frame_tb, width=25)
entry_imei.grid(row=1, column=1, pady=5)

# Khung Tình trạng lỗi (Trải dài bên dưới)
frame_loi = tk.LabelFrame(root, text="Ghi nhận tình trạng lỗi", padx=10, pady=10, font=("Arial", 10, "bold"))
frame_loi.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=15)

text_loi = tk.Text(frame_loi, height=4, width=65)
text_loi.pack()

# Nút thao tác
frame_btn = tk.Frame(root)
frame_btn.grid(row=3, column=0, columnspan=2, pady=10)

btn_luu = tk.Button(frame_btn, text="Lưu & Tạo Phiếu", bg="green", fg="white", font=("Arial", 10, "bold"), width=15, command=luu_phieu)
btn_luu.pack(side=tk.LEFT, padx=10)

btn_huy = tk.Button(frame_btn, text="Hủy bỏ", bg="red", fg="white", font=("Arial", 10, "bold"), width=10, command=root.quit)
btn_huy.pack(side=tk.LEFT)

root.mainloop()