import tkinter as tk
from tkinter import messagebox


# ==========================================
# MODUL OOP: Class Peserta & ItemTagihan
# ==========================================
class Peserta:
    def __init__(self, nama: str):
        # MODUL VARIABEL & TIPE DATA
        self.nama = nama
        self.total_tagihan = 0.0
        self.sudah_bayar = 0.0

    def selisih_bersih(self) -> float:
        """
        Positif -> menalangi lebih dari porsinya (berhak menerima penggantian).
        Negatif -> masih kurang bayar / harus mengganti.
        """
        return self.sudah_bayar - self.total_tagihan

    def status_bayar(self) -> str:
        # MODUL PENGKONDISIAN
        selisih = self.selisih_bersih()
        if self.total_tagihan <= 0 and self.sudah_bayar <= 0:
            return "Belum ada transaksi"
        elif abs(selisih) <= 1.0:
            return "PAS / LUNAS"
        elif selisih > 0:
            return f"Talangan +Rp{selisih:,.0f}"
        else:
            return f"Kurang Rp{abs(selisih):,.0f}"


class ItemTagihan:
    def __init__(
        self,
        nama_item: str,
        harga_dasar: float,
        pajak_persen: float,
        mode_bagi: str,
        peserta_terlibat: list,
        porsi_kustom: dict
    ):
        self.nama_item = nama_item
        self.harga_dasar = harga_dasar
        self.pajak_persen = pajak_persen
        self.harga_total = harga_dasar * (1.0 + pajak_persen / 100.0)
        self.mode_bagi = mode_bagi          # "Rata" atau "Kustom"
        self.peserta_terlibat = peserta_terlibat
        self.porsi_kustom = porsi_kustom    # Sudah termasuk pajak/service

    def format_baris(self) -> str:
        anggota = ", ".join(self.peserta_terlibat)
        info_pajak = f" (+{self.pajak_persen:.0f}% tax)" if self.pajak_persen > 0 else ""
        return f"{self.nama_item} - Rp{self.harga_total:,.0f}{info_pajak} [{self.mode_bagi}: {anggota}]"


