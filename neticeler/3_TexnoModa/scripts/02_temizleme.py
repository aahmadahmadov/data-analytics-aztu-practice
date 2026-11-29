# 02_temizleme.py — TexnoModa datasını təmizləyir və neticeler/3_TexnoModa/temiz_data/*.csv yazır
# İşə salmaq (repo kökündən): .venv/bin/python neticeler/3_TexnoModa/scripts/02_temizleme.py
# Addımlar Power Query fayllarındakı (power_query/*.m) addımlarla EYNİ sırada gedir.
# Xam fayllara heç nə yazılmır — yalnız oxunur.
import json
import os

import pandas as pd

pd.set_option("display.width", 200)

XAM = "3_TexnoModa_Onlayn_Magaza/"
CIXIS = "neticeler/3_TexnoModa/temiz_data/"


# Hər addımdan sonra qısa yoxlama: sətir sayı neçə idi → neçə oldu
def yoxla(addim, evvel, df):
    print(f"  {addim}: {evvel} → {len(df)} sətir")


# Azərbaycan əlifbasına uyğun kiçik hərf: 'I' → 'ı', 'İ' → 'i' (adi .lower() 'İ'-ni 'i̇' edir)
def az_kicik(metn):
    return metn.replace("I", "ı").replace("İ", "i").lower()


# Azərbaycan əlifbasına uyğun böyük hərf: 'i' → 'İ', 'ı' → 'I'
def az_boyuk(metn):
    return metn.replace("i", "İ").replace("ı", "I").upper()


# Hər sözün 1-ci hərfi böyük, qalanı kiçik (Azərbaycan qaydası ilə): 'QASIMOV SƏBUHİ' → 'Qasımov Səbuhi'
def adi_duzelt(ad):
    if ad is None or pd.isna(ad):
        return ad
    sozler = az_kicik(ad).split(" ")
    return " ".join(az_boyuk(soz[:1]) + soz[1:] for soz in sozler)


assert adi_duzelt("QASIMOV SƏBUHİ") == "Qasımov Səbuhi"
assert adi_duzelt("ismayılov ilkin") == "İsmayılov İlkin"
assert adi_duzelt("Ilkin") == "Ilkin"


# Endirimi paya çevir: '10%' / '0.10' / '10' → 0.10; '' və 'yoxdur' → 0
def endirimi_paya_cevir(metn):
    metn = metn.strip()
    if metn == "" or metn == "yoxdur":
        reqem = 0.0
    else:
        reqem = float(metn.replace("%", ""))
    # '%' varsa və ya rəqəm 1-dən böyükdürsə, faizdir (10 = 10%) → 100-ə böl. Yoxsa artıq paydır (0.10)
    if "%" in metn or reqem >= 1:
        return reqem / 100
    return reqem


assert endirimi_paya_cevir("10%") == endirimi_paya_cevir("0.10") == endirimi_paya_cevir("10") == 0.10
assert endirimi_paya_cevir("yoxdur") == endirimi_paya_cevir("") == endirimi_paya_cevir("0%") == 0


# --------------------------------------------------------------------------------------------------
# XƏRİTƏ CƏDVƏLLƏRİ (mapping) — Power Query-də ayrıca köməkçi sorğulardır (power_query/*_xeritesi.m)
# "yazılış → düzgün dəyər". Siyahıda olmayan yazılış çıxsa, skript dayanır (assert).
# --------------------------------------------------------------------------------------------------
FILIAL_XERITESI = {
    "Gənclik Mall": "F01", "GƏNCLİK MALL": "F01", "Gənclik": "F01", "Genclik Mall": "F01",
    "28 Mall": "F02", "28 mall": "F02", "28MALL": "F02",
    "Gəncə Mall": "F03", "Gəncə": "F03", "Gence Mall": "F03",
    "Lənkəran Mərkəz": "F04", "Lənkəran": "F04", "Lenkeran Merkez": "F04",
    "Sumqayıt Park": "F05", "Sumqayıt": "F05", "Sumqayit Park": "F05",
    "Onlayn": "F00", "onlayn": "F00", "Online": "F00", "Website": "F00", "Mobil tətbiq": "F00",
}
ODENIS_XERITESI = {
    "Kart": "Kart", "kart": "Kart", "KART": "Kart", "Bank kartı": "Kart",
    "Nağd": "Nağd", "nağd": "Nağd", "Nagd": "Nağd",
    "taksit 6": "Taksit 6 ay", "Taksit 6 ay": "Taksit 6 ay", "Taksit-6": "Taksit 6 ay", "Hissə-hissə 6 ay": "Taksit 6 ay",
    "Taksit-12": "Taksit 12 ay", "Taksit 12 ay": "Taksit 12 ay", "Hissə-hissə 12 ay": "Taksit 12 ay",
}
BREND_XERITESI = {
    "Arcline": "Arcline", "Balaca": "Balaca", "Bassly": "Bassly", "Brevio": "Brevio", "Denimo": "Denimo",
    "Klikx": "Klikx", "Lilia": "Lilia", "Tempo": "Tempo", "Vortexa": "Vortexa", "Zentra": "Zentra",
    "Homly": "Homly", "homly": "Homly", "HOMLY": "Homly",
    "Moda Line": "Moda Line", "MODA LİNE": "Moda Line",
    "Novex": "Novex", "NOVEX": "Novex", "novex": "Novex",
    "Orbix": "Orbix", "orbix": "Orbix",
    "Sonik": "Sonik", "sonik": "Sonik",
    "Urbano": "Urbano", "URBANO": "Urbano",
}


