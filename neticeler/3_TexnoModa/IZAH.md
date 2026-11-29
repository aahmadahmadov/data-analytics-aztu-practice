# Layihənin ümumi izahı — 3_TexnoModa

> Bu fayl təqdimatdan əvvəl oxunmalıdır. Burada bütün layihə bir yerdə, sadə dillə izah olunur. Hər mərhələnin təfərrüatı öz faylındadır (keçidlər aşağıda).

## Qısaca (3 cümlə)
**TexnoModa** 5 fiziki filialı və onlayn mağazası olan pərakəndə şirkətdir (elektronika, geyim, aksesuar). Rəhbərlik bilmək istəyir: hansı kateqoriya və filial gəlirlidir, kampaniyalar (Black Friday, 11.11 və s.) nə qədər təsirlidir, onlayn satış necə böyüyür, hansı məhsullar niyə qaytarılır — amma data 5 fərqli formatdadır (CSV, JSON, 2 vərəqli Excel) və çox "çirklidir": endirim 22 cür, filial 22 cür yazılıb, 1 390 təkrar sətir var. Biz datanı təmizlədik, iki fakt cədvəlli ulduz sxemi qurduq, 28 DAX ölçüsü yazdıq, 7 səhifəlik dashboard planladıq və ən vacib nəticəni tapdıq: **Black Friday satışı 3 dəfədən çox artırır, amma həmin gün şirkət adi gündən 84% az mənfəət qazanır.**

## Nə üçün lazımdır?
Fikirləş ki, sənə 6 mağazanın iki illik kassa çeklərini veriblər. Bir kassir endirimi `10%` yazıb, biri `0.10`, biri sadəcə `10`. Biri filialı `28 Mall` yazıb, biri `28MALL`. Bunları birbaşa toplasan, yanlış rəqəm alarsan: `10` endirimi "10 dəfə" kimi hesablanar və satış mənfi çıxar. Bu layihə həmin çekləri **bir formaya salır**, sonra onlardan rəhbərin 10 saniyədə başa düşəcəyi **cihaz paneli** (dashboard) qurur.

---

## Böyük şəkil

```
 Xam data (5 fayl)
   │   Satislar_2024_2025.csv, Qaytarmalar.json, Mehsullar.xlsx (2 vərəq),
   │   Filiallar.xlsx, Kampaniyalar.xlsx
   ▼
 1. Kəşfiyyat ─────── nə var, harada çirk var? (heç nə dəyişmir)
   ▼
 2. Təmizləmə ─────── Power Query (M kodu) + eyni addımlar Python-da
   │                  140 404 → 139 014 satış sətri, 6 528 qaytarma
   ▼
 3. Model ─────────── qoşa ulduz: Satislar + Qaytarmalar ortada,
   │                  Mehsullar, Filiallar, Kampaniyalar, Tarix ətrafında
   ▼
 4. Ölçülər (DAX) ─── 28 düstur: Xalis satış, Mənfəət, YoY, Kampaniya effekti ...
   ▼
 5. Dashboard ─────── 5 əsas səhifə + drill-through + tooltip
   ▼
 6. Nəticələr ─────── 7 nəticə + 2 gözlənilməyən nəticə + kampaniya rəyi + 3 tövsiyə
```

**Niyə Python da var?** Bu layihə Linux kompüterində hazırlanıb, Power BI isə yalnız Windows-da işləyir. Ona görə hər addımı **iki dəfə** yazdıq: Power Query (M) kodu Power BI üçün, Python isə **cavab açarı** üçün. Cavab açarı = Python-da hesablanmış düzgün rəqəmlər. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli harasa səhv var.

---

## Mərhələ 1 — Kəşfiyyat (datanı tanımaq)
Fayl: [`01_kesfiyyat.md`](01_kesfiyyat.md), skript: `scripts/01_kesfiyyat.py`

**Nə etdik:** 5 faylın hamısını oxuduq, heç birini dəyişmədik. Hər sütunda neçə cür yazılış olduğunu saydıq, faylları bir-biri ilə yoxladıq.

**Niyə:** Təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısı lazımdır. Yoxsa bir səhv gözdən qaçar.

**Necə işləyir (nümunə):** hər dəyəri "şablona" çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Belə olanda `TM-0054` → `AA-9999`, `tm-0054` → `aa-9999`, `TM-54` → `AA-99`. Bir sütunda neçə şablon varsa, o qədər yazılış növü var.

