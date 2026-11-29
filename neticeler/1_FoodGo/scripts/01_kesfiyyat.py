# 01_kesfiyyat.py — FoodGo xam datasını DƏYİŞMƏDƏN tanımaq (yalnız oxuyur, heç nə yazmır)
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/1_FoodGo/scripts/01_kesfiyyat.py
import glob
import re

import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 200)

XAM = "1_FoodGo_Yemek_Catdirilmasi/"


# Dəyərin "formasını" qaytarır: rəqəm -> 9, böyük hərf -> A, kiçik hərf -> a. Məs. 'R-054' -> 'A-999'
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


# Kiçik özünü-yoxlama: forma funksiyası gözlənilən kimi işləyirmi
assert forma("R-054") == "'A-999'"
assert forma(" r7 ") == "' a9 '"
assert forma(None) == "<boş>"
assert forma(4) == "<int>"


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
    print("\nİlk 5 sətir:")
    print(df.head().to_string())
    print("\nHər sütunda boş dəyər sayı:")
    print(df.isna().sum().to_string())
    print(f"\nTam təkrar sətir sayı: {df.duplicated().sum()}")
    for sutun in df.columns:
        # Rəqəm olmayan hər sütun (pandas 3-də mətn tipi 'str', köhnələrdə 'object' olur)
        if not pd.api.types.is_numeric_dtype(df[sutun]):
            unikal = df[sutun].value_counts(dropna=False)
            if len(unikal) <= 40:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (hamısı):")
                print(unikal.to_string())
            else:
                print(f"\n'{sutun}' — {len(unikal)} unikal dəyər (ən çox 10 + forma nümunələri):")
                print(unikal.head(10).to_string())
                formalari_goster(df[sutun], 10)


# Kodu standart formaya sal: rəqəmi götür, prefiks + 3 rəqəm. Məs. ' r7 ' -> 'R-007'
def kodu_standartlasdir(deyer, prefiks):
    if deyer is None or (isinstance(deyer, float) and pd.isna(deyer)):
        return None
    reqemler = re.sub(r"\D", "", str(deyer))
    if reqemler == "":
        return None
    return f"{prefiks}-{int(reqemler):03d}"


assert kodu_standartlasdir(" r7 ", "R") == "R-007"
assert kodu_standartlasdir("K-28", "K") == "K-028"
assert kodu_standartlasdir(70, "K") == "K-070"


# Məbləğ mətnini rəqəmə çevir (yalnız yoxlamaq üçün): '6,93 AZN' / '₼11.99' / '27,41' -> float
def mebleg_reqem(deyer):
    if deyer is None or (isinstance(deyer, float) and pd.isna(deyer)):
        return None
    if not isinstance(deyer, str):
        return float(deyer)
    temiz = deyer.replace("AZN", "").replace("₼", "").replace(" ", "").replace(",", ".")
    try:
        return float(temiz)
    except ValueError:
        return None


assert mebleg_reqem("6,93 AZN") == 6.93
assert mebleg_reqem("₼11.99") == 11.99


# Çatdırılma müddətini dəqiqəyə çevir (yalnız yoxlamaq üçün): '48 dəq' / '24' / '0:37' -> rəqəm
def muddet_deqiqe(deyer):
    if deyer is None or (isinstance(deyer, float) and pd.isna(deyer)):
        return None
    if not isinstance(deyer, str):
        return float(deyer)
    metn = deyer.strip()
    saat_deq = re.fullmatch(r"(\d+):(\d+)", metn)
    if saat_deq:
        return int(saat_deq.group(1)) * 60 + int(saat_deq.group(2))
    sade = re.fullmatch(r"(-?\d+(?:[.,]\d+)?)\s*(dəq)?", metn)
    if sade:
        return float(sade.group(1).replace(",", "."))
    return None


assert muddet_deqiqe("0:37") == 37
assert muddet_deqiqe("48 dəq") == 48
assert muddet_deqiqe("yoxdur") is None