# ==================================================================================================
# 1. MƏHSULLAR (ölçü cədvəli = kodları izah edən kataloq). Satış ona istinad etdiyi üçün birinci gəlir
# ==================================================================================================
print("=" * 80)
print("MƏHSULLAR")
print("=" * 80)

# Addım 1: Hər iki vərəqi (Elektronika, Geyim və Aksesuar) aç və alt-alta birləşdir
elektronika = pd.read_excel(XAM + "Mehsullar.xlsx", sheet_name="Elektronika")
geyim = pd.read_excel(XAM + "Mehsullar.xlsx", sheet_name="Geyim və Aksesuar")
assert list(elektronika.columns) == list(geyim.columns), "Vərəqlərin sütun adları fərqlidir"
meh = pd.concat([elektronika, geyim], ignore_index=True)
print(f"  Addım 1 (2 vərəq birləşdi): {len(elektronika)} + {len(geyim)} = {len(meh)} sətir")

# Addım 2: Kodu boş olan sətirləri sil (Excel-də boş qalmış sətirlər olsa)
evvel = len(meh)
meh = meh[meh["Kod"].notna()]
yoxla("Addım 2 (boş Kod silindi)", evvel, meh)
assert meh["Kod"].str.fullmatch(r"TM-\d{4}").all(), "Kod TM-9999 formasında deyil"

# Addım 3: Maya dəyərini rəqəmə çevir: '19.13 AZN' (mətn) → 19.13. Rəqəm olanlar olduğu kimi qalır
azn_sayi = meh["Maya dəyəri"].astype(str).str.contains("AZN").sum()
meh["Maya dəyəri"] = pd.to_numeric(meh["Maya dəyəri"].astype(str).str.replace("AZN", "", regex=False).str.strip(), errors="raise")
print(f"  Addım 3 (maya dəyəri rəqəm): 'AZN' yazılan {azn_sayi} xana düzəldi, boş {meh['Maya dəyəri'].isna().sum()}")

# Addım 4: Brenddə baş/son boşluqları sil: '  Orbix' → 'Orbix'
evvel_unikal = meh["Brend"].nunique()
meh["Brend"] = meh["Brend"].str.strip()
print(f"  Addım 4 (brend boşluqları): yazılış {evvel_unikal} → {meh['Brend'].nunique()}")

# Addım 5: Brendi xəritə ilə düzgün yazılışa sal: 'NOVEX' / 'novex' → 'Novex', 'MODA LİNE' → 'Moda Line'
evvel_unikal = meh["Brend"].nunique()
meh["Brend"] = meh["Brend"].map(BREND_XERITESI)
assert meh["Brend"].notna().all(), "Xəritədə olmayan brend yazılışı var"
print(f"  Addım 5 (brend xəritəsi): yazılış {evvel_unikal} → {meh['Brend'].nunique()} brend")

# Addım 6: Kateqoriya yolunu 3 sütuna ayır: 'Elektronika > Telefonlar > Smartfon'
#          Kateqoriya = 1-ci hissə, Alt-kateqoriya = 2-ci hissə, Növ = sonuncu hissə (2 səviyyəlidə Növ = Alt-kateqoriya)
hisseler = meh["Kateqoriya yolu"].str.split(" > ")
meh["Kateqoriya"] = hisseler.str[0]
meh["Alt-kateqoriya"] = hisseler.str[1]
meh["Növ"] = hisseler.str[-1]
print(f"  Addım 6 (kateqoriya): {meh['Kateqoriya'].nunique()} kateqoriya, {meh['Alt-kateqoriya'].nunique()} alt-kateqoriya, "
      f"{meh['Növ'].nunique()} növ; 2 səviyyəli yol {(hisseler.str.len() == 2).sum()}")

# Addım 7: Vizual üçün unikal ad: 'Denimo Cins şalvar Air (TM-0079)' — eyni adlı məhsullar birləşməsin
meh["Məhsul (kod)"] = meh["Məhsul adı"] + " (" + meh["Kod"] + ")"
print(f"  Addım 7 (unikal ad): təkrarlanan 'Məhsul adı' {meh['Məhsul adı'].duplicated().sum()}, "
      f"təkrarlanan 'Məhsul (kod)' {meh['Məhsul (kod)'].duplicated().sum()}")

# Addım 8: Təkrar kodları sil (yoxlama: təkrar olmamalıdır)
evvel = len(meh)
meh = meh.drop_duplicates(subset="Kod").reset_index(drop=True)
yoxla("Addım 8 (təkrar Kod silindi)", evvel, meh)
assert len(meh) == 146
assert meh["Kod"].is_unique