**Nə tapdıq:**
- 140 404 satış sətri, onlardan 1 390-ı tam təkrardır. Təmiz: **139 014**.
- Məhsul kodu 7 formada yazılıb. Xam halda 25 078 satış sətri heç bir məhsula bağlanmırdı.
- Endirim 22 cür yazılıb: `10%`, `0.10`, `10`, `yoxdur`, boş.
- Tarix 2 formatdadır: `2024-01-01` və Excel nömrəsi `45292` (eyni gün).
- `Mehsullar.xlsx`-də **2 vərəq** var. `Qaytarmalar.json` iç-içədir (sahənin içində sahə).
- 94 qaytarma 2026-cı ilə düşür (2025-in sonundakı satışlar).

**Ən gözəl yoxlama:** endirimi necə başa düşdüyümüzü qaytarmaların geri ödənişi ilə yoxladıq. 6 528 qaytarmadan 6 517-də bizim formul kuruşuna qədər tutdu. Qalan 11-də satış qiyməti səhvən 0 yazılmışdı.

## Mərhələ 2 — Təmizləmə (Power Query)
Fayl: [`02_temizleme.md`](02_temizleme.md), kod: `power_query/*.m`, skript: `scripts/02_temizleme.py`

**Nə etdik:** hər sütunu bir yazılışa və bir tipə saldıq, təkrarları sildik. 10 sorğu yazdıq: 1 parametr (qovluq yolu), 3 xəritə (filial, ödəniş, brend), 5 əsas cədvəl və 1 köməkçi (`Satislar_hazirliq`).

**Niyə:** təmizləməsək, 25 min satış məhsulsuz, 115 min satış filialsız qalardı, `10` endirimi satışı mənfi edərdi, təkrarlar qaytarmaları da ikiləşdirərdi (6 528 əvəzinə 6 598).

**Necə işləyir (nümunələr):**
- Endirim: `10%`, `0.10`, `10` → bir qayda: "`%` varsa və ya rəqəm ≥ 1-dirsə, 100-ə böl" → **0,10**. Boş və `yoxdur` → 0.
- Məhsul kodu: `tm-0054`, `TM0054`, `TM-54` → yalnız rəqəmləri götür → 4 rəqəmə tamamla → **`TM-0054`**. 730 "kod" → 146 məhsul.
- Filial: `28MALL`, `28 mall`, `28 Mall ` → xəritə ilə → **`F02`**. `Website`, `Mobil tətbiq`, `Online` → `F00` (onlayn).
- Tarix: `45292` → 1899-12-30 + 45 292 gün → **2024-01-01**.
- Mənfi miqdar (`-1`): silmədik, **mütləq qiymət** etdik (`1`) və `Miqdar mənfi idi = Bəli` bayrağı qoyduq (137 sətir). Səbəb: bu sətirlərin bəziləri sonra qaytarılıb, yəni mal həqiqətən satılıb.
- Qiyməti 0 olan 270 sətir → kataloqdakı siyahı qiyməti ilə əvəz edildi.
- `Xalis satış` = Miqdar × Vahid qiymət × (1 − Endirim). Məs. `1 × 189,99 × (1 − 0,05)` = **180,49 AZN**.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (Formula.Firewall) bir sorğuda həm fayl açmağa, həm də fayl açan başqa sorğuya istinad etməyə icazə vermir. Ona görə `Satislar_hazirliq` CSV-ni açır, `Satislar` isə yalnız hazır cədvəlləri birləşdirir.

**Nəticə:** Satislar 139 014, Qaytarmalar 6 528, Mehsullar 146, Filiallar 6, Kampaniyalar 11 sətir. Bağlanmayan sətir: **0**.

## Mərhələ 3 — Model və DAX
Fayl: [`03_model_ve_dax.md`](03_model_ve_dax.md), skript: `scripts/03_model.py`

**Nə etdik:** 5 cədvəli **ulduz sxemi** ilə bağladıq, DAX ilə **Tarix** cədvəli yaratdıq, Kateqoriya iyerarxiyası qurduq, 26 ölçü yazdıq (27-ci və 28-ci 4-cü mərhələdə əlavə olundu).

**Niyə:** model olmasa, "Gəncədə elektronika satışı" kimi sual qurmaq olmaz: kateqoriya bir cədvəldə, şəhər ikincidə, məbləğ üçüncüdədir.

