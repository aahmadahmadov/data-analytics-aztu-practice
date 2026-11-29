# Model və DAX ölçüləri — 1_FoodGo

## Qısaca (3 cümlə)
Təmiz 4 cədvəli **ulduz sxemi** ilə birləşdirdik: ortada `Sifarisler`, ətrafında `Restoranlar`, `Kuryerler`, `Hava` və DAX ilə yaradılan `Tarix` cədvəli. Tapşırığın istədiyi 7 ölçünü və 5 əlavə ölçünü (cəmi 12) yazdıq, hamısı ayrıca `_Ölçülər` cədvəlində durur. Hər ölçünün düzgün rəqəmini Python ilə hesabladıq (cavab açarı): məsələn, il üzrə gəlir **2 191 048,73 AZN**, ləğv faizi **4,34%**, orta reytinq **4,58**.

## Nə üçün lazımdır?
Fikirləş ki, əlində çek kitabçası var (hər sifariş bir sətir), bir də ayrıca kataloqlar: restoranlar siyahısı, kuryerlər siyahısı, təqvim, hava jurnalı. Çekdə yalnız `R-054` yazılıb. "Bu hansı restorandır, hansı mətbəx?" sualına cavab üçün kataloqa baxırsan. **Model** = Power BI-a "çekdəki `R-054` kataloqdakı `R-054` ilə eynidir" deməkdir.

Model olmasa, "Suşi restoranlarının gəliri" kimi sualı vizualda qura bilməzsən: mətbəx bir cədvəldə, məbləğ başqa cədvəldədir.

**Ölçü (measure)** isə "kalkulyator"dur. Hesabatda nə seçirsənsə (ay, rayon, restoran), düstur yalnız seçilənlər üzrə yenidən hesablanır.

> **Vacib:** DAX kodu bu kompüterdə **işə salınmayıb** (Linux-dur, Power BI yoxdur). Kod mətn kimi yazılıb. Rəqəmlər Python skriptindən gəlir: `scripts/03_model.py`. Power BI-dakı rəqəm aşağıdakı "gözlənilən rəqəm"dən fərqlənsə, **ölçünün adını, DAX kodunu və gördüyün rəqəmi Claude-a göndər**.

Skripti işə salmaq (repo kökündən, bir neçə saniyə):
```bash
.venv/bin/python neticeler/1_FoodGo/scripts/03_model.py
```

---

## 1. Ulduz sxemi

**Fakt cədvəli** = hər hadisənin (burada sifarişin) bir sətir olduğu əsas cədvəl. **Ölçü cədvəli (dimension)** = hər obyektin (restoran, kuryer, gün) bir dəfə yazıldığı kataloq. **Ulduz sxemi** = fakt ortada, ölçü cədvəlləri ətrafında, hər biri fakta bir xətlə bağlı. Ulduza bənzəyir.

```mermaid
erDiagram
    Restoranlar ||--o{ Sifarisler : "Restoran ID"
    Kuryerler   ||--o{ Sifarisler : "Kuryer kodu → Kuryer ID"
    Tarix       ||--o{ Sifarisler : "Date → Tarix"
    Hava        ||--o{ Sifarisler : "Tarix → Tarix"

    Sifarisler {
        text Sifaris_ID
        datetime Tarix_ve_Saat
        date Tarix
        int Saat
        text Restoran_ID
        text Kuryer_ID
        text Seher_Rayon
        text Odenis_usulu
        decimal Mebleg
        decimal Catdirilma_haqqi
        int Catdirilma_muddeti
        int Reytinq
        text Legv_edilib
        text Mebleg_subheli
    }
    Restoranlar {
        text Restoran_ID PK
        text Restoran_adi
        text Metbex
        text Rayon
        date Acilis_tarixi
        text Qiymet_seviyyesi
    }
    Kuryerler {
        text Kuryer_kodu PK
        text Soyad_Ad
        text Neqliyyat
        date Ise_baslama
    }
    Tarix {
        date Date PK
        int Il
        text Rub
        int Ay_nomresi
        text Ay
        text Il_Ay
        text Heftenin_gunu
        text Heftesonu
    }
    Hava {
        date Tarix PK
        text Hava_veziyyeti
        int Temperatur
    }
```
(Mermaid diaqramında Azərbaycan hərfləri və boşluq işlənə bilmədiyi üçün sütun adları latın hərfləri ilə yazılıb. Power BI-da real adlar: `Sifariş ID`, `Məbləğ`, `Ləğv edilib?` və s.)

### Əlaqələr cədvəli
**1:\*** (bir-çox) = ölçü cədvəlində hər kod **bir** dəfədir, faktda isə **çox** dəfə ola bilər (bir restoranın minlərlə sifarişi). **Single** (tək istiqamət) = filtr yalnız kataloqdan fakta axır: restoran seçəndə sifarişlər süzülür, əksinə yox.