# ==================================================================================================
# 2. FİLİALLAR (ölçü cədvəli)
# ==================================================================================================
print("\n" + "=" * 80)
print("FİLİALLAR")
print("=" * 80)

# Addım 1: Faylı aç
fil = pd.read_excel(XAM + "Filiallar.xlsx", sheet_name="Filiallar")
print(f"  Addım 1 (oxundu): {len(fil)} sətir")

# Addım 2: Açılış tarixini tarixə çevir: '01.03.2019' (gün.ay.il)
fil["Açılış tarixi"] = pd.to_datetime(fil["Açılış tarixi"], format="%d.%m.%Y")
print(f"  Addım 2 (tarix): {fil['Açılış tarixi'].min().date()} … {fil['Açılış tarixi'].max().date()}")

# Addım 3: Onlayn mağazanın şəhəri '—' → 'Onlayn'
fil["Şəhər"] = fil["Şəhər"].replace("—", "Onlayn")
print(f"  Addım 3 (şəhər): {fil['Şəhər'].tolist()}")

# Addım 4: Kanal sütunu: F00 → 'Onlayn', qalanları → 'Fiziki'
fil["Kanal"] = "Fiziki"
fil.loc[fil["Filial kodu"] == "F00", "Kanal"] = "Onlayn"
print(f"  Addım 4 (kanal): {fil['Kanal'].value_counts().to_dict()}")
assert len(fil) == 6
assert fil["Filial kodu"].is_unique


# ==================================================================================================
# 3. KAMPANİYALAR (ölçü cədvəli)
# ==================================================================================================
print("\n" + "=" * 80)
print("KAMPANİYALAR")
print("=" * 80)

# Addım 1: Faylı aç (Başlama və Bitmə artıq tarix tipindədir)
kam = pd.read_excel(XAM + "Kampaniyalar.xlsx", sheet_name="Kampaniyalar")
print(f"  Addım 1 (oxundu): {len(kam)} sətir")

# Addım 2: Endirimi paya çevir: '15%' → 0.15
kam["Endirim"] = pd.to_numeric(kam["Endirim"].str.replace("%", "", regex=False)) / 100
print(f"  Addım 2 (endirim pay): {sorted(kam['Endirim'].unique().tolist())}")

# Addım 3: Kampaniya açarı = Ad + İl: 'Black Friday 2025' (eyni ad iki ildə təkrarlanır)
kam["Kampaniya açarı"] = kam["Kampaniya"] + " " + kam["Başlama"].dt.year.astype(str)
print(f"  Addım 3 (açar): {kam['Kampaniya açarı'].tolist()}")
assert len(kam) == 11
assert kam["Kampaniya açarı"].is_unique


# ==================================================================================================
# 4. SATIŞLAR (fakt cədvəli = hər satış sətrinin bir sətir olduğu əsas cədvəl)
# ==================================================================================================
print("\n" + "=" * 80)
print("SATIŞLAR")
print("=" * 80)

# Addım 1: CSV-ni aç: ayırıcı ',', UTF-8. Hamısı mətn; boş xana '' olaraq qalır (Power Query də belə görür)
sat = pd.read_csv(XAM + "Satislar_2024_2025.csv", sep=",", encoding="utf-8", dtype=str, keep_default_na=False)
xam_setir_sayi = len(sat)
print(f"  Addım 1 (oxundu): {xam_setir_sayi} sətir, {len(sat.columns)} sütun")

# Addım 2: Sətir nömrəsini tam ədədə çevir
sat["Sətir"] = sat["Sətir"].astype(int)
print(f"  Addım 2 (Sətir tam ədəd): {sorted(sat['Sətir'].unique().tolist())}")

# Addım 3: Tarixi tarixə çevir. '-' varsa ISO ('2024-01-01'), yoxsa Excel seriya nömrəsi ('45292' = 1899-12-30 + 45292 gün)
iso = sat["Tarix"].str.contains("-", regex=False)
iso_tarix = pd.to_datetime(sat["Tarix"].where(iso), format="%Y-%m-%d")
seriya_tarix = pd.Timestamp("1899-12-30") + pd.to_timedelta(pd.to_numeric(sat["Tarix"].where(~iso)), unit="D")
sat["Tarix"] = iso_tarix.where(iso, seriya_tarix)
assert sat["Tarix"].notna().all(), "Oxunmayan tarix var"
print(f"  Addım 3 (tarix): ISO {iso.sum()}, seriya {(~iso).sum()}, oxunmayan 0, aralıq {sat['Tarix'].min().date()} … {sat['Tarix'].max().date()}")

# Addım 4: Miqdardan 'ədəd' sözünü sil: '2 ədəd' → '2'
print(f"  Addım 4: 'ədəd' yazılan {sat['Miqdar'].str.contains('ədəd').sum()}")
sat["Miqdar"] = sat["Miqdar"].str.replace("ədəd", "", regex=False).str.strip()

