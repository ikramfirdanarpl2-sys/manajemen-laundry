import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import mysql.connector


# ==========================================
# KONEKSI DATABASE
# ==========================================

def koneksi_database():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",  # Password MySQL XAMPP
        database="db_laundry kautsar"
    )


# ==========================================
# APLIKASI MANAJEMEN LAUNDRY
# ==========================================

class AplikasiLaundry:

    def __init__(self, root):
        self.root = root
        self.root.title("Manajemen Laundry")
        self.root.geometry("1250x750")
        self.root.configure(bg="#eef2f7")

        self.id_transaksi = None
        self.id_pelanggan = None

        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.style.configure(
            "Treeview",
            rowheight=28,
            font=("Arial", 10)
        )

        self.style.configure(
            "Treeview.Heading",
            font=("Arial", 10, "bold")
        )

        self.buat_tampilan()
        self.load_layanan()
        self.load_data()

    # ======================================
    # TAMPILAN
    # ======================================

    def buat_tampilan(self):

        judul = tk.Label(
            self.root,
            text="APLIKASI MANAJEMEN LAUNDRY",
            font=("Arial", 22, "bold"),
            bg="#eef2f7",
            fg="#1e3a8a"
        )
        judul.pack(pady=15)

        # Dashboard
        dashboard = tk.Frame(self.root, bg="#eef2f7")
        dashboard.pack(fill="x", padx=15)

        self.label_total = self.buat_kartu(
            dashboard, "Total Transaksi", "0", "#2563eb"
        )

        self.label_pendapatan = self.buat_kartu(
            dashboard, "Total Pendapatan", "Rp 0", "#16a34a"
        )

        self.label_belum = self.buat_kartu(
            dashboard, "Belum Dibayar", "0", "#dc2626"
        )

        # Form
        form = tk.LabelFrame(
            self.root,
            text="Form Data Laundry",
            font=("Arial", 11, "bold"),
            bg="#eef2f7",
            padx=10,
            pady=10
        )
        form.pack(fill="x", padx=15, pady=10)

        # Baris 1
        tk.Label(form, text="Nama Pelanggan", bg="#eef2f7").grid(
            row=0, column=0, sticky="w", padx=5, pady=5
        )

        self.nama_entry = ttk.Entry(form, width=30)
        self.nama_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="No. HP", bg="#eef2f7").grid(
            row=0, column=2, sticky="w", padx=5, pady=5
        )

        self.hp_entry = ttk.Entry(form, width=25)
        self.hp_entry.grid(row=0, column=3, padx=5, pady=5)

        # Baris 2
        tk.Label(form, text="Alamat", bg="#eef2f7").grid(
            row=1, column=0, sticky="w", padx=5, pady=5
        )

        self.alamat_entry = ttk.Entry(form, width=30)
        self.alamat_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Jenis Layanan", bg="#eef2f7").grid(
            row=1, column=2, sticky="w", padx=5, pady=5
        )

        self.layanan_combo = ttk.Combobox(
            form,
            width=23,
            state="readonly"
        )
        self.layanan_combo.grid(row=1, column=3, padx=5, pady=5)

        # Baris 3
        tk.Label(form, text="Berat (Kg)", bg="#eef2f7").grid(
            row=2, column=0, sticky="w", padx=5, pady=5
        )

        self.berat_entry = ttk.Entry(form, width=30)
        self.berat_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(form, text="Status Proses", bg="#eef2f7").grid(
            row=2, column=2, sticky="w", padx=5, pady=5
        )

        self.status_combo = ttk.Combobox(
            form,
            values=[
                "Menunggu",
                "Diproses",
                "Selesai",
                "Diambil"
            ],
            width=23,
            state="readonly"
        )
        self.status_combo.grid(row=2, column=3, padx=5, pady=5)
        self.status_combo.set("Menunggu")

        # Baris 4
        tk.Label(form, text="Status Pembayaran", bg="#eef2f7").grid(
            row=3, column=0, sticky="w", padx=5, pady=5
        )

        self.bayar_combo = ttk.Combobox(
            form,
            values=["Belum Bayar", "Lunas"],
            width=27,
            state="readonly"
        )
        self.bayar_combo.grid(row=3, column=1, padx=5, pady=5)
        self.bayar_combo.set("Belum Bayar")

        tk.Label(form, text="Total Biaya", bg="#eef2f7").grid(
            row=3, column=2, sticky="w", padx=5, pady=5
        )

        self.total_label = tk.Label(
            form,
            text="Rp 0",
            font=("Arial", 12, "bold"),
            fg="#16a34a",
            bg="#eef2f7"
        )
        self.total_label.grid(row=3, column=3, sticky="w", padx=5, pady=5)

        # Tombol
        tombol = tk.Frame(form, bg="#eef2f7")
        tombol.grid(row=4, column=0, columnspan=4, pady=10)

        ttk.Button(
            tombol,
            text="Hitung Biaya",
            command=self.hitung_biaya
        ).pack(side="left", padx=5)

        ttk.Button(
            tombol,
            text="Tambah / Simpan",
            command=self.simpan_data
        ).pack(side="left", padx=5)

        ttk.Button(
            tombol,
            text="Data Baru",
            command=self.bersihkan_form
        ).pack(side="left", padx=5)

        ttk.Button(
            tombol,
            text="Hapus Terpilih",
            command=self.hapus_data
        ).pack(side="left", padx=5)

        ttk.Button(
            tombol,
            text="Refresh",
            command=self.load_data
        ).pack(side="left", padx=5)

        # Pencarian
        pencarian = tk.Frame(self.root, bg="#eef2f7")
        pencarian.pack(fill="x", padx=15, pady=5)

        tk.Label(
            pencarian,
            text="Cari pelanggan:",
            bg="#eef2f7",
            font=("Arial", 10, "bold")
        ).pack(side="left")

        self.search_entry = ttk.Entry(pencarian, width=35)
        self.search_entry.pack(side="left", padx=5)

        ttk.Button(
            pencarian,
            text="Cari",
            command=self.cari_data
        ).pack(side="left", padx=5)

        ttk.Button(
            pencarian,
            text="Tampilkan Semua",
            command=self.load_data
        ).pack(side="left", padx=5)

        # Tabel
        tabel_frame = tk.Frame(self.root)
        tabel_frame.pack(fill="both", expand=True, padx=15, pady=10)

        kolom = (
            "ID",
            "Nama",
            "No HP",
            "Layanan",
            "Berat",
            "Total",
            "Tanggal",
            "Proses",
            "Pembayaran"
        )

        self.tabel = ttk.Treeview(
            tabel_frame,
            columns=kolom,
            show="headings"
        )

        lebar = [50, 150, 110, 130, 70, 120, 140, 100, 110]

        for i, nama_kolom in enumerate(kolom):
            self.tabel.heading(
                nama_kolom,
                text=nama_kolom
            )

            self.tabel.column(
                nama_kolom,
                width=lebar[i],
                anchor="center"
            )

        scroll_y = ttk.Scrollbar(
            tabel_frame,
            orient="vertical",
            command=self.tabel.yview
        )

        scroll_x = ttk.Scrollbar(
            tabel_frame,
            orient="horizontal",
            command=self.tabel.xview
        )

        self.tabel.configure(
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )

        self.tabel.pack(side="top", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")

        self.tabel.bind(
            "<<TreeviewSelect>>",
            self.pilih_data
        )

    # ======================================
    # KARTU DASHBOARD
    # ======================================

    def buat_kartu(self, parent, judul, nilai, warna):

        kartu = tk.Frame(
            parent,
            bg=warna,
            height=90
        )

        kartu.pack(
            side="left",
            fill="x",
            expand=True,
            padx=5,
            pady=5
        )

        kartu.pack_propagate(False)

        tk.Label(
            kartu,
            text=judul,
            font=("Arial", 10),
            fg="white",
            bg=warna
        ).pack(pady=(10, 3))

        label_nilai = tk.Label(
            kartu,
            text=nilai,
            font=("Arial", 17, "bold"),
            fg="white",
            bg=warna
        )

        label_nilai.pack()

        return label_nilai

    # ======================================
    # LOAD LAYANAN
    # ======================================

    def load_layanan(self):

        try:
            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                "SELECT nama_layanan FROM layanan"
            )

            hasil = cursor.fetchall()

            self.layanan_combo["values"] = [
                data[0] for data in hasil
            ]

            if hasil:
                self.layanan_combo.current(0)

            cursor.close()
            db.close()

        except Exception as e:
            messagebox.showerror(
                "Kesalahan Database",
                str(e)
            )

    # ======================================
    # HITUNG BIAYA
    # ======================================

    def hitung_biaya(self):

        try:
            berat = float(
                self.berat_entry.get().replace(",", ".")
            )

            if berat <= 0:
                messagebox.showwarning(
                    "Peringatan",
                    "Berat harus lebih dari 0 Kg!"
                )
                return

            layanan = self.layanan_combo.get()

            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                """
                SELECT harga_per_kg
                FROM layanan
                WHERE nama_layanan=%s
                """,
                (layanan,)
            )

            hasil = cursor.fetchone()

            cursor.close()
            db.close()

            if hasil is None:
                messagebox.showwarning(
                    "Peringatan",
                    "Layanan belum dipilih!"
                )
                return

            harga = float(hasil[0])
            total = berat * harga

            self.total_label.config(
                text=f"Rp {total:,.0f}"
            )

        except ValueError:
            messagebox.showwarning(
                "Peringatan",
                "Masukkan berat dengan angka yang benar!"
            )

        except Exception as e:
            messagebox.showerror(
                "Kesalahan",
                str(e)
            )

    # ======================================
    # SIMPAN / UPDATE DATA
    # ======================================

    def simpan_data(self):

        nama = self.nama_entry.get().strip()
        hp = self.hp_entry.get().strip()
        alamat = self.alamat_entry.get().strip()
        layanan = self.layanan_combo.get()
        status = self.status_combo.get()
        pembayaran = self.bayar_combo.get()

        try:
            berat = float(
                self.berat_entry.get().replace(",", ".")
            )

            if berat <= 0:
                messagebox.showwarning(
                    "Peringatan",
                    "Berat pakaian harus lebih dari 0!"
                )
                return

        except ValueError:
            messagebox.showwarning(
                "Peringatan",
                "Berat pakaian harus berupa angka!"
            )
            return

        if nama == "":
            messagebox.showwarning(
                "Peringatan",
                "Nama pelanggan wajib diisi!"
            )
            return

        if layanan == "":
            messagebox.showwarning(
                "Peringatan",
                "Pilih jenis layanan!"
            )
            return

        try:
            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                """
                SELECT id_layanan, harga_per_kg
                FROM layanan
                WHERE nama_layanan=%s
                """,
                (layanan,)
            )

            data_layanan = cursor.fetchone()

            if data_layanan is None:
                messagebox.showwarning(
                    "Peringatan",
                    "Layanan tidak ditemukan!"
                )
                return

            id_layanan = data_layanan[0]
            harga = float(data_layanan[1])
            total = berat * harga

            # Mencari pelanggan berdasarkan nomor HP
            cursor.execute(
                """
                SELECT id_pelanggan
                FROM pelanggan
                WHERE no_hp=%s
                """,
                (hp,)
            )

            data_pelanggan = cursor.fetchone()

            if data_pelanggan:

                id_pelanggan = data_pelanggan[0]

                cursor.execute(
                    """
                    UPDATE pelanggan
                    SET nama=%s, alamat=%s
                    WHERE id_pelanggan=%s
                    """,
                    (nama, alamat, id_pelanggan)
                )

            else:

                cursor.execute(
                    """
                    INSERT INTO pelanggan
                    (nama, no_hp, alamat)
                    VALUES (%s, %s, %s)
                    """,
                    (nama, hp, alamat)
                )

                id_pelanggan = cursor.lastrowid

            # Jika sedang mengedit
            if self.id_transaksi is not None:

                cursor.execute(
                    """
                    UPDATE transaksi_laundry
                    SET id_pelanggan=%s,
                        id_layanan=%s,
                        berat=%s,
                        total_biaya=%s,
                        status_proses=%s
                    WHERE id_transaksi=%s
                    """,
                    (
                        id_pelanggan,
                        id_layanan,
                        berat,
                        total,
                        status,
                        self.id_transaksi
                    )
                )

                # Update pembayaran
                cursor.execute(
                    """
                    UPDATE pembayaran
                    SET jumlah_bayar=%s,
                        status_pembayaran=%s,
                        tanggal_bayar=IF(
                            %s='Lunas',
                            NOW(),
                            NULL
                        )
                    WHERE id_transaksi=%s
                    """,
                    (
                        total,
                        pembayaran,
                        pembayaran,
                        self.id_transaksi
                    )
                )

                # Kalau data pembayaran belum ada
                cursor.execute(
                    """
                    SELECT id_pembayaran
                    FROM pembayaran
                    WHERE id_transaksi=%s
                    """,
                    (self.id_transaksi,)
                )

                if cursor.fetchone() is None:

                    cursor.execute(
                        """
                        INSERT INTO pembayaran
                        (
                            id_transaksi,
                            jumlah_bayar,
                            status_pembayaran,
                            tanggal_bayar
                        )
                        VALUES (%s, %s, %s,
                            IF(%s='Lunas', NOW(), NULL))
                        """,
                        (
                            self.id_transaksi,
                            total,
                            pembayaran,
                            pembayaran
                        )
                    )

                pesan = "Data transaksi berhasil diperbarui!"

            else:

                # Tambah transaksi baru
                cursor.execute(
                    """
                    INSERT INTO transaksi_laundry
                    (
                        id_pelanggan,
                        id_layanan,
                        berat,
                        total_biaya,
                        status_proses
                    )
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        id_pelanggan,
                        id_layanan,
                        berat,
                        total,
                        status
                    )
                )

                id_baru = cursor.lastrowid

                # Tambah pembayaran
                cursor.execute(
                    """
                    INSERT INTO pembayaran
                    (
                        id_transaksi,
                        jumlah_bayar,
                        status_pembayaran,
                        tanggal_bayar
                    )
                    VALUES (%s, %s, %s,
                        IF(%s='Lunas', NOW(), NULL))
                    """,
                    (
                        id_baru,
                        total,
                        pembayaran,
                        pembayaran
                    )
                )

                pesan = "Transaksi laundry berhasil ditambahkan!"

            db.commit()
            cursor.close()
            db.close()

            messagebox.showinfo(
                "Berhasil",
                pesan
            )

            self.bersihkan_form()
            self.load_data()

        except Exception as e:

            try:
                db.rollback()
                db.close()
            except:
                pass

            messagebox.showerror(
                "Kesalahan",
                str(e)
            )

    # ======================================
    # LOAD DATA TABEL
    # ======================================

    def load_data(self):

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        try:
            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                """
                SELECT
                    t.id_transaksi,
                    p.nama,
                    p.no_hp,
                    l.nama_layanan,
                    t.berat,
                    t.total_biaya,
                    t.tanggal,
                    t.status_proses,
                    COALESCE(b.status_pembayaran, 'Belum Bayar')
                FROM transaksi_laundry t
                JOIN pelanggan p
                    ON t.id_pelanggan=p.id_pelanggan
                JOIN layanan l
                    ON t.id_layanan=l.id_layanan
                LEFT JOIN pembayaran b
                    ON t.id_transaksi=b.id_transaksi
                ORDER BY t.id_transaksi DESC
                """
            )

            hasil = cursor.fetchall()

            for data in hasil:

                total = float(data[5])

                self.tabel.insert(
                    "",
                    "end",
                    values=(
                        data[0],
                        data[1],
                        data[2],
                        data[3],
                        data[4],
                        f"Rp {total:,.0f}",
                        data[6],
                        data[7],
                        data[8]
                    )
                )

            # Dashboard
            cursor.execute(
                """
                SELECT
                    COUNT(*),
                    COALESCE(SUM(total_biaya), 0)
                FROM transaksi_laundry
                """
            )

            statistik = cursor.fetchone()

            self.label_total.config(
                text=str(statistik[0])
            )

            self.label_pendapatan.config(
                text=f"Rp {float(statistik[1]):,.0f}"
            )

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM pembayaran
                WHERE status_pembayaran='Belum Bayar'
                """
            )

            belum = cursor.fetchone()[0]

            self.label_belum.config(
                text=str(belum)
            )

            cursor.close()
            db.close()

        except Exception as e:
            messagebox.showerror(
                "Kesalahan Database",
                str(e)
            )

    # ======================================
    # PILIH DATA TABEL
    # ======================================

    def pilih_data(self, event=None):

        pilihan = self.tabel.selection()

        if not pilihan:
            return

        data = self.tabel.item(pilihan[0])["values"]

        self.id_transaksi = data[0]

        try:
            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                """
                SELECT
                    p.id_pelanggan,
                    p.nama,
                    p.no_hp,
                    p.alamat,
                    l.nama_layanan,
                    t.berat,
                    t.status_proses,
                    b.status_pembayaran
                FROM transaksi_laundry t
                JOIN pelanggan p
                    ON t.id_pelanggan=p.id_pelanggan
                JOIN layanan l
                    ON t.id_layanan=l.id_layanan
                LEFT JOIN pembayaran b
                    ON t.id_transaksi=b.id_transaksi
                WHERE t.id_transaksi=%s
                """,
                (self.id_transaksi,)
            )

            hasil = cursor.fetchone()

            if hasil:

                self.id_pelanggan = hasil[0]

                self.nama_entry.delete(0, tk.END)
                self.nama_entry.insert(0, hasil[1])

                self.hp_entry.delete(0, tk.END)
                self.hp_entry.insert(0, hasil[2] or "")

                self.alamat_entry.delete(0, tk.END)
                self.alamat_entry.insert(0, hasil[3] or "")

                self.layanan_combo.set(hasil[4])

                self.berat_entry.delete(0, tk.END)
                self.berat_entry.insert(0, hasil[5])

                self.status_combo.set(hasil[6])

                self.bayar_combo.set(
                    hasil[7] or "Belum Bayar"
                )

                self.hitung_biaya()

            cursor.close()
            db.close()

        except Exception as e:
            messagebox.showerror(
                "Kesalahan",
                str(e)
            )

    # ======================================
    # HAPUS DATA
    # ======================================

    def hapus_data(self):

        pilihan = self.tabel.selection()

        if not pilihan:
            messagebox.showwarning(
                "Peringatan",
                "Pilih data transaksi yang ingin dihapus!"
            )
            return

        data = self.tabel.item(pilihan[0])["values"]
        id_transaksi = data[0]

        yakin = messagebox.askyesno(
            "Konfirmasi",
            "Apakah Anda yakin ingin menghapus transaksi ini?"
        )

        if not yakin:
            return

        try:
            db = koneksi_database()
            cursor = db.cursor()

            # Hapus pembayaran terlebih dahulu
            cursor.execute(
                """
                DELETE FROM pembayaran
                WHERE id_transaksi=%s
                """,
                (id_transaksi,)
            )

            # Hapus transaksi
            cursor.execute(
                """
                DELETE FROM transaksi_laundry
                WHERE id_transaksi=%s
                """,
                (id_transaksi,)
            )

            db.commit()

            cursor.close()
            db.close()

            messagebox.showinfo(
                "Berhasil",
                "Transaksi berhasil dihapus!"
            )

            self.bersihkan_form()
            self.load_data()

        except Exception as e:

            messagebox.showerror(
                "Kesalahan",
                str(e)
            )

    # ======================================
    # PENCARIAN DATA
    # ======================================

    def cari_data(self):

        keyword = self.search_entry.get().strip()

        for item in self.tabel.get_children():
            self.tabel.delete(item)

        try:
            db = koneksi_database()
            cursor = db.cursor()

            cursor.execute(
                """
                SELECT
                    t.id_transaksi,
                    p.nama,
                    p.no_hp,
                    l.nama_layanan,
                    t.berat,
                    t.total_biaya,
                    t.tanggal,
                    t.status_proses,
                    COALESCE(b.status_pembayaran, 'Belum Bayar')
                FROM transaksi_laundry t
                JOIN pelanggan p
                    ON t.id_pelanggan=p.id_pelanggan
                JOIN layanan l
                    ON t.id_layanan=l.id_layanan
                LEFT JOIN pembayaran b
                    ON t.id_transaksi=b.id_transaksi
                WHERE p.nama LIKE %s
                   OR p.no_hp LIKE %s
                ORDER BY t.id_transaksi DESC
                """,
                (f"%{keyword}%", f"%{keyword}%")
            )

            hasil = cursor.fetchall()

            for data in hasil:

                self.tabel.insert(
                    "",
                    "end",
                    values=(
                        data[0],
                        data[1],
                        data[2],
                        data[3],
                        data[4],
                        f"Rp {float(data[5]):,.0f}",
                        data[6],
                        data[7],
                        data[8]
                    )
                )

            cursor.close()
            db.close()

        except Exception as e:
            messagebox.showerror(
                "Kesalahan",
                str(e)
            )

    # ======================================
    # BERSIHKAN FORM
    # ======================================

    def bersihkan_form(self):

        self.id_transaksi = None
        self.id_pelanggan = None

        self.nama_entry.delete(0, tk.END)
        self.hp_entry.delete(0, tk.END)
        self.alamat_entry.delete(0, tk.END)
        self.berat_entry.delete(0, tk.END)

        self.status_combo.set("Menunggu")
        self.bayar_combo.set("Belum Bayar")

        if self.layanan_combo["values"]:
            self.layanan_combo.current(0)

        self.total_label.config(
            text="Rp 0"
        )

        for item in self.tabel.selection():
            self.tabel.selection_remove(item)


# ==========================================
# MENJALANKAN PROGRAM
# ==========================================

if __name__ == "__main__":

    root = tk.Tk()

    aplikasi = AplikasiLaundry(root)

    root.mainloop()