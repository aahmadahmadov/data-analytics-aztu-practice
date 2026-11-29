# Tapşırıq yoxlama siyahısı — 4_Elektronika

Mənbə: `4. Elektornika şəbəkəsi/Elektornika şəbəkəsi/Semestr_layihesi_Elektronika_Power_BI.docx`
Ssenari: Azərbaycanda 35 mağazası və onlayn satış kanalı olan elektronika şirkəti. Rəhbərlik satışı mağaza, region, kateqoriya və brend üzrə göstərən interaktiv Power BI hesabatı istəyir.
Data müxtəlif sistemlərdən "olduğu kimi" eksport olunub. Faylda **heç nə əl ilə dəyişdirilməməlidir**: bütün təmizləmə Power Query-də aparılır.

İşarələr: ☑ = Linux-da faktiki hazırdır (Python ilə yoxlanıb, M/DAX kodu mətn kimi yazılıb). ☐ = Power BI-da (Windows-da) edilməlidir — təlimat: [`POWERBI_QURMA.md`](POWERBI_QURMA.md) (aşağıda "§" = həmin faylın bölməsi).
Qeyd: M və DAX kodu Power BI-da hələ işə salınmayıb. Ona görə hər bəndin "Power BI" hissəsi ☐ qalır.

## Fayllar (tapşırıqda yazılan → qovluqda olan)

| Fayl | Linux-da (Python + `.m`) | Power BI-da |
|---|---|---|
| Satış datası → `2024 Satışlar.xlsx` + `2025 Satışlar.xlsx` (iki fayl) | ☑ `Satislar_hazirliq.m` + `Satislar.m`; 521 177 + 607 459 = **1 128 636** sətir | ☐ §3, sətir sayı §5 |
| `Magaza_map_kirli.xlsx` → `Magaza_map.xlsx` | ☑ `Magazalar.m` + `Magaza_xeritesi.m`; 39 → **35** mağaza | ☐ §3 |
| `Mehsullar_kirli.xlsx` → `Mehsullar.xlsx` | ☑ `Mehsullar.m`; 17 240 Excel sətri → **16 303** məhsul | ☐ §3 |
| (tapşırıqda yoxdur) → `Odeme tipi map.xlsx` | ☑ `Odeme_tipi_xeritesi.m`; 3 sətir, köməkçi | ☐ §3 (Enable load söndür) |

## Mərhələ 1: Power Query ilə təmizləmə (30 bal)

