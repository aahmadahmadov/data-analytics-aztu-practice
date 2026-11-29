# 01_kesfiyyat.py — Elektronika xam datasını DƏYİŞMƏDƏN tanımaq (yalnız oxuyur, heç nə yazmır)
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/4_Elektronika/scripts/01_kesfiyyat.py
# Diqqət: iki satış faylı böyükdür (47 + 56 MB, ~1,1 mln sətir). Hər biri BİR dəfə oxunur, ~1–2 dəqiqə çəkir.
import glob
import re

import openpyxl
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 300)
pd.set_option("display.max_colwidth", 70)

XAM = "4. Elektornika şəbəkəsi/Elektornika şəbəkəsi/"

# "Boş" mənalı mətnlər: keep_default_na=False ilə oxuyuruq ki, bunlar NaN-a çevrilməsin və ayrıca sayılsın
BOS_METNLER = ["", "N/A", "n/a", "NA", "null", "NULL", "None", "nan", "-", "--"]


# Dəyərin "formasını" qaytarır: rəqəm -> 9, böyük hərf -> A, kiçik hərf -> a. Məs. 'BE-101' -> 'AA-999'
def forma(deyer):
    if deyer is None or (isinstance(deyer, float) and pd.isna(deyer)):
        return "<boş>"
    if not isinstance(deyer, str):
        return "<" + type(deyer).__name__ + ">"
    netice = ""
    for simvol in deyer:
        if simvol.isdigit():
            netice += "9"
        elif simvol.isalpha():
            netice += "A" if simvol.isupper() else "a"
        else:
            netice += simvol
    return "'" + netice + "'"


assert forma("BE-101") == "'AA-999'"
assert forma("be 7 ") == "'aa 9 '"
assert forma(305) == "<int>"


def basliq(metn):
    print("\n" + "=" * 100)
    print(metn)
    print("=" * 100)


# Bir sütunun dəyərlərinin formalarını say (ən çox rast gəlinən N forma)
def formalari_goster(seriya, n=15):
    formalar = seriya.map(forma).value_counts()
    print(f"  forma sayı: {len(formalar)}")
    print(formalar.head(n).to_string())


# Ümumi yoxlama: ölçü, tiplər, ilk 5 sətir, boşlar, təkrarlar, mətn sütunlarının unikal dəyərləri
def umumi_yoxlama(df, ad):
    print(f"\n--- {ad}: {df.shape[0]} sətir, {df.shape[1]} sütun")
    print("\nSütun tipləri (df.dtypes):")
    print(df.dtypes.to_string())
    print("\nHər sütunda Python dəyər tipləri (eyni sütunda mətn + rəqəm qarışığı varmı):")
    for sutun in df.columns:
        print(f"  {sutun}: {df[sutun].map(lambda v: type(v).__name__).value_counts().to_dict()}")
    print("\nİlk 5 sətir:")
    print(df.head().to_string())
    print("\nHər sütunda boş dəyər sayı (NaN + 'boş' mənalı mətnlər: '', '-', 'N/A', 'null' ...):")
    for sutun in df.columns:
        nan_sayi = df[sutun].isna().sum()
        metn_bos = df[sutun].isin(BOS_METNLER)
        detal = df.loc[metn_bos, sutun].map(repr).value_counts().to_dict()
        print(f"  {sutun}: NaN {nan_sayi}, boş mətn {metn_bos.sum()} {detal if detal else ''}")
    print(f"\nTam təkrar sətir sayı: {df.duplicated().sum()}")
    for sutun in df.columns:
        # Rəqəm olmayan hər sütun (pandas 3-də mətn tipi 'str', köhnələrdə 'object' olur)
        if not pd.api.types.is_numeric_dtype(df[sutun]):
            unikal = df[sutun].map(repr).value_counts()
            if len(unikal) <= 40:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (hamısı, repr ilə: boşluqlar görünsün):")
                print(unikal.to_string())
            else:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (ən çox 10 + forma nümunələri):")
                print(unikal.head(10).to_string())
                formalari_goster(df[sutun], 10)


# Mağaza kodunu standart formaya sal: rəqəmi götür -> 'BE-' + 3 rəqəm. Məs. ' be_143 ' -> 'BE-143', 305 -> 'BE-305'
def magaza_kodu_std(deyer):
    reqemler = re.sub(r"\D", "", str(deyer))
    if reqemler == "":
        return None
    return f"BE-{int(reqemler):03d}"


assert magaza_kodu_std("BE - 203") == "BE-203"
assert magaza_kodu_std("be-143") == "BE-143"
assert magaza_kodu_std("BE_308") == "BE-308"
assert magaza_kodu_std(305) == "BE-305"
assert magaza_kodu_std("BE-116 ") == "BE-116"


