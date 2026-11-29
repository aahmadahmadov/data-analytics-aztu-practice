# 01_kesfiyyat.py — TexnoModa xam datasını DƏYİŞMƏDƏN tanımaq (yalnız oxuyur, heç nə yazmır)
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/3_TexnoModa/scripts/01_kesfiyyat.py
import json
import re

import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 200)

XAM = "3_TexnoModa_Onlayn_Magaza/"


# Dəyərin "formasını" qaytarır: rəqəm -> 9, böyük hərf -> A, kiçik hərf -> a. Məs. 'TM-0054' -> 'AA-9999'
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


assert forma("TM-0054") == "'AA-9999'"
assert forma("tm-54 ") == "'aa-99 '"
assert forma(None) == "<boş>"


def basliq(metn):
    print("\n" + "=" * 100)
    print(metn)
    print("=" * 100)


# Ümumi yoxlama: ölçü, tiplər, ilk 5 sətir, boşlar, təkrarlar, mətn sütunlarının unikal dəyərləri
def umumi_yoxlama(df, ad):
    print(f"\n--- {ad}: {df.shape[0]} sətir, {df.shape[1]} sütun")
    print("\nSütun tipləri (df.dtypes):")
    print(df.dtypes.to_string())
    print("\nİlk 5 sətir:")
    print(df.head().to_string())
    print("\nHər sütunda boş dəyər sayı:")
    print(df.isna().sum().to_string())
    print(f"\nTam təkrar sətir sayı: {df.duplicated().sum()}")
    for sutun in df.columns:
        # Rəqəm olmayan hər sütun (pandas 3-də mətn tipi 'str', köhnələrdə 'object' olur)
        if not pd.api.types.is_numeric_dtype(df[sutun]):
            unikal = df[sutun].map(repr).value_counts(dropna=False)
            if len(unikal) <= 40:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (hamısı, repr ilə: boşluqlar görünsün):")
                print(unikal.to_string())
            else:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (ən çox 10 + forma sayları):")
                print(unikal.head(10).to_string())
                print(df[sutun].map(forma).value_counts().head(15).to_string())


# Məhsul kodunu standart formaya sal: rəqəmi götür, 'TM-' + 4 rəqəm. Məs. ' tm-54 ' -> 'TM-0054'
def kodu_standartlasdir(deyer):
    if deyer is None or (isinstance(deyer, float) and pd.isna(deyer)):
        return None
    reqemler = re.sub(r"\D", "", str(deyer))
    if reqemler == "":
        return None
    return f"TM-{int(reqemler):04d}"


assert kodu_standartlasdir(" tm-54 ") == "TM-0054"
assert kodu_standartlasdir("TM0135") == "TM-0135"


# Tarixi oxu (yalnız yoxlamaq üçün): '45292' (Excel seriya nömrəsi) və ya '2024-01-01' (ISO)
def tarix_oxu(deyer):
    metn = str(deyer).strip()
    if re.fullmatch(r"\d{5}", metn):
        # Excel günləri 1899-12-30-dan sayır
        return pd.Timestamp("1899-12-30") + pd.Timedelta(days=int(metn))
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", metn):
        return pd.Timestamp(metn)
    return pd.NaT


assert tarix_oxu("45292") == pd.Timestamp("2024-01-01")
assert tarix_oxu("2024-01-01") == pd.Timestamp("2024-01-01")


# Endirimi paya çevir (yalnız yoxlamaq üçün): '10%' / '0.10' / '10' -> 0.10; '0' -> 0; '' / 'yoxdur' -> None
def endirim_pay(deyer):
    metn = str(deyer).strip()
    if metn in ("", "yoxdur"):
        return None
    reqem = float(metn.replace("%", ""))
    # 1-dən böyük rəqəm faizdir (5 = 5%), 1-dən kiçik isə artıq paydır (0.05 = 5%)
    if "%" in metn or reqem >= 1:
        return round(reqem / 100, 4)
    return reqem


assert endirim_pay("10%") == 0.10
assert endirim_pay("0.10") == 0.10
assert endirim_pay("10") == 0.10
assert endirim_pay("0") == 0
assert endirim_pay("yoxdur") is None


# Miqdarı rəqəmə çevir (yalnız yoxlamaq üçün): '1 ədəd' / '1.0' / '-1' -> rəqəm
def miqdar_reqem(deyer):
    return float(str(deyer).replace("ədəd", "").strip())


assert miqdar_reqem("2 ədəd") == 2
assert miqdar_reqem("1.0") == 1


# ==================================================================================================
# 1. SATIŞLAR — CSV
# ==================================================================================================
basliq("1. SATIŞLAR (Satislar_2024_2025.csv)")
CSV = XAM + "Satislar_2024_2025.csv"

# Kodlaşmanı yoxla: faylın bütün baytlarını UTF-8 kimi açmağa çalışırıq
with open(CSV, "rb") as f:
    baytlar = f.read()
print(f"Fayl ölçüsü: {len(baytlar)} bayt")
bom_varmi = baytlar[:3] == b"\xef\xbb\xbf"
print(f"BOM (UTF-8 imzası EF BB BF) varmı: {bom_varmi}")
try:
    baytlar.decode("utf-8")
    print("Kodlaşma: bütün fayl UTF-8 kimi xətasız oxunur")
