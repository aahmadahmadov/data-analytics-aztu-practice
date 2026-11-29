# 02_temizleme.py — Elektronika datasını təmizləyir və neticeler/4_Elektronika/temiz_data/*.csv yazır
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/4_Elektronika/scripts/02_temizleme.py
# Addımlar Power Query fayllarındakı (power_query/*.m) addımlarla EYNİ sırada gedir.
# Xam fayllara heç nə yazılmır — yalnız oxunur. Satış faylları böyükdür: skript ~2 dəqiqə çəkir.
import os

import pandas as pd

pd.set_option("display.width", 200)

XAM = "4. Elektornika şəbəkəsi/Elektornika şəbəkəsi/"
CIXIS = "neticeler/4_Elektronika/temiz_data/"


# Hər addımdan sonra qısa yoxlama: sətir sayı neçə idi → neçə oldu
def yoxla(addim, evvel, df):
    print(f"  {addim}: {evvel} → {len(df)} sətir")


# Baş/son boşluqları sil və içdəki çoxlu boşluğu bir boşluğa endir: '  Qara  Qarayev ' → 'Qara Qarayev'
# (Power Query-də: Text.Combine(List.Select(Text.Split(_, " "), each _ <> ""), " "))
def bosluqlari_sil(seriya):
    return seriya.str.replace(r" +", " ", regex=True).str.strip(" ")


# --------------------------------------------------------------------------------------------------
# XƏRİTƏ CƏDVƏLİ (mapping) — Power Query-də ayrıca köməkçi sorğudur (power_query/Magaza_xeritesi.m)
# 35 mağaza: Kod → düzgün Ad, Şəhər, Format. Ad Azərbaycan hərfləri ilə, rəsmi yazılışla.
# Şəhər addan çıxarılıb. Bakı rayonları (Azadlıq, Zabrat, Y.Günəşli ...) ümumi bilikdəndir.
# BE-302 Çırağan: addan şəhər bilinmir → "Naməlum". Onlayn mağaza: Şəhər = "Onlayn".
# --------------------------------------------------------------------------------------------------
MAGAZA_XERITESI = pd.DataFrame(
    [
        ["BE-101", "Azadlıq Mağazası", "Bakı", "Standart"],
        ["BE-102", "Əhmədli Mağazası", "Bakı", "Standart"],
        ["BE-103", "İnşaatçılar Mağazası", "Bakı", "Standart"],
        ["BE-104", "Nərimanov Mağazası", "Bakı", "Standart"],
        ["BE-105", "Bakıxanov Mağazası", "Bakı", "Standart"],
        ["BE-113", "Mingəçevir ş. Mağazası", "Mingəçevir", "Standart"],
        ["BE-114", "Şəmkir ş. Mağazası", "Şəmkir", "Standart"],
        ["BE-116", "Qara Qarayev Mağazası", "Bakı", "Standart"],
        ["BE-117", "Xırdalan ş. Mağazası", "Xırdalan", "Standart"],
        ["BE-118", "Gəncə Mağazası", "Gəncə", "Standart"],
        ["BE-119", "Lənkəran ş. Mağazası", "Lənkəran", "Standart"],
        ["BE-120", "Şəki ş. Mağazası", "Şəki", "Standart"],
        ["BE-121", "Mərdəkan Mağazası", "Bakı", "Standart"],
        ["BE-122", "Xaçmaz ş. Mağazası", "Xaçmaz", "Standart"],
        ["BE-123", "Zabrat Mağazası", "Bakı", "Standart"],
        ["BE-124", "Xırdalan ş. 2 saylı Mağaza", "Xırdalan", "Standart"],
        ["BE-127", "Bərdə ş. Mağazası", "Bərdə", "Standart"],
        ["BE-128", "Ə.Rəcəbli Mağazası", "Bakı", "Standart"],
        ["BE-129", "28 May Mağazası", "Bakı", "Standart"],
        ["BE-130", "Şəki ş. 2 saylı Mağaza", "Şəki", "Standart"],
        ["BE-141", "Gəncə ş. 2 saylı Mağaza", "Gəncə", "Standart"],
        ["BE-142", "Lənkəran ş. 2 saylı Mağaza", "Lənkəran", "Standart"],
        ["BE-143", "Sumqayıt ş. 3 saylı Mağaza", "Sumqayıt", "Standart"],
        ["BE-144", "Ukrayna dairəsi Mağazası", "Bakı", "Standart"],
        ["BE-201", "Online Satış Mağazası", "Onlayn", "Onlayn"],
        ["BE-203", "Ekspress Rahatmarket Qala", "Bakı", "Ekspress"],
        ["BE-204", "Ekspress Rahatmarket Y.Günəşli", "Bakı", "Ekspress"],
        ["BE-205", "Ekspress Bazarstore İnşaatçılar", "Bakı", "Ekspress"],
        ["BE-206", "Ekspress Bazarstore Qarayev", "Bakı", "Ekspress"],
        ["BE-207", "Ekspress Rahatmarket H.Aslanov", "Bakı", "Ekspress"],
        ["BE-208", "Ekspress Arazmarket Tbilisi", "Bakı", "Ekspress"],
        ["BE-302", "Çırağan Mağazası", "Naməlum", "Standart"],
        ["BE-305", "İsmayıllı Mağazası", "İsmayıllı", "Standart"],
        ["BE-306", "Quba Mağazası", "Quba", "Standart"],
        ["BE-308", "Sumqayıt ş. 2 saylı Mağaza", "Sumqayıt", "Standart"],
    ],
    columns=["Mağaza kodu", "Mağaza adı", "Şəhər", "Format"],
)
assert MAGAZA_XERITESI["Mağaza kodu"].is_unique and len(MAGAZA_XERITESI) == 35