**Necə işləyir:**
```
          Filiallar        Kampaniyalar
               \              /
                \            /
     Tarix ───── Satislar ──┘
       │       (139 014)
       │           │
       │       Mehsullar (146)
       │           │
       └──── Qaytarmalar (6 528)
```
Bizdə **iki fakt** var: `Satislar` və `Qaytarmalar`. `Tarix` və `Mehsullar` ikisinə də bağlıdır. Cəmi **6 əlaqə**, hamısı **1:\*** (kataloqda kod bir dəfə, faktda çox dəfə) və **Single** (filtr kataloqdan fakta axır).

**Qaytarmanı satışa niyə birbaşa bağlamadıq?** İki fakt cədvəlini birbaşa bağlamaq filtrləri qarışdırır. Qaytarma ayrıca hadisədir: öz tarixi, öz səbəbi, öz məbləği var. Ona görə onu `Tarix` və `Mehsullar` vasitəsilə bağladıq. **Bunun qiyməti:** qaytarmada filial yoxdur, ona görə qaytarma ölçüləri filial və kanal üzrə göstərilmir.

**Tarix cədvəli niyə 2026-01-31-ə qədərdir?** 94 qaytarma (14 755,64 AZN) 2026-cı ilin yanvarına düşür. Təqvim 2025-12-31-də bitsəydi, onlar itərdi. Cəmi 762 gün, 136-sı kampaniya günüdür.

**Xalis satış nədir?** Endirimdən sonrakı satış:
```dax
Xalis satış = SUM ( Satislar[Xalis satış] )
```
Bu sətir nə edir: Power Query-də hazırlanmış `Xalis satış` sütununu toplayır. Nəticə: **40 788 701,53 AZN**.

**Kampaniya effekti nədir?** Kampaniya günündə gündəlik satış adi gündən neçə faiz çoxdur:
```dax
Kampaniya effekti % =
VAR KampaniyaGunu = CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Kampaniya günü" )
VAR AdiGun = CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Adi gün", ALL ( Tarix[Kampaniya] ) )
RETURN IF ( NOT ISBLANK ( KampaniyaGunu ), DIVIDE ( KampaniyaGunu - AdiGun, AdiGun ) )
```
Bu kod nə edir: kampaniya günlərinin gündəlik ortasını və adi günlərin gündəlik ortasını tapır, fərqi faizlə verir. `ALL ( Tarix[Kampaniya] )` "Black Friday" filtrini götürür ki, adi gün ortası boş qalmasın. Nəticə: **+53,06%**. "Gündəlik orta" niyə? Black Friday 7 gündür, adi günlər ildə ~300. Cəmi müqayisə etsək, adi günlər sadəcə "çox olduğu üçün" qalib gələrdi.

## Mərhələ 4 — Dashboard planı
Fayl: [`04_dashboard_plani.md`](04_dashboard_plani.md)

**Nə etdik:** rəhbərliyin hər sualı üçün bir səhifə planladıq və 2 yeni ölçü əlavə etdik (`Gündəlik orta mənfəət`, `Kampaniya mənfəət effekti %`):

| Səhifə | Sual | Əsas vizual |
|---|---|---|
| 1. Ümumi baxış | 2024–2025 necə keçdi? | 6 KPI kartı, iki ilin aylıq satışı, onlayn payı xətti |
| 2. Kateqoriya və məhsullar | Hansı kateqoriya gəlirlidir? | Kateqoriya → Alt-kateqoriya → Məhsul drill-down, Top 10 |
| 3. Filiallar və onlayn | Hansı filial gəlirlidir, onlayn necə böyüyür? | Filial bar-ı, Filial × İl matrisi (YoY), kanal xətti |
| 4. Kampaniyalar | Kampaniya nə qədər təsirlidir? | Satış effekti və mənfəət effekti barları yan-yana |
| 5. Qaytarmalar | Nə və niyə qaytarılır? | Qaytarma faizi drill-down, səbəb bar-ı, məhsul × səbəb matrisi |
| 6. Məhsul detalı | Bu məhsul necədir? | Drill-through səhifəsi |
| 7. Kateqoriya tooltip | Bu kateqoriya qısaca necədir? | Gizli pop-up səhifə |

**Niyə:** dashboard = avtomobilin cihaz paneli. Rəhbər hər şeyi yox, əsas rəqəmi görməli, istəsə kliklə dərinə enməlidir.