| # | "1" tərəfi (kataloq) | "\*" tərəfi (fakt) | Kardinallıq | İstiqamət | Bağlanmayan sifariş |
|---|---|---|---|---|---|
| 1 | `Restoranlar[Restoran ID]` (61) | `Sifarisler[Restoran ID]` | 1:\* | Single | 0 |
| 2 | `Kuryerler[Kuryer kodu]` (80) | `Sifarisler[Kuryer ID]` | 1:\* | Single | 0 |
| 3 | `Tarix[Date]` (365) | `Sifarisler[Tarix]` | 1:\* | Single | 0 |
| 4 | `Hava[Tarix]` (365) | `Sifarisler[Tarix]` | 1:\* | Single | 0 |

Skript bunu yoxlayır: hər "1" tərəfindəki açar unikaldır və faktdakı hər açar kataloqda var.

**Qəsdən qurulmayan əlaqələr:**
- `Restoranlar[Rayon]` ↔ `Sifarisler[Şəhər/Rayon]` — bunlar **fərqli** rayonlardır: birincisi restoranın yeri, ikincisi çatdırılma ünvanı. Bağlasaq, Power BI ikinci yol tapacaq və model "qeyri-müəyyən" olacaq.
- `Müştəri ID` — müştəri kataloqu yoxdur (bax: `00_tapsiriq.md`). Sütun faktda qalır.

### Hava cədvəlinin yeri — niyə belə seçdik
Hava hər gün üçün bir sətirdir, yəni o da bir "kataloq"dur. 3 yol var idi:

| Yol | Nə edir | Niyə seçmədik / seçdik |
|---|---|---|
| A. Hava sütunlarını Tarix cədvəlinə köçürmək (`LOOKUPVALUE`) | Tarix-də `Hava vəziyyəti` sütunu olur | Bu **hesablanmış sütun**dur, qaydamız ölçü istəyir. Əlavə kod lazımdır |
| B. `Tarix` ↔ `Hava` 1:1 əlaqə | İki kataloq bir-birinə bağlanır | Power BI 1:1 əlaqəni avtomatik **iki istiqamətli** edir. Yeni başlayan üçün çaşdırıcıdır |
| **C. `Hava` ayrıca kataloq, birbaşa `Sifarisler[Tarix]`-ə bağlı** | Hava `Restoranlar` kimi ayrıca ulduz şüasıdır | **Seçildi.** Heç bir əlavə kod yoxdur, bütün əlaqələr eyni qaydada (1:\*, Single). `Hava vəziyyəti` slicer-i (filtr düyməsi) sifarişləri birbaşa süzür |

Nəticə: `Hava vəziyyəti`-ni slicer-ə, cədvələ və ya qrafikin oxuna qoymaq olar. Bütün ölçülər (gəlir, müddət, gecikmə) avtomatik həmin hava günləri üzrə hesablanır. Yoxlama rəqəmləri aşağıda, 6.3-də.

---

## 2. Tarix cədvəli (DAX)

**Tarix cədvəli** = ilin hər günü üçün bir sətir olan təqvim. Niyə lazımdır: (1) "keçən ay" kimi zaman ölçüləri (`DATEADD`) yalnız boşluqsuz, tam təqvimlə düz işləyir; (2) ay adları, həftənin günü, rüb kimi sütunları bir yerdə saxlayır.

Datamız yalnız **2025**-dir (`Sifarisler[Tarix]`: 2025-01-01 — 2025-12-31). Kod il başından il sonuna qədər götürür, nəticə **365 sətir**.

