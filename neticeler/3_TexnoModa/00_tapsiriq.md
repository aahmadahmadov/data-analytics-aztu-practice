# Tapşırıq yoxlama siyahısı — 3_TexnoModa

Mənbə: `3_TexnoModa_Onlayn_Magaza/OXU_MENI.txt`
Ssenari: TexnoModa 5 fiziki filialı və onlayn mağazası olan pərakəndə şirkətdir. Elektronika, geyim və aksesuar satır. Dövr: 2024–2025.
Data təlim üçün uydurulub və "olduğu kimi" verilib. Yəni təmizləmək bizim işimizdir.

İşarələr: ☑ = Linux-da faktiki hazırdır (Python ilə yoxlanıb, M/DAX kodu mətn kimi yazılıb). ☐ = Power BI-da (Windows-da) edilməlidir — təlimat: `POWERBI_QURMA.md`.
Qeyd: M və DAX kodu Power BI-da hələ işə salınmayıb. Ona görə hər bəndin "Power BI" hissəsi ☐ qalır.

## Rəhbərliyin sualları (dashboard və təqdimat bunlara cavab verməlidir)

| Sual | Linux-da (rəqəmlə cavab, `05_neticeler.md`) | Power BI dashboard-da |
|---|---|---|
| Hansı kateqoriya daha gəlirlidir? | ☑ Elektronika mənfəətə görə (6 177 739,10 AZN), Geyim marjaya görə (57,19%) | ☐ Səhifə 2 |
| Hansı filial daha gəlirlidir? | ☑ Onlayn mağaza (3 951 472,59 AZN, 35,3%); fiziki: Gənclik Mall; ən zəif: Lənkəran | ☐ Səhifə 3 |
| Kampaniyalar nə qədər təsirli olub? | ☑ Satış +53,06%, mənfəət +5,50%; Black Friday 2025 mənfəəti −84,12% | ☐ Səhifə 4 |
| Onlayn satış necə böyüyür? | ☑ +58,15% (2025); payı 23,73% → 44,96% | ☐ Səhifə 1 və 3 |
| Hansı məhsullar çox qaytarılır və niyə? | ☑ Geyim 7,04% (ölçü, rəng); Novex AirBeat 3 — 284 qaytarma | ☐ Səhifə 5 |

## Fayllar (hamısı yüklənməlidir)

| Fayl | Linux-da (Python + `.m`) | Power BI-da |
|---|---|---|
| `Satislar_2024_2025.csv` (~140 000 sətir) | ☑ `Satislar_hazirliq.m` + `Satislar.m`; 140 404 → 139 014 sətir | ☐ Sorğuları yapışdır, 139 014 yoxla |
| `Qaytarmalar.json` (iç-içə JSON) | ☑ `Qaytarmalar.m` (2 dəfə Expand); 6 528 sətir | ☐ |
| `Mehsullar.xlsx` (**2 vərəq**) | ☑ `Mehsullar.m` (Append); 64 + 82 = 146 sətir | ☐ |
| `Filiallar.xlsx` | ☑ `Filiallar.m`; 6 sətir | ☐ |
| `Kampaniyalar.xlsx` | ☑ `Kampaniyalar.m`; 11 sətir | ☐ |

## Tapşırığın bəndləri

