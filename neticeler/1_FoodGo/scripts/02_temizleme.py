# 02_temizleme.py — FoodGo datasını təmizləyir və neticeler/1_FoodGo/temiz_data/*.csv yazır
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/1_FoodGo/scripts/02_temizleme.py
# Addımlar Power Query fayllarındakı (power_query/*.m) addımlarla EYNİ sırada gedir.
# Xam fayllara heç nə yazılmır — yalnız oxunur.
import glob
import os

import pandas as pd

pd.set_option("display.width", 200)

XAM = "1_FoodGo_Yemek_Catdirilmasi/"
CIXIS = "neticeler/1_FoodGo/temiz_data/"


# Hər addımdan sonra qısa yoxlama: sətir sayı neçə idi → neçə oldu
def yoxla(addim, evvel, df):
    print(f"  {addim}: {evvel} → {len(df)} sətir")


# Qarışıq (rəqəm + mətn) dəyəri mətnə çevir, boşu (NaN) boş saxla. Məs. 5 → '5', 1.5 → '1.5'
def metne_cevir(deyer):
    if pd.isna(deyer):
        return None
    return str(deyer)


# --------------------------------------------------------------------------------------------------
# XƏRİTƏ CƏDVƏLLƏRİ (mapping) — Power Query-də ayrıca köməkçi sorğulardır (power_query/*_xeritesi.m)
# "səhv yazılış → düzgün yazılış". Siyahıda olmayan yazılış çıxsa, skript dayanır (assert).
# --------------------------------------------------------------------------------------------------
RAYON_XERITESI = {
    "Binəqədi": "Binəqədi", "BİNƏQƏDİ": "Binəqədi", "Bineqedi": "Binəqədi",
    "Nərimanov": "Nərimanov", "NƏRİMANOV": "Nərimanov", "Nerimanov": "Nərimanov",
    "Nəsimi": "Nəsimi", "NƏSİMİ": "Nəsimi", "Nesimi": "Nəsimi",
    "Nizami": "Nizami", "NİZAMİ": "Nizami",
    "Qaradağ": "Qaradağ", "QARADAĞ": "Qaradağ", "Qaradag": "Qaradağ",
    "Sabunçu": "Sabunçu", "SABUNÇU": "Sabunçu", "Sabuncu": "Sabunçu",
    "Suraxanı": "Suraxanı", "SURAXANI": "Suraxanı", "Suraxani": "Suraxanı",
    "Səbail": "Səbail", "SƏBAİL": "Səbail", "Sebail": "Səbail",
    "Xətai": "Xətai", "XƏTAİ": "Xətai", "Xetai": "Xətai", "xətai": "Xətai",
    "Xəzər": "Xəzər", "XƏZƏR": "Xəzər", "Xezer": "Xəzər",
    "Yasamal": "Yasamal", "YASAMAL": "Yasamal",
}
ODENIS_XERITESI = {
    "Kart": "Kart", "kart": "Kart", "KART": "Kart", "Bank kartı": "Kart",
    "Nağd": "Nağd", "nağd": "Nağd", "NAĞD": "Nağd", "Nagd": "Nağd",
    "Onlayn": "Onlayn", "onlayn": "Onlayn", "Online": "Onlayn", "Apple Pay": "Onlayn",
}
LEGV_XERITESI = {
    "Bəli": "Bəli", "BƏLİ": "Bəli", "bəli": "Bəli", "Yes": "Bəli", "1": "Bəli",
    "Xeyr": "Xeyr", "xeyr": "Xeyr", "No": "Xeyr", "0": "Xeyr",
}
METBEX_XERITESI = {
    "Azərbaycan": "Azərbaycan", "Gürcü": "Gürcü", "Hind": "Hind", "İtalyan": "İtalyan",
    "Kofe": "Kofe", "Pizza": "Pizza", "Türk": "Türk",
    "Fast-food": "Fast-food", "FastFood": "Fast-food", "Fast food": "Fast-food",
    "Suşi": "Suşi", "Sushi": "Suşi", "suşi": "Suşi",
    "Şirniyyat": "Şirniyyat", "Sirniyyat": "Şirniyyat", "Desert": "Şirniyyat",
}
NEQLIYYAT_XERITESI = {
    "Motosiklet": "Motosiklet", "moto": "Motosiklet",
    "Avtomobil": "Avtomobil", "avto": "Avtomobil", "Maşın": "Avtomobil",
    "Velosiped": "Velosiped", "Velo": "Velosiped", "velosiped": "Velosiped",
    "Piyada": "Piyada", "piyada": "Piyada",
    "Moped": "Moped",
}