**Modeling → New table**, aşağıdakını yapışdır:
```dax
Tarix =
VAR IlkTarix = DATE ( YEAR ( MIN ( Sifarisler[Tarix] ) ), 1, 1 )
VAR SonTarix = DATE ( YEAR ( MAX ( Sifarisler[Tarix] ) ), 12, 31 )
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
- `VAR IlkTarix = ...` — `VAR` aralıq nəticəyə ad verir. `MIN` ən kiçik tarixi tapır (2025-01-01), `YEAR` ondan ili götürür, `DATE(il, 1, 1)` həmin ilin 1 yanvarını qurur. `SonTarix` eyni qayda ilə 31 dekabrdır.
- `CALENDAR(başlanğıc, son)` — iki tarix arasında hər gün üçün bir sətir olan `Date` sütunu yaradır.
- `ADDCOLUMNS(cədvəl, "ad", düstur, ...)` — cədvələ yeni sütunlar əlavə edir.
- `QUARTER` rübü (1–4), `MONTH` ayı (1–12), `WEEKDAY(..., 2)` həftənin gününü verir (2 = bazar ertəsi 1-dir).
- `SWITCH(dəyər, 1, "Yanvar", 2, "Fevral", ...)` — rəqəmə uyğun mətni seçir.
- `FORMAT([Date], "YYYY-MM")` — tarixi `2025-03` kimi mətnə çevirir.
- `IF(şərt, a, b)` — şərt doğrudursa `a`, deyilsə `b`.

### Ayları təqvim sırası ilə sıralamaq (Sort by Column)
Əks halda Power BI ayları əlifba ilə düzür: Aprel, Avqust, Dekabr... Bu səhvdir.

☐ Solda **Table view** (cədvəl ikonu) → sağda `Tarix` cədvəli → `Ay` sütununun başlığına bas.
☐ Yuxarıda **Column tools → Sort by column → Ay nömrəsi**.
☐ Eynisini `Həftənin günü` üçün et: **Sort by column → Həftənin günü nömrəsi**.
(`Rüb` = Q1…Q4 və `İl-Ay` = 2025-01… əlifba ilə də düz sıralanır, onlara lazım deyil.)

### Mark as Date Table
Power BI-a "rəsmi təqvim budur" deməkdir. Bundan sonra `DATEADD` kimi funksiyalar bu cədvəllə işləyir.

☐ **Table view** → `Tarix` cədvəlini seç → **Table tools → Mark as date table**.
☐ Açılan pəncərədə **Date column = `Date`** seç. "Validated successfully" yazısı çıxmalıdır → **OK**.
(Yeni versiyalarda bu düymə açar kimi görünür: aç, sonra sütunu seç.)

### Avtomatik tarix cədvəllərini söndür
Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz təqvimimiz var, ona görə bu artıqdır.
☐ **File → Options and settings → Options → CURRENT FILE → Data Load → Time intelligence → "Auto date/time"** işarəsini götür → OK.

---

## 3. İyerarxiyalar

**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni. Qrafikdə aşağı ox (drill down) düyməsi ilə İl → Rüb → Ay → Gün səviyyəsinə enmək olur. Tapşırıq iyerarxiya tələb **etmir**. Amma tarix iyerarxiyası "nə vaxt sifariş çoxdur" sualı üçün faydalıdır, ona görə tövsiyə edirik.

**Tarix iyerarxiyası** (tövsiyə olunur):
☐ Sağda **Data** panelində `Tarix` cədvəlini aç → `İl` sütununa sağ klik → **Create hierarchy**. `İl Hierarchy` adlı yeni element yaranır.
☐ `Rüb` sütununa sağ klik → **Add to hierarchy → İl Hierarchy**. Eynisini `Ay`, sonra `Date` üçün et (bu sıra ilə).
☐ `İl Hierarchy`-yə sağ klik → **Rename** → `Tarix iyerarxiyası`.

**İstəyə görə** (eyni addımlarla):
- `Restoranlar`: `Mətbəx` → `Restoran adı` (mətbəx üzrə gəlirdən konkret restorana enmək üçün).
- `Kuryerler`: `Nəqliyyat` → `Kuryer kodu` (nəqliyyat növündən konkret kuryerə).

> **Diqqət — təkrarlanan kuryer adları.** 80 kuryerin içində 4 ad iki dəfə var: `Kərimov Ruslan` (K-009, K-060), `Kərimova Aysel` (K-024, K-040), `Məmmədov Murad` (K-003, K-049), `Orucov Ramil` (K-010, K-041). Bunlar **fərqli** adamlardır (kod, nəqliyyat və işə başlama tarixi fərqlidir). Vizualda yalnız `Soyad Ad` qoysan, Power BI iki adamı **bir sətirdə toplayacaq**. Ona görə kuryer vizuallarında həmişə `Kuryer kodu` istifadə et (cədvəl vizualında yanına `Soyad Ad` əlavə edə bilərsən). Restoran adları isə unikaldır (61 ad, 61 restoran).

---

## 4. `_Ölçülər` cədvəli
Bütün ölçüləri bir "qovluqda" saxlamaq üçün boş cədvəl yaradırıq. Belə olanda ölçüləri axtarmaq lazım gəlmir.

☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.
☐ Sağda **Data** panelində `_Ölçülər` cədvəlini seç → **Home → New measure** (və ya **Table tools → New measure**). Formula çubuğu açılır, ölçünün kodunu yapışdır → Enter.
☐ Hər ölçü üçün təkrarla. Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
☐ İlk ölçü yarandıqdan sonra `_Ölçülər` cədvəlindəki boş `Column1` sütununa sağ klik → **Delete from model**. Cədvəl kalkulyator ikonu ilə siyahının ən yuxarısına keçir.
☐ Hər ölçünün formatını təyin et: ölçünü seç → **Measure tools → Format** sahəsinə aşağıdakı cədvəldəki format mətnini yaz (məs. `#,0.00 "AZN"`). Əgər siyahıda yoxdursa, `Custom` seç və format mətnini yapışdır.

---

## 5. DAX ölçüləri

Tapşırıq ən azı 8 ölçü istəyir: 7 məcburi + "və s.". Bizdə **12** ölçü var: 7 məcburi, 2 köməkçi (başqa ölçülər onlardan istifadə edir) və 3 əlavə.

**"Gəlir" nədir?** Mərhələ 2-dəki təklifi qəbul etdik: **ləğv edilməyən sifarişlərin `Məbləğ` cəmi**. Ləğv edilmiş sifarişdən pul gəlmir. Çatdırılma haqqı gəlirə qatılmır, ayrıca ölçü kimi göstərilir. Şübhəli məbləğlər (254 sifariş, `Məbləğ` = boş) cəmə düşmür, amma sifariş **sayında** qalır.

