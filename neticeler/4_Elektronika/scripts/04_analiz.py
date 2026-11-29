# 04_analiz.py — tapşırığın 6 analitik sualına rəqəmlə cavab + əlavə nəticələr + qrafiklər
# İşə salmaq (repo kökündən, ~10 saniyə): .venv/bin/python neticeler/4_Elektronika/scripts/04_analiz.py
# Oxuyur: temiz_data/*.csv. Yazır: yalnız qrafikler/*.png
# Ölçülər 03_model_ve_dax.md-dəki DAX ölçüləri ilə EYNİ məntiqlə hesablanır.
import os

import matplotlib
matplotlib.use("Agg")  # ekran açmadan .png faylına çək
import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_rows", 100)
pd.set_option("display.max_columns", 30)

YOL = "neticeler/4_Elektronika/temiz_data/"
QRAFIK = "neticeler/4_Elektronika/qrafikler/"
os.makedirs(QRAFIK, exist_ok=True)

# Rənglər: bir əsas (mavi), boz, qırmızı yalnız "pis/diqqət" üçün
ESAS = "#2E6F9E"
BOZ = "#B0B0B0"
PIS = "#C0392B"

AYLAR = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun",
         "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]
GUNLER = ["B.e.", "Ç.a.", "Çər.", "C.a.", "Cümə", "Şənbə", "Bazar"]  # Tarix cədvəlindəki adlar

# --------------------------------------------------------------------------------------------------
# 0. DATANI OXU VƏ BİRLƏŞDİR (Power BI-dakı model əlaqələri kimi)
# --------------------------------------------------------------------------------------------------
# Satislar böyükdür (121 MB): yalnız lazım olan sütunları oxuyuruq. Kodlar mətn qalır
sutunlar = ["Satış tarixi", "Sənəd nömrəsi", "Məhsul kodu", "Miqdar", "Mağaza kodu", "Brutto satış",
            "Endirim", "Xalis satış", "Qaytarma?", "Ödəmə tip əsas"]
s = pd.read_csv(YOL + "Satislar.csv", usecols=sutunlar, parse_dates=["Satış tarixi"],
                dtype={"Sənəd nömrəsi": str, "Məhsul kodu": str, "Mağaza kodu": str},
                keep_default_na=False, na_values=[""])
m = pd.read_csv(YOL + "Magazalar.csv", dtype=str)
p = pd.read_csv(YOL + "Mehsullar.csv", dtype=str, keep_default_na=False, na_values=[""])

# Bağlanmayan sətirləri birləşdirmədən ƏVVƏL say (6-cı sual; DAX: ISBLANK ( RELATED ( ... ) ))
magazasiz = ~s["Mağaza kodu"].isin(m["Mağaza kodu"])
mehsulsuz = ~s["Məhsul kodu"].isin(p["Məhsul kodu"])

# Hər satış sətrinin yanına mağaza və məhsul məlumatını qoy (Left: bağlanmayan sətir itməsin)
d = s.merge(m, on="Mağaza kodu", how="left").merge(p, on="Məhsul kodu", how="left")
assert len(d) == len(s)  # birləşmədə sətir sayı dəyişməməlidir
d["İl"] = d["Satış tarixi"].dt.year
d["Ay nömrəsi"] = d["Satış tarixi"].dt.month
d["Həftənin günü nömrəsi"] = d["Satış tarixi"].dt.day_of_week  # 0 = bazar ertəsi
satis = d[d["Qaytarma?"] == "Xeyr"]  # qaytarmasız sətirlər (Çek sayı, Orta çek üçün)

# Yoxlama: ümumi rəqəmlər 03-cü mərhələnin cavab açarı ilə eyni olmalıdır
UMUMI = d["Xalis satış"].sum()
assert round(UMUMI, 2) == 371141404.62
assert len(d) == 1128636 and d["Miqdar"].sum() == 1079516
assert satis["Sənəd nömrəsi"].nunique() == 672495
assert round(satis["Xalis satış"].sum() / satis["Sənəd nömrəsi"].nunique(), 2) == 574.49
print("Ümumi rəqəmlər 03-cü mərhələ ilə eynidir: OK")
print(f"Ümumi satış: {UMUMI:,.2f} AZN")


# Bir qrup sətir üçün əsas ölçülər (DAX ölçülərinin məntiqi)
def olculer(g):
    a = g[g["Qaytarma?"] == "Xeyr"]
    cek = a["Sənəd nömrəsi"].nunique()
    magaza_gun = len(g.groupby(["Mağaza kodu", "Satış tarixi"]))  # yeni ölçü "Mağaza-gün sayı"
    return pd.Series({
        "Ümumi satış": g["Xalis satış"].sum(),
        "Satılan miqdar": g["Miqdar"].sum(),
        "Çek sayı": cek,
        "Orta çek": a["Xalis satış"].sum() / cek,
        "Sətir/çek": len(a) / cek,
        "Endirim faizi": g["Endirim"].sum() / g["Brutto satış"].sum(),
        "Qaytarma faizi": -g.loc[g["Qaytarma?"] == "Bəli", "Xalis satış"].sum() / a["Xalis satış"].sum(),
        "Aktiv mağaza sayı": g["Mağaza kodu"].nunique(),
        "Mağaza-gün sayı": magaza_gun,
        "Mağaza-gün başına satış": g["Xalis satış"].sum() / magaza_gun,
        "Mağaza-gün başına çek": cek / magaza_gun,
    })