except UnicodeDecodeError as xeta:
    print(f"UTF-8 xətası: {xeta}")
crlf_sayi = baytlar.count(b"\r\n")
lf_sayi = baytlar.count(b"\n")
print(f"Sətir sonu: CRLF (Windows) sayı = {crlf_sayi}, LF sayı = {lf_sayi}")

# Ayırıcını yoxla: başlıq sətrində hər namizəd simvolu sayırıq
basliq_setri = baytlar.decode("utf-8").split("\n")[0]
print(f"\nBaşlıq sətri: {basliq_setri}")
for simvol in [",", ";", "\t", "|"]:
    print(f"  {simvol!r} sayı başlıqda: {basliq_setri.count(simvol)}")
print("  Qeyd: '|' sütun adının içindədir: 'Müştəri (Ad | Cins | Yaş)'")

# Hamısını mətn kimi oxuyuruq (dtype=str), pandas heç nəyi özü çevirməsin
sat = pd.read_csv(CSV, dtype=str)
umumi_yoxlama(sat, "Satışlar (dtype=str, standart NA qaydası)")

# İkinci dəfə keep_default_na=False ilə oxuyuruq: indi 'N/A', 'null' kimi mətnlər boş sayılmır
sat_metn = pd.read_csv(CSV, dtype=str, keep_default_na=False)
print("\nMətn kimi yazılmış 'boş' dəyərlər (keep_default_na=False ilə):")
for sutun in sat_metn.columns:
    deyerler = sat_metn[sutun].str.strip()
    for soz in ["", "N/A", "NA", "n/a", "null", "NULL", "None", "nan", "NaN", "-", "yoxdur"]:
        say = (deyerler == soz).sum()
        if say > 0:
            print(f"  {sutun!r:35} {soz!r:10} {say}")

# Avtomatik tip təxmini: pandas özü oxusaydı hansı tipləri seçərdi
sat_avto = pd.read_csv(CSV)
print("\npandas-ın özü seçdiyi tiplər (dtype verilmədən):")
print(sat_avto.dtypes.to_string())

basliq("1a. Satışlar: açar (Sifariş No + Sətir) və sifariş daxili uyğunluq")
print(f"Unikal 'Sifariş No': {sat['Sifariş No'].nunique()}")
print(f"'Sifariş No' formaları:\n{sat['Sifariş No'].map(forma).value_counts().to_string()}")
acar_tekrar = sat.duplicated(subset=["Sifariş No", "Sətir"])
print(f"(Sifariş No, Sətir) cütü təkrarlanan ARTIQ sətir sayı: {acar_tekrar.sum()} (tam təkrar: {sat.duplicated().sum()})")
# Tam təkrarları atandan sonra açar unikal olurmu (yəni bütün açar təkrarları tam təkrardırmı)
sat_unik = sat.drop_duplicates().copy()
print(f"Tam təkrarlar atıldıqdan sonra sətir: {len(sat_unik)}, açar təkrarı qalır: {sat_unik.duplicated(subset=['Sifariş No', 'Sətir']).sum()}")
tekrar_sifaris = sat.loc[sat.duplicated(), "Sifariş No"]
print(f"Təkrar sətri olan sifariş sayı: {tekrar_sifaris.nunique()}, 2-dən çox nüsxəli sətir: {(sat.groupby(list(sat.columns)).size() > 2).sum()}")
nomreler = sat["Sifariş No"].str[3:].astype(int)
print(f"Sifariş nömrəsi aralığı: {nomreler.min()} … {nomreler.max()}, buraxılan nömrə sayı: {nomreler.max() - nomreler.nunique()}")
# Hər sifarişin sətirləri 1, 2, 3 ... ardıcıl gedirmi
# (təkrarlar atılmış data ilə yoxlayırıq, yoxsa təkrar sətir 'artıq sətir' kimi görünər)
setir_reqem = sat_unik["Sətir"].astype(int)
setir_max = setir_reqem.groupby(sat_unik["Sifariş No"]).max()
setir_say = setir_reqem.groupby(sat_unik["Sifariş No"]).count()
print(f"Sətir nömrəsi boşluqlu sifariş (max sətir != sətir sayı): {(setir_max != setir_say).sum()}")
print(f"Sifarişdə sətir sayı paylanması:\n{setir_say.value_counts().sort_index().to_string()}")

basliq("1b. Satışlar: Tarix")
sat["_tarix"] = sat["Tarix"].map(tarix_oxu)
print(f"Forma sayları:\n{sat['Tarix'].map(forma).value_counts().to_string()}")
print(f"Oxunmayan tarix: {sat['_tarix'].isna().sum()}")
print(f"Aralıq: {sat['_tarix'].min().date()} … {sat['_tarix'].max().date()}")
seriya = sat["Tarix"].str.fullmatch(r"\d{5}")
print(f"Seriya nömrəli sətirlərin aralığı: {sat.loc[seriya, '_tarix'].min().date()} … {sat.loc[seriya, '_tarix'].max().date()}")
print(f"İllər üzrə sətir sayı:\n{sat['_tarix'].dt.year.value_counts().sort_index().to_string()}")
print(f"Tarixi olmayan gün sayı (2024-01-01 … 2025-12-31 arası): "
      f"{len(pd.date_range('2024-01-01', '2025-12-31')) - sat['_tarix'].nunique()}")
