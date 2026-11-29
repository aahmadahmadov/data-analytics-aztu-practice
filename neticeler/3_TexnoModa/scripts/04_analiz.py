# 04_analiz.py — rəhbərliyin suallarına rəqəmlə cavab + qrafiklər
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/3_TexnoModa/scripts/04_analiz.py
# Oxuyur: temiz_data/*.csv. Yazır: yalnız qrafikler/*.png
# Ölçülər 03_model_ve_dax.md-dəki DAX ölçüləri ilə EYNİ məntiqlə hesablanır (eyni adlarla).
import os

import matplotlib
matplotlib.use("Agg")  # ekran açmadan .png faylına çək
import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
pd.set_option("display.max_rows", 100)

YOL = "neticeler/3_TexnoModa/temiz_data/"
QRAFIK = "neticeler/3_TexnoModa/qrafikler/"
os.makedirs(QRAFIK, exist_ok=True)

# Rənglər: bir əsas (mavi), boz, qırmızı yalnız "pis", yaşıl yalnız "yaxşı" üçün
ESAS = "#2E6F9E"
BOZ = "#B0B0B0"
PIS = "#C0392B"
YAXSI = "#27864A"

AYLAR = ["Yan", "Fev", "Mar", "Apr", "May", "İyn", "İyl", "Avq", "Sen", "Okt", "Noy", "Dek"]

# --------------------------------------------------------------------------------------------------
# 0. DATANI OXU VƏ BİRLƏŞDİR (Power BI-dakı model əlaqələri kimi)
# --------------------------------------------------------------------------------------------------
s = pd.read_csv(YOL + "Satislar.csv", parse_dates=["Tarix"])
q = pd.read_csv(YOL + "Qaytarmalar.csv", parse_dates=["Tarix"])
m = pd.read_csv(YOL + "Mehsullar.csv")
f = pd.read_csv(YOL + "Filiallar.csv")
k = pd.read_csv(YOL + "Kampaniyalar.csv", parse_dates=["Başlama", "Bitmə"])

# Tarix cədvəlinin "Kampaniya" sütunu: gün hansı kampaniyanın aralığına düşür (03-dəki DAX kimi)
tarix = pd.DataFrame({"Date": pd.date_range("2024-01-01", "2026-01-31", freq="D")})
tarix["Kampaniya"] = None
for _, kamp in k.iterrows():
    tarix.loc[(tarix["Date"] >= kamp["Başlama"]) & (tarix["Date"] <= kamp["Bitmə"]), "Kampaniya"] = kamp["Kampaniya"]
tarix["Gün növü"] = tarix["Kampaniya"].isna().map({True: "Adi gün", False: "Kampaniya günü"})

# Hər satış sətrinin yanına məhsul, filial və gün məlumatını qoy
mehsul_sut = ["Kod", "Maya dəyəri", "Kateqoriya", "Alt-kateqoriya", "Məhsul (kod)"]
s = s.merge(m[mehsul_sut], left_on="Məhsul kodu", right_on="Kod", how="left")
s = s.merge(f[["Filial kodu", "Filial adı", "Kanal", "Sahə (m²)", "İşçi sayı"]], on="Filial kodu", how="left")
s = s.merge(tarix, left_on="Tarix", right_on="Date", how="left")
q = q.merge(m[mehsul_sut], left_on="Məhsul kodu", right_on="Kod", how="left")
assert len(s) == 139014 and len(q) == 6528  # birləşmədə sətir artmamalıdır

# Köməkçi sütunlar (DAX-da bunlar SUMX + RELATED ilə ölçünün içində hesablanır)
s["Maya"] = s["Miqdar"] * s["Maya dəyəri"]
s["Mənfəət"] = s["Xalis satış"] - s["Maya"]
q["Maya"] = q["Say"] * q["Maya dəyəri"]
s["İl"] = s["Tarix"].dt.year
s["Ay"] = s["Tarix"].dt.month
s["Filial"] = s["Filial kodu"] + " " + s["Filial adı"]

# Yoxlama: ümumi rəqəmlər 03-cü mərhələnin cavab açarı ilə eyni olmalıdır
assert round(s["Xalis satış"].sum(), 2) == 40788701.53
assert round(s["Mənfəət"].sum(), 2) == 11186237.52
assert s["Sifariş No"].nunique() == 91453
assert round(q["Geri ödəniş"].sum(), 2) == 1476835.53
print("Ümumi rəqəmlər 03-cü mərhələ ilə eynidir: OK")


