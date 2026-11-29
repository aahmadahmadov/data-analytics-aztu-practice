# Model və DAX ölçüləri — 4_Elektronika

## Qısaca (3 cümlə)
Təmiz 3 cədvəli və DAX ilə yaradılan `Tarix` cədvəlini **ulduz sxemi** ilə birləşdirdik: ortada `Satislar`, ətrafında `Magazalar`, `Mehsullar`, `Tarix`. Bütün əlaqələr 1:\* və tək istiqamətlidir. Tapşırığın istədiyi 8 məcburi ölçünü (MTD və YTD ayrıca olduğu üçün 9 ölçü) və 19 əlavə ölçünü yazdıq. Cəmi **28 ölçü** var, hamısı `_Ölçülər` cədvəlindədir. Hər ölçünün düzgün rəqəmini Python ilə hesabladıq (cavab açarı). Məsələn: ümumi satış **371 141 404,62 AZN**, orta çek **574,49 AZN**, 2025-in artımı **+19,8%**, top 10 brend satışın **80,1%**-ni verir.

## Nə üçün lazımdır?
Fikirləş ki, əlində kassa dəftəri var: 1,1 milyon sətir, hər sətir bir satış və ya qaytarmadır. Bir də 3 kataloq var: mağazalar siyahısı, məhsul kataloqu və təqvim. Kassa dəftərində yalnız `BE-104` və `4TU83EA` yazılıb. "Bu hansı mağazadır, hansı şəhərdə? Bu məhsul hansı kateqoriyadır?" sualına cavab üçün kataloqa baxırsan. **Model** = Power BI-a "dəftərdəki `BE-104` kataloqdakı `BE-104` ilə eynidir" deməkdir.

Model olmasa, "Bakıdakı mağazalarda telefon satışı" kimi sualı vizualda qura bilməzsən. Şəhər bir cədvəldə, kateqoriya ikinci cədvəldə, məbləğ isə üçüncü cədvəldədir.

**Ölçü (measure)** isə "kalkulyator"dur. Hesabatda nə seçirsənsə (il, şəhər, kateqoriya), düstur yalnız seçilənlər üzrə yenidən hesablanır.

> **Vacib:** DAX kodu bu kompüterdə **işə salınmayıb**, çünki bu kompüter Linux-dur və Power BI yoxdur. Kod mətn kimi yazılıb. Rəqəmlər Python skriptindən gəlir: `scripts/03_model.py`. Power BI-dakı rəqəm aşağıdakı "gözlənilən rəqəm"dən fərqlənsə, **ölçünün adını, DAX kodunu, gördüyün rəqəmi və vizualda nəyin seçildiyini Claude-a göndər**.

Skripti işə salmaq (repo kökündən, ~5 saniyə):
```bash
.venv/bin/python neticeler/4_Elektronika/scripts/03_model.py
```

---

## 1. Ulduz sxemi

**Fakt cədvəli** = hər hadisənin (burada hər satış və ya qaytarma sətrinin) bir sətir olduğu əsas cədvəl. **Ölçü cədvəli (dimension)** = hər obyektin (mağaza, məhsul, gün) bir dəfə yazıldığı kataloq. **Ulduz sxemi** = fakt ortada, kataloqlar ətrafında, hər kataloq fakta bir xətlə bağlıdır. Şəkildə ulduza bənzəyir.

```mermaid
erDiagram
    Magazalar ||--o{ Satislar : "Magaza kodu"
    Mehsullar ||--o{ Satislar : "Mehsul kodu"
    Tarix     ||--o{ Satislar : "Date -> Satis tarixi"

    Satislar {
        text Odeme_tipi
        int Invoys_nomresi
        date Satis_tarixi FK
        text Sened_nomresi
        text Mehsul_kodu FK
        text Musteri_kodu
        decimal Brutto_satis
        int Miqdar
        decimal Maya_deyeri
        text Magaza_kodu FK
        text Odeme_tip_esas
        decimal Endirim
        decimal Xalis_satis
        text Qaytarma
    }
    Magazalar {
        text Magaza_kodu PK
        text Magaza_adi
        text Seher
        text Format
    }
    Mehsullar {
        text Mehsul_kodu PK
        text Brend
        text Kateqoriya_1
        text Kateqoriya_2
        text Kateqoriya_3
    }
    Tarix {
        date Date PK
        int Il
        text Rub
        int Ay_nomresi
        text Ay
        text Il_Ay
        int Heftenin_gunu_nomresi
        text Heftenin_gunu
        text Heftesonu
    }
```
Mermaid diaqramında Azərbaycan hərfləri və boşluq işlənə bilmir. Ona görə sütun adları latın hərfləri ilə yazılıb. Power BI-da real adlar belədir: `Mağaza kodu`, `Məhsul kodu`, `Satış tarixi`, `Xalis satış`, `Qaytarma?` və s. `PK` = kataloqun unikal açarı, `FK` = faktdakı bağlayıcı sütun.

### Əlaqələr cədvəli
**1:\*** (bir-çox) = kataloqda hər kod **bir** dəfədir, faktda isə **çox** dəfə ola bilər (bir mağazanın on minlərlə satışı var). **Single** (tək istiqamət) = filtr yalnız kataloqdan fakta axır. Mağaza seçəndə satışlar süzülür, əksinə yox.

| # | "1" tərəfi (kataloq) | "\*" tərəfi (fakt) | Kardinallıq | İstiqamət | Bağlanmayan satış sətri |
|---|---|---|---|---|---|
| 1 | `Magazalar[Mağaza kodu]` (35) | `Satislar[Mağaza kodu]` | 1:\* | Single | **0** |
| 2 | `Mehsullar[Məhsul kodu]` (16 303) | `Satislar[Məhsul kodu]` | 1:\* | Single | **2** (69,00 AZN) |
| 3 | `Tarix[Date]` (731) | `Satislar[Satış tarixi]` | 1:\* | Single | **0** |

Skript bunları yoxlayır:
- hər kataloqdakı açar unikaldır;
- açar **böyük hərflə yazılanda da** unikaldır. Bu vacibdir, çünki Power BI mətni hərf ölçüsünə baxmadan müqayisə edir (`abc` = `ABC`). Əks halda 1:\* əlaqə "duplicate values" xətası verərdi;
- faktdakı hər tarix `Tarix` cədvəlində var.

Many-to-many (çox-çox) əlaqə yoxdur.

### Bağlanmayan 2 sətir — "(Blank)" nədir?
2 satış sətrində `Məhsul kodu` ümumiyyətlə **boşdur** (Mərhələ 2-də tapılıb):

| Tarix | Çek | Mağaza | Xalis satış | Miqdar |
|---|---|---|---|---|
| 2025-06-16 | `BE-1243495405` | `BE-124` | 40 AZN | 1 |
| 2025-08-17 | `BE-1193590859` | `BE-119` | 29 AZN | 1 |

Power BI belə sətirləri silmir. Əvəzinə hər kataloqa gizli bir **"boş" sətir** əlavə edir və bu satışları ona bağlayır. Vizualda `Mehsullar`-dan bir sütun (məs. `Kateqoriya 1`) qoysan, siyahıda **`(Blank)`** adlı sətir görəcəksən: 69 AZN, 2 sətir. Bu, səhv deyil. Tapşırığın 6-cı sualına ("neçə sətir bağlanmır?") cavab elə budur. Ümumi satışdakı payı 0,00002%-dir, heç bir rəqəmə təsir etmir. Onu gizlətmək istəsən: vizualın **Filters** panelində `Kateqoriya 1` → **is not blank**. Amma təqdimatda bunu göstərmək daha yaxşıdır.

### Qəsdən qurulmayan əlaqələr
- `Müştəri kodu` — müştəri kataloqu yoxdur. Sütun faktda qalır, yalnız gizlədilir.
- Ödəmə tipi xəritəsi (`Odeme_tipi_xeritesi`) — ayrıca kataloq **deyil**. Mərhələ 2-də onun nəticəsi (`Ödəmə tip əsas`) birbaşa `Satislar`-a köçürülüb, sorğunun özü isə modelə yüklənmir (Enable load söndürülüb).

---

## 2. Tarix cədvəli (DAX)

**Tarix cədvəli** = hər gün üçün bir sətir olan təqvim. Niyə lazımdır:
1. "Keçən ilin satışı", "ilin əvvəlindən bu günə" kimi zaman ölçüləri yalnız boşluqsuz, tam təqvimlə düz işləyir.
2. Ay adı, rüb, həftənin günü kimi sütunlar bir yerdə saxlanır.

