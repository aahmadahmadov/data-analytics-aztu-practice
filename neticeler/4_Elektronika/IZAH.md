# Layihənin ümumi izahı — 4_Elektronika

> Bu fayl təqdimatdan əvvəl oxunmalıdır. Burada bütün layihə bir yerdə, sadə dillə izah olunur. Hər mərhələnin təfərrüatı öz faylındadır (keçidlər aşağıda).

## Qısaca (3 cümlə)
Şirkət Azərbaycanda **35 mağazası və onlayn satış kanalı** olan elektronika şəbəkəsidir. Rəhbərlik satışı mağaza, şəhər, kateqoriya və brend üzrə görmək istəyir, amma data "olduğu kimi" eksport olunub: eyni mağaza kodu 7 cür yazılıb, məhsul kodlarının bir hissəsi rəqəm, bir hissəsi mətndir, ona görə xam halda satışın 56%-i heç bir mağazaya bağlanmırdı. Biz 1,1 milyon satış sətrini təmizlədik, ulduz sxemi və 31 DAX ölçüsü qurduq, 6 suala rəqəmlə cavab verdik və ən vacib tapıntını gördük: **2025-in +19,8% artımı şişirdilmişdir, çünki 2024-ün datası natamamdır** (bir ay ərzində 22 mağazadan cəmi 2–4-ü satış yazıb).

## Nə üçün lazımdır?
Fikirləş ki, sənə üç şöbədən dəftər veriblər. Kassa mağazanı `BE-101` yazır, mağaza siyahısını tutan isə `BE101`, `be-117`, `BE - 203`, hətta sadəcə `305`. İnsan bunların eyni olduğunu görür, kompüter görmür. Bu layihə dəftərləri **bir dilə salır**, sonra onlardan rəhbərin 10 saniyədə başa düşəcəyi **cihaz paneli** (dashboard) qurur.

İkinci dərs: rəqəm düz hesablansa da, **data özü natamam** ola bilər. Biz 2024-ün "zəif aylarını" yoxladıq və gördük ki, satış düşməyib, sadəcə mağazaların satışı faylda yoxdur.

---

## Böyük şəkil

```
 Xam data (5 Excel faylı)
   │   2024 Satışlar.xlsx, 2025 Satışlar.xlsx (~100 MB birlikdə),
   │   Magaza_map.xlsx, Mehsullar.xlsx, Odeme tipi map.xlsx
   ▼
 1. Kəşfiyyat ─────── nə var, harada çirk var? (heç nə dəyişmir)
   ▼
 2. Təmizləmə ─────── Power Query (M kodu) + eyni addımlar Python-da
   │                  1 128 636 satış sətri, 35 mağaza, 16 303 məhsul
   ▼
 3. Model ─────────── ulduz sxemi: Satislar ortada,
   │                  Magazalar, Mehsullar, Tarix ətrafında
   ▼
 4. Ölçülər (DAX) ─── 31 düstur: Ümumi satış, Orta çek, YoY, Pay %, Top 10 brend ...
   ▼
 5. Dashboard ─────── 4 əsas səhifə + drill-through + tooltip
   ▼
 6. Nəticələr ─────── 6 suala cavab, 8 nəticə + bonus, 3 tövsiyə
```

**Niyə Python da var?** Bu layihə Linux kompüterində hazırlanıb, Power BI isə yalnız Windows-da işləyir. Ona görə hər addımı **iki dəfə** yazdıq: Power Query (M) kodu Power BI üçün, Python isə **cavab açarı** üçün. Cavab açarı = Python-da hesablanmış düzgün rəqəmlər. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli harasa səhv var.

---

## Mərhələ 1 — Kəşfiyyat (datanı tanımaq)
Fayl: [`01_kesfiyyat.md`](01_kesfiyyat.md), skript: `scripts/01_kesfiyyat.py`

**Nə etdik:** 5 faylın hamısını oxuduq, heç birini dəyişmədik. Hər sütunda neçə cür yazılış olduğunu saydıq və satışın neçə sətrinin kataloqlarda tapıldığını yoxladıq.

**Niyə:** təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısı lazımdır. Yoxsa bir səhv gözdən qaçar.