# ==================================================================================================
# 1. SİFARİŞLƏR — 12 aylıq Excel
# ==================================================================================================
basliq("1. SİFARİŞLƏR (12 aylıq Excel faylı)")

ay_fayllari = sorted(glob.glob(XAM + "Sifarisler_aylar_uzre/*.xlsx"))
print(f"Fayl sayı: {len(ay_fayllari)}")

hisseler = []
standart_basliq = None
for yol in ay_fayllari:
    fayl_adi = yol.split("/")[-1]
    vereqler = pd.ExcelFile(yol).sheet_names
    # Başlıqsız oxuyuruq (header=None), çünki başlıq sətri 1-ci sətirdə deyil
    xam = pd.read_excel(yol, sheet_name=vereqler[0], header=None, dtype=object)
    # Başlıq sətrini tap: 1-ci sütunda 'Sifariş ID' yazılan sətir
    basliq_setri = xam.index[xam[0] == "Sifariş ID"][0]
    sutunlar = list(xam.iloc[basliq_setri])
    ust_setirler = [str(v) for v in xam.iloc[:basliq_setri, 0] if pd.notna(v)]
    data = xam.iloc[basliq_setri + 1:].copy()
    data.columns = sutunlar
    # Data sətri = Sifariş ID 'FG-' ilə başlayan; qalanları (boş, CƏMİ və s.) ayrıca sayırıq
    data_mi = data["Sifariş ID"].astype(str).str.startswith("FG-")
    artiq = data[~data_mi]
    print(f"\n### {fayl_adi}")
    print(f"  vərəqlər: {vereqler}")
    print(f"  başlıq sətri Excel-də {basliq_setri + 1}-ci sətirdir; üstündəki mətnlər: {ust_setirler}")
    print(f"  data sətri: {data_mi.sum()}, data olmayan sətir (altda): {len(artiq)}")
    for _, setir in artiq.iterrows():
        print("    artıq sətir:", [v for v in setir.tolist() if pd.notna(v)] or "<tam boş>")
    if standart_basliq is None:
        standart_basliq = sutunlar
    elif sutunlar != standart_basliq:
        ferqler = [(i, a, b) for i, (a, b) in enumerate(zip(standart_basliq, sutunlar)) if a != b]
        print(f"  !!! SÜTUN ADLARI YANVARDAN FƏRQLİDİR (mövqe, Yanvar, bu fayl): {ferqler}")
        print(f"  sütun sayı: {len(sutunlar)} (Yanvar: {len(standart_basliq)})")
    data = data[data_mi]
    # Sütun sırası eyni olduğu üçün Yanvar adlarını mövqeyə görə veririk (yalnız bu yoxlama üçün)
    data.columns = standart_basliq
    data["Fayl"] = fayl_adi
    data["Fayl ayı"] = int(fayl_adi.split("_")[1])
    hisseler.append(data)

sif = pd.concat(hisseler, ignore_index=True)
print(f"\nBİRLƏŞDİRİLMİŞ: {len(sif)} sətir")
print("\nHər faylda sətir sayı:")
print(sif["Fayl"].value_counts().sort_index().to_string())

# Ümumi yoxlama (Qeyd sütunu da daxil)
umumi_yoxlama(sif.drop(columns=["Fayl", "Fayl ayı"]), "Sifarişlər (birləşmiş)")

# Hər sütunda Python tiplərinin qarışığı (eyni sütunda həm rəqəm, həm mətn olurmu)
print("\nHər sütunda dəyər tipləri (mətn/rəqəm qarışığı):")
for sutun in standart_basliq:
    print(f"  {sutun}: {sif[sutun].map(lambda v: type(v).__name__).value_counts().to_dict()}")