# Brendsiz məhsulların bütün yazılışları (BÖYÜK hərfə çevrildikdən SONRA necə görünürlər)
BRENDSIZ_YAZILISLAR = ["NOBRAND", "BRENDSIZ", "-", "NO BRAND", "NO BRAND NAME", "", "N/A", "NAMƏLUM"]


# ==================================================================================================
# 1. ÖDƏMƏ TİPİ XƏRİTƏSİ (köməkçi sorğu, modelə yüklənmir) — Satışlar bunu istifadə edir
# ==================================================================================================
print("=" * 80)
print("ÖDƏMƏ TİPİ XƏRİTƏSİ")
print("=" * 80)

# Addım 1: Faylı aç (Sheet1, 1-ci sətir başlıqdır)
odeme = pd.read_excel(XAM + "Odeme tipi map.xlsx", sheet_name="Sheet1", dtype=str, keep_default_na=False)
print(f"  Addım 1 (oxundu): {len(odeme)} sətir, sütunlar {list(odeme.columns)}")

# Addım 2: Hər iki sütunda baş/son boşluqları sil: 'NAGD ' → 'NAGD'
odeme["Ödəmə tipi"] = odeme["Ödəmə tipi"].str.strip()
odeme["Ödəmə tip əsas"] = odeme["Ödəmə tip əsas"].str.strip()
print(f"  Addım 2 (boşluqlar silindi): {odeme['Ödəmə tipi'].tolist()}")

# Addım 3: Yazı səhvini düzəlt: 'Nəğd' → 'Nağd'
odeme["Ödəmə tip əsas"] = odeme["Ödəmə tip əsas"].replace("Nəğd", "Nağd")
print(f"  Addım 3 (Nəğd → Nağd): {dict(zip(odeme['Ödəmə tipi'], odeme['Ödəmə tip əsas']))}")
assert odeme["Ödəmə tipi"].is_unique


# ==================================================================================================
# 2. MAĞAZALAR (ölçü cədvəli = kodları izah edən kataloq)
# ==================================================================================================
print("\n" + "=" * 80)
print("MAĞAZALAR")
print("=" * 80)

# Addım 1: Faylı aç ('Mağazalar' vərəqi). dtype=object: '305' rəqəm kimi, qalanları mətn kimi gəlir
mag = pd.read_excel(XAM + "Magaza_map.xlsx", sheet_name="Mağazalar", dtype=object, keep_default_na=False)
print(f"  Addım 1 (oxundu): {len(mag)} sətir")

# Addım 2: Kodu boş olan sətirləri sil (boş/lazımsız sətir)
evvel = len(mag)
mag = mag[mag["Mağaza kodu"].astype(str).str.strip() != ""]
yoxla("Addım 2 (boş sətirlər silindi)", evvel, mag)

# Addım 3: Kodu mətn tipinə çevir: 305 (rəqəm) → '305'
mag["Mağaza kodu"] = mag["Mağaza kodu"].astype(str)
print("  Addım 3 (kod mətn oldu)")