# Eyni sifarişin sətirlərində tarix eynidirmi
print(f"Sətirləri fərqli tarixdə olan sifariş: {(sat.groupby('Sifariş No')['_tarix'].nunique() > 1).sum()}")

basliq("1c. Satışlar: Məhsul kodu")
print(f"Forma sayları (repr, boşluq görünür):\n{sat['Məhsul kodu'].map(lambda v: forma(v)).value_counts().to_string()}")
sat["_kod"] = sat["Məhsul kodu"].map(kodu_standartlasdir)
print(f"Xam unikal kod: {sat['Məhsul kodu'].nunique()}, standartlaşdırılmış unikal kod: {sat['_kod'].nunique()}")

basliq("1d. Satışlar: Miqdar, Vahid qiymət, Endirim")
print(f"Miqdar dəyərləri:\n{sat['Miqdar'].value_counts().to_string()}")
sat["_miqdar"] = sat["Miqdar"].map(miqdar_reqem)
print(f"Mənfi miqdar: {(sat['_miqdar'] < 0).sum()}, sıfır: {(sat['_miqdar'] == 0).sum()}")
print(f"Vahid qiymət formaları:\n{sat['Vahid qiymət'].map(forma).value_counts().to_string()}")
sat["_qiymet"] = pd.to_numeric(sat["Vahid qiymət"], errors="coerce")
print(f"Rəqəmə çevrilməyən qiymət: {sat['_qiymet'].isna().sum()}, <=0: {(sat['_qiymet'] <= 0).sum()}")
print(f"Qiymət aralığı: {sat['_qiymet'].min()} … {sat['_qiymet'].max()}")
# Eyni yoxlamalar təkrarlar atılmış data ilə (təmizləmədən sonra nə qalacağını görmək üçün)
unik = ~sat.duplicated(subset=list(sat_unik.columns))
print(f"Təkrarsız datada: mənfi miqdar {(unik & (sat['_miqdar'] < 0)).sum()}, qiymət = 0 {(unik & (sat['_qiymet'] == 0)).sum()}")
print(f"Qiyməti 0 olan sətirlərin məhsul sayı: {sat.loc[sat['_qiymet'] == 0, '_kod'].nunique()}, filial yazılışı: {sat.loc[sat['_qiymet'] == 0, 'Filial'].nunique()}")
print(f"Mənfi miqdarlı sətirlər üzrə Endirim/Filial nümunəsi:\n{sat.loc[sat['_miqdar'] < 0, ['Sifariş No', 'Sətir', 'Tarix', 'Filial', 'Məhsul kodu', 'Miqdar', 'Vahid qiymət']].head(5).to_string()}")
print(f"Endirim dəyərləri:\n{sat['Endirim'].map(repr).value_counts(dropna=False).to_string()}")
sat["_endirim"] = sat["Endirim"].fillna("").map(endirim_pay)
print(f"Endirim pay kimi (None = boş və ya 'yoxdur'):\n{sat['_endirim'].value_counts(dropna=False).sort_index().to_string()}")

basliq("1e. Satışlar: Filial, Ödəniş, Çatdırılma")
for sutun in ["Filial", "Ödəniş", "Çatdırılma"]:
    print(f"\n{sutun} (repr ilə):\n{sat[sutun].map(repr).value_counts(dropna=False).to_string()}")
print("\nFilial × Çatdırılma (boş = NaN):")
print(pd.crosstab(sat["Filial"], sat["Çatdırılma"].fillna("<boş>")).to_string())

basliq("1f. Satışlar: Müştəri (Ad | Cins | Yaş)")
mus = sat["Müştəri (Ad | Cins | Yaş)"]
print(f"'|' olmayan dəyərlər:\n{mus[~mus.str.contains('|', regex=False)].value_counts(dropna=False).to_string()}")
hisseler = mus.str.split("|", regex=False)
print(f"Hissə sayı paylanması:\n{hisseler.str.len().value_counts().to_string()}")
ad = hisseler.str[0]
cins = hisseler.str[1].str.strip()
yas = hisseler.str[2].str.strip()
print(f"Bütün dəyərin əvvəlində/sonunda artıq boşluq olan sətir: {(mus.str.strip() != mus).sum()}")
print(f"Adın əvvəlində boşluq olan sətir: {ad.str.startswith(' ').sum()}")
# Adın hərf ölçüsü: hamısı kiçik ('orucova fidan') və ya hamısı böyük ('NOVRUZOV SƏBUHİ') yazılanlar
ad_temiz = ad.str.strip()
print(f"Ad hamısı kiçik hərflə: {(ad_temiz == ad_temiz.str.lower()).sum()}, hamısı böyük hərflə: {(ad_temiz == ad_temiz.str.upper()).sum()}")
print(f"Cins dəyərləri:\n{cins.value_counts(dropna=False).to_string()}")
print(f"Yaş boş olan sətir ('|' var, yaş yox): {(yas == '').sum()}")
yas_reqem = pd.to_numeric(yas, errors="coerce")
print(f"Yaş aralığı: {yas_reqem.min()} … {yas_reqem.max()}")
print(f"Yaş <16 və ya >90: {((yas_reqem < 16) | (yas_reqem > 90)).sum()}")
print(f"Unikal müştəri adı (strip edilmiş; Qonaq daxil; hərf ölçüsü düzəldilməyib): {ad.str.strip().nunique()}")
ad_cins = ad.str.strip() + "|" + cins
yas_sayi = yas_reqem.groupby(ad_cins).nunique()
print(f"Eyni ad+cins, amma fərqli yaşda olan 'müştəri' sayı: {(yas_sayi > 1).sum()} / {len(yas_sayi)}")