| Bənd | Linux-da | Power BI-da |
|---|---|---|
| **1. Power Query:** CSV faylını yüklə | ☑ `Satislar_hazirliq.m` (vergül, UTF-8) | ☐ QURMA §3 |
| 1. JSON faylını yüklə (iç-içə sahələri aç) | ☑ `Qaytarmalar.m` | ☐ QURMA §3 |
| 1. Excel fayllarını yüklə (Mehsullar-ın hər iki vərəqi) | ☑ `Mehsullar.m`, `Filiallar.m`, `Kampaniyalar.m` | ☐ QURMA §3 |
| 1. Bütün mənbələri təmizlə | ☑ 10 sorğu, Python ilə eyni addımlar (`02_temizleme.md`); geri ödəniş yoxlaması 6 528 / 6 528 | ☐ Error = 0% yoxla (QURMA §4) |
| **2. Model:** ulduz sxemi | ☑ 2 fakt + 4 kataloq, 6 əlaqə, bağlanmayan sətir 0 (`03_model_ve_dax.md`) | ☐ 6 əlaqə (QURMA §6, §7.4) |
| 2. Tarix cədvəli | ☑ DAX kodu, 2024-01-01 → 2026-01-31 (762 gün, 136 kampaniya günü) | ☐ New table + Mark as date table (QURMA §7) |
| 2. Kateqoriya iyerarxiyası | ☑ Kateqoriya (3) → Alt-kateqoriya (10) → Məhsul (kod) (146) | ☐ QURMA §7.5 |
| **3. DAX:** Xalis satış (endirimdən sonra) | ☑ 40 788 701,53 AZN | ☐ |
| 3. Mənfəət | ☑ 11 186 237,52 AZN | ☐ |
| 3. Mənfəət marjası | ☑ 27,42% | ☐ |
| 3. Qaytarma faizi | ☑ 4,70% (sətirlə), 3,62% (məbləğlə) | ☐ |
| 3. Orta səbət dəyəri | ☑ 446,01 AZN | ☐ |
| 3. Onlayn payı | ☑ 35,41% | ☐ |
| 3. YoY artım | ☑ 2025: +16,18% | ☐ |
| 3. Top-N məhsullar | ☑ `Məhsul reytinqi` + `Top 10 məhsulun satışı` (16 093 639,79 AZN) | ☐ |
| 3. "və s." — əlavə ölçülər | ☑ Cəmi 28 ölçü: kampaniya effekti (satış və mənfəət), qaytarmadan sonra mənfəət və s. | ☐ QURMA §9 (28 ölçü) |
| **4. Hesabat:** ən azı 3 səhifə | ☑ Plan: 5 əsas + drill-through + tooltip (`04_dashboard_plani.md`), 12 Python qrafiki | ☐ QURMA §10 |
| 4. Drill-down: kateqoriya → alt-kateqoriya → məhsul | ☑ Plan: Səhifə 2 və 5 | ☐ QURMA §10.4, §10.7 |
| **5. Təqdimat:** ən azı 5 nəticə | ☑ 7 nəticə + 2 bonus + 3 tövsiyə (`05_neticeler.md`), plan (`TEQDIMAT_PLANI.md`) | ☐ Slaydlar + Power BI ekran şəkilləri |
| 5. Kampaniyaların effektivliyi barədə rəy | ☑ Ayrıca bölmə (`05_neticeler.md`, "Kampaniyaların effektivliyi barədə rəy") | ☐ Slayd 8 |

## Tapşırıqla real fayllar arasında uyğunsuzluqlar

- **Fayl adları tapşırıqdakı ilə eynidir.** Uyğunsuzluq yoxdur. Qovluqda 5 data faylı var.
- **"~140 000 sətir" düzdür**, amma təkrarlar da içindədir. Xam sətir 140 404-dür. Tam təkrarlar atılandan sonra 139 014 sətir qalır (1 390 artıq sətir).
- **"5 fiziki filial + onlayn"** düzdür. `Filiallar.xlsx`-də 6 sətir var: `F01`–`F05` fiziki, `F00` = "Onlayn mağaza". Amma `Sumqayıt Park` (`F05`) **2025-04-01-də açılıb**. 2024-də onun satışı yoxdur, ona görə 2025 YoY-i boşdur.
- **Kateqoriya iyerarxiyası bərabər deyil.** 114 məhsulda 3 səviyyə var (`Elektronika > Telefonlar > Smartfon`), 32 məhsulda 2 səviyyə (`Aksesuar > Saat`). **Qərar:** iyerarxiya Kateqoriya → Alt-kateqoriya → Məhsul (kod). 3-cü səviyyə (`Növ`) ayrıca sütun kimi qalır (`02_temizleme.md`, Q3).
- **Kampaniyalar iki ildə eyni deyil.** 11 sətir, 6 ad. `Yay endirimi` yalnız 2025-də olub.
- **94 qaytarma 2026-cı ilə düşür** (2026-01-13-ə qədər). **Qərar:** Tarix cədvəli 2026-01-31-ə qədər uzadılıb ki, onlar itməsin (`03_model_ve_dax.md`, M2).
- **Müştəri ID-si yoxdur.** Müştəri yalnız `"Ad | Cins | Yaş"` mətni kimi verilib. Ona görə müştəri ölçü cədvəli qurulmayıb. Tapşırıq bunu tələb etmir.
- **Mənfəət üçün maya dəyəri** `Mehsullar.xlsx`-dədir. 42 məhsulda `AZN` sözü ilə mətn kimi yazılıb, təmizləmədə rəqəmə çevrilib.
- **Qaytarmada filial yoxdur.** Ona görə qaytarma ölçüləri filial və kanal üzrə göstərilmir (`03_model_ve_dax.md`, bölmə 1, "Diqqət").
- **Tapşırıqda `.pbix` adı, slayd sayı və vaxt limiti verilməyib.** Tövsiyə: `Soyad_Ad_TexnoModa.pbix`, 10 slayd, ~9–10 dəqiqə.

Ətraflı: `01_kesfiyyat.md`.