# Üfüqi, sıralanmış bar qrafiki (ən böyük yuxarıda). "vurgu" siyahısındakı barlar ayrıca rəngdə
def bar_qrafik(seriya, basliq, x_etiket, fayl, vurgu=(), vurgu_reng=ESAS, esas_reng=BOZ, format_="{:,.0f}"):
    seriya = seriya.sort_values()
    rengler = [vurgu_reng if ad in vurgu else esas_reng for ad in seriya.index]
    fig, ax = plt.subplots(figsize=(9, max(3.2, 0.32 * len(seriya) + 1.2)))
    ax.barh([str(i) for i in seriya.index], seriya.values, color=rengler)
    for i, deyer in enumerate(seriya.values):
        ax.text(deyer, i, " " + format_.format(deyer), va="center", fontsize=8)
    ax.set_title(basliq, fontsize=12, loc="left")
    ax.set_xlabel(x_etiket)
    ax.set_xlim(0, seriya.max() * 1.2)  # ox 0-dan başlayır
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(QRAFIK + fayl, dpi=120)
    plt.close(fig)
    print(f"  qrafik: qrafikler/{fayl}")


def saxla(fig, fayl):
    fig.tight_layout()
    fig.savefig(QRAFIK + fayl, dpi=120)
    plt.close(fig)
    print(f"  qrafik: qrafikler/{fayl}")


# --------------------------------------------------------------------------------------------------
# SUAL 1. ƏN ÇOX SATIŞ EDƏN 5 MAĞAZA VƏ ONLARIN PAYI
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 1. Top 5 mağaza ===")
magaza = d.groupby("Mağaza adı")["Xalis satış"].sum().sort_values(ascending=False)
magaza_pay = magaza / UMUMI  # DAX: Pay % (filtrsiz)
cedvel = pd.DataFrame({"Ümumi satış": magaza, "Pay %": magaza_pay})
cedvel["Reytinq"] = range(1, len(cedvel) + 1)
print(cedvel.head(5).to_string(float_format=lambda x: f"{x:,.4f}"))
print(f"Top 5 cəmi: {magaza.head(5).sum():,.2f} AZN = {magaza_pay.head(5).sum():.2%}")
print(f"Top 2 (Nərimanov + Azadlıq): {magaza_pay.head(2).sum():.2%}")
print(f"Qalan 30 mağaza: {magaza_pay.iloc[5:].sum():.2%}")
print("Ən az satan 3:")
print(cedvel.tail(3).to_string(float_format=lambda x: f"{x:,.4f}"))
bar_qrafik(magaza / 1e6, "Mağaza üzrə ümumi satış, 2024–2025 (mln AZN). Mavi = top 5",
           "Ümumi satış, mln AZN", "01_magaza_reytinqi.png", vurgu=magaza.index[:5], format_="{:,.1f}")

# --------------------------------------------------------------------------------------------------
# SUAL 2. BAKI VƏ REGİONLAR; EKSPRESS vs STANDART
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 2a. Bakı və regionlar ===")
# Bölgə: Bakı, Onlayn və Naməlum (Çırağan, şəhəri bilinmir) ayrıca; qalan şəhərlər = Regionlar
d["Bölgə"] = d["Şəhər"].where(d["Şəhər"].isin(["Bakı", "Onlayn", "Naməlum"]), "Regionlar")
bolge = d.groupby("Bölgə").agg(satis=("Xalis satış", "sum"), magaza=("Mağaza kodu", "nunique"))
bolge["Pay %"] = bolge["satis"] / UMUMI
bolge["Mağaza başına orta satış"] = bolge["satis"] / bolge["magaza"]
print(bolge.sort_values("satis", ascending=False).to_string(float_format=lambda x: f"{x:,.4f}"))
seher = d.groupby("Şəhər")["Xalis satış"].sum().sort_values(ascending=False)
print((seher / UMUMI).to_string(float_format=lambda x: f"{x:.2%}"))
# Bakının özündə top 2 mağazanın payı (konsentrasiya)
baki = d[d["Şəhər"] == "Bakı"].groupby("Mağaza adı")["Xalis satış"].sum().sort_values(ascending=False)
print(f"Bakı satışında Nərimanov + Azadlıq payı: {baki.head(2).sum() / baki.sum():.2%}")
bar_qrafik(seher / 1e6, "Şəhər üzrə ümumi satış, 2024–2025 (mln AZN)", "Ümumi satış, mln AZN",
           "02_seher_satis.png", vurgu=["Bakı"], format_="{:,.1f}")

print("\n=== SUAL 2b. Format müqayisəsi (Standart / Ekspress / Onlayn) ===")
# Ədalətli müqayisə üçün "mağaza-gün": bir mağazanın satış yazdığı bir gün.
# Ekspress mağazalar az gün işləyib, ona görə ümumi cəmi yox, mağaza-gün başına satışı müqayisə edirik
format_ = d.groupby("Format").apply(olculer, include_groups=False)
print(format_.T.to_string(float_format=lambda x: f"{x:,.2f}"))
# Eyni şəhərdə (Bakı) müqayisə: Ekspress-lərin hamısı Bakıdadır
baki_format = d[d["Şəhər"] == "Bakı"].groupby("Format").apply(olculer, include_groups=False)
print("Yalnız Bakı:")
print(baki_format[["Mağaza-gün başına satış", "Mağaza-gün başına çek", "Orta çek", "Sətir/çek",
                   "Qaytarma faizi"]].to_string(float_format=lambda x: f"{x:,.2f}"))
