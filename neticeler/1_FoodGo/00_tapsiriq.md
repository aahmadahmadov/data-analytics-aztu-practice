# Tapşırıq yoxlama siyahısı — 1_FoodGo

Mənbə: `1_FoodGo_Yemek_Catdirilmasi/OXU_MENI.txt`
Ssenari: FoodGo MMC Bakıda yemək çatdırır. Rəhbərlik 2025-ci ilin nəticələrini görmək istəyir.
Data "olduğu kimi" verilib, yəni təmizləmək bizim işimizdir.

İşarələr: ☑ = Linux-da faktiki hazırdır (Python ilə yoxlanıb, M/DAX kodu mətn kimi yazılıb). ☐ = Power BI-da (Windows-da) edilməlidir — təlimat: `POWERBI_QURMA.md`.
Qeyd: M və DAX kodu Power BI-da hələ işə salınmayıb. Ona görə hər bəndin "Power BI" hissəsi ☐ qalır.

## Rəhbərliyin sualları (dashboard bunlara cavab verməlidir)

| Sual | Linux-da (rəqəmlə cavab, `05_neticeler.md`) | Power BI dashboard-da |
|---|---|---|
| Harada sifariş çoxdur? (rayon, restoran) | ☑ Nəsimi 18 587; Ulduz Suşi Bar 122 006,59 AZN | ☐ Səhifə 2 |
| Nə vaxt sifariş çoxdur? (ay, həftənin günü, saat) | ☑ 20:00; Cümə–Bazar; Dekabr | ☐ Səhifə 1 |
| Çatdırılma niyə gecikir? (saat, rayon, hava, kuryer, nəqliyyat) | ☑ Hava (71,1%), rayon, nəqliyyat, axşam piki | ☐ Səhifə 3 |
| Hansı restoranlar yaxşı/pis işləyir? (gəlir, reytinq, ləğv) | ☑ Suşi barlar yaxşı, kofe evləri zəif (gəlirə görə) | ☐ Səhifə 2 |
| Hansı kuryerlər yaxşı/pis işləyir? (müddət, reytinq) | ☑ K-019 ən sürətli, piyadalar yavaş, K-017 reytinqi | ☐ Səhifə 4–5 |

## Fayllar (hamısı yüklənməlidir)

| Fayl | Linux-da (Python + `.m`) | Power BI-da |
|---|---|---|
| `Sifarisler_aylar_uzre/` — 12 Excel faylı | ☑ `Sifarisler.m`, Python: 123 500 sətir | ☐ Sorğunu yapışdır, 123 500 yoxla |
| `Restoranlar.xlsx` | ☑ `Restoranlar.m`, 61 sətir | ☐ |
| `Kuryerler.csv` (`;` ayırıcı, UTF-8) | ☑ `Kuryerler.m`, 80 sətir | ☐ |
| `Hava_2025.xlsx` (gün × ay) | ☑ `Hava.m` (unpivot), 365 sətir | ☐ |

## Tapşırığın bəndləri

| Bənd | Linux-da | Power BI-da |
|---|---|---|
| **1. Power Query:** bütün faylları yüklə | ☑ 10 sorğu (`power_query/*.m`) | ☐ QURMA §2–3 |
| 1. 12 aylıq faylı bir cədvəldə birləşdir | ☑ `Sifarisler.m` (İyul adları birləşdirmədən əvvəl düzəlir) | ☐ QURMA §3, §5 |
| 1. Datanı təmizlə | ☑ `02_temizleme.md`, Python ilə eyni addımlar | ☐ Error = 0% yoxla (QURMA §4) |
| 1. Hər addımın adını dəyiş | ☑ Bütün addım adları Azərbaycanca | ☐ Applied Steps-də görünür |
| **2. Model:** ulduz sxemi | ☑ Plan + açar yoxlaması (bağlanmayan 0) | ☐ 4 əlaqə (QURMA §6, §7.4) |
| 2. Ayrıca Tarix cədvəli | ☑ DAX kodu (`03_model_ve_dax.md`) | ☐ New table + Mark as date table (QURMA §7) |
| **3. DAX:** Gəlir | ☑ | ☐ |
| 3. Sifariş sayı | ☑ | ☐ |
| 3. Orta çek | ☑ | ☐ |
| 3. Orta çatdırılma müddəti | ☑ | ☐ |
| 3. Ləğv faizi | ☑ | ☐ |
| 3. Orta reytinq | ☑ | ☐ |
| 3. MoM artım | ☑ | ☐ |
| 3. Cəmi ≥ 8 ölçü | ☑ 13 ölçü (7 məcburi + 6 əlavə), hər birinin cavab açarı var | ☐ QURMA §9 |
| **4. Hesabat:** ≥ 3 səhifəlik interaktiv dashboard | ☑ Plan: 4 əsas + drill-through + tooltip (`04_dashboard_plani.md`) | ☐ QURMA §10 |
| **5. Təqdimat:** ≥ 5 maraqlı nəticə | ☑ 8 nəticə + 2 bonus (`05_neticeler.md`), plan (`TEQDIMAT_PLANI.md`) | ☐ Slaydlar + Power BI ekran şəkilləri |

## Tapşırıqla real fayllar arasında uyğunsuzluqlar

- **Fayl adları tapşırıqdakı ilə eynidir.** Uyğunsuzluq yoxdur. Qovluqda 12 fayl var: `FoodGo_01_Yanvar_2025.xlsx` … `FoodGo_12_Dekabr_2025.xlsx`.
- **"~125 000 sətir" düzdür**, amma bu say təkrarları da içinə alır. Xam data sətri 124 976-dır, unikal sifariş isə 123 500-dür. 1 476 sətir tam təkrardır.
- **Sütun adları hər faylda eyni deyil.** Tapşırıqda bu barədə heç nə yazılmayıb. İyul faylında `Məbləğ` əvəzinə `Mebleg`, `Çatdırılma müddəti` əvəzinə `Catdirilma muddeti` yazılıb. Ətraflı: `01_kesfiyyat.md`.
- Ssenari "çatdırılma niyə gecikir" sualını verir, amma datada "gecikmə" sütunu və ya "vəd edilən vaxt" yoxdur. "Gecikmə" anlayışını özümüz təyin etməliyik (məs. müddət > 45 dəq). Hədd 3-cü mərhələdə seçildi: **45 dəq** (bax: `03_model_ve_dax.md`, `Gecikmə faizi`).
- Datada müştəri cədvəli yoxdur. `Müştəri ID` yalnız sifarişlər cədvəlində var, ona görə müştəri ölçü cədvəli qurulmayacaq.