# Addım 4: Kodu standartlaşdır: yalnız rəqəmləri saxla, 'BE-' + 3 rəqəm. 'be-143', 'BE - 203', '305' → 'BE-143', 'BE-203', 'BE-305'
evvel_unikal = mag["Mağaza kodu"].nunique()
mag["Mağaza kodu"] = "BE-" + mag["Mağaza kodu"].str.replace(r"\D", "", regex=True).str.zfill(3)
assert mag["Mağaza kodu"].str.fullmatch(r"BE-\d{3}").all()
print(f"  Addım 4 (kod standart oldu): unikal yazılış {evvel_unikal} → {mag['Mağaza kodu'].nunique()}")

# Yoxlama (yalnız Python-da): xəritədəki Format xam addakı sözlə uyğundurmu? 'Ekspress' → Ekspress, 'Online' → Onlayn
yoxlama = mag.merge(MAGAZA_XERITESI, on="Mağaza kodu", how="left", suffixes=("", " (xəritə)"))
xam_ad = yoxlama["Mağaza adı"].str.upper()
addan_format = xam_ad.map(lambda ad: "Ekspress" if "EKSPRESS" in ad else ("Onlayn" if "ONLINE" in ad else "Standart"))
assert (addan_format == yoxlama["Format"]).all(), "Xəritədəki Format addakı sözlə uyğun gəlmir"
print("  Yoxlama: xəritədəki Format 39 xam adın hamısı ilə uyğundur")

# Addım 5: Xam adı sil (düzgün ad, şəhər və format xəritədən gələcək)
mag = mag.drop(columns=["Mağaza adı"])
print("  Addım 5 (xam ad silindi)")

# Addım 6: Xəritə ilə birləşdir: kod → Mağaza adı, Şəhər, Format
mag = mag.merge(MAGAZA_XERITESI, on="Mağaza kodu", how="left")
assert mag["Mağaza adı"].notna().all(), "Xəritədə olmayan mağaza kodu var"
print(f"  Addım 6 (xəritə birləşdi): xəritədə tapılmayan kod {mag['Mağaza adı'].isna().sum()}")

# Addım 7: Təkrar mağazaları sil (kod üzrə). Əvvəlcə yoxla: təkrarlar indi tam eynidirmi?
evvel = len(mag)
assert mag.duplicated().sum() == mag["Mağaza kodu"].duplicated().sum(), "Eyni kodlu, amma fərqli sətir var"
mag = mag.drop_duplicates(subset="Mağaza kodu").reset_index(drop=True)
yoxla("Addım 7 (təkrarlar silindi)", evvel, mag)
assert len(mag) == 35
assert mag["Mağaza kodu"].is_unique
assert set(mag["Mağaza kodu"]) == set(MAGAZA_XERITESI["Mağaza kodu"])
print(f"  Format: {mag['Format'].value_counts().to_dict()}")
print(f"  Şəhər: {mag['Şəhər'].value_counts().to_dict()}")


# ==================================================================================================
# 3. MƏHSULLAR (ölçü cədvəli)
# ==================================================================================================
print("\n" + "=" * 80)
print("MƏHSULLAR")
print("=" * 80)

# Addım 1: Faylı aç ('Mehsullar' vərəqi). Başlıq yoxdur deyirik, çünki əsl başlıq 3-cü sətirdədir
meh = pd.read_excel(XAM + "Mehsullar.xlsx", sheet_name="Mehsullar", header=None, dtype=object, keep_default_na=False)
print(f"  Addım 1 (oxundu): {len(meh)} sətir (Excel-dəki bütün sətirlər)")

# Addım 2: 'Brand' yazılan sətrə qədər hər şeyi at ('Məhsul kataloqu' başlığı, boş sətir)
evvel = len(meh)
basliq_setri = meh.index[meh[0] == "Brand"][0]
meh = meh.iloc[basliq_setri:]
yoxla("Addım 2 (hesabat başlığı atıldı)", evvel, meh)

# Addım 3: İndi 1-ci sətir başlıqdır — onu sütun adı et
evvel = len(meh)
meh.columns = list(meh.iloc[0])
meh = meh.iloc[1:]
yoxla("Addım 3 (başlıqlar təyin olundu)", evvel, meh)

# Addım 4: Sütun adlarını sadələşdir
meh = meh.rename(columns={"Brand": "Brend", "Kateqoriya (ad1 / ad2 / ad3)": "Kateqoriya yolu", "Mehsulı kodu": "Məhsul kodu"})
print(f"  Addım 4 (adlar): {list(meh.columns)}")

