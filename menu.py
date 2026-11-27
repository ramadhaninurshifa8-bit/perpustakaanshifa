
import streamlit as st
import mysql.connector
import pandas as pd

# ==============================
# KONFIGURASI HALAMAN
# ==============================

st.set_page_config(
    page_title="Aplikasi Perpustakaan",
    page_icon="📚",
    layout="wide"
)

# ==============================
# KONEKSI DATABASE MYSQL
# ==============================

def koneksi():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="db_perpustakaan"
    )

# ==============================
# JUDUL APLIKASI
# ==============================

st.title("📚 APLIKASI PERPUSTAKAAN")
st.write("Sistem Pengelolaan Data Buku Perpustakaan")

# ==============================
# MENU APLIKASI
# ==============================

menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Dashboard",
        "Tambah Buku",
        "Data Buku",
        "Edit Buku",
        "Hapus Buku"
    ]
)

# ==============================
# DASHBOARD
# ==============================

if menu == "Dashboard":

    st.subheader("Dashboard Perpustakaan")

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute("SELECT COUNT(*) FROM buku")
        jumlah_buku = cursor.fetchone()[0]

        cursor.execute("SELECT SUM(stok) FROM buku")
        total_stok = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(DISTINCT kategori) FROM buku")
        jumlah_kategori = cursor.fetchone()[0]

        col1, col2, col3 = st.columns(3)

        col1.metric("Jumlah Judul Buku", jumlah_buku)
        col2.metric("Total Stok Buku", total_stok)
        col3.metric("Jumlah Kategori", jumlah_kategori)

        cursor.close()
        db.close()

    except mysql.connector.Error as e:
        st.error(f"Koneksi database gagal: {e}")

# ==============================
# TAMBAH BUKU
# ==============================

elif menu == "Tambah Buku":

    st.subheader("➕ Tambah Data Buku")

    with st.form("form_tambah"):

        kode = st.text_input("Kode Buku")
        judul = st.text_input("Judul Buku")
        penulis = st.text_input("Nama Penulis")

        kategori = st.selectbox(
            "Kategori",
            [
                "Pendidikan",
                "Teknologi",
                "Novel",
                "Sejarah",
                "Agama",
                "Umum"
            ]
        )

        stok = st.number_input(
            "Stok Buku",
            min_value=0,
            step=1
        )

        simpan = st.form_submit_button("Simpan Buku")

        if simpan:

            if not kode.strip() or not judul.strip() or not penulis.strip():
                st.warning("Semua data harus diisi!")

            else:
                try:
                    db = koneksi()
                    cursor = db.cursor()

                    sql = """
                    INSERT INTO buku
                    (kode_buku, judul, penulis, kategori, stok)
                    VALUES (%s, %s, %s, %s, %s)
                    """

                    cursor.execute(
                        sql,
                        (
                            kode.strip(),
                            judul.strip(),
                            penulis.strip(),
                            kategori,
                            stok
                        )
                    )

                    db.commit()

                    st.success("Data buku berhasil disimpan!")

                    cursor.close()
                    db.close()

                except mysql.connector.Error as e:
                    st.error(f"Gagal menyimpan data: {e}")

# ==============================
# DATA BUKU
# ==============================

elif menu == "Data Buku":

    st.subheader("📖 Daftar Data Buku")

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute("""
            SELECT kode_buku, judul, penulis, kategori, stok
            FROM buku
            ORDER BY kode_buku
        """)

        data = cursor.fetchall()

        kolom = [
            "Kode Buku",
            "Judul",
            "Penulis",
            "Kategori",
            "Stok"
        ]

        df = pd.DataFrame(data, columns=kolom)

        cursor.close()
        db.close()

        pencarian = st.text_input("Cari kode atau judul buku")

        if pencarian:
            df = df[
                df["Kode Buku"].str.contains(
                    pencarian, case=False, na=False
                ) |
                df["Judul"].str.contains(
                    pencarian, case=False, na=False
                )
            ]

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.write(f"Jumlah data ditemukan: {len(df)}")

    except mysql.connector.Error as e:
        st.error(f"Gagal menampilkan data: {e}")

# ==============================
# EDIT BUKU
# ==============================

elif menu == "Edit Buku":

    st.subheader("✏️ Edit Data Buku")

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute("SELECT kode_buku FROM buku")
        daftar_kode = [row[0] for row in cursor.fetchall()]

        if daftar_kode:

            kode_pilih = st.selectbox(
                "Pilih Kode Buku",
                daftar_kode
            )

            cursor.execute(
                "SELECT * FROM buku WHERE kode_buku = %s",
                (kode_pilih,)
            )

            buku = cursor.fetchone()

            with st.form("form_edit"):

                judul_baru = st.text_input(
                    "Judul Buku",
                    value=buku[1]
                )

                penulis_baru = st.text_input(
                    "Penulis",
                    value=buku[2]
                )

                daftar_kategori = [
                    "Pendidikan",
                    "Teknologi",
                    "Novel",
                    "Sejarah",
                    "Agama",
                    "Umum"
                ]

                if buku[3] not in daftar_kategori:
                    daftar_kategori.append(buku[3])

                kategori_baru = st.selectbox(
                    "Kategori",
                    daftar_kategori,
                    index=daftar_kategori.index(buku[3])
                )

                stok_baru = st.number_input(
                    "Stok",
                    min_value=0,
                    step=1,
                    value=int(buku[4])
                )

                update = st.form_submit_button("Update Data")

                if update:

                    if not judul_baru.strip() or not penulis_baru.strip():
                        st.warning("Judul dan penulis wajib diisi!")

                    else:
                        cursor.execute("""
                            UPDATE buku
                            SET judul=%s,
                                penulis=%s,
                                kategori=%s,
                                stok=%s
                            WHERE kode_buku=%s
                        """, (
                            judul_baru.strip(),
                            penulis_baru.strip(),
                            kategori_baru,
                            stok_baru,
                            kode_pilih
                        ))

                        db.commit()
                        st.success("Data buku berhasil diperbarui!")

                        st.rerun()

        else:
            st.info("Belum ada data buku.")

        cursor.close()
        db.close()

    except mysql.connector.Error as e:
        st.error(f"Gagal mengedit data: {e}")

# ==============================
# HAPUS BUKU
# ==============================

elif menu == "Hapus Buku":

    st.subheader("🗑️ Hapus Data Buku")

    try:
        db = koneksi()
        cursor = db.cursor()

        cursor.execute("SELECT kode_buku, judul FROM buku")
        daftar_buku = cursor.fetchall()

        if daftar_buku:

            pilihan = st.selectbox(
                "Pilih Buku",
                daftar_buku,
                format_func=lambda x: f"{x[0]} - {x[1]}"
            )

            st.warning(
                f"Anda akan menghapus buku: {pilihan[1]}"
            )

            konfirmasi = st.checkbox(
                "Saya yakin ingin menghapus buku ini"
            )

            if st.button("Hapus Buku", type="primary"):

                if konfirmasi:

                    cursor.execute(
                        "DELETE FROM buku WHERE kode_buku=%s",
                        (pilihan[0],)
                    )

                    db.commit()

                    st.success("Data buku berhasil dihapus!")

                    st.rerun()

                else:
                    st.warning("Centang konfirmasi terlebih dahulu.")

        else:
            st.info("Belum ada data buku.")

        cursor.close()
        db.close()

    except mysql.connector.Error as e:
        st.error(f"Gagal menghapus data: {e}")