nisbet = baki_format.loc["Standart", "Mağaza-gün başına satış"] / baki_format.loc["Ekspress", "Mağaza-gün başına satış"]
print(f"Bakı standart mağazası bir gündə ekspressdən {nisbet:.0f} dəfə çox satır")
# Ekspress mağazaların açılış/son satış tarixi və işlədiyi gün sayı
eks = d[d["Format"] == "Ekspress"].groupby("Mağaza adı")["Satış tarixi"].agg(["min", "max", "nunique"])
eks["dövr (gün)"] = (eks["max"] - eks["min"]).dt.days + 1
print(eks.to_string())
# Kateqoriya qarışığı: hər formatda Kateqoriya 1 payı
qarisiq = d.groupby(["Format", "Kateqoriya 1"])["Xalis satış"].sum().unstack(0)
print((qarisiq / qarisiq.sum()).round(3).to_string())
bar_qrafik(format_["Mağaza-gün başına satış"],
           "Bir mağazanın bir iş günündə orta satışı, format üzrə (AZN)",
           "Mağaza-gün başına satış, AZN", "03_format_magaza_gun.png",
           vurgu=["Ekspress"], vurgu_reng=PIS, esas_reng=ESAS)

# --------------------------------------------------------------------------------------------------
# SUAL 3. GƏLİRƏ VƏ MİQDARA GÖRƏ ƏN BÖYÜK KATEQORİYA 1
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 3. Kateqoriya 1: gəlir və miqdar ===")
kat = d.groupby("Kateqoriya 1").agg(satis=("Xalis satış", "sum"), miqdar=("Miqdar", "sum"))
kat["Satış payı"] = kat["satis"] / kat["satis"].sum()
kat["Miqdar payı"] = kat["miqdar"] / kat["miqdar"].sum()
kat["Orta vahid qiyməti"] = kat["satis"] / kat["miqdar"]  # 1 ədədin orta xalis qiyməti
print(kat.sort_values("satis", ascending=False).to_string(float_format=lambda x: f"{x:,.3f}"))
print("Gəlirə görə 1-ci:", kat["satis"].idxmax(), "| Miqdara görə 1-ci:", kat["miqdar"].idxmax())
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 4.8))
for ax, sutun, bolen, basliq, vahid in [
        (ax1, "satis", 1e6, "Kateqoriya 1 üzrə ümumi satış (mln AZN)", "mln AZN"),
        (ax2, "miqdar", 1e3, "Kateqoriya 1 üzrə satılan miqdar (min ədəd)", "min ədəd")]:
    seriya = (kat[sutun] / bolen).sort_values()
    rengler = [ESAS if ad == "PHONES AND GADGETS" else BOZ for ad in seriya.index]
    ax.barh(seriya.index, seriya.values, color=rengler)
    for i, deyer in enumerate(seriya.values):
        ax.text(deyer, i, f" {deyer:,.1f}", va="center", fontsize=8)
    ax.set_title(basliq, fontsize=11, loc="left")
    ax.set_xlabel(vahid)
    ax.set_xlim(0, seriya.max() * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "04_kateqoriya_satis_miqdar.png")

# --------------------------------------------------------------------------------------------------
# SUAL 4. MÖVSÜMİLİK + 2024 APREL/İYUL YOXLAMASI (natamam data?)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 4a. Aylıq satış ===")
ay = d.groupby(["İl", "Ay nömrəsi"]).apply(olculer, include_groups=False)
ay["Gün sayı (satış olan)"] = d.groupby(["İl", "Ay nömrəsi"])["Satış tarixi"].nunique()
print(ay[["Ümumi satış", "Aktiv mağaza sayı", "Gün sayı (satış olan)", "Mağaza-gün sayı",
          "Mağaza-gün başına satış"]].to_string(float_format=lambda x: f"{x:,.0f}"))

print("\n=== SUAL 4b. Natamam data yoxlaması: hər gün neçə mağaza satış yazıb? ===")
# Ekspress mağazalar onsuz da hər gün işləmir (aşağıda), ona görə yoxlama Standart + Onlayn üzrədir
esas_mag = d[d["Format"] != "Ekspress"]
gunluk_magaza = esas_mag.groupby("Satış tarixi")["Mağaza kodu"].nunique()
# Hər mağaza üçün gözlənilən günlər = ilk satış günündən son satış gününə qədər hər gün
dovr = esas_mag.groupby("Mağaza kodu")["Satış tarixi"].agg(["min", "max"])
gozlenilen = []
for kod, setir in dovr.iterrows():
    for gun in pd.date_range(setir["min"], setir["max"]):
        gozlenilen.append((kod, gun))
gozlenilen = pd.DataFrame(gozlenilen, columns=["Mağaza kodu", "Satış tarixi"])
faktiki = esas_mag[["Mağaza kodu", "Satış tarixi"]].drop_duplicates()
gozlenilen = gozlenilen.merge(faktiki.assign(var=1), on=["Mağaza kodu", "Satış tarixi"], how="left")
gozlenilen["var"] = gozlenilen["var"].fillna(0)
gozlenilen["İl"] = gozlenilen["Satış tarixi"].dt.year
gozlenilen["Ay nömrəsi"] = gozlenilen["Satış tarixi"].dt.month
ortuk = gozlenilen.groupby(["İl", "Ay nömrəsi"])["var"].agg(["sum", "size"])
ortuk["Örtük %"] = ortuk["sum"] / ortuk["size"]  # açıq mağazaların neçə faiz günündə satış var
ortuk.columns = ["Satış olan mağaza-gün", "Gözlənilən mağaza-gün", "Örtük %"]
print(ortuk.to_string(float_format=lambda x: f"{x:,.3f}"))
il_ortuk = gozlenilen.groupby("İl")["var"].agg(["sum", "size"])
il_ortuk["boş"] = il_ortuk["size"] - il_ortuk["sum"]
print("İl üzrə: boş (satışsız) mağaza-gün sayı və örtük")
print(il_ortuk.assign(ortuk=il_ortuk["sum"] / il_ortuk["size"]).to_string())