# Addım 5: Kodu boş olan sətirləri sil: 63 boş sətir, sonda 'Cəmi: 17173 məhsul', kodsuz 'naməlum' sətri
evvel = len(meh)
bos_kod = meh["Məhsul kodu"].astype(str).str.strip() == ""
print(f"  Addım 5: silinən sətirlərin brendi: {meh.loc[bos_kod & (meh['Brend'] != ''), 'Brend'].tolist()} + tam boş {(bos_kod & (meh['Brend'] == '')).sum()}")
meh = meh[~bos_kod]
yoxla("Addım 5 (boş/yekun sətirlər silindi)", evvel, meh)

# Addım 6: Bütün sütunları mətn tipinə çevir. Kod rəqəm də ola bilər: 8027785070464 → '8027785070464'
# (Rəqəm tipində qalsa öndəki 0 itərdi və satışdakı mətn kodla tutmazdı)
print(f"  Addım 6: rəqəm tipli kod {meh['Məhsul kodu'].map(lambda v: isinstance(v, int)).sum()} sətir")
for sutun in ["Brend", "Kateqoriya yolu", "Məhsul kodu"]:
    meh[sutun] = meh[sutun].astype(str)
print("  Addım 6 (hamısı mətn oldu)")

# Addım 7: Kodun baş/son boşluqlarını sil: ' FC8038/01' → 'FC8038/01'
print(f"  Addım 7: boşluqlu kod {(meh['Məhsul kodu'] != meh['Məhsul kodu'].str.strip()).sum()}")
meh["Məhsul kodu"] = meh["Məhsul kodu"].str.strip()

# Addım 8: Öndəki apostrofu sil: "'DL-C17" → 'DL-C17'
apostrof = meh["Məhsul kodu"].str.startswith("'")
meh.loc[apostrof, "Məhsul kodu"] = meh.loc[apostrof, "Məhsul kodu"].str[1:]
print(f"  Addım 8 (öndəki ' silindi): {apostrof.sum()} kod")

# Addım 9: Öndəki 'Kod:' sözünü sil və boşluğu təmizlə: 'Kod: TZXLFD-A01' → 'TZXLFD-A01'
kod_sozu = meh["Məhsul kodu"].str.startswith("Kod:")
meh.loc[kod_sozu, "Məhsul kodu"] = meh.loc[kod_sozu, "Məhsul kodu"].str[4:].str.strip()
print(f"  Addım 9 ('Kod:' silindi): {kod_sozu.sum()} kod")

# Addım 10: Brenddə boşluqları təmizlə: ' Samsung  ' → 'Samsung'
evvel_unikal = meh["Brend"].nunique()
meh["Brend"] = bosluqlari_sil(meh["Brend"])
print(f"  Addım 10 (brend boşluqları): yazılış {evvel_unikal} → {meh['Brend'].nunique()}")

# Addım 11: Brendi BÖYÜK hərflə yaz: 'Acer' / 'acer' → 'ACER'
evvel_unikal = meh["Brend"].nunique()
meh["Brend"] = meh["Brend"].str.upper()
print(f"  Addım 11 (böyük hərf): yazılış {evvel_unikal} → {meh['Brend'].nunique()}")

# Addım 12: Pozulmuş İ hərfini düzəlt: 'Vi̇lla' (i + gizli nöqtə) böyüyəndə 'VİLLA' olur → 'VİLLA'
evvel_unikal = meh["Brend"].nunique()
meh["Brend"] = meh["Brend"].str.replace("İ", "İ", regex=False)
assert not meh["Brend"].str.contains("̇").any()
print(f"  Addım 12 (İ düzəldi): yazılış {evvel_unikal} → {meh['Brend'].nunique()}")

# Addım 13: Brendsiz məhsulları bir qrupa yığ: 'NOBRAND', '-', 'N/A', boş ... → 'Brendsiz'
brendsiz = meh["Brend"].isin(BRENDSIZ_YAZILISLAR)
print(f"  Addım 13: {meh.loc[brendsiz, 'Brend'].value_counts().to_dict()}")
meh.loc[brendsiz, "Brend"] = "Brendsiz"
print(f"  Addım 13 (brendsizlər bir qrup): {brendsiz.sum()} sətir; brend sayı {meh['Brend'].nunique()} ('Brendsiz' daxil)")