**Necə işləyir (nümunə):** Səhifə 2-də Elektronika zolağına klikləyirsən → 4 alt-kateqoriya açılır (Telefonlar 1 978 217,03 AZN mənfəət...) → Telefonlara klikləyirsən → konkret smartfonlar.

**Vacib qayda:** Kanal və Filial slicer-i yalnız Səhifə 3 və 4-dədir. Qaytarma səhifəsində onlar **qəsdən yoxdur**, çünki qaytarmada filial məlumatı yoxdur və yanlış rəqəm göstərərdi.

**Power BI bu kompüterdə yoxdur.** Dashboard-u Windows-da [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatı ilə qurmaq lazımdır.

## Mərhələ 5 — Nəticələr
Fayl: [`05_neticeler.md`](05_neticeler.md), skript: `scripts/04_analiz.py`, qrafiklər: `qrafikler/` (12 şəkil)

| # | Nəticə | Rəqəm |
|---|---|---|
| 1 | Elektronika satışı gətirir, geyim mənfəəti | Elektronika: satışın 73,6%-i, marja 20,58%. Geyim: satışın 12,7%-i, marja 57,19% |
| 2 | Onlayn mağaza ən gəlirli "filial"dır | Mənfəətin 35,3%-i; 2025-də +58,15%; payı 23,7% → 45,0% |
| 3 | Köhnə fiziki filiallar ilin 2-ci yarısında düşüb | F01–F04: Yanvar–İyul −3,31%, Avqust–Dekabr −27,75% |
| 4 | Black Friday satış bayramı, mənfəət itkisidir | Satış +223–225%, marja 1,5–2,3%; mənfəət −74,80% (2024), −84,12% (2025); elektronika −116 115,54 AZN zərər |
| 5 | Ən təsirli kampaniya — Məktəbə qayıdış | Uşaq geyimi gündəlik satışı +339–344%, marja 44%; +138 022,98 AZN əlavə mənfəət |
| 6 | Geyim ölçü/rəngə görə, elektronika qüsura görə qaytarılır | Geyim 7,04%, elektronika 3,26%; Novex AirBeat 3 — 284 qaytarma, bütün 43 "batareya şişib" |
| 7 | Lənkəran filialı ən az səmərəlidir | m² başına 898,1 AZN (28 Mall: 2 891,1) |
| Bonus 1 | Onlayn alınan geyim 4,6 dəfə çox qaytarılır | 14,09% vs 3,09% (yalnız Python, qrafik 11) |
| Bonus 2 | Dekabr 2025-in −7,71%-i təqvim effektidir | Black Friday 2024-ün 1 günü Dekabra düşüb; onsuz Dekabr +1,55% |

**Kampaniya rəyi (qısa):** kampaniyalar satışı artırır (+53,06%), mənfəəti demək olar artırmır (+5,50%). İki ildə 1 584 919,89 AZN endirim verilib, əlavə mənfəət cəmi 86 397,13 AZN olub. Yaxşı işləyənlər: kiçik endirim (Yeni il 10%) və ya yüksək marjalı geyimə endirim (Məktəbə qayıdış, Yay endirimi). Pis işləyənlər: Black Friday və Novruz (endirim marjadan böyükdür).

**Tövsiyələr:** (1) Black Friday-də elektronikaya 30% əvəzinə 10–15% endirim. (2) Onlayn geyim üçün ölçü cədvəli və real foto; Novex AirBeat 3-ü tədarükçü ilə yoxlamaq. (3) Onlayna sərmayə, Lənkəran filialının xərclərini yenidən dəyərləndirmək.

**Diqqət:** "birlikdə dəyişir" (korrelyasiya) hələ "səbəbdir" demək deyil. Ona görə nəticələrdə "ehtimal ki" deyirik.

---

## Rəqəmlərlə nəticə (cavab açarı)

| Göstərici | Dəyər |
|---|---|
| Satış sətri / sifariş | 139 014 / 91 453 |
| Xalis satış | 40 788 701,53 AZN (2024: 18 867 573,24; 2025: 21 921 128,29) |
| Mənfəət / marja | 11 186 237,52 AZN / 27,42% |
| Qaytarmadan sonra mənfəət | 10 717 984,18 AZN |
| Orta səbət dəyəri | 446,01 AZN |
| Onlayn payı | 35,41% (2024: 29,65% → 2025: 40,37%) |
| YoY artım (2025) | +16,18% (onlayn +58,15%, fiziki −1,51%) |
| Qaytarma | 6 528 (4,70%), geri ödəniş 1 476 835,53 AZN |
| Top 10 məhsul | 16 093 639,79 AZN (satışın 39,46%-i) |
| Kampaniya effekti: satış / mənfəət | +53,06% / +5,50% |

---

## Lüğət

**Data və təmizləmə**
- **Xam data** — şirkətin verdiyi, heç dəyişdirilməmiş fayllar.
- **Kəşfiyyat (EDA)** — datanı dəyişmədən tanımaq: nə var, harada səhv var.
- **CSV** — vergüllə ayrılmış mətn faylı (`Satislar_2024_2025.csv`).
- **JSON** — iç-içə sahələri olan mətn faylı. Burada hər qaytarmanın içində `sifaris` və `mehsul` "qutuları" var.
- **Kodlaşma (encoding), UTF-8** — hərflərin faylda necə saxlandığı. UTF-8 `ə`, `ş`, `ğ`-ni düz saxlayır.
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yazır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adları Azərbaycancadır.
- **Sorğu (query)** — bir cədvəli yükləyən və təmizləyən addımlar zənciri.
- **Parametr** — bir dəfə yazılıb hər yerdə işlənən dəyər. Burada: `DataQovluq` (qovluq yolu).
- **Xəritə cədvəli (mapping)** — "səhv yazılış → düzgün yazılış" siyahısı (`28MALL` → `F02`).
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Xəritələr və `Satislar_hazirliq` yüklənmir.
- **Append** — iki cədvəli alt-alta qoymaq (Mehsullar-ın 2 vərəqi).
- **Merge** — iki cədvəli ortaq sütunla yan-yana birləşdirmək (Excel-dəki VLOOKUP kimi).
- **Expand** — iç-içə sahəni ayrı sütunlara açmaq (JSON-da).
- **Formula.Firewall** — Power BI-ın təhlükəsizlik yoxlaması: fərqli mənbələri bir sorğuda qarışdırmağa məhdudiyyət qoyur.
- **Null** — "dəyər yoxdur". 0 ilə eyni deyil: 0 ortalamaya qatılır, null qatılmır.
- **Bayraq sütunu (flag)** — sətri işarələyən `Bəli`/`Xeyr` sütunu (`Miqdar mənfi idi`).
- **Pay** — faizin 1-ə bölünmüş forması: 10% = 0,10.
- **Excel seriya nömrəsi** — Excel tarixi 1899-12-30-dan bəri keçən gün sayı kimi saxlayır: `45292` = 2024-01-01.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI rəqəmləri bunlarla yoxlanır.

**Model**
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl: `Satislar` (hər satış sətri), `Qaytarmalar` (hər qaytarma).
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq: `Mehsullar`, `Filiallar`, `Kampaniyalar`, `Tarix`.
- **Ulduz sxemi (star schema)** — fakt cədvəli ortada, kataloqlar ətrafında. Çek kitabçası ortada, məhsul, filial, təqvim kataloqları ətrafında. Bizdə iki fakt var — "qoşa ulduz".
- **Açar (key)** — iki cədvəli birləşdirən ortaq sütun (`Məhsul kodu` → `Kod`).
- **Əlaqə (relationship)** — iki cədvəli açar ilə bağlayan xətt.
- **1:\* (bir-çox)** — kataloqda kod bir dəfə, faktda çox dəfə.
- **Single (filtr istiqaməti)** — filtr yalnız kataloqdan fakta axır.
- **Fakt-fakt əlaqəsi** — iki fakt cədvəlinin birbaşa bağlanması. Biz qurmadıq.
- **Tarix cədvəli** — hər gün bir sətir olan təqvim. Bizdə ay adı, həftənin günü və "kampaniya günü" sütunları da var.
- **Mark as date table** — Power BI-a "rəsmi təqvim budur" demək. `SAMEPERIODLASTYEAR` bundan sonra düz işləyir.
- **Sort by Column** — bir sütunu başqa sütuna görə sıralamaq (`Ay` → `Ay nömrəsi`), yoxsa aylar əlifba ilə düzülür.
- **İyerarxiya** — Kateqoriya → Alt-kateqoriya → Məhsul kimi pilləli sütunlar.

**DAX və ölçülər**
- **DAX** — Power BI-ın düstur dili.
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur ("kalkulyator").
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik.
- **CALCULATE** — ölçünü əlavə filtrlə hesablayır. DAX-ın ən vacib funksiyası.
- **DIVIDE** — bölmə. Sıfıra bölmədə xəta yox, boş qaytarır.
- **SUMX / RELATED** — hər sətirdə hesablayıb toplamaq / əlaqə ilə kataloqdan dəyər gətirmək (maya dəyəri üçün).
- **VAR / RETURN** — aralıq nəticəyə ad vermək və sonda nəticəni qaytarmaq.
- **Brüt / xalis satış** — endirimdən əvvəl / sonra.
- **Maya dəyəri** — malın şirkətə olan alış dəyəri.
- **Mənfəət marjası** — mənfəətin satışa nisbəti: 27,42% = hər 100 AZN-dən 27,42 AZN qalır.
- **Orta səbət dəyəri** — bir sifarişin orta məbləği.
- **YoY (year over year)** — bu ilin keçən ilin eyni dövrünə nisbətən dəyişməsi, %.
- **MoM (month over month)** — bu ayın keçən aya nisbətən dəyişməsi. Bu layihədə ölçü kimi yazmadıq (iki il var, YoY daha ədalətlidir: mövsüm eyni olur).
- **Top-N** — ən yaxşı N element (ən çox satılan 10 məhsul).
- **Gündəlik orta satış / mənfəət** — satış (mənfəət) ÷ satış olan gün sayı.
- **Kampaniya effekti %** — kampaniya günündə gündəlik satış adi gündən neçə faiz çoxdur. **Kampaniya mənfəət effekti %** — eynisi, mənfəət üçün.
- **KPI** — əsas göstərici (xalis satış, mənfəət). Kartda böyük şriftlə göstərilir.

**Dashboard**
- **Dashboard** — əsas rəqəmləri göstərən interaktiv hesabat.
- **Vizual** — qrafik, cədvəl və ya kart.
- **Card** — tək bir rəqəmi böyük göstərən vizual.
- **Slicer** — kliklə filtr seçilən vizual (filtr düyməsi).
- **Sinxron slicer** — bir səhifədə seçiləndə digər səhifələrdə də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Kateqoriya → Alt-kateqoriya → Məhsul).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək (məhsul → Məhsul detalı).
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Şərti formatlama** — dəyərə görə xananın rəngini dəyişmək (mənfi YoY qırmızı).
- **Matrix** — Excel-in pivot cədvəlinə bənzəyən vizual (sətir × sütun).

