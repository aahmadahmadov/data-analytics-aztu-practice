# Tapşırıq yoxlama siyahısı — 1_FoodGo

Mənbə: `1_FoodGo_Yemek_Catdirilmasi/OXU_MENI.txt`
Ssenari: FoodGo MMC Bakıda yemək çatdırır. Rəhbərlik 2025-ci ilin nəticələrini görmək istəyir.
Data "olduğu kimi" verilib, yəni təmizləmək bizim işimizdir.

İşarələr: ☐ = hələ edilməyib, ☑ = edilib.

## Rəhbərliyin sualları (dashboard bunlara cavab verməlidir)

☐ Harada sifariş çoxdur? (rayon, restoran)
☐ Nə vaxt sifariş çoxdur? (ay, həftənin günü, saat)
☐ Çatdırılma niyə gecikir? (saat, rayon, hava, kuryer, nəqliyyat)
☐ Hansı restoranlar yaxşı/pis işləyir? (gəlir, reytinq, ləğv)
☐ Hansı kuryerlər yaxşı/pis işləyir? (müddət, reytinq)

## Fayllar (hamısı yüklənməlidir)

☐ `Sifarisler_aylar_uzre/` — 12 Excel faylı, hər ay üçün bir fayl (~125 000 sətir)
☐ `Restoranlar.xlsx` — restoranlar haqqında məlumat
☐ `Kuryerler.csv` — kuryerlər (nöqtəli vergüllə ayrılıb)
☐ `Hava_2025.xlsx` — Bakıda gündəlik hava (gün × ay cədvəli)

## Tapşırığın bəndləri

### 1. Power Query
☐ Bütün faylları yüklə
☐ 12 aylıq faylı bir cədvəldə birləşdir
☐ Datanı təmizlə
☐ Hər addımın adını dəyiş (ad nə edildiyini göstərsin)

### 2. Model
☐ Ulduz sxemi (star schema) qur
☐ Ayrıca Tarix cədvəli yarat

### 3. DAX — ən azı 8 ölçü (measure)
☐ Gəlir
☐ Sifariş sayı
☐ Orta çek
☐ Orta çatdırılma müddəti
☐ Ləğv faizi
☐ Orta reytinq
☐ MoM artım (aydan aya artım)
☐ Daha ən azı 1 ölçü ("və s."), cəmi 8 və ya çox olsun

### 4. Hesabat
☐ Ən azı 3 səhifəlik interaktiv dashboard

### 5. Təqdimat
☐ Datada tapılan ən azı 5 maraqlı nəticəni izah et

## Tapşırıqla real fayllar arasında uyğunsuzluqlar

- **Fayl adları tapşırıqdakı ilə eynidir.** Uyğunsuzluq yoxdur. Qovluqda 12 fayl var: `FoodGo_01_Yanvar_2025.xlsx` … `FoodGo_12_Dekabr_2025.xlsx`.
- **"~125 000 sətir" düzdür**, amma bu say təkrarları da içinə alır. Xam data sətri 124 976-dır, unikal sifariş isə 123 500-dür. 1 476 sətir tam təkrardır.
- **Sütun adları hər faylda eyni deyil.** Tapşırıqda bu barədə heç nə yazılmayıb. İyul faylında `Məbləğ` əvəzinə `Mebleg`, `Çatdırılma müddəti` əvəzinə `Catdirilma muddeti` yazılıb. Ətraflı: `01_kesfiyyat.md`.
- Ssenari "çatdırılma niyə gecikir" sualını verir, amma datada "gecikmə" sütunu və ya "vəd edilən vaxt" yoxdur. "Gecikmə" anlayışını özümüz təyin etməliyik (məs. müddət > 45 dəq). Hədd 3-cü və ya 4-cü mərhələdə seçilməlidir.
- Datada müştəri cədvəli yoxdur. `Müştəri ID` yalnız sifarişlər cədvəlində var, ona görə müştəri ölçü cədvəli qurulmayacaq.