# Addım 14: Kateqoriya yolunu '/' ilə 3 səviyyəyə böl. Yalnız ilk iki '/' işarəsində bölünür,
# ona görə 'Porcelain/Ceramics' 3-cü səviyyədə bütöv qalır
hisseler = meh["Kateqoriya yolu"].str.split("/", n=2, expand=True)
meh["Kateqoriya 1"] = hisseler[0]
meh["Kateqoriya 2"] = hisseler[1]
meh["Kateqoriya 3"] = hisseler[2]
meh = meh.drop(columns=["Kateqoriya yolu"])
print(f"  Addım 14 (bölündü): 3-cü səviyyəsi olmayan yol {meh['Kateqoriya 3'].isna().sum()}")

# Addım 15: 3-cü səviyyə yoxdursa, 2-ci səviyyənin adını yaz (drill-down boş qalmasın).
# Təmizləmədən ƏVVƏL edilir: sonrakı addımlar 3-cü səviyyəni də 2-ci kimi təmizləyəcək
bos_3 = meh["Kateqoriya 3"].isna()
print(f"  Addım 15: {meh.loc[bos_3, ['Məhsul kodu', 'Kateqoriya 1', 'Kateqoriya 2']].values.tolist()}")
meh.loc[bos_3, "Kateqoriya 3"] = meh.loc[bos_3, "Kateqoriya 2"]
print(f"  Addım 15 (boş 3-cü səviyyə dolduruldu): {bos_3.sum()} sətir")

KATEQORIYALAR = ["Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"]

# Addım 16: Hər səviyyədə boşluqları təmizlə: 'Small Home  Appliances ' → 'Small Home Appliances'
for sutun in KATEQORIYALAR:
    meh[sutun] = bosluqlari_sil(meh[sutun])
print(f"  Addım 16 (boşluqlar): unikal {[meh[s].nunique() for s in KATEQORIYALAR]}")

# Addım 17: Kateqoriyaları BÖYÜK hərflə yaz: 'Home Category' / 'home category' → 'HOME CATEGORY'
for sutun in KATEQORIYALAR:
    meh[sutun] = meh[sutun].str.upper()
print(f"  Addım 17 (böyük hərf): unikal {[meh[s].nunique() for s in KATEQORIYALAR]}")

# Addım 18: ' & ' işarəsini ' AND ' sözü ilə əvəz et: 'TV & AV' → 'TV AND AV' (H&C kimi boşluqsuz & toxunulmur)
for sutun in KATEQORIYALAR:
    meh[sutun] = meh[sutun].str.replace(" & ", " AND ", regex=False)
print(f"  Addım 18 (& → AND): unikal {[meh[s].nunique() for s in KATEQORIYALAR]}")

# Addım 19: Yazı səhvini düzəlt: 'ENTARTAINMENT' → 'ENTERTAINMENT'
for sutun in KATEQORIYALAR:
    meh[sutun] = meh[sutun].str.replace("ENTARTAINMENT", "ENTERTAINMENT", regex=False)
print(f"  Addım 19 (Entartainment düzəldi): unikal {[meh[s].nunique() for s in KATEQORIYALAR]}")

assert (meh[KATEQORIYALAR] != "").all().all() and meh[KATEQORIYALAR].notna().all().all()

# Addım 20: Təkrar məhsul kodlarını sil. Əvvəlcə yoxla: eyni kodlu sətirlər indi tam eynidirmi?
evvel = len(meh)
assert meh.duplicated().sum() == meh["Məhsul kodu"].duplicated().sum(), "Eyni kodlu, amma fərqli məhsul var"
meh = meh.drop_duplicates(subset="Məhsul kodu").reset_index(drop=True)
yoxla("Addım 20 (təkrarlar silindi)", evvel, meh)
meh = meh[["Məhsul kodu", "Brend", "Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"]]
assert meh["Məhsul kodu"].is_unique
# Power BI əlaqəsi böyük/kiçik hərfi fərqləndirmir — hərf ölçüsünə görə də unikal olmalıdır
assert meh["Məhsul kodu"].str.upper().is_unique, "Yalnız hərf ölçüsü ilə fərqlənən kodlar var"
print(f"  Kateqoriya 1: {meh['Kateqoriya 1'].value_counts().to_dict()}")
print(f"  Unikal: Kateqoriya 1 = {meh['Kateqoriya 1'].nunique()}, 2 = {meh['Kateqoriya 2'].nunique()}, "
      f"3 = {meh['Kateqoriya 3'].nunique()}, Brend = {meh['Brend'].nunique()}")