**Necə işləyir (nümunə):** hər dəyəri "şablona" çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Belə olanda `BE-101` → `AA-999`, `be-117` → `aa-999`, `BE - 203` → `AA - 999`. Bir sütunda neçə şablon varsa, o qədər yazılış növü var. Mağaza kodunda **7** forma tapdıq.

**Nə tapdıq:**
- Satış faylları nisbətən təmizdir: 521 177 + 607 459 = **1 128 636** sətir, tarixlər 2024-01-01 — 2025-12-31, heç bir gün buraxılmayıb.
- "Çirk" kataloqlardadır: mağaza kodu 7 formada, 4 mağaza iki dəfə yazılıb; məhsul kataloqunda 869 təkrar kod, brend 936 cür yazılıb (real 340).
- Xam halda satışın **56%**-i heç bir mağazaya, **26%**-i heç bir məhsula bağlanmırdı.
- Bir "məbləğ" sütunu yoxdur: `Gross_sales` (endirimsiz) + 6 endirim sütunu. Qaytarmalar (33 563 sətir) satışla eyni cədvəldədir, mənfi rəqəmlə.

## Mərhələ 2 — Təmizləmə (Power Query)
Fayl: [`02_temizleme.md`](02_temizleme.md), kod: `power_query/*.m`, skript: `scripts/02_temizleme.py`