Kodu ölçü-ölçü yapışdır. **Sıra vacibdir:** sonrakı ölçülər əvvəlkilərə istinad edir (`[Sifariş sayı]` kimi).

### 5.1. Sifariş sayı (məcburi)
```dax
Sifariş sayı = COUNTROWS ( Sifarisler )
```
`COUNTROWS` — cədvəldəki sətirləri sayır. Ləğv edilənlər də daxildir: sifariş verilib.

### 5.2. Ləğv edilən sifariş (köməkçi)
```dax
Ləğv edilən sifariş = CALCULATE ( [Sifariş sayı], Sifarisler[Ləğv edilib?] = "Bəli" )
```
`CALCULATE(ölçü, filtr)` — ölçünü **əlavə filtrlə** hesablayır. DAX-ın ən vacib funksiyasıdır. Burada: "sifarişləri say, amma yalnız ləğv edilənləri".

### 5.3. Ləğv faizi (məcburi)
```dax
Ləğv faizi = DIVIDE ( [Ləğv edilən sifariş], [Sifariş sayı] )
```
`DIVIDE(a, b)` — `a / b` hesablayır. `b` sıfır və ya boş olanda xəta əvəzinə boş qaytarır. Ona görə hər bölmədə `/` yox, `DIVIDE` yazırıq.

### 5.4. Gəlir (məcburi)
```dax
Gəlir = CALCULATE ( SUM ( Sifarisler[Məbləğ] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
```
`SUM` — sütunu toplayır (boş xanaları ötür). `CALCULATE` ilə yalnız ləğv edilməyən sifarişlər qalır.

### 5.5. Orta çek (məcburi) — `VAR / RETURN` nümunəsi
```dax
Orta çek =
VAR Gelir = [Gəlir]
VAR CekSayi =
    CALCULATE ( COUNT ( Sifarisler[Məbləğ] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
RETURN
    DIVIDE ( Gelir, CekSayi )
```
- `VAR ad = ...` aralıq nəticəni yadda saxlayır, `RETURN` son nəticəni qaytarır. Kod oxunaqlı olur və hər hissə bir dəfə hesablanır.
- `COUNT(sütun)` — sütunda **boş olmayan** xanaları sayır. `COUNTROWS` isə bütün sətirləri sayır.
- **Niyə `COUNT`, `[Sifariş sayı]` yox?** 240 çatdırılmış sifarişin məbləği şübhəli olduğu üçün boşdur. Onlar gəlirə düşmür, ona görə çek sayına da düşməməlidir. `COUNTROWS` ilə bölsək, orta çek səhvən aşağı çıxardı: 18,55 (düzgün: 18,58).

### 5.6. Orta çatdırılma müddəti (məcburi)
```dax
Orta çatdırılma müddəti = AVERAGE ( Sifarisler[Çatdırılma müddəti] )
```
`AVERAGE` — sütunun ortasını hesablayır, boş xanaları ötür. Ləğv edilmiş sifarişlərin müddəti boşdur, ona görə ayrıca filtr lazım deyil.

### 5.7. Orta reytinq (məcburi)
```dax
Orta reytinq = AVERAGE ( Sifarisler[Reytinq] )
```
Yalnız reytinq verilmiş 82 734 sifariş hesaba düşür. Ləğv edilmiş sifarişlərdə reytinq yoxdur (skriptlə yoxlanıb: 0 ədəd).

### 5.8. Keçən ayın gəliri (köməkçi)
```dax
Keçən ayın gəliri = CALCULATE ( [Gəlir], DATEADD ( Tarix[Date], -1, MONTH ) )
```
`DATEADD(tarix sütunu, -1, MONTH)` — seçilmiş tarixləri 1 ay geri çəkir. Mart seçiləndə Fevralın tarixlərini qaytarır. Bu funksiya yalnız **Mark as date table** edilmiş tarix cədvəli ilə etibarlı işləyir.

### 5.9. MoM artım % (məcburi) — `VAR / RETURN`
**MoM (month over month)** = bu ayın keçən aya nisbətən dəyişməsi.
```dax
MoM artım % =
VAR BuAy = [Gəlir]
VAR KecenAy = [Keçən ayın gəliri]
RETURN
    IF ( HASONEVALUE ( Tarix[İl-Ay] ), DIVIDE ( BuAy - KecenAy, KecenAy ) )
```
- `HASONEVALUE(sütun)` — həmin yerdə sütunun **tək bir** dəyəri seçilibsə `TRUE` qaytarır. Burada: "yalnız bir ay görünürsə hesabla". Kartda (bütün il) və ya cəm sətrində MoM mənasızdır, ona görə boş qalır.
- Yanvarda `KecenAy` boşdur (2024 datası yoxdur). `DIVIDE` belə halda boş qaytarır. Yanvar xanası boş görünəcək, bu düzdür.

### 5.10. Çatdırılma haqqı (əlavə)
```dax
Çatdırılma haqqı = CALCULATE ( SUM ( Sifarisler[Çatdırılma haqqı] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
```
Müştəridən çatdırılma üçün alınan pul. Gəlirdən ayrıca göstəririk.

