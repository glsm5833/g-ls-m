import json
import os
from datetime import datetime
import numpy
import pandas

DOSYA_YOLU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "randevular.json")

HIZMETLER = {
    "1": ("Masaj", 800, 300),
    "2": ("Hamam ve Sauna", 600, 200),
    "3": ("Cilt Bakımı", 1000, 400),
    "4": ("Termal Havuz", 500, 150),
    "5": ("Beslenme Danışmanlığı", 700, 200),
}


class Randevu:
    """Temel randevu bilgilerini tutan üst sınıf."""

    def __init__(self, numara, musteri_adi, tarih, saat, durum="Aktif"):
        self.numara = numara
        self.musteri_adi = musteri_adi
        self.tarih = tarih
        self.saat = saat
        self.durum = durum

    def __str__(self):
        return f"[{self.numara}] {self.musteri_adi} | {self.tarih} {self.saat} | {self.durum}"


class HizmetRandevusu(Randevu):
    """Hizmet, ücret ve maliyet bilgilerini ekleyen alt sınıf (kalıtım)."""

    def __init__(self, numara, musteri_adi, tarih, saat, hizmet, ucret, maliyet, durum="Aktif"):
        super().__init__(numara, musteri_adi, tarih, saat, durum)
        self.hizmet = hizmet
        self.ucret = ucret
        self.maliyet = maliyet

    def kar_hesapla(self):
        return self.ucret - self.maliyet

    def sozluge_cevir(self):
        return {
            "numara": self.numara,
            "musteri_adi": self.musteri_adi,
            "tarih": self.tarih,
            "saat": self.saat,
            "hizmet": self.hizmet,
            "ucret": self.ucret,
            "maliyet": self.maliyet,
            "durum": self.durum,
        }

    def __str__(self):
        return f"{super().__str__()} | {self.hizmet} ({self.ucret} TL)"


def verileri_yukle():
    if not os.path.exists(DOSYA_YOLU):
        return []
    try:
        with open(DOSYA_YOLU, "r", encoding="utf-8") as dosya:
            ham_veriler = json.load(dosya)
        return [HizmetRandevusu(**kayit) for kayit in ham_veriler]
    except (OSError, json.JSONDecodeError, TypeError, KeyError):
        print("Uyarı: Kayıt dosyası okunamadı, boş liste ile devam ediliyor.")
        return []


def verileri_kaydet(randevular):
    try:
        with open(DOSYA_YOLU, "w", encoding="utf-8") as dosya:
            json.dump([r.sozluge_cevir() for r in randevular], dosya, ensure_ascii=False, indent=2)
    except OSError as hata:
        print(f"Kayıt hatası: {hata}")


def tarih_saat_al():
    tarih = input("Tarih (GG.AA.YYYY): ").strip()
    saat = input("Saat (SS:DD): ").strip()
    try:
        zaman = datetime.strptime(f"{tarih} {saat}", "%d.%m.%Y %H:%M")
        return zaman.strftime("%d.%m.%Y"), zaman.strftime("%H:%M"), zaman
    except ValueError:
        print("Hata: Geçersiz tarih veya saat biçimi! Örnek: 15.12.2026 ve 14:00")
        return None, None, None


def cakisma_var_mi(randevular, yeni_zaman):
    for r in randevular:
        if r.durum == "Aktif":
            try:
                mevcut_zaman = datetime.strptime(f"{r.tarih} {r.saat}", "%d.%m.%Y %H:%M")
            except ValueError:
                continue
            if abs((yeni_zaman - mevcut_zaman).total_seconds()) < 3600:
                return True
    return False


def randevu_ekle(randevular):
    musteri_adi = input("Müşteri adı: ").strip()
    if not musteri_adi:
        print("Hata: Müşteri adı boş bırakılamaz.")
        return

    tarih, saat, zaman = tarih_saat_al()
    if zaman is None:
        return

    if cakisma_var_mi(randevular, zaman):
        print("Uyarı: Bu tarih ve saat aralığında (1 saat) başka bir aktif randevu var!")
        return

    print("\nHizmetler:")
    for anahtar, (ad, ucret, _) in HIZMETLER.items():
        print(f"  {anahtar}. {ad} - {ucret} TL")

    secim = input("Hizmet numarası: ").strip()
    if secim not in HIZMETLER:
        print("Hata: Geçersiz hizmet seçimi.")
        return

    hizmet_adi, ucret, maliyet = HIZMETLER[secim]
    yeni_numara = max((r.numara for r in randevular), default=0) + 1
    yeni_randevu = HizmetRandevusu(yeni_numara, musteri_adi, tarih, saat, hizmet_adi, ucret, maliyet)

    randevular.append(yeni_randevu)
    verileri_kaydet(randevular)
    print(f"Randevu eklendi: {yeni_randevu}")