Satış tarixləri **2024-01-01 — 2025-12-31** aralığındadır. Kod ilk ilin 1 yanvarından son ilin 31 dekabrına qədər götürür. Nəticə: **731 sətir** (2024 uzun ildir: 366 + 365 gün).

**Modeling → New table**, aşağıdakını yapışdır:
```dax
Tarix =
VAR IlkTarix = DATE ( YEAR ( MIN ( Satislar[Satış tarixi] ) ), 1, 1 )
VAR SonTarix = DATE ( YEAR ( MAX ( Satislar[Satış tarixi] ) ), 12, 31 )
RETURN
ADDCOLUMNS (
    CALENDAR ( IlkTarix, SonTarix ),
    "İl", YEAR ( [Date] ),
    "Rüb", "Q" & QUARTER ( [Date] ),
    "Ay nömrəsi", MONTH ( [Date] ),
    "Ay", SWITCH ( MONTH ( [Date] ),
        1, "Yanvar", 2, "Fevral", 3, "Mart", 4, "Aprel", 5, "May", 6, "İyun",
        7, "İyul", 8, "Avqust", 9, "Sentyabr", 10, "Oktyabr", 11, "Noyabr", 12, "Dekabr" ),
    "İl-Ay", FORMAT ( [Date], "YYYY-MM" ),
    "Həftənin günü nömrəsi", WEEKDAY ( [Date], 2 ),
    "Həftənin günü", SWITCH ( WEEKDAY ( [Date], 2 ),
        1, "B.e.", 2, "Ç.a.", 3, "Çər.", 4, "C.a.", 5, "Cümə", 6, "Şənbə", 7, "Bazar" ),
    "Həftəsonu", IF ( WEEKDAY ( [Date], 2 ) >= 6, "Həftəsonu", "İş günü" )
)
```
Bu kod nə edir:
- `VAR IlkTarix = ...` — `VAR` aralıq nəticəyə ad verir. `MIN` ən kiçik satış tarixini tapır (2024-01-01), `YEAR` ondan ili götürür, `DATE(il, 1, 1)` həmin ilin 1 yanvarını qurur. `SonTarix` eyni qayda ilə 2025-12-31-dir. `RETURN` son nəticəni qaytarır.
- `CALENDAR(başlanğıc, son)` — iki tarix arasında hər gün üçün bir sətir olan `Date` sütunu yaradır.
- `ADDCOLUMNS(cədvəl, "ad", düstur, ...)` — cədvələ yeni sütunlar əlavə edir.
- `QUARTER` rübü (1–4), `MONTH` ayı (1–12) verir. `WEEKDAY(..., 2)` həftənin gününü verir, `2` = bazar ertəsi 1-ci gündür.
- `SWITCH(dəyər, 1, "Yanvar", 2, "Fevral", ...)` — rəqəmə uyğun mətni seçir.
- `FORMAT([Date], "YYYY-MM")` — tarixi `2025-03` kimi mətnə çevirir. Aylıq trend qrafikində 24 ayı ardıcıl göstərmək üçün lazımdır.
- `IF(şərt, a, b)` — şərt doğrudursa `a`, deyilsə `b`. Burada şənbə (6) və bazar (7) → `Həftəsonu`.

Tapşırığın istədiyi sütunların hamısı var: il, rüb, ay (adı və nömrəsi), həftənin günü, həftəsonu əlaməti.

### Ayları təqvim sırası ilə sıralamaq (Sort by Column)
Bunu etməsən, Power BI ayları əlifba ilə düzəcək: Aprel, Avqust, Dekabr... Bu səhvdir.

☐ Solda **Table view** (cədvəl ikonu) → sağda `Tarix` cədvəli → `Ay` sütununun başlığına bas.
☐ Yuxarıda **Column tools → Sort by column → Ay nömrəsi**.
☐ Eynisini `Həftənin günü` üçün et: **Sort by column → Həftənin günü nömrəsi**.

`Rüb` (Q1…Q4) və `İl-Ay` (2024-01…) əlifba ilə də düz sıralanır, onlar üçün lazım deyil.

### Mark as Date Table
Bu, Power BI-a "rəsmi təqvim budur" deməkdir. Bundan sonra `SAMEPERIODLASTYEAR`, `TOTALYTD` kimi funksiyalar bu cədvəllə etibarlı işləyir.

☐ **Table view** → `Tarix` cədvəlini seç → **Table tools → Mark as date table**.
☐ Açılan pəncərədə **Date column = `Date`** seç. "Validated successfully" yazısı çıxmalıdır → **OK**.
(Yeni versiyalarda bu düymə açar kimi görünür: aç, sonra sütunu seç.)

### Avtomatik tarix cədvəllərini söndür
Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz təqvimimiz var, ona görə bu artıqdır və faylı böyüdür.
☐ **File → Options and settings → Options → CURRENT FILE → Data Load → Time intelligence → "Auto date/time"** işarəsini götür → OK.

### Tip yoxlaması
Əlaqə yalnız iki tərəf eyni tipdə olanda düz işləyir. `Satislar[Satış tarixi]` **Date** tipində olmalıdır (**Date/Time** yox). Power Query-də `Tarixi çevir` addımı onu `date` edir. Yoxlamaq üçün: Table view → `Satislar` → `Satış tarixi` sütununu seç → **Column tools → Data type** = `Date`.

---

## 3. İyerarxiyalar

**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni. Qrafikdə aşağı ox (**drill down**) düyməsi ilə bir səviyyə aşağı enmək olur: `PHONES AND GADGETS` → onun alt kateqoriyaları → ... → brend.

### 3.1. Kateqoriya iyerarxiyası (tapşırıq tələb edir)
**Kateqoriya 1 → Kateqoriya 2 → Kateqoriya 3 → Brend** (9 → 25 → 78 kateqoriya, 340 brend + `Brendsiz`).

☐ 1. Sağda **Data** panelində `Mehsullar` cədvəlini aç.
☐ 2. `Kateqoriya 1` sütununa sağ klik → **Create hierarchy**. `Kateqoriya 1 Hierarchy` adlı yeni element yaranır.
☐ 3. `Kateqoriya 2` sütununa sağ klik → **Add to hierarchy → Kateqoriya 1 Hierarchy**.
☐ 4. Eynisini `Kateqoriya 3`, sonra `Brend` üçün et (**məhz bu sıra ilə**).
☐ 5. `Kateqoriya 1 Hierarchy`-yə sağ klik → **Rename** → `Kateqoriya iyerarxiyası`.
☐ 6. İyerarxiyanı aç və sıranı yoxla: `Kateqoriya 1`, `Kateqoriya 2`, `Kateqoriya 3`, `Brend`. Sıra səhvdirsə, səviyyəni dartıb düz yerə qoy.

Necə işlədilir: məsələn, **Clustered bar chart** qur, **Y-axis**-ə `Kateqoriya iyerarxiyası`-nı, **X-axis**-ə `[Ümumi satış]` ölçüsünü at. Qrafikin üstündə aşağı ox düymələri çıxacaq. **"Drill down"** rejimini (tək aşağı ox) aç və bir zolağa bas: həmin kateqoriyanın içinə enəcəksən.

Bilmək lazım olanlar:
- Bir brend bir neçə `Kateqoriya 3`-də ola bilər (məs. `SAMSUNG` həm telefonlarda, həm televizorlarda). Bu normaldır: iyerarxiyada brend həmişə seçilmiş kateqoriyanın **içində** göstərilir.
- Ən yuxarı səviyyədə `(Blank)` sətri görünəcək (bağlanmayan 2 sətir, 69 AZN, bax bölmə 1).

### 3.2. Tarix iyerarxiyası (tövsiyə olunur)
☐ `Tarix` cədvəlində `İl` sütununa sağ klik → **Create hierarchy**.
☐ `Rüb`, `Ay`, `Date` sütunlarını bu sıra ilə **Add to hierarchy → İl Hierarchy** ilə əlavə et.
☐ **Rename** → `Tarix iyerarxiyası`.

---

## 4. `_Ölçülər` cədvəli
Bütün ölçüləri bir "qovluqda" saxlamaq üçün boş cədvəl yaradırıq. Tapşırıq bunu tələb edir.

☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.
☐ Sağda **Data** panelində `_Ölçülər` cədvəlini seç → **Home → New measure** (və ya **Table tools → New measure**). Formula çubuğu açılır, ölçünün kodunu yapışdır → Enter.
☐ Hər ölçü üçün təkrarla. Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
☐ İlk ölçü yarandıqdan sonra `_Ölçülər` cədvəlindəki boş `Column1` sütununa sağ klik → **Delete from model**. Cədvəl kalkulyator ikonu ilə siyahının ən yuxarısına keçir.
☐ Hər ölçünün formatını təyin et: ölçünü seç → **Measure tools → Format** sahəsinə bölmə 6-dakı format mətnini yaz (məs. `#,0.00 "AZN"`). Siyahıda yoxdursa, `Custom` seç və mətni yapışdır.
☐ (İstəyə görə) Ölçüləri qovluqlara yığ: Model view-da ölçünü seç → **Properties → Display folder** → qrup adını yaz (`1 Əsas`, `2 Zaman`, `3 Pay və reytinq`, `4 Endirim, qaytarma, mənfəət`, `5 Mağaza və yoxlama`).

---

## 5. DAX ölçüləri

Tapşırıq ən azı 10 ölçü istəyir: 8 məcburi + ən azı 2 öz seçimin. Bizdə **28** ölçü var:
- **9 məcburi** (8 tələb; MTD və YTD iki ayrı ölçüdür): 5.1, 5.2, 5.3, 5.6, 5.8, 5.9, 5.10, 5.11, 5.14;
- **19 əlavə** (bəziləri köməkçidir, yəni başqa ölçülər onlardan istifadə edir).

Hesablanmış sütun (calculated column) **yoxdur**, hamısı ölçüdür. Hər bölmədə `/` yox, `DIVIDE` var. `VAR / RETURN` 6 ölçüdə işlənib.

**"Ümumi satış" hansı rəqəmdir?** Mərhələ 2-dəki qərar: **`Xalis satış` sütununun cəmi** = brutto satış − bütün endirimlər. Mağazaya real daxil olan pul budur. Qaytarmalar mənfi rəqəm kimi cədvəldə qalır, ona görə cəm avtomatik "qaytarmalar çıxılmış" olur.

Kodu ölçü-ölçü, **5.1 → 5.28 sırası ilə** yapışdır. Sıra vacibdir: sonrakı ölçülər əvvəlkilərə istinad edir (`[Ümumi satış]` kimi).

### Qrup 1 — Əsas ölçülər

#### 5.1. Ümumi satış (məcburi)
```dax
Ümumi satış = SUM ( Satislar[Xalis satış] )
```
`SUM` — sütundakı bütün rəqəmləri toplayır. Qaytarmalar mənfi olduğu üçün avtomatik çıxılır.

#### 5.2. Satılan miqdar (məcburi)
```dax
Satılan miqdar = SUM ( Satislar[Miqdar] )
```
Satılan ədəd. Qaytarılan ədədlər (mənfi) çıxılıb.

#### 5.3. Əməliyyat sayı (məcburi)
```dax
Əməliyyat sayı = COUNTROWS ( Satislar )
```
`COUNTROWS` — cədvəldəki sətirləri sayır. Tapşırığın tərifi: "satış sətirlərinin sayı". Qaytarma sətirləri də daxildir (onlar da əməliyyatdır).

#### 5.4. Çek sayı (əlavə, köməkçi)
```dax
Çek sayı =
CALCULATE (
    DISTINCTCOUNT ( Satislar[Sənəd nömrəsi] ),
    Satislar[Qaytarma?] = "Xeyr"
)
```
- `DISTINCTCOUNT(sütun)` — sütundakı **fərqli** dəyərləri sayır. Bir çekdə 3 məhsul varsa, 3 sətir olur, amma çek nömrəsi birdir. Ona görə `DISTINCTCOUNT` çekləri düz sayır.
- `CALCULATE(ölçü, filtr)` — ölçünü **əlavə filtrlə** hesablayır. DAX-ın ən vacib funksiyasıdır. Burada: "yalnız satış (qaytarma olmayan) sətirlərindəki çekləri say".
- **Niyə qaytarmalar çıxılır?** Qaytarmanın öz sənədi var (adətən sonu `RT`: `BE-1012918643RT`). O, alış deyil. Datada 698 251 sənəd var: **672 495 satış çeki + 25 756 qaytarma sənədi**. Skript yoxlayıb: bu iki qrup bir-biri ilə kəsişmir.

#### 5.5. Satış (qaytarmasız) (əlavə, köməkçi)
```dax
Satış (qaytarmasız) = CALCULATE ( [Ümumi satış], Satislar[Qaytarma?] = "Xeyr" )
```
Qaytarmalar çıxılmadan, yalnız satılan malların xalis məbləği. `Orta çek` və `Qaytarma faizi` bu ölçüdən istifadə edir.

#### 5.6. Orta çek (məcburi) — `VAR / RETURN`
```dax
Orta çek =
VAR SatisMeblegi = [Satış (qaytarmasız)]
VAR Cekler = [Çek sayı]
RETURN
    DIVIDE ( SatisMeblegi, Cekler )
```
- `VAR ad = ...` aralıq nəticəni yadda saxlayır, `RETURN` son nəticəni qaytarır. Kod oxunaqlı olur və hər hissə bir dəfə hesablanır.
- `DIVIDE(a, b)` — `a / b` hesablayır. `b` sıfır və ya boş olanda xəta əvəzinə boş qaytarır. Ona görə hər bölmədə `DIVIDE` yazırıq.

**Orta çek tərifini niyə belə seçdik?** "Çek" = müştərinin kassada bir dəfə ödədiyi qəbz (`Sənəd nömrəsi`). Bir çekdə bir neçə məhsul (bir neçə sətir) ola bilər. Ona görə:

| Variant | Düstur | Nəticə | Qərar |
|---|---|---|---|
| **A. Unikal satış çekinə bölmək** | satış (qaytarmasız) / satış çeki sayı | **574,49 AZN** | **Seçildi** — `Orta çek` (5.6). "Müştəri bir alışda orta neçə manat xərcləyir?" sualına düz cavabdır |
| B. Tapşırığın hərfi düsturu | `[Ümumi satış]` / `[Əməliyyat sayı]` (sətir sayı) | 328,84 AZN | Ayrıca ölçü kimi saxlanılır — `Orta çek (sətir üzrə)` (5.7). Əslində "bir sətrin (bir məhsul mövqeyinin) orta məbləği"dir |
| C. Bütün sənədlərə bölmək | `[Ümumi satış]` / 698 251 | 531,53 AZN | Seçilmədi: qaytarma sənədini "çek" kimi sayır, həm də qaytarmanı məbləğdən çıxır — iki dəfə cəzalandırır |

Təqdimatda belə de: "Tapşırıqda orta çek sətir sayına bölünür (328,84 AZN). Mən hər iki variantı hesabladım. Bir çekdə orta hesabla 1,6 sətir (məhsul) var, ona görə real orta çek 574,49 AZN-dir."

#### 5.7. Orta çek (sətir üzrə) (əlavə — tapşırığın hərfi düsturu)
```dax
Orta çek (sətir üzrə) = DIVIDE ( [Ümumi satış], [Əməliyyat sayı] )
```
Tapşırıqdakı tərif: Ümumi satış / Əməliyyat sayı. Bir satış sətrinin orta xalis məbləği.

### Qrup 2 — Zaman ölçüləri
Bu ölçülər yalnız `Tarix` cədvəli **Mark as date table** edildikdən sonra etibarlı işləyir.

#### 5.8. Keçən ilin satışı (məcburi)
```dax
Keçən ilin satışı = CALCULATE ( [Ümumi satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )
```
`SAMEPERIODLASTYEAR(tarix sütunu)` — seçilmiş tarixləri **bir il geri** çəkir. 2025-in Mart ayı seçiləndə 2024-ün Mart ayının tarixlərini qaytarır, `CALCULATE` isə həmin tarixlər üzrə satışı hesablayır.

#### 5.9. YoY artım % (məcburi) — `VAR / RETURN`
**YoY (year over year)** = bu ilin keçən ilə nisbətən dəyişməsi.
```dax
YoY artım % =
VAR BuIl = [Ümumi satış]
VAR KecenIl = [Keçən ilin satışı]
RETURN
    IF (
        HASONEVALUE ( Tarix[İl] ),
        DIVIDE ( BuIl - KecenIl, KecenIl )
    )
```
- `HASONEVALUE(sütun)` — həmin yerdə sütunun **tək bir** dəyəri varsa `TRUE` qaytarır. Burada: "yalnız bir il görünürsə hesabla". Filtrsiz kartda (2024 + 2025 birlikdə) YoY mənasızdır, ona görə boş qalır. Ay səviyyəsində də işləyir (bir ay = bir il).
- 2024 üçün `KecenIl` boşdur (2023 datası yoxdur), `DIVIDE` boş qaytarır. Bu düzdür.
- **Dashboard-da:** KPI kartının yanına `Tarix[İl]` slicer-i (filtr düyməsi) qoy və 2025 seç → **19,8%**.

