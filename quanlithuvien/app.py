import streamlit as st
import pyodbc
import pandas as pd
from datetime import date

# --- CẤU HÌNH KẾT NỐI ---
SERVER_NAME = 'localhost'

DB_CONFIG = {
    'server': SERVER_NAME,
    'database': 'QUANLYTHUVIEN',
    'driver': '{ODBC Driver 17 for SQL Server}',
    'trusted_connection': 'yes'
}

# --- HÀM KẾT NỐI ---
def get_connection():
    try:
        conn_str = (
            f"DRIVER={DB_CONFIG['driver']};"
            f"SERVER={DB_CONFIG['server']};"
            f"DATABASE={DB_CONFIG['database']};"
            f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
        )
        return pyodbc.connect(conn_str)
    except pyodbc.Error:
        return None

# --- GIAO DIỆN CHÍNH ---
st.set_page_config(page_title="Quản Lý Thư Viện", layout="wide")
st.title("📚 Hệ Thống Quản Lý Thư Viện")

tab1, tab2, tab3, tab4 = st.tabs([
    "Mượn & Trả Sách",
    "Quản Lý Sách & Kho",
    "Thống Kê & Báo Cáo",
    "Độc Giả"
])

# TAB 1: MƯỢN & TRẢ SÁCH

with tab1:
    st.header("Quản Lý Lưu Thông")
    tab_muon, tab_tra = st.tabs(["Tạo Phiếu Mượn", "Xử Lý Trả Sách"])

    # --- TẠO PHIẾU MƯỢN ---
    with tab_muon:
        st.subheader("📝 Lập phiếu mới")
        with st.form("form_muon_sach"):
            col1, col2 = st.columns(2)

            with col1:
                ma_phieu = st.text_input("Mã Phiếu", key="mp_input")
                conn = get_connection()
                if conn:
                    df_dg = pd.read_sql(
                        "SELECT MaDocGia, TenDocGia FROM DOCGIA", conn
                    )
                    doc_gia_chon = st.selectbox(
                        "Chọn Độc Giả",
                        df_dg['MaDocGia'] + " - " + df_dg['TenDocGia']
                    )
                    conn.close()

            with col2:
                ngay_muon = st.date_input(
                    "Ngày mượn",
                    date.today(),
                    min_value=date.today()
                )
                ngay_hen_tra = st.date_input(
                    "Ngày hẹn trả",
                    date.today(),
                    min_value=ngay_muon
                )

            st.write("---")

            conn = get_connection()
            if conn:
                df_sach = pd.read_sql(
                    "SELECT MaSach, TenSach, SoLuongTon FROM SACH WHERE SoLuongTon > 0",
                    conn
                )
                list_sach_chon = st.multiselect(
                    "Chọn sách cần mượn",
                    df_sach['MaSach']
                    + " - "
                    + df_sach['TenSach']
                    + " (Tồn: "
                    + df_sach['SoLuongTon'].astype(str)
                    + ")"
                )
                conn.close()

            submit_muon = st.form_submit_button("Xác Nhận Mượn Sách")

            if submit_muon:
                if not ma_phieu:
                    st.error("Chưa nhập Mã Phiếu!")
                elif not list_sach_chon:
                    st.error("Chưa chọn sách!")
                else:
                    ma_dg = doc_gia_chon.split(" - ")[0]
                    conn = get_connection()
                    if conn:
                        try:
                            cursor = conn.cursor()
                            cursor.execute("""
                                INSERT INTO PHIEUMUON
                                VALUES (?, ?, ?, ?, N'DangMuon')
                            """, (ma_phieu, ma_dg, ngay_muon, ngay_hen_tra))

                            for s in list_sach_chon:
                                cursor.execute("""
                                    INSERT INTO CHITIETPHIEU
                                    VALUES (?, ?, N'Moi muon', N'DangMuon', NULL)
                                """, (ma_phieu, s.split(" - ")[0]))

                            conn.commit()
                            st.success("Tạo phiếu mượn thành công!")
                        except Exception as e:
                            st.error(e)
                        finally:
                            conn.close()

    # --- TRẢ SÁCH ---
    with tab_tra:
        st.subheader("♻️ Cập nhật trả sách")
        conn = get_connection()
        if conn:
            df = pd.read_sql("""
                SELECT CT.MaPhieu, CT.MaSach, S.TenSach, DG.TenDocGia
                FROM CHITIETPHIEU CT
                JOIN SACH S ON CT.MaSach = S.MaSach
                JOIN PHIEUMUON PM ON CT.MaPhieu = PM.MaPhieu
                JOIN DOCGIA DG ON PM.MaDocGia = DG.MaDocGia
                WHERE CT.TrangThai = N'DangMuon'
            """, conn)

            if not df.empty:
                chon = st.selectbox(
                    "Chọn sách trả",
                    df['MaPhieu'] + " | " + df['MaSach'] + " - " + df['TenSach']
                )

                if st.button("Xác Nhận Trả"):
                    ma_phieu, rest = chon.split(" | ")
                    ma_sach = rest.split(" - ")[0]

                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE CHITIETPHIEU
                        SET TrangThai = N'DaTra', NgayTraThucTe = GETDATE()
                        WHERE MaPhieu = ? AND MaSach = ?
                    """, (ma_phieu, ma_sach))
                    cursor.execute("""
                        UPDATE PHIEUMUON
                        SET TrangThai = N'DaTra'
                        WHERE MaPhieu = ?
                    """, (ma_phieu))
                    conn.commit()
                    st.success("Trả sách thành công!")
                    st.rerun()
            else:
                st.info("Không có sách đang mượn")
            conn.close()


# TAB 2: QUẢN LÝ SÁCH

with tab2:
    st.header("Quản Lý Kho Sách")
    col_search, col_add = st.columns(2)

    # --- TÌM KIẾM ---
    with col_search:
        keyword = st.text_input("Từ khóa")
        if st.button("Tìm"):
            conn = get_connection()
            if conn:
                st.dataframe(
                    pd.read_sql(f"EXEC sp_TimKiemSach N'{keyword}'", conn)
                )
                conn.close()

    # --- THÊM SÁCH ---
    with col_add:
        with st.form("form_sach"):
            ma = st.text_input("Mã Sách")
            ten = st.text_input("Tên Sách")
            tg = st.text_input("Tác Giả")
            nxb = st.text_input("NXB")
            nam = st.number_input(
                "Năm XB",
                min_value=1900,
                max_value=date.today().year,
                step=1
            )
            sl = st.number_input("Số Lượng", min_value=1, step=1)

            if st.form_submit_button("Lưu"):
                conn = get_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO SACH
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (ma, ten, tg, nxb, nam, sl))
                    conn.commit()
                    st.success("Thêm sách thành công")
                    conn.close()

# TAB 3: BÁO CÁO

with tab3:
    st.header("Báo Cáo")
    loai = st.radio("Chọn báo cáo", [
        "Độc giả quá hạn",
        "Sách đang mượn",
        "Thống kê theo NXB"
    ])

    if st.button("Xem"):
        conn = get_connection()
        if conn:
            if loai == "Độc giả quá hạn":
                df = pd.read_sql("EXEC sp_DanhSachQuaHan", conn)
            elif loai == "Sách đang mượn":
                df = pd.read_sql("EXEC sp_SachDangDuocMuon", conn)
            else:
                df = pd.read_sql(
                    "EXEC sp_ThongKeSach @LoaiThongKe='NXB'", conn
                )
            st.dataframe(df)
            conn.close()

# TAB 4: ĐỘC GIẢ

with tab4:
    st.header("Quản Lý Độc Giả")
    col_list, col_add = st.columns([2, 1])

    # --- THÊM ĐỘC GIẢ ---
    with col_add:
        with st.form("form_dg"):
            ma = st.text_input("Mã ĐG")
            ten = st.text_input("Tên")
            dc = st.text_input("Địa chỉ")
            sdt = st.text_input("SĐT")

            if st.form_submit_button("Thêm"):
                conn = get_connection()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO DOCGIA
                        VALUES (?, ?, ?, ?)
                    """, (ma, ten, dc, sdt))
                    conn.commit()
                    st.success("Thêm độc giả thành công")
                    conn.close()
                    st.rerun()

    # --- DANH SÁCH ĐỘC GIẢ ---
    with col_list:
        conn = get_connection()
        if conn:
            st.dataframe(pd.read_sql("SELECT * FROM DOCGIA", conn))
            conn.close()