# ==================================================================================================
# 2. MƏHSULLAR — Excel, 2 vərəq
# ==================================================================================================
basliq("2. MƏHSULLAR (Mehsullar.xlsx)")
MEH = XAM + "Mehsullar.xlsx"
vereqler = pd.ExcelFile(MEH).sheet_names
print(f"Vərəqlər: {vereqler}")
hisse_list = []
for vereq in vereqler:
    hisse = pd.read_excel(MEH, sheet_name=vereq)
    umumi_yoxlama(hisse, f"Mehsullar / {vereq}")
    hisse["_vereq"] = vereq
    hisse_list.append(hisse)
meh = pd.concat(hisse_list, ignore_index=True)
print(f"\nİki vərəq birlikdə: {len(meh)} sətir")
print(f"Vərəqlərin sütun adları eynidirmi: {list(hisse_list[0].columns) == list(hisse_list[1].columns)}")
print(f"Unikal Kod: {meh['Kod'].nunique()}, təkrarlanan Kod: {meh['Kod'].duplicated().sum()}")
print(f"Kod aralığı: {meh['Kod'].min()} … {meh['Kod'].max()}")
print(f"Təkrarlanan 'Məhsul adı' (fərqli kodla eyni ad): {meh['Məhsul adı'].duplicated(keep=False).sum()} sətir, "
      f"{meh.loc[meh['Məhsul adı'].duplicated(keep=False), 'Məhsul adı'].nunique()} ad")
print(meh[meh['Məhsul adı'].duplicated(keep=False)].sort_values("Məhsul adı").head(8).to_string())

# Kateqoriya yolu: neçə səviyyə var
seviyyeler = meh["Kateqoriya yolu"].str.split(" > ")
print(f"\nKateqoriya yolunda səviyyə sayı:\n{seviyyeler.str.len().value_counts().to_string()}")
print(f"Kateqoriya yolları (hamısı):\n{meh['Kateqoriya yolu'].value_counts().sort_index().to_string()}")

# Brend: hərf ölçüsü və addakı brendlə uyğunluq
print(f"\nBrend (repr):\n{meh['Brend'].map(repr).value_counts().to_string()}")
addaki_brend = meh["Məhsul adı"].str.split(" ").str[0]
iki_sozlu = meh["Məhsul adı"].str.startswith("Moda Line")
addaki_brend[iki_sozlu] = "Moda Line"
uygun_deyil = addaki_brend.str.lower() != meh["Brend"].str.strip().str.lower()
# Böyük hərfə çevirib 'İ' -> 'I' edirik ki, 'MODA LİNE' və 'Moda Line' eyni sayılsın
brend_std = meh["Brend"].str.strip().str.upper().str.replace("İ", "I")
print(f"Brend: xam yazılış {meh['Brend'].nunique()}, boşluq+hərf ölçüsü düzəldiləndən sonra {brend_std.nunique()}: {sorted(brend_std.unique())}")
print(f"Məhsul adındakı brend 'Brend' sütunu ilə üst-üstə düşmür: {uygun_deyil.sum()} / {len(meh)}")

# Maya dəyəri: mətn kimi 'AZN' yazılanlar
maya_metn = meh["Maya dəyəri"].astype(str)
print(f"\nMaya dəyəri formaları:\n{maya_metn.map(forma).value_counts().to_string()}")
print(f"'AZN' yazılan maya dəyəri: {maya_metn.str.contains('AZN').sum()}")
meh["_maya"] = pd.to_numeric(maya_metn.str.replace("AZN", "").str.strip(), errors="coerce")
meh["_siyahi"] = pd.to_numeric(meh["Siyahı qiyməti"], errors="coerce")
print(f"Rəqəmə çevrilməyən maya: {meh['_maya'].isna().sum()}, siyahı qiyməti: {meh['_siyahi'].isna().sum()}")
print(f"Maya >= Siyahı qiyməti (zərərlə satış): {(meh['_maya'] >= meh['_siyahi']).sum()}")
marja = 1 - meh["_maya"] / meh["_siyahi"]
print(f"Siyahı qiymətinə görə marja aralığı: {marja.min():.3f} … {marja.max():.3f}, median {marja.median():.3f}")

# ==================================================================================================
# 3. FİLİALLAR və 4. KAMPANİYALAR — Excel
# ==================================================================================================
basliq("3. FİLİALLAR (Filiallar.xlsx)")
FIL = XAM + "Filiallar.xlsx"
print(f"Vərəqlər: {pd.ExcelFile(FIL).sheet_names}")
fil = pd.read_excel(FIL)
umumi_yoxlama(fil, "Filiallar")