#### 5.10. Satış MTD (məcburi)
```dax
Satış MTD = TOTALMTD ( [Ümumi satış], Tarix[Date] )
```
`TOTALMTD(ölçü, tarix sütunu)` — **MTD (month to date)**: ayın 1-indən seçilmiş günə qədər yığılan cəm. Ay sətrində ayın tam satışını, gün sətrində isə ayın əvvəlindən həmin günə qədər cəmi göstərir. Filtr yoxdursa, son tarix (2025-12-31) götürülür, yəni 2025 Dekabrın satışı çıxır.

#### 5.11. Satış YTD (məcburi)
```dax
Satış YTD = TOTALYTD ( [Ümumi satış], Tarix[Date] )
```
`TOTALYTD` — **YTD (year to date)**: ilin 1 yanvarından seçilmiş tarixə qədər yığılan cəm. Aylıq qrafikdə hər ay əvvəlki ayların üstünə gələn "pilləkən" xətti çəkir. Hər ilin 1 yanvarında sıfırdan başlayır.

#### 5.12. Keçən ayın satışı (əlavə, köməkçi)
```dax
Keçən ayın satışı = CALCULATE ( [Ümumi satış], DATEADD ( Tarix[Date], -1, MONTH ) )
```
`DATEADD(tarix sütunu, -1, MONTH)` — seçilmiş tarixləri 1 ay geri çəkir. Mart seçiləndə Fevralın tarixlərini qaytarır.

#### 5.13. MoM artım % (əlavə — tapşırığın təklifi)
**MoM (month over month)** = bu ayın keçən aya nisbətən dəyişməsi.
```dax
MoM artım % =
VAR BuAy = [Ümumi satış]
VAR KecenAy = [Keçən ayın satışı]
RETURN
    IF ( HASONEVALUE ( Tarix[İl-Ay] ), DIVIDE ( BuAy - KecenAy, KecenAy ) )
```
Yalnız bir ay görünəndə hesablanır. Kartda və cəm sətrində boş qalır.

### Qrup 3 — Pay və reytinq

#### 5.14. Pay % (məcburi)
```dax
Pay % =
DIVIDE (
    [Ümumi satış],
    CALCULATE ( [Ümumi satış], ALLSELECTED ( Magazalar ), ALLSELECTED ( Mehsullar ) )
)
```
- `ALL(cədvəl)` — cədvəldəki **bütün** filtrləri ləğv edir ("hamısı"), slicer-lər də daxil.
- `ALLSELECTED(cədvəl)` — vizualın öz sətir filtrini ləğv edir, amma **slicer-də seçilənləri saxlayır**. Nəticə: "bu mağaza (və ya kateqoriya) ekranda görünən cəmin neçə faizidir".
- Bir ölçü həm mağaza, həm kateqoriya vizualında işləyir, çünki həm `Magazalar`, həm `Mehsullar` filtri götürülür. Məsələn, şəhər slicer-ində `Bakı` seçsən, hər Bakı mağazasının payı **Bakının cəminə** görə hesablanır.
- Tarix filtri saxlanılır: 2025 seçsən, pay 2025-in cəminə görədir.
- `ALL` niyə seçilmədi: `ALL` ilə slicer-də `Bakı` seçəndə pay bütün şirkətə görə hesablanardı və cəm 100% olmazdı. Bu, yeni başlayan üçün çaşdırıcıdır.

#### 5.15. Mağaza reytinqi (əlavə)
```dax
Mağaza reytinqi =
IF (
    HASONEVALUE ( Magazalar[Mağaza adı] ),
    RANKX ( ALLSELECTED ( Magazalar[Mağaza adı] ), [Ümumi satış] )
)
```
`RANKX(siyahı, ölçü)` — siyahıdakı hər elementə ölçüyə görə sıra nömrəsi verir (1 = ən böyük). Mağaza cədvəlində "neçənci yerdədir" sütunu üçündür. Kartda və cəm sətrində boş qalır. (Skript yoxlayıb: 35 mağaza adı unikaldır, ilk 6 mağazada bərabər satış yoxdur.)

#### 5.16. Top 10 brend satışı (əlavə) — `VAR / RETURN`
```dax
Top 10 brend satışı =
VAR RealBrendler =
    FILTER (
        ALL ( Mehsullar[Brend] ),
        Mehsullar[Brend] <> "Brendsiz" && NOT ISBLANK ( Mehsullar[Brend] )
    )
VAR Top10 = TOPN ( 10, RealBrendler, [Ümumi satış] )
RETURN
    CALCULATE ( [Ümumi satış], Top10 )
```
- `ALL(Mehsullar[Brend])` — bütün brendlərin siyahısı (brend filtri götürülür).
- `FILTER(siyahı, şərt)` — siyahıdan yalnız şərtə uyğun olanları saxlayır. Burada `Brendsiz` qrupu və boş (`(Blank)`) çıxarılır. **Niyə:** `Brendsiz` (494 məhsul, 7,5 mln AZN) real brend deyil, amma satışa görə **8-ci yerdədir**. Çıxarmasaq, "top 10 brend" siyahısına düşərdi.
- `ISBLANK(...)` — dəyər boşdursa `TRUE`. `NOT` — əksinə çevirir.
- `TOPN(10, siyahı, ölçü)` — siyahıdan ölçüsü ən böyük 10 elementi seçir. `CALCULATE` yalnız onların satışını toplayır.
- Kateqoriya slicer-i seçilsə, top 10 həmin kateqoriyanın içində yenidən seçilir.

#### 5.17. Top 10 brend payı % (əlavə — 5-ci sual üçün)
```dax
Top 10 brend payı % = DIVIDE ( [Top 10 brend satışı], [Ümumi satış] )
```
Ən çox satan 10 brend ümumi satışın neçə faizini verir. **Kart üçündür** (brend cədvəlində sətir-sətir mənası yoxdur).

### Qrup 4 — Endirim, qaytarma, mənfəət

#### 5.18. Brutto satış (əlavə)
```dax
Brutto satış = SUM ( Satislar[Brutto satış] )
```
Endirimdən **əvvəlki** məbləğ.

#### 5.19. Endirim məbləği (əlavə)
```dax
Endirim məbləği = SUM ( Satislar[Endirim] )
```
6 endirim sütununun cəmi (Mərhələ 2-də bir sütuna yığılıb). Brutto − Endirim = Ümumi satış.

#### 5.20. Endirim faizi (əlavə)
```dax
Endirim faizi = DIVIDE ( [Endirim məbləği], [Brutto satış] )
```
Brutto qiymətin orta neçə faizi endirim kimi verilib.

#### 5.21. Qaytarma məbləği (əlavə)
```dax
Qaytarma məbləği = CALCULATE ( [Ümumi satış], Satislar[Qaytarma?] = "Bəli" )
```
Qaytarılan malların xalis məbləği. **Mənfi** rəqəmdir (pul geri verilib).

#### 5.22. Qaytarma faizi (əlavə) — `VAR / RETURN`
```dax
Qaytarma faizi =
VAR Qaytarilan = - [Qaytarma məbləği]
VAR Satilan = [Satış (qaytarmasız)]
RETURN
    DIVIDE ( Qaytarilan, Satilan )
```
Satılan malların neçə faizi (məbləğcə) geri qaytarılıb. `-` işarəsi mənfi qaytarma məbləğini müsbət edir.

#### 5.23. Mənfəət (əlavə)
```dax
Mənfəət = [Ümumi satış] - SUM ( Satislar[Maya dəyəri] )
```
Xalis satış − maya dəyəri (malın şirkətə alış qiyməti). `Maya dəyəri` sətrin **cəmidir** (miqdar artıq vurulub): məs. 5 ədəd, brutto 15 AZN, maya 10 AZN.

> **Ehtiyatla işlət.** Skript tapıb: 85 235 satış sətrində (7,8%) `Maya dəyəri = 0`, həmçinin 33 563 qaytarmanın 17 079-unda maya 0-dır (qalanında mənfidir). Maya dəyəri 0 olan satış bütün məbləği ilə "mənfəət" sayılır. Ona görə bu rəqəm **təxminidir** (çox güman real mənfəətdən yüksəkdir). Təqdimatda belə de: "maya dəyəri bəzi sətirlərdə yoxdur, ona görə mənfəət təxminidir."

#### 5.24. Marja % (əlavə)
```dax
Marja % = DIVIDE ( [Mənfəət], [Ümumi satış] )
```
Hər 100 AZN satışdan neçə AZN mənfəət qalır. Eyni ehtiyat qeydi keçərlidir.

