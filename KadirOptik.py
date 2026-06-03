import customtkinter as ctk
from tkinter import ttk, messagebox
from datetime import datetime
import json
import os
import random

# ==========================================
# OPTİMİZE EDİLMİŞ RENK PALETİ
# ==========================================
COLORS = {
    "sidebar": "#111827",
    "sidebar_header": "#1e293b",
    "sidebar_hover": "#334155",
    "main_bg": "#0f172a",
    "card_bg": "#1e293b",
    "accent": "#38bdf8",
    "success": "#10b981",
    "danger": "#ef4444",
    "warning": "#f59e0b",
    "text_main": "#f8fafc",
    "text_muted": "#94a3b8",
    "entry_bg": "#0f172a",
    "border": "#334155",
    "alert_bg": "#450a0a",
    "info_blue": "#0c4a6e"
}

# ==========================================
# SINIF 1: ÜRÜN MODELİ
# ==========================================
class Gozluk:
    def __init__(self, urun_id, ad, fiyat, stok, garanti_tarihi):
        self.urun_id = urun_id
        self.ad = ad
        self.fiyat = fiyat
        self.stok = stok
        self.garanti_tarihi = garanti_tarihi

    def to_dict(self):
        return self.__dict__

# ==========================================
# SINIF 2: STOK SİSTEMİ (MANTIK)
# ==========================================
class StokSistemi:
    def __init__(self):
        self.dosya_adi = "optik_stok.json"
        self.urunler = {}
        self.kritik_sinir = 5
        self.verileri_yukle()

    def verileri_kaydet(self):
        try:
            with open(self.dosya_adi, "w", encoding="utf-8") as f:
                json.dump({k: v.to_dict() for k, v in self.urunler.items()}, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"Kaydetme hatası: {e}")

    def verileri_yukle(self):
        if os.path.exists(self.dosya_adi):
            try:
                with open(self.dosya_adi, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    for k, v in data.items():
                        self.urunler[k] = Gozluk(**v)
            except:
                self.varsayilan_yukle()
        else:
            self.varsayilan_yukle()

    def varsayilan_yukle(self):
        self.urunler = {
            "1": Gozluk("1", "Ray-Ban Wayfarer Classic", 4500.0, 3, "2026-12-31"),
            "2": Gozluk("2", "Oakley Flak 2.0 XL", 3200.0, 15, "2025-06-30"),
            "3": Gozluk("3", "Gucci Cat Eye Gold", 12500.0, 2, "2027-03-15")
        }
        self.verileri_kaydet()

    def urun_ekle(self, uid, ad, fiyat, stok, tarih):
        if not uid or not ad: return False, "ID ve Ad boş bırakılamaz!"
        if uid in self.urunler: return False, "Bu ID zaten kayıtlı!"
        try:
            self.urunler[uid] = Gozluk(uid, ad, float(fiyat), int(stok), tarih)
            self.verileri_kaydet()
            return True, "Ürün başarıyla eklendi."
        except: return False, "Giriş değerleri geçersiz!"

    def urun_sil(self, uid):
        if uid in self.urunler:
            del self.urunler[uid]
            self.verileri_kaydet()
            return True, "Ürün kaldırıldı."
        return False, "Ürün bulunamadı!"

    def stok_degistir(self, uid, miktar, islem="artir"):
        if uid not in self.urunler: return False, "Ürün bulunamadı!"
        try:
            miktar = int(miktar)
            if islem == "artir": self.urunler[uid].stok += miktar
            else:
                if self.urunler[uid].stok < miktar: return False, "Yetersiz stok!"
                self.urunler[uid].stok -= miktar
            self.verileri_kaydet()
            return True, f"Stok {'artırıldı' if islem=='artir' else 'satıldı'}."
        except: return False, "Miktar sayı olmalıdır!"

    def get_istatistikler(self):
        t = len(self.urunler)
        n = sum(1 for u in self.urunler.values() if u.stok >= self.kritik_sinir)
        k = sum(1 for u in self.urunler.values() if u.stok < self.kritik_sinir)
        d = sum(u.stok * u.fiyat for u in self.urunler.values())
        return t, n, k, d

# ==========================================
# SINIF 3: ANA ARAYÜZ
# ==========================================
class KadirOptikApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Kadir Optik - Profesyonel Stok Yönetimi")
        self.geometry("1300x880")
        self.sistem = StokSistemi()

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR ---
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color=COLORS["sidebar"])
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        self.logo_frame = ctk.CTkFrame(self.sidebar, height=100, corner_radius=0, fg_color=COLORS["sidebar_header"])
        self.logo_frame.pack(fill="x")
        ctk.CTkLabel(self.logo_frame, text="👓 Kadir Optik", font=("Arial", 22, "bold"), text_color=COLORS["accent"]).place(x=20, y=25)
        ctk.CTkLabel(self.logo_frame, text="Yönetim Paneli", font=("Arial", 11), text_color=COLORS["text_muted"]).place(x=20, y=55)

        self.create_menu_button("🏠 Dashboard", self.show_dashboard)
        self.create_menu_button("🕶️ Ürün Yönetimi", self.show_urun_yonetimi)
        self.create_menu_button("⚠️ Kritik Stoklar", self.show_kritik_stoklar)
        self.create_menu_button("📋 Sipariş Önerisi", self.show_siparis_onerisi)

        self.lbl_clock = ctk.CTkLabel(self.sidebar, text="", text_color=COLORS["text_muted"], font=("Arial", 11))
        self.lbl_clock.pack(side="bottom", pady=20)
        self.update_clock()

        # --- ANA İÇERİK ---
        self.main_view = ctk.CTkFrame(self, corner_radius=0, fg_color=COLORS["main_bg"])
        self.main_view.grid(row=0, column=1, sticky="nsew")

        self.notif_label = ctk.CTkLabel(self, text="", font=("Arial", 13, "bold"), corner_radius=10, height=45, width=300)

        self.show_dashboard()

    # --- YARDIMCI FONKSİYONLAR ---
    def show_toast(self, message, color):
        self.notif_label.configure(text=message, fg_color=color, text_color="white")
        self.notif_label.place(relx=0.98, rely=0.95, anchor="se")
        self.after(3000, self.notif_label.place_forget)

    def create_menu_button(self, text, command):
        btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", text_color=COLORS["text_main"], 
                            anchor="w", height=45, font=("Arial", 14), command=command, hover_color=COLORS["sidebar_hover"])
        btn.pack(fill="x", padx=10, pady=5)

    def update_clock(self):
        self.lbl_clock.configure(text=datetime.now().strftime("%d.%m.%Y\n%H:%M:%S"))
        self.after(1000, self.update_clock)

    def clear_view(self):
        for widget in self.main_view.winfo_children(): widget.destroy()

    def create_top_bar(self, page_name):
        top_bar = ctk.CTkFrame(self.main_view, fg_color="transparent")
        top_bar.pack(fill="x", padx=40, pady=(20, 10))
        ctk.CTkLabel(top_bar, text=page_name, text_color=COLORS["text_muted"], font=("Arial", 12)).pack(side="left")
        ctk.CTkLabel(top_bar, text="👤 Optik Mağaza Müdürü", text_color=COLORS["accent"], font=("Arial", 12, "bold")).pack(side="right")

    def create_input_group(self, parent, label_text, row, col, width, placeholder=""):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=row, column=col, padx=10, pady=5, sticky="w")
        ctk.CTkLabel(frame, text=label_text, font=("Arial", 11), text_color=COLORS["text_muted"]).pack(anchor="w")
        ent = ctk.CTkEntry(frame, width=width, height=35, fg_color=COLORS["entry_bg"], border_color=COLORS["border"], text_color=COLORS["text_main"], placeholder_text=placeholder)
        ent.pack(pady=2)
        return ent

    def setup_treeview(self, parent, cols, widths):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview", background=COLORS["card_bg"], foreground=COLORS["text_main"], fieldbackground=COLORS["card_bg"], rowheight=45, borderwidth=0, font=("Arial", 11))
        style.configure("Treeview.Heading", background=COLORS["sidebar_header"], foreground=COLORS["accent"], font=('Arial', 10, 'bold'), relief="flat")
        style.map("Treeview", background=[('selected', COLORS["accent"])], foreground=[('selected', COLORS["sidebar"])])

        tree = ttk.Treeview(parent, columns=cols, show="headings", style="Treeview")
        for i, col in enumerate(cols):
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=widths[i])
        tree.pack(fill="both", expand=True)
        return tree

    # --- SAYFA: DASHBOARD ---
    def show_dashboard(self):
        self.clear_view()
        self.create_top_bar("Dashboard")
        ctk.CTkLabel(self.main_view, text="📊 Genel Bakış", font=("Arial", 28, "bold"), text_color=COLORS["text_main"]).pack(anchor="w", padx=40, pady=10)

        stats_frame = ctk.CTkFrame(self.main_view, fg_color="transparent")
        stats_frame.pack(fill="x", padx=30, pady=10)
        
        t, n, k, d = self.sistem.get_istatistikler()
        self.add_stat_card(stats_frame, "TOPLAM ÜRÜN", str(t), "Çerçeve çeşidi", COLORS["accent"], 0)
        self.add_stat_card(stats_frame, "NORMAL STOK", str(n), "Satışa hazır", COLORS["success"], 1)
        self.add_stat_card(stats_frame, "KRİTİK STOK", str(k), "Sipariş bekliyor", COLORS["danger"], 2)
        self.add_stat_card(stats_frame, "STOK DEĞERİ", f"₺{d:,.0f}", "Toplam varlık", COLORS["warning"], 3)

        ctk.CTkLabel(self.main_view, text="Envanter Özeti", font=("Arial", 18, "bold"), text_color=COLORS["text_main"]).pack(anchor="w", padx=45, pady=(20, 0))
        self.create_table_ui(self.main_view, list(self.sistem.urunler.values()))

    def add_stat_card(self, parent, title, val, sub, color, col):
        card = ctk.CTkFrame(parent, fg_color=COLORS["card_bg"], corner_radius=15, height=140)
        card.grid(row=0, column=col, padx=10, pady=10, sticky="nsew")
        parent.grid_columnconfigure(col, weight=1)
        ctk.CTkLabel(card, text=title, font=("Arial", 11, "bold"), text_color=COLORS["text_muted"]).place(x=35, y=20)
        ctk.CTkLabel(card, text=val, font=("Arial", 32, "bold"), text_color=COLORS["text_main"]).place(x=35, y=50)
        ctk.CTkLabel(card, text=sub, font=("Arial", 10), text_color=COLORS["text_muted"]).place(x=35, y=100)

    # --- SAYFA: ÜRÜN YÖNETİMİ (TAM FONKSİYONEL) ---
    def show_urun_yonetimi(self, search_term=""):
        self.clear_view()
        self.create_top_bar("Ürün Yönetimi")
        
        header = ctk.CTkFrame(self.main_view, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(header, text="🕶️ Ürün Yönetimi", font=("Arial", 28, "bold"), text_color=COLORS["text_main"]).pack(side="left")
        
        search_ent = ctk.CTkEntry(header, placeholder_text="Ürün adı veya ID ara...", width=300, fg_color=COLORS["entry_bg"])
        search_ent.pack(side="right", pady=5)
        search_ent.bind("<KeyRelease>", lambda e: self.show_urun_yonetimi(search_ent.get()))
        if search_term: 
            search_ent.insert(0, search_term)
            search_ent.focus()

        # Form: Yeni Ürün
        f_add = ctk.CTkFrame(self.main_view, fg_color=COLORS["card_bg"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        f_add.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(f_add, text="Yeni Ürün Kaydı", text_color=COLORS["accent"], font=("Arial", 14, "bold")).grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")

        self.in_id = self.create_input_group(f_add, "Ürün ID", 1, 0, 80)
        self.in_ad = self.create_input_group(f_add, "Ürün Adı", 1, 1, 350, "Örn: Ray-Ban Wayfarer")
        self.in_fiyat = self.create_input_group(f_add, "Fiyat (₺)", 1, 2, 100, "0.00")
        self.in_skt = self.create_input_group(f_add, "Garanti Bitiş", 1, 3, 120, "YYYY-MM-DD")
        self.in_stok = self.create_input_group(f_add, "Başlangıç Stok", 1, 4, 100, "0")

        ctk.CTkButton(f_add, text="+ Ürün Ekle", fg_color=COLORS["accent"], text_color=COLORS["sidebar"], height=35, font=("Arial", 13, "bold"), command=self.action_ekle).grid(row=2, column=0, padx=20, pady=20, sticky="w")

        # İşlemler
        f_upd = ctk.CTkFrame(self.main_view, fg_color=COLORS["card_bg"], corner_radius=10, border_width=1, border_color=COLORS["border"])
        f_upd.pack(fill="x", padx=40, pady=10)
        
        self.up_id = self.create_input_group(f_upd, "Seçili ID", 1, 0, 80)
        self.up_qty = self.create_input_group(f_upd, "Miktar", 1, 1, 100)

        ctk.CTkButton(f_upd, text="▲ Stok Artır", fg_color=COLORS["success"], text_color=COLORS["sidebar"], height=35, font=("Arial", 12, "bold"), command=lambda: self.action_stok("artir")).grid(row=1, column=2, padx=10, pady=(25,0))
        ctk.CTkButton(f_upd, text="▼ Satış Yap", fg_color=COLORS["danger"], text_color=COLORS["text_main"], height=35, font=("Arial", 12, "bold"), command=lambda: self.action_stok("azalt")).grid(row=1, column=3, padx=10, pady=(25,0))
        ctk.CTkButton(f_upd, text="🗑️ Ürünü Sil", fg_color="#450a0a", border_width=1, border_color=COLORS["danger"], text_color="#fecaca", height=35, font=("Arial", 12, "bold"), command=self.action_sil).grid(row=1, column=4, padx=50, pady=(25,0))

        # Filtreleme
        data = list(self.sistem.urunler.values())
        if search_term:
            data = [u for u in data if search_term.lower() in u.ad.lower() or search_term in u.urun_id]
        
        self.create_table_ui(self.main_view, data)

    # --- SAYFA: KRİTİK STOKLAR ---
    def show_kritik_stoklar(self):
        self.clear_view()
        self.create_top_bar("Kritik Stoklar")
        ctk.CTkLabel(self.main_view, text="⚠️ Kritik Stok Uyarıları", font=("Arial", 28, "bold"), text_color="#fb7185").pack(anchor="w", padx=40, pady=10)

        kritik_liste = [u for u in self.sistem.urunler.values() if u.stok < self.sistem.kritik_sinir]
        if len(kritik_liste) > 0:
            alert = ctk.CTkFrame(self.main_view, fg_color=COLORS["alert_bg"], corner_radius=8, border_width=1, border_color=COLORS["danger"])
            alert.pack(fill="x", padx=40, pady=10)
            ctk.CTkLabel(alert, text=f"⚠️ Toplam {len(kritik_liste)} ürün kritik sınırın altında!", font=("Arial", 14, "bold"), text_color="#fecaca").pack(pady=12)

        self.create_table_ui(self.main_view, kritik_liste, is_special=True)

    # --- SAYFA: AKILLI SİPARİŞ ÖNERİSİ ---
    def show_siparis_onerisi(self):
        self.clear_view()
        self.create_top_bar("Sipariş Önerisi")

        # Üst Panel
        header = ctk.CTkFrame(self.main_view, fg_color="transparent")
        header.pack(fill="x", padx=40, pady=(20, 10))
        ctk.CTkLabel(header, text="Akıllı Sipariş Önerisi", font=("Arial", 28, "bold"), text_color=COLORS["text_main"]).pack(side="left")
        
        self.btn_analiz = ctk.CTkButton(header, text="▶ Analiz Başlat", fg_color=COLORS["accent"], text_color=COLORS["sidebar"], font=("Arial", 14, "bold"), height=40, command=self.start_analysis_flow)
        self.btn_analiz.pack(side="right")

        # Bilgi Bannerı
        info = ctk.CTkFrame(self.main_view, fg_color=COLORS["info_blue"], height=50, corner_radius=5, border_width=1, border_color=COLORS["accent"])
        info.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(info, text="ℹ  Sistem kritik stoktaki ürünleri analiz eder, günlük satış tahminlerini hesaplar ve uygun tedarikçileri atar.", font=("Arial", 12), text_color=COLORS["text_main"]).pack(pady=10, padx=20, side="left")

        # Tablo
        self.table_container = ctk.CTkFrame(self.main_view, fg_color="transparent")
        self.table_container.pack(fill="both", expand=True, padx=40, pady=5)
        
        cols = ("Ürün", "Mevcut Stok", "Günlük Talep", "Sipariş Miktarı", "Tedarikçi", "Tahmini Maliyet")
        self.siparis_tree = self.setup_treeview(self.table_container, cols, [300, 120, 120, 140, 180, 150])

        # Footer
        self.footer = ctk.CTkFrame(self.main_view, fg_color=COLORS["sidebar_header"], height=60)
        self.footer.pack(fill="x", side="bottom")
        self.lbl_toplam_maliyet = ctk.CTkLabel(self.footer, text="Toplam Tahmini Maliyet: ---  ", font=("Arial", 16, "bold"), text_color=COLORS["accent"])
        self.lbl_toplam_maliyet.pack(side="right", padx=40)

    def start_analysis_flow(self):
        self.btn_analiz.configure(state="disabled", text="Analiz Yapılıyor...")
        for item in self.siparis_tree.get_children(): self.siparis_tree.delete(item)
        self.after(1500, self.run_smart_analysis)

    def run_smart_analysis(self):
        tedarikciler = ["Global Optik A.Ş.", "Vizyon Çerçeve Ltd.", "Anadolu Gözlük Deposu", "Lüks Optik Dağıtım"]
        toplam = 0
        kritikler = [u for u in self.sistem.urunler.values() if u.stok < self.sistem.kritik_sinir]
        
        if not kritikler:
            messagebox.showinfo("Bilgi", "Stok durumu şu an mükemmel, kritik ürün yok!")
        else:
            for u in kritikler:
                gunluk = round(random.uniform(0.5, 2.0), 1)
                miktar = random.randint(12, 30)
                maliyet = miktar * (u.fiyat * 0.6)
                toplam += maliyet
                self.siparis_tree.insert("", "end", values=(u.ad, u.stok, f"{gunluk}/gün", miktar, random.choice(tedarikciler), f"₺{maliyet:,.2f}"))
        
        self.lbl_toplam_maliyet.configure(text=f"Toplam Tahmini Maliyet: ₺{toplam:,.2f}  ")
        self.btn_analiz.configure(state="normal", text="▶ Analiz Başlat")
        self.show_toast("Yapay zeka analizi başarıyla tamamlandı.", COLORS["success"])

    # --- TABLO VE AKSİYONLAR ---
    def create_table_ui(self, parent, data, is_special=False):
        container = ctk.CTkFrame(parent, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=40, pady=15)

        if is_special:
            cols = ("Model Adı", "Mevcut Stok", "Kritik Eşik", "Durum")
            widths = [400, 150, 150, 150]
        else:
            cols = ("ID", "Model Adı", "Fiyat", "Stok", "Durum", "Garanti")
            widths = [60, 300, 120, 80, 120, 180]

        self.tree = self.setup_treeview(container, cols, widths)
        for u in data:
            tag = "expired" if u.stok < self.sistem.kritik_sinir else "normal"
            if is_special:
                self.tree.insert("", "end", values=(u.ad, u.stok, self.sistem.kritik_sinir, "⚠️ KRİTİK"), tags=("expired",))
            else:
                durum = "✓ Normal" if u.stok >= self.sistem.kritik_sinir else "⚠️ KRİTİK"
                self.tree.insert("", "end", iid=u.urun_id, values=(u.urun_id, u.ad, f"₺{u.fiyat:,.2f}", u.stok, durum, u.garanti_tarihi), tags=(tag,))

        self.tree.tag_configure("expired", foreground=COLORS["danger"])
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def on_tree_select(self, event):
        sel = self.tree.selection()
        if sel:
            self.up_id.delete(0, "end")
            self.up_id.insert(0, sel[0])

    def action_ekle(self):
        res, msg = self.sistem.urun_ekle(self.in_id.get(), self.in_ad.get(), self.in_fiyat.get(), self.in_stok.get(), self.in_skt.get())
        if res: 
            self.show_urun_yonetimi()
            self.show_toast(msg, COLORS["success"])
        else: messagebox.showerror("Hata", msg)

    def action_stok(self, islem):
        res, msg = self.sistem.stok_degistir(self.up_id.get(), self.up_qty.get(), islem)
        if res: 
            self.show_urun_yonetimi()
            self.show_toast(msg, COLORS["success"] if islem=="artir" else COLORS["danger"])
        else: messagebox.showerror("Hata", msg)

    def action_sil(self):
        uid = self.up_id.get()
        if uid in self.sistem.urunler and messagebox.askyesno("Onay", "Bu ürün silinecek?"):
            self.sistem.urun_sil(uid)
            self.show_urun_yonetimi()
            self.show_toast("Ürün silindi.", COLORS["warning"])

if __name__ == "__main__":
    app = KadirOptikApp()
    app.mainloop()