basliq("4. KAMPANİYALAR (Kampaniyalar.xlsx)")
KAM = XAM + "Kampaniyalar.xlsx"
print(f"Vərəqlər: {pd.ExcelFile(KAM).sheet_names}")
kam = pd.read_excel(KAM)
umumi_yoxlama(kam, "Kampaniyalar")
print(f"\nBitmə < Başlama: {(kam['Bitmə'] < kam['Başlama']).sum()}")
# Kampaniyalar bir-biri ilə üst-üstə düşürmü
ust_uste = 0
for i in range(len(kam)):
    for j in range(i + 1, len(kam)):
        if kam.loc[i, "Başlama"] <= kam.loc[j, "Bitmə"] and kam.loc[j, "Başlama"] <= kam.loc[i, "Bitmə"]:
            ust_uste += 1
            print(f"  Üst-üstə: {kam.loc[i, 'Kampaniya']} {kam.loc[i, 'Başlama'].date()} və {kam.loc[j, 'Kampaniya']} {kam.loc[j, 'Başlama'].date()}")
print(f"Üst-üstə düşən kampaniya cütü: {ust_uste}")

# ==================================================================================================
# 5. QAYTARMALAR — JSON
# ==================================================================================================
basliq("5. QAYTARMALAR (Qaytarmalar.json)")
with open(XAM + "Qaytarmalar.json", encoding="utf-8") as f:
    js = json.load(f)
print(f"Ən üst səviyyənin tipi: {type(js).__name__}, açarlar: {list(js.keys())}")
for acar in js:
    if not isinstance(js[acar], list):
        print(f"  {acar}: {js[acar]!r}")
siyahi = js["qaytarmalar"]
print(f"'qaytarmalar' siyahısında element sayı: {len(siyahi)}")
print(f"Meta 'say' = {js['say']}, faktiki say = {len(siyahi)}, fərq = {js['say'] - len(siyahi)}")
print(f"1-ci elementin quruluşu: {json.dumps(siyahi[0], ensure_ascii=False)}")
# Hər elementin açar dəsti eynidirmi
acar_destleri = pd.Series([str(sorted(el.keys())) for el in siyahi]).value_counts()
print(f"Element açar dəstləri:\n{acar_destleri.to_string()}")
qay = pd.json_normalize(siyahi)
umumi_yoxlama(qay, "Qaytarmalar (json_normalize ilə düzləşdirilmiş)")
print(f"\nTəkrarlanan qaytarma_id: {qay['qaytarma_id'].duplicated().sum()}")
print(f"(sifaris.no, sifaris.setir) təkrarı: {qay.duplicated(subset=['sifaris.no', 'sifaris.setir']).sum()}")
print(f"mehsul.say dəyərləri:\n{qay['mehsul.say'].value_counts().to_string()}")
qay["_tarix"] = pd.to_datetime(qay["tarix"])
print(f"Qaytarma tarixi aralığı: {qay['_tarix'].min()} … {qay['_tarix'].max()}")
print(f"Saat hissəsi 10:00 olmayan: {(qay['_tarix'].dt.strftime('%H:%M') != '10:00').sum()}")
print(f"İllər üzrə:\n{qay['_tarix'].dt.year.value_counts().sort_index().to_string()}")
print(f"geri_odenis_azn aralığı: {qay['geri_odenis_azn'].min()} … {qay['geri_odenis_azn'].max()}, <=0: {(qay['geri_odenis_azn'] <= 0).sum()}")
print(f"Məhsul kodu formaları:\n{qay['mehsul.kod'].map(forma).value_counts().to_string()}")

# ==================================================================================================
# 6. AÇAR UYĞUNLUĞU (fayllar arası)
# ==================================================================================================
basliq("6. AÇAR UYĞUNLUĞU")
katalog = set(meh["Kod"])

# 6a. Satış -> Məhsullar
xam_tapilmir = ~sat["Məhsul kodu"].isin(katalog)
print(f"Satış -> Məhsul (xam halda): tapılmayan sətir {xam_tapilmir.sum()}, tapılmayan unikal kod {sat.loc[xam_tapilmir, 'Məhsul kodu'].nunique()}")
std_tapilmir = ~sat["_kod"].isin(katalog)
print(f"Satış -> Məhsul (standartlaşdırılmış): tapılmayan sətir {std_tapilmir.sum()}, kodlar: {sorted(sat.loc[std_tapilmir, '_kod'].unique())}")
satilmayan = katalog - set(sat["_kod"])
print(f"Katalogda olub heç satılmayan məhsul: {len(satilmayan)} {sorted(satilmayan)}")