### 5.11. Gecikmə faizi (əlavə) — `VAR / RETURN`
```dax
Gecikmə faizi =
VAR Hedd = 45
VAR Gecikən =
    CALCULATE (
        COUNT ( Sifarisler[Çatdırılma müddəti] ),
        Sifarisler[Çatdırılma müddəti] > Hedd
    )
VAR Catdirilan = COUNT ( Sifarisler[Çatdırılma müddəti] )
RETURN
    DIVIDE ( Gecikən, Catdirilan )
```
**Gecikmə nə deməkdir?** Datada "vəd edilən vaxt" yoxdur (bax: `00_tapsiriq.md`). Ona görə qayda təyin etdik: **müddət 45 dəqiqədən çoxdursa, sifariş gecikib**. Niyə 45: orta müddət 37 dəq-dir, sifarişlərin 75%-i 44 dəq-ə qədər çatdırılır (skriptlə yoxlanıb). Deməli, 45 dəq-dən uzun gözləmə "normaldan uzundur". Bu bizim fərziyyəmizdir, təqdimatda belə de. Həddi dəyişmək üçün yalnız `VAR Hedd = 45` sətrini dəyiş (və `03_model.py`-də `GECIKME_HEDDI`-ni).

Məxrəc (bölünən) = çatdırılan sifarişlər (müddəti boş olmayan 118 134 sifariş). Ləğv edilənlər buraya düşmür.

### 5.12. Gəlir payı % (əlavə)
```dax
Gəlir payı % = DIVIDE ( [Gəlir], CALCULATE ( [Gəlir], ALLSELECTED ( Restoranlar ) ) )
```
`ALLSELECTED(cədvəl)` — vizualın öz sətir filtrini ləğv edir, amma slicer-də seçilənləri saxlayır. Nəticə: hər restoranın gəliri ekranda görünən **bütün restoranların** gəlirinə bölünür. Restoran cədvəlində "bu restoran ümumi gəlirin neçə faizini gətirir" sualına cavab verir.

---

## 6. Ölçülər cədvəli və cavab açarı

**"Power BI kartında bu rəqəmi görməlisən"** — **Card** vizualına ölçünü at, heç bir filtr/slicer seçmə. Rəqəmlər `scripts/03_model.py`-nin çıxışıdır.

Kart rəqəmi `2.19M` kimi qısa göstərirsə: vizualı seç → **Format → Visual → Callout value → Display units = None**. Ondalıq ayırıcı (vergül və ya nöqtə) Windows-un dil ayarından asılıdır, rəqəm eynidir.

| # | Ölçü | DAX (qısa) | Format | Nə göstərir | Gözlənilən rəqəm (filtrsiz kart) |
|---|---|---|---|---|---|
| 1 | Sifariş sayı | `COUNTROWS ( Sifarisler )` | `#,0` | Neçə sifariş verilib (ləğvlər daxil) | **123 500** |
| 2 | Ləğv edilən sifariş | `CALCULATE ( [Sifariş sayı], …"Bəli" )` | `#,0` | Neçə sifariş ləğv edilib | **5 366** |
| 3 | Ləğv faizi | `DIVIDE ( [Ləğv edilən sifariş], [Sifariş sayı] )` | `0.0%` | Sifarişlərin neçə faizi ləğv edilib | **4,3%** (dəqiq 4,34%) |
| 4 | Gəlir | `CALCULATE ( SUM ( Sifarisler[Məbləğ] ), …"Xeyr" )` | `#,0.00 "AZN"` | Çatdırılan sifarişlərin məbləğ cəmi | **2 191 048,73 AZN** |
| 5 | Orta çek | `VAR … DIVIDE ( Gelir, CekSayi )` (5.5) | `#,0.00 "AZN"` | Bir çatdırılan sifarişin orta məbləği | **18,58 AZN** |
| 6 | Orta çatdırılma müddəti | `AVERAGE ( Sifarisler[Çatdırılma müddəti] )` | `0.0 "dəq"` | Sifariş orta neçə dəqiqəyə çatır | **37,1 dəq** (dəqiq 37,07) |
| 7 | Orta reytinq | `AVERAGE ( Sifarisler[Reytinq] )` | `0.00` | Müştərilərin orta qiyməti (1–5) | **4,58** |
| 8 | Keçən ayın gəliri | `CALCULATE ( [Gəlir], DATEADD ( Tarix[Date], -1, MONTH ) )` | `#,0.00 "AZN"` | Əvvəlki ayın gəliri (MoM üçün) | Kartda mənasızdır*. Ay üzrə: 6.1-ə bax |
| 9 | MoM artım % | `VAR … IF ( HASONEVALUE (…), DIVIDE (…) )` (5.9) | `0.0%` | Gəlir keçən aya nisbətən neçə % dəyişib | Kartda **boş** (düzdür). Ay üzrə: 6.1-ə bax |
| 10 | Çatdırılma haqqı | `CALCULATE ( SUM ( Sifarisler[Çatdırılma haqqı] ), …"Xeyr" )` | `#,0.00 "AZN"` | Çatdırılma üçün alınan pul | **221 295,30 AZN** |
| 11 | Gecikmə faizi | `VAR Hedd = 45 … DIVIDE (…)` (5.11) | `0.0%` | Çatdırılanların neçə faizi 45 dəq-dən uzun çəkib | **21,7%** (dəqiq 21,65%) |
| 12 | Gəlir payı % | `DIVIDE ( [Gəlir], CALCULATE ( [Gəlir], ALLSELECTED ( Restoranlar ) ) )` | `0.0%` | Restoranın ümumi gəlirdəki payı | **100,0%** (kartda). Restoran üzrə: 6.2-yə bax |