# Məhsul kodunu standart formaya sal: mətnə çevir, kənar boşluqları, öndəki ' işarəsini və 'Kod:' sözünü at.
# Hərf ölçüsü SAXLANILIR (dəyişmirik), çünki kodlarda kiçik 'k' kimi hərflər var.
def mehsul_kodu_std(deyer):
    metn = str(deyer).strip()
    metn = metn.lstrip("'")
    metn = re.sub(r"^[Kk][Oo][Dd]\s*:\s*", "", metn)
    return metn.strip()


assert mehsul_kodu_std(" 'MKGR3RU/A ") == "MKGR3RU/A"
assert mehsul_kodu_std("Kod: A032 2/32GB BLUE") == "A032 2/32GB BLUE"
assert mehsul_kodu_std(8027785070464) == "8027785070464"
assert mehsul_kodu_std("2110008700000000600001k") == "2110008700000000600001k"


# Mətni müqayisə üçün sadələşdir: kənar boşluq, çoxlu boşluq -> 1, BÖYÜK hərf.
# upper() istifadə edirik, lower() yox: Azərbaycan 'İ' hərfi lower()-də 'i̇' (gizli nöqtə ilə) olur.
def sade(seriya):
    return seriya.astype(str).str.strip().str.replace(r"\s+", " ", regex=True).str.upper()


assert sade(pd.Series(["  Small Home  Appliances "]))[0] == "SMALL HOME APPLIANCES"

# ==================================================================================================
# 0. BÜTÜN EXCEL FAYLLARI VƏ VƏRƏQLƏR (openpyxl read_only — tez, datanı yükləmədən)
# ==================================================================================================
basliq("0. FAYLLAR VƏ VƏRƏQLƏR")
for yol in sorted(glob.glob(XAM + "*")):
    print(f"\n{yol.split('/')[-1]}")
    if yol.endswith(".xlsx"):
        kitab = openpyxl.load_workbook(yol, read_only=True)
        for vereq in kitab.worksheets:
            print(f"  vərəq '{vereq.title}': max_row {vereq.max_row}, max_column {vereq.max_column}, vəziyyət {vereq.sheet_state}")
        kitab.close()

# ==================================================================================================
# 1. SATIŞLAR — 2024 və 2025 (hər fayl BİR dəfə oxunur)
# ==================================================================================================
basliq("1. SATIŞLAR (2024 Satışlar.xlsx + 2025 Satışlar.xlsx)")
illik = {}
for il in [2024, 2025]:
    yol = XAM + f"{il} Satışlar.xlsx"
    print(f"\n{yol}: vərəqlər {pd.ExcelFile(yol).sheet_names}")
    # keep_default_na=False: boş xana '' olaraq qalır, 'N/A' kimi mətnlər NaN-a çevrilmir
    illik[il] = pd.read_excel(yol, keep_default_na=False)
    print(f"  oxundu: {illik[il].shape[0]} sətir, {illik[il].shape[1]} sütun")

print("\n2024 və 2025 sütunları eynidirmi (ad və sıra)?", list(illik[2024].columns) == list(illik[2025].columns))
print("Sütunlar:", list(illik[2024].columns))
print("Tiplər fərqlənən sütunlar:")
for sutun in illik[2024].columns:
    if illik[2024][sutun].dtype != illik[2025][sutun].dtype:
        print(f"  {sutun}: 2024 {illik[2024][sutun].dtype}, 2025 {illik[2025][sutun].dtype}")

for il in [2024, 2025]:
    umumi_yoxlama(illik[il], f"Satış {il}")

# Birləşdir (yalnız yoxlama üçün) + İl sütunu
satis = pd.concat([illik[2024].assign(Fayl_ili=2024), illik[2025].assign(Fayl_ili=2025)], ignore_index=True)
print(f"\nBİRLƏŞDİRİLMİŞ: {len(satis)} sətir")

# --- Tarix
basliq("1a. Satış tarixi")
formalari_goster(satis["Satış tarixi"])
tarix = pd.to_datetime(satis["Satış tarixi"], format="%d.%m.%Y", errors="coerce")
print(f"dd.MM.yyyy kimi oxuna bilməyən: {tarix.isna().sum()}")
print(f"Tarix aralığı: {tarix.min().date()} — {tarix.max().date()}")
print(f"Tarixin ili fayl ilindən fərqli olan sətir: {(tarix.dt.year != satis['Fayl_ili']).sum()}")
print(f"Satış olan gün sayı: 2024 {tarix[satis['Fayl_ili'] == 2024].nunique()}, 2025 {tarix[satis['Fayl_ili'] == 2025].nunique()}")
print("Aylara görə sətir sayı (il × ay):")
print(pd.crosstab(tarix.dt.month, satis["Fayl_ili"]).to_string())