# Addım 5: Miqdarı tam ədədə çevir: '1.0' → 1
sat["Miqdar"] = pd.to_numeric(sat["Miqdar"], errors="raise").astype(int)
print(f"  Addım 5 (miqdar rəqəm): {sat['Miqdar'].value_counts().sort_index().to_dict()}")

# Addım 6: Mənfi miqdar bayrağı: mənfi olan sətrə 'Bəli' yaz (sətir silinmir)
sat["Miqdar mənfi idi"] = "Xeyr"
sat.loc[sat["Miqdar"] < 0, "Miqdar mənfi idi"] = "Bəli"
print(f"  Addım 6 (bayraq): mənfi miqdar {(sat['Miqdar'] < 0).sum()} sətir (təkrarlar hələ silinməyib)")

# Addım 7: Miqdarı mütləq qiymətə çevir: -1 → 1
sat["Miqdar"] = sat["Miqdar"].abs()
print(f"  Addım 7 (mütləq qiymət): min {sat['Miqdar'].min()}, max {sat['Miqdar'].max()}")

# Addım 8: Vahid qiyməti onluq rəqəmə çevir: '189.99' → 189.99
sat["Vahid qiymət"] = pd.to_numeric(sat["Vahid qiymət"], errors="raise")
print(f"  Addım 8 (vahid qiymət rəqəm): 0 olan {(sat['Vahid qiymət'] == 0).sum()} sətir (təkrarlar hələ silinməyib)")

# Addım 9: Endirimi paya çevir: '10%' / '0.10' / '10' → 0.10; boş və 'yoxdur' → 0
evvel_unikal = sat["Endirim"].nunique()
sat["Endirim"] = sat["Endirim"].map(endirimi_paya_cevir)
print(f"  Addım 9 (endirim pay): yazılış {evvel_unikal} → {sorted(sat['Endirim'].unique().tolist())}")

# Addım 10: Məhsul kodunu standartlaşdır: yalnız rəqəmləri saxla, 'TM-' + 4 rəqəm. ' tm-54 ' → 'TM-0054'
evvel_unikal = sat["Məhsul kodu"].nunique()
sat["Məhsul kodu"] = "TM-" + sat["Məhsul kodu"].str.replace(r"\D", "", regex=True).str.zfill(4)
assert sat["Məhsul kodu"].str.fullmatch(r"TM-\d{4}").all()
print(f"  Addım 10 (məhsul kodu): unikal {evvel_unikal} → {sat['Məhsul kodu'].nunique()}")

# Addım 11: Filial adında baş/son boşluqları sil: '28 Mall ' → '28 Mall'
evvel_unikal = sat["Filial"].nunique()
sat["Filial"] = sat["Filial"].str.strip()
print(f"  Addım 11 (filial boşluqları): yazılış {evvel_unikal} → {sat['Filial'].nunique()}")

# Addım 12: Onlayn alt-kanal: yalnız 'Website' və 'Mobil tətbiq' yazılanda doldurulur, qalanında boş
sat["Onlayn alt-kanal"] = sat["Filial"].where(sat["Filial"].isin(["Website", "Mobil tətbiq"]))
print(f"  Addım 12 (alt-kanal): {sat['Onlayn alt-kanal'].value_counts().to_dict()}, boş {sat['Onlayn alt-kanal'].isna().sum()}")

# Addım 13: Filial yazılışını xəritə ilə filial koduna çevir: '28MALL' → 'F02', 'Website' → 'F00'
sat["Filial"] = sat["Filial"].map(FILIAL_XERITESI)
assert sat["Filial"].notna().all(), "Xəritədə olmayan filial yazılışı var"
sat = sat.rename(columns={"Filial": "Filial kodu"})
print(f"  Addım 13 (filial kodu): {sat['Filial kodu'].value_counts().sort_index().to_dict()}")

# Addım 14: Ödənişi xəritə ilə 4 qrupa sal: 'KART' / 'Bank kartı' → 'Kart', 'Hissə-hissə 6 ay' → 'Taksit 6 ay'
evvel_unikal = sat["Ödəniş"].nunique()
sat["Ödəniş"] = sat["Ödəniş"].map(ODENIS_XERITESI)
assert sat["Ödəniş"].notna().all(), "Xəritədə olmayan ödəniş yazılışı var"
print(f"  Addım 14 (ödəniş): yazılış {evvel_unikal} → {sat['Ödəniş'].value_counts().to_dict()}")

# Addım 15: Boş çatdırılma → 'Mağazada' (boşlar dəqiq fiziki filial sətirləridir, xəta deyil)
print(f"  Addım 15: boş çatdırılma {(sat['Çatdırılma'] == '').sum()}")
sat["Çatdırılma"] = sat["Çatdırılma"].replace("", "Mağazada")
print(f"  Addım 15 (çatdırılma): {sat['Çatdırılma'].value_counts().to_dict()}")