# ==================================================================================================
# 1. SİFARİŞLƏR (fakt cədvəli = hər sifarişin bir sətir olduğu əsas cədvəl)
# ==================================================================================================
print("=" * 80)
print("SİFARİŞLƏR")
print("=" * 80)

# Addım 1: 12 aylıq faylı aç, başlıq sətrinə qədər olanları at, İyul sütun adlarını düzəlt, birləşdir
hisseler = []
for yol in sorted(glob.glob(XAM + "Sifarisler_aylar_uzre/*.xlsx")):
    # keep_default_na=False: 'N/A' və 'null' mətnləri mətn kimi qalsın (Power Query də belə görür).
    # Yalnız həqiqətən boş xana NaN olur.
    xam = pd.read_excel(yol, sheet_name="Hesabat", header=None, dtype=object, keep_default_na=False, na_values=[""])
    # Başlıq sətri = 1-ci sütunda 'Sifariş ID' yazılan sətir (Excel-də 4-cü sətir)
    basliq_setri = xam.index[xam[0] == "Sifariş ID"][0]
    data = xam.iloc[basliq_setri + 1:].copy()
    data.columns = list(xam.iloc[basliq_setri])
    # İyulda 2 sütun adı fərqlidir — birləşdirmədən ƏVVƏL düzəldirik
    data = data.rename(columns={"Mebleg": "Məbləğ", "Catdirilma muddeti": "Çatdırılma müddəti"})
    hisseler.append(data)
sif = pd.concat(hisseler, ignore_index=True)
assert len(sif.columns) == 13, "Sütun sayı 13 olmalıdır (İyul adları düzəlməyib?)"
xam_setir_sayi = len(sif)
print(f"  Addım 1 (12 fayl birləşdi): {xam_setir_sayi} sətir, {len(sif.columns)} sütun")

# Addım 2: Yalnız 'FG-' ilə başlayan sifariş sətirlərini saxla (CƏMİ və boş sətirlər gedir)
evvel = len(sif)
sif = sif[sif["Sifariş ID"].notna() & sif["Sifariş ID"].astype(str).str.startswith("FG-")]
yoxla("Addım 2 (CƏMİ/boş sətirlər silindi)", evvel, sif)

# Addım 3: Analiz üçün lazım olmayan 'Qeyd' sütununu sil
sif = sif.drop(columns=["Qeyd"])
print(f"  Addım 3 (Qeyd silindi): sütun sayı {len(sif.columns)}")

# Addım 4: Təmizlənəcək sütunları mətn tipinə çevir (bəzisində rəqəm + mətn qarışıqdır: 5 və '5 ulduz')
for sutun in ["Sifariş ID", "Tarix və Saat", "Müştəri ID", "Restoran ID", "Kuryer ID", "Məbləğ",
              "Çatdırılma haqqı", "Çatdırılma müddəti", "Reytinq", "Ləğv edilib?"]:
    sif[sutun] = sif[sutun].map(metne_cevir)
print("  Addım 4 (qarışıq sütunlar mətnə çevrildi)")

# Addım 5: Tarixdə Azərbaycanca ay qısaltmasını rəqəmlə əvəz et: '9 Dek 2025 18:58' → '9.12.2025 18:58'
tarix_metn = sif["Tarix və Saat"].str.strip()
tarix_metn = tarix_metn.str.replace(" Sen ", ".09.", regex=False)
tarix_metn = tarix_metn.str.replace(" Okt ", ".10.", regex=False)
tarix_metn = tarix_metn.str.replace(" Noy ", ".11.", regex=False)
tarix_metn = tarix_metn.str.replace(" Dek ", ".12.", regex=False)
sif["Tarix və Saat"] = tarix_metn
print(f"  Addım 5 (ay adları rəqəm oldu): nümunə {tarix_metn.iloc[-1]!r}")