# --- İnvoys və sənəd nömrəsi
basliq("1b. İnvoys nömrəsi və Sənəd nömrəsi")
print(f"İnvoys nömrəsi unikal: {satis['İnvoys nömrəsi'].nunique()} / {len(satis)} sətir")
print(f"2024 və 2025 arasında ortaq invoys: {len(set(illik[2024]['İnvoys nömrəsi']) & set(illik[2025]['İnvoys nömrəsi']))}")
print(f"Sənəd (çek) nömrəsi unikal: {satis['Sənəd nömrəsi'].nunique()}")
print(f"2024 və 2025 arasında ortaq sənəd: {len(set(illik[2024]['Sənəd nömrəsi']) & set(illik[2025]['Sənəd nömrəsi']))}")
formalari_goster(satis["Sənəd nömrəsi"])
print(f"Sənəd nömrəsinin ilk 6 simvolu = Mağaza kodu olan sətir: {(satis['Sənəd nömrəsi'].str[:6] == satis['Mağaza kodu']).sum()}")
print("'BE-' ilə başlamayan sənədlər:")
print(satis.loc[~satis["Sənəd nömrəsi"].str.startswith("BE-"), ["Fayl_ili", "Sənəd nömrəsi", "Mağaza kodu", "Hereketin adı", "Gross_sales"]].to_string())

# --- Satış / Qaytarma
basliq("1c. Hereketin adı (Sales / Return) və işarələr")
gross = pd.to_numeric(satis["Gross_sales"])
miqdar = pd.to_numeric(satis["Satış Miqdar"])
print(pd.crosstab(satis["Hereketin adı"], satis["Fayl_ili"]).to_string())
print("\nHereketin adı × Miqdarın işarəsi:")
print(pd.crosstab(satis["Hereketin adı"], miqdar.apply(lambda x: "mənfi" if x < 0 else ("0" if x == 0 else "müsbət"))).to_string())
print("\nHereketin adı × Gross_sales işarəsi:")
print(pd.crosstab(satis["Hereketin adı"], gross.apply(lambda x: "mənfi" if x < 0 else ("0" if x == 0 else "müsbət"))).to_string())
print("\nHereketin adı × Sənəd nömrəsi 'RT' ilə bitir:")
print(pd.crosstab(satis["Hereketin adı"], satis["Sənəd nömrəsi"].str.endswith("RT")).to_string())

# --- Miqdar və məbləğ
basliq("1d. Satış Miqdar, Gross_sales, endirimlər, maya dəyəri, bonus")
print("Miqdar bölgüsü:")
print(miqdar.value_counts().sort_index().to_string())
print("\nGross_sales statistikası:")
print(gross.describe(percentiles=[0.001, 0.01, 0.5, 0.99, 0.999]).to_string())
print(f"Gross_sales = 0: {(gross == 0).sum()} (Sales: {((gross == 0) & (satis['Hereketin adı'] == 'Sales')).sum()})")
print("Gross_sales = 0 olan Sales sətirlərində ən çox rast gəlinən 8 məhsul kodu:")
print(satis.loc[(gross == 0) & (satis["Hereketin adı"] == "Sales"), "Mehsulı kodu"].value_counts().head(8).to_string())
print("Ən böyük 5 Gross_sales:")
print(satis.loc[gross.nlargest(5).index, ["Satış tarixi", "Mehsulı kodu", "Satış Miqdar", "Gross_sales", "Mağaza kodu"]].to_string())
print("Miqdarı > 1 olan nümunə (Gross_sales sətrin cəmidir, vahid qiymət deyil?):")
print(satis.loc[miqdar > 1, ["Mehsulı kodu", "Satış Miqdar", "Gross_sales", "Maya dəyəri"]].head(5).to_string())

endirim_sutunlari = ["Endirim1", "Endirim2", "Endirim3", "Endirim4", "Endirim5", "Endirim6"]
endirim_cemi = pd.Series(0.0, index=satis.index)
for sutun in endirim_sutunlari:
    e = pd.to_numeric(satis[sutun])
    endirim_cemi = endirim_cemi + e
    print(f"{sutun}: sıfırdan fərqli {(e != 0).sum()}, mənfi {(e < 0).sum()} (Return-da: {((e < 0) & (satis['Hereketin adı'] == 'Return')).sum()}), cəm {e.sum():,.2f}, max {e.max()}")
xalis = gross - endirim_cemi
print(f"Endirim > Gross_sales olan Sales sətri: {((endirim_cemi > gross) & (satis['Hereketin adı'] == 'Sales')).sum()}")
maya = pd.to_numeric(satis["Maya dəyəri"])
print(f"Maya dəyəri: mənfi {(maya < 0).sum()} (Return sətirlərində: {((maya < 0) & (satis['Hereketin adı'] == 'Return')).sum()}), sıfır {(maya == 0).sum()}")
bonus_bos = satis["Satıcı bonus"].astype(str) == ""
print(f"Satıcı bonus boş ('') sətir: {bonus_bos.sum()} (2024: {(bonus_bos & (satis['Fayl_ili'] == 2024)).sum()}, 2025: {(bonus_bos & (satis['Fayl_ili'] == 2025)).sum()})")