def randevulari_listele(randevular):
    if not randevular:
        print("Kayıtlı randevu bulunmuyor.")
        return
    print("\n--- Tüm Randevular ---")
    for r in randevular:
        print(r)


def kucuk_harf(metin):
    return metin.replace("İ", "i").replace("I", "ı").lower()


def randevu_ara(randevular):
    aranan = kucuk_harf(input("Aranacak müşteri adı: ").strip())
    if not aranan:
        print("Hata: Arama metni boş bırakılamaz.")
        return

    bulunanlar = [r for r in randevular if aranan in kucuk_harf(r.musteri_adi)]
    if not bulunanlar:
        print("Eşleşen randevu bulunamadı.")
        return

    print("\n--- Arama Sonuçları ---")
    for r in bulunanlar:
        print(r)


def randevu_bul(randevular, mesaj):
    try:
        numara = int(input(mesaj).strip())
    except ValueError:
        print("Hata: Lütfen geçerli bir sayı girin.")
        return None

    for r in randevular:
        if r.numara == numara:
            return r
    print("Hata: Bu numaraya sahip randevu bulunamadı.")
    return None


def randevu_iptal_et(randevular):
    r = randevu_bul(randevular, "İptal edilecek randevu numarası: ")
    if r is None:
        return
    if r.durum != "Aktif":
        print(f"Uyarı: Bu randevu zaten '{r.durum}' durumunda.")
        return
    r.durum = "İptal"
    verileri_kaydet(randevular)
    print(f"[{r.numara}] numaralı randevu iptal edildi.")


def randevu_tamamla(randevular):
    r = randevu_bul(randevular, "Tamamlanacak randevu numarası: ")
    if r is None:
        return
    if r.durum != "Aktif":
        print(f"Uyarı: Sadece aktif randevular tamamlanabilir (Mevcut durum: {r.durum}).")
        return
    r.durum = "Tamamlandı"
    verileri_kaydet(randevular)
    print(f"[{r.numara}] numaralı randevu tamamlandı olarak işaretlendi.")


def gelir_kar_hesapla(randevular):
    tamamlananlar = [r for r in randevular if r.durum == "Tamamlandı"]
    if not tamamlananlar:
        print("Henüz tamamlanmış randevu yok.")
        return

    ucretler = [r.ucret for r in tamamlananlar]
    toplam_gelir = sum(ucretler)
    toplam_kar = sum(r.kar_hesapla() for r in tamamlananlar)
    kar_yuzdesi = (toplam_kar / toplam_gelir) * 100
    ortalama_ucret = numpy.mean(ucretler)

    print("\n--- Gelir ve Kâr Özeti ---")
    print(f"Tamamlanan Randevu Sayısı : {len(tamamlananlar)}")
    print(f"Toplam Gelir              : {toplam_gelir:.2f} TL")
    print(f"Toplam Kâr                : {toplam_kar:.2f} TL")
    print(f"Kâr Yüzdesi               : %{kar_yuzdesi:.2f}")
    print(f"Ortalama Hizmet Ücreti    : {ortalama_ucret:.2f} TL")

    tablo = pandas.DataFrame([
        {"Hizmet": r.hizmet, "Gelir": r.ucret, "Kâr": r.kar_hesapla()}
        for r in tamamlananlar
    ])
    ozet = tablo.groupby("Hizmet").agg(
        Tamamlanan=("Gelir", "count"),
        Gelir=("Gelir", "sum"),
        Kar=("Kâr", "sum"),
    ).rename(columns={"Gelir": "Gelir (TL)", "Kar": "Kâr (TL)"})

    print("\n--- Hizmet Türüne Göre Dağılım ---")
    print(ozet.to_string())


def programi_calistir():
    randevular = verileri_yukle()
    islemler = {
        "1": randevu_ekle,
        "2": randevulari_listele,
        "3": randevu_ara,
        "4": randevu_iptal_et,
        "5": randevu_tamamla,
        "6": gelir_kar_hesapla,
    }

    while True:
        print("\n=== SAĞLIKLI YAŞAM RANDEVU TAKİP SİSTEMİ ===")
        print("1. Randevu Ekle")
        print("2. Randevuları Listele")
        print("3. Randevu Ara")
        print("4. Randevu İptal Et")
        print("5. Randevu Tamamla")
        print("6. Gelir / Kâr Hesapla")
        print("0. Çıkış")

        secim = input("Seçiminiz: ").strip()
        if secim == "0":
            print("Programdan çıkılıyor...")
            break
        elif secim in islemler:
            islemler[secim](randevular)
        else:
            print("Hata: Geçersiz seçim! Lütfen 0-6 arasında bir değer girin.")


if __name__ == "__main__":
    programi_calistir()