# Ən pis dövr: 2024-03-29 — 2024-04-26 arası hər gün neçə mağaza satış yazıb, hansılar?
bosluq = esas_mag[(esas_mag["Satış tarixi"] >= "2024-03-29") & (esas_mag["Satış tarixi"] <= "2024-04-26")]
print(f"2024-03-29 — 04-26: gündə satış yazan mağaza sayı min {gunluk_magaza['2024-03-29':'2024-04-26'].min()}, "
      f"max {gunluk_magaza['2024-03-29':'2024-04-26'].max()} (bir gün əvvəl, 03-28: {gunluk_magaza['2024-03-28']}; "
      f"04-27: {gunluk_magaza['2024-04-27']})")
print("Bu dövrdə ən çox gün satış yazan mağazalar:")
print(bosluq.groupby("Mağaza adı")["Satış tarixi"].nunique().sort_values(ascending=False).head(5).to_string())
# Hər gün satış yazan Zabrat və Onlayn mağazada boşluq dövründə satış normal idimi?
for ad in ["Zabrat Mağazası", "Online Satış Mağazası"]:
    x = d[d["Mağaza adı"] == ad].groupby(["İl", "Ay nömrəsi"])["Xalis satış"].sum()
    print(f"  {ad}: 2024 Mart {x[(2024, 3)]:,.0f} | Aprel {x[(2024, 4)]:,.0f} | May {x[(2024, 5)]:,.0f} | "
          f"İyul {x[(2024, 7)]:,.0f} | 2025 Aprel {x[(2025, 4)]:,.0f} AZN")

# Boşluq günlərində Onlayn satış nə edir? Hər gün üçün fiziki mağazaların örtüyü (Onlayn xaric)
fiziki = gozlenilen[gozlenilen["Mağaza kodu"] != "BE-201"]
gunluk_ortuk = fiziki.groupby("Satış tarixi")["var"].mean()
onlayn_gun = d[d["Format"] == "Onlayn"].groupby("Satış tarixi")["Xalis satış"].sum()
az_gun = gunluk_ortuk[gunluk_ortuk < 0.5].index
tam_gun = gunluk_ortuk[gunluk_ortuk >= 0.95].index
print(f"Fiziki mağazaların yarıdan azının satış yazdığı gün: {len(az_gun)} | 95%+ yazdığı gün: {len(tam_gun)}")
print(f"Onlayn mağazanın gündəlik orta satışı: az örtüklü günlərdə {onlayn_gun.reindex(az_gun).mean():,.0f} AZN | "
      f"tam örtüklü günlərdə {onlayn_gun.reindex(tam_gun).mean():,.0f} AZN")
ortuk["Onlayn satış"] = d[d["Format"] == "Onlayn"].groupby(["İl", "Ay nömrəsi"])["Xalis satış"].sum()
print(ortuk[["Örtük %", "Onlayn satış"]].to_string(float_format=lambda x: f"{x:,.3f}"))
# Onlayn mağazanın 2 illik satışının nə qədəri örtüyü 90%-dən az olan aylara düşür (1-ci suala təsir)
zeif_aylar = ortuk["Örtük %"] < 0.9
print(f"Örtüyü 90%-dən az olan ay sayı: {zeif_aylar.sum()} | Onlayn satışın bu aylara düşən payı: "
      f"{ortuk.loc[zeif_aylar, 'Onlayn satış'].sum() / ortuk['Onlayn satış'].sum():.1%} "
      f"({ortuk.loc[zeif_aylar, 'Onlayn satış'].sum():,.0f} AZN)")

# Sənəd nömrəsi mağaza kodu ilə başlayır (BE-1022892109 → BE-102). Başqa mağazanın satışı onlayna yazılıbmı?
prefiks_eyni = d["Sənəd nömrəsi"].str[:6] == d["Mağaza kodu"]
print(f"Sənəd nömrəsinin ilk 6 simvolu = Mağaza kodu: {prefiks_eyni.mean():.4%} sətir "
      f"(uyğun gəlməyən {(~prefiks_eyni).sum()} sətir) | Onlayn mağazada: "
      f"{prefiks_eyni[d['Format'] == 'Onlayn'].mean():.4%}")