# --- Sifariş ID
basliq("1a. Sifariş ID — forma və təkrarlar")
formalari_goster(sif["Sifariş ID"])
tekrar_id = sif[sif["Sifariş ID"].duplicated(keep=False)]
print(f"\nTəkrarlanan ID-yə malik sətir sayı: {len(tekrar_id)}")
print(f"Təkrarlanan unikal ID sayı: {tekrar_id['Sifariş ID'].nunique()}")
print(f"Artıq (silinməli ola bilən) sətir sayı (hər ID-nin 1-ci nüsxəsindən sonrakılar): {sif['Sifariş ID'].duplicated().sum()}")
print(f"Tam eyni (bütün sütunlar) təkrar sətir sayı (Fayl sütunu xaric): {sif.drop(columns=['Fayl']).duplicated().sum()}")
fayl_sayi = tekrar_id.groupby("Sifariş ID")["Fayl"].nunique()
print(f"Təkrar ID-lərdən fərqli aylarda olanların sayı: {(fayl_sayi > 1).sum()}")
print(f"Təkrar ID-lərdən eyni faylda olanların sayı: {(fayl_sayi == 1).sum()}")
print("Nümunə təkrar (ilk 6 sətir):")
print(tekrar_id.sort_values("Sifariş ID").head(6).to_string())
id_reqem = sif["Sifariş ID"].str.extract(r"(\d+)$")[0].astype(int)
print(f"\nID rəqəmi: min {id_reqem.min()}, max {id_reqem.max()}, unikal {id_reqem.nunique()}")
print(f"1..max aralığında olmayan (buraxılmış) nömrə sayı: {id_reqem.max() - id_reqem.nunique()}")

# --- Tarix və Saat
basliq("1b. Tarix və Saat — formatlar")
sif["Tarix forması"] = sif["Tarix və Saat"].map(forma)
print(pd.crosstab(sif["Tarix forması"], sif["Fayl ayı"]).to_string())
ay_adlari = sif["Tarix və Saat"].astype(str).str.extract(r"^\d{1,2} ([^\d\s]+) \d{4}")[0]
print("\n'1 Sen 2025' tipli tarixlərdə ay qısaltmaları:")
print(ay_adlari.value_counts().to_string())

# Tarixi yoxlama üçün oxu: 3 format ayrı-ayrı
ay_qisa = {"Yan": 1, "Fev": 2, "Mar": 3, "Apr": 4, "May": 5, "İyn": 6, "İyl": 7, "Avq": 8, "Sen": 9, "Okt": 10, "Noy": 11, "Dek": 12}
tarix_metn = sif["Tarix və Saat"].astype(str).str.strip()
t1 = pd.to_datetime(tarix_metn, format="%d.%m.%Y %H:%M", errors="coerce")
t2 = pd.to_datetime(tarix_metn, format="%Y-%m-%d %H:%M:%S", errors="coerce")
hisse = tarix_metn.str.extract(r"^(\d{1,2}) (\S+) (\d{4}) (\d{1,2}):(\d{2})$")
t3 = pd.to_datetime(
    hisse[2] + "-" + hisse[1].map(ay_qisa).astype("Int64").astype(str) + "-" + hisse[0] + " " + hisse[3] + ":" + hisse[4],
    format="%Y-%m-%d %H:%M", errors="coerce",
)
tarix = t1.fillna(t2).fillna(t3)
print(f"\nOxuna bilməyən tarix sayı: {tarix.isna().sum()}")
print(tarix_metn[tarix.isna()].value_counts().head(10).to_string())
print(f"Tarix aralığı: {tarix.min()} — {tarix.max()}")
yanlis_ay = tarix.dt.month != sif["Fayl ayı"]
print(f"Tarixi faylın ayına uyğun gəlməyən sətir: {yanlis_ay.sum()}")
print(sif.loc[yanlis_ay, ["Sifariş ID", "Tarix və Saat", "Fayl"]].head(10).to_string())
print("\nSaata görə sifariş sayı:")
print(tarix.dt.hour.value_counts().sort_index().to_string())
# 01.02 kimi tarixlərdə gün/ay qarışığı ola bilərmi: hər faylda tarix gününün max-ı
print("\nHər faylda ən kiçik və ən böyük tarix:")
print(pd.DataFrame({"Fayl ayı": sif["Fayl ayı"], "tarix": tarix}).groupby("Fayl ayı")["tarix"].agg(["min", "max"]).to_string())

