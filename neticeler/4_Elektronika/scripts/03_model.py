# 03_model.py — DAX ölçülərinin CAVAB AÇARI (Power BI-da alınmalı olan düzgün rəqəmlər)
# İşə salmaq (repo kökündən, ~15 saniyə): .venv/bin/python neticeler/4_Elektronika/scripts/03_model.py
# Hər hesablama 03_model_ve_dax.md-dəki DAX ölçüsü ilə EYNİ məntiqi izləyir.
# Yalnız temiz_data/*.csv oxunur, heç nə yazılmır.
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)

YOL = "neticeler/4_Elektronika/temiz_data/"
AYLAR = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun",
         "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]

# Cədvəlləri oxu. Kodlar mətn qalır (öndəki 0 itməsin), yalnız tam boş xana boş (NaN) sayılır
s = pd.read_csv(YOL + "Satislar.csv", dtype=str, keep_default_na=False, na_values=[""])
m = pd.read_csv(YOL + "Magazalar.csv", dtype=str, keep_default_na=False, na_values=[""])
p = pd.read_csv(YOL + "Mehsullar.csv", dtype=str, keep_default_na=False, na_values=[""])

# Rəqəm və tarix sütunlarını çevir (Power Query-dəki tiplərlə eyni)
for sutun in ["Brutto satış", "Miqdar", "Maya dəyəri", "Endirim", "Xalis satış"]:
    s[sutun] = pd.to_numeric(s[sutun])
s["Satış tarixi"] = pd.to_datetime(s["Satış tarixi"])

# --------------------------------------------------------------------------------------------------
# 1. MODEL YOXLAMASI — əlaqələr 1:* ola bilərmi?
# --------------------------------------------------------------------------------------------------
print("=== 1. Model yoxlaması ===")
# "1" tərəfində açar unikal olmalıdır
assert m["Mağaza kodu"].is_unique and p["Məhsul kodu"].is_unique
assert m["Mağaza adı"].is_unique  # Mağaza reytinqi ölçüsü ada görə sıralayır
# Power BI mətni hərf ölçüsünə baxmadan müqayisə edir ("abc" = "ABC"): böyük hərflə də unikal olmalıdır
assert p["Məhsul kodu"].str.upper().is_unique and m["Mağaza kodu"].str.upper().is_unique
assert s["Sənəd nömrəsi"].str.upper().nunique() == s["Sənəd nömrəsi"].nunique()  # DISTINCTCOUNT üçün

# Tarix cədvəli: DAX-dakı kimi ilk ilin 1 yanvarından son ilin 31 dekabrına qədər hər gün
ilk = pd.Timestamp(s["Satış tarixi"].min().year, 1, 1)
son = pd.Timestamp(s["Satış tarixi"].max().year, 12, 31)
tarix = pd.DataFrame({"Date": pd.date_range(ilk, son, freq="D")})
assert s["Satış tarixi"].isin(tarix["Date"]).all()

# Bağlanmayan sətirlər: faktdakı kod ölçü cədvəlində yoxdursa (DAX: ISBLANK ( RELATED ( ... ) ))
magazasiz = ~s["Mağaza kodu"].isin(m["Mağaza kodu"])
mehsulsuz = ~s["Məhsul kodu"].isin(p["Məhsul kodu"])
baglanmayan = s[magazasiz | mehsulsuz]
print(f"Satislar {len(s)} | Magazalar {len(m)} | Mehsullar {len(p)} | Tarix {len(tarix)} sətir")
print(f"Tarix aralığı: {ilk.date()} — {son.date()}")
print(f"Mağazaya bağlanmayan: {magazasiz.sum()} | Məhsula bağlanmayan: {mehsulsuz.sum()} "
      f"| məbləğ {baglanmayan['Xalis satış'].sum():,.2f}")

# Vizuallar üçün faktı kataloqlarla birləşdir (Left: bağlanmayan 2 sətir itməsin, "(Blank)" olsun)
s = s.merge(m, on="Mağaza kodu", how="left").merge(p, on="Məhsul kodu", how="left")
s["İl"] = s["Satış tarixi"].dt.year
s["Ay nömrəsi"] = s["Satış tarixi"].dt.month
qaytarma = s["Qaytarma?"] == "Bəli"