# Addım 6: Mətni tarix-saata çevir. '-' varsa '2025-06-13 20:32:00' formatıdır, yoxsa '01.01.2025 17:20'
tire_var = sif["Tarix və Saat"].str.contains("-", regex=False)
format_1 = pd.to_datetime(sif["Tarix və Saat"], format="%Y-%m-%d %H:%M:%S", errors="coerce")
format_2 = pd.to_datetime(sif["Tarix və Saat"], format="%d.%m.%Y %H:%M", errors="coerce")
sif["Tarix və Saat"] = format_1.where(tire_var, format_2)
assert sif["Tarix və Saat"].notna().all(), "Oxunmayan tarix var"
print(f"  Addım 6 (tarix-saat): oxunmayan 0, aralıq {sif['Tarix və Saat'].min()} — {sif['Tarix və Saat'].max()}")

# Addım 7: Ayrıca 'Tarix' (yalnız gün) və 'Saat' (0–23) sütunları əlavə et — Tarix cədvəli və saat analizi üçün
sif["Tarix"] = sif["Tarix və Saat"].dt.normalize()
sif["Saat"] = sif["Tarix və Saat"].dt.hour
print("  Addım 7 (Tarix və Saat sütunları əlavə olundu)")

# Addım 8: Restoran kodunu standart formaya sal: rəqəmləri saxla, 'R-' + 3 rəqəm. ' r-48 ' → 'R-048'
evvel_unikal = sif["Restoran ID"].nunique()
sif["Restoran ID"] = "R-" + sif["Restoran ID"].str.replace(r"\D", "", regex=True).str.zfill(3)
assert sif["Restoran ID"].str.fullmatch(r"R-\d{3}").all()
print(f"  Addım 8 (Restoran ID): unikal kod {evvel_unikal} → {sif['Restoran ID'].nunique()}")

# Addım 9: Kuryer kodunu eyni qayda ilə standartlaşdır: 'K-' + 3 rəqəm. 'k-66' → 'K-066'
evvel_unikal = sif["Kuryer ID"].nunique()
sif["Kuryer ID"] = "K-" + sif["Kuryer ID"].str.replace(r"\D", "", regex=True).str.zfill(3)
assert sif["Kuryer ID"].str.fullmatch(r"K-\d{3}").all()
print(f"  Addım 9 (Kuryer ID): unikal kod {evvel_unikal} → {sif['Kuryer ID'].nunique()}")

# Addım 10: Rayondan 'Bakı -' hissəsini və sondakı ' r.' sözünü sil: 'Bakı - Nəsimi r.' → 'Nəsimi'
evvel_unikal = sif["Şəhər/Rayon"].nunique()
rayon = sif["Şəhər/Rayon"].str.split("-", n=1).str[1]
sif["Şəhər/Rayon"] = rayon.str.replace(" r.", "", regex=False).str.strip()
print(f"  Addım 10 (Bakı -/r. silindi): yazılış {evvel_unikal} → {sif['Şəhər/Rayon'].nunique()}")

# Addım 11: Rayon yazılışlarını xəritə ilə düzgün ada çevir: 'NƏSİMİ' / 'Nesimi' → 'Nəsimi'
sif["Şəhər/Rayon"] = sif["Şəhər/Rayon"].map(RAYON_XERITESI)
assert sif["Şəhər/Rayon"].notna().all(), "Xəritədə olmayan rayon yazılışı var"
print(f"  Addım 11 (rayon xəritəsi): {sif['Şəhər/Rayon'].nunique()} rayon")

# Addım 12: Ödəniş üsulunu xəritə ilə 3 dəyərə sal: 'KART'/'Bank kartı' → 'Kart', 'Apple Pay' → 'Onlayn'
evvel_unikal = sif["Ödəniş üsulu"].nunique()
sif["Ödəniş üsulu"] = sif["Ödəniş üsulu"].map(ODENIS_XERITESI)
assert sif["Ödəniş üsulu"].notna().all(), "Xəritədə olmayan ödəniş yazılışı var"
print(f"  Addım 12 (ödəniş): {evvel_unikal} yazılış → {sif['Ödəniş üsulu'].value_counts().to_dict()}")