# Ədalətli YoY: yalnız HƏR İKİ ildə örtüyü 99%+ olan aylar (data tam olan aylar)
tam_aylar = [a for a in range(1, 13) if ortuk.loc[(2024, a), "Örtük %"] >= 0.99 and ortuk.loc[(2025, a), "Örtük %"] >= 0.99]
print("Hər iki ildə datası tam olan aylar:", [AYLAR[a - 1] for a in tam_aylar])
tam24 = ay.loc[[(2024, a) for a in tam_aylar], "Ümumi satış"].sum()
tam25 = ay.loc[[(2025, a) for a in tam_aylar], "Ümumi satış"].sum()
print(f"Bu aylarda: 2024 {tam24:,.2f} | 2025 {tam25:,.2f} | YoY {tam25 / tam24 - 1:+.2%}")
yoy = d[d["İl"] == 2025]["Xalis satış"].sum() / d[d["İl"] == 2024]["Xalis satış"].sum() - 1
print(f"Müqayisə üçün bütün il YoY: {yoy:+.2%}")
for a in tam_aylar:
    print(f"  {AYLAR[a - 1]}: 2024 {ay.loc[(2024, a), 'Ümumi satış']:,.0f} → 2025 {ay.loc[(2025, a), 'Ümumi satış']:,.0f} "
          f"({ay.loc[(2025, a), 'Ümumi satış'] / ay.loc[(2024, a), 'Ümumi satış'] - 1:+.1%})")

# Mövsümilik: 2025 (Yanvar istisna, datası 99%+ tamdır). Ayların gün sayı fərqlidir, ona görə gündə orta satış
ay25 = ay.loc[2025, "Ümumi satış"] / ay.loc[2025, "Gün sayı (satış olan)"]
ay25.index = AYLAR
print("2025: gündə orta satış, ay üzrə (sıralanmış). Yanvarın örtüyü "
      f"{ortuk.loc[(2025, 1), 'Örtük %']:.0%}-dir:")
print(ay25.sort_values(ascending=False).to_string(float_format=lambda x: f"{x:,.0f}"))
fev_dek = ay25.drop("Yanvar")
print(f"Fevral–Dekabr 2025: ən güclü {fev_dek.idxmax()} {fev_dek.max():,.0f}, ən zəif {fev_dek.idxmin()} "
      f"{fev_dek.min():,.0f} AZN/gün ({fev_dek.max() / fev_dek.min():.2f} dəfə)")
print(f"2025 aylıq ümumi satış: ən çox {ay.loc[2025, 'Ümumi satış'].idxmax()}-ci ay, ən az "
      f"{ay.loc[2025, 'Ümumi satış'].idxmin()}-ci ay")

# Qrafik 05: aylıq satış, iki il ayrı xətt
fig, ax = plt.subplots(figsize=(11, 4.8))
for il_, reng in [(2024, BOZ), (2025, ESAS)]:
    deyer = ay.loc[il_, "Ümumi satış"] / 1e6
    ax.plot(AYLAR, deyer.values, marker="o", color=reng, label=str(il_), linewidth=2)
for ay_no in [4, 7]:  # natamam data ayları
    ax.annotate("natamam data", (ay_no - 1, ay.loc[(2024, ay_no), "Ümumi satış"] / 1e6),
                textcoords="offset points", xytext=(0, -18), ha="center", fontsize=8, color=PIS)
ax.set_title("Aylıq ümumi satış, 2024 və 2025 (mln AZN)", fontsize=12, loc="left")
ax.set_ylabel("Ümumi satış, mln AZN")
ax.set_ylim(0, None)
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "05_ayliq_satis.png")

# Qrafik 06: hər gün neçə mağaza satış yazıb (Standart + Onlayn)
fig, ax = plt.subplots(figsize=(11, 4))
ax.plot(gunluk_magaza.index, gunluk_magaza.values, color=ESAS, linewidth=1)
ax.axvspan(pd.Timestamp("2024-03-29"), pd.Timestamp("2024-04-26"), color=PIS, alpha=0.15)
ax.text(pd.Timestamp("2024-05-20"), 8, "29.03–26.04:\n2–4 mağaza", ha="left", fontsize=8, color=PIS)
ax.set_title("Hər gün satış yazan mağaza sayı (Standart + Onlayn, ədəd)", fontsize=12, loc="left")
ax.set_ylabel("Mağaza sayı, ədəd")
ax.set_ylim(0, None)
ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "06_gunluk_aktiv_magaza.png")

# Qrafik 07: ay üzrə fiziki mağazaların örtüyü və Onlayn satış (boşluq aylarında Onlayn sıçrayır)
etiket = [f"{il_}-{a:02d}" for il_, a in ortuk.index]
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 6), sharex=True)
ax1.bar(etiket, ortuk["Örtük %"] * 100, color=[PIS if x < 0.9 else ESAS for x in ortuk["Örtük %"]])
ax1.set_title("Yuxarı: açıq mağazaların satış yazdığı günlərin payı (%). Aşağı: Onlayn mağazanın satışı (mln AZN)",
              fontsize=11, loc="left")
ax1.set_ylabel("Örtük, %")
ax1.set_ylim(0, 105)
ax2.bar(etiket, ortuk["Onlayn satış"] / 1e6, color=[PIS if x < 0.9 else BOZ for x in ortuk["Örtük %"]])
ax2.set_ylabel("Onlayn satış, mln AZN")
ax2.tick_params(axis="x", rotation=90, labelsize=8)
for ax in (ax1, ax2):
    ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "07_ortuk_ve_onlayn.png")