# Qaytarma sənədləri satış çekləri ilə kəsişmir (adətən "RT" ilə bitir) — Çek sayı buna əsaslanır
assert not set(s.loc[qaytarma, "Sənəd nömrəsi"]) & set(s.loc[~qaytarma, "Sənəd nömrəsi"])
print(f"Qaytarma sətri olub sənədi 'RT' ilə bitməyən: {(qaytarma & ~s['Sənəd nömrəsi'].str.endswith('RT')).sum()}")

# Maya dəyəri qaytarmada həmişə mənfi deyil: bəzi qaytarma sətirlərində 0-dır (Mənfəətə təsir edir)
print(f"Qaytarma sətri: {qaytarma.sum()} | onlardan Maya dəyəri = 0 olan: "
      f"{(qaytarma & (s['Maya dəyəri'] == 0)).sum()} | Maya dəyəri < 0: {(qaytarma & (s['Maya dəyəri'] < 0)).sum()}")
print(f"Satışda (qaytarma olmayan) Maya dəyəri = 0 sətir: {(~qaytarma & (s['Maya dəyəri'] == 0)).sum()} "
      f"({(~qaytarma & (s['Maya dəyəri'] == 0)).sum() / (~qaytarma).sum():.2%} satış sətri)")
print(f"Bir satış çekində orta sətir: {(~qaytarma).sum() / s.loc[~qaytarma, 'Sənəd nömrəsi'].nunique():.2f}")


# --------------------------------------------------------------------------------------------------
# 2. ÖLÇÜLƏR — istənilən alt-cədvəl (il, ay, mağaza ...) üçün eyni düsturlar
# --------------------------------------------------------------------------------------------------
def olculer(d):
    satis = d[d["Qaytarma?"] == "Xeyr"]                 # qaytarmasız sətirlər
    umumi = d["Xalis satış"].sum()                      # [Ümumi satış] = SUM ( Xalis satış )
    satis_qaytarmasiz = satis["Xalis satış"].sum()       # [Satış (qaytarmasız)]
    qaytarma_mebleg = d.loc[d["Qaytarma?"] == "Bəli", "Xalis satış"].sum()
    cek = satis["Sənəd nömrəsi"].nunique()               # [Çek sayı] = DISTINCTCOUNT, yalnız satış çekləri
    brutto = d["Brutto satış"].sum()
    endirim = d["Endirim"].sum()
    menfeet = umumi - d["Maya dəyəri"].sum()
    magaza = d["Mağaza kodu"].nunique()
    return {
        "Ümumi satış": umumi,
        "Satılan miqdar": d["Miqdar"].sum(),
        "Əməliyyat sayı": len(d),
        "Çek sayı": cek,
        "Satış (qaytarmasız)": satis_qaytarmasiz,
        "Orta çek": satis_qaytarmasiz / cek,
        "Orta çek (sətir üzrə)": umumi / len(d),
        "Brutto satış": brutto,
        "Endirim məbləği": endirim,
        "Endirim faizi": endirim / brutto,
        "Qaytarma məbləği": qaytarma_mebleg,
        "Qaytarma faizi": -qaytarma_mebleg / satis_qaytarmasiz,
        "Mənfəət": menfeet,
        "Marja %": menfeet / umumi,
        "Aktiv mağaza sayı": magaza,
        "Mağaza başına orta satış": umumi / magaza,
    }


def cap(ad, deyer):
    print(f"  {ad:30} {deyer:>22,.4f}")


print("\n=== 2. Filtrsiz (Card) dəyərlər ===")
umumi = olculer(s)
for ad, deyer in umumi.items():
    cap(ad, deyer)