# Addım 16: Müştəri sütununu '|' ilə 3 sütuna böl: 'Əhmədov Həsən | K | 61' → Ad, Cins, Yaş. 'Qonaq'-da Cins və Yaş boş qalır
musteri = sat["Müştəri (Ad | Cins | Yaş)"].str.split("|", expand=True)
assert musteri.shape[1] == 3
sat["Müştəri adı"] = musteri[0]
sat["Cins"] = musteri[1]
sat["Yaş"] = musteri[2]
sat = sat.drop(columns=["Müştəri (Ad | Cins | Yaş)"])
print(f"  Addım 16 (müştəri bölündü): '|' olmayan (Qonaq) {musteri[1].isna().sum()}")

# Addım 17: Hər 3 sütunda baş/son boşluqları sil: '  Zeynalova Fidan ' → 'Zeynalova Fidan'
evvel_unikal = sat["Müştəri adı"].nunique()
for sutun in ["Müştəri adı", "Cins", "Yaş"]:
    sat[sutun] = sat[sutun].str.strip()
print(f"  Addım 17 (boşluqlar): unikal ad {evvel_unikal} → {sat['Müştəri adı'].nunique()}")

# Addım 18: Addakı gizli nöqtə simvolunu (U+0307) sil: 'i̇smayılov' → 'ismayılov'
gizli = sat["Müştəri adı"].str.contains("̇", regex=False)
sat["Müştəri adı"] = sat["Müştəri adı"].str.replace("̇", "", regex=False)
print(f"  Addım 18 (gizli nöqtə): {gizli.sum()} sətir")

# Addım 19: Adı Azərbaycan qaydası ilə "hər söz böyük hərflə" yaz: 'QASIMOV SƏBUHİ' → 'Qasımov Səbuhi'
assert not sat["Müştəri adı"].str.contains(r"[-'’]|  ", regex=True).any(), "Adda tire, apostrof və ya cüt boşluq var"
evvel_unikal = sat["Müştəri adı"].nunique()
sat["Müştəri adı"] = sat["Müştəri adı"].map(adi_duzelt)
print(f"  Addım 19 (ad formatı): unikal ad {evvel_unikal} → {sat['Müştəri adı'].nunique()} (Qonaq daxil)")

# Addım 20: Cins: 'K' → 'Kişi', 'Q' → 'Qadın', boş (Qonaq) → 'Naməlum'
sat["Cins"] = sat["Cins"].map({"K": "Kişi", "Q": "Qadın"}).fillna("Naməlum")
print(f"  Addım 20 (cins): {sat['Cins'].value_counts().to_dict()}")

# Addım 21: Yaşı tam ədədə çevir; boş yaş boş qalır (doldurulmur)
sat["Yaş"] = pd.to_numeric(sat["Yaş"].replace("", None), errors="raise").astype("Int64")
print(f"  Addım 21 (yaş): {sat['Yaş'].min()} … {sat['Yaş'].max()}, boş {sat['Yaş'].isna().sum()} (Qonaq daxil)")

# Addım 22: Yaş qrupu: 17-24, 25-34, 35-44, 45-54, 55+; yaş boşdursa 'Naməlum'
yas = sat["Yaş"]
sat["Yaş qrupu"] = "55+"
sat.loc[yas < 55, "Yaş qrupu"] = "45-54"
sat.loc[yas < 45, "Yaş qrupu"] = "35-44"
sat.loc[yas < 35, "Yaş qrupu"] = "25-34"
sat.loc[yas < 25, "Yaş qrupu"] = "17-24"
sat.loc[yas.isna(), "Yaş qrupu"] = "Naməlum"
print(f"  Addım 22 (yaş qrupu): {sat['Yaş qrupu'].value_counts().sort_index().to_dict()}")

# Power Query-də Addım 1–22 "Satislar_hazirliq" sorğusundadır, Addım 23–29 isə "Satislar" sorğusunda
# Addım 23: Məhsullar cədvəlindən 'Siyahı qiyməti' və 'Kateqoriya yolu'-nu gətir (köməkçi sütunlar)
evvel = len(sat)
sat = sat.merge(meh[["Kod", "Siyahı qiyməti", "Kateqoriya yolu"]], left_on="Məhsul kodu", right_on="Kod", how="left").drop(columns="Kod")
assert len(sat) == evvel and sat["Siyahı qiyməti"].notna().all(), "Məhsul tapılmayan sətir var"
yoxla("Addım 23 (məhsul məlumatı gətirildi)", evvel, sat)

# Addım 24: Vahid qiyməti 0 olan sətirdə siyahı qiymətini yaz
sifir = sat["Vahid qiymət"] == 0
sat.loc[sifir, "Vahid qiymət"] = sat.loc[sifir, "Siyahı qiyməti"]
print(f"  Addım 24 (0 qiymət əvəzləndi): {sifir.sum()} sətir; indi 0 qiymət {(sat['Vahid qiymət'] == 0).sum()}")