# --------------------------------------------------------------------------------------------------
# SUAL 5. TOP 10 BREND (Brendsiz çıxarılır, DAX: Top 10 brend satışı)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 5. Top 10 brend ===")
brend = d.groupby("Brend")["Xalis satış"].sum().sort_values(ascending=False)
real_brend = brend.drop("Brendsiz")
top10 = real_brend.head(10)
print((top10 / UMUMI).to_string(float_format=lambda x: f"{x:.2%}"))
print(f"Top 10 brend: {top10.sum():,.2f} AZN = {top10.sum() / UMUMI:.2%}")
print(f"SAMSUNG tək: {brend['SAMSUNG'] / UMUMI:.2%} | Top 3 (SAMSUNG, BOSCH, LG): {real_brend.head(3).sum() / UMUMI:.2%}")
print(f"Satışı olan real brend sayı: {(real_brend > 0).sum()} | qalan {len(real_brend) - 10} brend: "
      f"{real_brend.iloc[10:].sum() / UMUMI:.2%} | Brendsiz: {brend['Brendsiz'] / UMUMI:.2%}")
assert round(top10.sum() / UMUMI, 4) == 0.8013
bar_qrafik(top10 / 1e6, "Top 10 brend üzrə ümumi satış, 2024–2025 (mln AZN). Cəmi 80,1%",
           "Ümumi satış, mln AZN", "08_top10_brend.png", vurgu=["SAMSUNG"], format_="{:,.1f}")

# Top 10 məhsul (məhsul adı yoxdur, kod + brend + Kateqoriya 3)
mehsul = d.groupby(["Məhsul kodu", "Brend", "Kateqoriya 3"]).agg(
    satis=("Xalis satış", "sum"), miqdar=("Miqdar", "sum")).sort_values("satis", ascending=False)
print("Top 10 məhsul:")
print(mehsul.head(10).to_string(float_format=lambda x: f"{x:,.2f}"))
print(f"Top 10 məhsul payı: {mehsul['satis'].head(10).sum() / UMUMI:.2%} | onlardan SAMSUNG: "
      f"{(mehsul.head(10).index.get_level_values('Brend') == 'SAMSUNG').sum()}")

# --------------------------------------------------------------------------------------------------
# SUAL 6. MAĞAZAYA VƏ YA MƏHSULA BAĞLANMAYAN SƏTİRLƏR
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 6. Bağlanmayan sətirlər ===")
baglanmayan = s[magazasiz | mehsulsuz]
print(f"Mağazaya bağlanmayan: {magazasiz.sum()} | məhsula bağlanmayan: {mehsulsuz.sum()} | "
      f"cəmi {len(baglanmayan)} sətir, {baglanmayan['Xalis satış'].sum():,.2f} AZN "
      f"({baglanmayan['Xalis satış'].sum() / UMUMI:.6%} ümumi satışın)")
print(baglanmayan[["Satış tarixi", "Sənəd nömrəsi", "Mağaza kodu", "Məhsul kodu", "Xalis satış"]].to_string())
assert magazasiz.sum() == 0 and mehsulsuz.sum() == 2 and baglanmayan["Xalis satış"].sum() == 69
# Xam haldakı rəqəmlər 01_kesfiyyat.py-nin çıxışındandır (01_kesfiyyat.md, "Açar" cədvəli). Son addım bu skriptdəndir
addimlar = pd.Series({"Xam (rəqəm ≠ mətn)": 293530, "Hamısı mətn": 102786, "+ boşluqlar silindi": 56782,
                      "+ öndəki ' silindi": 31396, "+ öndəki Kod: silindi": int(mehsulsuz.sum())})
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(addimlar.index, addimlar.values, color=[BOZ] * 4 + [ESAS])
for i, deyer in enumerate(addimlar.values):
    ax.text(i, deyer, f"{deyer:,}".replace(",", " "), ha="center", va="bottom", fontsize=9)
ax.set_title("Məhsula bağlanmayan satış sətri, təmizləmə addımları üzrə (ədəd)", fontsize=12, loc="left")
ax.set_ylabel("Sətir sayı, ədəd")
ax.tick_params(axis="x", labelsize=8)
ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "09_baglanmayan_setir.png")

# --------------------------------------------------------------------------------------------------
# ƏLAVƏ NƏTİCƏLƏR (tapşırıq soruşmur, amma rəhbərlik üçün maraqlıdır)
# --------------------------------------------------------------------------------------------------
print("\n=== Əlavə A. Ödəmə növü: kredit ===")
odeme = d.groupby("Ödəmə tip əsas")["Xalis satış"].sum()
print((odeme / UMUMI).to_string(float_format=lambda x: f"{x:.2%}"))
for tip, g in satis.groupby("Ödəmə tip əsas"):
    print(f"  {tip}: orta çek {g['Xalis satış'].sum() / g['Sənəd nömrəsi'].nunique():,.2f} AZN, "
          f"çek sayı {g['Sənəd nömrəsi'].nunique():,}")
# Hər Kateqoriya 1-də satışın neçə faizi kreditlədir (qaytarmasız)
kredit = satis.groupby(["Kateqoriya 1", "Ödəmə tip əsas"])["Xalis satış"].sum().unstack()
kredit_pay = kredit["Kredit"] / kredit.sum(axis=1)
print(kredit_pay.sort_values(ascending=False).to_string(float_format=lambda x: f"{x:.1%}"))
bar_qrafik(kredit_pay * 100, "Kreditlə satışın payı, Kateqoriya 1 üzrə (%, qaytarmasız satış)",
           "Kreditlə ödənən satış, %", "10_kredit_payi_kateqoriya.png",
           vurgu=kredit_pay[kredit_pay > 0.6].index, format_="{:.1f}%")

print("\n=== Əlavə B. Endirim artımı (2024 → 2025) ===")
endirim = d.groupby(["Kateqoriya 1", "İl"]).apply(
    lambda g: g["Endirim"].sum() / g["Brutto satış"].sum(), include_groups=False).unstack()