# ==================================================================================================
# 4. SATIŞLAR (fakt cədvəli = hər satış/qaytarma sətrinin bir sətir olduğu əsas cədvəl)
# ==================================================================================================
print("\n" + "=" * 80)
print("SATIŞLAR")
print("=" * 80)

# Addım 1: İki illik faylı aç və alt-alta birləşdir (sütunlar eyni adda və eyni sıradadır)
hisseler = []
for il in [2024, 2025]:
    df = pd.read_excel(XAM + f"{il} Satışlar.xlsx", sheet_name="Sheet1", dtype=object, keep_default_na=False)
    print(f"  {il}: {len(df)} sətir, {len(df.columns)} sütun")
    hisseler.append(df)
assert list(hisseler[0].columns) == list(hisseler[1].columns)
sat = pd.concat(hisseler, ignore_index=True)
print(f"  Addım 1 (iki fayl birləşdi): {len(sat)} sətir")
assert len(sat) == 1128636

# Addım 2: Sütun adlarını sadələşdir
sat = sat.rename(columns={"Mehsulı kodu": "Məhsul kodu", "Satış Miqdar": "Miqdar", "Gross_sales": "Brutto satış"})
print("  Addım 2 (adlar dəyişdi): Mehsulı kodu → Məhsul kodu, Satış Miqdar → Miqdar, Gross_sales → Brutto satış")

# Addım 3: Tipləri təyin et: kodlar mətn, məbləğlər onluq ədəd, miqdar və invoys tam ədəd
for sutun in ["Ödəmə tipi", "Sənəd nömrəsi", "Məhsul kodu", "Müştəri kodu", "Mağaza kodu", "Hereketin adı", "Satış tarixi"]:
    sat[sutun] = sat[sutun].astype(str)
for sutun in ["Brutto satış", "Endirim1", "Endirim2", "Endirim3", "Endirim4", "Endirim5", "Endirim6", "Maya dəyəri"]:
    sat[sutun] = pd.to_numeric(sat[sutun], errors="raise").astype("float64")
sat["Miqdar"] = pd.to_numeric(sat["Miqdar"], errors="raise").astype("int64")
sat["İnvoys nömrəsi"] = pd.to_numeric(sat["İnvoys nömrəsi"], errors="raise").astype("int64")
print("  Addım 3 (tiplər təyin olundu)")

# Addım 4: Tarixi mətndən tarixə çevir: '28.04.2024' (gün.ay.il)
sat["Satış tarixi"] = pd.to_datetime(sat["Satış tarixi"], format="%d.%m.%Y")
print(f"  Addım 4 (tarix): {sat['Satış tarixi'].min().date()} — {sat['Satış tarixi'].max().date()}, oxunmayan 0")

# Addım 5: Mağaza kodunu Mağazalar cədvəlindəki qayda ilə standartlaşdır: 'BE-' + 3 rəqəm
sat["Mağaza kodu"] = "BE-" + sat["Mağaza kodu"].str.replace(r"\D", "", regex=True).str.zfill(3)
assert sat["Mağaza kodu"].str.fullmatch(r"BE-\d{3}").all()
print(f"  Addım 5 (mağaza kodu): {sat['Mağaza kodu'].nunique()} mağaza")

# Addım 6–8: Məhsul kodunu Məhsullar cədvəlindəki qayda ilə təmizlə (Trim → öndəki ' → öndəki 'Kod:')
# Addım 6: Baş/son boşluqları sil
sat["Məhsul kodu"] = sat["Məhsul kodu"].str.strip()
# Addım 7: Öndəki apostrofu sil
apostrof = sat["Məhsul kodu"].str.startswith("'")
sat.loc[apostrof, "Məhsul kodu"] = sat.loc[apostrof, "Məhsul kodu"].str[1:]
# Addım 8: Öndəki 'Kod:' sözünü sil
kod_sozu = sat["Məhsul kodu"].str.startswith("Kod:")
sat.loc[kod_sozu, "Məhsul kodu"] = sat.loc[kod_sozu, "Məhsul kodu"].str[4:].str.strip()
print(f"  Addım 6–8 (məhsul kodu): apostrof {apostrof.sum()}, 'Kod:' {kod_sozu.sum()} (satışda kodlar onsuz da təmizdir)")

