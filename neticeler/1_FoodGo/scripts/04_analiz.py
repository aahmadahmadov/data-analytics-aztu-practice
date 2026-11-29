# 04_analiz.py — rəhbərliyin suallarına rəqəmlə cavab + qrafiklər
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/1_FoodGo/scripts/04_analiz.py
# Oxuyur: temiz_data/*.csv. Yazır: yalnız qrafikler/*.png
# Ölçülər 03_model_ve_dax.md-dəki DAX ölçüləri ilə EYNİ məntiqlə hesablanır.
import os

import matplotlib
matplotlib.use("Agg")  # ekran açmadan .png faylına çək
import matplotlib.pyplot as plt
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_rows", 100)

YOL = "neticeler/1_FoodGo/temiz_data/"
QRAFIK = "neticeler/1_FoodGo/qrafikler/"
os.makedirs(QRAFIK, exist_ok=True)
GECIKME_HEDDI = 45  # dəqiqə; "Gecikmə faizi" ölçüsü ilə eyni

# Rənglər: bir əsas (mavi), boz fon, qırmızı yalnız "pis" üçün
ESAS = "#2E6F9E"
BOZ = "#B0B0B0"
PIS = "#C0392B"

# --------------------------------------------------------------------------------------------------
# 0. DATANI OXU VƏ BİR CƏDVƏLDƏ BİRLƏŞDİR (Power BI-dakı model əlaqələri kimi)
# --------------------------------------------------------------------------------------------------
s = pd.read_csv(YOL + "Sifarisler.csv", parse_dates=["Tarix"])
r = pd.read_csv(YOL + "Restoranlar.csv")
k = pd.read_csv(YOL + "Kuryerler.csv")
h = pd.read_csv(YOL + "Hava.csv", parse_dates=["Tarix"])

# Hər sifarişin yanına restoran, kuryer və hava məlumatını qoy
d = s.merge(r, on="Restoran ID", how="left")
d = d.merge(k, left_on="Kuryer ID", right_on="Kuryer kodu", how="left")
d = d.merge(h, on="Tarix", how="left")
assert len(d) == len(s)  # birləşmədə sətir artmamalı/azalmamalıdır

# Köməkçi sütunlar (DAX ölçülərinin məntiqi)
# Gəlir yalnız ləğv edilməyən sifarişlərdən gəlir; ləğv edilmişdə boş qoyuruq
d["gelir_mebleg"] = d["Məbləğ"].where(d["Ləğv edilib?"] == "Xeyr")
# Ləğv: 1 = bəli, 0 = xeyr (ortası = ləğv faizi)
d["legv"] = (d["Ləğv edilib?"] == "Bəli").astype(float)
# Gecikmə: müddət 45 dəq-dən çoxdursa 1, deyilsə 0; müddət boşdursa (ləğv) boş qalır
d["gecikib"] = (d["Çatdırılma müddəti"] > GECIKME_HEDDI).astype(float).where(d["Çatdırılma müddəti"].notna())
# Kuryer üçün oxunaqlı ad: kod + ad (4 ad təkrarlanır, kod olmadan qarışar)
d["Kuryer"] = d["Kuryer ID"] + " " + d["Soyad Ad"]
# Həftənin günü (0 = bazar ertəsi) və ay nömrəsi
d["hg_nomre"] = d["Tarix"].dt.day_of_week
d["ay"] = d["Tarix"].dt.month

GUNLER = ["B.e.", "Ç.a.", "Çər.", "C.a.", "Cümə", "Şənbə", "Bazar"]  # Tarix cədvəlindəki adlar
AYLAR = ["Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun",
         "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"]

# Ölçü adları DAX-dakı ilə eynidir
ADLAR = {"say": "Sifariş sayı", "gelir": "Gəlir", "cek": "Orta çek",
         "muddet": "Orta çatdırılma müddəti", "gecikme": "Gecikmə faizi",
         "reytinq": "Orta reytinq", "legv": "Ləğv faizi", "gun": "Gün sayı"}