# Addım 25: Kampaniya açarı: satış tarixi kampaniya günlərinə düşürsə VƏ məhsulun kateqoriya yolu
#           kampaniyanın 'Əhatə'-si ilə başlayırsa (və ya Əhatə = 'Hamısı'), həmin kampaniyanın açarı. Yoxsa boş
sat["Kampaniya açarı"] = None
uygun_say = pd.Series(0, index=sat.index)
for _, k in kam.iterrows():
    gunde = (sat["Tarix"] >= k["Başlama"]) & (sat["Tarix"] <= k["Bitmə"])
    ehatede = (k["Əhatə"] == "Hamısı") | sat["Kateqoriya yolu"].str.startswith(k["Əhatə"])
    sat.loc[gunde & ehatede, "Kampaniya açarı"] = k["Kampaniya açarı"]
    uygun_say += gunde & ehatede
assert uygun_say.max() <= 1, "Bir sətir 2 kampaniyaya düşür"
print(f"  Addım 25 (kampaniya açarı): kampaniyada {sat['Kampaniya açarı'].notna().sum()}, kənarda {sat['Kampaniya açarı'].isna().sum()} (təkrarlar hələ silinməyib)")

# Addım 26: Köməkçi sütunları sil (Siyahı qiyməti, Kateqoriya yolu — onlar Məhsullar cədvəlində var)
sat = sat.drop(columns=["Siyahı qiyməti", "Kateqoriya yolu"])
print(f"  Addım 26 (köməkçi sütunlar silindi): sütun sayı {len(sat.columns)}")

# Addım 27: Xalis satış = Miqdar × Vahid qiymət × (1 − Endirim)
sat["Xalis satış"] = sat["Miqdar"] * sat["Vahid qiymət"] * (1 - sat["Endirim"])
print(f"  Addım 27 (xalis satış): cəmi {sat['Xalis satış'].sum():,.2f} AZN (təkrarlar hələ silinməyib)")

# Addım 28: Sətir açarı = Sifariş No + '-' + Sətir: 'TM-0000008-1' (qaytarmanı satış sətrinə bağlamaq üçün)
sat["Sətir açarı"] = sat["Sifariş No"] + "-" + sat["Sətir"].astype(str)
print("  Addım 28 (sətir açarı əlavə olundu)")

# Addım 29: Təkrarları sil (Sifariş No + Sətir üzrə). Əvvəlcə yoxla: eyni açarlı sətirlər tam eynidirmi?
evvel = len(sat)
assert sat.duplicated().sum() == sat["Sətir açarı"].duplicated().sum(), "Eyni açarlı, amma fərqli sətir var"
sat_tekrarli = sat  # aşağıda "təkrarlar birləşməni pozur" yoxlaması üçün saxlayırıq
sat = sat.drop_duplicates(subset=["Sifariş No", "Sətir"]).reset_index(drop=True)
yoxla("Addım 29 (təkrarlar silindi)", evvel, sat)
assert len(sat) == 139014
assert sat["Sətir açarı"].is_unique
siyahi_qiymeti = sat["Məhsul kodu"].map(meh.set_index("Kod")["Siyahı qiyməti"])
sifir_tekrarsiz = (sifir & ~sat_tekrarli.duplicated(subset=["Sifariş No", "Sətir"])).sum()
print(f"  Təkrarsız: mənfi miqdar idi {(sat['Miqdar mənfi idi'] == 'Bəli').sum()}, qiyməti 0 idi {sifir_tekrarsiz}, "
      f"vahid qiyməti siyahı qiymətindən fərqli {(sat['Vahid qiymət'] != siyahi_qiymeti).sum()} (0 olmalıdır)")


# ==================================================================================================
# 5. QAYTARMALAR (ikinci fakt cədvəli)
# ==================================================================================================
print("\n" + "=" * 80)
print("QAYTARMALAR")
print("=" * 80)

# Addım 1: JSON-u aç, 'qaytarmalar' siyahısını götür və iç-içə sahələri (sifaris, mehsul) aç
with open(XAM + "Qaytarmalar.json", encoding="utf-8") as f:
    js = json.load(f)
qay = pd.json_normalize(js["qaytarmalar"])
print(f"  Addım 1 (oxundu və açıldı): {len(qay)} sətir, sütunlar {list(qay.columns)}")

# Addım 2: Sütun adlarını Azərbaycanca et
qay = qay.rename(columns={
    "qaytarma_id": "Qaytarma ID", "sifaris.no": "Sifariş No", "sifaris.setir": "Sətir", "tarix": "Tarix",
    "mehsul.kod": "Məhsul kodu", "mehsul.say": "Say", "sebeb": "Səbəb", "geri_odenis_azn": "Geri ödəniş",
})
qay = qay[["Qaytarma ID", "Sifariş No", "Sətir", "Tarix", "Məhsul kodu", "Say", "Səbəb", "Geri ödəniş"]]
print(f"  Addım 2 (adlar): {list(qay.columns)}")

# Addım 3: Tarixdən yalnız gün hissəsini götür: '2024-01-07T10:00:00' → 2024-01-07
qay["Tarix"] = pd.to_datetime(qay["Tarix"].str[:10], format="%Y-%m-%d")
print(f"  Addım 3 (tarix): {qay['Tarix'].min().date()} … {qay['Tarix'].max().date()}, 2026-cı il {(qay['Tarix'].dt.year == 2026).sum()}")