\* Filtrsiz kartda `Keçən ayın gəliri` bütün ili 1 ay geri çəkir. 2024 Tarix cədvəlində yoxdur, ona görə yalnız Yanvar–Noyabr qalır: **1 979 736,97 AZN**. Bu rəqəm yalnız yoxlama üçündür, dashboard-da kartda istifadə etmə.

### 6.1. Aylar üzrə (2025) — Table vizualı: sətirdə `Tarix[Ay]`, dəyərlərdə ölçülər
`Sifariş sayı` burada **bütün** sifarişlərdir (ləğvlər daxil). Mərhələ 2-dəki aylıq cədvəldə isə yalnız ləğv edilməyənlər sayılmışdı (məs. Yanvar 8 868). Gəlir hər iki faylda eynidir.

| Ay | Sifariş sayı | Ləğv faizi | Gəlir (AZN) | Keçən ayın gəliri (AZN) | MoM artım % | Orta çek (AZN) | Orta müddət (dəq) | Orta reytinq | Gecikmə faizi |
|---|---|---|---|---|---|---|---|---|---|
| Yanvar | 9 270 | 4,3% | 165 401,65 | *(boş)* | *(boş)* | 18,68 | 36,8 | 4,59 | 20,3% |
| Fevral | 8 810 | 4,2% | 156 687,26 | 165 401,65 | −5,3% | 18,61 | 38,5 | 4,54 | 25,8% |
| Mart | 11 527 | 5,4% | 203 105,88 | 156 687,26 | +29,6% | 18,67 | 40,8 | 4,46 | 33,4% |
| Aprel | 9 726 | 4,4% | 174 618,89 | 203 105,88 | −14,0% | 18,80 | 37,5 | 4,58 | 23,4% |
| May | 10 204 | 4,5% | 180 202,07 | 174 618,89 | +3,2% | 18,53 | 38,0 | 4,56 | 25,0% |
| İyun | 9 400 | 3,7% | 169 111,40 | 180 202,07 | −6,2% | 18,71 | 33,3 | 4,71 | 10,0% |
| İyul | 10 104 | 3,9% | 180 031,22 | 169 111,40 | +6,5% | 18,59 | 35,3 | 4,66 | 16,7% |
| Avqust | 10 349 | 3,7% | 186 931,64 | 180 031,22 | +3,8% | 18,81 | 34,2 | 4,66 | 13,0% |
| Sentyabr | 9 977 | 4,0% | 178 151,13 | 186 931,64 | −4,7% | 18,64 | 34,0 | 4,67 | 12,6% |
| Oktyabr | 10 709 | 4,2% | 187 410,14 | 178 151,13 | +5,2% | 18,29 | 36,7 | 4,59 | 20,2% |
| Noyabr | 11 280 | 4,6% | 198 085,69 | 187 410,14 | +5,7% | 18,44 | 38,3 | 4,53 | 25,6% |
| Dekabr | 12 144 | 5,0% | 211 311,76 | 198 085,69 | +6,7% | 18,34 | 40,3 | 4,43 | 30,3% |
| **Cəm** | **123 500** | **4,3%** | **2 191 048,73** | — | *(boş)* | **18,58** | **37,1** | **4,58** | **21,7%** |

Skript yoxlayır: 12 ayın gəlir və sifariş cəmi il cəminə bərabərdir.

### 6.2. Gəlir payı % — ən çox gəlir gətirən 5 restoran
Table vizualı: sətirdə `Restoranlar[Restoran adı]`, dəyərlərdə `[Gəlir]` və `[Gəlir payı %]`, slicer seçilməyib.

| Restoran adı | Gəlir (AZN) | Gəlir payı % |
|---|---|---|
| Ulduz Suşi Bar | 122 006,59 | 5,6% |
| Şirin Masala | 93 881,50 | 4,3% |
| Dadlı Suşi Bar | 86 115,06 | 3,9% |
| Badam Suşi Bar | 84 602,72 | 3,9% |
| Ləzzət Trattoria | 84 140,47 | 3,8% |

### 6.3. Hava vəziyyəti üzrə — Hava əlaqəsinin yoxlanması
Table vizualı: sətirdə `Hava[Hava vəziyyəti]`. Bu rəqəmlər çıxırsa, `Hava → Sifarisler` əlaqəsi düz işləyir.