**Analiz**
- **Insight (nəticə)** — rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb demək deyil.
- **Təqvim effekti** — rəqəmin biznesdən yox, tarixlərin fərqli düşməsindən dəyişməsi (Dekabr 2025).
- **m² başına mənfəət** — filialın hər kvadrat metrinin il ərzində gətirdiyi mənfəət.

---

## Müəllim soruşa bilər

**1. Niyə Python da istifadə etdin, tapşırıq Power BI-dır?**
Power BI Windows-da işləyir, layihə isə Linux-da hazırlanıb. Python-u yoxlama üçün işlətdim: eyni təmizləmə addımlarını orada da etdim və düzgün rəqəmləri (cavab açarını) aldım. Power BI-da eyni rəqəm çıxırsa, deməli M və DAX kodu düz işləyir.

**2. Ən çətin təmizləmə problemi nə idi?**
Endirim. Eyni 10% `10%`, `0.10` və `10` kimi yazılmışdı. Bir qayda qoydum: "`%` varsa və ya rəqəm 1-dən böyükdürsə, 100-ə böl". Qaydanın düz olduğunu qaytarmaların geri ödənişi ilə sübut etdim: 6 528 qaytarmanın hamısında mənim hesabladığım məbləğ CRM-dəki ilə eyni çıxdı.