# --- Müştəri, Restoran, Kuryer ID
basliq("1c. Müştəri / Restoran / Kuryer ID — formalar")
for sutun in ["Müştəri ID", "Restoran ID", "Kuryer ID"]:
    print(f"\n{sutun}: unikal {sif[sutun].nunique()}, boş {sif[sutun].isna().sum()}")
    formalari_goster(sif[sutun])
    print("  standart formada olmayan nümunələr:")
    qeyri = sif[sutun][~sif[sutun].astype(str).str.fullmatch(r"[A-Z]-\d{3,5}")]
    print("  ", qeyri.value_counts().head(12).to_dict())

# --- Mətn kateqoriyaları: rayon, ödəniş, ləğv, reytinq, qeyd
basliq("1d. Kateqoriya sütunları — bütün yazılışlar")
for sutun in ["Şəhər/Rayon", "Ödəniş üsulu", "Ləğv edilib?", "Reytinq", "Qeyd", "Çatdırılma haqqı"]:
    print(f"\n'{sutun}' ({sif[sutun].nunique(dropna=False)} variant):")
    print(sif[sutun].map(repr).value_counts().to_string())

# Rayonun "nüvəsi": Bakı / r. / boşluq / hərf ölçüsü atıldıqdan sonra neçə rayon qalır (təxmini)
rayon_nuve = (
    sif["Şəhər/Rayon"].astype(str).str.replace(r"(?i)bak[ıi]\s*-\s*", "", regex=True)
    .str.replace(r"\s*r\.$", "", regex=True).str.strip().str.lower()
)
print("\nRayon nüvəsi (Bakı -, r., hərf ölçüsü atılandan sonra):")
print(rayon_nuve.value_counts().to_string())

# --- Məbləğ
basliq("1e. Məbləğ — formalar və qeyri-real dəyərlər")
formalari_goster(sif["Məbləğ"], 20)
mebleg = sif["Məbləğ"].map(mebleg_reqem)
print(f"Rəqəmə çevrilə bilməyən: {mebleg.isna().sum() - sif['Məbləğ'].isna().sum()} (boş: {sif['Məbləğ'].isna().sum()})")
print(sif["Məbləğ"][mebleg.isna() & sif["Məbləğ"].notna()].value_counts().head(10).to_string())
print(mebleg.describe(percentiles=[0.001, 0.01, 0.5, 0.99, 0.999]).to_string())
print(f"Mənfi: {(mebleg < 0).sum()}, sıfır: {(mebleg == 0).sum()}, >100 AZN: {(mebleg > 100).sum()}, >200 AZN: {(mebleg > 200).sum()}")
print(f"Tam 9999 olan: {(mebleg == 9999).sum()}")
print("100 ilə 9999 arasındakı məbləğlərin bölgüsü (yuvarlaq):")
print(mebleg[(mebleg > 100) & (mebleg < 9999)].round(-1).value_counts().sort_index().to_string())
print("Ən böyük 10 məbləğ (xam):")
print(sif.loc[mebleg.nlargest(10).index, ["Sifariş ID", "Məbləğ", "Restoran ID"]].to_string())
print("Mənfi nümunələr:")
print(sif.loc[mebleg < 0, ["Sifariş ID", "Məbləğ"]].head(5).to_string())

