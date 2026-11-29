# 03_model.py — DAX ölçülərinin CAVAB AÇARI (Power BI-da alınmalı olan düzgün rəqəmlər)
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/3_TexnoModa/scripts/03_model.py
# Hər hesablama 03_model_ve_dax.md-dəki DAX ölçüsü ilə EYNİ məntiqi izləyir.
# Yalnız temiz_data/*.csv oxunur, heç nə yazılmır.
import pandas as pd

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 30)
pd.set_option("display.float_format", "{:,.4f}".format)

YOL = "neticeler/3_TexnoModa/temiz_data/"

# Cədvəlləri oxu
s = pd.read_csv(YOL + "Satislar.csv", parse_dates=["Tarix"])
q = pd.read_csv(YOL + "Qaytarmalar.csv", parse_dates=["Tarix"])
m = pd.read_csv(YOL + "Mehsullar.csv")
f = pd.read_csv(YOL + "Filiallar.csv")
k = pd.read_csv(YOL + "Kampaniyalar.csv", parse_dates=["Başlama", "Bitmə"])

# --------------------------------------------------------------------------------------------------
# 1. MODEL YOXLAMASI — 6 əlaqənin hamısı 1:* ola bilərmi?
# --------------------------------------------------------------------------------------------------
print("=== 1. Model yoxlaması ===")
# "1" tərəfində açar unikal olmalıdır
assert m["Kod"].is_unique and f["Filial kodu"].is_unique and k["Kampaniya açarı"].is_unique
# Faktdakı hər açar ölçü cədvəlində tapılmalıdır (bağlanmayan sətir = 0)
assert s["Məhsul kodu"].isin(m["Kod"]).all()
assert q["Məhsul kodu"].isin(m["Kod"]).all()
assert s["Filial kodu"].isin(f["Filial kodu"]).all()
assert s["Kampaniya açarı"].dropna().isin(k["Kampaniya açarı"]).all()

# Tarix cədvəli: DAX-dakı kimi satışın ilk ilinin 1 yanvarından son qaytarmanın ayının sonuna qədər
ilk = pd.Timestamp(s["Tarix"].min().year, 1, 1)
son = q["Tarix"].max() + pd.offsets.MonthEnd(0)          # DAX: EOMONTH ( MAX ( Qaytarmalar[Tarix] ), 0 )
tarix = pd.DataFrame({"Date": pd.date_range(ilk, son, freq="D")})
assert s["Tarix"].isin(tarix["Date"]).all() and q["Tarix"].isin(tarix["Date"]).all()

# Tarix[Kampaniya] və Tarix[Gün növü] sütunları: gün hansısa kampaniyanın aralığına düşürmü?
tarix["Kampaniya"] = None
for _, kamp in k.iterrows():
    aralıq = (tarix["Date"] >= kamp["Başlama"]) & (tarix["Date"] <= kamp["Bitmə"])
    assert tarix.loc[aralıq, "Kampaniya"].isna().all()   # kampaniyalar üst-üstə düşmür (MAXX təhlükəsizdir)
    tarix.loc[aralıq, "Kampaniya"] = kamp["Kampaniya"]
tarix["Gün növü"] = tarix["Kampaniya"].isna().map({True: "Adi gün", False: "Kampaniya günü"})
tarix["İl"] = tarix["Date"].dt.year

print(f"Satislar {len(s)} | Qaytarmalar {len(q)} | Mehsullar {len(m)} | Filiallar {len(f)} | "
      f"Kampaniyalar {len(k)} | Tarix {len(tarix)} sətir")
print(f"Tarix aralığı: {ilk.date()} — {son.date()}")
print("Gün növü (Tarix cədvəlində):", tarix["Gün növü"].value_counts().to_dict())
print("Bütün açarlar unikaldır, faktdakı bütün açarlar ölçü cədvəllərində var: OK")

# Köməkçi sütunlar (DAX-da bunlar SUMX + RELATED ilə ölçünün içində hesablanır, cədvəldə saxlanmır)
s = s.merge(m[["Kod", "Maya dəyəri", "Kateqoriya", "Alt-kateqoriya", "Məhsul (kod)"]],
            left_on="Məhsul kodu", right_on="Kod", how="left")
s = s.merge(f[["Filial kodu", "Filial adı", "Kanal"]], on="Filial kodu", how="left")
s = s.merge(tarix[["Date", "Gün növü", "Kampaniya"]].rename(columns={"Kampaniya": "Kampaniya (gün)"}),
            left_on="Tarix", right_on="Date", how="left")