endirim["fərq (faiz bəndi)"] = (endirim[2025] - endirim[2024]) * 100
print(endirim.sort_values("fərq (faiz bəndi)", ascending=False).to_string(float_format=lambda x: f"{x:.3f}"))
brutto_il = d.groupby("İl")["Brutto satış"].sum()
endirim_il = d.groupby("İl")["Endirim"].sum()
print(f"Endirim faizi: 2024 {endirim_il[2024] / brutto_il[2024]:.2%} → 2025 {endirim_il[2025] / brutto_il[2025]:.2%}")
print(f"Brutto satış artımı {brutto_il[2025] / brutto_il[2024] - 1:+.2%} | endirim məbləği artımı "
      f"{endirim_il[2025] / endirim_il[2024] - 1:+.2%}")
fig, ax = plt.subplots(figsize=(10, 4.8))
sirali = endirim.sort_values(2025)
y = range(len(sirali))
ax.barh([i - 0.2 for i in y], sirali[2024] * 100, height=0.4, color=BOZ, label="2024")
ax.barh([i + 0.2 for i in y], sirali[2025] * 100, height=0.4, color=ESAS, label="2025")
ax.set_yticks(list(y), sirali.index)
ax.set_title("Endirim faizi, Kateqoriya 1 üzrə, 2024 və 2025 (%)", fontsize=12, loc="left")
ax.set_xlabel("Endirim / brutto satış, %")
ax.legend(frameon=False)
ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "11_endirim_kateqoriya_il.png")

print("\n=== Əlavə C. Həftənin günü (mağaza-gün başına satış) ===")
# Yalnız datası tam olan dövr: 2025-02-01 — 2025-12-31 (boşluq günləri nəticəni pozmasın)
tam_dovr = d[d["Satış tarixi"] >= "2025-02-01"]
hg = tam_dovr.groupby("Həftənin günü nömrəsi").apply(olculer, include_groups=False)["Mağaza-gün başına satış"]
hg.index = GUNLER
print(hg.to_string(float_format=lambda x: f"{x:,.0f}"))
print(f"C.a.+Cümə vs Şənbə+Bazar: {hg[['C.a.', 'Cümə']].mean():,.0f} vs {hg[['Şənbə', 'Bazar']].mean():,.0f} "
      f"({hg[['C.a.', 'Cümə']].mean() / hg[['Şənbə', 'Bazar']].mean() - 1:+.1%})")
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(hg.index, hg.values / 1e3, color=[ESAS if g in ["C.a.", "Cümə"] else BOZ for g in hg.index])
for i, deyer in enumerate(hg.values / 1e3):
    ax.text(i, deyer, f"{deyer:,.1f}", ha="center", va="bottom", fontsize=9)
ax.set_title("Bir mağazanın bir gündə orta satışı, həftənin günü üzrə, Fev–Dek 2025 (min AZN)", fontsize=12, loc="left")
ax.set_ylabel("Mağaza-gün başına satış, min AZN")
ax.spines[["top", "right"]].set_visible(False)
saxla(fig, "12_heftenin_gunu.png")

print("\n=== Əlavə D. Yeni mağazalar (2025 Oktyabr–Noyabr) ===")
ilk_satis = d.groupby("Mağaza adı")["Satış tarixi"].min()
yeni = ilk_satis[ilk_satis >= "2025-10-01"].sort_values()
print(yeni.to_string())
dek25 = d[(d["İl"] == 2025) & (d["Ay nömrəsi"] == 12)]
dek_mg = dek25.groupby("Mağaza adı").apply(olculer, include_groups=False)["Mağaza-gün başına satış"]
print(f"2025 Dekabr, mağaza-gün başına satış: yeni 4 mağazanın ortası "
      f"{olculer(dek25[dek25['Mağaza adı'].isin(yeni.index)])['Mağaza-gün başına satış']:,.0f} | "
      f"Standart mağazaların ortası {olculer(dek25[dek25['Format'] == 'Standart'])['Mağaza-gün başına satış']:,.0f}")
print(dek_mg[yeni.index].to_string(float_format=lambda x: f"{x:,.0f}"))
yeni_satis = d[d["Mağaza adı"].isin(yeni.index) & (d["İl"] == 2025)]
q4 = d[(d["İl"] == 2025) & (d["Ay nömrəsi"] >= 10)]["Xalis satış"].sum()
print(f"Yeni 4 mağazanın satışı (2025): {yeni_satis['Xalis satış'].sum():,.2f} AZN = "
      f"{yeni_satis['Xalis satış'].sum() / q4:.2%} 2025 Q4 satışının")

print("\n=== Əlavə E (bonus). İlin ən güclü günləri ===")
gun = d.groupby("Satış tarixi")["Xalis satış"].sum()
top_gun = gun.sort_values(ascending=False).head(10)
for tarix, deyer in top_gun.items():
    print(f"  {tarix.date()} ({GUNLER[tarix.day_of_week]}): {deyer:,.0f} AZN")
# 8 Mart: Qadınlar günü. 7–8 mart satışını həmin ilin martının qalan günlərinin ortası ilə müqayisə et
for il_ in [2024, 2025]:
    mart = gun[(gun.index.year == il_) & (gun.index.month == 3)]
    bayram = mart[mart.index.day.isin([7, 8])]
    qalan = mart[~mart.index.day.isin([7, 8])]
    if il_ == 2024:
        qalan = qalan[qalan.index.day <= 28]  # 29–31 mart 2024 natamam datadır
    print(f"  {il_}: 7–8 Mart gündə orta {bayram.mean():,.0f} AZN vs Martın qalan günləri {qalan.mean():,.0f} "
          f"({bayram.mean() / qalan.mean():.1f} dəfə)")