**3. "Xalis satış" nədir və necə hesabladın?**
Endirimdən sonrakı satış: Miqdar × Vahid qiymət × (1 − Endirim). Bunu Power Query-də sütun kimi hesabladım, DAX-da sadəcə topladım. İki ildə 40 788 701,53 AZN. Endirimsiz (brüt) satış 43 261 327,25 AZN-dir, yəni müştərilərə 2,47 milyon AZN endirim verilib.

**4. Mənfəəti necə hesabladın? Qaytarmalar daxildirmi?**
Mənfəət = xalis satış − maya dəyəri, satış anında: 11 186 237,52 AZN (marja 27,42%). Qaytarmaların təsirini ayrıca ölçü göstərir: qaytarmadan sonra 10 717 984,18 AZN. Kirayə, maaş, reklam xərcləri datada yoxdur, ona görə real mənfəət daha aşağıdır.

**5. Niyə iki fakt cədvəli var və onları niyə birbaşa bağlamadın?**
Satış və qaytarma fərqli hadisələrdir: hər birinin öz tarixi və məbləği var. Birbaşa bağlasaydım, Power BI 1:1 iki istiqamətli əlaqə yaradardı və filtrlər qarışardı. Onları `Tarix` və `Mehsullar` vasitəsilə bağladım. Bunun qiyməti: qaytarmada filial yoxdur, ona görə qaytarma filial üzrə göstərilmir və dashboard-da qaytarma səhifəsində kanal filtri qəsdən yoxdur.