**Nə etdik:** hər sütunu bir yazılışa və bir tipə saldıq, təkrarları sildik. 7 sorğu yazdıq: 1 parametr (`DataQovluq` — qovluq yolu), 3 köməkçi (`Magaza_xeritesi`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq`) və 3 əsas cədvəl (`Magazalar`, `Mehsullar`, `Satislar`).

**Niyə:** təmizləməsək, satışın yarısı "mağazasız" qalardı, Power BI isə təkrar kodlara görə əlaqəni ümumiyyətlə qura bilməzdi.

**Necə işləyir (nümunələr):**
- **Mağaza kodu:** koddan yalnız rəqəmləri götür, `BE-` + 3 rəqəm et. `be-143` → `BE-143`, `BE - 203` → `BE-203`, `BE_308` → `BE-308`, `305` → `BE-305`. 38 yazılış → **35** mağaza.
- **Mağaza adı:** 35 sətirlik xəritə (Kod → Ad, Şəhər, Format). İki dəfə yazılmış 4 mağazadan **Azərbaycan hərfli** adı saxladıq: `Xaçmaz ş. Mağazası`, `Xacmaz s. Magazasi` yox.
- **Məhsul kodu:** əvvəlcə **mətn** et (yoxsa `0230120002`-nin öndəki `0`-ı itər), sonra 3 addım: Trim → öndəki `'` sil → öndəki `Kod:` sil. `'DL-C17` → `DL-C17`, `Kod: TZXLFD-A01` → `TZXLFD-A01`.
- **Kateqoriya:** `Home Category / Tableware / Porcelain/Ceramics` — yalnız **ilk iki** `/`-də böl, yoxsa `Ceramics` ayrıca sütuna düşər. Sonra BÖYÜK hərf və `&` → `AND`: 9 / 25 / 78 kateqoriya.
- **Brend:** `Acer`, `acer`, `ACER` → `ACER`. Brendsiz 8 yazılış (`NoBrand`, `-`, `N/A`, boş ...) → `Brendsiz`.
- **Satış:** iki il alt-alta birləşdirilir (Append), tarix `28.04.2024` formatı ilə oxunur, `Xalis satış` = `Brutto satış` − `Endirim`.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (**Formula.Firewall**) bir sorğuda həm faylı açmağa, həm də fayl açan başqa sorğuya istinad etməyə icazə vermir. Ona görə `Satislar_hazirliq` Excel-ləri açıb təmizləyir, `Satislar` isə yalnız onu ödəmə xəritəsi ilə birləşdirir.

**Nəticə:** Satislar 1 128 636, Magazalar 35, Mehsullar 16 303 sətir. Bağlanmayan: mağaza **0**, məhsul **2 sətir (69 AZN)** — onların məhsul kodu ümumiyyətlə boşdur.

## Mərhələ 3 — Model və DAX
Fayl: [`03_model_ve_dax.md`](03_model_ve_dax.md), skript: `scripts/03_model.py`

**Nə etdik:** 3 təmiz cədvəli və DAX ilə yaradılan `Tarix` cədvəlini **ulduz sxemi** ilə bağladıq, Kateqoriya iyerarxiyası qurduq, 28 ölçü yazdıq (daha 3-ü 4-cü mərhələdə əlavə olundu, cəmi **31**).

**Niyə:** model olmasa, "Bakıdakı mağazalarda telefon satışı" kimi sualı qurmaq olmaz: şəhər bir cədvəldə, kateqoriya ikincidə, məbləğ üçüncüdədir.

**Necə işləyir:**
```
              Tarix (731 gün)
                    │
                    │ Date → Satış tarixi
                    ▼
 Magazalar ──────► Satislar ◄────── Mehsullar
   (35)   Mağaza  (1 128 636)  Məhsul  (16 303)
           kodu                 kodu
```
Cəmi **3 əlaqə**, hamısı **1:\*** (kataloqda kod bir dəfə, faktda çox dəfə) və **Single** (filtr kataloqdan fakta axır).

**Ümumi satış nədir?**
```dax
Ümumi satış = SUM ( Satislar[Xalis satış] )
```
Bu sətir nə edir: Power Query-də hazırlanmış `Xalis satış` sütununu (endirimdən sonra, qaytarmalar mənfi) toplayır. Nəticə: **371 141 404,62 AZN**.

**Orta çek niyə iki cürdür?**
```dax
Orta çek =
VAR SatisMeblegi = [Satış (qaytarmasız)]
VAR Cekler = [Çek sayı]
RETURN
    DIVIDE ( SatisMeblegi, Cekler )
```
Bu kod nə edir: qaytarmasız satışı unikal satış çeklərinin sayına (672 495) bölür. `VAR` aralıq nəticəyə ad verir, `DIVIDE` sıfıra bölmədə xəta yox, boş qaytarır. Nəticə: **574,49 AZN**. Tapşırığın hərfi düsturu (satış ÷ sətir sayı) **328,84 AZN** verir, amma bir çekdə orta 1,6 sətir (məhsul) var. Ona görə hər ikisini ölçü kimi saxladıq.

**YoY artım %** — `SAMEPERIODLASTYEAR` ilə keçən ilin eyni dövrünü tapır. İl = 2025 seçiləndə **+19,8%**. İl seçilmədikdə kart boş qalır (iki il birlikdə "keçən il" mənasızdır).

## Mərhələ 4 — Dashboard planı
Fayl: [`04_dashboard_plani.md`](04_dashboard_plani.md)

**Nə etdik:** hər sual üçün bir səhifə planladıq və 3 yeni ölçü əlavə etdik (`Mağaza-gün sayı`, `Mağaza-gün başına satış`, `Şirkətdə pay %`).

| Səhifə | Sual | Əsas vizual |
|---|---|---|
| 1. Ümumi baxış | Şirkət necə işləyir? | 5 KPI kartı, iki ilin aylıq satış xətti, kateqoriya bar-ı |
| 2. Mağazalar | Hansı mağaza və şəhər yaxşı/pis işləyir? | Mağaza reytinqi, şəhər xəritəsi, format müqayisəsi |
| 3. Məhsullar | Nə satılır? | Kateqoriya 1 → 2 → 3 → Brend drill-down, Top 10 brend və məhsul, kateqoriya × ay matrisi |
| 4. Data keyfiyyəti | Dataya nə qədər etibar etmək olar? | Bağlanmayan sətir kartları, "gündə neçə mağaza satış yazıb" xətti |
| 5. Mağaza detalı | Bu mağaza necədir? | Drill-through (sağ klik) |
| 6. Mağaza tooltip | Qısaca bu mağaza? | Gizli pop-up səhifə |

**"Mağaza-gün" nədir?** Bir mağazanın ən azı bir satış yazdığı bir gün. Ekspress mağazalar cəmi ~1 il işləyib, yeni mağazalar 1–3 ay. Ümumi cəmlə müqayisə etsək, az işləyən həmişə uduzur. "Mağaza-gün başına satış" = bir mağaza bir iş günündə orta nə qədər satır. Bu, ədalətli müqayisədir.

**Power BI bu kompüterdə yoxdur.** Dashboard-u Windows-da [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatı ilə qurmaq lazımdır.

## Mərhələ 5 — Nəticələr
Fayl: [`05_neticeler.md`](05_neticeler.md), skript: `scripts/04_analiz.py`, qrafiklər: `qrafikler/` (13 şəkil)

### 6 suala cavab
| # | Sual | Cavab |
|---|---|---|
| 1 | Top 5 mağaza və payları | Nərimanov 20,2%, Azadlıq 17,8%, İnşaatçılar 11,3%, Onlayn 8,1%, Əhmədli 5,4% → birlikdə **62,8%** |
| 2 | Bakı vs regionlar; Ekspress vs Standart | Bakı **68,4%**, 16 regional mağaza 22,0%, Onlayn 8,1%. Ekspress bir iş günündə **926 AZN**, Bakı standart **40 205 AZN** (43 dəfə) |
| 3 | Gəlirdə və miqdarda 1-ci kateqoriya | Hər ikisində **PHONES AND GADGETS** (35,6% gəlir, 22,0% miqdar). 2-ci yerlər fərqlidir: gəlirdə HOME APPLIANCES, miqdarda SMALL HOME APPLIANCES |
| 4 | Mövsümilik | Var. 2025-də gündə ən güclü **Noyabr** (761 442 AZN), ən zəif **Aprel** (461 262 AZN), 1,65 dəfə fərq. 2024 Aprel/İyul "zəif ay" deyil — natamam datadır |
| 5 | Top 10 brendin payı | **80,1%** (SAMSUNG tək 33,0%) |
| 6 | Bağlanmayan sətir | **2 sətir, 69 AZN** (mağaza 0, məhsul 2; kodu boşdur) |

### Ən vacib nəticələr
| # | Nəticə | Rəqəm |
|---|---|---|
| 1 | 2024 datası natamamdır, +19,8% şişirdilib | 29.03–26.04.2024 hər gün 2–4 mağaza (normal 22). 2024-də 1 713 / 8 490 mağaza-gün boş. Hər iki ildə tam olan 4 ayda fərq **−0,8%** |
| 2 | Mağazalar "susanda" onlayn sıçrayır | Boşluq günlərində gündə 94 782 AZN, normal günlərdə 21 688 AZN |
| 3 | Satış az mağazada cəmlənib | 4 mağaza = satışın yarısı; Nərimanov + Azadlıq 38,0% |
| 4 | Ekspress formatı uğursuzdur | Gündə 926 AZN, 1,9 çek; 2024 iyulda açılıb, 2025 iyunda satış dayanıb |
| 5 | Satışın 59%-i kreditlədir | Kredit çeki 805,33 AZN, nağd 406,53 AZN |
| 6 | Endirim satışdan sürətli artır | Endirim faizi 7,1% → 8,8%; endirim +50,5%, brutto +22,0% |
| 7 | SAMSUNG-dan asılılıq | 33,0%; ən çox satan 10 məhsulun 9-u SAMSUNG |
| 8 | Ən güclü günlər həftə ortasıdır | C.a. və Cümə 27 533 AZN, həftəsonu 20 122 AZN (+36,8%) |
| Bonus | İlin ən güclü günləri: 26–28 Noyabr və 7–8 Mart | Adi gündən 2,1–2,3 dəfə çox; ən güclü gün 27.11.2024 — 2,02 mln AZN |

**Tövsiyələr:** (1) 2024 datasını yenidən eksport etmək, o vaxta qədər +19,8%-ə etibar etməmək. (2) Ekspress formatını bərpa etməmək, yeni mağazaları standart formatda açmaq (yeni 4 standart mağaza ilk ayda orta səviyyənin ~84%-nə çatıb). (3) 26–28 Noyabr və 7–8 Mart üçün stok, kassir və kredit tərəfdaşı hazırlığı.

**Diqqət:** "birlikdə dəyişir" (korrelyasiya) hələ "səbəbdir" demək deyil. Ona görə nəticələrdə "ehtimal ki" deyirik. Məsələn, 2024 boşluqlarının səbəbi (eksport xətası, yoxsa mağazalar bağlı olub) **yoxlanmayıb**.

---

## Rəqəmlərlə nəticə (cavab açarı)

| Göstərici | Dəyər |
|---|---|
| Satış sətri (əməliyyat sayı) | 1 128 636 (2024: 521 177; 2025: 607 459) |
| Ümumi satış (xalis) | 371 141 404,62 AZN (2024: 168 881 853,00; 2025: 202 259 551,62) |
| Brutto satış / endirim | 403 609 132,00 / 32 467 727,38 AZN |
| Satılan miqdar | 1 079 516 ədəd |
| Çek sayı / orta çek | 672 495 / 574,49 AZN (sətir üzrə 328,84 AZN) |
| YoY artım (2025) | +19,8% (tam data olan 4 ayda −0,8%) |
| Top 5 mağaza / Top 10 brend | 62,8% / 80,1% |
| Bağlanmayan sətir | Mağaza 0; məhsul 2 sətir, 69 AZN |
| Qaytarma məbləği / faizi | −15 198 198,90 AZN / 3,9% |
| Ölçü sayı | 31 (hesablanmış sütun yoxdur) |

---

## Lüğət

**Data və təmizləmə**
- **Xam data** — şirkətin verdiyi, heç dəyişdirilməmiş fayllar.
- **Kəşfiyyat (EDA)** — datanı dəyişmədən tanımaq: nə var, harada səhv var.
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yazır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adları Azərbaycancadır.
- **Sorğu (query)** — bir cədvəli yükləyən və təmizləyən addımlar zənciri. Hər `.m` faylı bir sorğudur.
- **Parametr** — bir dəfə yazılıb hər yerdə işlənən dəyər. Burada: `DataQovluq` (xam data qovluğunun yolu).
- **Xəritə cədvəli (mapping)** — "kod → düzgün ad" siyahısı (`BE-122` → `Xaçmaz ş. Mağazası`, `Xaçmaz`, `Standart`).
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Köməkçi sorğular yüklənmir.
- **Append** — iki cədvəli alt-alta qoymaq (2024 + 2025).
- **Merge** — iki cədvəli ortaq sütunla yan-yana birləşdirmək (Excel-dəki VLOOKUP kimi).
- **Trim** — mətnin əvvəlindəki və sonundakı boşluqları silmək.
- **Formula.Firewall** — Power BI-ın təhlükəsizlik yoxlaması: fayl açan sorğu fayl açan başqa sorğu ilə qarışanda xəta verir.
- **Null** — "dəyər yoxdur". Boş mətn (`""`) ilə eyni deyil.
- **Bayraq sütunu (flag)** — sətri işarələyən `Bəli`/`Xeyr` sütunu (`Qaytarma?`).
- **Brutto / xalis satış** — endirimdən əvvəl / sonra.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI rəqəmləri bunlarla yoxlanır.

**Model**
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl: `Satislar` (hər satış və ya qaytarma sətri).
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq: `Magazalar`, `Mehsullar`, `Tarix`. ("Ölçü cədvəli" ilə DAX "ölçüsü" fərqli şeylərdir.)
- **Ulduz sxemi (star schema)** — fakt ortada, kataloqlar ətrafında: ortada çek kitabçası, ətrafında mağaza, məhsul, təqvim kataloqları.
- **Açar (key)** — iki cədvəli birləşdirən ortaq sütun (`Mağaza kodu`).
- **Əlaqə (relationship)** — iki cədvəli açar ilə bağlayan xətt.
- **1:\* (bir-çox)** — kataloqda kod bir dəfə, faktda çox dəfə.
- **Single (filtr istiqaməti)** — filtr yalnız kataloqdan fakta axır.
- **(Blank)** — kataloqda tapılmayan fakt sətirlərini Power BI-ın yığdığı "boş" qrup (bizdə 2 sətir, 69 AZN).
- **Tarix cədvəli** — hər gün bir sətir olan təqvim (731 gün).
- **Mark as Date Table** — Power BI-a "rəsmi təqvim budur" demək. `SAMEPERIODLASTYEAR` bundan sonra etibarlı işləyir.
- **Sort by Column** — bir sütunu başqa sütuna görə sıralamaq (`Ay` → `Ay nömrəsi`), yoxsa aylar əlifba ilə düzülür (Aprel, Avqust, Dekabr ...).
- **İyerarxiya** — Kateqoriya 1 → 2 → 3 → Brend kimi pilləli sütunlar.

**DAX və ölçülər**
- **DAX** — Power BI-ın düstur dili.
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur ("kalkulyator").
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik.
- **CALCULATE** — ölçünü əlavə filtrlə hesablayır.
- **DIVIDE** — bölmə; sıfıra bölmədə xəta yox, boş qaytarır.
- **VAR / RETURN** — aralıq nəticəyə ad vermək və sonda nəticəni qaytarmaq.
- **ALL / ALLSELECTED** — filtrləri götürmək: `ALL` hamısını, `ALLSELECTED` yalnız vizualın öz filtrini (slicer seçimi qalır).
- **RANKX / TOPN** — sıra nömrəsi vermək / ən böyük N elementi seçmək.
- **YoY (year over year)** — bu ilin keçən ilin eyni dövrünə nisbətən dəyişməsi, %.
- **MoM (month over month)** — bu ayın keçən aya nisbətən dəyişməsi, %.
- **MTD / YTD** — ayın / ilin əvvəlindən seçilmiş günə qədər yığılan cəm.
- **Orta çek** — bir alışın (çekin) orta məbləği.
- **Pay %** — seçilmiş mağaza və ya kateqoriyanın görünən cəmdəki payı.
- **Mağaza-gün** — bir mağazanın satış yazdığı bir gün.
- **KPI** — əsas göstərici, kartda böyük şriftlə göstərilir.

**Dashboard**
- **Dashboard** — əsas rəqəmləri göstərən interaktiv hesabat.
- **Vizual** — qrafik, cədvəl və ya kart.
- **Card** — tək bir rəqəmi böyük göstərən vizual.
- **Slicer** — kliklə filtr seçilən vizual (filtr düyməsi).
- **Sinxron slicer (Sync slicers)** — bir səhifədə seçiləndə digər səhifələrdə də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Kateqoriya 1 → 2 → 3 → Brend).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək (mağaza → Mağaza detalı).
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Matrix** — Excel-in pivot cədvəlinə bənzəyən vizual (sətir × sütun).
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Şərti formatlama** — dəyərə görə xananın rəngini dəyişmək.

**Analiz**
- **Insight (nəticə)** — rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb demək deyil.
- **Natamam data** — bəzi günlərin/mağazaların satışı faylda yoxdur. Rəqəm aşağı görünür, amma real satış aşağı olmaya bilər.
- **Örtük** — açıq mağazaların neçə faiz günündə satış var (100% = hər mağaza hər gün).
- **Mövsümilik** — satışın il ərzində təkrarlanan qalxıb-enməsi.
- **Konsentrasiya** — satışın az sayda mağaza və ya brenddə cəmlənməsi.

---

## Müəllim soruşa bilər

**1. Niyə Python da istifadə etdin, tapşırıq Power BI-dır?**
Layihə Linux-da hazırlanıb, Power BI isə Windows-da işləyir. Python-u yoxlama üçün işlətdim: eyni təmizləmə addımlarını orada da etdim və düzgün rəqəmləri (cavab açarını) aldım. Power BI-da eyni rəqəm çıxırsa, deməli M və DAX kodu düz işləyir.

**2. Ən çətin 3 təmizləmə problemi nə idi?**
(1) Mağaza kodu 7 cür yazılmışdı (`BE305`, `be-143`, `305`) — koddan yalnız rəqəmləri götürüb `BE-` + 3 rəqəm etdim. (2) Məhsul kodu gah rəqəm, gah mətn idi, önündə `'` və `Kod:` vardı — kodu mətn saxlayıb 3 addımda təmizlədim, bağlanmayan 293 530 sətirdən 2-yə düşdü. (3) Kateqoriyanın 3-cü səviyyəsinin adında da `/` var (`Porcelain/Ceramics`) — yalnız ilk iki `/`-də böldüm.

**3. Təkrar mağazalardan hansı adı saxladın və niyə?**
4 mağaza iki dəfə yazılmışdı: biri Azərbaycan hərfləri ilə (`Xaçmaz ş. Mağazası`), biri latın hərfləri ilə (`Xacmaz s. Magazasi`). Azərbaycan hərfli adı saxladım, çünki o, rəsmi yazılışdır. Latın variant klaviatura məhdudiyyətindən yaranıb.

**4. "Ümumi satış" hansı rəqəmdir?**
Xalis satış: brutto satış − bütün endirimlər, qaytarmalar mənfi rəqəm kimi çıxılıb. 371,1 milyon AZN. Brutto (403,6 mln) endirimləri də "gəlir" kimi göstərərdi. Brutto ayrıca ölçü kimi var.

**5. Orta çek niyə 574 AZN-dir, tapşırıqda başqa düstur var?**
Tapşırıqda orta çek = satış ÷ sətir sayı (328,84 AZN). Amma bir çekdə bir neçə məhsul ola bilər, orta 1,6 sətir. Unikal çek nömrəsinə bölsək, real orta alış 574,49 AZN-dir. Hər iki ölçü hesabatda var.

**6. Neçə sətir bağlanmır və niyə?**
Mağazaya 0, məhsula 2 sətir (69 AZN). Bu 2 sətirdə məhsul kodu ümumiyyətlə boşdur, onu düzəltmək mümkün deyil. Silmədim ki, satış itməsin. Power BI onları `(Blank)` kimi göstərir.

**7. 2025-də satış 19,8% artıb. Bu doğrudurmu?**
Hesab düzdür, amma data natamamdır. 29.03–26.04.2024 arası 22 mağazadan hər gün yalnız 2–4-ü satış yazıb, 2024-də mağaza-günlərin 20%-i boşdur. Datası hər iki ildə tam olan 4 ayda (Fevral, May, Sentyabr, Oktyabr) fərq −0,8%-dir. Ona görə "+19,8%-ə hələ etibar etmək olmaz" deyirəm. Səbəbi (eksport xətası, yoxsa mağazalar bağlı olub) datadan bilinmir.

**8. Ekspress mağazaları necə müqayisə etdin, onlar az gün işləyib?**
Məhz buna görə "mağaza-gün başına satış" ölçüsünü yazdım: satışı mağazanın satış yazdığı günlərin sayına bölürəm. Ekspress bir iş günündə 926 AZN, Bakıdakı standart mağaza 40 205 AZN satır — 43 dəfə az. Gündə 1,9 çek vururlar.

**9. Niyə YoY kartı boş görünür?**
Filtr seçilməyəndə kartda iki il birlikdədir, "keçən il" mənasızdır. Ölçüdə `HASONEVALUE ( Tarix[İl] )` şərti var: yalnız bir il seçiləndə hesablayır. İl = 2025 seçəndə 19,8% görünür.

**10. Mənfəəti niyə göstərmirsən?**
Mənfəət ölçüsü var, amma 85 235 satış sətrində maya dəyəri 0-dır. Belə sətirlər bütün məbləği ilə "mənfəət" sayılır, ona görə rəqəm etibarlı deyil. Tapşırıq da mənfəət tələb etmir.

**11. Bu nəticələr səbəbdir, yoxsa müşahidə?**
Müşahidədir. Məsələn, "Noyabr sonunda satış 2 dəfə artır" faktdır, "səbəb Black Friday-dir" ehtimaldır: datada kampaniya sütunu yoxdur. Ona görə "ehtimal ki" deyirəm.

---

## Tapşırıq yoxlama siyahısı

Mənbə: `Semestr_layihesi_Elektronika_Power_BI.docx`. ☑ = Linux-da hazırdır. ☐ = Power BI-da (Windows-da) edilməlidir. Ətraflı: [`00_tapsiriq.md`](00_tapsiriq.md). Bütün Power BI addımları: [`POWERBI_QURMA.md`](POWERBI_QURMA.md).

| Bənd | Linux-da hazır | Power BI-da |
|---|---|---|
| 1. Mağazalar: kod `BE-101`, ad, təkrar, Şəhər/Format | ☑ 39 → 35, `Magaza_xeritesi.m` | ☐ §3, §4.4 |
| 1. Məhsullar: başlıq, 3 səviyyə, brend, kod tipi, təkrar | ☑ 16 303 məhsul, 9 / 25 / 78 kateqoriya | ☐ §3, §4.4 |
| 1. Satış: tiplər, kodlar, bağlanmayanların sayı | ☑ 1 128 636 sətir; bağlanmayan 2 (69 AZN) | ☐ §3, §10 (ölçü 27–28) |
| 1. Addım adları, köməkçilərdə Enable load söndür | ☑ Azərbaycanca adlar; 3 köməkçi | ☐ §3.2 |
| 2. Ulduz sxemi, Single | ☑ 3 əlaqə, 1:\* | ☐ §7 |
| 2. Tarix cədvəli + Mark as Date Table + Sort by Column | ☑ DAX kodu, 731 gün | ☐ §6 |
| 2. İyerarxiya, gizli sütunlar, `_Ölçülər` | ☑ Plan | ☐ §8, §9, §10.1 |
| 3. 8 məcburi + 2 əlavə ölçü, format, `DIVIDE`, `VAR` | ☑ 31 ölçü, hər birinin cavab açarı var | ☐ §10 |
| 4. 3+ səhifə, drill-through, tooltip, sinxron slicer, naviqasiya | ☑ Plan: 4 + 2 səhifə | ☐ §11 |
| 5. 6 suala rəqəmlə cavab | ☑ `05_neticeler.md` | ☐ Dashboard + slaydlar |
| 5. 3 çətin problem, 2+ tövsiyə, bonus | ☑ 3 problem, 3 tövsiyə, bonus | ☐ Slayd 2, 9, 10 |
| Təhvil: `.pbix`, PDF ≤ 10 slayd, 1–2 səhifəlik izah | ☑ `POWERBI_QURMA.md`, `TEQDIMAT_PLANI.md`, `QISA_IZAH.md` | ☐ §15; slaydları qur; izahı PDF et |
| Təhvil: yol dəyişəndə xətasız yenilənmə | ☑ `DataQovluq` parametri | ☐ §12 |

---

## Təqdimatda belə deyə bilərsən
> Elektronika şəbəkəsinin datası 5 Excel faylı idi və kataloqlar çox çirkli idi: eyni mağaza kodu 7 cür, məhsul kodları gah rəqəm, gah mətn yazılmışdı. Xam halda satışın yarısından çoxu heç bir mağazaya bağlanmırdı. Təmizləmədən sonra mağazaya bağlanmayan satış 0, məhsula bağlanmayan isə cəmi 2 sətir (69 AZN) qaldı.
> Ən vacib tapıntım datanın özü haqqındadır: 2024-ün aprelində 22 mağazadan hər gün cəmi 2–4-ü satış yazıb. Ona görə 2025-in +19,8% artımına ehtiyatla baxıram — datası tam olan aylarda satış demək olar dəyişməyib.
> Mağazalarda isə vəziyyət aydındır: satışın üçdə ikisi Bakıdadır, beşdə biri tək Nərimanov mağazasıdır, ekspress mağazalar isə standartdan 43 dəfə az satır.

## Power BI-da sən nə etməlisən
☐ [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatını yuxarıdan aşağı izlə (birinci dəfə 4–5 saat; böyük Excel faylları yüklənməyə vaxt aparır).
☐ Bölmə 13-dəki yoxlama cədvəlini doldur: hər rəqəm Python rəqəmi ilə eyni olmalıdır.
☐ Bölmə 12-dəki "yol dəyişmə testi"ni et (tapşırığın tələbidir).
☐ Hər səhifənin, Model view-un və Applied Steps-in ekran şəklini saxla.
☐ [`TEQDIMAT_PLANI.md`](TEQDIMAT_PLANI.md) üzrə slaydları hazırla, PDF et (≤ 10 slayd).
☐ [`QISA_IZAH.md`](QISA_IZAH.md)-ni Word-ə köçür, adını və qrupunu yaz, PDF et.

## Yoxlanmayanlar
- **M və DAX kodu Power BI-da işə salınmayıb** (bu kompüter Linux-dur). Bütün rəqəmlər Python skriptlərindəndir.
- Dashboard qurulmayıb, yalnız plan var.
- 2024 boşluqlarının səbəbi (eksport çatışmır, yoxsa mağazalar bağlı olub) yoxlanmayıb — bunu yalnız şirkətin IT şöbəsi təsdiq edə bilər.
- Səbəb ehtimalları (Black Friday, 8 Mart hədiyyələri, ekspresslərin supermarket içində olması) fərziyyədir. Datada kampaniya və ya bayram sütunu yoxdur.
- Şəhər bölgüsü mağaza adından çıxarılıb. Bakı rayonlarının Bakıya aid olması ümumi bilikdəndir, `BE-302` Çırağan-ın şəhəri məlum deyil (`Naməlum`).
- `POST_TERMINAL` şirkətin xəritəsinə görə "Nağd" sayılıb; əslində kart ödənişi ola bilər.
- Mənfəət və marja ölçüləri təxminidir (maya dəyəri 85 235 sətirdə 0).