# Bir sütun üzrə bütün əsas ölçüləri hesablayan funksiya (Power BI-da: sətirdə sütun, dəyərlərdə ölçülər)
def olculer(sutun):
    cedvel = d.groupby(sutun).agg(
        say=("Sifariş ID", "size"),
        gelir=("gelir_mebleg", "sum"),
        cek=("gelir_mebleg", "mean"),
        muddet=("Çatdırılma müddəti", "mean"),
        gecikme=("gecikib", "mean"),
        reytinq=("Reytinq", "mean"),
        legv=("legv", "mean"),
        gun=("Tarix", "nunique"),
    )
    cedvel = cedvel.rename(columns=ADLAR)
    # Gündə orta sifariş: fərqli sayda günü olan qrupları (hava, həftə günü) ədalətli müqayisə üçün
    cedvel["Gündə orta sifariş"] = cedvel["Sifariş sayı"] / cedvel["Gün sayı"]
    return cedvel


# Üfüqi, sıralanmış bar qrafiki (ən böyük yuxarıda). "pisler" siyahısındakı barlar qırmızı olur
def bar_qrafik(seriya, basliq, x_etiket, fayl, pisler=(), format_="{:,.0f}"):
    seriya = seriya.sort_values()
    rengler = [PIS if ad in pisler else ESAS for ad in seriya.index]
    fig, ax = plt.subplots(figsize=(9, max(3.5, 0.38 * len(seriya) + 1)))
    ax.barh([str(i) for i in seriya.index], seriya.values, color=rengler)
    for i, deyer in enumerate(seriya.values):
        ax.text(deyer, i, " " + format_.format(deyer), va="center", fontsize=9)
    ax.set_title(basliq, fontsize=12, loc="left")
    ax.set_xlabel(x_etiket)
    ax.set_xlim(min(0, seriya.min() * 1.5), seriya.max() * 1.15)  # ox 0-dan başlayır (mənfi dəyər varsa, ondan)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(QRAFIK + fayl, dpi=120)
    plt.close(fig)
    print(f"  qrafik: qrafikler/{fayl}")


# Yoxlama: ümumi rəqəmlər 03-cü mərhələnin cavab açarı ilə eyni olmalıdır
assert round(d["gelir_mebleg"].sum(), 2) == 2191048.73
assert round(d["Çatdırılma müddəti"].mean(), 2) == 37.07
assert round(d["gecikib"].mean(), 4) == 0.2165
assert round(d["Reytinq"].mean(), 3) == 4.578
# Hər gün ən azı 1 sifariş var (yoxsa "Gündə orta sifariş" səhv olardı)
assert d["Tarix"].nunique() == 365
print("Ümumi rəqəmlər 03-cü mərhələ ilə eynidir: OK")
# Yeni (13-cü) ölçü "Gündə orta sifariş" üçün filtrsiz kart dəyəri
print(f"Gündə orta sifariş (bütün il): {len(d) / d['Tarix'].nunique():.1f}")

# --------------------------------------------------------------------------------------------------
# SUAL 1. HARADA SİFARİŞ ÇOXDUR? (çatdırılma rayonu, restoran)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 1. Harada sifariş çoxdur? ===")
# Şəhər/Rayon = müştərinin (çatdırılma ünvanının) rayonu
rayon = olculer("Şəhər/Rayon").sort_values("Sifariş sayı", ascending=False)
rayon["Sifariş payı"] = rayon["Sifariş sayı"] / rayon["Sifariş sayı"].sum()
print(rayon[["Sifariş sayı", "Sifariş payı", "Gəlir", "Orta çek"]].round(3).to_string())
top3 = rayon.head(3)
print(f"Ən çox sifariş verən 3 rayon ({', '.join(top3.index)}): "
      f"{top3['Sifariş payı'].sum():.1%} sifariş")

# Restoranlar gəlirə görə
restoran = olculer("Restoran adı").sort_values("Gəlir", ascending=False)
restoran["Gəlir payı %"] = restoran["Gəlir"] / restoran["Gəlir"].sum()
print("\nGəlirə görə ilk 10 restoran:")
print(restoran[["Sifariş sayı", "Gəlir", "Gəlir payı %", "Orta çek"]].head(10).round(3).to_string())
print(f"İlk 10 restoranın gəlir payı: {restoran['Gəlir payı %'].head(10).sum():.1%} (61 restorandan)")

bar_qrafik(rayon["Sifariş sayı"], "Çatdırılma rayonu üzrə sifariş sayı, 2025 (ədəd)",
           "Sifariş sayı (ədəd)", "01_rayon_sifaris.png")