# 'test' qeydli sifarişlər adi sifarişlərdən fərqlənirmi (silinməlidirmi?)
print("\nMəbləğ medianı və ləğv payı Qeyd üzrə:")
qeyd_qrup = pd.DataFrame({"Qeyd": sif["Qeyd"].fillna("<boş>"), "mebleg": mebleg, "legv": sif["Ləğv edilib?"].isin(["Bəli", "BƏLİ", "bəli", "Yes", "1"])})
print(qeyd_qrup.groupby("Qeyd").agg(say=("mebleg", "size"), median=("mebleg", "median"), legv_payi=("legv", "mean")).round(3).to_string())

# --- Çatdırılma haqqı
basliq("1f. Çatdırılma haqqı — statistik")
haqq = pd.to_numeric(sif["Çatdırılma haqqı"], errors="coerce")
print(haqq.describe().to_string())
print(f"Mənfi: {(haqq < 0).sum()}, boş: {haqq.isna().sum()}")

# --- Çatdırılma müddəti
basliq("1g. Çatdırılma müddəti — formalar və qeyri-real dəyərlər")
formalari_goster(sif["Çatdırılma müddəti"], 20)
muddet = sif["Çatdırılma müddəti"].map(muddet_deqiqe)
print(f"Dəqiqəyə çevrilə bilməyən (boş deyil): {(muddet.isna() & sif['Çatdırılma müddəti'].notna()).sum()}")
print(sif["Çatdırılma müddəti"][muddet.isna() & sif["Çatdırılma müddəti"].notna()].value_counts().to_string())
print(muddet.describe(percentiles=[0.001, 0.01, 0.5, 0.99, 0.999]).to_string())
print(f"<=0 dəq: {(muddet <= 0).sum()}, <5 dəq: {(muddet < 5).sum()}, >120 dəq: {(muddet > 120).sum()}, >180 dəq: {(muddet > 180).sum()}")
print("Ən böyük 10 müddət (xam):")
print(sif.loc[muddet.nlargest(10).index, ["Sifariş ID", "Çatdırılma müddəti"]].to_string())
print("Ən kiçik 10 müddət (xam):")
print(sif.loc[muddet.nsmallest(10).index, ["Sifariş ID", "Çatdırılma müddəti"]].to_string())

# --- Ləğv ilə digər sütunların əlaqəsi
basliq("1h. Ləğv statusu ilə müddət / reytinq əlaqəsi")
legv_temiz = sif["Ləğv edilib?"].fillna("<boş>").astype(str).str.strip().str.lower()
print(pd.crosstab(legv_temiz, muddet.isna().map({True: "müddət boş", False: "müddət var"})).to_string())
reytinq_bos = sif["Reytinq"].isna() | sif["Reytinq"].isin(["-", "N/A"])
print(pd.crosstab(legv_temiz, reytinq_bos.map({True: "reytinq boş/-/N/A", False: "reytinq var"})).to_string())
print(pd.crosstab(legv_temiz, haqq.eq(0).map({True: "haqq=0", False: "haqq≠0"})).to_string())

# Reytinqin rəqəm hissəsi (1–5 xaricində dəyər varmı)
reytinq_reqem = pd.to_numeric(sif["Reytinq"].astype(str).str.extract(r"^(-?\d+(?:\.\d+)?)")[0], errors="coerce")
print("\nReytinqin rəqəm hissəsi:")
print(reytinq_reqem.value_counts(dropna=False).sort_index().to_string())

# ==================================================================================================
# 2. RESTORANLAR
# ==================================================================================================
basliq("2. RESTORANLAR.xlsx")
yol = XAM + "Restoranlar.xlsx"
print(f"vərəqlər: {pd.ExcelFile(yol).sheet_names}")
rest = pd.read_excel(yol)
umumi_yoxlama(rest, "Restoranlar")
print("\nRestoran ID formaları:")
formalari_goster(rest["Restoran ID"])
print(f"Təkrarlanan Restoran ID: {rest['Restoran ID'].duplicated().sum()}")
print(rest[rest["Restoran ID"].duplicated(keep=False)].sort_values("Restoran ID").to_string())
print(f"Təkrarlanan Restoran adı: {rest['Restoran adı'].duplicated().sum()}")
print("\nAçılış tarixi formaları:")
formalari_goster(rest["Açılış tarixi"])
# Mətn sütunlarında baş/son boşluq
for sutun in rest.columns:
    if not pd.api.types.is_numeric_dtype(rest[sutun]):
        bosluq_var = rest[sutun].astype(str) != rest[sutun].astype(str).str.strip()
        print(f"'{sutun}': baş/son boşluqlu dəyər {bosluq_var.sum()} {rest.loc[bosluq_var, sutun].map(repr).tolist()}")