# Addım 13: Məbləğdən 'AZN', '₼' və boşluqları sil, vergülü nöqtə et: '6,93 AZN' → '6.93'
mebleg = sif["Məbləğ"]
mebleg = mebleg.str.replace("AZN", "", regex=False).str.replace("₼", "", regex=False)
mebleg = mebleg.str.replace(" ", "", regex=False).str.replace(",", ".", regex=False)
sif["Məbləğ"] = mebleg
print(f"  Addım 13 (məbləğ mətni təmizləndi): nümunə {mebleg.iloc[0]!r}")

# Addım 14: Məbləği onluq rəqəmə çevir
sif["Məbləğ"] = pd.to_numeric(sif["Məbləğ"], errors="raise")
print(f"  Addım 14 (məbləğ rəqəm oldu): cəmi {sif['Məbləğ'].sum():,.2f} AZN (hələ şübhəlilər daxil)")

# Addım 15: Şübhəli məbləğ bayrağı: 9999, mənfi və ya sıfır → 'Bəli'
sif["Məbləğ şübhəli"] = "Xeyr"
sif.loc[(sif["Məbləğ"] == 9999) | (sif["Məbləğ"] <= 0), "Məbləğ şübhəli"] = "Bəli"
print(f"  Addım 15 (şübhəli bayraq): 9999 = {(sif['Məbləğ'] == 9999).sum()}, mənfi = {(sif['Məbləğ'] < 0).sum()}, "
      f"sıfır = {(sif['Məbləğ'] == 0).sum()} (təkrarlar hələ silinməyib)")

# Addım 16: Şübhəli məbləği boş (null) et — gəlirə və orta çekə düşməsin, amma sifariş sayında qalsın
sif.loc[sif["Məbləğ şübhəli"] == "Bəli", "Məbləğ"] = None
print(f"  Addım 16 (şübhəli məbləğ null): boş məbləğ {sif['Məbləğ'].isna().sum()}, max etibarlı {sif['Məbləğ'].max()}")

# Addım 17: Çatdırılma haqqını rəqəmə çevir; 'yoxdur', '-', 'N/A', 'null' → boş (null)
BOS_MENALI = ["yoxdur", "-", "N/A", "null"]
print(f"  Addım 17: boş mənalı mətn {sif['Çatdırılma haqqı'].isin(BOS_MENALI).sum()}, həqiqi boş {sif['Çatdırılma haqqı'].isna().sum()}")
haqq = sif["Çatdırılma haqqı"].replace({"yoxdur": None, "-": None, "N/A": None, "null": None})
sif["Çatdırılma haqqı"] = pd.to_numeric(haqq, errors="raise")
print(f"  Addım 17 (haqq rəqəm oldu): boş {sif['Çatdırılma haqqı'].isna().sum()}, sıfır {(sif['Çatdırılma haqqı'] == 0).sum()}")

# Addım 18: Müddətdə '-', 'yoxdur', 'N/A', 'null' → boş (null)
print(f"  Addım 18: boş mənalı mətn {sif['Çatdırılma müddəti'].isin(BOS_MENALI).sum()}, həqiqi boş {sif['Çatdırılma müddəti'].isna().sum()}")
sif["Çatdırılma müddəti"] = sif["Çatdırılma müddəti"].replace({"yoxdur": None, "-": None, "N/A": None, "null": None})
print(f"  Addım 18 (müddətdə '-'/yoxdur null): boş {sif['Çatdırılma müddəti'].isna().sum()}")

# Addım 19: Müddətdən 'dəq' sözünü sil: '48 dəq' → '48'
sif["Çatdırılma müddəti"] = sif["Çatdırılma müddəti"].str.replace("dəq", "", regex=False).str.strip()
print("  Addım 19 ('dəq' silindi)")


# Addım 20: Müddəti dəqiqəyə (rəqəmə) çevir: '0:41' → 0×60 + 41 = 41, '24' → 24
def deqiqeye_cevir(metn):
    if metn is None or pd.isna(metn):
        return None
    if ":" in metn:
        saat, deqiqe = metn.split(":")
        return int(saat) * 60 + int(deqiqe)
    return int(metn)