# 6b. Satış -> Filiallar: filial adının hər yazılışını açıq siyahı ilə koda bağlayırıq
filial_xerite = {
    "Gənclik Mall": "F01", "GƏNCLİK MALL": "F01", "Gənclik": "F01", "Genclik Mall": "F01",
    "28 Mall": "F02", "28 Mall ": "F02", "28 mall": "F02", "28MALL": "F02",
    "Gəncə Mall": "F03", "Gəncə": "F03", "Gence Mall": "F03",
    "Lənkəran Mərkəz": "F04", "Lənkəran": "F04", "Lenkeran Merkez": "F04",
    "Sumqayıt Park": "F05", "Sumqayıt": "F05", "Sumqayit Park": "F05",
    "Onlayn": "F00", "onlayn": "F00", "Online": "F00", "Website": "F00", "Mobil tətbiq": "F00",
}
xam_fil_tapilmir = ~sat["Filial"].isin(fil["Filial adı"])
print(f"\nSatış -> Filial (xam ad 'Filial adı' ilə dəqiq): tapılmayan sətir {xam_fil_tapilmir.sum()} / {len(sat)}")
sat["_filial"] = sat["Filial"].map(filial_xerite)
print(f"Satış -> Filial (xəritə ilə): xəritədə olmayan yazılış {sat['_filial'].isna().sum()}")
print(f"Filial kodu üzrə sətir:\n{sat['_filial'].value_counts().sort_index().to_string()}")
print(f"Xəritədəki kodlar Filiallar cədvəlində varmı: {set(filial_xerite.values()) <= set(fil['Filial kodu'])}")
# Sumqayıt Park 2025-04-01 açılıb — ondan əvvəl satış varmı
sumqayit_acilis = pd.Timestamp("2025-04-01")
print(f"F05 açılışdan əvvəl satış sətri: {((sat['_filial'] == 'F05') & (sat['_tarix'] < sumqayit_acilis)).sum()}, "
      f"ilk satış: {sat.loc[sat['_filial'] == 'F05', '_tarix'].min().date()}")
print("Filial açılış tarixindən əvvəlki satışlar (hər filial):")
fil["_acilis"] = pd.to_datetime(fil["Açılış tarixi"], format="%d.%m.%Y")
for _, setir in fil.iterrows():
    say = ((sat["_filial"] == setir["Filial kodu"]) & (sat["_tarix"] < setir["_acilis"])).sum()
    print(f"  {setir['Filial kodu']} {setir['Filial adı']}: açılış {setir['_acilis'].date()}, əvvəl satış {say}")
# Bir sifarişin sətirləri fərqli filiallardadırmı
print(f"Sətirləri fərqli filial kodunda olan sifariş: {(sat.groupby('Sifariş No')['_filial'].nunique() > 1).sum()}")
print(f"Sətirləri fərqli xam filial yazılışında olan sifariş: {(sat.groupby('Sifariş No')['Filial'].nunique() > 1).sum()}")
print(f"Sətirləri fərqli xam müştəri dəyərində olan sifariş: {(sat.groupby('Sifariş No')['Müştəri (Ad | Cins | Yaş)'].nunique() > 1).sum()}")
# Müştəri: boşluqları kəsib, yaşı atıb (Ad | Cins) müqayisə edək
mus_ad_cins = mus.str.strip().str.rsplit("|", n=1).str[0].str.strip()
print(f"Sətirləri fərqli (Ad | Cins) olan sifariş (boşluq və yaş nəzərə alınmadan): "
      f"{(mus_ad_cins.groupby(sat['Sifariş No']).nunique() > 1).sum()}")
yas_sifaris = yas_reqem.groupby(sat["Sifariş No"]).nunique()
print(f"Bir sifarişin içində 2+ fərqli yaş: {(yas_sifaris > 1).sum()}")
mus_bos_yas = mus.str.strip().str.endswith("|")
print(f"Yaşı boş sətri olan sifarişlərdən digər sətirdə yaş yazılan: "
      f"{(yas_reqem.notna().groupby(sat['Sifariş No']).any() & mus_bos_yas.groupby(sat['Sifariş No']).any()).sum()}")
print(f"Sətirləri fərqli xam Ödəniş dəyərində olan sifariş: {(sat.groupby('Sifariş No')['Ödəniş'].nunique() > 1).sum()}")
# Ödənişi 4 qrupa salıb yenidən yoxlayırıq
odenis_xerite = {
    "Kart": "Kart", "kart": "Kart", "KART": "Kart", "Bank kartı": "Kart",
    "Nağd": "Nağd", "nağd": "Nağd", "Nagd": "Nağd",
    "taksit 6": "Taksit 6 ay", "Taksit 6 ay": "Taksit 6 ay", "Taksit-6": "Taksit 6 ay", "Hissə-hissə 6 ay": "Taksit 6 ay",
    "Taksit-12": "Taksit 12 ay", "Hissə-hissə 12 ay": "Taksit 12 ay", "Taksit 12 ay": "Taksit 12 ay",
}
sat["_odenis"] = sat["Ödəniş"].map(odenis_xerite)
print(f"Ödəniş xəritədə olmayan: {sat['_odenis'].isna().sum()}")
print(f"Ödəniş qrupu üzrə sətir:\n{sat['_odenis'].value_counts().to_string()}")
print(f"Sətirləri fərqli Ödəniş QRUPUNDA olan sifariş: {(sat.groupby('Sifariş No')['_odenis'].nunique() > 1).sum()}")
print("Ödəniş qrupu × kanal (F00 = onlayn):")
print(pd.crosstab(sat["_odenis"], sat["_filial"] == "F00").to_string())
# Onlayn olmayan filialda kuryer, onlayn filialda boş çatdırılma varmı
onlayn = sat["_filial"] == "F00"
print(f"Onlayn sətir: {onlayn.sum()}, onlayn + Çatdırılma boş: {(onlayn & sat['Çatdırılma'].isna()).sum()}")
print(f"Fiziki filial + Çatdırılma dolu: {(~onlayn & sat['Çatdırılma'].notna()).sum()}")

