# 03_model.py — DAX ölçülərinin CAVAB AÇARI (Power BI-da alınmalı olan düzgün rəqəmlər)
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/1_FoodGo/scripts/03_model.py
# Hər hesablama 03_model_ve_dax.md-dəki DAX ölçüsü ilə EYNİ məntiqi izləyir.
# Yalnız temiz_data/*.csv oxunur, heç nə yazılmır.
import pandas as pd

pd.set_option("display.width", 200)

YOL = "neticeler/1_FoodGo/temiz_data/"
GECIKME_HEDDI = 45  # dəqiqə; "Gecikmə faizi" ölçüsündəki rəqəmlə eyni olmalıdır

# Cədvəlləri oxu
s = pd.read_csv(YOL + "Sifarisler.csv", parse_dates=["Tarix"])
r = pd.read_csv(YOL + "Restoranlar.csv")
k = pd.read_csv(YOL + "Kuryerler.csv")
h = pd.read_csv(YOL + "Hava.csv", parse_dates=["Tarix"])

# --------------------------------------------------------------------------------------------------
# 1. MODEL YOXLAMASI — əlaqələr 1:* ola bilərmi?
# --------------------------------------------------------------------------------------------------
print("=== 1. Model yoxlaması ===")
# "1" tərəfində açar unikal olmalıdır
assert r["Restoran ID"].is_unique and k["Kuryer kodu"].is_unique and h["Tarix"].is_unique
# Faktdakı hər açar ölçü cədvəlində tapılmalıdır (bağlanmayan sətir = 0)
assert s["Restoran ID"].isin(r["Restoran ID"]).all()
assert s["Kuryer ID"].isin(k["Kuryer kodu"]).all()
assert s["Tarix"].isin(h["Tarix"]).all()

# Tarix cədvəli: DAX-dakı kimi ilk ilin 1 yanvarından son ilin 31 dekabrına qədər hər gün
ilk = pd.Timestamp(s["Tarix"].min().year, 1, 1)
son = pd.Timestamp(s["Tarix"].max().year, 12, 31)
tarix = pd.DataFrame({"Date": pd.date_range(ilk, son, freq="D")})
assert s["Tarix"].isin(tarix["Date"]).all()
print(f"Sifarisler {len(s)} | Restoranlar {len(r)} | Kuryerler {len(k)} | Hava {len(h)} | Tarix {len(tarix)} sətir")
print(f"Tarix aralığı: {ilk.date()} — {son.date()}")
print("Bütün açarlar unikaldır, faktdakı bütün açarlar ölçü cədvəllərində var: OK")

# --------------------------------------------------------------------------------------------------
# 2. ÖLÇÜLƏR — filtrsiz (bütün data). Power BI-da Card vizualında bu rəqəmlər görünməlidir
# --------------------------------------------------------------------------------------------------
# Ölçüləri istənilən alt-cədvəl üçün hesablayan funksiya (ay, hava və s. üzrə də istifadə edirik)
def olculer(d):
    cat = d[d["Ləğv edilib?"] == "Xeyr"]          # çatdırılan (ləğv edilməyən) sifarişlər
    muddet = d["Çatdırılma müddəti"].dropna()      # DAX-da COUNT / AVERAGE boşları saymır
    return {
        "Sifariş sayı": len(d),                                         # COUNTROWS
        "Ləğv edilən sifariş": int((d["Ləğv edilib?"] == "Bəli").sum()),
        "Ləğv faizi": (d["Ləğv edilib?"] == "Bəli").mean(),
        "Gəlir": cat["Məbləğ"].sum(),                                   # SUM, boşlar = 0
        "Orta çek": cat["Məbləğ"].mean(),                               # AVERAGE boşları atır
        "Orta çatdırılma müddəti": muddet.mean(),
        "Orta reytinq": d["Reytinq"].mean(),
        "Çatdırılma haqqı": cat["Çatdırılma haqqı"].sum(),
        "Gecikmə faizi": (muddet > GECIKME_HEDDI).mean(),
    }


print("\n=== 2. Filtrsiz (Card) dəyərlər ===")
umumi = olculer(s)
for ad, deyer in umumi.items():
    print(f"{ad:28} {deyer:,.4f}")