q = q.merge(m[["Kod", "Maya dəyəri", "Kateqoriya", "Alt-kateqoriya", "Məhsul (kod)"]],
            left_on="Məhsul kodu", right_on="Kod", how="left")
assert len(s) == 139014 and len(q) == 6528        # birləşmədən sonra sətir artmamalıdır
s["Brüt"] = s["Miqdar"] * s["Vahid qiymət"]          # DAX: Satislar[Miqdar] * Satislar[Vahid qiymət]
s["Maya"] = s["Miqdar"] * s["Maya dəyəri"]           # DAX: Satislar[Miqdar] * RELATED ( Mehsullar[Maya dəyəri] )
q["Maya"] = q["Say"] * q["Maya dəyəri"]              # DAX: Qaytarmalar[Say] * RELATED ( Mehsullar[Maya dəyəri] )


# --------------------------------------------------------------------------------------------------
# 2. ÖLÇÜLƏR — istənilən alt-cədvəl üçün hesablayan funksiya
#    sd = süzülmüş satış, qd = süzülmüş qaytarma (None = qaytarma bu filtrlə süzülmür)
# --------------------------------------------------------------------------------------------------
def olculer(sd, qd):
    xalis = sd["Xalis satış"].sum()
    maya = sd["Maya"].sum()
    sifaris = sd["Sifariş No"].nunique()
    netice = {
        "Xalis satış": xalis,
        "Brüt satış": sd["Brüt"].sum(),
        "Endirim məbləği": sd["Brüt"].sum() - xalis,
        "Maya dəyəri": maya,
        "Mənfəət": xalis - maya,
        "Mənfəət marjası": (xalis - maya) / xalis if xalis else None,
        "Sifariş sayı": sifaris,
        "Orta səbət dəyəri": xalis / sifaris if sifaris else None,
        "Satış sətri sayı": len(sd),
        "Satılan ədəd": sd["Miqdar"].sum(),
        "Onlayn payı": sd.loc[sd["Kanal"] == "Onlayn", "Xalis satış"].sum() / xalis if xalis else None,
        "Kampaniya satışı": sd.loc[sd["Kampaniya açarı"].notna(), "Xalis satış"].sum(),
    }
    netice["Kampaniya payı"] = netice["Kampaniya satışı"] / xalis if xalis else None
    # Gündəlik orta satış = xalis satış / satış olan günlərin sayı (DISTINCTCOUNT ( Satislar[Tarix] ))
    netice["Gündəlik orta satış"] = xalis / sd["Tarix"].nunique() if len(sd) else None
    kamp = sd[sd["Gün növü"] == "Kampaniya günü"]
    adi = sd[sd["Gün növü"] == "Adi gün"]
    # DIVIDE kimi: kampaniya günü və ya adi gün yoxdursa (məs. kampaniyasız ay), nəticə boşdur
    if kamp["Tarix"].nunique() and adi["Tarix"].nunique():
        kamp_gun = kamp["Xalis satış"].sum() / kamp["Tarix"].nunique()
        adi_gun = adi["Xalis satış"].sum() / adi["Tarix"].nunique()
        netice["Kampaniya effekti"] = (kamp_gun - adi_gun) / adi_gun
    else:
        netice["Kampaniya effekti"] = None
    if qd is not None:
        netice["Qaytarma sayı"] = len(qd)
        netice["Geri ödəniş"] = qd["Geri ödəniş"].sum()
        netice["Qaytarma faizi"] = len(qd) / len(sd) if len(sd) else None
        netice["Qaytarma faizi (məbləğlə)"] = qd["Geri ödəniş"].sum() / xalis if xalis else None
        netice["Qaytarılan malın maya dəyəri"] = qd["Maya"].sum()
        netice["Qaytarmadan sonra xalis satış"] = xalis - qd["Geri ödəniş"].sum()
        netice["Qaytarmadan sonra mənfəət"] = (xalis - qd["Geri ödəniş"].sum()) - (maya - qd["Maya"].sum())
    return netice


print("\n=== 2. Filtrsiz (Card) dəyərlər ===")
umumi = olculer(s, q)
for ad, deyer in umumi.items():
    print(f"{ad:32} {deyer:,.4f}")

# Mərhələ 2-nin cavab açarı ilə üst-üstə düşməlidir
assert round(umumi["Xalis satış"], 2) == 40788701.53
assert round(umumi["Maya dəyəri"], 2) == 29602464.01
assert round(umumi["Geri ödəniş"], 2) == 1476835.53
assert umumi["Sifariş sayı"] == 91453
assert round(umumi["Kampaniya satışı"], 2) == 6042921.57
print("Mərhələ 2 rəqəmləri ilə eynidir: OK")