# Addım 9: Ödəmə tipində boşluqları sil, boş xananı 'Naməlum' et
sat["Ödəmə tipi"] = sat["Ödəmə tipi"].str.strip()
print(f"  Addım 9: boş ödəmə tipi {(sat['Ödəmə tipi'] == '').sum()} sətir → 'Naməlum'")
sat["Ödəmə tipi"] = sat["Ödəmə tipi"].replace("", "Naməlum")

# (Power Query-də Addım 1–9 "Satislar_hazirliq" sorğusundadır, Addım 10–15 isə "Satislar" sorğusunda — Formula.Firewall üçün)
# Addım 10: Ödəmə tipi xəritəsi ilə birləşdir: 'KREDIT' → 'Kredit', 'NAGD' / 'POST_TERMINAL' → 'Nağd'
evvel = len(sat)
sat = sat.merge(odeme, on="Ödəmə tipi", how="left")
assert len(sat) == evvel, "Birləşdirmə sətir sayını dəyişdi"
print(f"  Addım 10 (xəritə birləşdi): xəritədə tapılmayan {sat['Ödəmə tip əsas'].isna().sum()} sətir")

# Addım 11: Xəritədə tapılmayan (boş ödəmə tipli) sətirlərə 'Naməlum' yaz
sat["Ödəmə tip əsas"] = sat["Ödəmə tip əsas"].fillna("Naməlum")
print(f"  Addım 11: {sat['Ödəmə tip əsas'].value_counts().to_dict()}")

# Addım 12: 'Endirim' sütunu = 6 endirimin cəmi (Endirim4–6 hər yerdə 0-dır, amma qayda üçün daxildir)
print(f"  Addım 12: sıfır olmayan Endirim4/5/6: {(sat['Endirim4'] != 0).sum()}/{(sat['Endirim5'] != 0).sum()}/{(sat['Endirim6'] != 0).sum()}")
sat["Endirim"] = sat["Endirim1"] + sat["Endirim2"] + sat["Endirim3"] + sat["Endirim4"] + sat["Endirim5"] + sat["Endirim6"]
print(f"  Addım 12 (endirim cəmi): {sat['Endirim'].sum():,.2f} AZN")

# Addım 13: 'Xalis satış' = Brutto satış − Endirim (bu, "Ümumi satış" ölçüsünün əsasıdır)
sat["Xalis satış"] = sat["Brutto satış"] - sat["Endirim"]
print(f"  Addım 13 (xalis satış): {sat['Xalis satış'].sum():,.2f} AZN")

# Addım 14: Qaytarma bayrağı: 'Hereketin adı' = 'Return' → 'Bəli', 'Sales' → 'Xeyr'
assert set(sat["Hereketin adı"]) == {"Sales", "Return"}
sat["Qaytarma?"] = "Xeyr"
sat.loc[sat["Hereketin adı"] == "Return", "Qaytarma?"] = "Bəli"
print(f"  Addım 14 (qaytarma bayrağı): {sat['Qaytarma?'].value_counts().to_dict()}")

# Addım 15: Lazımsız sütunları sil (6 endirim artıq 'Endirim'-dədir; bonus və hərəkət adı lazım deyil)
sat = sat.drop(columns=["Endirim1", "Endirim2", "Endirim3", "Endirim4", "Endirim5", "Endirim6", "Satıcı bonus", "Hereketin adı"])
print(f"  Addım 15 (sütunlar silindi): {list(sat.columns)}")

# Təkrar sətir silinmir: "demək olar ki, təkrar" sətirlərin invoys nömrəsi fərqlidir (bax 02_temizleme.md)
assert len(sat) == 1128636
assert sat["İnvoys nömrəsi"].is_unique
assert (sat.loc[sat["Qaytarma?"] == "Bəli", "Miqdar"] < 0).all()


# ==================================================================================================
# 5. YEKUN YOXLAMA (cavab açarı — Power BI-da alınan rəqəmlər bunlarla eyni olmalıdır)
# ==================================================================================================
print("\n" + "=" * 80)
print("YEKUN YOXLAMA")
print("=" * 80)

print(f"Satislar: {len(sat)} sətir, İnvoys nömrəsi unikal: {sat['İnvoys nömrəsi'].is_unique}")
print(f"Magazalar: {len(mag)} sətir, Mağaza kodu unikal: {mag['Mağaza kodu'].is_unique}")
print(f"Mehsullar: {len(meh)} sətir, Məhsul kodu unikal: {meh['Məhsul kodu'].is_unique} "
      f"(hərf ölçüsünə baxmadan da: {meh['Məhsul kodu'].str.upper().is_unique})")

