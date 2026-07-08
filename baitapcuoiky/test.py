import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import pandas as pd
from datetime import datetime


def setup_database():
    conn = sqlite3.connect('expense_manager.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT NOT NULL,
        category TEXT NOT NULL,
        amount REAL NOT NULL,
        note TEXT
    )
    ''')
    conn.commit()
    conn.close()


#2. Lớp ứng dụng chính
class ExpenseTrackerApp_FixedCategories:
    def __init__(self, root):
        self.root = root
        self.root.title("Quản lý Chi tiêu - 3 Danh mục Cố định")
        self.root.geometry("800x600")

        # --- YÊU CẦU MỚI: Danh mục cố định ---
        self.fixed_categories = ["Nhu yếu phẩm", "Phát triển bản thân", "Chi tiêu khác"]
        self.categories = self.fixed_categories  # Combobox sẽ chỉ dùng danh sách này
        # ------------------------------------

        # Biểu đồ cột nhóm (chính)
        self.grouped_chart_window = None
        self.grouped_chart_canvas = None
        self.fig_grouped, self.ax_grouped = plt.subplots(1, 1, figsize=(10, 6))

        # Biểu đồ tròn (pop-up)
        self.pie_chart_window = None
        self.pie_chart_canvas = None
        self.fig_pie, self.ax_pie = plt.subplots(1, 1, figsize=(6, 6))  # Kích thước nhỏ hơn cho Pie

        setup_database()
        self.create_widgets()
        self.load_expenses()

    # Hàm load_categories_from_db không còn cần thiết
    # vì danh mục đã cố định, nhưng tôi vẫn giữ lại để tránh lỗi nếu có nơi nào gọi đến
    def load_categories_from_db(self):
        """Hàm này không còn được dùng để khởi tạo danh mục nữa, chỉ để lấy các category đã tồn tại"""
        try:
            conn = sqlite3.connect('expense_manager.db')
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM expenses ORDER BY category")
            rows = cursor.fetchall()
            conn.close()
            return [row[0] for row in rows]
        except sqlite3.Error:
            return []

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        left_frame = ttk.Frame(main_frame, width=350)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10)

        # Frame Nhập liệu
        input_frame = ttk.LabelFrame(left_frame, text="Thêm chi tiêu", padding="10")
        input_frame.pack(fill=tk.X, pady=10)
        ttk.Label(input_frame, text="Ngày:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.date_entry = DateEntry(input_frame, width=18, background='darkblue',
                                    foreground='white', borderwidth=2, date_pattern='yyyy-mm-dd',
                                    maxdate=datetime.now())
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(input_frame, text="Danh mục:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)

        # --- YÊU CẦU MỚI: Combobox chỉ hiện 3 danh mục cố định ---
        self.category_combo = ttk.Combobox(input_frame, values=self.fixed_categories, width=18, state="readonly")
        self.category_combo.grid(row=1, column=1, padx=5, pady=5)
        self.category_combo.current(0)  # Chọn mục đầu tiên làm mặc định
        # --------------------------------------------------------

        ttk.Label(input_frame, text="Số tiền:").grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.amount_entry = ttk.Entry(input_frame, width=20)
        self.amount_entry.grid(row=2, column=1, padx=5, pady=5)
        ttk.Label(input_frame, text="Ghi chú:").grid(row=3, column=0, sticky=tk.W, padx=5, pady=5)
        self.note_entry = ttk.Entry(input_frame, width=20)
        self.note_entry.grid(row=3, column=1, padx=5, pady=5)
        add_btn = ttk.Button(input_frame, text="Thêm chi tiêu", command=self.add_expense)
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)

        # Frame Lọc
        filter_frame = ttk.LabelFrame(left_frame, text="Tìm kiếm và Lọc", padding="10")
        filter_frame.pack(fill=tk.X, pady=10)
        ttk.Label(filter_frame, text="Tháng:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.month_combo = ttk.Combobox(filter_frame, width=10, values=["Tất cả"] + [str(i) for i in range(1, 13)],
                                        state="readonly")
        self.month_combo.grid(row=0, column=1, padx=5, pady=5)
        self.month_combo.set("Tất cả")
        ttk.Label(filter_frame, text="Năm:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        current_year = datetime.now().year
        self.year_combo = ttk.Combobox(filter_frame, width=10,
                                       values=["Tất cả"] + [str(i) for i in range(current_year - 5, current_year + 2)],
                                       state="readonly")
        self.year_combo.grid(row=1, column=1, padx=5, pady=5)
        self.year_combo.set(str(current_year))

        filter_btn = ttk.Button(filter_frame, text="Lọc", command=self.apply_filter)
        filter_btn.grid(row=2, column=0, padx=5, pady=10)
        clear_btn = ttk.Button(filter_frame, text="Xóa lọc", command=self.clear_filter)
        clear_btn.grid(row=2, column=1, padx=5, pady=10)

        # --- Nút hiển thị biểu đồ cột nhóm ---
        self.show_grouped_chart_btn = ttk.Button(left_frame, text="Hiển thị Biểu đồ Chi tiêu",
                                                 command=self.open_grouped_chart_window)
        self.show_grouped_chart_btn.pack(pady=20, fill=tk.X)

        # Frame bên phải
        right_frame = ttk.Frame(main_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        list_frame = ttk.LabelFrame(right_frame, text="Danh sách chi tiêu", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        cols = ("ID", "Ngày", "Danh mục", "Số tiền", "Ghi chú")
        self.tree = ttk.Treeview(list_frame, columns=cols, show='headings', height=10)
        for col in cols:
            self.tree.heading(col, text=col)
            if col == "ID":
                self.tree.column(col, width=40, anchor=tk.CENTER)
            elif col == "Số tiền":
                self.tree.column(col, width=100, anchor=tk.E)
            elif col == "Ghi chú":
                self.tree.column(col, width=160)
            else:
                self.tree.column(col, width=120)
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)

    # --- 3. Các hàm xử lý Logic ---

    # --- Hàm mở cửa sổ Biểu đồ CỘT NHÓM ---
    def open_grouped_chart_window(self):
        if self.grouped_chart_window is None or not self.grouped_chart_window.winfo_exists():
            self.grouped_chart_window = tk.Toplevel(self.root)
            self.grouped_chart_window.title("Biểu đồ Chi tiêu theo Danh mục (Cột nhóm)")
            self.grouped_chart_window.geometry("900x600")
            self.grouped_chart_canvas = FigureCanvasTkAgg(self.fig_grouped, master=self.grouped_chart_window)
            toolbar = NavigationToolbar2Tk(self.grouped_chart_canvas, self.grouped_chart_window)
            toolbar.update()
            self.grouped_chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            self.grouped_chart_window.protocol("WM_DELETE_WINDOW", self.on_grouped_chart_close)

        self.update_and_draw_grouped_charts()
        self.grouped_chart_window.lift()
        self.grouped_chart_window.focus()

    def on_grouped_chart_close(self):
        self.grouped_chart_window.destroy()
        self.grouped_chart_window = None
        self.grouped_chart_canvas = None

        # --- Hàm mở cửa sổ Biểu đồ TRÒN (POP-UP) ---

    def open_pie_chart_window(self):
        # Tạo cửa sổ mới MỖI KHI MỞ để đảm bảo dữ liệu mới nhất
        self.pie_chart_window = tk.Toplevel(self.root)
        self.pie_chart_window.title("Tỷ trọng chi tiêu (Biểu đồ tròn)")
        self.pie_chart_window.geometry("600x600")

        self.pie_chart_canvas = FigureCanvasTkAgg(self.fig_pie, master=self.pie_chart_window)
        toolbar = NavigationToolbar2Tk(self.pie_chart_canvas, self.pie_chart_window)
        toolbar.update()
        self.pie_chart_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.pie_chart_window.protocol("WM_DELETE_WINDOW", self.on_pie_chart_close)

        self.update_and_draw_pie_chart()  # Cập nhật và vẽ biểu đồ tròn
        self.pie_chart_window.lift()
        self.pie_chart_window.focus()

    def on_pie_chart_close(self):
        self.pie_chart_window.destroy()
        self.pie_chart_window = None
        self.pie_chart_canvas = None

    def add_expense(self):
        date = self.date_entry.get_date().strftime('%Y-%m-%d')
        category = self.category_combo.get().strip()  # Chỉ có 3 lựa chọn cố định
        amount_str = self.amount_entry.get()
        cleaned_amount_str = amount_str.replace(".", "").replace(",", "").replace(" ", "")
        note = self.note_entry.get()

        if not date or not category or not cleaned_amount_str:
            messagebox.showwarning("Lỗi", "Vui lòng nhập đầy đủ Ngày, Danh mục và Số tiền.")
            return

        try:
            amount = float(cleaned_amount_str)
            if amount <= 0: raise ValueError
        except ValueError:
            messagebox.showwarning("Lỗi", "Số tiền phải là một số dương (ví dụ: 50000 hoặc 50.000).")
            return

        # --- YÊU CẦU MỚI: Đảm bảo danh mục chỉ là 1 trong 3 cố định ---
        if category not in self.fixed_categories:
            messagebox.showerror("Lỗi", "Danh mục không hợp lệ. Vui lòng chọn từ danh sách có sẵn.")
            return
        # -----------------------------------------------------------

        try:
            conn = sqlite3.connect('expense_manager.db')
            cursor = conn.cursor()
            cursor.execute("INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
                           (date, category, amount, note))
            conn.commit()
            conn.close()

            messagebox.showinfo("Thành công", "Đã thêm chi tiêu thành công.")

            self.amount_entry.delete(0, tk.END)
            self.note_entry.delete(0, tk.END)

            # Không cần cập nhật self.categories nữa vì nó đã cố định

            self.load_expenses()

            # Cập nhật cả 2 biểu đồ nếu chúng đang mở
            if self.grouped_chart_window and self.grouped_chart_window.winfo_exists():
                self.update_and_draw_grouped_charts()
            if self.pie_chart_window and self.pie_chart_window.winfo_exists():
                self.update_and_draw_pie_chart()

        except sqlite3.Error as e:
            messagebox.showerror("Lỗi Database", f"Không thể thêm chi tiêu: {e}")

    def load_expenses(self, query="SELECT * FROM expenses ORDER BY date DESC", params=()):
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            conn = sqlite3.connect('expense_manager.db')
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            for row in rows:
                formatted_row = list(row)
                formatted_amount = f"{row[3]:,.0f}".replace(",", ".")
                formatted_row[3] = f"{formatted_amount} đ"
                self.tree.insert("", tk.END, values=formatted_row)
        except sqlite3.Error as e:
            messagebox.showerror("Lỗi Database", f"Không thể tải chi tiêu: {e}")

    def apply_filter(self):
        month = self.month_combo.get()
        year = self.year_combo.get()
        query = "SELECT * FROM expenses WHERE 1=1"
        params = []
        if month != "Tất cả":
            query += " AND strftime('%m', date) = ?"
            params.append(f"{int(month):02d}")
        if year != "Tất cả":
            query += " AND strftime('%Y', date) = ?"
            params.append(year)
        query += " ORDER BY date DESC"

        self.load_expenses(query, tuple(params))

        # --- YÊU CẦU MỚI: Luôn mở biểu đồ tròn khi lọc ---
        self.open_pie_chart_window()
        # Cập nhật biểu đồ cột nhóm nếu đang mở
        if self.grouped_chart_window and self.grouped_chart_window.winfo_exists():
            self.update_and_draw_grouped_charts()

    def clear_filter(self):
        self.month_combo.set("Tất cả")
        self.year_combo.set(str(datetime.now().year))
        self.load_expenses()

        # --- YÊU CẦU MỚI: Luôn mở biểu đồ tròn khi xóa lọc ---
        self.open_pie_chart_window()
        # Cập nhật biểu đồ cột nhóm nếu đang mở
        if self.grouped_chart_window and self.grouped_chart_window.winfo_exists():
            self.update_and_draw_grouped_charts()

    def get_filtered_data(self, month="Tất cả", year="Tất cả"):
        conn = sqlite3.connect('expense_manager.db')
        query = "SELECT date, category, amount FROM expenses WHERE 1=1"
        params = []
        if month != "Tất cả":
            query += " AND strftime('%m', date) = ?"
            params.append(f"{int(month):02d}")
        if year != "Tất cả":
            query += " AND strftime('%Y', date) = ?"
            params.append(year)
        try:
            df = pd.read_sql_query(query, conn, params=tuple(params))
            if not df.empty:
                df['date'] = pd.to_datetime(df['date'])
                df['amount'] = pd.to_numeric(df['amount'])
            return df
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể lấy dữ liệu cho biểu đồ: {e}")
            return pd.DataFrame(columns=['date', 'category', 'amount'])
        finally:
            conn.close()

    # --- HÀM VẼ BIỂU ĐỒ CỘT NHÓM (Đã điều chỉnh để dùng 3 danh mục cố định) ---
    def update_and_draw_grouped_charts(self):
        """Vẽ biểu đồ cột nhóm cho 3 danh mục cố định."""

        month = self.month_combo.get()
        year = self.year_combo.get()
        df = self.get_filtered_data(month, year)

        self.ax_grouped.clear()
        filter_title = f"Tháng: {month}, Năm: {year}"

        if df.empty:
            self.ax_grouped.text(0.5, 0.5, "Không có dữ liệu", ha='center', va='center')
            self.ax_grouped.set_title(f"Biểu đồ chi tiêu ({filter_title})", fontsize=14)
            if self.grouped_chart_canvas:
                self.grouped_chart_canvas.draw()
            return

        grouping_period = None
        if month != "Tất cả":
            grouping_period = df['date'].dt.to_period('D')
            self.ax_grouped.set_title(f"Chi tiêu theo Ngày ({filter_title})")
            self.ax_grouped.set_xlabel("Ngày")
        else:
            grouping_period = df['date'].dt.to_period('M')
            self.ax_grouped.set_title(f"Chi tiêu theo Tháng ({filter_title})")
            self.ax_grouped.set_xlabel("Tháng")

        try:
            grouped_data = df.groupby([grouping_period, 'category'])['amount'].sum()
            time_data = grouped_data.unstack(fill_value=0)

            # --- Đảm bảo tất cả 3 danh mục cố định luôn có mặt, ngay cả khi giá trị là 0 ---
            # Thêm các cột thiếu và điền 0
            for cat in self.fixed_categories:
                if cat not in time_data.columns:
                    time_data[cat] = 0
            # Sắp xếp lại thứ tự cột theo self.fixed_categories
            time_data = time_data[self.fixed_categories]
            # -----------------------------------------------------------------------------

            if not time_data.empty:
                time_data.plot(kind='bar', ax=self.ax_grouped, width=0.8)

                self.ax_grouped.set_ylabel("Tổng số tiền (đ)")
                plt.setp(self.ax_grouped.get_xticklabels(), rotation=45, ha='right')
                self.ax_grouped.legend(title='Danh mục')
            else:
                self.ax_grouped.text(0.5, 0.5, "Không có dữ liệu", ha='center', va='center')

        except Exception as e:
            self.ax_grouped.text(0.5, 0.5, f"Lỗi khi vẽ biểu đồ:\n{e}", ha='center', va='center')

        self.ax_grouped.yaxis.set_major_formatter(
            plt.FuncFormatter(lambda x, p: f"{f'{x:,.0f}'.replace(',', '.')}"))
        self.fig_grouped.tight_layout()

        if self.grouped_chart_canvas:
            self.grouped_chart_canvas.draw()

    # --- HÀM VẼ BIỂU ĐỒ TRÒN (MỚI) ---
    def update_and_draw_pie_chart(self):
        """Vẽ biểu đồ tròn cho tỷ trọng của 3 danh mục cố định."""

        month = self.month_combo.get()
        year = self.year_combo.get()
        df = self.get_filtered_data(month, year)

        self.ax_pie.clear()
        filter_title = f"Tháng: {month}, Năm: {year}"
        self.ax_pie.set_title(f"Tỷ trọng chi tiêu ({filter_title})", fontsize=14)

        if df.empty or df['amount'].sum() == 0:
            self.ax_pie.text(0.5, 0.5, "Không có dữ liệu", ha='center', va='center')
            if self.pie_chart_canvas:
                self.pie_chart_canvas.draw()
            return

        # Tính tổng chi tiêu cho từng danh mục
        category_summary = df.groupby('category')['amount'].sum()

        # --- Đảm bảo 3 danh mục cố định luôn xuất hiện, kể cả khi tổng là 0 ---
        pie_data = pd.Series(0.0, index=self.fixed_categories)  # Tạo series ban đầu với 0
        pie_data = pie_data.add(category_summary, fill_value=0).fillna(0)  # Cộng dữ liệu thực tế vào
        # Loại bỏ các danh mục không có trong fixed_categories nếu có lỗi dữ liệu cũ
        pie_data = pie_data[self.fixed_categories]
        # --------------------------------------------------------------------

        if pie_data.sum() > 0:
            self.ax_pie.pie(pie_data, labels=pie_data.index, autopct='%1.1f%%',
                            startangle=90, wedgeprops=dict(width=0.4))
            self.ax_pie.axis('equal')  # Đảm bảo biểu đồ tròn không bị méo
        else:
            self.ax_pie.text(0.5, 0.5, "Không có dữ liệu", ha='center', va='center')

        self.fig_pie.tight_layout()
        if self.pie_chart_canvas:
            self.pie_chart_canvas.draw()


# --- 4. Hàm Main để chạy ứng dụng ---
if __name__ == "__main__":
    root_fixed_cats = tk.Tk()
    style = ttk.Style(root_fixed_cats)
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass
    app = ExpenseTrackerApp_FixedCategories(root_fixed_cats)
    root_fixed_cats.mainloop()