print("\nİllər üzrə cəmlər (AZN):")
cem = pd.DataFrame({
    "Il": satis["Fayl_ili"], "Hereket": satis["Hereketin adı"], "Gross_sales": gross,
    "Endirim cəmi": endirim_cemi, "Xalis (Gross - endirim)": xalis, "Miqdar": miqdar, "Maya": maya,
})
print(cem.groupby("Il")[["Gross_sales", "Endirim cəmi", "Xalis (Gross - endirim)", "Miqdar", "Maya"]].sum().round(2).to_string())
print("\nİl × Hereket üzrə cəmlər:")
print(cem.groupby(["Il", "Hereket"])[["Gross_sales", "Xalis (Gross - endirim)", "Miqdar"]].sum().round(2).to_string())
print(f"\nÜmumi: Gross {gross.sum():,.2f}, endirim {endirim_cemi.sum():,.2f}, xalis {xalis.sum():,.2f}, miqdar {miqdar.sum()}")

# --- Ödəmə tipi
basliq("1e. Ödəmə tipi")
print(pd.crosstab(satis["Ödəmə tipi"].map(repr), satis["Fayl_ili"]).to_string())
print("\nBoş ödəmə tipi × Hereketin adı:")
print(pd.crosstab(satis["Ödəmə tipi"] == "", satis["Hereketin adı"]).to_string())

# --- Məhsul kodu (satışda)
basliq("1f. Mehsulı kodu (satışda)")
satis_kod = satis["Mehsulı kodu"]
print(f"unikal: {satis_kod.nunique()}, boş '': {(satis_kod.astype(str) == '').sum()}")
print(satis.loc[satis_kod.astype(str) == "", ["Fayl_ili", "Satış tarixi", "Mağaza kodu", "Gross_sales", "Hereketin adı"]].to_string())
formalari_goster(satis_kod, 20)
print(f"Kənar boşluqlu: {(satis_kod.astype(str) != satis_kod.astype(str).str.strip()).sum()}")
print(f"İçində kiçik hərf olan: sətir {satis_kod.astype(str).str.contains('[a-zəıöüğşç]').sum()}, unikal {satis_kod[satis_kod.astype(str).str.contains('[a-zəıöüğşç]')].nunique()}")
print(f"İçində boşluq olan: {satis_kod.astype(str).str.contains(' ').sum()}")
print(f"Yalnız rəqəmdən ibarət (mətn kimi saxlanıb): sətir {satis_kod.astype(str).str.fullmatch(r'\d+').sum()}, 0 ilə başlayan unikal: {satis_kod[satis_kod.astype(str).str.fullmatch(r'0\d+')].nunique()}")

# --- Mağaza kodu (satışda)
basliq("1g. Mağaza kodu (satışda)")
formalari_goster(satis["Mağaza kodu"])
print(pd.crosstab(satis["Mağaza kodu"], satis["Fayl_ili"]).to_string())
print(f"Unikal: 2024 {illik[2024]['Mağaza kodu'].nunique()}, 2025 {illik[2025]['Mağaza kodu'].nunique()}, cəmi {satis['Mağaza kodu'].nunique()}")
print(f"Yalnız 2025-də olan: {sorted(set(illik[2025]['Mağaza kodu']) - set(illik[2024]['Mağaza kodu']))}")
print(f"Yalnız 2024-də olan: {sorted(set(illik[2024]['Mağaza kodu']) - set(illik[2025]['Mağaza kodu']))}")

# --- Müştəri kodu
basliq("1h. Müştəri kodu (modeldə ölçü cədvəli yoxdur, yalnız məlumat üçün)")
formalari_goster(satis["Müştəri kodu"], 15)
print(f"Sırf hərf olan kodlar: {satis.loc[satis['Müştəri kodu'].astype(str).str.fullmatch('[A-Za-z]+'), 'Müştəri kodu'].value_counts().to_dict()}")