### Qrup 5 — Mağaza və yoxlama ölçüləri

#### 5.25. Aktiv mağaza sayı (əlavə — tapşırığın təklifi)
```dax
Aktiv mağaza sayı = DISTINCTCOUNT ( Satislar[Mağaza kodu] )
```
Seçilmiş dövrdə ən azı bir satışı olan mağazaların sayı. 2024-də **31**, 2025-də **35** mağaza aktivdir. Yəni 4 mağaza 2025-də açılıb (və ya 2024-də satış yazmayıb).

#### 5.26. Mağaza başına orta satış (əlavə — tapşırığın təklifi)
```dax
Mağaza başına orta satış = DIVIDE ( [Ümumi satış], [Aktiv mağaza sayı] )
```
Bir aktiv mağazanın orta satışı. Format və şəhər müqayisəsi üçün yaxşıdır (Standart vs Ekspress).

#### 5.27. Bağlanmayan sətir (əlavə — 6-cı sual üçün) — `VAR / RETURN`
```dax
Bağlanmayan sətir =
VAR Baglanmayan =
    FILTER (
        Satislar,
        ISBLANK ( RELATED ( Mehsullar[Məhsul kodu] ) )
            || ISBLANK ( RELATED ( Magazalar[Mağaza kodu] ) )
    )
RETURN
    COUNTROWS ( Baglanmayan ) + 0
```
- `RELATED(sütun)` — fakt sətrindən əlaqə ilə kataloqa "baxır" və oradakı dəyəri gətirir (Excel-dəki VLOOKUP kimi). Kod kataloqda tapılmasa, boş qaytarır.
- `||` — "və ya". Sətir ya məhsula, ya mağazaya bağlanmırsa sayılır.
- `+ 0` — heç nə tapılmasa kartda boş yox, `0` görünsün.

#### 5.28. Bağlanmayan məbləğ (əlavə — 6-cı sual üçün)
```dax
Bağlanmayan məbləğ =
SUMX (
    FILTER (
        Satislar,
        ISBLANK ( RELATED ( Mehsullar[Məhsul kodu] ) )
            || ISBLANK ( RELATED ( Magazalar[Mağaza kodu] ) )
    ),
    Satislar[Xalis satış]
) + 0
```
`SUMX(cədvəl, ifadə)` — cədvəlin hər sətri üçün ifadəni hesablayıb toplayır. Burada: yalnız bağlanmayan sətirlərin xalis satışı.

---

## 6. Ölçülər cədvəli və cavab açarı

**"Power BI kartında bu rəqəmi görməlisən"** — **Card** vizualına ölçünü at, heç bir filtr/slicer seçmə. Rəqəmlər `scripts/03_model.py`-nin çıxışıdır.

Kart rəqəmi `371.14M` kimi qısa göstərirsə: vizualı seç → **Format → Visual → Callout value → Display units = None**. Ondalıq ayırıcı (vergül və ya nöqtə) Windows-un dil ayarından asılıdır, rəqəm eynidir.

| # | Ölçü | DAX (qısa) | Format | Nə göstərir | Gözlənilən rəqəm (filtrsiz kart) |
|---|---|---|---|---|---|
| 5.1 | Ümumi satış | `SUM ( Satislar[Xalis satış] )` | `#,0.00 "AZN"` | Endirim və qaytarmadan sonra xalis satış | **371 141 404,62 AZN** |
| 5.2 | Satılan miqdar | `SUM ( Satislar[Miqdar] )` | `#,0` | Satılan ədəd (qaytarma çıxılmış) | **1 079 516** |
| 5.3 | Əməliyyat sayı | `COUNTROWS ( Satislar )` | `#,0` | Satış + qaytarma sətirlərinin sayı | **1 128 636** |
| 5.4 | Çek sayı | `CALCULATE ( DISTINCTCOUNT ( [Sənəd nömrəsi] ), …"Xeyr" )` | `#,0` | Neçə unikal satış çeki var | **672 495** |
| 5.5 | Satış (qaytarmasız) | `CALCULATE ( [Ümumi satış], …"Xeyr" )` | `#,0.00 "AZN"` | Qaytarmalar çıxılmadan satış | **386 339 603,52 AZN** |
| 5.6 | Orta çek | `VAR … DIVIDE ( SatisMeblegi, Cekler )` | `#,0.00 "AZN"` | Bir alış çekinin orta məbləği | **574,49 AZN** |
| 5.7 | Orta çek (sətir üzrə) | `DIVIDE ( [Ümumi satış], [Əməliyyat sayı] )` | `#,0.00 "AZN"` | Bir satış sətrinin orta məbləği (tapşırığın düsturu) | **328,84 AZN** |
| 5.8 | Keçən ilin satışı | `CALCULATE ( [Ümumi satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )` | `#,0.00 "AZN"` | Eyni dövrün bir il əvvəlki satışı | **168 881 853,00 AZN**\* |
| 5.9 | YoY artım % | `VAR … IF ( HASONEVALUE ( Tarix[İl] ), DIVIDE (…) )` | `0.0%` | Satış keçən ilə nisbətən neçə % dəyişib | Kartda **boş** (düzdür). İl = 2025 seçiləndə **19,8%** (dəqiq 19,76%) |
| 5.10 | Satış MTD | `TOTALMTD ( [Ümumi satış], Tarix[Date] )` | `#,0.00 "AZN"` | Ayın əvvəlindən bu günə satış | **22 313 055,62 AZN** (2025 Dekabr)\* |
| 5.11 | Satış YTD | `TOTALYTD ( [Ümumi satış], Tarix[Date] )` | `#,0.00 "AZN"` | İlin əvvəlindən bu günə satış | **202 259 551,62 AZN** (bütün 2025)\* |
| 5.12 | Keçən ayın satışı | `CALCULATE ( [Ümumi satış], DATEADD ( Tarix[Date], -1, MONTH ) )` | `#,0.00 "AZN"` | Əvvəlki ayın satışı (MoM üçün) | 348 828 349,00 AZN\* (kartda mənasızdır) |
| 5.13 | MoM artım % | `VAR … IF ( HASONEVALUE ( Tarix[İl-Ay] ), DIVIDE (…) )` | `0.0%` | Satış keçən aya nisbətən neçə % dəyişib | Kartda **boş** (düzdür). Ay üzrə: 7.2 |
| 5.14 | Pay % | `DIVIDE ( [Ümumi satış], CALCULATE ( …, ALLSELECTED ( Magazalar ), ALLSELECTED ( Mehsullar ) ) )` | `0.0%` | Mağaza/kateqoriyanın görünən cəmdəki payı | **100,0%**. Mağaza və kateqoriya üzrə: 7.3–7.5 |
| 5.15 | Mağaza reytinqi | `IF ( HASONEVALUE (…), RANKX ( ALLSELECTED ( Magazalar[Mağaza adı] ), [Ümumi satış] ) )` | `0` | Mağazanın satışa görə yeri | Kartda **boş**. Mağaza üzrə: 7.3 |
| 5.16 | Top 10 brend satışı | `VAR … TOPN ( 10, RealBrendler, [Ümumi satış] ) …` | `#,0.00 "AZN"` | Ən çox satan 10 brendin satışı | **297 387 350,56 AZN** |
| 5.17 | Top 10 brend payı % | `DIVIDE ( [Top 10 brend satışı], [Ümumi satış] )` | `0.0%` | Top 10 brendin ümumi satışdakı payı | **80,1%** (dəqiq 80,13%) |
| 5.18 | Brutto satış | `SUM ( Satislar[Brutto satış] )` | `#,0.00 "AZN"` | Endirimdən əvvəlki satış | **403 609 132,00 AZN** |
| 5.19 | Endirim məbləği | `SUM ( Satislar[Endirim] )` | `#,0.00 "AZN"` | Verilən endirimlərin cəmi | **32 467 727,38 AZN** |
| 5.20 | Endirim faizi | `DIVIDE ( [Endirim məbləği], [Brutto satış] )` | `0.0%` | Brutto qiymətin neçə %-i endirimdir | **8,0%** (dəqiq 8,04%) |
| 5.21 | Qaytarma məbləği | `CALCULATE ( [Ümumi satış], …"Bəli" )` | `#,0.00 "AZN"` | Geri qaytarılan malların məbləği (mənfi) | **−15 198 198,90 AZN** |
| 5.22 | Qaytarma faizi | `VAR … DIVIDE ( Qaytarilan, Satilan )` | `0.0%` | Satışın neçə %-i geri qaytarılıb | **3,9%** (dəqiq 3,93%) |
| 5.23 | Mənfəət | `[Ümumi satış] - SUM ( Satislar[Maya dəyəri] )` | `#,0.00 "AZN"` | Satış − maya dəyəri (təxmini) | **93 994 227,25 AZN** |
| 5.24 | Marja % | `DIVIDE ( [Mənfəət], [Ümumi satış] )` | `0.0%` | Satışın neçə %-i mənfəətdir (təxmini) | **25,3%** (dəqiq 25,33%) |
| 5.25 | Aktiv mağaza sayı | `DISTINCTCOUNT ( Satislar[Mağaza kodu] )` | `#,0` | Satışı olan mağaza sayı | **35** |
| 5.26 | Mağaza başına orta satış | `DIVIDE ( [Ümumi satış], [Aktiv mağaza sayı] )` | `#,0.00 "AZN"` | Bir mağazanın orta satışı | **10 604 040,13 AZN** (2 il üçün) |
| 5.27 | Bağlanmayan sətir | `VAR … COUNTROWS ( Baglanmayan ) + 0` | `#,0` | Mağazaya/məhsula bağlanmayan satış sətri | **2** |
| 5.28 | Bağlanmayan məbləğ | `SUMX ( FILTER (…), Satislar[Xalis satış] ) + 0` | `#,0.00 "AZN"` | Bağlanmayan sətirlərin məbləği | **69,00 AZN** |