# 6c. Vahid qiymət -> Siyahı qiyməti (eyni məhsul)
sat_meh = sat.merge(meh[["Kod", "_siyahi", "_maya", "Kateqoriya yolu"]], left_on="_kod", right_on="Kod", how="left")
nisbet = (sat_meh["_qiymet"] / sat_meh["_siyahi"]).round(4)
print(f"\nVahid qiymət / Siyahı qiyməti nisbəti (ən çox 10):\n{nisbet.value_counts().head(10).to_string()}")
print(f"Vahid qiymət = Siyahı qiyməti olan sətir: {(nisbet == 1).sum()} / {len(sat_meh)}")
print(f"Vahid qiymət < Maya dəyəri olan sətir: {(sat_meh['_qiymet'] < sat_meh['_maya']).sum()}")

# 6d. Qaytarmalar -> Satışlar (Sifariş No + Sətir)
sat_acar = sat.drop_duplicates(subset=list(sat_unik.columns))[["Sifariş No", "Sətir", "_kod", "_miqdar", "_qiymet", "_endirim", "_tarix", "_filial"]].copy()
sat_acar["Sətir"] = sat_acar["Sətir"].astype(int)
# Əvvəlcə XAM satışla (təkrarlar daxil) birləşdirək: təkrar satış sətri qaytarmanı da ikiləşdirir
xam_bag = qay.merge(sat, left_on=["sifaris.no", "sifaris.setir"], right_on=["Sifariş No", sat["Sətir"].astype(int)], how="inner")
print(f"\nQaytarma × XAM satış (təkrarlar atılmadan) birləşməsində sətir: {len(xam_bag)} (qaytarma {len(qay)})")
bag = qay.merge(sat_acar, left_on=["sifaris.no", "sifaris.setir"], right_on=["Sifariş No", "Sətir"], how="left", indicator=True)
print(f"\nQaytarma -> Satış sətri (Sifariş No + Sətir): tapılan {(bag['_merge'] == 'both').sum()}, tapılmayan {(bag['_merge'] == 'left_only').sum()}")
print(f"Qaytarmanın 'sifaris.no'-su satışda heç yoxdur: {(~qay['sifaris.no'].isin(sat['Sifariş No'])).sum()}")
tapilan = bag[bag["_merge"] == "both"].copy()
print(f"Qaytarmada məhsul kodu satış sətrinin kodu ilə eyni deyil: {(tapilan['mehsul.kod'] != tapilan['_kod']).sum()}")
print(f"Qaytarılan say > satılan miqdar: {(tapilan['mehsul.say'] > tapilan['_miqdar']).sum()}")
print(f"Qaytarılan sətrin satış miqdarı mənfidir: {(tapilan['_miqdar'] < 0).sum()}")
gun_ferqi = (tapilan["_tarix_x"] - tapilan["_tarix_y"]).dt.days
print(f"Qaytarma - satış tarixi (gün): min {gun_ferqi.min()}, median {gun_ferqi.median()}, max {gun_ferqi.max()}")
print(f"Qaytarma satışdan ƏVVƏL: {(gun_ferqi < 0).sum()}, eyni gün: {(gun_ferqi == 0).sum()}, 30 gündən çox: {(gun_ferqi > 30).sum()}")
print(f"Qaytarma tarixi 2025-dən sonra (2026): {(tapilan['_tarix_x'].dt.year == 2026).sum()}")
# Geri ödəniş = qiymət × say × (1 - endirim)? Endirim boş olanda 0 götürürük
endirim0 = tapilan["_endirim"].fillna(0)
gozlenen = (tapilan["_qiymet"] * tapilan["mehsul.say"] * (1 - endirim0)).round(2)
ferq = (tapilan["geri_odenis_azn"] - gozlenen).round(2)
print(f"geri_odenis_azn = qiymət×say×(1−endirim) (±0.01): {(ferq.abs() <= 0.01).sum()} / {len(tapilan)}")
print(f"geri_odenis_azn = qiymət×say (endirimsiz, ±0.01): {((tapilan['geri_odenis_azn'] - tapilan['_qiymet'] * tapilan['mehsul.say']).abs() <= 0.01).sum()}")
print(f"Fərq nümunələri:\n{tapilan.loc[ferq.abs() > 0.01, ['qaytarma_id', 'mehsul.say', '_qiymet', '_endirim', 'geri_odenis_azn']].head(8).to_string()}")
oran = (tapilan["geri_odenis_azn"] / (tapilan["_qiymet"] * tapilan["mehsul.say"])).round(3)
print(f"geri_odenis / (qiymət×say) nisbəti (ən çox 10):\n{oran.value_counts().head(10).to_string()}")
print(f"Səbəblər üzrə:\n{qay['sebeb'].value_counts().to_string()}")
print(f"Qaytarma sətrinin filialı:\n{tapilan['_filial'].value_counts().sort_index().to_string()}")
print(f"Satış sətirlərinin qaytarılma payı (təkrarsız satış sətrinə görə): {len(tapilan) / len(sat_acar):.4f}")
# Endirimi boş/'yoxdur' olan sətirlərdə geri ödəniş tam qiymətədirmi (yəni boş = 0% endirim?)
bos_endirim = tapilan["_endirim"].isna() & (tapilan["_qiymet"] > 0)
print(f"Endirim boş/yoxdur olan qaytarılmış sətir: {bos_endirim.sum()}, onlardan geri ödəniş = qiymət×say: "
      f"{((tapilan.loc[bos_endirim, 'geri_odenis_azn'] - tapilan.loc[bos_endirim, '_qiymet'] * tapilan.loc[bos_endirim, 'mehsul.say']).abs() <= 0.01).sum()}")