# Filtrsiz kartda "Keçən ilin xalis satışı": SAMEPERIODLASTYEAR bütün aralığı (2024-01-01 — 2026-01-31)
# 1 il geri çəkir; Tarix-də olmayan 2023 günləri düşür, qalır 2024-01-01 — 2025-01-31
kecen_kart = s.loc[s["Tarix"] <= "2025-01-31", "Xalis satış"].sum()
print(f"\nFiltrsiz 'Keçən ilin xalis satışı' (2024 + 2025-Yanvar): {kecen_kart:,.2f}  (yalnız yoxlama üçün)")

# --------------------------------------------------------------------------------------------------
# 3. İLLƏR ÜZRƏ — Tarix[İl] sətirli cədvəl vizualı (+ YoY)
# --------------------------------------------------------------------------------------------------
print("\n=== 3. İllər üzrə ===")
setirler = []
for il in [2024, 2025, 2026]:
    setir = {"İl": il}
    sd = s[s["Tarix"].dt.year == il]
    qd = q[q["Tarix"].dt.year == il]
    if len(sd):
        setir.update(olculer(sd, qd))
    else:  # 2026: satış yoxdur, yalnız qaytarma var
        setir.update({"Qaytarma sayı": len(qd), "Geri ödəniş": qd["Geri ödəniş"].sum(),
                      # DAX-da boş satış və boş maya 0 kimi çıxılır: (0 − geri ödəniş) − (0 − qaytarılan maya)
                      "Qaytarmadan sonra mənfəət": -qd["Geri ödəniş"].sum() + qd["Maya"].sum()})
    setirler.append(setir)
iller = pd.DataFrame(setirler).set_index("İl")
iller["Keçən ilin xalis satışı"] = iller["Xalis satış"].shift(1)
# 2026-da Tarix yalnız Yanvardır, SAMEPERIODLASTYEAR onu 2025-Yanvara çəkir (bütün 2025-ə yox)
iller.loc[2026, "Keçən ilin xalis satışı"] = s.loc[(s["Tarix"] >= "2025-01-01") & (s["Tarix"] <= "2025-01-31"), "Xalis satış"].sum()
iller["YoY artım %"] = (iller["Xalis satış"] - iller["Keçən ilin xalis satışı"]) / iller["Keçən ilin xalis satışı"]
sutunlar = ["Xalis satış", "Keçən ilin xalis satışı", "YoY artım %", "Mənfəət", "Mənfəət marjası",
            "Sifariş sayı", "Orta səbət dəyəri", "Onlayn payı", "Qaytarma sayı", "Geri ödəniş",
            "Qaytarma faizi", "Qaytarma faizi (məbləğlə)", "Qaytarmadan sonra mənfəət",
            "Kampaniya payı", "Kampaniya effekti"]
print(iller[sutunlar].round(4).to_string())
assert round(iller.loc[[2024, 2025], "Xalis satış"].sum(), 2) == round(umumi["Xalis satış"], 2)
assert iller["Qaytarma sayı"].sum() == len(q)

# Kanal üzrə il (Onlayn satış necə böyüyür?) — Matrix: sətir Filiallar[Kanal], sütun Tarix[İl]
print("\n=== 3.1. Kanal × İl (xalis satış) və YoY ===")
kanal = s.pivot_table(index="Kanal", columns=s["Tarix"].dt.year, values="Xalis satış", aggfunc="sum")
kanal["YoY artım %"] = (kanal[2025] - kanal[2024]) / kanal[2024]
print(kanal.round(4).to_string())
# F05 2025-04-01-də açılıb: onsuz (eyni filiallar) fiziki kanalın YoY-i
fiz = s[(s["Kanal"] == "Fiziki") & (s["Filial kodu"] != "F05")].groupby(s["Tarix"].dt.year)["Xalis satış"].sum()
print(f"Fiziki, F05-siz: 2024 {fiz[2024]:,.2f} | 2025 {fiz[2025]:,.2f} | YoY {(fiz[2025] - fiz[2024]) / fiz[2024]:.4%}")

# --------------------------------------------------------------------------------------------------
# 4. AYLAR ÜZRƏ (2025) — Tarix[İl-Ay] sətirli cədvəl, YoY ay səviyyəsində
# --------------------------------------------------------------------------------------------------
print("\n=== 4. Aylar üzrə (2025) + YoY ===")
setirler = []
for ay in range(1, 13):
    sd = s[(s["Tarix"].dt.year == 2025) & (s["Tarix"].dt.month == ay)]
    qd = q[(q["Tarix"].dt.year == 2025) & (q["Tarix"].dt.month == ay)]
    kecen = s[(s["Tarix"].dt.year == 2024) & (s["Tarix"].dt.month == ay)]["Xalis satış"].sum()
    setir = olculer(sd, qd)
    setir["Ay"] = ay
    setir["Keçən ilin xalis satışı"] = kecen
    setir["YoY artım %"] = (setir["Xalis satış"] - kecen) / kecen
    setirler.append(setir)