sif["Çatdırılma müddəti"] = sif["Çatdırılma müddəti"].map(deqiqeye_cevir).astype("Int64")
print(f"  Addım 20 (müddət dəqiqə): min {sif['Çatdırılma müddəti'].min()}, max {sif['Çatdırılma müddəti'].max()}")

# Addım 21: Reytinqdə '-' və 'N/A' → boş, qalanlardan 'ulduz' sözünü sil: '5 ulduz' → '5'
print(f"  Addım 21: '-' {(sif['Reytinq'] == '-').sum()}, 'N/A' {(sif['Reytinq'] == 'N/A').sum()}, həqiqi boş {sif['Reytinq'].isna().sum()}")
reytinq = sif["Reytinq"].replace({"-": None, "N/A": None})
sif["Reytinq"] = reytinq.str.replace("ulduz", "", regex=False).str.strip()
print("  Addım 21 (reytinq mətni təmizləndi)")

# Addım 22: Reytinqi rəqəmə çevir
sif["Reytinq"] = pd.to_numeric(sif["Reytinq"], errors="raise").astype("Int64")
reytinq_saylari = sif["Reytinq"].value_counts().sort_index()
print(f"  Addım 22 (reytinq rəqəm): {({int(r): int(say) for r, say in reytinq_saylari.items()})}")

# Addım 23: 1–5 şkalasından kənar reytinqi (0, 10, 55) boş et
kenar = (sif["Reytinq"] < 1) | (sif["Reytinq"] > 5)
sif.loc[kenar, "Reytinq"] = pd.NA
print(f"  Addım 23 (şkaladan kənar reytinq null): {kenar.sum()} sətir; boş reytinq {sif['Reytinq'].isna().sum()}")

# Addım 24: Boş 'Ləğv edilib?' → 'Xeyr' (bu sətirlərin hamısında çatdırılma müddəti var = çatdırılıb)
sif["Ləğv edilib?"] = sif["Ləğv edilib?"].fillna("Xeyr")
print("  Addım 24 (boş ləğv → Xeyr)")

# Addım 25: Ləğv cavablarını xəritə ilə 2 dəyərə sal: 'BƏLİ'/'Yes'/'1' → 'Bəli'
sif["Ləğv edilib?"] = sif["Ləğv edilib?"].map(LEGV_XERITESI)
assert sif["Ləğv edilib?"].notna().all(), "Xəritədə olmayan ləğv yazılışı var"
print(f"  Addım 25 (ləğv): {sif['Ləğv edilib?'].value_counts().to_dict()}")

# Addım 26: Təkrar sifarişləri sil (Sifariş ID üzrə). Əvvəlcə yoxla: təkrarlar tam eynidirmi?
evvel = len(sif)
assert sif.duplicated().sum() == sif["Sifariş ID"].duplicated().sum(), "Eyni ID-li, amma fərqli sətir var"
sif = sif.drop_duplicates(subset="Sifariş ID")
yoxla("Addım 26 (təkrarlar silindi)", evvel, sif)

sif = sif.reset_index(drop=True)
assert len(sif) == 123500
assert sif["Sifariş ID"].is_unique

# Yalnız ləğv edilənlərdə müddət boş olmalıdır (kəşfiyyatdakı fakt təmizləmədən sonra da doğrudurmu?)
assert (sif["Çatdırılma müddəti"].isna() == (sif["Ləğv edilib?"] == "Bəli")).all()


# ==================================================================================================
# 2. RESTORANLAR (ölçü cədvəli = kodları izah edən kataloq)
# ==================================================================================================
print("\n" + "=" * 80)
print("RESTORANLAR")
print("=" * 80)

# Addım 1: Faylı aç (Restoranlar vərəqi, 1-ci sətir başlıqdır)
rest = pd.read_excel(XAM + "Restoranlar.xlsx", sheet_name="Restoranlar", dtype=str)
print(f"  Addım 1 (oxundu): {len(rest)} sətir")

# Addım 2: Mətn sütunlarında baş/son boşluqları sil: '  Nizami' → 'Nizami'
for sutun in ["Restoran adı", "Mətbəx", "Rayon"]:
    rest[sutun] = rest[sutun].str.strip()