# Mərhələ 2-nin cavab açarı ilə üst-üstə düşməlidir
assert round(umumi["Ümumi satış"], 2) == 371141404.62
assert round(umumi["Brutto satış"], 2) == 403609132.00
assert umumi["Satılan miqdar"] == 1079516 and umumi["Əməliyyat sayı"] == 1128636
assert round(umumi["Qaytarma məbləği"], 2) == -15198198.90
assert s["Sənəd nömrəsi"].nunique() == 698251
print("Mərhələ 2 rəqəmləri ilə eynidir: OK")
print(f"  Bütün sənədlər (satış + qaytarma): {s['Sənəd nömrəsi'].nunique():,} | "
      f"qaytarma sənədi: {s.loc[qaytarma, 'Sənəd nömrəsi'].nunique():,}")
print(f"  Alternativ orta çek = Ümumi satış / bütün sənədlər: {umumi['Ümumi satış'] / s['Sənəd nömrəsi'].nunique():,.2f}")

# Zaman ölçülərinin filtrsiz kartdakı dəyəri (Tarix cədvəli 2024-01-01 — 2025-12-31)
il_cemi = s.groupby("İl")["Xalis satış"].sum()
ay_cemi = s.groupby(["İl", "Ay nömrəsi"])["Xalis satış"].sum()
print("  Keçən ilin satışı (kart) = 2024-ün cəmi:", f"{il_cemi[2024]:,.2f}")
print("  Satış YTD (kart) = 2025-in cəmi:", f"{il_cemi[2025]:,.2f}")
print("  Satış MTD (kart) = Dekabr 2025:", f"{ay_cemi[(2025, 12)]:,.2f}")
print("  Keçən ayın satışı (kart) = Ümumi − Dekabr 2025:", f"{umumi['Ümumi satış'] - ay_cemi[(2025, 12)]:,.2f}")
cap("Bağlanmayan sətir", len(baglanmayan))
cap("Bağlanmayan məbləğ", baglanmayan["Xalis satış"].sum())

# --------------------------------------------------------------------------------------------------
# 3. İLLƏR ÜZRƏ — Table: sətirdə Tarix[İl]
# --------------------------------------------------------------------------------------------------
print("\n=== 3. İllər üzrə ===")
setirler = []
for il, qrup in s.groupby("İl"):
    setir = olculer(qrup)
    setir["İl"] = il
    setirler.append(setir)
iller = pd.DataFrame(setirler).set_index("İl")
iller["Keçən ilin satışı"] = iller["Ümumi satış"].shift(1)
iller["YoY artım %"] = (iller["Ümumi satış"] - iller["Keçən ilin satışı"]) / iller["Keçən ilin satışı"]
iller["Satış YTD"] = iller["Ümumi satış"]  # il səviyyəsində YTD = ilin cəmi
iller["Satış MTD"] = [ay_cemi[(il, 12)] for il in iller.index]  # il sətrində MTD = həmin ilin Dekabrı
print(iller.T.to_string(float_format=lambda x: f"{x:,.4f}"))
assert round(iller["Ümumi satış"].sum(), 2) == round(umumi["Ümumi satış"], 2)

# --------------------------------------------------------------------------------------------------
# 4. AYLAR ÜZRƏ — Table: sətirdə Tarix[İl-Ay]
# --------------------------------------------------------------------------------------------------
print("\n=== 4. Aylar üzrə (24 ay) ===")
setirler = []
for (il, ay), qrup in s.groupby(["İl", "Ay nömrəsi"]):
    setir = olculer(qrup)
    setir["İl"] = il
    setir["Ay"] = ay
    setirler.append(setir)
aylar = pd.DataFrame(setirler)
aylar["İl-Ay"] = aylar["İl"].astype(str) + "-" + aylar["Ay"].astype(str).str.zfill(2)
aylar = aylar.set_index("İl-Ay")
assert len(aylar) == 24  # hər ayda satış var, boş ay yoxdur
# Keçən ayın satışı = bir sətir yuxarı (2024-01 üçün boş); keçən ilin satışı = 12 sətir yuxarı
aylar["Keçən ayın satışı"] = aylar["Ümumi satış"].shift(1)
aylar["MoM artım %"] = (aylar["Ümumi satış"] - aylar["Keçən ayın satışı"]) / aylar["Keçən ayın satışı"]
aylar["Keçən ilin satışı"] = aylar["Ümumi satış"].shift(12)
aylar["YoY artım %"] = (aylar["Ümumi satış"] - aylar["Keçən ilin satışı"]) / aylar["Keçən ilin satışı"]
aylar["Satış MTD"] = aylar["Ümumi satış"]  # ay səviyyəsində MTD = ayın cəmi
aylar["Satış YTD"] = aylar.groupby("İl")["Ümumi satış"].cumsum()  # ilin əvvəlindən yığılan cəm
sutunlar = ["Ümumi satış", "Keçən ayın satışı", "MoM artım %", "Keçən ilin satışı", "YoY artım %",
            "Satış YTD", "Satılan miqdar", "Çek sayı", "Orta çek"]