| Hava vəziyyəti | Gün sayı | Sifariş sayı | Orta müddət (dəq) | Gecikmə faizi | Ləğv faizi |
|---|---|---|---|---|---|
| Günəşli | 156 | 49 189 | 32,0 | 6,7% | 3,5% |
| Buludlu | 87 | 26 908 | 31,9 | 6,6% | 3,5% |
| Yağışlı | 64 | 28 675 | 50,2 | 62,3% | 7,1% |
| Küləkli | 54 | 16 740 | 35,7 | 15,5% | 3,2% |
| Qarlı | 4 | 1 988 | 62,7 | 86,5% | 6,9% |

(Bu, 4-cü mərhələ üçün güclü ipucudur: yağışlı və qarlı günlərdə gecikmə kəskin artır. Analizi `insight-analyst` edəcək.)

---

## 7. Gizlədiləcək sütunlar və "Don't summarize"

**Niyə gizlədirik:** hesabat qurarkən sağdakı siyahıda yalnız lazım olanlar görünsün. Ən vacib səbəb: `Məbləğ` sütununu vizuala birbaşa atsan, Power BI onu özü toplayır (**ləğvlər daxil**, səhv rəqəm). Onun əvəzinə `[Gəlir]` ölçüsü istifadə olunmalıdır.

Necə: **Model view**-da (və ya sağdakı **Data** panelində) sütuna sağ klik → **Hide in report view**. Sütun modeldə qalır, əlaqələr və ölçülər işləməyə davam edir.