print("  Addım 2 (boşluqlar silindi)")

# Addım 3: Mətbəxi xəritə ilə düzəlt: 'Sushi' → 'Suşi', 'Desert' → 'Şirniyyat'
evvel_unikal = rest["Mətbəx"].nunique()
rest["Mətbəx"] = rest["Mətbəx"].map(METBEX_XERITESI)
assert rest["Mətbəx"].notna().all(), "Xəritədə olmayan mətbəx var"
print(f"  Addım 3 (mətbəx): {evvel_unikal} yazılış → {rest['Mətbəx'].nunique()}")

# Addım 4: Rayonu xəritə ilə düzəlt (sifarişlərdəki ilə eyni xəritə): 'XƏTAİ' → 'Xətai'
evvel_unikal = rest["Rayon"].nunique()
rest["Rayon"] = rest["Rayon"].map(RAYON_XERITESI)
assert rest["Rayon"].notna().all(), "Xəritədə olmayan rayon var"
print(f"  Addım 4 (rayon): {evvel_unikal} yazılış → {rest['Rayon'].nunique()}")

# Addım 5: Açılış tarixini tarixə çevir: '18.04.2024' (gün.ay.il)
rest["Açılış tarixi"] = pd.to_datetime(rest["Açılış tarixi"], format="%d.%m.%Y")
print(f"  Addım 5 (tarix): {rest['Açılış tarixi'].min().date()} — {rest['Açılış tarixi'].max().date()}")

# Addım 6: Təkrar restoranları sil (Restoran ID üzrə). Əvvəlcə yoxla: təkrarlar indi tam eynidirmi?
evvel = len(rest)
assert rest.duplicated().sum() == rest["Restoran ID"].duplicated().sum(), "Eyni ID-li, amma fərqli restoran var"
rest = rest.drop_duplicates(subset="Restoran ID").reset_index(drop=True)
yoxla("Addım 6 (təkrarlar silindi)", evvel, rest)
assert len(rest) == 61
assert rest["Restoran ID"].is_unique


# ==================================================================================================
# 3. KURYERLƏR (ölçü cədvəli)
# ==================================================================================================
print("\n" + "=" * 80)
print("KURYERLƏR")
print("=" * 80)

# Addım 1: CSV-ni aç: ayırıcı ';', kodlaşma UTF-8 (BOM ilə). Hamısı mətn kimi
kur = pd.read_csv(XAM + "Kuryerler.csv", sep=";", encoding="utf-8-sig", dtype=str)
print(f"  Addım 1 (oxundu): {len(kur)} sətir")

# Addım 2: 'Telefon' sütununu sil (şəxsi məlumatdır, analizə lazım deyil)
kur = kur.drop(columns=["Telefon"])
print(f"  Addım 2 (Telefon silindi): sütunlar {list(kur.columns)}")

# Addım 3: Adları "hər söz böyük hərflə" yaz: 'KƏRİMOV RUSLAN' → 'Kərimov Ruslan'
evvel_adlar = kur["Soyad Ad"].copy()
kur["Soyad Ad"] = kur["Soyad Ad"].str.title()
print(f"  Addım 3 (ad formatı): dəyişən ad sayı {(evvel_adlar != kur['Soyad Ad']).sum()}")

# Addım 4: Böyük 'İ' kiçiləndə yaranan gizli nöqtəni sil: 'Səbuhi̇' → 'Səbuhi'
kur["Soyad Ad"] = kur["Soyad Ad"].str.replace("i̇", "i", regex=False)
assert not kur["Soyad Ad"].str.contains("̇").any()
print(f"  Addım 4 (İ düzəldi): {kur.loc[evvel_adlar != kur['Soyad Ad'], 'Soyad Ad'].tolist()}")

# Addım 5: Nəqliyyatı xəritə ilə 5 növə sal: 'moto' → 'Motosiklet', 'Maşın' → 'Avtomobil'
evvel_unikal = kur["Nəqliyyat"].nunique()
kur["Nəqliyyat"] = kur["Nəqliyyat"].map(NEQLIYYAT_XERITESI)
assert kur["Nəqliyyat"].notna().all(), "Xəritədə olmayan nəqliyyat var"
print(f"  Addım 5 (nəqliyyat): {evvel_unikal} yazılış → {kur['Nəqliyyat'].value_counts().to_dict()}")