# ==================================================================================================
# 3. KURYERLƏR (CSV)
# ==================================================================================================
basliq("3. KURYERLER.csv — kodlaşma və ayırıcı")
yol = XAM + "Kuryerler.csv"
with open(yol, "rb") as f:
    bas = f.read(400)
print(f"İlk baytlar: {bas[:3]!r} (b'\\xef\\xbb\\xbf' = UTF-8 BOM)")
print(f"Sətir sonu CRLF (\\r\\n)? {b'\\r\\n' in bas}")
# Ayırıcını başlıq sətrindəki simvolları sayaraq tapırıq (csv.Sniffer burada səhv cavab verir)
ilk_setir = bas.decode("utf-8-sig").splitlines()[0]
print(f"Başlıq sətri: {ilk_setir!r}")
print(f"';' sayı: {ilk_setir.count(';')}, ',' sayı: {ilk_setir.count(',')}, TAB sayı: {ilk_setir.count(chr(9))}")
# dtype=str: telefon nömrələrinin baş sıfırı itməsin deyə hər şeyi mətn kimi oxuyuruq
kur = pd.read_csv(yol, sep=";", encoding="utf-8-sig", dtype=str)
umumi_yoxlama(kur, "Kuryerlər")
print("\nKuryer kodu formaları:")
formalari_goster(kur["Kuryer kodu"])
print(f"Təkrarlanan Kuryer kodu: {kur['Kuryer kodu'].duplicated().sum()}")
print(kur[kur["Kuryer kodu"].duplicated(keep=False)].to_string())
print("\nİşə başlama formaları:")
formalari_goster(kur["İşə başlama"])
print("\nTelefon formaları:")
formalari_goster(kur["Telefon"], 20)

# ==================================================================================================
# 4. HAVA (gün × ay geniş cədvəl)
# ==================================================================================================
basliq("4. HAVA_2025.xlsx — geniş (pivot) cədvəl")
yol = XAM + "Hava_2025.xlsx"
print(f"vərəqlər: {pd.ExcelFile(yol).sheet_names}")
hava = pd.read_excel(yol)
umumi_yoxlama(hava, "Hava (geniş)")
# Unpivot: hər (gün, ay) bir sətir olsun
uzun = hava.melt(id_vars="Gün", var_name="Ay", value_name="Hava")
print(f"\nUnpivot-dan sonra: {len(uzun)} sətir (31 gün × 12 ay = 372), boş xana: {uzun['Hava'].isna().sum()}")
print("Hücrə formaları:")
formalari_goster(uzun["Hava"])
hisse = uzun["Hava"].astype(str).str.extract(r"^\s*(.+?)\s*/\s*(-?\d+)\s*°C\s*$")
print("Hava vəziyyəti dəyərləri:")
print(hisse[0].value_counts(dropna=False).to_string())
temp = pd.to_numeric(hisse[1], errors="coerce")
print(f"Temperatur: min {temp.min()}, max {temp.max()}, oxunmayan (boş deyil): {(temp.isna() & uzun['Hava'].notna()).sum()}")
# Mövcud olmayan tarixlər (30 Fevral, 31 Aprel və s.) — xanada nə var?
ay_nomre = {"Yanvar": 1, "Fevral": 2, "Mart": 3, "Aprel": 4, "May": 5, "İyun": 6, "İyul": 7, "Avqust": 8, "Sentyabr": 9, "Oktyabr": 10, "Noyabr": 11, "Dekabr": 12}
uzun["Tarix"] = pd.to_datetime(
    "2025-" + uzun["Ay"].map(ay_nomre).astype(str) + "-" + uzun["Gün"].astype(str), format="%Y-%m-%d", errors="coerce"
)
print(f"Real olmayan tarix (məs. 30 Fevral): {uzun['Tarix'].isna().sum()} xana; onların dəyərləri:")
print(uzun[uzun["Tarix"].isna()][["Gün", "Ay", "Hava"]].to_string())
print(f"Real tarixlərdə boş xana: {(uzun['Tarix'].notna() & uzun['Hava'].isna()).sum()}")
print(f"Real tarix sayı: {uzun['Tarix'].notna().sum()} (2025 = 365 gün)")
print("Ay üzrə orta temperatur:")
print(pd.DataFrame({"Ay": uzun["Ay"], "t": temp}).groupby("Ay", sort=False)["t"].mean().round(1).to_string())