# 8 Mart-da nə alınır? 7–8 Mart iki il birlikdə vs bütün il: Kateqoriya 2 payı
bayram_gunleri = d["Satış tarixi"].isin(pd.to_datetime(["2024-03-07", "2024-03-08", "2025-03-07", "2025-03-08"]))
k2_bayram = d[bayram_gunleri].groupby("Kateqoriya 2")["Xalis satış"].sum()
k2_il = d.groupby("Kateqoriya 2")["Xalis satış"].sum()
muqayise = pd.DataFrame({"7–8 Mart payı": k2_bayram / k2_bayram.sum(), "İl payı": k2_il / k2_il.sum()})
muqayise["artım (dəfə)"] = muqayise["7–8 Mart payı"] / muqayise["İl payı"]
print(muqayise.sort_values("7–8 Mart payı", ascending=False).head(8).to_string(float_format=lambda x: f"{x:.3f}"))
# Noyabr sonu (Black Friday həftəsi): 26–28 noyabr
for il_ in [2024, 2025]:
    nov = gun[(gun.index.year == il_) & (gun.index.month == 11)]
    print(f"  {il_} Noyabr: 26–28 noyabr gündə orta {nov[nov.index.day.isin([26, 27, 28])].mean():,.0f} AZN vs "
          f"ayın ortası {nov.mean():,.0f}")
etiketler = [f"{t.strftime('%d.%m.%Y')} ({GUNLER[t.day_of_week]})" for t in top_gun.index]
seriya = pd.Series(top_gun.values / 1e6, index=etiketler)
vurgu = [e for e in etiketler if e.startswith(("07.03", "08.03", "26.11", "27.11", "28.11"))]
bar_qrafik(seriya, "Ən çox satış olan 10 gün, 2024–2025 (mln AZN). Mavi = 8 Mart və Noyabr sonu",
           "Günlük ümumi satış, mln AZN", "13_en_guclu_gunler.png", vurgu=vurgu, format_="{:,.2f}")

print("\n=== Əlavə F. Konsentrasiya: mağaza və brend ===")
print(f"Satışın yarısını neçə mağaza verir: {(magaza.cumsum() / UMUMI < 0.5).sum() + 1} (35-dən)")
print(f"Satışın yarısını neçə brend verir: {(real_brend.cumsum() / UMUMI < 0.5).sum() + 1}")

# --------------------------------------------------------------------------------------------------
# DASHBOARD ÜÇÜN YOXLAMA RƏQƏMLƏRİ (04_dashboard_plani.md-də "yoxlama rəqəmi")
# --------------------------------------------------------------------------------------------------
print("\n=== Dashboard yoxlama rəqəmləri ===")
hamisi = olculer(d)
print(f"Yeni ölçü 'Mağaza-gün sayı' (filtrsiz kart): {hamisi['Mağaza-gün sayı']:,.0f} | "
      f"'Mağaza-gün başına satış': {hamisi['Mağaza-gün başına satış']:,.2f} AZN")
il_cedvel = d.groupby("İl").apply(olculer, include_groups=False)
print(il_cedvel[["Mağaza-gün sayı", "Mağaza-gün başına satış"]].to_string(float_format=lambda x: f"{x:,.2f}"))
# Kateqoriya 1 × İl matrisi (Səhifə 3)
kat_il = d.pivot_table(index="Kateqoriya 1", columns="İl", values="Xalis satış", aggfunc="sum")
kat_il["artım %"] = kat_il[2025] / kat_il[2024] - 1
print(kat_il.sort_values(2025, ascending=False).to_string(float_format=lambda x: f"{x:,.2f}"))
# Drill-through və tooltip nümunəsi: Nərimanov Mağazası
ner = d[d["Mağaza adı"] == "Nərimanov Mağazası"]
ner_olcu = olculer(ner)
print(f"Nərimanov: Ümumi satış {ner_olcu['Ümumi satış']:,.2f} | Pay {ner_olcu['Ümumi satış'] / UMUMI:.2%} | "
      f"Orta çek {ner_olcu['Orta çek']:,.2f} | Çek sayı {ner_olcu['Çek sayı']:,.0f} | Satılan miqdar "
      f"{ner_olcu['Satılan miqdar']:,.0f} | Qaytarma faizi {ner_olcu['Qaytarma faizi']:.2%} | "
      f"Mağaza-gün {ner_olcu['Mağaza-gün sayı']:,.0f} | Mağaza-gün başına satış {ner_olcu['Mağaza-gün başına satış']:,.2f}")
print(ner.groupby("İl")["Xalis satış"].sum().to_string(float_format=lambda x: f"{x:,.2f}"))
ner_kat = ner.groupby("Kateqoriya 1")["Xalis satış"].sum().sort_values(ascending=False)
print((ner_kat / ner_kat.sum()).head(3).to_string(float_format=lambda x: f"{x:.1%}"))
print(ner.groupby("Brend")["Xalis satış"].sum().sort_values(ascending=False).head(3).to_string(
    float_format=lambda x: f"{x:,.2f}"))
# Ödəmə növü üzrə ümumi satış (Səhifə 1)
print(odeme.to_string(float_format=lambda x: f"{x:,.2f}"))

print("\nHazırdır.")