\* **Filtrsiz kartdakı zaman ölçüləri** (`Tarix` cədvəli 2024-01-01 — 2025-12-31):
- `Keçən ilin satışı` bütün dövrü bir il geri çəkir (2023–2024). 2023 `Tarix`-də yoxdur, ona görə yalnız 2024 qalır = 2024-ün cəmi.
- `Satış MTD` və `Satış YTD` son tarixi (2025-12-31) götürür: MTD = 2025 Dekabr, YTD = bütün 2025.
- `Keçən ayın satışı` bütün dövrü 1 ay geri çəkir: 2025 Dekabr düşür, qalanı = 371 141 404,62 − 22 313 055,62.

Bu rəqəmlər yalnız yoxlama üçündür. Dashboard-da zaman ölçülərini il/ay slicer-i və ya ay oxu ilə işlət.

---

## 7. Cavab açarı — kəsiklər üzrə

### 7.1. İllər üzrə — Table vizualı: sətirdə `Tarix[İl]`

| Ölçü | 2024 | 2025 | Cəm sətri |
|---|---|---|---|
| Ümumi satış (AZN) | 168 881 853,00 | 202 259 551,62 | 371 141 404,62 |
| Satılan miqdar | 497 897 | 581 619 | 1 079 516 |
| Əməliyyat sayı | 521 177 | 607 459 | 1 128 636 |
| Çek sayı | 311 595 | 360 900 | 672 495 |
| Orta çek (AZN) | 565,32 | 582,40 | 574,49 |
| Orta çek (sətir üzrə) (AZN) | 324,04 | 332,96 | 328,84 |
| Keçən ilin satışı (AZN) | *(boş)* | 168 881 853,00 | 168 881 853,00 |
| YoY artım % | *(boş)* | **19,8%** | *(boş)* |
| Satış YTD (AZN) | 168 881 853,00 | 202 259 551,62 | 202 259 551,62 |
| Satış MTD (AZN) — ilin Dekabrı | 12 940 094,00 | 22 313 055,62 | 22 313 055,62 |
| Brutto satış (AZN) | 181 842 351,00 | 221 766 781,00 | 403 609 132,00 |
| Endirim məbləği (AZN) | 12 960 498,00 | 19 507 229,38 | 32 467 727,38 |
| Endirim faizi | 7,1% | 8,8% | 8,0% |
| Qaytarma məbləği (AZN) | −7 269 001,00 | −7 929 197,90 | −15 198 198,90 |
| Qaytarma faizi | 4,1% | 3,8% | 3,9% |
| Mənfəət (AZN, təxmini) | 42 028 395,59 | 51 965 831,65 | 93 994 227,25 |
| Marja % | 24,9% | 25,7% | 25,3% |
| Aktiv mağaza sayı | 31 | 35 | 35 |
| Mağaza başına orta satış (AZN) | 5 447 801,71 | 5 778 844,33 | 10 604 040,13 |

Diqqət: cəm sətrində `Çek sayı` 672 495-dir = 311 595 + 360 900. Bu, təsadüf deyil: çek nömrəsi bir günə və bir mağazaya aiddir, iki ilə bölünmür (skript yoxlayıb).

### 7.2. Aylar üzrə — Table vizualı: sətirdə `Tarix[İl-Ay]` (və ya `Tarix iyerarxiyası`)

| İl-Ay | Ay | Ümumi satış (AZN) | Keçən ayın satışı (AZN) | MoM artım % | Keçən ilin satışı (AZN) | YoY artım % | Satış YTD (AZN) | Satılan miqdar | Çek sayı | Orta çek (AZN) |
|---|---|---|---|---|---|---|---|---|---|---|
| 2024-01 | Yanvar | 16 302 588,00 | *(boş)* | *(boş)* | *(boş)* | *(boş)* | 16 302 588,00 | 45 199 | 28 290 | 600,89 |
| 2024-02 | Fevral | 13 908 394,00 | 16 302 588,00 | −14,7% | *(boş)* | *(boş)* | 30 210 982,00 | 44 446 | 26 107 | 550,46 |
| 2024-03 | Mart | 17 772 312,00 | 13 908 394,00 | +27,8% | *(boş)* | *(boş)* | 47 983 294,00 | 53 849 | 31 598 | 581,84 |
| 2024-04 | Aprel | 5 050 089,00 | 17 772 312,00 | −71,6% | *(boş)* | *(boş)* | 53 033 383,00 | 18 598 | 12 297 | 434,58 |
| 2024-05 | May | 18 093 550,00 | 5 050 089,00 | +258,3% | *(boş)* | *(boş)* | 71 126 933,00 | 57 673 | 35 896 | 524,44 |
| 2024-06 | İyun | 11 418 309,00 | 18 093 550,00 | −36,9% | *(boş)* | *(boş)* | 82 545 242,00 | 27 619 | 19 200 | 624,40 |
| 2024-07 | İyul | 6 190 383,00 | 11 418 309,00 | −45,8% | *(boş)* | *(boş)* | 88 735 625,00 | 13 991 | 11 281 | 600,30 |
| 2024-08 | Avqust | 18 239 907,00 | 6 190 383,00 | +194,6% | *(boş)* | *(boş)* | 106 975 532,00 | 48 629 | 31 282 | 611,31 |
| 2024-09 | Sentyabr | 19 224 827,00 | 18 239 907,00 | +5,4% | *(boş)* | *(boş)* | 126 200 359,00 | 53 414 | 33 372 | 598,84 |
| 2024-10 | Oktyabr | 13 621 899,00 | 19 224 827,00 | −29,1% | *(boş)* | *(boş)* | 139 822 258,00 | 44 177 | 26 729 | 532,77 |
| 2024-11 | Noyabr | 16 119 501,00 | 13 621 899,00 | +18,3% | *(boş)* | *(boş)* | 155 941 759,00 | 54 608 | 31 121 | 536,55 |
| 2024-12 | Dekabr | 12 940 094,00 | 16 119 501,00 | −19,7% | *(boş)* | *(boş)* | 168 881 853,00 | 35 694 | 24 422 | 549,51 |
| 2025-01 | Yanvar | 10 392 197,00 | 12 940 094,00 | −19,7% | 16 302 588,00 | −36,3% | 10 392 197,00 | 28 813 | 20 762 | 519,32 |
| 2025-02 | Fevral | 13 639 154,00 | 10 392 197,00 | +31,2% | 13 908 394,00 | −1,9% | 24 031 351,00 | 41 026 | 26 272 | 539,39 |
| 2025-03 | Mart | 18 903 932,00 | 13 639 154,00 | +38,6% | 17 772 312,00 | +6,4% | 42 935 283,00 | 59 344 | 36 664 | 531,52 |
| 2025-04 | Aprel | 13 837 847,00 | 18 903 932,00 | −26,8% | 5 050 089,00 | +174,0% | 56 773 130,00 | 39 997 | 25 559 | 562,35 |
| 2025-05 | May | 17 274 654,00 | 13 837 847,00 | +24,8% | 18 093 550,00 | −4,5% | 74 047 784,00 | 47 358 | 29 571 | 608,24 |
| 2025-06 | İyun | 17 208 175,00 | 17 274 654,00 | −0,4% | 11 418 309,00 | +50,7% | 91 255 959,00 | 44 455 | 28 022 | 640,21 |
| 2025-07 | İyul | 17 519 795,00 | 17 208 175,00 | +1,8% | 6 190 383,00 | +183,0% | 108 775 754,00 | 48 239 | 29 095 | 629,55 |
| 2025-08 | Avqust | 14 903 145,00 | 17 519 795,00 | −14,9% | 18 239 907,00 | −18,3% | 123 678 899,00 | 40 610 | 26 379 | 588,51 |
| 2025-09 | Sentyabr | 14 838 449,00 | 14 903 145,00 | −0,4% | 19 224 827,00 | −22,8% | 138 517 348,00 | 44 967 | 27 651 | 559,72 |
| 2025-10 | Oktyabr | 18 585 901,00 | 14 838 449,00 | +25,3% | 13 621 899,00 | +36,4% | 157 103 249,00 | 55 316 | 32 281 | 597,93 |
| 2025-11 | Noyabr | 22 843 247,00 | 18 585 901,00 | +22,9% | 16 119 501,00 | +41,7% | 179 946 496,00 | 69 262 | 39 764 | 594,10 |
| 2025-12 | Dekabr | 22 313 055,62 | 22 843 247,00 | −2,3% | 12 940 094,00 | +72,4% | 202 259 551,62 | 62 232 | 38 880 | 596,84 |