# Addım 6: İşə başlama tarixini tarixə çevir: '14.05.2021'
kur["İşə başlama"] = pd.to_datetime(kur["İşə başlama"], format="%d.%m.%Y")
print(f"  Addım 6 (tarix): {kur['İşə başlama'].min().date()} — {kur['İşə başlama'].max().date()}")
assert len(kur) == 80
assert kur["Kuryer kodu"].is_unique


# ==================================================================================================
# 4. HAVA (ölçü cədvəli, gün səviyyəsində)
# ==================================================================================================
print("\n" + "=" * 80)
print("HAVA")
print("=" * 80)

# Addım 1: Faylı aç (Hava vərəqi): sətirlər = gün (1–31), sütunlar = ay
hava = pd.read_excel(XAM + "Hava_2025.xlsx", sheet_name="Hava")
print(f"  Addım 1 (oxundu): {len(hava)} sətir × {len(hava.columns)} sütun")

# Addım 2: Geniş cədvəli uzun et (unpivot): hər (gün, ay) bir sətir. Boş xanalar (30 Fevral və s.) atılır
evvel = len(hava) * (len(hava.columns) - 1)
hava = hava.melt(id_vars="Gün", var_name="Ay", value_name="Hava").dropna(subset=["Hava"])
yoxla("Addım 2 (unpivot, xana → sətir)", evvel, hava)

# Addım 3: Ay adını nömrəyə çevir: 'Yanvar' → 1 ... 'Dekabr' → 12
AYLAR = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun", "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
hava["Ay nömrəsi"] = hava["Ay"].map({ad: nomre + 1 for nomre, ad in enumerate(AYLAR)})
assert hava["Ay nömrəsi"].notna().all()
print("  Addım 3 (ay nömrəsi)")

# Addım 4: Gün + ay nömrəsi + 2025 → Tarix
hava["Tarix"] = pd.to_datetime(dict(year=2025, month=hava["Ay nömrəsi"], day=hava["Gün"]))
print("  Addım 4 (Tarix sütunu)")

# Addım 5: 'Günəşli / 31°C' xanasını '/' ilə iki sütuna böl və boşluqları sil
hisseler = hava["Hava"].str.split("/", expand=True)
hava["Hava vəziyyəti"] = hisseler[0].str.strip()
hava["Temperatur"] = hisseler[1].str.strip()
print(f"  Addım 5 (bölündü): {hava['Hava vəziyyəti'].value_counts().to_dict()}")

# Addım 6: Temperaturdan '°C' sil və tam ədədə çevir: '31°C' → 31
hava["Temperatur"] = pd.to_numeric(hava["Temperatur"].str.replace("°C", "", regex=False), errors="raise").astype("Int64")
print(f"  Addım 6 (temperatur): min {hava['Temperatur'].min()}, max {hava['Temperatur'].max()} °C")

# Addım 7: Lazımsız sütunları sil, yalnız Tarix, Hava vəziyyəti, Temperatur qalsın
hava = hava[["Tarix", "Hava vəziyyəti", "Temperatur"]].sort_values("Tarix").reset_index(drop=True)
print(f"  Addım 7 (son sütunlar): {list(hava.columns)}, {len(hava)} sətir")
assert len(hava) == 365
assert hava["Tarix"].is_unique


# ==================================================================================================
# 5. YEKUN YOXLAMA (cavab açarı — Power BI-da alınan rəqəmlər bunlarla eyni olmalıdır)
# ==================================================================================================
print("\n" + "=" * 80)
print("YEKUN YOXLAMA")
print("=" * 80)

print(f"Sifarişlər: {len(sif)} sətir, Sifariş ID unikal: {sif['Sifariş ID'].is_unique}")
print(f"Restoranlar: {len(rest)} sətir, Restoran ID unikal: {rest['Restoran ID'].is_unique}")
print(f"Kuryerlər: {len(kur)} sətir, Kuryer kodu unikal: {kur['Kuryer kodu'].is_unique}")
print(f"Hava: {len(hava)} sətir, Tarix unikal: {hava['Tarix'].is_unique}")