# Addım 4: Sətir açarı = Sifariş No + '-' + Sətir (satışdakı ilə eyni)
qay["Sətir açarı"] = qay["Sifariş No"] + "-" + qay["Sətir"].astype(str)
print("  Addım 4 (sətir açarı əlavə olundu)")
assert len(qay) == 6528
assert qay["Qaytarma ID"].is_unique and qay["Sətir açarı"].is_unique


# ==================================================================================================
# 6. YEKUN YOXLAMA (cavab açarı — Power BI-da alınan rəqəmlər bunlarla eyni olmalıdır)
# ==================================================================================================
print("\n" + "=" * 80)
print("YEKUN YOXLAMA")
print("=" * 80)

print(f"Satislar: {len(sat)} sətir, Sətir açarı unikal: {sat['Sətir açarı'].is_unique}")
print(f"Qaytarmalar: {len(qay)} sətir, Qaytarma ID unikal: {qay['Qaytarma ID'].is_unique}")
print(f"Mehsullar: {len(meh)} sətir, Kod unikal: {meh['Kod'].is_unique}")
print(f"Filiallar: {len(fil)} sətir, Filial kodu unikal: {fil['Filial kodu'].is_unique}")
print(f"Kampaniyalar: {len(kam)} sətir, Kampaniya açarı unikal: {kam['Kampaniya açarı'].is_unique}")

# Faktda ölçü cədvəlinə bağlanmayan sətirlər və onların məbləği
yox_meh = ~sat["Məhsul kodu"].isin(meh["Kod"])
yox_fil = ~sat["Filial kodu"].isin(fil["Filial kodu"])
yox_kam = sat["Kampaniya açarı"].notna() & ~sat["Kampaniya açarı"].isin(kam["Kampaniya açarı"])
yox_qay_sat = ~qay["Sətir açarı"].isin(sat["Sətir açarı"])
yox_qay_meh = ~qay["Məhsul kodu"].isin(meh["Kod"])
print(f"Satış → Məhsul bağlanmayan: {yox_meh.sum()} sətir, {sat.loc[yox_meh, 'Xalis satış'].sum():,.2f} AZN")
print(f"Satış → Filial bağlanmayan: {yox_fil.sum()} sətir, {sat.loc[yox_fil, 'Xalis satış'].sum():,.2f} AZN")
print(f"Satış → Kampaniya bağlanmayan (açarı dolu olanlardan): {yox_kam.sum()} sətir, {sat.loc[yox_kam, 'Xalis satış'].sum():,.2f} AZN")
print(f"Qaytarma → Satış sətri bağlanmayan: {yox_qay_sat.sum()} sətir, {qay.loc[yox_qay_sat, 'Geri ödəniş'].sum():,.2f} AZN")
print(f"Qaytarma → Məhsul bağlanmayan: {yox_qay_meh.sum()} sətir, {qay.loc[yox_qay_meh, 'Geri ödəniş'].sum():,.2f} AZN")
assert yox_meh.sum() == yox_fil.sum() == yox_kam.sum() == yox_qay_sat.sum() == yox_qay_meh.sum() == 0

# Qaytarmanı satış sətrinə birləşdir: sətir sayı ikiləşməməlidir (təkrarlar silinməsəydi 6 528 → 6 598 olardı)
birlesme = qay.merge(sat, on="Sətir açarı", how="inner", suffixes=("", " (satış)"))
birlesme_tekrarli = qay.merge(sat_tekrarli, on="Sətir açarı", how="inner")
print(f"Qaytarma × satış birləşməsi: təkrarlar silinmədən {len(birlesme_tekrarli)}, silinəndən sonra {len(birlesme)}")
assert len(birlesme) == 6528
assert (birlesme["Məhsul kodu"] == birlesme["Məhsul kodu (satış)"]).all(), "Qaytarma və satışda məhsul kodu fərqlidir"

# Təmizləmənin sübutu: geri ödəniş = qaytarılan say × vahid qiymət × (1 − endirim)
gozlenen = birlesme["Say"] * birlesme["Vahid qiymət"] * (1 - birlesme["Endirim"])
tutur = (birlesme["Geri ödəniş"] - gozlenen).abs() <= 0.01
print(f"Geri ödəniş = Say × Vahid qiymət × (1 − Endirim) (±0,01 AZN): {tutur.sum()} / {len(birlesme)}")
assert tutur.all()
print(f"Qaytarılan sətirdə Say = satış Miqdarı: {(birlesme['Say'] == birlesme['Miqdar']).sum()} / {len(birlesme)}")

# Kampaniya yoxlaması: kampaniyaya düşən hər sətirdə endirim = kampaniya endirimi
kam_endirim = sat["Kampaniya açarı"].map(kam.set_index("Kampaniya açarı")["Endirim"])
icinde = sat["Kampaniya açarı"].notna()
print(f"Kampaniyadakı sətirdə endirim = kampaniya endirimi: {(sat.loc[icinde, 'Endirim'] == kam_endirim[icinde]).sum()} / {icinde.sum()}")
assert (sat.loc[icinde, "Endirim"] == kam_endirim[icinde]).all()