**6. Tarix cədvəli niyə 2026-cı ilin yanvarına qədərdir?**
94 qaytarma 2026-cı ilin yanvarına düşür (2025-in sonundakı alışlar). Təqvim 31 dekabrda bitsəydi, 14 755,64 AZN-lik qaytarma hesabatdan itərdi. Bütün 2026-nı əlavə etmədim ki, 11 boş ay yaranmasın.

**7. YoY artımı necə hesabladın? Sumqayıt filialı necə?**
`SAMEPERIODLASTYEAR` ilə: bu il ÷ keçən ilin eyni dövrü − 1. 2025-də +16,18%. Sumqayıt Park 2025-04-01-də açılıb, ona görə onun YoY-i boşdur. Amma fiziki kanalın −1,51%-i Sumqayıtın yeni satışını da içinə alır. Sumqayıtsız köhnə filiallar −14,21% düşüb.

**8. Kampaniyaların effektivliyini necə ölçdün?**
Hər günü "kampaniya günü" və ya "adi gün" kimi işarələdim və gündəlik ortaları müqayisə etdim. Kampaniya günlərində satış 53% çoxdur, amma mənfəət cəmi 5,5%. Black Friday-də satış 3 dəfədən çox artır, amma mənfəət 84% azalır, çünki 30% endirim elektronikanın 20,6% marjasından böyükdür.

**9. Ən maraqlı nəticən hansıdır?**
İki dənədir. Birincisi Black Friday: ən böyük satış günü ən az mənfəət günüdür, elektronika iki ildə 116 min AZN zərərlə satılıb. İkincisi gözlənilməz idi: onlayn alınan geyim mağazada alınandan 4,6 dəfə çox qaytarılır (14,09% vs 3,09%), elektronikada isə fərq yoxdur. Bunu dashboard-da yox, Python qrafiki ilə göstərirəm, çünki modeldə qaytarmanın filialı yoxdur.

**10. Bu nəticələr səbəbdir, yoxsa yalnız müşahidə?**
Müşahidədir (korrelyasiya). Məsələn, "onlayn böyüyür, fiziki düşür" faktdır, amma "müştərilər onlayna keçir" ehtimaldır: müştəri ID-si yoxdur, eyni adamın kanal dəyişdiyini yoxlaya bilmirəm. Kampaniya müqayisəsi də mövsümü ayırmır. Ona görə "ehtimal ki" deyirəm.

---

## Tapşırıq yoxlama siyahısı

Mənbə: `3_TexnoModa_Onlayn_Magaza/OXU_MENI.txt`. ☑ = Linux-da hazırdır. ☐ = Power BI-da (Windows-da) edilməlidir. Bütün Power BI addımları [`POWERBI_QURMA.md`](POWERBI_QURMA.md)-dədir. Ətraflı: [`00_tapsiriq.md`](00_tapsiriq.md).