# Mərhələ 2-nin cavab açarı ilə üst-üstə düşməlidir
assert round(umumi["Gəlir"], 2) == 2191048.73
assert umumi["Ləğv edilən sifariş"] == 5366
print("Mərhələ 2 rəqəmləri ilə eynidir: OK")

# --------------------------------------------------------------------------------------------------
# 3. AYLAR ÜZRƏ — Tarix[Ay] sətirli cədvəl vizualında görünməli rəqəmlər (+ MoM)
# --------------------------------------------------------------------------------------------------
print("\n=== 3. Aylar üzrə (2025) ===")
setirler = []
for ay in range(1, 13):
    setir = olculer(s[s["Tarix"].dt.month == ay])
    setir["Ay"] = ay
    setirler.append(setir)
aylar = pd.DataFrame(setirler).set_index("Ay")

# Keçən ayın gəliri = bir sətir yuxarıdakı ayın gəliri (Yanvar üçün boş: 2024 datası yoxdur)
aylar["Keçən ayın gəliri"] = aylar["Gəlir"].shift(1)
# MoM artım % = (bu ay − keçən ay) / keçən ay
aylar["MoM artım %"] = (aylar["Gəlir"] - aylar["Keçən ayın gəliri"]) / aylar["Keçən ayın gəliri"]

sutunlar = ["Sifariş sayı", "Ləğv faizi", "Gəlir", "Keçən ayın gəliri", "MoM artım %",
            "Orta çek", "Orta çatdırılma müddəti", "Orta reytinq", "Gecikmə faizi"]
print(aylar[sutunlar].round(4).to_string())
# Ayların cəmi il cəminə bərabər olmalıdır
assert round(aylar["Gəlir"].sum(), 2) == round(umumi["Gəlir"], 2)
assert aylar["Sifariş sayı"].sum() == umumi["Sifariş sayı"]
# Filtrsiz kartda "Keçən ayın gəliri": DATEADD bütün ili 1 ay geri çəkir, 2024-cü il Tarix-də yoxdur,
# ona görə yalnız Yanvar–Noyabr qalır. Bu rəqəm kartda mənasızdır, yalnız yoxlama üçündür
print(f"\nFiltrsiz 'Keçən ayın gəliri' (Yanvar–Noyabr cəmi): {aylar.loc[1:11, 'Gəlir'].sum():,.2f}")

# --------------------------------------------------------------------------------------------------
# 4. GƏLİR PAYI % — restoran üzrə (ən çox gəlir gətirən 5 restoran)
# --------------------------------------------------------------------------------------------------
print("\n=== 4. Gəlir payı % — top 5 restoran ===")
cat = s[s["Ləğv edilib?"] == "Xeyr"].merge(r, on="Restoran ID")
restoran_gelir = cat.groupby("Restoran adı")["Məbləğ"].sum().sort_values(ascending=False)
pay = restoran_gelir / restoran_gelir.sum()
print(pd.DataFrame({"Gəlir": restoran_gelir.round(2), "Pay %": pay.round(4)}).head(5).to_string())
assert round(pay.sum(), 6) == 1.0

# --------------------------------------------------------------------------------------------------
# 5. HAVA ÜZRƏ — Hava → Sifarisler əlaqəsinin düz işlədiyini yoxlamaq üçün
# --------------------------------------------------------------------------------------------------
print("\n=== 5. Hava vəziyyəti üzrə ===")
sh = s.merge(h, on="Tarix")
assert len(sh) == len(s)  # birləşmədən sonra sətir itməməli və artmamalıdır
setirler = []
for hava, qrup in sh.groupby("Hava vəziyyəti"):
    setir = olculer(qrup)
    setir["Hava vəziyyəti"] = hava
    setir["Gün sayı"] = qrup["Tarix"].nunique()
    setirler.append(setir)
hava_cedv = pd.DataFrame(setirler).set_index("Hava vəziyyəti")
print(hava_cedv[["Gün sayı", "Sifariş sayı", "Orta çatdırılma müddəti", "Gecikmə faizi", "Ləğv faizi"]].round(4).to_string())