# Cavab açarı rəqəmləri
sat = sat.merge(meh[["Kod", "Maya dəyəri", "Kateqoriya"]], left_on="Məhsul kodu", right_on="Kod", how="left").drop(columns="Kod")
sat = sat.merge(fil[["Filial kodu", "Filial adı", "Kanal"]], on="Filial kodu", how="left")
brut = (sat["Miqdar"] * sat["Vahid qiymət"]).sum()
xalis = sat["Xalis satış"].sum()
maya = (sat["Miqdar"] * sat["Maya dəyəri"]).sum()
sifaris_sayi = sat["Sifariş No"].nunique()
print("\nCavab açarı:")
print(f"  Satış sətri: {len(sat)}, sifariş: {sifaris_sayi}, satılan ədəd (Miqdar cəmi): {sat['Miqdar'].sum()}")
print(f"  Brüt satış (Miqdar × Vahid qiymət): {brut:,.2f} AZN")
print(f"  Endirim məbləği: {brut - xalis:,.2f} AZN")
print(f"  XALİS SATIŞ: {xalis:,.2f} AZN")
print(f"  Maya dəyəri cəmi (Miqdar × Maya dəyəri): {maya:,.2f} AZN")
print(f"  Mənfəət (xalis − maya, qaytarmalar çıxılmadan): {xalis - maya:,.2f} AZN, marja {(xalis - maya) / xalis * 100:.2f}%")
print(f"  Orta səbət (xalis / sifariş): {xalis / sifaris_sayi:,.2f} AZN")
onlayn = sat["Kanal"] == "Onlayn"
print(f"  Onlayn payı (xalis): {sat.loc[onlayn, 'Xalis satış'].sum() / xalis * 100:.2f}%")
print(f"  Qaytarma: {len(qay)} sətir, say cəmi {qay['Say'].sum()}, geri ödəniş {qay['Geri ödəniş'].sum():,.2f} AZN")
print(f"  Qaytarma faizi (sətir): {len(qay) / len(sat) * 100:.2f}%, (məbləğ): {qay['Geri ödəniş'].sum() / xalis * 100:.2f}%")
print(f"  2026-cı il qaytarmaları: {(qay['Tarix'].dt.year == 2026).sum()} sətir, "
      f"{qay.loc[qay['Tarix'].dt.year == 2026, 'Geri ödəniş'].sum():,.2f} AZN")
print(f"  Kampaniyada: {icinde.sum()} sətir, xalis {sat.loc[icinde, 'Xalis satış'].sum():,.2f} AZN")
print(f"  Mənfi miqdar idi (bayraq): {(sat['Miqdar mənfi idi'] == 'Bəli').sum()} sətir")

il = sat["Tarix"].dt.year
print("\n  İl üzrə:")
print(sat.groupby(il).agg(setir=("Sətir açarı", "count"), sifaris=("Sifariş No", "nunique"), xalis=("Xalis satış", "sum")).round(2).to_string())
print("\n  Kanal × il (xalis, AZN):")
print(sat.pivot_table(index="Kanal", columns=il, values="Xalis satış", aggfunc="sum").round(2).to_string())
print("\n  Filial üzrə:")
print(sat.groupby(["Filial kodu", "Filial adı"]).agg(setir=("Sətir açarı", "count"), xalis=("Xalis satış", "sum")).round(2).to_string())
print("\n  Kateqoriya üzrə:")
print(sat.groupby("Kateqoriya").agg(setir=("Sətir açarı", "count"), xalis=("Xalis satış", "sum")).round(2).to_string())
print("\n  Ödəniş / Çatdırılma / Cins / Yaş qrupu / Onlayn alt-kanal (sətir):")
for sutun in ["Ödəniş", "Çatdırılma", "Cins", "Yaş qrupu", "Onlayn alt-kanal"]:
    print(f"    {sutun}: {sat[sutun].value_counts(dropna=False).to_dict()}")
print(f"\n  Qaytarma səbəbləri: {qay['Səbəb'].value_counts().to_dict()}")
print(f"  Unikal müştəri adı (Qonaq daxil): {sat['Müştəri adı'].nunique()}")
sat = sat.drop(columns=["Maya dəyəri", "Kateqoriya", "Filial adı", "Kanal"])

# ==================================================================================================
# 7. TƏMİZ CƏDVƏLLƏRİ YAZ (UTF-8). Xam qovluğa yox, temiz_data/ qovluğuna
# ==================================================================================================
os.makedirs(CIXIS, exist_ok=True)
sat.to_csv(CIXIS + "Satislar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
qay.to_csv(CIXIS + "Qaytarmalar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
meh.to_csv(CIXIS + "Mehsullar.csv", index=False, encoding="utf-8")
fil.to_csv(CIXIS + "Filiallar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
kam.to_csv(CIXIS + "Kampaniyalar.csv", index=False, encoding="utf-8", date_format="%Y-%m-%d")
print(f"\nYazıldı: {sorted(os.listdir(CIXIS))}")
print("TƏMİZLƏMƏ BİTDİ.")