bar_qrafik(restoran["Gəlir"].head(10) / 1000, "Ən çox gəlir gətirən 10 restoran, 2025 (min AZN)",
           "Gəlir (min AZN)", "02_restoran_gelir_top10.png", format_="{:,.1f}")

# --------------------------------------------------------------------------------------------------
# SUAL 2. NƏ VAXT SİFARİŞ ÇOXDUR? (ay, həftənin günü, saat)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 2. Nə vaxt sifariş çoxdur? ===")
# Aylar: ayların gün sayı fərqlidir (28–31), ona görə gündə orta sifarişə də baxırıq
ay = olculer("ay")
ay.index = AYLAR
# Hər ayda neçə yağışlı/qarlı gün olub (gecikmə ilə müqayisə üçün)
pis_gunler = h[h["Hava vəziyyəti"].isin(["Yağışlı", "Qarlı"])].groupby(h["Tarix"].dt.month).size()
ay["Yağışlı/qarlı gün"] = pis_gunler.reindex(range(1, 13), fill_value=0).values
print(ay[["Sifariş sayı", "Gündə orta sifariş", "Gəlir", "Gecikmə faizi", "Yağışlı/qarlı gün"]].round(3).to_string())

# Həftənin günü: 2025-də Çərşənbə 53 dəfə, qalanları 52 dəfə var — ona görə gündə orta
hg = olculer("hg_nomre")
hg.index = GUNLER
print("\n" + hg[["Sifariş sayı", "Gün sayı", "Gündə orta sifariş"]].round(1).to_string())
heftesonu = hg.loc[["Cümə", "Şənbə", "Bazar"], "Sifariş sayı"].sum() / hg.loc[["Cümə", "Şənbə", "Bazar"], "Gün sayı"].sum()
isgunu = hg.loc[["B.e.", "Ç.a.", "Çər.", "C.a."], "Sifariş sayı"].sum() / hg.loc[["B.e.", "Ç.a.", "Çər.", "C.a."], "Gün sayı"].sum()
print(f"Cümə–Bazar gündə orta {heftesonu:.0f}, B.e.–C.a. gündə orta {isgunu:.0f} sifariş "
      f"(fərq {heftesonu / isgunu - 1:+.1%})")

# Saat
saat = olculer("Saat")
saat["Sifariş payı"] = saat["Sifariş sayı"] / saat["Sifariş sayı"].sum()
print("\n" + saat[["Sifariş sayı", "Sifariş payı", "Orta çatdırılma müddəti", "Gecikmə faizi"]].round(3).to_string())
nahar = saat.loc[12:14, "Sifariş payı"].sum()
axsam = saat.loc[19:21, "Sifariş payı"].sum()
print(f"Nahar (12:00–14:59) payı: {nahar:.1%}, axşam (19:00–21:59) payı: {axsam:.1%}")

# Ən çox sifariş olan 5 gün
gunluk = d.groupby("Tarix").agg(say=("Sifariş ID", "size")).join(h.set_index("Tarix"))
print("\nƏn çox sifariş olan 5 gün:")
print(gunluk.sort_values("say", ascending=False).head(5).to_string())

# Qrafik: ay üzrə gündə orta sifariş (xətt qrafiki — zamanla dəyişmə)
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(AYLAR, ay["Gündə orta sifariş"], marker="o", color=ESAS)
for i, deyer in enumerate(ay["Gündə orta sifariş"]):
    ax.text(i, deyer + 4, f"{deyer:.0f}", ha="center", fontsize=9)
ax.set_title("Gündə orta sifariş sayı, aylar üzrə, 2025 (ədəd)", fontsize=12, loc="left")
ax.set_ylabel("Gündə orta sifariş (ədəd)")
ax.set_ylim(0, ay["Gündə orta sifariş"].max() * 1.15)
ax.tick_params(axis="x", rotation=45)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "03_ay_gundelik_sifaris.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/03_ay_gundelik_sifaris.png")

# Qrafik: saat üzrə sifariş (saat təbii sıradadır; pik saatlar vurğulanır)
fig, ax = plt.subplots(figsize=(10, 4))
rengler = [ESAS if saat_ in (19, 20) else BOZ for saat_ in saat.index]
ax.bar(saat.index, saat["Sifariş sayı"], color=rengler)
ax.set_title("Saat üzrə sifariş sayı, 2025 (ədəd) — 19:00 və 20:00 ən yüklü saatlardır", fontsize=12, loc="left")
ax.set_xlabel("Sifariş saatı (0–23)")
ax.set_ylabel("Sifariş sayı (ədəd)")
ax.set_xticks(range(24))
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "04_saat_sifaris.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/04_saat_sifaris.png")