aylar = pd.DataFrame(setirler).set_index("Ay")
print(aylar[["Xalis satış", "Keçən ilin xalis satışı", "YoY artım %", "Mənfəət marjası",
             "Onlayn payı", "Qaytarma faizi"]].round(4).to_string())
assert round(aylar["Xalis satış"].sum(), 2) == round(iller.loc[2025, "Xalis satış"], 2)
# 2026-Yanvar: satış yoxdur, yalnız qaytarma
q26 = q[q["Tarix"].dt.year == 2026]
print(f"2026-01: satış 0, qaytarma {len(q26)} sətir, {q26['Geri ödəniş'].sum():,.2f} AZN")

# --------------------------------------------------------------------------------------------------
# 5. KATEQORİYA (iyerarxiyanın 1-ci səviyyəsi) — qaytarmalar Mehsullar ilə süzülür
# --------------------------------------------------------------------------------------------------
print("\n=== 5. Kateqoriya üzrə ===")
setirler = []
for kat in sorted(m["Kateqoriya"].unique()):
    setir = olculer(s[s["Kateqoriya"] == kat], q[q["Kateqoriya"] == kat])
    setir["Kateqoriya"] = kat
    setirler.append(setir)
kat_cedv = pd.DataFrame(setirler).set_index("Kateqoriya").sort_values("Xalis satış", ascending=False)
print(kat_cedv[["Xalis satış", "Mənfəət", "Mənfəət marjası", "Orta səbət dəyəri", "Onlayn payı",
                "Qaytarma faizi", "Qaytarmadan sonra mənfəət", "Kampaniya effekti"]].round(4).to_string())

# Alt-kateqoriya (iyerarxiyanın 2-ci səviyyəsi)
print("\n=== 5.1. Alt-kateqoriya üzrə ===")
setirler = []
for (kat, alt), sd in s.groupby(["Kateqoriya", "Alt-kateqoriya"]):
    setir = olculer(sd, q[q["Alt-kateqoriya"] == alt])
    setir["Kateqoriya"] = kat
    setir["Alt-kateqoriya"] = alt
    setirler.append(setir)
alt_cedv = pd.DataFrame(setirler).set_index(["Kateqoriya", "Alt-kateqoriya"]).sort_values("Xalis satış", ascending=False)
print(alt_cedv[["Xalis satış", "Mənfəət", "Mənfəət marjası", "Qaytarma faizi"]].round(4).to_string())
assert round(alt_cedv["Xalis satış"].sum(), 2) == round(umumi["Xalis satış"], 2)
# Kateqoriya üzrə sifariş cəmi ümumi sifarişdən böyükdür: bir sifarişdə bir neçə kateqoriya ola bilər
print(f"Kateqoriyaların sifariş sayı cəmi: {kat_cedv['Sifariş sayı'].sum():,} (ümumi {umumi['Sifariş sayı']:,})")

# --------------------------------------------------------------------------------------------------
# 6. FİLİAL — qaytarma ölçüləri burada YOXDUR (Qaytarmalar Filiallar ilə bağlı deyil)
# --------------------------------------------------------------------------------------------------
print("\n=== 6. Filial üzrə ===")
setirler = []
for kod, sd in s.groupby("Filial kodu"):
    setir = olculer(sd, None)
    setir["Filial"] = kod + " " + sd["Filial adı"].iloc[0]
    setirler.append(setir)
fil_cedv = pd.DataFrame(setirler).set_index("Filial").sort_values("Xalis satış", ascending=False)
print(fil_cedv[["Xalis satış", "Mənfəət", "Mənfəət marjası", "Sifariş sayı", "Orta səbət dəyəri"]].round(4).to_string())
assert fil_cedv["Sifariş sayı"].sum() == umumi["Sifariş sayı"]   # hər sifariş bir filialdadır

# --------------------------------------------------------------------------------------------------
# 7. TOP-N MƏHSULLAR — RANKX və TOPN
# --------------------------------------------------------------------------------------------------
print("\n=== 7. Top 10 məhsul (xalis satış) ===")
mehsul = s.groupby("Məhsul (kod)")["Xalis satış"].sum().sort_values(ascending=False)
assert mehsul.head(11).is_unique          # ilk 11-də bərabər rəqəm yoxdur: RANKX/TOPN eyni sıranı verir
top = pd.DataFrame({"Reytinq": range(1, 11), "Xalis satış": mehsul.head(10).round(2)})
top["Pay"] = (top["Xalis satış"] / umumi["Xalis satış"]).round(4)
print(top.to_string())
top10 = mehsul.head(10).sum()
print(f"Top 10 məhsulun satışı: {top10:,.2f} | payı {top10 / umumi['Xalis satış']:.4%}")