# --- Təkrarlar
basliq("1i. Təkrarlar")
print(f"Tam təkrar sətir (bütün sütunlar): {satis.duplicated().sum()}")
sutunlar_invoyssuz = [s for s in illik[2024].columns if s != "İnvoys nömrəsi"]
yarim_tekrar = satis[satis.duplicated(sutunlar_invoyssuz + ["Fayl_ili"], keep=False)]
qruplar = yarim_tekrar.groupby(sutunlar_invoyssuz)
print(f"İnvoys nömrəsindən BAŞQA hər şeyi eyni olan: {len(yarim_tekrar)} sətir, {qruplar.ngroups} qrup, 'artıq' sətir {len(yarim_tekrar) - qruplar.ngroups}")
print(f"  Hereketin adı üzrə: {yarim_tekrar['Hereketin adı'].value_counts().to_dict()}")
ferq = qruplar["İnvoys nömrəsi"].agg(lambda s: s.max() - s.min())
print(f"  Qrup daxilində invoys nömrələri fərqi: median {ferq.median()}, 1 olan qrup {(ferq == 1).sum()}, max {ferq.max()}")
print("  Nümunə:")
print(yarim_tekrar.sort_values(sutunlar_invoyssuz + ["İnvoys nömrəsi"]).head(4)[["İnvoys nömrəsi", "Satış tarixi", "Sənəd nömrəsi", "Mehsulı kodu", "Gross_sales", "Satış Miqdar"]].to_string())

# ==================================================================================================
# 2. MAĞAZA MAP
# ==================================================================================================
basliq("2. Magaza_map.xlsx")
yol = XAM + "Magaza_map.xlsx"
print(f"vərəqlər: {pd.ExcelFile(yol).sheet_names}")
mag = pd.read_excel(yol, keep_default_na=False)
umumi_yoxlama(mag, "Mağazalar")
print("\nBütün sətirlər (repr ilə):")
for indeks, setir in mag.iterrows():
    print(f"  {indeks + 2:>3}: {setir['Mağaza adı']!r:45} {setir['Mağaza kodu']!r}")
print("\nMağaza kodu formaları:")
formalari_goster(mag["Mağaza kodu"])
mag["Kod std"] = mag["Mağaza kodu"].map(magaza_kodu_std)
print(f"Standart kod unikal: {mag['Kod std'].nunique()} (sətir {len(mag)}), standartlaşmayan: {mag['Kod std'].isna().sum()}")
print("Təkrarlanan standart kodlar və adları:")
for kod, qrup in mag[mag["Kod std"].duplicated(keep=False)].groupby("Kod std"):
    print(f"  {kod}: {qrup['Mağaza adı'].map(repr).tolist()} / xam kodlar {qrup['Mağaza kodu'].map(repr).tolist()}")
adlar = mag["Mağaza adı"].astype(str)
print(f"Kənar boşluqlu ad: {(adlar != adlar.str.strip()).sum()}, içində 2+ boşluq: {adlar.str.contains('  ').sum()}")
print(f"Tam BÖYÜK hərfli ad: {(adlar == adlar.str.upper()).sum()}, kiçik hərflə başlayan: {adlar.str.match('[a-zəıöüğşç]').sum()}")
print(f"'Ekspress' sözlü: {sade(adlar).str.contains('EKSPRESS').sum()}, 'Online/Onlayn' sözlü: {sade(adlar).str.contains('ONLINE|ONLAYN').sum()}")
print("Standart kodun ilk rəqəmi üzrə (1xx / 2xx / 3xx):")
print(mag.drop_duplicates("Kod std")["Kod std"].str[3].value_counts().sort_index().to_string())

# ==================================================================================================
# 3. MƏHSULLAR
# ==================================================================================================
basliq("3. Mehsullar.xlsx")
yol = XAM + "Mehsullar.xlsx"
print(f"vərəqlər: {pd.ExcelFile(yol).sheet_names}")
# Başlıqsız oxuyuruq: başlıq 1-ci sətirdə deyil
mehsul_xam = pd.read_excel(yol, header=None, keep_default_na=False)
basliq_setri = mehsul_xam.index[mehsul_xam[0] == "Brand"][0]
print(f"Başlıq sətri Excel-də {basliq_setri + 1}-ci sətirdir; üstündəki sətirlər: {mehsul_xam.iloc[:basliq_setri].values.tolist()}")
print(f"Ortada təkrarlanan başlıq sətri ('Brand'): {(mehsul_xam[0] == 'Brand').sum() - 1}")
meh = mehsul_xam.iloc[basliq_setri + 1:].copy()
meh.columns = list(mehsul_xam.iloc[basliq_setri])
meh = meh.reset_index(drop=True)
print("Son 3 sətir:")
print(meh.tail(3).to_string())
umumi_yoxlama(meh, "Məhsullar (başlıqdan sonra, xam)")