# Faktda ölçü cədvəlinə bağlanmayan sətirlər və onların məbləği
bag_yox_rest = ~sif["Restoran ID"].isin(rest["Restoran ID"])
bag_yox_kur = ~sif["Kuryer ID"].isin(kur["Kuryer kodu"])
bag_yox_hava = ~sif["Tarix"].isin(hava["Tarix"])
print(f"Restorana bağlanmayan sifariş: {bag_yox_rest.sum()} sətir, {sif.loc[bag_yox_rest, 'Məbləğ'].sum():,.2f} AZN")
print(f"Kuryerə bağlanmayan sifariş: {bag_yox_kur.sum()} sətir, {sif.loc[bag_yox_kur, 'Məbləğ'].sum():,.2f} AZN")
print(f"Hava cədvəlinə bağlanmayan sifariş: {bag_yox_hava.sum()} sətir, {sif.loc[bag_yox_hava, 'Məbləğ'].sum():,.2f} AZN")
assert bag_yox_rest.sum() == 0 and bag_yox_kur.sum() == 0 and bag_yox_hava.sum() == 0

legv = sif["Ləğv edilib?"] == "Bəli"
catdirilan = sif[~legv]
print("\nCavab açarı:")
print(f"  Sifariş sayı (hamısı): {len(sif)}")
print(f"  Ləğv edilən: {legv.sum()} ({legv.mean() * 100:.2f}%)")
print(f"  Şübhəli məbləğli sifariş (null edilib): {(sif['Məbləğ şübhəli'] == 'Bəli').sum()} "
      f"(o cümlədən ləğv edilən: {((sif['Məbləğ şübhəli'] == 'Bəli') & legv).sum()})")
print(f"  Ödəniş üsulu: {sif['Ödəniş üsulu'].value_counts().to_dict()}")
print(f"  Rayon üzrə sifariş: {sif['Şəhər/Rayon'].value_counts().to_dict()}")
print(f"  Boş məbləğ / haqq / müddət / reytinq: {sif['Məbləğ'].isna().sum()} / {sif['Çatdırılma haqqı'].isna().sum()} / "
      f"{sif['Çatdırılma müddəti'].isna().sum()} / {sif['Reytinq'].isna().sum()}")
print(f"  Məbləğ cəmi (bütün etibarlı məbləğlər, ləğvlər daxil): {sif['Məbləğ'].sum():,.2f} AZN")
print(f"  Gəlir (ləğv edilməyən sifarişlərin məbləği): {catdirilan['Məbləğ'].sum():,.2f} AZN")
print(f"  Orta çek (ləğv edilməyən, etibarlı məbləğ): {catdirilan['Məbləğ'].mean():.2f} AZN")
print(f"  Çatdırılma haqqı cəmi (ləğv edilməyən): {catdirilan['Çatdırılma haqqı'].sum():,.2f} AZN")
print(f"  Orta çatdırılma müddəti: {sif['Çatdırılma müddəti'].mean():.2f} dəq")
print(f"  Orta reytinq: {sif['Reytinq'].mean():.3f} (reytinqli sifariş {sif['Reytinq'].notna().sum()})")
print("\n  Aylar üzrə (ləğv edilməyən sifarişlər):")
ay_cedveli = catdirilan.groupby(catdirilan["Tarix"].dt.month).agg(
    sifaris=("Sifariş ID", "count"), gelir=("Məbləğ", "sum")
)
ay_cedveli["gelir"] = ay_cedveli["gelir"].round(2)
print(ay_cedveli.to_string())

# ==================================================================================================
# 6. TƏMİZ CƏDVƏLLƏRİ YAZ (UTF-8). Xam qovluğa yox, temiz_data/ qovluğuna
# ==================================================================================================
os.makedirs(CIXIS, exist_ok=True)
sif.to_csv(CIXIS + "Sifarisler.csv", index=False, encoding="utf-8")
rest.to_csv(CIXIS + "Restoranlar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
kur.to_csv(CIXIS + "Kuryerler.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
hava.to_csv(CIXIS + "Hava.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
print(f"\nYazıldı: {sorted(os.listdir(CIXIS))}")
print("TƏMİZLƏMƏ BİTDİ.")