# ==================================================================================================
# 5. AÇAR UYĞUNLUĞU
# ==================================================================================================
basliq("5. AÇAR SÜTUNLARIN UYĞUNLUĞU")
sif["Restoran std"] = sif["Restoran ID"].map(lambda v: kodu_standartlasdir(v, "R"))
sif["Kuryer std"] = sif["Kuryer ID"].map(lambda v: kodu_standartlasdir(v, "K"))
rest["Restoran std"] = rest["Restoran ID"].map(lambda v: kodu_standartlasdir(v, "R"))
kur["Kuryer std"] = kur["Kuryer kodu"].map(lambda v: kodu_standartlasdir(v, "K"))

for ad, sif_xam, sif_std, olcu_xam, olcu_std in [
    ("Restoran", sif["Restoran ID"], sif["Restoran std"], rest["Restoran ID"], rest["Restoran std"]),
    ("Kuryer", sif["Kuryer ID"], sif["Kuryer std"], kur["Kuryer kodu"], kur["Kuryer std"]),
]:
    print(f"\n### {ad}")
    xam_tapilmir = ~sif_xam.isin(set(olcu_xam))
    print(f"XAM halda: sifarişlərdə {sif_xam.nunique()} unikal kod; ölçü cədvəlində tapılmayan unikal kod: {sif_xam[xam_tapilmir].nunique()}, sətir: {xam_tapilmir.sum()}")
    std_tapilmir = ~sif_std.isin(set(olcu_std.dropna()))
    print(f"STANDARTLAŞDIRILANDAN SONRA: sifarişlərdə {sif_std.nunique()} unikal kod; tapılmayan unikal kod: {sif_std[std_tapilmir].nunique(dropna=False)}, sətir: {std_tapilmir.sum()}")
    print("  tapılmayan standart kodlar və sətir sayı:", sif_std[std_tapilmir].value_counts(dropna=False).to_dict())
    print(f"  standartlaşdırıla bilməyən (kod boş/rəqəmsiz): {sif_std.isna().sum()}")
    sifarissiz = sorted(set(olcu_std.dropna()) - set(sif_std.dropna()))
    print(f"  ölçü cədvəlində olub sifarişi olmayan: {len(sifarissiz)} -> {sifarissiz}")
    print(f"  ölçü cədvəlində unikal standart kod: {olcu_std.nunique()}, sətir: {len(olcu_std)}")

# Tarix açarı: sifariş tarixləri hava cədvəlində varmı
sif_gun = tarix.dt.normalize()
hava_gunleri = set(uzun.loc[uzun["Hava"].notna(), "Tarix"].dropna())
print(f"\n### Tarix (Hava): sifariş günləri {sif_gun.nunique()}, hava cədvəlində tapılmayan gün: {len(set(sif_gun.dropna()) - hava_gunleri)}")

print("\nKƏŞFİYYAT BİTDİ. Xam fayllara heç nə yazılmadı.")