# Bir sütun üzrə əsas satış ölçüləri (Power BI-da: sətirdə sütun, dəyərlərdə ölçülər)
def olculer(cedvel, sutun):
    netice = cedvel.groupby(sutun).agg(**{
        "Xalis satış": ("Xalis satış", "sum"),
        "Mənfəət": ("Mənfəət", "sum"),
        "Sifariş sayı": ("Sifariş No", "nunique"),
        "Satış sətri sayı": ("Sətir açarı", "count"),
        "Gün": ("Tarix", "nunique"),
    })
    netice["Mənfəət marjası"] = netice["Mənfəət"] / netice["Xalis satış"]
    netice["Orta səbət dəyəri"] = netice["Xalis satış"] / netice["Sifariş sayı"]
    netice["Gündəlik orta satış"] = netice["Xalis satış"] / netice["Gün"]
    # Yeni ölçü (dashboard planında): Gündəlik orta mənfəət = Mənfəət / satış olan gün sayı
    netice["Gündəlik orta mənfəət"] = netice["Mənfəət"] / netice["Gün"]
    return netice


# Üfüqi, sıralanmış bar qrafiki (ən böyük yuxarıda). "pisler"/"yaxsilar" siyahısındakı barlar rənglənir
def bar_qrafik(seriya, basliq, x_etiket, fayl, pisler=(), yaxsilar=(), format_="{:,.0f}", xett=None):
    seriya = seriya.sort_values()
    rengler = [PIS if ad in pisler else YAXSI if ad in yaxsilar else ESAS for ad in seriya.index]
    fig, ax = plt.subplots(figsize=(9, max(3.5, 0.42 * len(seriya) + 1.2)))
    ax.barh([str(i) for i in seriya.index], seriya.values, color=rengler)
    for i, deyer in enumerate(seriya.values):
        # mənfi barda etiket barın sol ucuna yazılır
        ax.text(deyer, i, f" {format_.format(deyer)} ", va="center", fontsize=9, ha="right" if deyer < 0 else "left")
    if xett is not None:  # müqayisə xətti (məs. "adi gün" səviyyəsi)
        ax.axvline(xett[0], color="#333333", linestyle="--", linewidth=1)
        ax.text(xett[0], len(seriya) - 0.4, " " + xett[1], fontsize=8, color="#333333")
    ax.set_title(basliq, fontsize=12, loc="left")
    ax.set_xlabel(x_etiket)
    ax.set_xlim(min(0, seriya.min() * 1.7), seriya.max() * 1.2)  # ox 0-dan başlayır (mənfi varsa, ondan)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(QRAFIK + fayl, dpi=120)
    plt.close(fig)
    print(f"  qrafik: qrafikler/{fayl}")