# ==========================================
# MODUL GUI & OOP: Class Utama FairSplit
# ==========================================
class FairSplitApp:
    def __init__(self, root):
        self.root = root
        self.root.title("FairSplit - Kalkulator & Pencatat Patungan Grup")
        self.root.geometry("820x690")
        self.root.resizable(False, False)

        # Dimulai kosong agar peserta diinput manual
        self.daftar_peserta = []
        self.daftar_item = []

        self.bangun_ui()
        self.perbarui_tampilan()

    def bangun_ui(self):
        header = tk.Label(
            self.root,
            text="FAIRSPLIT - GROUP BILL, TAX & SETTLE-UP",
            font=("Arial", 13, "bold"),
            bg="#00695C",
            fg="white",
            pady=10
        )
        header.pack(fill="x")

        # --- Bagian 1: Kelola Anggota Grup ---
        frame_peserta = tk.LabelFrame(self.root, text="1. Anggota Grup Patungan", padx=12, pady=8)
        frame_peserta.pack(fill="x", padx=15, pady=8)

        tk.Label(frame_peserta, text="Nama Peserta:").pack(side="left")
        self.entry_peserta = tk.Entry(frame_peserta, width=22)
        self.entry_peserta.pack(side="left", padx=6)

        btn_add_peserta = tk.Button(
            frame_peserta, text="+ Tambah Anggota", command=self.aksi_tambah_peserta, bg="#00897B", fg="white"
        )
        btn_add_peserta.pack(side="left", padx=4)

        btn_reset = tk.Button(
            frame_peserta, text="Reset Semua", command=self.reset_semua_data, bg="#455A64", fg="white"
        )
        btn_reset.pack(side="right", padx=4)

        self.label_anggota = tk.Label(
            frame_peserta, text="Anggota: (Belum ada anggota)", font=("Arial", 9, "bold"), fg="#004D40"
        )
        self.label_anggota.pack(side="left", padx=12)

        # --- Bagian 2: Input Item Tagihan + Pajak ---
        frame_item = tk.LabelFrame(self.root, text="2. Tambah Item / Biaya Patungan", padx=12, pady=8)
        frame_item.pack(fill="x", padx=15, pady=6)

        tk.Label(frame_item, text="Nama Item:").grid(row=0, column=0, sticky="w", pady=4)
        self.entry_item = tk.Entry(frame_item, width=22)
        self.entry_item.grid(row=0, column=1, padx=6, sticky="w")

        tk.Label(frame_item, text="Harga Dasar (Rp):").grid(row=0, column=2, sticky="w", pady=4)
        self.entry_harga = tk.Entry(frame_item, width=14)
        self.entry_harga.grid(row=0, column=3, padx=6, sticky="w")

        tk.Label(frame_item, text="Pajak/Service (%):").grid(row=0, column=4, sticky="w", pady=4)
        self.entry_pajak = tk.Entry(frame_item, width=8)
        self.entry_pajak.insert(0, "0")
        self.entry_pajak.grid(row=0, column=5, padx=6, sticky="w")

        tk.Label(frame_item, text="Mode Bagi:").grid(row=1, column=0, sticky="w", pady=4)
        self.var_mode = tk.StringVar(value="Rata")
        frame_radio = tk.Frame(frame_item)
        frame_radio.grid(row=1, column=1, columnspan=2, sticky="w", padx=4)
        tk.Radiobutton(frame_radio, text="Bagi Rata", variable=self.var_mode, value="Rata").pack(side="left")
        tk.Radiobutton(frame_radio, text="Bobot/Porsi Kustom", variable=self.var_mode, value="Kustom").pack(side="left")

        tk.Label(frame_item, text="Bobot (pisah koma):").grid(row=1, column=3, sticky="w", pady=4)
        self.entry_bobot = tk.Entry(frame_item, width=16)
        self.entry_bobot.insert(0, "1, 1")
        self.entry_bobot.grid(row=1, column=4, columnspan=2, padx=6, sticky="w")

        btn_add_item = tk.Button(
            frame_item,
            text="+ Tambah Item Tagihan",
            command=self.aksi_tambah_item,
            bg="#1E88E5",
            fg="white",
            font=("Arial", 9, "bold"),
            padx=12
        )
        btn_add_item.grid(row=2, column=0, columnspan=6, pady=(8, 2))

        # --- Bagian 3: Daftar Item & Ringkasan per Peserta ---
        frame_tengah = tk.Frame(self.root)
        frame_tengah.pack(fill="both", expand=True, padx=15, pady=6)

        frame_kiri = tk.LabelFrame(frame_tengah, text="3. Daftar Item", padx=8, pady=8)
        frame_kiri.pack(side="left", fill="both", expand=True, padx=(0, 6))

        self.listbox_item = tk.Listbox(frame_kiri, height=8, font=("Consolas", 9))
        self.listbox_item.pack(fill="both", expand=True)

        btn_hapus_item = tk.Button(
            frame_kiri, text="Hapus Item Terpilih", command=self.hapus_item_terpilih, bg="#C62828", fg="white"
        )
        btn_hapus_item.pack(pady=(6, 0))

        frame_kanan = tk.LabelFrame(frame_tengah, text="4. Rincian Tagihan per Orang", padx=8, pady=8)
        frame_kanan.pack(side="right", fill="both", expand=True, padx=(6, 0))

        self.listbox_rekap = tk.Listbox(frame_kanan, height=8, font=("Consolas", 9))
        self.listbox_rekap.pack(fill="both", expand=True)

        self.label_grand_total = tk.Label(
            frame_kanan, text="Grand Total: Rp0", font=("Arial", 10, "bold"), fg="#00695C"
        )
        self.label_grand_total.pack(pady=(6, 0))

        # --- Bagian 4: Rekomendasi Settle-Up ---
        frame_settle = tk.LabelFrame(self.root, text="5. Rekomendasi Penggantian Dana (Settle-Up)", padx=12, pady=6)
        frame_settle.pack(fill="x", padx=15, pady=4)

        self.listbox_settle = tk.Listbox(frame_settle, height=4, font=("Consolas", 9))
        self.listbox_settle.pack(fill="x")

        # --- Bagian 5: Catat Pembayaran & Simpan .txt ---
        frame_bayar = tk.LabelFrame(self.root, text="6. Catat Pembayaran Peserta", padx=12, pady=8)
        frame_bayar.pack(fill="x", padx=15, pady=(4, 12))

        tk.Label(frame_bayar, text="Pilih Peserta:").pack(side="left")
        self.var_peserta_bayar = tk.StringVar(value="")
        self.menu_peserta = tk.OptionMenu(frame_bayar, self.var_peserta_bayar, "")
        self.menu_peserta.config(width=14)
        self.menu_peserta.pack(side="left", padx=6)

        tk.Label(frame_bayar, text="Nominal Bayar (Rp):").pack(side="left")
        self.entry_bayar = tk.Entry(frame_bayar, width=14)
        self.entry_bayar.pack(side="left", padx=6)

        btn_bayar = tk.Button(
            frame_bayar, text="Catat Bayar", command=self.catat_pembayaran, bg="#2E7D32", fg="white", font=("Arial", 9, "bold")
        )
        btn_bayar.pack(side="left", padx=6)

        btn_simpan = tk.Button(
            frame_bayar, text="Simpan Rekap (.txt)", command=self.simpan_rekap_txt, bg="#37474F", fg="white", font=("Arial", 9, "bold")
        )
        btn_simpan.pack(side="right", padx=4)

    # ==========================================
    # MODUL FUNCTION: Logika Patungan, Bayar & Settle-Up
    # ==========================================
    def _refresh_dropdown_peserta(self):
        menu = self.menu_peserta["menu"]
        menu.delete(0, "end")
        nama_list = [p.nama for p in self.daftar_peserta]
        for nama in nama_list:
            menu.add_command(label=nama, command=lambda value=nama: self.var_peserta_bayar.set(value))
        if nama_list:
            if self.var_peserta_bayar.get() not in nama_list:
                self.var_peserta_bayar.set(nama_list[0])
        else:
            self.var_peserta_bayar.set("")

    def aksi_tambah_peserta(self):
        nama = self.entry_peserta.get().strip()
        if not nama:
            messagebox.showwarning("Input Kosong", "Masukkan nama peserta terlebih dahulu.")
            return
        for p in self.daftar_peserta:
            if p.nama.lower() == nama.lower():
                messagebox.showinfo("Duplikat", "Nama peserta sudah ada di grup.")
                return

        self.daftar_peserta.append(Peserta(nama))
        self._refresh_dropdown_peserta()
        self.entry_peserta.delete(0, tk.END)
        self.perbarui_tampilan()

    def aksi_tambah_item(self):
        if not self.daftar_peserta:
            messagebox.showwarning("Belum Ada Anggota", "Tambahkan minimal 1 anggota grup terlebih dahulu.")
            return

        nama_item = self.entry_item.get().strip()
        if not nama_item:
            messagebox.showwarning("Input Kosong", "Nama item tidak boleh kosong.")
            return

        try:
            harga_dasar = float(self.entry_harga.get())
            pajak_persen = float(self.entry_pajak.get())
            if harga_dasar <= 0 or pajak_persen < 0:
                messagebox.showwarning("Nilai Tidak Valid", "Harga dasar harus > 0 dan pajak tidak boleh negatif.")
                return
        except ValueError:
            messagebox.showerror("Format Salah", "Harga dasar dan pajak harus berupa angka.")
            return

        harga_setelah_pajak = harga_dasar * (1.0 + pajak_persen / 100.0)
        mode = self.var_mode.get()
        peserta_terlibat = [p.nama for p in self.daftar_peserta]
        porsi_kustom = {}

        # MODUL PENGKONDISIAN: Bagi rata vs bobot/porsi kustom
        if mode == "Kustom":
            try:
                bobot_raw = [float(x.strip()) for x in self.entry_bobot.get().split(",") if x.strip() != ""]
                if len(bobot_raw) != len(peserta_terlibat) or any(b < 0 for b in bobot_raw):
                    messagebox.showwarning(
                        "Bobot Tidak Sesuai",
                        f"Masukkan {len(peserta_terlibat)} angka bobot (dipisah koma) sesuai jumlah anggota, tidak boleh negatif."
                    )
                    return
                total_bobot = sum(bobot_raw)
                if total_bobot <= 0:
                    messagebox.showwarning("Bobot Nol", "Total bobot harus lebih dari 0.")
                    return
                # MODUL PERULANGAN: Hitung bagian tiap peserta berdasarkan bobot
                for nama, bobot in zip(peserta_terlibat, bobot_raw):
                    porsi_kustom[nama] = (bobot / total_bobot) * harga_setelah_pajak
            except ValueError:
                messagebox.showerror("Format Bobot Salah", "Bobot porsi harus berupa angka, contoh: 1, 2")
                return
        else:
            bagian_rata = harga_setelah_pajak / len(peserta_terlibat)
            for nama in peserta_terlibat:
                porsi_kustom[nama] = bagian_rata

        item_baru = ItemTagihan(nama_item, harga_dasar, pajak_persen, mode, peserta_terlibat, porsi_kustom)
        self.daftar_item.append(item_baru)

        self.entry_item.delete(0, tk.END)
        self.entry_harga.delete(0, tk.END)
        self.perbarui_tampilan()

    def hapus_item_terpilih(self):
        sel = self.listbox_item.curselection()
        if sel:
            self.daftar_item.pop(sel[0])
            self.perbarui_tampilan()

    def catat_pembayaran(self):
        nama_peserta = self.var_peserta_bayar.get()
        if not nama_peserta:
            messagebox.showwarning("Pilih Peserta", "Tambahkan dan pilih peserta terlebih dahulu.")
            return
        try:
            nominal = float(self.entry_bayar.get())
            if nominal <= 0:
                messagebox.showwarning("Nominal Tidak Valid", "Nominal pembayaran harus lebih dari 0.")
                return
        except ValueError:
            messagebox.showerror("Format Salah", "Nominal pembayaran harus berupa angka.")
            return

        for p in self.daftar_peserta:
            if p.nama == nama_peserta:
                p.sudah_bayar += nominal
                break

        self.entry_bayar.delete(0, tk.END)
        self.perbarui_tampilan()

    def hitung_tagihan_per_peserta(self):
        for p in self.daftar_peserta:
            p.total_tagihan = 0.0

        # MODUL PERULANGAN: Akumulasi bagian tiap item ke masing-masing peserta
        for item in self.daftar_item:
            for p in self.daftar_peserta:
                if p.nama in item.porsi_kustom:
                    p.total_tagihan += item.porsi_kustom[p.nama]

    def hitung_settle_up(self) -> list:
        penghutang = []
        penerima = []

        for p in self.daftar_peserta:
            selisih = p.selisih_bersih()
            if selisih < -1.0:
                penghutang.append([p.nama, abs(selisih)])
            elif selisih > 1.0:
                penerima.append([p.nama, selisih])

        instruksi = []
        i = 0
        j = 0
        while i < len(penghutang) and j < len(penerima):
            nama_hutang, sisa_hutang = penghutang[i]
            nama_terima, sisa_terima = penerima[j]
            transfer = min(sisa_hutang, sisa_terima)

            instruksi.append(f"{nama_hutang} -> ganti ke {nama_terima}: Rp{transfer:,.0f}")

            penghutang[i][1] -= transfer
            penerima[j][1] -= transfer

            if penghutang[i][1] <= 1.0:
                i += 1
            if penerima[j][1] <= 1.0:
                j += 1

        return instruksi

    def simpan_rekap_txt(self):
        if not self.daftar_peserta and not self.daftar_item:
            messagebox.showwarning("Data Kosong", "Belum ada data untuk disimpan.")
            return

        self.hitung_tagihan_per_peserta()
        grand_total = sum(item.harga_total for item in self.daftar_item)
        instruksi_settle = self.hitung_settle_up()

        try:
            with open("rekap_fairsplit.txt", "w", encoding="utf-8") as f:
                f.write("=== REKAP PATUNGAN GRUP - FAIRSPLIT ===\n\n")
                f.write("--- Daftar Item ---\n")
                for idx, item in enumerate(self.daftar_item, start=1):
                    f.write(f"{idx}. {item.format_baris()}\n")

                f.write(f"\nGrand Total: Rp{grand_total:,.0f}\n\n")
                f.write("--- Rincian per Peserta ---\n")
                for p in self.daftar_peserta:
                    f.write(
                        f"- {p.nama}: Tagihan Rp{p.total_tagihan:,.0f} | "
                        f"Bayar Rp{p.sudah_bayar:,.0f} | {p.status_bayar()}\n"
                    )

                f.write("\n--- Rekomendasi Settle-Up ---\n")
                if instruksi_settle:
                    for baris in instruksi_settle:
                        f.write(f"- {baris}\n")
                else:
                    f.write("- Semua saldo sudah seimbang / pas.\n")

            messagebox.showinfo("Berhasil Disimpan", "Rekap patungan berhasil disimpan ke 'rekap_fairsplit.txt'.")
        except OSError as e:
            messagebox.showerror("Gagal Simpan", f"Terjadi kesalahan saat menyimpan file: {e}")

    def reset_semua_data(self):
        if messagebox.askyesno("Konfirmasi", "Hapus semua peserta, item, dan catatan pembayaran?"):
            self.daftar_peserta.clear()
            self.daftar_item.clear()
            self._refresh_dropdown_peserta()
            self.perbarui_tampilan()

    def perbarui_tampilan(self):
        self.hitung_tagihan_per_peserta()

        self.listbox_item.delete(0, tk.END)
        grand_total = 0.0
        for item in self.daftar_item:
            self.listbox_item.insert(tk.END, item.format_baris())
            grand_total += item.harga_total

        if self.daftar_peserta:
            self.label_anggota.config(text="Anggota: " + ", ".join(p.nama for p in self.daftar_peserta))
        else:
            self.label_anggota.config(text="Anggota: (Belum ada anggota)")

        self.label_grand_total.config(text=f"Grand Total: Rp{grand_total:,.0f}")

        self.listbox_rekap.delete(0, tk.END)
        for p in self.daftar_peserta:
            baris = (
                f"{p.nama}: Tagihan Rp{p.total_tagihan:,.0f} | "
                f"Bayar Rp{p.sudah_bayar:,.0f} | {p.status_bayar()}"
            )
            self.listbox_rekap.insert(tk.END, baris)

        self.listbox_settle.delete(0, tk.END)
        instruksi = self.hitung_settle_up()
        if not self.daftar_peserta:
            self.listbox_settle.insert(tk.END, "Tambahkan anggota dan item untuk melihat perhitungan settle-up.")
        elif not instruksi:
            self.listbox_settle.insert(tk.END, "Semua pembayaran sudah pas / tidak ada selisih.")
        else:
            for item_s in instruksi:
                self.listbox_settle.insert(tk.END, item_s)


if __name__ == "__main__":
    root = tk.Tk()
    app = FairSplitApp(root)
    root.mainloop()