kod_metn = meh["Mehsulı kodu"].astype(str)
tam_bos = (meh["Brand"].astype(str) == "") & (meh["Kateqoriya (ad1 / ad2 / ad3)"].astype(str) == "") & (kod_metn == "")
yekun = meh["Brand"].astype(str).str.startswith("Cəmi")
print(f"\nTam boş sətir: {tam_bos.sum()}")
print(f"Yekun sətri: {yekun.sum()} -> {meh.loc[yekun, 'Brand'].tolist()}")
kodsuz = (kod_metn == "") & ~tam_bos & ~yekun
print(f"Kodu boş, amma başqa xanası dolu sətir: {kodsuz.sum()}")
print(meh[kodsuz].to_string())
meh = meh[~tam_bos & ~yekun].copy()
print(f"Data sətri (boş və yekun atılandan sonra): {len(meh)}")

# --- Məhsul kodu
basliq("3a. Məhsul kodu (kataloqda)")
kod = meh["Mehsulı kodu"]
print(f"Dəyər tipləri: {kod.map(lambda v: type(v).__name__).value_counts().to_dict()}")
reqem_kod = kod[kod.map(lambda v: isinstance(v, (int, float)))]
print(f"Rəqəm kimi saxlanan kodların uzunluğu (simvol): {reqem_kod.astype(str).str.len().value_counts().sort_index().to_dict()}")
kod_metn = kod.astype(str)
print(f"Kənar boşluqlu: {(kod_metn != kod_metn.str.strip()).sum()} nümunə {kod_metn[kod_metn != kod_metn.str.strip()].map(repr).head(5).tolist()}")
print(f"Öndə ' (apostrof) olan: {kod_metn.str.strip().str.startswith(chr(39)).sum()} nümunə {kod_metn[kod_metn.str.strip().str.startswith(chr(39))].head(5).tolist()}")
kod_onek = kod_metn.str.strip().str.contains(r"^[Kk][Oo][Dd]\s*:")
print(f"Öndə 'Kod:' olan: {kod_onek.sum()} nümunə {kod_metn[kod_onek].head(5).tolist()}")
print(f"İçində kiçik hərf olan: {kod_metn.str.contains('[a-zəıöüğşç]').sum()}")
meh["Kod std"] = kod.map(mehsul_kodu_std)
print("Standart koddan sonra formalar:")
formalari_goster(meh["Kod std"], 15)
print(f"\nTəkrar kod: xam (tip nəzərə alınmaqla) {kod.duplicated().sum()}, mətn kimi {kod_metn.duplicated().sum()}, "
      f"standartdan sonra {meh['Kod std'].duplicated().sum()}, standart + BÖYÜK hərf {meh['Kod std'].str.upper().duplicated().sum()}")
print(f"Tam təkrar sətir (3 xam sütun eyni): {meh[['Brand', 'Kateqoriya (ad1 / ad2 / ad3)', 'Mehsulı kodu']].duplicated().sum()}")
print(f"Unikal standart kod: {meh['Kod std'].nunique()}")
# Yalnız hərf ölçüsü ilə fərqlənən iki FƏRQLİ kod varmı? (Power BI əlaqələri hərf ölçüsünü fərqləndirmir)
unikal_kodlar = pd.Series(meh["Kod std"].unique())
print(f"Yalnız hərf ölçüsü ilə fərqlənən fərqli kod cütü: {unikal_kodlar.str.upper().duplicated().sum()}")

# Təkrar kodlarda brend/kateqoriya ziddiyyəti (sadələşdirdikdən sonra fərqlənirmi)
meh["Brend sade"] = sade(meh["Brand"])
meh["Kat sade"] = sade(meh["Kateqoriya (ad1 / ad2 / ad3)"].astype(str).str.replace(r"\s*/\s*", " / ", regex=True))
tekrar = meh[meh["Kod std"].duplicated(keep=False)]
ziddiyyet = tekrar.groupby("Kod std").agg(brend=("Brend sade", "nunique"), kat=("Kat sade", "nunique"), say=("Kod std", "size"))
print(f"Təkrar kodlu sətir: {len(tekrar)}, unikal təkrar kod: {len(ziddiyyet)}, maks təkrar: {ziddiyyet['say'].max()}")
print(f"  sadələşdirdikdən sonra fərqli BREND olan kod: {(ziddiyyet['brend'] > 1).sum()}, fərqli KATEQORİYA olan kod: {(ziddiyyet['kat'] > 1).sum()}")
# Daha dərin sadələşdirmə: '&' = 'AND', brendsiz yazılışlar bir qrup, gizli nöqtə (U+0307) silinir
meh["Brend dərin"] = meh["Brend sade"].str.replace("\u0307", "", regex=False)
meh.loc[meh["Brend dərin"].str.contains(r"^(?:|-|N/?A|NO ?BRAND(?: NAME)?|BRENDSIZ|BRENDSİZ|NONAME|YOXDUR|NAMƏLUM)$"), "Brend dərin"] = "BRENDSİZ"
meh["Kat dərin"] = meh["Kat sade"].str.replace(" & ", " AND ", regex=False)
tekrar = meh[meh["Kod std"].duplicated(keep=False)]
ziddiyyet2 = tekrar.groupby("Kod std").agg(brend=("Brend dərin", "nunique"), kat=("Kat dərin", "nunique"))
print(f"  dərin sadələşdirmədən sonra (&=AND, brendsizlər bir qrup, gizli nöqtə silinib): fərqli BREND {(ziddiyyet2['brend'] > 1).sum()}, fərqli KATEQORİYA {(ziddiyyet2['kat'] > 1).sum()}")
for kod_nm in ziddiyyet2[(ziddiyyet2["brend"] > 1) | (ziddiyyet2["kat"] > 1)].index:
    print(f"  hələ də ziddiyyətli {kod_nm!r}: {meh.loc[meh['Kod std'] == kod_nm, 'Brand'].map(repr).tolist()}")