| Cədvəl | Gizlət | Niyə |
|---|---|---|
| Sifarisler | `Restoran ID`, `Kuryer ID`, `Tarix` | Açar (əlaqə) sütunlarıdır. Vizualda kataloqdakı sütunları işlət: `Restoranlar[Restoran adı]`, `Kuryerler[Kuryer kodu]`, `Tarix[Date]` |
| Sifarisler | `Sifariş ID`, `Müştəri ID`, `Tarix və Saat` | Texniki sütunlardır. Saat üçün `Saat`, gün üçün `Tarix` cədvəli var |
| Sifarisler | `Məbləğ`, `Çatdırılma haqqı`, `Çatdırılma müddəti`, `Reytinq` | Onların əvəzinə ölçülər var (`Gəlir`, `Çatdırılma haqqı`, `Orta çatdırılma müddəti`, `Orta reytinq`). Birbaşa cəmləmə səhv rəqəm verər |
| Hava | `Tarix` | Açar sütunudur. Gün üçün `Tarix[Date]` istifadə et |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` | Yalnız sıralama üçündür (Sort by column) |

**Görünən qalır:** `Sifarisler[Saat]`, `[Şəhər/Rayon]`, `[Ödəniş üsulu]`, `[Ləğv edilib?]`, `[Məbləğ şübhəli]`, bütün `Restoranlar`, `Kuryerler`, `Hava` sütunları (açarlar istisna), `Tarix` cədvəlinin qalan sütunları.

**Don't summarize:** `Sifarisler[Saat]`, `Hava[Temperatur]` və `Tarix[İl]` rəqəmdir, Power BI onları vizualda özü toplayır (məs. saatları cəmləyib mənasız böyük rəqəm göstərir). Sütunu seç → **Column tools → Summarization → Don't summarize**.

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Cədvəllər | 5: `Sifarisler` (123 500), `Restoranlar` (61), `Kuryerler` (80), `Hava` (365), `Tarix` (365, DAX) + `_Ölçülər` |
| Əlaqələr | 4, hamısı 1:\*, Single, bağlanmayan sifariş 0 |
| Ölçülər | 12 (7 məcburi + 2 köməkçi + 3 əlavə) |
| Gəlir | 2 191 048,73 AZN |
| Ləğv faizi | 4,34% (5 366 sifariş) |
| Orta çek | 18,58 AZN |
| Orta çatdırılma müddəti | 37,07 dəq |
| Orta reytinq | 4,58 |
| Gecikmə faizi (> 45 dəq) | 21,65% |
| Ən böyük MoM artım | Mart +29,6%; ən böyük düşüş Aprel −14,0% |

## Yeni terminlər
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl (`Sifarisler`).
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq (`Restoranlar`, `Kuryerler`, `Tarix`, `Hava`).
- **Ulduz sxemi (star schema)** — fakt ortada, kataloqlar ətrafında.
- **Əlaqə (relationship)** — iki cədvəli ortaq sütunla bağlayan xətt.
- **Kardinallıq 1:\*** — bir tərəfdə kod bir dəfə, o biri tərəfdə çox dəfə.
- **Filtr istiqaməti (Single)** — filtr yalnız kataloqdan fakta axır.
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur.
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik.
- **Tarix cədvəli** — ilin hər günü bir sətir olan təqvim. **Mark as date table** — Power BI-a "rəsmi təqvim budur" demək.
- **İyerarxiya** — İl → Rüb → Ay → Gün kimi pilləli sütunlar, drill down üçün.
- **MoM (month over month)** — aydan aya dəyişmə faizi.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər.

## Təqdimatda belə deyə bilərsən
> Mən modeli ulduz sxemi kimi qurdum: ortada sifarişlər cədvəli, ətrafında restoranlar, kuryerlər, təqvim və hava. Hər əlaqə bir istiqamətlidir, yəni restoran seçəndə sifarişlər süzülür. Bağlanmayan sifariş yoxdur.
> Havanı ayrıca kataloq etdim və sifarişin tarixinə bağladım. Beləcə "yağışlı günlərdə nə baş verir" sualına bir kliklə cavab vermək olur: yağışlı günlərdə orta müddət 50 dəqiqədir, günəşli günlərdə 32.
> 12 ölçü yazdım. Gəliri yalnız çatdırılan sifarişlər üzrə hesabladım: 2,19 milyon AZN. Hər ölçünün düzgün rəqəmini əvvəlcə Python-da hesabladım və Power BI-da eyni rəqəmi aldığımı yoxladım.

## Power BI-da sən nə etməlisən
Bu addımlar mərhələ 2-dən (sorğular yüklənib, **Close & Apply** edilib) sonra gəlir.

☐ 1. **Auto date/time-ı söndür** (bölmə 2, sonda).
☐ 2. **Tarix cədvəlini yarat:** **Modeling → New table** → bölmə 2-dəki kodu yapışdır → Enter. Table view-da 365 sətir görməlisən.
☐ 3. **Sort by column:** `Ay` → `Ay nömrəsi`, `Həftənin günü` → `Həftənin günü nömrəsi`.
☐ 4. **Mark as date table** → `Date`.
☐ 5. **Əlaqələri qur.** Solda **Model view** (üç qutu ikonu). Power BI yükləmə zamanı bəzi əlaqələri özü yaratmış ola bilər. Əvvəlcə **Home → Manage relationships**-ə bax:
   - Cədvəldəki 4 əlaqədən başqa bir şey varsa → seç → **Delete**.
   - Çatışmayan əlaqə üçün: **New** → yuxarıda kataloq (məs. `Kuryerler`, sütun `Kuryer kodu`), aşağıda `Sifarisler` (sütun `Kuryer ID`) → **Cardinality: One to many (1:\*)**, **Cross filter direction: Single** → OK.
   - `Kuryerler` avtomatik bağlanmayacaq, çünki sütun adları fərqlidir (`Kuryer kodu` ≠ `Kuryer ID`). Onu əllə qur.
   - Sonda **Manage relationships**-də düz 4 sətir olmalıdır, hamısı **Active**.
☐ 6. **Model view-da səliqə:** `Sifarisler`-i ortaya-aşağıya, 4 kataloqu yuxarıya və yanlara çək. Ulduz görünsün. Bunun ekran şəklini təqdimat üçün saxla.
☐ 7. **`_Ölçülər` cədvəlini yarat** və 12 ölçünü **5.1 → 5.12 sırası ilə** əlavə et (bölmə 4 və 5). Hər birinə formatı ver (bölmə 6 cədvəli).
☐ 8. **İyerarxiya** (bölmə 3) — istəyə görə, tövsiyə olunur.
☐ 9. **Sütunları gizlət və Don't summarize** (bölmə 7).
☐ 10. **Yoxla:** boş səhifəyə bir neçə **Card** at (`Gəlir`, `Sifariş sayı`, `Ləğv faizi`, `Orta çek`, `Orta reytinq`). Rəqəmlər bölmə 6 cədvəli ilə eyni olmalıdır. Sonra **Table** vizualı qur: sətirdə `Tarix[Ay]`, dəyərlərdə `Gəlir` və `MoM artım %`. 6.1 ilə müqayisə et. Hava üçün 6.3 ilə müqayisə et. Yoxlamadan sonra bu səhifəni silə bilərsən.
☐ 11. Fərq çıxsa: **ölçünün adını, DAX kodunu, gördüyün rəqəmi və vizualda nə seçildiyini** Claude-a göndər.

## Yoxlanmayanlar
- **DAX burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. Kod mətn kimi yazılıb, rəqəmlər Python-dan (`scripts/03_model.py`) gəlir. Python ölçülərin DAX-dakı məntiqini addım-addım təkrarlayır: eyni filtrlər, boş xanalar eyni cür ötürülür.
- Filtrsiz kartda `Keçən ayın gəliri` = 1 979 736,97 AZN gözləntisi `DATEADD`-in "Tarix cədvəlində olmayan tarixləri qaytarmır" davranışına əsaslanır. Power BI-da yoxlanmayıb. Dashboard-a təsiri yoxdur, çünki bu ölçü yalnız ay səviyyəsində istifadə olunur.
- `MoM artım %` ölçüsü `HASONEVALUE ( Tarix[İl-Ay] )` ilə qorunur: rüb və ya il səviyyəsində boş qalır. Rüb üzrə artım lazım olsa, ayrıca ölçü yazmaq lazımdır.
- 45 dəqiqəlik gecikmə həddi bizim fərziyyəmizdir. Datada "vəd edilən vaxt" yoxdur, ona görə FoodGo-nun öz həddi məlum deyil.
- Power BI menyu adları (Mark as date table, Sort by column) Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Köhnə versiyalarda yeri bir az fərqli ola bilər.