# Faktda ölçü cədvəlinə bağlanmayan sətirlər və onların məbləği
bag_yox_mag = ~sat["Mağaza kodu"].isin(mag["Mağaza kodu"])
bag_yox_meh = ~sat["Məhsul kodu"].isin(meh["Məhsul kodu"])
print(f"Mağazaya bağlanmayan sətir: {bag_yox_mag.sum()}, xalis {sat.loc[bag_yox_mag, 'Xalis satış'].sum():,.2f} AZN")
print(f"Məhsula bağlanmayan sətir: {bag_yox_meh.sum()}, brutto {sat.loc[bag_yox_meh, 'Brutto satış'].sum():,.2f} AZN, "
      f"xalis {sat.loc[bag_yox_meh, 'Xalis satış'].sum():,.2f} AZN")
print(sat.loc[bag_yox_meh, ["Satış tarixi", "Sənəd nömrəsi", "Məhsul kodu", "Mağaza kodu", "Brutto satış", "Xalis satış", "Miqdar"]].to_string())
assert bag_yox_mag.sum() == 0
assert bag_yox_meh.sum() == 2
# Satılmayan (satışda heç görünməyən) ölçü sətirləri
print(f"Satışı olmayan mağaza: {(~mag['Mağaza kodu'].isin(sat['Mağaza kodu'])).sum()}, "
      f"satışı olmayan məhsul: {(~meh['Məhsul kodu'].isin(sat['Məhsul kodu'])).sum()}")

# Cavab açarı: il üzrə
sat["İl"] = sat["Satış tarixi"].dt.year
qaytarma = sat["Qaytarma?"] == "Bəli"
print("\nCavab açarı (il üzrə):")
cedvel = pd.DataFrame({
    "Sətir": sat.groupby("İl").size(),
    "Qaytarma sətri": sat[qaytarma].groupby("İl").size(),
    "Brutto satış": sat.groupby("İl")["Brutto satış"].sum(),
    "Endirim": sat.groupby("İl")["Endirim"].sum(),
    "Xalis satış": sat.groupby("İl")["Xalis satış"].sum(),
    "Qaytarma (xalis)": sat[qaytarma].groupby("İl")["Xalis satış"].sum(),
    "Miqdar": sat.groupby("İl")["Miqdar"].sum(),
    "Unikal çek": sat.groupby("İl")["Sənəd nömrəsi"].nunique(),
})
cedvel.loc["Cəmi"] = [len(sat), qaytarma.sum(), sat["Brutto satış"].sum(), sat["Endirim"].sum(), sat["Xalis satış"].sum(),
                      sat.loc[qaytarma, "Xalis satış"].sum(), sat["Miqdar"].sum(), sat["Sənəd nömrəsi"].nunique()]
print(cedvel.to_string(float_format=lambda x: f"{x:,.2f}"))
print(f"\nQaytarmasız (yalnız Sales) xalis satış: {sat.loc[~qaytarma, 'Xalis satış'].sum():,.2f} AZN")
print(f"Orta çek (xalis satış / sətir sayı): {sat['Xalis satış'].sum() / len(sat):,.2f} AZN")
print(f"Ödəmə tip əsas üzrə xalis satış: {sat.groupby('Ödəmə tip əsas')['Xalis satış'].sum().round(2).to_dict()}")
sat = sat.drop(columns=["İl"])

# Kəşfiyyatdakı rəqəmlərlə üst-üstə düşməlidir (01_kesfiyyat.md)
assert round(sat["Brutto satış"].sum()) == 403609132
assert round(sat["Endirim"].sum()) == 32467727
assert sat["Miqdar"].sum() == 1079516


# ==================================================================================================
# 6. TƏMİZ CƏDVƏLLƏRİ YAZ (UTF-8)
# ==================================================================================================
os.makedirs(CIXIS, exist_ok=True)
sat.to_csv(CIXIS + "Satislar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
mag.to_csv(CIXIS + "Magazalar.csv", index=False, encoding="utf-8")
meh.to_csv(CIXIS + "Mehsullar.csv", index=False, encoding="utf-8")
print(f"\nYazıldı: {CIXIS}Satislar.csv ({len(sat)}), Magazalar.csv ({len(mag)}), Mehsullar.csv ({len(meh)})")