print(aylar[sutunlar].to_string(float_format=lambda x: f"{x:,.4f}"))
assert round(aylar["Ümumi satış"].sum(), 2) == round(umumi["Ümumi satış"], 2)
assert round(aylar.loc["2025-12", "Satış YTD"], 2) == round(il_cemi[2025], 2)

# --------------------------------------------------------------------------------------------------
# 5. PAY % — mağaza (top 5), format, Kateqoriya 1
# --------------------------------------------------------------------------------------------------
def pay_cedveli(sutun):
    cem = s.groupby(sutun, dropna=False)["Xalis satış"].sum().sort_values(ascending=False)
    pay = cem / cem.sum()
    assert round(pay.sum(), 6) == 1.0
    return pd.DataFrame({"Ümumi satış": cem, "Pay %": pay})


print("\n=== 5.1 Pay % — top 5 mağaza (Mağaza reytinqi 1–5) ===")
magaza_pay = pay_cedveli("Mağaza adı")
magaza_pay["Mağaza reytinqi"] = range(1, len(magaza_pay) + 1)
print(magaza_pay.head(5).to_string(float_format=lambda x: f"{x:,.4f}"))
print(f"  Top 5 cəmi: {magaza_pay['Pay %'].head(5).sum():.4f}")
# RANKX bərabər rəqəmdə eyni yer verir — ilk 6 mağazada bərabər satış olmamalıdır
assert magaza_pay["Ümumi satış"].head(6).round(2).is_unique
print("  Son mağaza:", magaza_pay.index[-1], f"{magaza_pay['Ümumi satış'].iloc[-1]:,.2f}")

print("\n=== 5.2 Pay % — format üzrə ===")
print(pay_cedveli("Format").to_string(float_format=lambda x: f"{x:,.4f}"))

print("\n=== 5.3 Pay % — Kateqoriya 1 üzrə (NaN = (Blank), bağlanmayan 2 sətir) ===")
print(pay_cedveli("Kateqoriya 1").to_string(float_format=lambda x: f"{x:,.4f}"))

# --------------------------------------------------------------------------------------------------
# 6. TOP 10 BREND (Brendsiz və (Blank) daxil deyil)
# --------------------------------------------------------------------------------------------------
print("\n=== 6. Top 10 brend ===")
brend = s.groupby("Brend")["Xalis satış"].sum().sort_values(ascending=False)  # NaN (Blank) avtomatik düşür
print("  Brendsiz məhsul sayı:", (p["Brend"] == "Brendsiz").sum())
print("  Brendsiz-in yeri:", list(brend.index).index("Brendsiz") + 1, f"{brend['Brendsiz']:,.2f}")
real_brend = brend.drop("Brendsiz")
top10 = real_brend.head(10)
# 10-cu və 11-ci brend bərabər olsa TOPN 11 brend qaytarardı
assert round(real_brend.iloc[9], 2) != round(real_brend.iloc[10], 2)
print((top10 / umumi["Ümumi satış"]).to_frame("Pay %").assign(**{"Ümumi satış": top10}).to_string(
    float_format=lambda x: f"{x:,.4f}"))
cap("Top 10 brend satışı", top10.sum())
cap("Top 10 brend payı %", top10.sum() / umumi["Ümumi satış"])
for il in [2024, 2025]:
    b = s[(s["İl"] == il) & (s["Brend"] != "Brendsiz")].groupby("Brend")["Xalis satış"].sum().nlargest(10)
    cap(f"Top 10 brend payı % ({il})", b.sum() / il_cemi[il])