# Ən çox qaytarılan məhsullar (Qaytarma sayı üzrə)
print("\n=== 7.1. Ən çox qaytarılan 10 məhsul ===")
qm = q.groupby("Məhsul (kod)").agg(**{"Qaytarma sayı": ("Qaytarma ID", "count"), "Geri ödəniş": ("Geri ödəniş", "sum")})
qm["Satış sətri sayı"] = s.groupby("Məhsul (kod)").size()
qm["Qaytarma faizi"] = qm["Qaytarma sayı"] / qm["Satış sətri sayı"]
qm["Əsas səbəb"] = q.groupby("Məhsul (kod)")["Səbəb"].agg(lambda x: x.value_counts().index[0])
print(qm.sort_values("Qaytarma sayı", ascending=False).head(10).round(4).to_string())

# --------------------------------------------------------------------------------------------------
# 8. KAMPANİYA EFFEKTİVLİYİ
# --------------------------------------------------------------------------------------------------
print("\n=== 8.1. Gün növü üzrə (Tarix[Gün növü]) ===")
setirler = []
for nov, sd in s.groupby("Gün növü"):
    setirler.append({"Gün növü": nov, "Satış günü": sd["Tarix"].nunique(), "Xalis satış": sd["Xalis satış"].sum(),
                     "Gündəlik orta satış": sd["Xalis satış"].sum() / sd["Tarix"].nunique(),
                     "Mənfəət marjası": (sd["Xalis satış"].sum() - sd["Maya"].sum()) / sd["Xalis satış"].sum()})
print(pd.DataFrame(setirler).set_index("Gün növü").round(4).to_string())

print("\n=== 8.2. Kampaniya × İl (Tarix[Kampaniya]) — müqayisə həmin ilin adi günü ilə ===")
setirler = []
for (il, ad), sd in s[s["Gün növü"] == "Kampaniya günü"].groupby([s["Tarix"].dt.year, "Kampaniya (gün)"]):
    adi = s[(s["Gün növü"] == "Adi gün") & (s["Tarix"].dt.year == il)]
    adi_gun = adi["Xalis satış"].sum() / adi["Tarix"].nunique()
    gun = sd["Xalis satış"].sum() / sd["Tarix"].nunique()
    setirler.append({"İl": il, "Kampaniya": ad, "Gün": sd["Tarix"].nunique(), "Xalis satış": sd["Xalis satış"].sum(),
                     "Gündəlik orta satış": gun, "Adi gün ortası": adi_gun, "Kampaniya effekti": (gun - adi_gun) / adi_gun,
                     "Mənfəət marjası": (sd["Xalis satış"].sum() - sd["Maya"].sum()) / sd["Xalis satış"].sum()})
print(pd.DataFrame(setirler).set_index(["İl", "Kampaniya"]).round(4).to_string())

print("\n=== 8.3. Kampaniya açarı üzrə (Kampaniyalar cədvəli — endirim alan satışlar) ===")
kamp_sd = s[s["Kampaniya açarı"].notna()]
kc = kamp_sd.groupby("Kampaniya açarı").agg(**{"Sətir": ("Sətir açarı", "count"), "Xalis satış": ("Xalis satış", "sum"),
                                              "Brüt": ("Brüt", "sum"), "Maya": ("Maya", "sum")})
kc["Endirim məbləği"] = kc["Brüt"] - kc["Xalis satış"]
kc["Mənfəət marjası"] = (kc["Xalis satış"] - kc["Maya"]) / kc["Xalis satış"]
print(kc.drop(columns=["Brüt", "Maya"]).round(4).to_string())
assert round(kc["Xalis satış"].sum(), 2) == round(umumi["Kampaniya satışı"], 2)

# Kampaniya satışı vs kampaniyasız satış — marja
yox = s[s["Kampaniya açarı"].isna()]
print(f"\nMarja: kampaniyalı satış {(kamp_sd['Xalis satış'].sum() - kamp_sd['Maya'].sum()) / kamp_sd['Xalis satış'].sum():.4%} | "
      f"kampaniyasız satış {(yox['Xalis satış'].sum() - yox['Maya'].sum()) / yox['Xalis satış'].sum():.4%}")