bar_qrafik(hg["Gündə orta sifariş"], "Həftənin günü üzrə gündə orta sifariş, 2025 (ədəd)",
           "Gündə orta sifariş (ədəd)", "05_heftenin_gunu.png")

# --------------------------------------------------------------------------------------------------
# SUAL 3. ÇATDIRILMA NİYƏ GECİKİR? (hava, rayon, saat, nəqliyyat, kuryer)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 3. Çatdırılma niyə gecikir? ===")
print(f"Gecikmə = çatdırılma müddəti > {GECIKME_HEDDI} dəq (bizim fərziyyəmiz)")

# 3a. Hava
hava = olculer("Hava vəziyyəti").sort_values("Gecikmə faizi", ascending=False)
print("\nHava üzrə:")
print(hava[["Gün sayı", "Gündə orta sifariş", "Orta çatdırılma müddəti", "Gecikmə faizi",
            "Ləğv faizi", "Orta reytinq"]].round(3).to_string())
yagis_artim = hava.loc["Yağışlı", "Gündə orta sifariş"] / hava.loc["Günəşli", "Gündə orta sifariş"] - 1
print(f"Yağışlı gündə günəşli günə nisbətən {yagis_artim:+.1%} çox sifariş")
# Bütün gecikmələrin neçə faizi yağışlı/qarlı günlərə düşür?
gecikenler = d[d["gecikib"] == 1]
pis_hava_payi = gecikenler["Hava vəziyyəti"].isin(["Yağışlı", "Qarlı"]).mean()
pis_hava_gun = hava.loc[["Yağışlı", "Qarlı"], "Gün sayı"].sum()
print(f"Gecikən {len(gecikenler):,} sifarişin {pis_hava_payi:.1%}-i yağışlı/qarlı günlərdədir "
      f"(ilin {pis_hava_gun} günü, {pis_hava_gun / 365:.1%})")

# 3b. Çatdırılma rayonu
rayon_m = rayon.sort_values("Orta çatdırılma müddəti", ascending=False)
print("\nÇatdırılma rayonu üzrə:")
print(rayon_m[["Orta çatdırılma müddəti", "Gecikmə faizi", "Orta reytinq"]].round(3).to_string())
# Müqayisə: restoranın öz rayonu müddətə təsir edirmi?
restoran_rayonu = d.groupby("Rayon")["Çatdırılma müddəti"].mean()
print(f"Restoranın rayonu üzrə orta müddət: {restoran_rayonu.min():.1f}–{restoran_rayonu.max():.1f} dəq "
      f"(çatdırılma rayonu üzrə: {rayon_m['Orta çatdırılma müddəti'].min():.1f}–"
      f"{rayon_m['Orta çatdırılma müddəti'].max():.1f} dəq)")

# 3c. Saat: pik (19:00–20:59) və qalan saatlar
d["pik"] = d["Saat"].isin([19, 20]).map({True: "Pik (19–20)", False: "Qalan saatlar"})
pik = olculer("pik")
print("\nPik saat və qalan saatlar:")
print(pik[["Sifariş sayı", "Orta çatdırılma müddəti", "Gecikmə faizi"]].round(3).to_string())
print(f"Pik saatların (19:00–20:59) sifariş payı: {pik.loc['Pik (19–20)', 'Sifariş sayı'] / len(d):.1%}")
# Pik saatın təsiri hər havada var mı?
pik_hava = d.pivot_table(index="Hava vəziyyəti", columns="pik", values="Çatdırılma müddəti", aggfunc="mean")
pik_hava["Fərq (dəq)"] = pik_hava["Pik (19–20)"] - pik_hava["Qalan saatlar"]
print("Hava × pik saat, orta müddət (dəq):")
print(pik_hava.round(1).to_string())