# Xətt qrafikini fayla yaz (ox, başlıq, kənar xətlər eyni stildə)
def xett_saxla(fig, ax, basliq, y_etiket, fayl):
    ax.set_title(basliq, fontsize=12, loc="left")
    ax.set_ylabel(y_etiket)
    ax.legend(fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(QRAFIK + fayl, dpi=120)
    plt.close(fig)
    print(f"  qrafik: qrafikler/{fayl}")


UMUMI_SATIS = s["Xalis satış"].sum()
UMUMI_MENFEET = s["Mənfəət"].sum()

# --------------------------------------------------------------------------------------------------
# SUAL 1. HANSI KATEQORİYA DAHA GƏLİRLİDİR?
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 1. Hansı kateqoriya daha gəlirlidir? ===")
kat = olculer(s, "Kateqoriya").sort_values("Mənfəət", ascending=False)
kat["Satış payı"] = kat["Xalis satış"] / UMUMI_SATIS
kat["Mənfəət payı"] = kat["Mənfəət"] / UMUMI_MENFEET
# Qaytarmalar kateqoriya üzrə (Qaytarmalar → Mehsullar əlaqəsi var, bu düzgündür)
kq = q.groupby("Kateqoriya").agg(qs=("Qaytarma ID", "count"), geri=("Geri ödəniş", "sum"), maya=("Maya", "sum"))
kat["Qaytarma faizi"] = kq["qs"] / kat["Satış sətri sayı"]
kat["Qaytarmadan sonra mənfəət"] = kat["Mənfəət"] - kq["geri"] + kq["maya"]
print(kat[["Xalis satış", "Satış payı", "Mənfəət", "Mənfəət payı", "Mənfəət marjası", "Orta səbət dəyəri",
           "Qaytarma faizi", "Qaytarmadan sonra mənfəət"]].round(4).to_string())

alt = olculer(s, ["Kateqoriya", "Alt-kateqoriya"]).sort_values("Mənfəət", ascending=False)
alt["Mənfəət payı"] = alt["Mənfəət"] / UMUMI_MENFEET
print("\nAlt-kateqoriya üzrə (mənfəətə görə):")
print(alt[["Xalis satış", "Mənfəət", "Mənfəət payı", "Mənfəət marjası"]].round(4).to_string())
# Hər 100 AZN satışdan qalan mənfəət: geyim vs elektronika
print(f"100 AZN satışdan mənfəət: Geyim {kat.loc['Geyim', 'Mənfəət marjası'] * 100:.1f} AZN, "
      f"Elektronika {kat.loc['Elektronika', 'Mənfəət marjası'] * 100:.1f} AZN")

# Qrafik: kateqoriya üzrə satış payı və mənfəət payı yan-yana
fig, ax = plt.subplots(figsize=(9, 3.8))
sira = kat.sort_values("Xalis satış").index
y = range(len(sira))
ax.barh([i + 0.2 for i in y], kat.loc[sira, "Satış payı"] * 100, height=0.4, color=BOZ, label="Satış payı")
ax.barh([i - 0.2 for i in y], kat.loc[sira, "Mənfəət payı"] * 100, height=0.4, color=ESAS, label="Mənfəət payı")
for i, ad in enumerate(sira):
    ax.text(kat.loc[ad, "Satış payı"] * 100, i + 0.2, f" {kat.loc[ad, 'Satış payı']:.1%}", va="center", fontsize=9)
    ax.text(kat.loc[ad, "Mənfəət payı"] * 100, i - 0.2,
            f" {kat.loc[ad, 'Mənfəət payı']:.1%} (marja {kat.loc[ad, 'Mənfəət marjası']:.1%})", va="center", fontsize=9)
ax.set_yticks(list(y), list(sira))
ax.set_xlim(0, 100)
ax.set_xlabel("Ümumi rəqəmdə pay (%)")
xett_saxla(fig, ax, "Kateqoriya: satış payı və mənfəət payı, 2024–2025 (%)", "", "01_kateqoriya_satis_menfeet.png")

bar_qrafik(alt["Mənfəət marjası"].droplevel(0) * 100, "Alt-kateqoriya üzrə mənfəət marjası, 2024–2025 (%)",
           "Mənfəət marjası (%)", "02_altkateqoriya_marja.png", pisler=("Kompüter", "Telefonlar"), format_="{:.1f}%")

# --------------------------------------------------------------------------------------------------
# SUAL 2. HANSI FİLİAL DAHA GƏLİRLİDİR?
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 2. Hansı filial daha gəlirlidir? ===")
fil = olculer(s, "Filial").sort_values("Mənfəət", ascending=False)
fil["Mənfəət payı"] = fil["Mənfəət"] / UMUMI_MENFEET
print(fil[["Xalis satış", "Mənfəət", "Mənfəət payı", "Mənfəət marjası", "Sifariş sayı", "Orta səbət dəyəri"]]
      .round(4).to_string())

# 2025: filiallar fərqli gün işləyib (F05 2025-04-01-də açılıb) — ona görə "gündəlik" və "m² başına" müqayisə
f25 = olculer(s[s["İl"] == 2025], "Filial")
f25 = f25.join(s.groupby("Filial")[["Sahə (m²)", "İşçi sayı"]].first())
f25["İllik mənfəət / m²"] = f25["Gündəlik orta mənfəət"] * 365 / f25["Sahə (m²)"]
f25["İllik mənfəət / işçi"] = f25["Gündəlik orta mənfəət"] * 365 / f25["İşçi sayı"]
print("\n2025, işlənən gün nəzərə alınmaqla:")
print(f25[["Gün", "Gündəlik orta satış", "Gündəlik orta mənfəət", "İllik mənfəət / m²", "İllik mənfəət / işçi"]]
      .sort_values("Gündəlik orta mənfəət", ascending=False).round(1).to_string())

# YoY filial üzrə (DAX: YoY artım %, sətirdə Filial adı, İl = 2025)
fil_il = s.pivot_table(index="Filial", columns="İl", values="Xalis satış", aggfunc="sum")
fil_il["YoY artım %"] = (fil_il[2025] - fil_il[2024]) / fil_il[2024]
print("\nFilial × İl (xalis satış) və YoY:")
print(fil_il.round(4).to_string())

bar_qrafik(fil["Mənfəət"] / 1e6, "Filial üzrə mənfəət, 2024–2025 (mln AZN)", "Mənfəət (mln AZN)",
           "03_filial_menfeet.png", format_="{:.2f}")
yoy = fil_il["YoY artım %"].dropna() * 100
bar_qrafik(yoy, "Filial üzrə satış artımı, 2025 vs 2024 (%) — F05 2025-də açıldığı üçün yoxdur",
           "YoY artım (%)", "04_filial_yoy.png", pisler=[i for i in yoy.index if yoy[i] < 0],
           yaxsilar=[i for i in yoy.index if yoy[i] > 0], format_="{:+.1f}%")

# --------------------------------------------------------------------------------------------------
# SUAL 3. KAMPANİYALAR NƏ QƏDƏR TƏSİRLİ OLUB? (satış artımı VƏ mənfəət)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 3. Kampaniyalar nə qədər təsirli olub? ===")
# Müqayisə bazası: həmin ilin adi günü (DAX "Kampaniya effekti %" kimi)
adi = olculer(s[s["Gün növü"] == "Adi gün"], "İl")
print("Adi gün ortası (müqayisə bazası):")
print(adi[["Gün", "Gündəlik orta satış", "Gündəlik orta mənfəət", "Mənfəət marjası"]].round(2).to_string())

kmp = olculer(s[s["Gün növü"] == "Kampaniya günü"], ["İl", "Kampaniya"])
kmp["Adi gün satışı"] = [adi.loc[il, "Gündəlik orta satış"] for il, _ in kmp.index]
kmp["Adi gün mənfəəti"] = [adi.loc[il, "Gündəlik orta mənfəət"] for il, _ in kmp.index]
kmp["Kampaniya effekti %"] = (kmp["Gündəlik orta satış"] - kmp["Adi gün satışı"]) / kmp["Adi gün satışı"]
kmp["Mənfəət effekti %"] = (kmp["Gündəlik orta mənfəət"] - kmp["Adi gün mənfəəti"]) / kmp["Adi gün mənfəəti"]
# Əlavə mənfəət = (kampaniya gününün mənfəəti − adi günün mənfəəti) × gün sayı
kmp["Əlavə mənfəət (AZN)"] = (kmp["Gündəlik orta mənfəət"] - kmp["Adi gün mənfəəti"]) * kmp["Gün"]
# Endirim məbləği: yalnız kampaniya açarlı (endirim alan) satışlar
s["Endirim məbləği"] = s["Miqdar"] * s["Vahid qiymət"] - s["Xalis satış"]   # DAX: [Brüt satış] - [Xalis satış]
endirim = s[s["Kampaniya açarı"].notna()].groupby("Kampaniya açarı")["Endirim məbləği"].sum()
kmp["Endirim məbləği"] = [endirim[f"{ad} {il}"] for il, ad in kmp.index]
print("\nKampaniya × İl (bütün mağaza, kampaniya günləri vs həmin ilin adi günü):")
print(kmp[["Gün", "Gündəlik orta satış", "Kampaniya effekti %", "Mənfəət marjası", "Gündəlik orta mənfəət",
           "Mənfəət effekti %", "Əlavə mənfəət (AZN)", "Endirim məbləği"]].round(4).to_string())
print(f"Kampaniyaların cəmi əlavə mənfəəti (2 il): {kmp['Əlavə mənfəət (AZN)'].sum():,.2f} AZN")
print(f"Kampaniya endirimlərinin cəmi (2 il): {endirim.sum():,.2f} AZN")
print("Kampaniya üzrə 2 ilin əlavə mənfəəti:", kmp.groupby(level=1)["Əlavə mənfəət (AZN)"].sum().round(2).to_dict())

# Black Friday-də kateqoriya üzrə marja: hansı kateqoriya zərərlə satılıb?
bf = olculer(s[s["Kampaniya"] == "Black Friday"], "Kateqoriya")
print("\nBlack Friday (2 il, 14 gün) kateqoriya üzrə:")
print(bf[["Xalis satış", "Mənfəət", "Mənfəət marjası"]].round(4).to_string())

# Əhatə nəzərə alınmaqla effekt: kampaniya yalnız öz kateqoriyasında ölçülür
ehate = {"Hamısı": s["Kateqoriya"].notna(), "Elektronika": s["Kateqoriya"] == "Elektronika",
         "Geyim": s["Kateqoriya"] == "Geyim",
         "Geyim > Uşaq": (s["Kateqoriya"] == "Geyim") & (s["Alt-kateqoriya"] == "Uşaq")}
print("\nƏhatə üzrə effekt (yalnız endirim alan kateqoriyada, həmin ilin adi günü ilə):")
setirler = []
for _, kamp in k.iterrows():
    il = kamp["Başlama"].year
    sahe = s[ehate[kamp["Əhatə"]] & (s["İl"] == il)]
    gunler = sahe[sahe["Kampaniya"] == kamp["Kampaniya"]]
    adi_g = sahe[sahe["Gün növü"] == "Adi gün"]
    kamp_gun = gunler["Xalis satış"].sum() / gunler["Tarix"].nunique()
    adi_gun = adi_g["Xalis satış"].sum() / adi_g["Tarix"].nunique()
    setirler.append({"Kampaniya": kamp["Kampaniya açarı"], "Əhatə": kamp["Əhatə"],
                     "Endirim": kamp["Endirim"], "Effekt (əhatədə) %": (kamp_gun - adi_gun) / adi_gun,
                     "Marja (əhatədə)": gunler["Mənfəət"].sum() / gunler["Xalis satış"].sum()})
ehate_cedv = pd.DataFrame(setirler).set_index("Kampaniya")
print(ehate_cedv.round(4).to_string())

# Yay endirimi 2025 yalnız geyimə idi — bəs artım hansı kateqoriyadan gəlib?
s25 = s[s["İl"] == 2025]
yay = olculer(s25[s25["Kampaniya"] == "Yay endirimi"], "Kateqoriya")["Gündəlik orta satış"]
adi25 = olculer(s25[s25["Gün növü"] == "Adi gün"], "Kateqoriya")["Gündəlik orta satış"]
print("\nYay endirimi 2025: kateqoriya üzrə gündəlik satış vs 2025 adi gün:")
print(pd.DataFrame({"Yay endirimi günü": yay, "Adi gün": adi25, "Fərq %": yay / adi25 - 1}).round(4).to_string())

# Qrafik: 2025 kampaniyaları — gündəlik mənfəət vs adi gün
k25 = kmp.loc[2025]
bar_qrafik(k25["Gündəlik orta mənfəət"] / 1000,
           "Kampaniya günündə gündəlik orta mənfəət, 2025 (min AZN)",
           "Gündəlik orta mənfəət (min AZN)", "05_kampaniya_gundelik_menfeet.png",
           pisler=[i for i in k25.index if k25.loc[i, "Gündəlik orta mənfəət"] < adi.loc[2025, "Gündəlik orta mənfəət"]],
           format_="{:.1f}", xett=(adi.loc[2025, "Gündəlik orta mənfəət"] / 1000, "adi gün"))
bar_qrafik(k25["Kampaniya effekti %"] * 100,
           "Kampaniya effekti: gündəlik satış adi gündən neçə % çox, 2025 (%)",
           "Kampaniya effekti (%)", "06_kampaniya_effekti.png", format_="{:+.0f}%")

# --------------------------------------------------------------------------------------------------
# SUAL 4. ONLAYN SATIŞ NECƏ BÖYÜYÜR?
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 4. Onlayn satış necə böyüyür? ===")
kanal_il = olculer(s, ["Kanal", "İl"])
print(kanal_il[["Xalis satış", "Sifariş sayı", "Orta səbət dəyəri", "Mənfəət marjası"]].round(2).to_string())
for ad in ["Xalis satış", "Sifariş sayı", "Orta səbət dəyəri"]:
    deyisme = kanal_il.loc[("Onlayn", 2025), ad] / kanal_il.loc[("Onlayn", 2024), ad] - 1
    print(f"Onlayn {ad} dəyişməsi 2025 vs 2024: {deyisme:+.2%}")

# Aylıq onlayn payı (DAX: Onlayn payı, sətirdə Tarix[İl-Ay])
ay_kanal = s.pivot_table(index=["İl", "Ay"], columns="Kanal", values="Xalis satış", aggfunc="sum")
ay_kanal["Onlayn payı"] = ay_kanal["Onlayn"] / (ay_kanal["Onlayn"] + ay_kanal["Fiziki"])
print("\nAylıq xalis satış kanal üzrə və onlayn payı:")
print(ay_kanal.to_string(formatters={"Fiziki": "{:,.2f}".format, "Onlayn": "{:,.2f}".format,
                                     "Onlayn payı": "{:.4f}".format}))

# Onlayn alt-kanal (Website / Mobil tətbiq)
alt_kanal = s[s["Kanal"] == "Onlayn"].pivot_table(index="Onlayn alt-kanal", columns="İl", values="Xalis satış",
                                                 aggfunc="sum", dropna=False)
print("\nOnlayn alt-kanal (boş = alt-kanal yazılmayıb):")
print(alt_kanal.round(2).to_string())

# Fiziki (F05-siz, köhnə 4 filial) aylıq YoY — düşüş nə vaxt sürətlənib?
kohne = s[(s["Kanal"] == "Fiziki") & (s["Filial kodu"] != "F05")].pivot_table(
    index="Ay", columns="İl", values="Xalis satış", aggfunc="sum")
onl = s[s["Kanal"] == "Onlayn"].pivot_table(index="Ay", columns="İl", values="Xalis satış", aggfunc="sum")
yoy_ay = pd.DataFrame({"Köhnə 4 fiziki filial": kohne[2025] / kohne[2024] - 1, "Onlayn": onl[2025] / onl[2024] - 1})
print("\nAylıq YoY 2025 (köhnə 4 fiziki filial F01–F04 və onlayn):")
print(yoy_ay.round(4).to_string())
yarim1 = kohne.loc[1:7].sum()
yarim2 = kohne.loc[8:12].sum()
print(f"Köhnə 4 filial YoY: Yanvar–İyul {yarim1[2025] / yarim1[2024] - 1:+.2%}, "
      f"Avqust–Dekabr {yarim2[2025] / yarim2[2024] - 1:+.2%}")
# Kateqoriya üzrə onlayn payı
kat_kanal = s.pivot_table(index="Kateqoriya", columns=["İl", "Kanal"], values="Xalis satış", aggfunc="sum")
for il in [2024, 2025]:
    kat_kanal[(il, "Onlayn payı")] = kat_kanal[(il, "Onlayn")] / (kat_kanal[(il, "Onlayn")] + kat_kanal[(il, "Fiziki")])
print("\nKateqoriya üzrə onlayn payı:", kat_kanal[[(2024, "Onlayn payı"), (2025, "Onlayn payı")]].round(4).to_dict())

# Qrafik: aylıq onlayn payı (24 ay)
fig, ax = plt.subplots(figsize=(10, 4))
etiketler = [f"{AYLAR[a - 1]} {str(i)[2:]}" for i, a in ay_kanal.index]
ax.plot(etiketler, ay_kanal["Onlayn payı"] * 100, marker="o", color=ESAS, label="Onlayn payı")
for i in [0, 11, 23]:
    ax.text(i, ay_kanal["Onlayn payı"].iloc[i] * 100 + 1.5, f"{ay_kanal['Onlayn payı'].iloc[i]:.1%}", ha="center", fontsize=9)
ax.set_ylim(0, 55)
ax.tick_params(axis="x", rotation=60)
xett_saxla(fig, ax, "Onlayn mağazanın satışdakı payı, aylar üzrə, 2024–2025 (%)", "Onlayn payı (%)",
           "07_onlayn_payi_aylar.png")

# Qrafik: aylıq YoY — onlayn vs köhnə 4 fiziki filial
fig, ax = plt.subplots(figsize=(10, 4))
ax.plot(AYLAR, yoy_ay["Onlayn"] * 100, marker="o", color=ESAS, label="Onlayn (F00)")
ax.plot(AYLAR, yoy_ay["Köhnə 4 fiziki filial"] * 100, marker="o", color=PIS, label="Köhnə 4 fiziki filial (F01–F04)")
ax.axhline(0, color="#333333", linewidth=0.8)
xett_saxla(fig, ax, "Aylıq satış artımı, 2025 vs 2024 (%): onlayn böyüyür, köhnə filiallar düşür",
           "YoY artım (%)", "08_kanal_yoy_aylar.png")

# --------------------------------------------------------------------------------------------------
# SUAL 5. HANSI MƏHSULLAR ÇOX QAYTARILIR VƏ NİYƏ?
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 5. Hansı məhsullar çox qaytarılır və niyə? ===")
# Qaytarma faizi = qaytarma sayı / satış sətri sayı (DAX ilə eyni)
alt_q = q.groupby("Alt-kateqoriya").agg(qs=("Qaytarma ID", "count"), geri=("Geri ödəniş", "sum"))
alt_q["Satış sətri sayı"] = s.groupby("Alt-kateqoriya").size()
alt_q["Qaytarma faizi"] = alt_q["qs"] / alt_q["Satış sətri sayı"]
print(alt_q.sort_values("Qaytarma faizi", ascending=False).round(4).to_string())

# Səbəblər, kateqoriya üzrə
sebeb = pd.crosstab(q["Səbəb"], q["Kateqoriya"], margins=True, margins_name="Cəmi").sort_values("Cəmi", ascending=False)
print("\nSəbəb × Kateqoriya (qaytarma sayı):")
print(sebeb.to_string())
geyim_q = q[q["Kateqoriya"] == "Geyim"]
olcu_reng = geyim_q["Səbəb"].isin(["Ölçü uyğun gəlmədi", "Rəng fərqlidir"]).mean()
print(f"Geyim qaytarmalarında 'Ölçü uyğun gəlmədi' + 'Rəng fərqlidir' payı: {olcu_reng:.2%}")
el_q = q[q["Kateqoriya"].isin(["Elektronika", "Aksesuar"])]
texniki = el_q["Səbəb"].isin(["İşləmir", "Qüsurlu məhsul", "Səs problemi", "Batareya şişib"]).mean()
print(f"Elektronika + Aksesuar qaytarmalarında texniki səbəb (İşləmir, Qüsurlu, Səs, Batareya) payı: {texniki:.2%}")

# Ən çox qaytarılan 10 məhsul (sayına görə) və onların əsas səbəbi
mq = q.groupby("Məhsul (kod)").agg(qs=("Qaytarma ID", "count"), geri=("Geri ödəniş", "sum"))
mq["Satış sətri sayı"] = s.groupby("Məhsul (kod)").size()
mq["Qaytarma faizi"] = mq["qs"] / mq["Satış sətri sayı"]
mq["Əsas səbəb"] = q.groupby("Məhsul (kod)")["Səbəb"].agg(lambda x: x.value_counts().index[0])
print("\nƏn çox qaytarılan 10 məhsul (sayına görə):")
print(mq.sort_values("qs", ascending=False).head(10).round(4).to_string())
print("Qaytarma faizi ən yüksək 5 məhsul (ən azı 500 satış sətri):")
print(mq[mq["Satış sətri sayı"] >= 500].sort_values("Qaytarma faizi", ascending=False).head(5).round(4).to_string())
# AirBeat 3: elektronikada tək fərqlənən məhsul
airbeat = q[q["Məhsul (kod)"] == "Novex AirBeat 3 (TM-0011)"]["Səbəb"].value_counts()
print("Novex AirBeat 3 səbəbləri:", airbeat.to_dict())

# Qaytarma il üzrə və neçə gün sonra
print(f"\nQaytarma faizi: 2024 {len(q[q['Tarix'].dt.year == 2024]) / len(s[s['İl'] == 2024]):.2%}, "
      f"2025 {len(q[q['Tarix'].dt.year == 2025]) / len(s[s['İl'] == 2025]):.2%}")
print(f"Qaytarmadan itən mənfəət: {(q['Geri ödəniş'].sum() - q['Maya'].sum()):,.2f} AZN")

bar_qrafik(alt_q["Qaytarma faizi"] * 100, "Alt-kateqoriya üzrə qaytarma faizi, 2024–2025 (%)",
           "Qaytarma faizi (qaytarma / satış sətri, %)", "09_qaytarma_altkateqoriya.png",
           pisler=("Qadın", "Kişi", "Uşaq"), format_="{:.2f}%")
bar_qrafik(sebeb["Cəmi"].drop("Cəmi"), "Qaytarma səbəbləri, 2024–2026/01 (ədəd)", "Qaytarma sayı (ədəd)",
           "10_qaytarma_sebeb.png", pisler=("Ölçü uyğun gəlmədi", "Rəng fərqlidir"))

# --------------------------------------------------------------------------------------------------
# BONUS 1 (gözlənilməyən). Onlayn alınan geyim 4–5 dəfə çox qaytarılır
# DİQQƏT: Qaytarmalar cədvəlində filial yoxdur. Burada qaytarmanı satışa "Sətir açarı" ilə bağlayırıq.
# Bu yalnız Python araşdırmasıdır; Power BI modelində bu əlaqə yoxdur, dashboard-da göstərilmir.
# --------------------------------------------------------------------------------------------------
print("\n=== BONUS 1. Qaytarma kanal üzrə (yalnız Python, Sətir açarı ilə) ===")
assert q["Sətir açarı"].isin(s["Sətir açarı"]).all()  # hər qaytarma bir satış sətrinə bağlanır
s["Qaytarılıb"] = s["Sətir açarı"].isin(q["Sətir açarı"])
kanal_q = s.pivot_table(index="Kateqoriya", columns="Kanal", values="Qaytarılıb", aggfunc="mean")
print("Qaytarma faizi, kateqoriya × kanal:")
print(kanal_q.round(4).to_string())
geyim_onl = s[(s["Kateqoriya"] == "Geyim") & (s["Kanal"] == "Onlayn")]
print(f"Onlayn geyim: {len(geyim_onl):,} sətir ({len(geyim_onl) / len(s[s['Kateqoriya'] == 'Geyim']):.1%} geyim sətirlərinin), "
      f"{geyim_onl['Qaytarılıb'].sum():,} qaytarma "
      f"({geyim_onl['Qaytarılıb'].sum() / len(q[q['Kateqoriya'] == 'Geyim']):.1%} bütün geyim qaytarmalarının)")
print(f"Onlayn geyim / fiziki geyim qaytarma faizi: {kanal_q.loc['Geyim', 'Onlayn'] / kanal_q.loc['Geyim', 'Fiziki']:.2f} dəfə")
print("Onlayn satış sətirləri çatdırılma üzrə:", s[s["Kanal"] == "Onlayn"]["Çatdırılma"].value_counts().to_dict())
print("Onlayn geyim, çatdırılma üzrə qaytarma faizi:",
      geyim_onl.groupby("Çatdırılma")["Qaytarılıb"].mean().round(4).to_dict())
qk = q.merge(s[["Sətir açarı", "Kanal"]], on="Sətir açarı", how="left")
# Onlayn geyim qaytarmalarının pulu və "əgər fiziki səviyyəsində olsaydı" neçə qaytarma az olardı
qk_og = qk[(qk["Kateqoriya"] == "Geyim") & (qk["Kanal"] == "Onlayn")]
print(f"Onlayn geyim qaytarmaları: geri ödəniş {qk_og['Geri ödəniş'].sum():,.2f} AZN, "
      f"itən mənfəət (geri ödəniş − maya) {qk_og['Geri ödəniş'].sum() - qk_og['Maya'].sum():,.2f} AZN "
      f"(bütün qaytarmalardan itən mənfəətin {(qk_og['Geri ödəniş'].sum() - qk_og['Maya'].sum()) / (q['Geri ödəniş'].sum() - q['Maya'].sum()):.1%}-i)")
fiz_geyim_faiz = kanal_q.loc["Geyim", "Fiziki"]
print(f"Onlayn geyim fiziki səviyyədə ({fiz_geyim_faiz:.2%}) qaytarılsaydı: "
      f"{len(geyim_onl) * fiz_geyim_faiz:,.0f} qaytarma olardı, {len(qk_og) - len(geyim_onl) * fiz_geyim_faiz:,.0f} az")
qk_geyim = pd.crosstab(qk[qk["Kateqoriya"] == "Geyim"]["Səbəb"], qk[qk["Kateqoriya"] == "Geyim"]["Kanal"])
print("Geyim qaytarma səbəbləri kanal üzrə (ədəd):")
print(qk_geyim.to_string())
# Geyim qaytarma faizinin 2024 → 2025 artımı onlayn payının artımından gəlirmi?
geyim_il = s[s["Kateqoriya"] == "Geyim"].pivot_table(index="İl", columns="Kanal", values="Qaytarılıb", aggfunc=["mean", "size"])
print("Geyim, il × kanal (qaytarma faizi və sətir sayı; qaytarma burada satış ilinə görə):")
print(geyim_il.round(4).to_string())

kanal_q_seriya = kanal_q.stack()
kanal_q_seriya.index = [f"{kat_} — {kanal_}" for kat_, kanal_ in kanal_q_seriya.index]
bar_qrafik(kanal_q_seriya * 100,
           "Qaytarma faizi kateqoriya və kanal üzrə, 2024–2025 (%)", "Qaytarma faizi (%)",
           "11_bonus_qaytarma_kanal.png", pisler=("Geyim — Onlayn",), format_="{:.1f}%")

# --------------------------------------------------------------------------------------------------
# BONUS 2. Dekabr 2025 niyə −7,7%? (Black Friday 2024 bir günü Dekabra düşüb)
# --------------------------------------------------------------------------------------------------
print("\n=== BONUS 2. Dekabr YoY ===")
dek = s[s["Ay"] == 12].pivot_table(index="Kampaniya", columns="İl", values="Xalis satış", aggfunc="sum", dropna=False)
dek.index = dek.index.fillna("Adi gün")
print(dek.round(2).to_string())
dek24, dek25 = dek[2024].sum(), dek[2025].sum()
dek24_bfsiz = dek24 - dek.loc["Black Friday", 2024]
print(f"Dekabr: 2024 {dek24:,.2f} → 2025 {dek25:,.2f} ({dek25 / dek24 - 1:+.2%})")
print(f"Black Friday günü (2024-12-01) çıxılanda: 2024 {dek24_bfsiz:,.2f} → 2025 {dek25:,.2f} ({dek25 / dek24_bfsiz - 1:+.2%})")
noy_dek = s[s["Ay"].isin([11, 12])].groupby("İl")["Xalis satış"].sum()
print(f"Noyabr + Dekabr birlikdə: 2024 {noy_dek[2024]:,.2f} → 2025 {noy_dek[2025]:,.2f} ({noy_dek[2025] / noy_dek[2024] - 1:+.2%})")

fig, ax = plt.subplots(figsize=(8, 3.8))
adlar = ["Dekabr 2024", "Dekabr 2024\n(BF günü çıxılıb)", "Dekabr 2025"]
deyerler = [dek24 / 1e6, dek24_bfsiz / 1e6, dek25 / 1e6]
ax.bar(adlar, deyerler, color=[BOZ, BOZ, ESAS])
for i, deyer in enumerate(deyerler):
    ax.text(i, deyer + 0.03, f"{deyer:.2f}", ha="center", fontsize=10)
ax.set_ylim(0, max(deyerler) * 1.2)
ax.set_ylabel("Xalis satış (mln AZN)")
ax.set_title("Dekabr satışı (mln AZN): Black Friday 2024-ün 1 günü Dekabra düşüb", fontsize=12, loc="left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "12_dekabr_yoy.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/12_dekabr_yoy.png")

# --------------------------------------------------------------------------------------------------
# YENİ ÖLÇÜ ÜÇÜN CAVAB AÇARI: Gündəlik orta mənfəət
# --------------------------------------------------------------------------------------------------
print("\n=== Yeni ölçü: Gündəlik orta mənfəət ===")
print(f"Filtrsiz kart: {UMUMI_MENFEET / s['Tarix'].nunique():,.2f} AZN")
gun_novu = olculer(s, "Gün növü")
print(gun_novu[["Gün", "Gündəlik orta satış", "Gündəlik orta mənfəət"]].round(2).to_string())

# Yeni ölçü: Kampaniya mənfəət effekti % (Kampaniya effekti % ilə eyni məntiq, satış yerinə mənfəət)
print("\n=== Yeni ölçü: Kampaniya mənfəət effekti % ===")
kart = gun_novu["Gündəlik orta mənfəət"]
print(f"Filtrsiz kart: {(kart['Kampaniya günü'] - kart['Adi gün']) / kart['Adi gün']:+.2%}")
il_gun = olculer(s, ["İl", "Gün növü"])["Gündəlik orta mənfəət"].unstack()
il_gun["Kampaniya mənfəət effekti %"] = (il_gun["Kampaniya günü"] - il_gun["Adi gün"]) / il_gun["Adi gün"]
print(il_gun.round(4).to_string())
print("Kampaniya × İl üzrə: yuxarıdakı SUAL 3 cədvəlində 'Mənfəət effekti %' sütunu")

# Drill-through yoxlaması: Novex AirBeat 3 (TM-0011) üçün xalis satış və mənfəət marjası
print("\n=== Drill-through yoxlaması: TM-0011 ===")
airbeat = s[s["Məhsul kodu"] == "TM-0011"]
print(f"Xalis satış: {airbeat['Xalis satış'].sum():,.2f} AZN")
print(f"Mənfəət marjası: {(airbeat['Xalis satış'].sum() - airbeat['Maya'].sum()) / airbeat['Xalis satış'].sum():.2%}")

print("\nHazırdır.")