for kod_nm in ziddiyyet[(ziddiyyet["brend"] > 1) | (ziddiyyet["kat"] > 1)].index[:6]:
    print(f"  nümunə {kod_nm!r}:")
    print(meh.loc[meh["Kod std"] == kod_nm, ["Brand", "Kateqoriya (ad1 / ad2 / ad3)", "Mehsulı kodu"]].to_string())

# --- Brend
basliq("3b. Brand")
brend = meh["Brand"].astype(str)
print(f"Xam unikal: {brend.nunique()}, kənar boşluqlu: {(brend != brend.str.strip()).sum()}, boş '': {(brend == '').sum()}")
print(f"Sadələşdirdikdən sonra (trim + boşluq + BÖYÜK hərf) unikal: {meh['Brend sade'].nunique()}")
brend_qrup = brend.str.strip().groupby(meh["Brend sade"]).agg(lambda s: sorted(set(s)))
print(f"Birdən çox yazılışı olan brend: {(brend_qrup.map(len) > 1).sum()}")
print(brend_qrup[brend_qrup.map(len) > 1].head(15).to_string())
print("Brendsiz mənalı dəyərlər:")
brendsiz_sablon = r"^(?:|-|N/?A|NO ?BRAND(?: NAME)?|BRENDSIZ|BRENDSİZ|NONAME|YOXDUR|NAMƏLUM)$"
print(brend[meh["Brend sade"].str.contains(brendsiz_sablon)].map(repr).value_counts().to_string())
print(f"Cəmi brendsiz sətir: {meh['Brend sade'].str.contains(brendsiz_sablon).sum()}")

# --- Kateqoriya yolu
basliq("3c. Kateqoriya (ad1 / ad2 / ad3)")
kat = meh["Kateqoriya (ad1 / ad2 / ad3)"].astype(str)
print(f"Xam unikal: {kat.nunique()}, boş: {(kat == '').sum()}")
print(f"'/' sayı bölgüsü: {kat.str.count('/').value_counts().sort_index().to_dict()}")
print("2-dən fərqli '/' olanlar:")
print(kat[kat.str.count("/") != 2].value_counts().head(10).to_string())
print(f"'/' ətrafında boşluq olmayan (məs. 'A/B/C'): {kat.str.contains(r'\S/\S').sum()} (Porcelain/Ceramics daxil)")
print(f"İçində 2+ boşluq olan: {kat.str.contains('  ').sum()}")
# Soldan ilk 2 '/' üzrə 3 hissəyə böl (3-cü hissədə '/' qala bilər: 'Porcelain/Ceramics')
hisseler = kat.str.split("/", n=2, expand=True)
for i in range(3):
    xam_hisse = hisseler[i].fillna("").str.strip()
    sade_hisse = sade(xam_hisse)
    print(f"\nSəviyyə {i + 1}: xam unikal {xam_hisse.nunique()}, sadələşdirdikdən sonra unikal {sade_hisse.nunique()}")
    print(f"  + '&' = 'AND' saydıqda unikal: {sade_hisse.str.replace(' & ', ' AND ', regex=False).nunique()}")
    if i == 0:
        print(xam_hisse.groupby(sade_hisse).agg(["size", lambda s: sorted(set(s))]).to_string())
    else:
        print(sade_hisse.value_counts().head(12).to_string())

# ==================================================================================================
# 4. ÖDƏMƏ TİPİ MAP
# ==================================================================================================
basliq("4. Odeme tipi map.xlsx")
yol = XAM + "Odeme tipi map.xlsx"
print(f"vərəqlər: {pd.ExcelFile(yol).sheet_names}")
odeme = pd.read_excel(yol, keep_default_na=False)
umumi_yoxlama(odeme, "Ödəmə tipi map")

# ==================================================================================================
# 5. AÇAR UYĞUNLUĞU
# ==================================================================================================
basliq("5. AÇAR SÜTUNLARIN UYĞUNLUĞU (satış -> ölçü cədvəlləri)")
umumi_gross = gross.sum()
print(f"Satış: {len(satis)} sətir, Gross_sales cəmi {umumi_gross:,.0f} AZN\n")