# 3d. Nəqliyyat
neqliyyat = olculer("Nəqliyyat").sort_values("Orta çatdırılma müddəti", ascending=False)
print("\nNəqliyyat üzrə:")
print(neqliyyat[["Sifariş sayı", "Orta çatdırılma müddəti", "Gecikmə faizi", "Orta reytinq"]].round(3).to_string())
# Piyada kuryerlər uzaq rayonlara çox göndərilirmi? Hər rayonda piyada ilə avtomobil fərqi
rayon_neq = d.pivot_table(index="Şəhər/Rayon", columns="Nəqliyyat", values="Çatdırılma müddəti", aggfunc="mean")
rayon_neq["Piyada − Avtomobil"] = rayon_neq["Piyada"] - rayon_neq["Avtomobil"]
print("Hər rayonda piyada − avtomobil fərqi (dəq): "
      f"{rayon_neq['Piyada − Avtomobil'].min():.1f}–{rayon_neq['Piyada − Avtomobil'].max():.1f}")
piyada_uzaq = d[d["Nəqliyyat"] == "Piyada"]["Şəhər/Rayon"].isin(["Xəzər", "Qaradağ"]).mean()
hamisi_uzaq = d["Şəhər/Rayon"].isin(["Xəzər", "Qaradağ"]).mean()
print(f"Xəzər+Qaradağ payı: piyada kuryerlərdə {piyada_uzaq:.1%}, bütün sifarişlərdə {hamisi_uzaq:.1%}")

# 3e. Müddət və reytinq: gecikmə müştərini nə qədər narazı edir?
d["muddet_qrupu"] = pd.cut(d["Çatdırılma müddəti"], bins=[0, 30, 45, 60, 1000],
                           labels=["≤30 dəq", "31–45 dəq", "46–60 dəq", ">60 dəq"])
muddet_q = d.groupby("muddet_qrupu", observed=True).agg(say=("Sifariş ID", "size"), reytinq=("Reytinq", "mean"))
print("\nÇatdırılma müddəti qrupu → orta reytinq:")
print(muddet_q.round(3).to_string())

bar_qrafik(hava["Gecikmə faizi"] * 100, "Hava üzrə gecikmə faizi (>45 dəq), 2025 (%)",
           "Gecikən sifarişlərin payı (%)", "06_hava_gecikme.png", pisler=("Yağışlı", "Qarlı"), format_="{:.1f}%")
bar_qrafik(rayon_m["Orta çatdırılma müddəti"], "Çatdırılma rayonu üzrə orta çatdırılma müddəti, 2025 (dəq)",
           "Orta müddət (dəq)", "07_rayon_muddet.png", pisler=("Xəzər", "Qaradağ"), format_="{:.1f}")
bar_qrafik(neqliyyat["Orta çatdırılma müddəti"], "Nəqliyyat növü üzrə orta çatdırılma müddəti, 2025 (dəq)",
           "Orta müddət (dəq)", "08_neqliyyat_muddet.png", pisler=("Piyada",), format_="{:.1f}")

# Qrafik: müddət qrupu → reytinq (sıra təbiidir: qısadan uzuna)
fig, ax = plt.subplots(figsize=(8, 4))
rengler = [ESAS, ESAS, PIS, PIS]
ax.bar(muddet_q.index.astype(str), muddet_q["reytinq"], color=rengler)
for i, deyer in enumerate(muddet_q["reytinq"]):
    ax.text(i, deyer + 0.05, f"{deyer:.2f}", ha="center", fontsize=10)
ax.set_title("Çatdırılma müddətinə görə orta reytinq, 2025 (1–5 bal)", fontsize=12, loc="left")
ax.set_xlabel("Çatdırılma müddəti")
ax.set_ylabel("Orta reytinq (bal)")
ax.set_ylim(0, 5.3)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "09_muddet_reytinq.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/09_muddet_reytinq.png")

# --------------------------------------------------------------------------------------------------
# SUAL 4. HANSI RESTORANLAR YAXŞI/PİS İŞLƏYİR? (gəlir, reytinq, ləğv)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 4. Restoranlar ===")
print("Gəlirə görə ən zəif 5 restoran:")
print(restoran[["Sifariş sayı", "Gəlir", "Orta çek", "Orta reytinq", "Ləğv faizi"]].tail(5).round(3).to_string())
print(f"\nRestoranlar arasında orta reytinq: {restoran['Orta reytinq'].min():.2f}–{restoran['Orta reytinq'].max():.2f}")
print(f"Restoranlar arasında ləğv faizi: {restoran['Ləğv faizi'].min():.1%}–{restoran['Ləğv faizi'].max():.1%}")
print(f"Restoranlar arasında orta müddət: {restoran['Orta çatdırılma müddəti'].min():.1f}–"
      f"{restoran['Orta çatdırılma müddəti'].max():.1f} dəq")