Ay səviyyəsində `Satış MTD` = həmin ayın `Ümumi satış`-ı. Skript yoxlayır: 24 ayın cəmi ümumi satışa, 2025 Dekabrın YTD-si 2025-in cəminə bərabərdir.

> **4-cü mərhələ üçün ipucu (analiz edilməyib, yalnız qeyd):** 2024 Aprel (5,05 mln) və İyul (6,19 mln) qonşu aylardan 2–3 dəfə aşağıdır. Ona görə 2025 Aprel və İyulun YoY-u +174% və +183% çıxır. Bu, real düşüş də ola bilər, datanın natamam olması da. `insight-analyst` yoxlamalıdır (məs. həmin aylarda neçə mağaza satış yazıb).

### 7.3. Mağazalar — Table: `Magazalar[Mağaza adı]`, `[Ümumi satış]`, `[Pay %]`, `[Mağaza reytinqi]` (1-ci sual)

| Mağaza reytinqi | Mağaza adı | Ümumi satış (AZN) | Pay % |
|---|---|---|---|
| 1 | Nərimanov Mağazası | 75 037 967,12 | 20,2% |
| 2 | Azadlıq Mağazası | 65 890 181,45 | 17,8% |
| 3 | İnşaatçılar Mağazası | 41 875 100,02 | 11,3% |
| 4 | Online Satış Mağazası | 29 943 142,85 | 8,1% |
| 5 | Əhmədli Mağazası | 20 218 765,15 | 5,4% |
| | **Top 5 cəmi** | | **62,8%** |

Ən az satan mağaza: `Ekspress Arazmarket Tbilisi` — 45 005,00 AZN (35-ci yer).

### 7.4. Format üzrə — Table: `Magazalar[Format]`, `[Ümumi satış]`, `[Pay %]`

| Format | Ümumi satış (AZN) | Pay % |
|---|---|---|
| Standart | 340 708 456,77 | 91,8% |
| Onlayn | 29 943 142,85 | 8,1% |
| Ekspress | 489 805,00 | 0,1% |

### 7.5. Kateqoriya 1 üzrə — Table: `Kateqoriya iyerarxiyası` (yuxarı səviyyə), `[Ümumi satış]`, `[Pay %]`

| Kateqoriya 1 | Ümumi satış (AZN) | Pay % |
|---|---|---|
| PHONES AND GADGETS | 131 963 299,52 | 35,6% |
| HOME APPLIANCES | 108 620 140,11 | 29,3% |
| TV AND AV | 50 303 679,85 | 13,6% |
| SMALL HOME APPLIANCES | 38 010 793,72 | 10,2% |
| IT | 21 140 697,75 | 5,7% |
| SERVICE SALES | 7 428 763,95 | 2,0% |
| HOME CATEGORY | 5 842 814,85 | 1,6% |
| ACCESSORIES | 5 213 586,77 | 1,4% |
| GAMING AND ENTERTAINMENT | 2 617 559,10 | 0,7% |
| (Blank) | 69,00 | 0,0% |

### 7.6. Top 10 brend — Table: `Mehsullar[Brend]`, `[Ümumi satış]`, Filters → Brend → **Top N = 10** by `Ümumi satış` (5-ci sual)
Vizualda `Brendsiz` 8-ci yerdə görünəcək. Onu vizualın Filters panelində `Brend` → **is not** `Brendsiz` ilə çıxar. `Top 10 brend satışı` ölçüsü bunu özü edir.

| # | Brend | Ümumi satış (AZN) | Ümumi satışdakı pay |
|---|---|---|---|
| 1 | SAMSUNG | 122 578 960,77 | 33,0% |
| 2 | BOSCH | 37 870 257,91 | 10,2% |
| 3 | LG | 31 399 621,30 | 8,5% |
| 4 | APPLE | 30 570 833,15 | 8,2% |
| 5 | XIAOMI | 29 694 190,45 | 8,0% |
| 6 | HUAWEI | 12 869 989,00 | 3,5% |
| 7 | TEFAL | 12 182 890,70 | 3,3% |
| 8 | INDESIT | 7 407 746,73 | 2,0% |
| 9 | SONY | 6 905 786,10 | 1,9% |
| 10 | LENOVO | 5 907 074,45 | 1,6% |
| | **Cəmi** (`Top 10 brend satışı`) | **297 387 350,56** | **80,1%** |

İl üzrə `Top 10 brend payı %`: 2024 → **81,3%**, 2025 → **80,1%** (hər il top 10 yenidən seçilir).

---

## 8. Gizlədiləcək sütunlar və "Don't summarize"

**Niyə gizlədirik:** hesabat qurarkən sağdakı siyahıda yalnız lazım olanlar görünsün. Ən vacib səbəb: `Xalis satış` sütununu vizuala birbaşa atsan, Power BI onu özü toplayır və hər şey düz görünür, amma `Miqdar`, `Maya dəyəri` kimi sütunlarda "Average", "Count" seçmək asandır və səhv rəqəm verir. Ölçülər həmişə düzgün düsturu işlədir.

Necə: **Model view**-da (və ya sağdakı **Data** panelində) sütuna sağ klik → **Hide in report view**. Sütun modeldə qalır, əlaqələr və ölçülər işləməyə davam edir.