| Bənd | Linux-da | Power BI-da |
|---|---|---|
| **Mağazalar:** başlıq, boş, lazımsız sətirlər | ☑ `Boş sətirləri sil` (bu faylda boş sətir yoxdur, addım ehtiyat üçündür) | ☐ §3 |
| Mağaza kodları `BE-101` formatında | ☑ `Kodları standartlaşdır`: 7 yazılış forması → 35 kod (`be-143`, `BE - 203`, `305` → `BE-143`, `BE-203`, `BE-305`) | ☐ §4.4 (distinct 35) |
| Mağaza adlarını standartlaşdır | ☑ 35 sətirlik xəritə (`Magaza_xeritesi.m`): `ÇIRAĞAN MAĞAZASI` → `Çırağan Mağazası` | ☐ §3 |
| Təkrar mağazaları sil + hansı adın saxlandığını izah et | ☑ 4 təkrar (`BE-122`, `BE-124`, `BE-127`, `BE-305`). Azərbaycan hərfli ad saxlanıb (`02_temizleme.md`, Q5) | ☐ §5 (35 sətir) |
| Şəhər və Format sütunları | ☑ Format: Standart 28, Ekspress 6, Onlayn 1. Şəhər: 14 dəyər (`Naməlum` = Çırağan, `Onlayn`) | ☐ §4.4 |
| **Məhsullar:** başlıq, boş, yekun sətirləri | ☑ `Başlığa qədər sətirləri at`, `Boş və yekun sətirləri sil` (63 boş + `Cəmi:` + kodsuz `naməlum`) | ☐ §3 |
| Kateqoriya yolunu 3 səviyyəyə böl | ☑ `Kateqoriya yolunu böl` — yalnız ilk iki `/`-də (`Porcelain/Ceramics` bütöv qalır) | ☐ §4.4 (`RDW1570` və `Porcelain/Ceramics` yoxlaması) |
| Kateqoriya və brendləri standartlaşdır; brendsizləri bir qrupa yığ | ☑ Səviyyələr 9 / 25 / 78; brend 936 yazılış → 340 brend + `Brendsiz` (8 yazılış → 1) | ☐ §4.4 |
| Məhsul kodu satışla uyğun formada (tip və hərf ölçüsü) | ☑ Kod **mətn**; Trim → `'` → `Kod:` silinir; hərf ölçüsü dəyişmir (Q16) | ☐ §4.3 (tip `ABC`) |
| Təkrar məhsul kodlarını sil | ☑ 17 172 → 16 303 (869 təkrar) | ☐ §5 |
| **Satış:** sütun tipləri | ☑ `Tipləri təyin et`, `Tarixi çevir` (`dd.MM.yyyy`) | ☐ §4.3 |
| Mağaza və məhsul kodları ölçü cədvəlləri ilə eyni formada | ☑ Eyni qaydalar (Addım 5–8) | ☐ §3 |
| Uyğunlaşmayan kodları say və təqdimatda göstər | ☑ Mağaza **0**, məhsul **2 sətir (69 AZN)** — kodu boşdur. Xam halda 56% / 26% | ☐ §10 (ölçü 27–28), §11.6, Slayd 3 |
| **Ümumi:** addım adları nə etdiyini göstərsin | ☑ Bütün addımlar Azərbaycanca: `Kodları standartlaşdır`, `Təkrarları sil` və s. | ☐ §4.2 (Applied Steps) |
| Köməkçi cədvəllərdə Enable load söndürülsün | ☑ `.m` fayllarının başında yazılıb: `Magaza_xeritesi`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq` | ☐ §3.2 |

## Mərhələ 2: Data model (15 bal)

| Bənd | Linux-da | Power BI-da |
|---|---|---|
| Ulduz sxemi: Satış ortada; Mağazalar, Məhsullar, Tarix ətrafında (1:\*) | ☑ `03_model_ve_dax.md` §1; açarlar unikaldır (skript yoxlayıb) | ☐ §7 (düz 3 əlaqə) |
| Tarix cədvəli (il, rüb, ay adı və nömrəsi, həftənin günü, həftəsonu) + Mark as Date Table | ☑ DAX kodu, 731 gün (2024-01-01 — 2025-12-31) | ☐ §6.1, §6.3 |
| Əlaqələr Single, many-to-many yoxdur | ☑ Planda 3 əlaqə, hamısı 1:\*, Single | ☐ §7 |
| İyerarxiya Kateqoriya 1 → 2 → 3 → Brend | ☑ Plan | ☐ §8 |
| Ay adları təqvim sırası ilə (Sort by Column) | ☑ `Ay nömrəsi`, `Həftənin günü nömrəsi` sütunları var | ☐ §6.2 |
| Lazımsız sütunlar gizli, ölçülər `_Ölçülər`-də | ☑ Siyahı `03_model_ve_dax.md` §8 | ☐ §9, §10.1 |

## Mərhələ 3: DAX ölçüləri (20 bal)

Cəmi **31 ölçü** (28 — `03_model_ve_dax.md`, 3 — `04_dashboard_plani.md`). Hesablanmış sütun yoxdur.

| Bənd | Linux-da (cavab açarı, filtrsiz kart) | Power BI-da |
|---|---|---|
| Ümumi satış | ☑ 371 141 404,62 AZN | ☐ §10 |
| Satılan miqdar | ☑ 1 079 516 | ☐ |
| Əməliyyat sayı | ☑ 1 128 636 | ☐ |
| Orta çek | ☑ 574,49 AZN (unikal çekə); tapşırığın hərfi düsturu 328,84 AZN ayrıca ölçüdür | ☐ |
| Keçən ilin satışı (`SAMEPERIODLASTYEAR`) | ☑ 2025 üçün 168 881 853,00 AZN | ☐ |
| YoY artım % | ☑ İl = 2025 → 19,8% | ☐ |
| MTD / YTD (`TOTALMTD` / `TOTALYTD`) | ☑ 2 ayrı ölçü | ☐ |
| Pay % (`ALLSELECTED`) | ☑ Nərimanov 20,2%; + `Şirkətdə pay %` (`ALL`) | ☐ |
| Əlavə ölçü 1, 2 ... | ☑ 22 əlavə: Top 10 brend payı % (80,1%), Mağaza reytinqi (`RANKX`), MoM %, Aktiv mağaza sayı, Mağaza başına orta satış, Mağaza-gün başına satış, Bağlanmayan sətir/məbləğ və s. | ☐ |
| Hər ölçünün formatı | ☑ Format mətni hər ölçünün yanında yazılıb | ☐ §10.4 |
| Bölmədə `DIVIDE` | ☑ Hər bölmədə | ☐ |
| Ən azı bir ölçüdə `VAR / RETURN` | ☑ 6 ölçüdə (Orta çek, YoY, MoM, Top 10 brend, Qaytarma faizi, Bağlanmayan sətir) | ☐ |

## Mərhələ 4: Dashboard (15 bal)

| Bənd | Linux-da | Power BI-da |
|---|---|---|
| Ən azı 3 səhifə, hər biri bir suala cavab | ☑ Plan: 4 əsas səhifə (`04_dashboard_plani.md`) | ☐ §11 |
| Səhifə 1 "Ümumi baxış": KPI, aylıq trend, kateqoriya bölgüsü | ☑ Plan + yoxlama rəqəmləri | ☐ §11.3 |
| Səhifə 2 "Mağazalar": reytinq, şəhər xəritəsi, format müqayisəsi | ☑ Plan (xəritə üçün ehtiyat yol da var) | ☐ §11.4 |
| Səhifə 3 "Məhsullar": drill-down, Top 10 məhsul və brend, kateqoriya × ay matrisi | ☑ Plan | ☐ §11.5 |
| Tarix, şəhər, kateqoriya slicer-ləri sinxron | ☑ Plan | ☐ §11.2, §11.9 |
| Drill-through səhifəsi | ☑ Plan: `Mağaza detalı` | ☐ §11.7 |
| Tooltip səhifəsi | ☑ Plan: `Mağaza tooltip` | ☐ §11.8 |
| Vahid palitra, başlıqlar, vahidlər | ☑ Rəng kodları planda | ☐ §11.1 |
| Naviqasiya düymələri | ☑ Plan | ☐ §11.10 |

## Mərhələ 5: Analitik suallar və təqdimat (20 bal)

| Bənd | Linux-da (rəqəmlə, `05_neticeler.md`) | Power BI-da / təqdimatda |
|---|---|---|
| 1. Top 5 mağaza və payları | ☑ 62,8% (Nərimanov 20,2%, Azadlıq 17,8% ...) | ☐ Səhifə 2, Slayd 7 |
| 2. Bakı vs regionlar; Ekspress vs Standart | ☑ Bakı 68,4%, regionlar 22,0%; Ekspress gündə 926 AZN vs Bakı standart 40 205 AZN | ☐ Səhifə 2, Slayd 7 |
| 3. Gəlirdə və miqdarda 1-ci kateqoriya | ☑ Hər ikisində `PHONES AND GADGETS` (35,6% / 22,0%) | ☐ Səhifə 3, Slayd 8 |
| 4. Mövsümilik, güclü/zəif aylar | ☑ 2025: Noyabr ən güclü, Aprel ən zəif (gündə); 2024 Aprel/İyul = natamam data | ☐ Səhifə 1 və 4, Slayd 5–6 |
| 5. Top 10 brendin payı | ☑ 80,1% | ☐ Səhifə 3, Slayd 8 |
| 6. Bağlanmayan sətirlər və məbləğ | ☑ 2 sətir, 69 AZN | ☐ Səhifə 4, Slayd 3 |
| Təqdimat 7–10 dəq, canlı | ☑ Plan: 10 slayd, ~9:30 (`TEQDIMAT_PLANI.md`) | ☐ Slaydlar + canlı demo |
| 3 ən çətin təmizləmə problemi | ☑ Mağaza kodu 7 cür; məhsul kodunun tipi və "zibili"; kateqoriya yolu və brendlər | ☐ Slayd 2 |
| Ən azı 2 tövsiyə | ☑ 3 tövsiyə | ☐ Slayd 10 |
| Bonus: tələb olunmayan nəticə | ☑ İlin ən güclü günləri: 26–28 Noyabr və 7–8 Mart (adi gündən 2,1–2,3 dəfə) | ☐ Slayd 9 |

## Təhvil

| Bənd | Linux-da | Power BI-da / istifadəçi |
|---|---|---|
| `Soyad_Ad_Layihe.pbix` | ☑ Yığma təlimatı: `POWERBI_QURMA.md` | ☐ §15 |
| Təqdimat slaydları: PDF, ≤ 10 slayd | ☑ Slayd-slayd plan və mətn: `TEQDIMAT_PLANI.md` | ☐ PowerPoint-də qur → PDF |
| Qısa izah hesabatı (1–2 səhifə) | ☑ `QISA_IZAH.md` | ☐ Word-ə köçür, ad və qrup əlavə et → PDF |
| Yol dəyişəndə `.pbix` xətasız yenilənməlidir → yol parametr kimi | ☑ `DataQovluq` parametri, bütün fayl açan sorğular ondan istifadə edir | ☐ §12 (yol dəyişmə testi) |
| Əsasən standart vizuallar | ☑ Planda yalnız standart vizuallar | ☐ |
| Fərdi iş | — | ☐ Addımları özün başa düş və öz sözlərinlə izah et (`IZAH.md`) |

## Qiymətləndirmə (100 + 5 bonus)

| Mərhələ | Bal | Tam bal üçün |
|---|---|---|
| 1. Power Query təmizləmə | 30 | Bütün kodlar uyğunlaşır, təkrar yoxdur, addımlar adlandırılıb |
| 2. Data model | 15 | Düzgün ulduz sxemi, Tarix cədvəli, iyerarxiya |
| 3. DAX ölçüləri | 20 | 10+ düzgün işləyən və formatlanmış ölçü |
| 4. Dashboard | 15 | 3+ səhifə, drill-through, tooltip, sinxron slicer-lər |
| 5. Analitik suallar və təqdimat | 20 | 6 suala rəqəmlə cavab, 2 əsaslandırılmış tövsiyə |
| Bonus | +5 | Tələb olunmayan maraqlı nəticə |

## Uyğunsuzluqlar (tapşırıq ↔ qovluq) və verilən qərarlar

- **Fayl adları fərqlidir:** tapşırıqda `Magaza_map_kirli.xlsx`, `Mehsullar_kirli.xlsx`; qovluqda `Magaza_map.xlsx`, `Mehsullar.xlsx`. M kodu qovluqdakı adları işlədir.
- **5 data faylı var, tapşırıq 3 deyir:** satış iki faylda (Append ilə birləşdirilir), üstəlik `Odeme tipi map.xlsx` (köməkçi kimi işlənir, Enable load söndürülür).
- **Bir "məbləğ" sütunu yoxdur:** `Gross_sales` + 6 endirim. **Qərar:** Ümumi satış = xalis = `Gross_sales` − bütün endirimlər (371,1 mln AZN). Brutto (403,6 mln) ayrıca ölçüdür.
- **Qaytarmalar** (33 563 sətir) satışla eyni cədvəldədir. **Qərar:** silinmir, mənfi rəqəmlə qalır + `Qaytarma?` bayrağı.
- **Orta çek:** tapşırıq "Ümumi satış / Əməliyyat sayı" deyir (328,84 AZN). Bir çekdə orta 1,6 sətir var, ona görə əsas `Orta çek` = unikal satış çekinə bölmə (574,49 AZN). Hər ikisi ölçü kimi var.
- **"35 mağaza"** 2025-ə uyğundur. 2024-də 31 mağaza satış yazıb (`BE-141`–`BE-144` 2025-də açılıb).
- **2024 datası natamamdır** (29.03–26.04.2024 hər gün yalnız 2–4 mağaza). Tapşırıq bunu demir. Nəticə: +19,8% YoY şişirdilmişdir. Səbəb datadan bilinmir (yoxlanmayıb).
- **Mənfəət/marja** ölçü kimi var, amma təqdimatda işlədilmir: 85 235 satış sətrində maya dəyəri 0-dır.

Ətraflı: `01_kesfiyyat.md`, `02_temizleme.md`.