print("Ləğv faizi ən yüksək 3 restoran:")
print(restoran.sort_values("Ləğv faizi", ascending=False)[["Sifariş sayı", "Ləğv faizi"]].head(3).round(3).to_string())

# Mətbəx üzrə: gəlir fərqi sifariş sayından yoxsa çekdən gəlir?
metbex = olculer("Mətbəx").sort_values("Gəlir", ascending=False)
metbex["Restoran sayı"] = r.groupby("Mətbəx").size()
print("\nMətbəx üzrə:")
print(metbex[["Restoran sayı", "Sifariş sayı", "Gəlir", "Orta çek", "Orta reytinq"]].round(2).to_string())
suşi_pay = metbex.loc["Suşi", "Gəlir"] / metbex["Gəlir"].sum()
print(f"Suşi: sifarişlərin {metbex.loc['Suşi', 'Sifariş sayı'] / len(d):.1%}-i, gəlirin {suşi_pay:.1%}-i")

# Yeni açılan restoran: Lavaş & Co (açılış 2025-06-01)
lavas = d[d["Restoran adı"] == "Lavaş & Co"].groupby("ay").size()
lavas.index = [AYLAR[i - 1] for i in lavas.index]
print("\nLavaş & Co (2025-də açılıb) — aylıq sifariş sayı:")
print(lavas.to_string())
print(f"Lavaş & Co 2025 gəliri: {restoran.loc['Lavaş & Co', 'Gəlir']:,.2f} AZN")

bar_qrafik(metbex["Gəlir"] / 1000, "Mətbəx üzrə gəlir, 2025 (min AZN)", "Gəlir (min AZN)",
           "10_metbex_gelir.png", format_="{:,.0f}")

# --------------------------------------------------------------------------------------------------
# SUAL 5. HANSI KURYERLƏR YAXŞI/PİS İŞLƏYİR? (müddət, reytinq)
# --------------------------------------------------------------------------------------------------
print("\n=== SUAL 5. Kuryerlər ===")
kuryer = olculer("Kuryer")
kuryer["Nəqliyyat"] = d.groupby("Kuryer")["Nəqliyyat"].first()
kuryer = kuryer.sort_values("Orta çatdırılma müddəti")
cols = ["Nəqliyyat", "Sifariş sayı", "Orta çatdırılma müddəti", "Gecikmə faizi", "Orta reytinq"]
print("Ən sürətli 5 kuryer:")
print(kuryer[cols].head(5).round(3).to_string())
print("Ən yavaş 5 kuryer:")
print(kuryer[cols].tail(5).round(3).to_string())
print("Reytinqi ən aşağı 5 kuryer:")
print(kuryer.sort_values("Orta reytinq")[cols].head(5).round(3).to_string())
qalan_kuryerler = kuryer[~kuryer.index.str.startswith("K-017")]
print(f"K-017-dən başqa kuryerlərin orta reytinqi: {qalan_kuryerler['Orta reytinq'].min():.3f}–"
      f"{qalan_kuryerler['Orta reytinq'].max():.3f}")
print(f"Kuryerlər arasında sifariş sayı: {kuryer['Sifariş sayı'].min()}–{kuryer['Sifariş sayı'].max()} "
      "(iş yükü bərabər bölünüb)")

# K-017 aylar üzrə: reytinq birdən düşürmü?
k017 = d[d["Kuryer ID"] == "K-017"]
k017_ay = k017.groupby("ay").agg(reytinq=("Reytinq", "mean"), muddet=("Çatdırılma müddəti", "mean"))
qalan_ay = d[d["Kuryer ID"] != "K-017"].groupby("ay").agg(reytinq=("Reytinq", "mean"))
k017_ay["qalan kuryerlər reytinqi"] = qalan_ay["reytinq"]
k017_ay.index = AYLAR
print("\nK-017 İsmayılova Səma — aylar üzrə:")
print(k017_ay.round(2).to_string())
evvel = k017[k017["ay"] <= 7]["Reytinq"].mean()
sonra = k017[k017["ay"] >= 8]["Reytinq"].mean()
print(f"K-017 reytinqi: Yanvar–İyul {evvel:.2f}, Avqust–Dekabr {sonra:.2f}")
# Avqust–Dekabr: K-017 ilə eyni nəqliyyatlı (Motosiklet) digər kuryerlər
moto_sonra = d[(d["Nəqliyyat"] == "Motosiklet") & (d["Kuryer ID"] != "K-017") & (d["ay"] >= 8)]
print(f"Avqust–Dekabr digər motosikletçilər: reytinq {moto_sonra['Reytinq'].mean():.2f}, "
      f"müddət {moto_sonra['Çatdırılma müddəti'].mean():.1f} dəq; "
      f"K-017 müddət {k017[k017['ay'] >= 8]['Çatdırılma müddəti'].mean():.1f} dəq")