def uygunluq(ad, satis_acar, olcu_acarlari):
    tapilmir = ~satis_acar.isin(set(olcu_acarlari))
    mebleg = gross[tapilmir].sum()
    print(f"{ad:65} tapılmayan sətir {tapilmir.sum():>7} ({tapilmir.mean() * 100:5.2f}%), "
          f"unikal kod {satis_acar[tapilmir].nunique():>5}, Gross_sales {mebleg:>14,.0f} AZN ({mebleg / umumi_gross * 100:.2f}%)")
    return tapilmir


print("### Mağaza: Satış[Mağaza kodu] -> Magaza_map[Mağaza kodu]")
uygunluq("xam (olduğu kimi)", satis["Mağaza kodu"], mag["Mağaza kodu"])
uygunluq("xam, kənar boşluqlar silinəndə (Trim)", satis["Mağaza kodu"], mag["Mağaza kodu"].astype(str).str.strip())
satis["Mağaza std"] = satis["Mağaza kodu"].map(magaza_kodu_std)
mag_tapilmir = uygunluq("hər iki tərəf standart 'BE-999'", satis["Mağaza std"], mag["Kod std"])
print(f"  satışda olub map-də olmayan kodlar: {sorted(set(satis['Mağaza std']) - set(mag['Kod std']))}")
print(f"  map-də olub satışı olmayan kodlar: {sorted(set(mag['Kod std']) - set(satis['Mağaza std']))}")

print("\n### Məhsul: Satış[Mehsulı kodu] -> Mehsullar[Mehsulı kodu]")
# Power Query-də tip fərqi: rəqəm 8027785070464 mətn '8027785070464'-ə bərabər deyil
uygunluq("xam (tip nəzərə alınır: rəqəm != mətn)", satis["Mehsulı kodu"], meh["Mehsulı kodu"])
uygunluq("hamısı mətnə çevrilib", satis["Mehsulı kodu"].astype(str), meh["Mehsulı kodu"].astype(str))
uygunluq("mətn + Trim", satis["Mehsulı kodu"].astype(str).str.strip(), meh["Mehsulı kodu"].astype(str).str.strip())
uygunluq("mətn + Trim + öndəki ' silinib",
         satis["Mehsulı kodu"].astype(str).str.strip(), meh["Mehsulı kodu"].astype(str).str.strip().str.lstrip("'"))
satis["Məhsul std"] = satis["Mehsulı kodu"].map(mehsul_kodu_std)
meh_tapilmir = uygunluq("tam standart (mətn + Trim + ' + 'Kod:' silinib)", satis["Məhsul std"], meh["Kod std"])
# Diqqət: boş kod ('') kataloqdakı 'naməlum' sətrinin boş kodu ilə "uyğun gəlir" — bu, real uyğunluq deyil
print(f"  satışda kodu boş ('') sətir: {(satis['Məhsul std'] == '').sum()}, Gross_sales {gross[satis['Məhsul std'] == ''].sum()} AZN; "
      f"kataloqda kodu boş sətir: {(meh['Kod std'] == '').sum()} (brend {meh.loc[meh['Kod std'] == '', 'Brand'].tolist()})")
meh_tapilmir = meh_tapilmir | (satis["Məhsul std"] == "")
print(f"  boş kodu 'tapılmayan' saydıqda: {meh_tapilmir.sum()} sətir, {gross[meh_tapilmir].sum()} AZN")
uygunluq("tam standart + BÖYÜK hərf (yoxlama)", satis["Məhsul std"].str.upper(), meh["Kod std"].str.upper())
print(f"  tam standartdan sonra tapılmayan kodlar: {satis.loc[meh_tapilmir, 'Məhsul std'].value_counts().to_dict()}")
print(f"  kataloqda olub heç satılmayan unikal kod: {len(set(meh['Kod std']) - set(satis['Məhsul std']))} / {meh['Kod std'].nunique()} (boş kod daxil)")

print("\n### Ödəmə tipi: Satış[Ödəmə tipi] -> Odeme tipi map[Ödəmə tipi]")
uygunluq("xam", satis["Ödəmə tipi"], odeme["Ödəmə tipi"])
uygunluq("Trim (hər iki tərəf)", satis["Ödəmə tipi"].astype(str).str.strip(), odeme["Ödəmə tipi"].astype(str).str.strip())

print("\n### Hər iki açar (mağaza VƏ ya məhsul) standartdan sonra")
print(f"Mağazaya və ya məhsula bağlanmayan sətir: {(mag_tapilmir | meh_tapilmir).sum()}")

print("\nKƏŞFİYYAT BİTDİ. Xam fayllara heç nə yazılmadı.")