| Cədvəl | Gizlət | Niyə |
|---|---|---|
| Satislar | `Mağaza kodu`, `Məhsul kodu`, `Satış tarixi` | Açar (əlaqə) sütunlarıdır. Vizualda kataloqdakı sütunları işlət: `Magazalar[Mağaza kodu]`, `Mehsullar[Məhsul kodu]`, `Tarix[Date]`. Fakt tərəfini işlətsən, `(Blank)` sətri və slicer-lərin sinxronu pozula bilər |
| Satislar | `İnvoys nömrəsi`, `Sənəd nömrəsi`, `Müştəri kodu` | Texniki sütunlardır. Çek sayı üçün `[Çek sayı]` ölçüsü var |
| Satislar | `Brutto satış`, `Endirim`, `Xalis satış`, `Miqdar`, `Maya dəyəri` | Onların əvəzinə ölçülər var (`Brutto satış`, `Endirim məbləği`, `Ümumi satış`, `Satılan miqdar`, `Mənfəət`) |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` | Yalnız sıralama üçündür (Sort by column) |

**Görünən qalır:** `Satislar[Ödəmə tipi]`, `[Ödəmə tip əsas]`, `[Qaytarma?]`; bütün `Magazalar` sütunları (`Mağaza kodu`, `Mağaza adı`, `Şəhər`, `Format`); bütün `Mehsullar` sütunları (məhsul adı yoxdur, ona görə `Məhsul kodu` məhsulun "adı"dır — Top 10 məhsul vizualında lazımdır) və `Kateqoriya iyerarxiyası`; `Tarix`-in qalan sütunları.

**Don't summarize:** `Tarix[İl]` rəqəmdir, Power BI onu vizualda özü toplayır (2024 + 2025 = 4049 kimi mənasız rəqəm). Sütunu seç → **Column tools → Summarization → Don't summarize**.

**Ölçü cədvəli (Satislar) üçün kiçik qayda:** `Satislar[Qaytarma?]` ilə vizualı süzsən (məs. slicer-də `Bəli`), `Çek sayı`, `Orta çek`, `Satış (qaytarmasız)` öz `"Xeyr"` filtrini tətbiq etdiyi üçün **slicer-i görməzdən gələcək**. Bu ölçüləri qaytarma vizuallarında işlətmə.

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Cədvəllər | 4 + 1: `Satislar` (1 128 636), `Magazalar` (35), `Mehsullar` (16 303), `Tarix` (731, DAX) + `_Ölçülər` |
| Əlaqələr | 3, hamısı 1:\*, Single. Bağlanmayan: mağaza 0, məhsul 2 sətir (69 AZN) |
| İyerarxiya | Kateqoriya 1 → 2 → 3 → Brend (tələb), İl → Rüb → Ay → Date (tövsiyə) |
| Ölçülər | 28 (9 məcburi + 19 əlavə), hesablanmış sütun yoxdur |
| Ümumi satış | 371 141 404,62 AZN (2024: 168,88 mln, 2025: 202,26 mln) |
| YoY artım (2025) | +19,8% |
| Orta çek | 574,49 AZN (sətir üzrə: 328,84 AZN) |
| Endirim faizi / Qaytarma faizi | 8,0% / 3,9% |
| Top 5 mağaza payı | 62,8% (Nərimanov tək 20,2%) |
| Top 10 brend payı | 80,1% (SAMSUNG tək 33,0%) |
| Marja (təxmini) | 25,3% |

## Yeni terminlər
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl (`Satislar`).
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq (`Magazalar`, `Mehsullar`, `Tarix`).
- **Ulduz sxemi (star schema)** — fakt ortada, kataloqlar ətrafında.
- **Əlaqə (relationship)** — iki cədvəli ortaq sütunla bağlayan xətt.
- **Kardinallıq 1:\*** — bir tərəfdə kod bir dəfə, o biri tərəfdə çox dəfə.
- **Filtr istiqaməti (Single)** — filtr yalnız kataloqdan fakta axır.
- **(Blank)** — kataloqda tapılmayan fakt sətirlərini Power BI-ın yığdığı "boş" qrup.
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur.
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik.
- **Tarix cədvəli** — hər gün bir sətir olan təqvim. **Mark as date table** — Power BI-a "rəsmi təqvim budur" demək.
- **İyerarxiya** — Kateqoriya 1 → 2 → 3 → Brend kimi pilləli sütunlar, drill down üçün.
- **YoY / MoM** — ildən ilə / aydan aya dəyişmə faizi.
- **MTD / YTD** — ayın / ilin əvvəlindən seçilmiş günə qədər yığılan cəm.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər; Power BI-dakı rəqəmlər bunlarla yoxlanır.

## Təqdimatda belə deyə bilərsən
> Mən modeli ulduz sxemi kimi qurdum: ortada 1,1 milyon sətirlik satış cədvəli, ətrafında mağazalar, məhsullar və təqvim. Hər əlaqə bir-çox və tək istiqamətlidir. Mağazaya bağlanmayan satış yoxdur, məhsula bağlanmayan isə cəmi 2 sətirdir (69 AZN) — onlar hesabatda "(Blank)" kimi görünür.
> Ümumi satış kimi endirimdən və qaytarmadan sonrakı xalis məbləği götürdüm: 371 milyon AZN. 2025-də satış 2024-ə nisbətən 19,8% artıb.
> Orta çeki iki cür hesabladım: tapşırıqdakı kimi sətir sayına bölsək 329 AZN çıxır, amma bir çekdə bir neçə məhsul olur. Unikal çek nömrəsinə bölsək, real orta alış 574 AZN-dir.
> 28 ölçü yazdım. Hər ölçünün düzgün rəqəmini əvvəlcə Python-da hesabladım və Power BI-da eyni rəqəmi aldığımı yoxladım.

## Power BI-da sən nə etməlisən
Bu addımlar mərhələ 2-dən (sorğular yüklənib, **Close & Apply** edilib) sonra gəlir.

☐ 1. **Auto date/time-ı söndür** (bölmə 2, sonda).
☐ 2. **Tarix cədvəlini yarat:** **Modeling → New table** → bölmə 2-dəki kodu yapışdır → Enter. Table view-da **731 sətir** görməlisən.
☐ 3. **Sort by column:** `Ay` → `Ay nömrəsi`, `Həftənin günü` → `Həftənin günü nömrəsi`.
☐ 4. **Mark as date table** → `Date`.
☐ 5. **Əlaqələri qur.** Solda **Model view** (üç qutu ikonu). Power BI yükləmə zamanı bəzi əlaqələri özü yaratmış ola bilər (`Mağaza kodu` və `Məhsul kodu` adları hər iki cədvəldə eynidir). Əvvəlcə **Home → Manage relationships**-ə bax:
   - Bölmə 1-dəki 3 əlaqədən başqa bir şey varsa → seç → **Delete**.
   - Çatışmayan əlaqə üçün: **New** → yuxarıda kataloq (məs. `Tarix`, sütun `Date`), aşağıda `Satislar` (sütun `Satış tarixi`) → **Cardinality: One to many (1:\*)**, **Cross filter direction: Single** → OK.
   - `Tarix` avtomatik bağlanmayacaq, çünki sütun adları fərqlidir (`Date` ≠ `Satış tarixi`). Onu əllə qur.
   - Sonda **Manage relationships**-də düz **3** sətir olmalıdır, hamısı **Active**, hamısı **1 → \***, **Single**.
☐ 6. **Model view-da səliqə:** `Satislar`-ı ortaya-aşağıya, 3 kataloqu yuxarıya və yanlara çək. Ulduz görünsün. Ekran şəklini təqdimat üçün saxla.
☐ 7. **İyerarxiyalar** (bölmə 3): `Kateqoriya iyerarxiyası` (məcburi), `Tarix iyerarxiyası` (tövsiyə).
☐ 8. **`_Ölçülər` cədvəlini yarat** və 28 ölçünü **5.1 → 5.28 sırası ilə** əlavə et (bölmə 4 və 5). Hər birinə formatı ver (bölmə 6 cədvəli).
☐ 9. **Sütunları gizlət və Don't summarize** (bölmə 8).
☐ 10. **Yoxla:** boş səhifəyə bir neçə **Card** at (`Ümumi satış`, `Əməliyyat sayı`, `Çek sayı`, `Orta çek`, `Top 10 brend payı %`, `Bağlanmayan sətir`). Rəqəmlər bölmə 6 cədvəli ilə eyni olmalıdır. Sonra **Table** vizualları qur və 7.1 (il), 7.2 (ay), 7.3 (mağaza) ilə müqayisə et. Yoxlamadan sonra bu səhifəni silə bilərsən.
☐ 11. Fərq çıxsa: **ölçünün adını, DAX kodunu, gördüyün rəqəmi və vizualda nə seçildiyini** Claude-a göndər.

## Yoxlanmayanlar
- **DAX burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. Kod mətn kimi yazılıb, rəqəmlər Python-dan (`scripts/03_model.py`) gəlir. Python ölçülərin DAX-dakı məntiqini təkrarlayır: eyni filtrlər (`Qaytarma?`), eyni bölmələr, eyni tarix aralığı.
- Filtrsiz kartda zaman ölçülərinin (`Keçən ilin satışı`, `Satış MTD`, `Satış YTD`, `Keçən ayın satışı`) gözlənilən rəqəmi DAX-ın standart davranışına əsaslanır: dövr `Tarix` cədvəlindən kənara çıxanda həmin günlər sadəcə düşür. Power BI-da yoxlanmayıb. Dashboard-a təsiri yoxdur, çünki bu ölçülər il/ay kontekstində işlədilir.
- `Bağlanmayan sətir` və `Bağlanmayan məbləğ` 1,1 milyon sətri tək-tək yoxlayır (`FILTER` + `RELATED`). Səhifə yavaş açılsa, bu iki kartı ayrıca "yoxlama" səhifəsinə köçür.
- `Mənfəət` və `Marja %` **təxminidir**: 85 235 satış sətrində və 17 079 qaytarma sətrində `Maya dəyəri = 0`-dır. Real maya dəyəri məlum deyil.
- 2024 Aprel və İyulda satışın kəskin aşağı olması (7.2) analiz edilməyib.
- Power BI-ın boş məhsul kodunu `null` və ya `""` (boş mətn) kimi oxuması yoxlanmayıb. İkisində də sətir `(Blank)`-a düşür və `Bağlanmayan sətir` = 2 olmalıdır.
- Power BI menyu adları (Mark as date table, Sort by column, Display folder) Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Köhnə versiyalarda yeri bir az fərqli ola bilər.