# Qrafik: hər kuryer bir nöqtə — x = müddət, y = reytinq
fig, ax = plt.subplots(figsize=(9, 5.5))
for neq, reng in [("Avtomobil", ESAS), ("Motosiklet", "#7FB3D5"), ("Moped", "#5D6D7E"),
                  ("Velosiped", "#A9CCE3"), ("Piyada", "#E67E22")]:
    qrup = kuryer[kuryer["Nəqliyyat"] == neq]
    ax.scatter(qrup["Orta çatdırılma müddəti"], qrup["Orta reytinq"], color=reng, label=neq, s=40)
setir = kuryer[kuryer.index.str.startswith("K-017")].iloc[0]
ax.scatter(setir["Orta çatdırılma müddəti"], setir["Orta reytinq"], color=PIS, s=90, label="K-017")
ax.annotate("K-017 İsmayılova Səma:\nmüddət normal, reytinq çox aşağı",
            (setir["Orta çatdırılma müddəti"], setir["Orta reytinq"]),
            xytext=(39.5, 4.05), arrowprops={"arrowstyle": "->"}, fontsize=9)
ax.set_title("Kuryerlər: orta çatdırılma müddəti və orta reytinq, 2025 (80 kuryer)", fontsize=12, loc="left")
ax.set_xlabel("Orta çatdırılma müddəti (dəq)")
ax.set_ylabel("Orta reytinq (1–5 bal)")
ax.legend(title="Nəqliyyat", fontsize=8)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "11_kuryer_muddet_reytinq.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/11_kuryer_muddet_reytinq.png")

# Qrafik: K-017 aylar üzrə reytinq və qalan kuryerlər
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(AYLAR, k017_ay["reytinq"], marker="o", color=PIS, label="K-017 İsmayılova Səma")
ax.plot(AYLAR, k017_ay["qalan kuryerlər reytinqi"], marker="o", color=BOZ, label="Qalan 79 kuryer")
ax.set_title("Orta reytinq aylar üzrə: K-017 və qalan kuryerlər, 2025 (1–5 bal)", fontsize=12, loc="left")
ax.set_ylabel("Orta reytinq (bal)")
ax.set_ylim(0, 5.2)
ax.tick_params(axis="x", rotation=45)
ax.legend(fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(QRAFIK + "12_K017_reytinq_aylar.png", dpi=120)
plt.close(fig)
print("  qrafik: qrafikler/12_K017_reytinq_aylar.png")

# --------------------------------------------------------------------------------------------------
# BONUS. Küləkli havada kim gecikir? (hava × nəqliyyat)
# --------------------------------------------------------------------------------------------------
print("\n=== BONUS. Hava × nəqliyyat ===")
hava_neq = d.pivot_table(index="Nəqliyyat", columns="Hava vəziyyəti", values="Çatdırılma müddəti", aggfunc="mean")
hava_neq = hava_neq[["Günəşli", "Buludlu", "Küləkli", "Yağışlı", "Qarlı"]]
hava_neq["Külək təsiri (dəq)"] = hava_neq["Küləkli"] - hava_neq["Günəşli"]
print(hava_neq.round(1).to_string())

bar_qrafik(hava_neq["Külək təsiri (dəq)"],
           "Küləkli gündə günəşli günə nisbətən əlavə çatdırılma müddəti (dəq)",
           "Əlavə müddət (dəq)", "13_kulek_neqliyyat.png",
           pisler=("Motosiklet", "Moped", "Velosiped"), format_="{:+.1f}")

print("\nHazırdır.")