# Qiyməti 0 olan sətirlərdə geri ödəniş siyahı qiymətinə uyğundurmu
sifir = tapilan[tapilan["_qiymet"] == 0].merge(meh[["Kod", "_siyahi"]], left_on="_kod", right_on="Kod")
sifir_gozlenen = (sifir["_siyahi"] * sifir["mehsul.say"] * (1 - sifir["_endirim"].fillna(0))).round(2)
print(f"Qiyməti 0 olan qaytarılmış sətir: {len(sifir)}, geri ödəniş = SİYAHI qiyməti×say×(1−endirim): "
      f"{((sifir['geri_odenis_azn'] - sifir_gozlenen).abs() <= 0.01).sum()}")
# Mənfi miqdarlı satış sətirləri qaytarmalarda varmı
menfi = sat_acar[sat_acar["_miqdar"] < 0]
menfi_bag = menfi.merge(qay, left_on=["Sifariş No", "Sətir"], right_on=["sifaris.no", "sifaris.setir"], how="inner")
print(f"Mənfi miqdarlı {len(menfi)} satış sətrindən qaytarmalarda olanı: {len(menfi_bag)}")

# 6e. Kampaniyalar <-> satış tarixləri və endirim
basliq("6e. KAMPANİYALAR və SATIŞ TARİXLƏRİ")
sat_meh["_tarix"] = sat["_tarix"].values
sat_meh["_endirim"] = sat["_endirim"].values
sat_meh["_kampaniya"] = None
for _, k in kam.iterrows():
    gunde = (sat_meh["_tarix"] >= k["Başlama"]) & (sat_meh["_tarix"] <= k["Bitmə"])
    # Əhatə: 'Hamısı' bütün məhsullar, qalanlarda kateqoriya yolu bu mətnlə başlamalıdır
    if k["Əhatə"] == "Hamısı":
        ehate = pd.Series(True, index=sat_meh.index)
    else:
        ehate = sat_meh["Kateqoriya yolu"].str.startswith(k["Əhatə"])
    kampaniya_endirimi = endirim_pay(k["Endirim"])
    uygun = gunde & ehate & (sat_meh["_endirim"] == kampaniya_endirimi)
    sat_meh.loc[gunde & ehate, "_kampaniya"] = k["Kampaniya"] + " " + str(k["Başlama"].year)
    print(f"{k['Kampaniya']:20} {k['Başlama'].date()}…{k['Bitmə'].date()} {k['Endirim']:>4} {k['Əhatə']:13} "
          f"günlərdə sətir {gunde.sum():6}, əhatədə {(gunde & ehate).sum():6}, endirimi kampaniya ilə eyni {uygun.sum():6}")
icinde = sat_meh["_kampaniya"].notna()
print(f"\nKampaniya (gün + əhatə) daxilində sətir: {icinde.sum()}, xaricində: {(~icinde).sum()}")
print("Endirim paylanması kampaniya DAXİLİNDƏ (None = boş/yoxdur):")
print(sat_meh.loc[icinde, "_endirim"].value_counts(dropna=False).sort_index().to_string())
print("Endirim paylanması kampaniya XARİCİNDƏ:")
print(sat_meh.loc[~icinde, "_endirim"].value_counts(dropna=False).sort_index().to_string())
# Kampaniya endirimi (15/20/25/30%) kampaniya xaricində də varmı
boyuk = sat_meh["_endirim"].isin([0.15, 0.20, 0.25, 0.30])
print(f"15–30% endirim kampaniya xaricində: {(boyuk & ~icinde).sum()}, daxilində: {(boyuk & icinde).sum()}")
# Gündəlik sətir sayı: kampaniya günləri vs adi günlər
gunluk = sat.groupby("_tarix").size()
kampaniya_gunu = pd.Series(False, index=gunluk.index)
for _, k in kam.iterrows():
    kampaniya_gunu |= (gunluk.index >= k["Başlama"]) & (gunluk.index <= k["Bitmə"])
print(f"Orta gündəlik satış sətri: kampaniya günü {gunluk[kampaniya_gunu].mean():.1f}, adi gün {gunluk[~kampaniya_gunu].mean():.1f}")
print(f"Kampaniya günlərinin hamısında satış var: {all(d in gunluk.index for _, k in kam.iterrows() for d in pd.date_range(k['Başlama'], k['Bitmə']))}")

print("\nSkript sona çatdı. Heç bir fayl yazılmadı.")