| Bənd | Linux-da hazır (kod, rəqəm, izah) | Power BI-da |
|---|---|---|
| 1. Bütün mənbələri yüklə (CSV, JSON, Excel) | ☑ 10 `.m` sorğusu, Python-da yüklənib | ☐ Sorğuları yapışdır (QURMA §2–3) |
| 1. Mehsullar-ın 2 vərəqini birləşdir | ☑ `Mehsullar.m`: 64 + 82 = 146 | ☐ 146 sətir yoxla (§5) |
| 1. JSON-un iç-içə sahələrini aç | ☑ `Qaytarmalar.m`: 2 Expand, 6 528 sətir | ☐ (§3) |
| 1. Təmizlə | ☑ Python ilə eyni addımlar; geri ödəniş 6 528 / 6 528 tutur | ☐ Error = 0% yoxla (§4) |
| 2. Ulduz sxemi | ☑ 6 əlaqə, bağlanmayan sətir 0 | ☐ 6 əlaqəni qur, `Sətir açarı` əlaqəsini sil (§6, §7.4) |
| 2. Tarix cədvəli | ☑ DAX kodu, 762 gün | ☐ New table + Mark as date table (§7) |
| 2. Kateqoriya iyerarxiyası | ☑ Kateqoriya → Alt-kateqoriya → Məhsul (kod) | ☐ (§7.5) |
| 3. Xalis satış, mənfəət, marja, qaytarma faizi, orta səbət, onlayn payı, YoY, Top-N | ☑ Hamısı 28 ölçünün içindədir, hər birinin cavab açarı var | ☐ `_Ölçülər` cədvəlində yarat (§9) |
| 3. "və s." | ☑ Kampaniya effekti (satış və mənfəət), qaytarmadan sonra mənfəət və s. | ☐ (§9) |
| 4. ≥ 3 səhifə | ☑ 5 + 2 səhifəlik plan, 12 Python qrafiki | ☐ Səhifələri qur (§10) |
| 4. Drill-down: kateqoriya → alt-kateqoriya → məhsul | ☑ Plan: Səhifə 2 və 5 | ☐ (§10.4, §10.7) |
| 5. ≥ 5 nəticə | ☑ 7 nəticə + 2 bonus + 3 tövsiyə | ☐ Slaydlar (`TEQDIMAT_PLANI.md`), dashboard ekran şəkilləri |
| 5. Kampaniyaların effektivliyi barədə rəy | ☑ `05_neticeler.md`-də ayrıca bölmə | ☐ Slayd 8 |

Rəhbərliyin 5 sualı: ☑ Python ilə rəqəmlə cavablandırılıb (`05_neticeler.md`), ☐ dashboard-da göstərilməlidir.

---

## Təqdimatda belə deyə bilərsən
> TexnoModa-nın datası 5 fərqli formatda idi və çox çirkli idi: endirim 22 cür, filial 22 cür yazılmışdı, 1 390 təkrar sətir var idi. Mən əvvəlcə datanı Power Query-də təmizlədim və qaydalarımı qaytarmaların geri ödənişi ilə yoxladım: 6 528-in hamısı tutdu. Sonra iki fakt cədvəlli ulduz sxemi qurdum və 28 DAX ölçüsü yazdım.
> Ən vacib tapıntım: kampaniyalar satışı 53% artırır, amma mənfəəti cəmi 5,5%. Black Friday günü şirkət adi gündən 84% az qazanır, çünki elektronika maya dəyərindən ucuz satılır. Ona görə Black Friday-də elektronikaya endirimi 10–15%-ə endirməyi təklif edirəm.

## Power BI-da sən nə etməlisən
☐ [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatını yuxarıdan aşağı izlə (3–4 saat).
☐ Bölmə 11-dəki yoxlama cədvəlini doldur: hər rəqəm Python rəqəmi ilə eyni olmalıdır.
☐ Hər səhifənin və Model view-un ekran şəklini saxla.
☐ [`TEQDIMAT_PLANI.md`](TEQDIMAT_PLANI.md) üzrə slaydları hazırla.

## Yoxlanmayanlar
- **M və DAX kodu Power BI-da işə salınmayıb** (bu kompüter Linux-dur). Bütün rəqəmlər Python skriptlərindəndir.
- Dashboard qurulmayıb, yalnız plan var.
- Səbəblər (müştərilərin onlayna keçməsi, Black Friday-də elektronika zərərinin səbəbi, onlayn geyimin "görmədən alındığı" üçün qaytarılması) fərziyyədir. Datada müştəri ID-si, rəqib qiyməti, ölçü məlumatı yoxdur.
- Mənfəətdə kirayə, maaş, reklam xərcləri yoxdur.
- "Qaytarmadan sonra mənfəət" qaytarılan malın anbara qayıdıb yenidən satıldığını fərz edir.
- Kampaniya effekti mövsümü və kampaniyanın kateqoriya əhatəsini ayırmır.
- Onlayn geyim qaytarması (Bonus 1) yalnız Python-dadır, Power BI modelində göstərilmir.
