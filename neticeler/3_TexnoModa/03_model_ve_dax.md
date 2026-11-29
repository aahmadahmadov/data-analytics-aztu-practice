# Model və DAX ölçüləri — 3_TexnoModa

## Qısaca (3 cümlə)
Təmiz 5 cədvəli **ulduz sxemi** ilə birləşdirdik: iki fakt cədvəli (`Satislar`, `Qaytarmalar`), ətrafında `Mehsullar`, `Filiallar`, `Kampaniyalar` və DAX ilə yaradılan `Tarix` cədvəli. Bunlara Kateqoriya → Alt-kateqoriya → Məhsul iyerarxiyasını və 26 DAX ölçüsünü əlavə etdik: tapşırığın 9 məcburi ölçüsü, 7 köməkçi və 10 əlavə ölçü (qaytarmadan sonrakı mənfəət, kampaniya effekti və s.). Hər ölçünün düzgün rəqəmini Python ilə hesabladıq: xalis satış **40 788 701,53 AZN**, mənfəət marjası **27,42%**, 2025-in YoY artımı **+16,18%**, kampaniya günlərində gündəlik satış adi gündən **53,06%** çoxdur.

## Nə üçün lazımdır?
Fikirləş ki, əlində iki jurnal var: **satış çekləri** (hər satılan məhsul bir sətir) və **qaytarma qəbzləri**. Bir də ayrıca kataloqlar var: məhsullar siyahısı, filiallar siyahısı, kampaniyalar siyahısı, təqvim. Çekdə yalnız `TM-0054` və `F02` yazılıb. "Bu hansı məhsuldur, hansı kateqoriya, hansı şəhər?" sualı üçün kataloqa baxırsan. **Model** = Power BI-a "çekdəki `TM-0054` kataloqdakı `TM-0054` ilə eynidir" deməkdir.

Model olmasa, "Elektronikanın Gəncədəki satışı" kimi vizual qura bilməzsən. Kateqoriya bir cədvəldədir, şəhər ikincidə, məbləğ isə üçüncüdə.

**Ölçü (measure)** isə "kalkulyator"dur. Hesabatda nə seçirsənsə (il, kateqoriya, filial), düstur yalnız seçilənlər üzrə yenidən hesablanır.

> **Vacib:** DAX kodu bu kompüterdə **işə salınmayıb** (Linux-dur, Power BI yoxdur). Kod mətn kimi yazılıb. Rəqəmlər Python skriptindən gəlir: `scripts/03_model.py`. Power BI-dakı rəqəm aşağıdakı "gözlənilən rəqəm"dən fərqlənsə, **ölçünün adını, DAX kodunu, gördüyün rəqəmi və vizualda nə seçildiyini Claude-a göndər**.

Skripti işə salmaq (repo kökündən, ~2 saniyə):
```bash
.venv/bin/python neticeler/3_TexnoModa/scripts/03_model.py
```
Skript əvvəlcə modeli yoxlayır (`assert`). Sonra ölçüləri filtrsiz, il, ay, kateqoriya, filial, məhsul və kampaniya üzrə hesablayır. Mərhələ 2-nin rəqəmləri ilə üst-üstə düşdüyünü də yoxlayır.

---

## 1. Ulduz sxemi

**Fakt cədvəli** = hər hadisənin bir sətir olduğu əsas cədvəl. **Ölçü cədvəli (dimension)** = hər obyektin (məhsul, filial, gün) bir dəfə yazıldığı kataloq. **Ulduz sxemi** = fakt ortada, kataloqlar ətrafında, hər kataloq fakta bir xətlə bağlıdır. Şəkildə ulduza bənzəyir.

Bizdə **iki fakt** var, ona görə bu bir az "qoşa ulduz"dur. `Tarix` və `Mehsullar` hər iki fakta bağlanır.

```mermaid
erDiagram
    Tarix        ||--o{ Satislar    : "Date → Tarix"
    Mehsullar    ||--o{ Satislar    : "Kod → Mehsul_kodu"
    Filiallar    ||--o{ Satislar    : "Filial_kodu"
    Kampaniyalar ||--o{ Satislar    : "Kampaniya_acari"
    Tarix        ||--o{ Qaytarmalar : "Date → Tarix"
    Mehsullar    ||--o{ Qaytarmalar : "Kod → Mehsul_kodu"

    Satislar {
        text Sifaris_No
        int Setir
        date Tarix FK
        text Filial_kodu FK
        text Mehsul_kodu FK
        int Miqdar
        decimal Vahid_qiymet
        decimal Endirim
        text Odenis
        text Catdirilma
        text Miqdar_menfi_idi
        text Onlayn_alt_kanal
        text Musteri_adi
        text Cins
        int Yas
        text Yas_qrupu
        text Kampaniya_acari FK
        decimal Xalis_satis
        text Setir_acari
    }
    Qaytarmalar {
        text Qaytarma_ID
        text Sifaris_No
        int Setir
        date Tarix FK
        text Mehsul_kodu FK
        int Say
        text Sebeb
        decimal Geri_odenis
        text Setir_acari
    }
    Mehsullar {
        text Kod PK
        text Mehsul_adi
        text Kateqoriya_yolu
        text Brend
        decimal Maya_deyeri
        decimal Siyahi_qiymeti
        text Kateqoriya
        text Alt_kateqoriya
        text Nov
        text Mehsul_kod
    }
    Filiallar {
        text Filial_kodu PK
        text Filial_adi
        text Seher
        date Acilis_tarixi
        decimal Sahe_m2
        int Isci_sayi
        text Kanal
    }
    Kampaniyalar {
        text Kampaniya
        date Baslama
        date Bitme
        decimal Endirim
        text Ehate
        text Kampaniya_acari PK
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
        text Kampaniya
        text Gun_novu
    }
```
(Mermaid diaqramında Azərbaycan hərfləri və boşluq işlənə bilmədiyi üçün sütun adları latın hərfləri ilə yazılıb. Power BI-da real adlar belədir: `Məhsul kodu`, `Xalis satış`, `Kampaniya açarı`, `Gün növü` və s.)

### Əlaqələr cədvəli
**1:\*** (bir-çox) = kataloqda hər kod **bir** dəfə var, faktda isə **çox** dəfə ola bilər (bir məhsulun minlərlə satışı olur). **Single** (tək istiqamət) = filtr yalnız kataloqdan fakta axır. Kateqoriya seçəndə satışlar süzülür, əksinə yox.

| # | "1" tərəfi (kataloq) | "\*" tərəfi (fakt) | Kardinallıq | İstiqamət | Bağlanmayan sətir |
|---|---|---|---|---|---|
| 1 | `Tarix[Date]` (762) | `Satislar[Tarix]` | 1:\* | Single | 0 |
| 2 | `Mehsullar[Kod]` (146) | `Satislar[Məhsul kodu]` | 1:\* | Single | 0 |
| 3 | `Filiallar[Filial kodu]` (6) | `Satislar[Filial kodu]` | 1:\* | Single | 0 |
| 4 | `Kampaniyalar[Kampaniya açarı]` (11) | `Satislar[Kampaniya açarı]` | 1:\* | Single | 0 (boş açarlı 111 782 sətir = kampaniyasız satış, bu normaldır) |
| 5 | `Tarix[Date]` (762) | `Qaytarmalar[Tarix]` | 1:\* | Single | 0 |
| 6 | `Mehsullar[Kod]` (146) | `Qaytarmalar[Məhsul kodu]` | 1:\* | Single | 0 |

Skript bunu yoxlayır: hər "1" tərəfindəki açar unikaldır və faktdakı hər açar kataloqda var.

### Qəbul edilən qərarlar

| # | Sual | Qərar | Niyə |
|---|---|---|---|
| M1 | `Qaytarmalar` hara bağlansın? | **İkinci fakt cədvəli.** Yalnız `Tarix` və `Mehsullar` ilə bağlanır | Qaytarma ayrıca hadisədir: öz tarixi, öz səbəbi, öz məbləği var. `Satislar` ilə **birbaşa** (fakt-fakt) əlaqə qurmuruq. O, Power BI-da 1:1 və iki istiqamətli olur, filtrlər gözlənilməz yollarla axır. Yeni başlayan üçün çaşdırıcıdır. `Sətir açarı` sütunu hər iki cədvəldə yoxlama üçün qalır, amma əlaqə yoxdur |
| M2 | Tarix cədvəli harada bitsin? | **2024-01-01 — 2026-01-31** (762 gün) | Satış 2025-12-31-də bitir, amma 94 qaytarma (14 755,64 AZN) 2026-01-13-ə qədər gedir. Cədvəl 2025-12-31-də bitsəydi, bu qaytarmalar heç bir tarixə bağlanmazdı və zaman vizuallarında itərdi. Bütün 2026-nı (365 gün) əlavə etmədik, çünki onda boş 11 ay yaranardı. Son tarixi `EOMONTH` funksiyası (ayın son günü) avtomatik tapır |
| M3 | Mənfəət qaytarmalarla necə? | **İki ölçü:** `Mənfəət` (satış anında) və `Qaytarmadan sonra mənfəət` | Tapşırıq "mənfəət" deyir, ən sadə tərif satış anındakıdır: xalis satış − maya. Qaytarmanın təsirini ayrıca ölçü göstərir. Belə olanda hər iki rəqəmi müqayisə etmək olur (bax 5.22) |
| M4 | Kampaniya effekti necə ölçülsün? | `Tarix` cədvəlinə 2 sütun: `Kampaniya` (adı) və `Gün növü` (`Kampaniya günü` / `Adi gün`). Ölçü: kampaniya günündə gündəlik satış adi gündən neçə % çoxdur | "Kampaniya günüdür, ya yox?" **günün** xüsusiyyətidir (ay adı kimi). Vizualın oxuna və ya slicer-ə qoymaq üçün sütun lazımdır, ölçü oxa qoyula bilmir. Bu sütunlar Tarix-in DAX kodunun içindədir, ayrıca hesablanmış sütun deyil |
| M5 | Kampaniya iki cür bağlanır, fərq nədir? | `Kampaniyalar` → `Satislar[Kampaniya açarı]` = **endirim alan satış**. `Tarix[Kampaniya]` = **kampaniya gedən gün** | Məsələn, "Məktəbə qayıdış" yalnız `Geyim > Uşaq`-a aiddir. O günlərdə telefon satışı da olur, amma endirimsiz. `Kampaniya satışı` ölçüsü birincini, `Kampaniya effekti %` ikincini istifadə edir |
| M6 | Sifariş necə sayılır? | `DISTINCTCOUNT ( Satislar[Sifariş No] )` | Bir sifarişdə 1–4 sətir (məhsul) olur. Sətirləri saysaq, səbət kiçik çıxar. Skript yoxlayır: hər sifariş bir filiala və bir günə aiddir |
| M7 | Top-N və iyerarxiyada məhsul adı | `Mehsullar[Məhsul (kod)]`, `Məhsul adı` yox | 26 məhsulun adı təkrarlanır (`Moda Line Don Air` iki fərqli məhsuldur: TM-0087 və TM-0095). `Məhsul adı` vizualda onları birləşdirərdi |

**Qəsdən qurulmayan əlaqələr:**
- `Satislar[Sətir açarı]` ↔ `Qaytarmalar[Sətir açarı]` — M1-ə bax. **Power BI bunu yükləmə zamanı özü yarada bilər** (sütun adları eynidir). Varsa, sil (aşağıda, "Power BI-da sən nə etməlisən", addım 5).
- `Filiallar` → `Qaytarmalar` — qaytarmada filial sütunu yoxdur. Bu, aşağıdakı vacib məhdudiyyəti yaradır.

> **Diqqət — qaytarma ölçüləri filial, kanal və kampaniya üzrə işləmir.** `Qaytarmalar` yalnız `Tarix` və `Mehsullar` ilə bağlıdır. Ona görə 5.16–5.22-dəki ölçüləri yalnız **tarix, kateqoriya, məhsul və `Qaytarmalar[Səbəb]`** üzrə istifadə et. Onları `Filiallar[Filial adı]`, `Filiallar[Kanal]`, `Kampaniyalar[...]`, `Satislar[Ödəniş]` kimi sahələrlə vizuala qoysan, **hər sətirdə eyni ümumi rəqəm** görünəcək (məsələn, hər filialda `Geri ödəniş` = 1 476 835,53). Bu səhvdir. Tapşırığın sualı ("Hansı məhsullar çox qaytarılır və niyə?") məhsul və səbəb üzrədir, ona görə bu model kifayətdir. Filial üzrə qaytarma lazım olsa, `Qaytarmalar`-a Power Query-də `Filial kodu` sütunu əlavə etmək olar. Bu, mərhələ 2-yə dəyişiklikdir, Claude-dan istə.

---

## 2. Tarix cədvəli (DAX)

**Tarix cədvəli** = hər gün üçün bir sətir olan təqvim. İki səbəbə görə lazımdır: (1) "keçən il" kimi zaman ölçüləri (`SAMEPERIODLASTYEAR`) yalnız boşluqsuz, tam təqvimlə düz işləyir; (2) ay adı, rüb, həftənin günü, kampaniya günü kimi sütunlar bir yerdə durur.

Aralıq: satışın ilk ilinin 1 yanvarı (**2024-01-01**) → son qaytarmanın ayının son günü (**2026-01-31**). Nəticə: **762 sətir** (2024 = 366 gün, çünki uzun ildir; 2025 = 365; 2026-Yanvar = 31). Bunların 136-sı kampaniya günü, 626-sı adi gündür.

**Modeling → New table**, aşağıdakını yapışdır:
```dax
Tarix =
VAR IlkTarix = DATE ( YEAR ( MIN ( Satislar[Tarix] ) ), 1, 1 )
VAR SonTarix = EOMONTH ( MAX ( Qaytarmalar[Tarix] ), 0 )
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
    "Həftəsonu", IF ( WEEKDAY ( [Date], 2 ) >= 6, "Həftəsonu", "İş günü" ),
    "Kampaniya",
        VAR Gun = [Date]
        RETURN
            MAXX (
                FILTER ( Kampaniyalar, Kampaniyalar[Başlama] <= Gun && Kampaniyalar[Bitmə] >= Gun ),
                Kampaniyalar[Kampaniya]
            ),
    "Gün növü",
        VAR Gun = [Date]
        RETURN
            IF (
                ISEMPTY ( FILTER ( Kampaniyalar, Kampaniyalar[Başlama] <= Gun && Kampaniyalar[Bitmə] >= Gun ) ),
                "Adi gün",
                "Kampaniya günü"
            )
)
```
Bu kod nə edir:
- `VAR IlkTarix = ...` — `VAR` aralıq nəticəyə ad verir, `RETURN` son nəticəni qaytarır. `MIN` ən kiçik satış tarixini tapır (2024-01-01). `YEAR` ondan ili götürür, `DATE(il, 1, 1)` həmin ilin 1 yanvarını qurur.
- `EOMONTH(tarix, 0)` — tarixin düşdüyü **ayın son gününü** qaytarır. `MAX ( Qaytarmalar[Tarix] )` = 2026-01-13, nəticə 2026-01-31.
- `CALENDAR(başlanğıc, son)` — iki tarix arasında hər gün üçün bir sətir olan `Date` sütunu yaradır.
- `ADDCOLUMNS(cədvəl, "ad", düstur, ...)` — cədvələ yeni sütunlar əlavə edir.
- `QUARTER` rübü (1–4), `MONTH` ayı (1–12), `WEEKDAY(..., 2)` həftənin gününü verir (2 = bazar ertəsi 1-dir).
- `SWITCH(dəyər, 1, "Yanvar", 2, "Fevral", ...)` — rəqəmə uyğun mətni seçir.
- `FORMAT([Date], "YYYY-MM")` — tarixi `2025-03` kimi mətnə çevirir.
- `IF(şərt, a, b)` — şərt doğrudursa `a`, deyilsə `b`.
- `FILTER(cədvəl, şərt)` — cədvəldən şərtə uyğun sətirləri saxlayır. Burada: "bu gün başlama ilə bitmə arasındadırsa, həmin kampaniyanı saxla".
- `MAXX(cədvəl, sütun)` — cədvəlin hər sətrində sütuna baxır və ən böyüyünü qaytarır. Kampaniyalar üst-üstə düşmədiyi üçün (skript yoxlayır) FILTER ya 1 sətir qaytarır, ya 0. Deməli, `MAXX` sadəcə həmin kampaniyanın adını götürür. Kampaniya yoxdursa, nəticə boşdur (BLANK).
- `ISEMPTY(cədvəl)` — cədvəldə heç bir sətir yoxdursa `TRUE` qaytarır. Yəni: "heç bir kampaniya tapılmadı → Adi gün".
- `&&` — "və" (iki şərt birlikdə doğru olmalıdır).

Kampaniyasız günlərdə `Kampaniya` sütunu boşdur, vizualda `(Blank)` kimi görünür. Kampaniya vizuallarında onu filtrlə çıxar (**Filters → Kampaniya → (Blank)-ın işarəsini götür**).

### Ayları təqvim sırası ilə sıralamaq (Sort by Column)
Əks halda Power BI ayları əlifba ilə düzür: Aprel, Avqust, Dekabr... Bu səhvdir.

☐ Solda **Table view** (cədvəl ikonu) → sağda `Tarix` cədvəli → `Ay` sütununun başlığına bas.
☐ Yuxarıda **Column tools → Sort by column → Ay nömrəsi**.
☐ Eynisini `Həftənin günü` üçün et: **Sort by column → Həftənin günü nömrəsi**.
(`Rüb` = Q1…Q4 və `İl-Ay` = 2024-01… əlifba ilə də düz sıralanır, onlara lazım deyil.)

### Mark as Date Table
Power BI-a "rəsmi təqvim budur" deməkdir. Bundan sonra `SAMEPERIODLASTYEAR` kimi funksiyalar bu cədvəllə işləyir.

☐ **Table view** → `Tarix` cədvəlini seç → **Table tools → Mark as date table**.
☐ Açılan pəncərədə **Date column = `Date`** seç. "Validated successfully" yazısı çıxmalıdır → **OK**.
(Yeni versiyalarda bu düymə açar kimi görünür: aç, sonra sütunu seç.)

### Avtomatik tarix cədvəllərini söndür
Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz təqvimimiz var, ona görə bu artıqdır.
☐ **File → Options and settings → Options → CURRENT FILE → Data Load → Time intelligence → "Auto date/time"** işarəsini götür → OK.

---

## 3. İyerarxiyalar

**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni. Vizualda aşağı ox (**drill down**) düyməsi ilə bir səviyyə aşağı enmək olur: Elektronika → Telefonlar → konkret smartfon.

### 3.1. Kateqoriya iyerarxiyası (tapşırıq tələb edir)
Səviyyələr: **Kateqoriya** (3) → **Alt-kateqoriya** (10) → **Məhsul (kod)** (146).

☐ Sağda **Data** panelində `Mehsullar` cədvəlini aç → `Kateqoriya` sütununa sağ klik → **Create hierarchy**. `Kateqoriya Hierarchy` adlı yeni element yaranır.
☐ `Alt-kateqoriya` sütununa sağ klik → **Add to hierarchy → Kateqoriya Hierarchy**.
☐ `Məhsul (kod)` sütununa sağ klik → **Add to hierarchy → Kateqoriya Hierarchy**.
☐ `Kateqoriya Hierarchy`-yə sağ klik → **Rename** → `Kateqoriya iyerarxiyası`.
☐ Yoxla: iyerarxiyanı aç, sıra belə olmalıdır: `Kateqoriya`, `Alt-kateqoriya`, `Məhsul (kod)`. Sıra səhvdirsə, səviyyəni dartıb yerinə çək.

**Necə işlədilir (yoxlama üçün):** **Clustered bar chart** qoy → **Y-axis**-ə `Kateqoriya iyerarxiyası`-nı at, **X-axis**-ə `[Xalis satış]` ölçüsünü. Vizualın üstündə oxlar görünəcək. **⬇ (Turn on drill down)** düyməsini bas, sonra `Elektronika` zolağına bas. Onun 4 alt-kateqoriyası açılır (Telefonlar 12 515 600,07; Kompüter 9 531 539,76; Ev texnikası 4 457 080,82; Audio 3 519 549,90). **⬆** düyməsi geri qaytarır.

`Növ` sütunu (məs. `Smartfon`) iyerarxiyaya qatılmır. Tapşırıq 3 səviyyə deyir. Üstəlik, 32 aksesuar məhsulunda `Növ` = `Alt-kateqoriya` (bax `02_temizleme.md`, Q3), yəni bu səviyyə təkrar olardı. Lazım olsa, slicer kimi istifadə et.

### 3.2. Tarix iyerarxiyası (tövsiyə olunur)
☐ `Tarix` cədvəlində `İl` → **Create hierarchy**, sonra `Rüb`, `Ay`, `Date` sütunlarını bu sıra ilə **Add to hierarchy** et. Adını `Tarix iyerarxiyası` qoy.

---

## 4. `_Ölçülər` cədvəli
Bütün ölçüləri bir "qovluqda" saxlamaq üçün boş cədvəl yaradırıq. Belə olanda ölçüləri axtarmaq lazım gəlmir.

☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.
☐ Sağda **Data** panelində `_Ölçülər` cədvəlini seç → **Home → New measure** (və ya **Table tools → New measure**). Formula çubuğu açılır, ölçünün kodunu yapışdır → Enter.
☐ Hər ölçü üçün təkrarla. Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
☐ İlk ölçü yarandıqdan sonra `_Ölçülər` cədvəlindəki boş `Column1` sütununa sağ klik → **Delete from model**. Cədvəl kalkulyator ikonu ilə siyahının ən yuxarısına keçir.
☐ Hər ölçünün formatını təyin et: ölçünü seç → **Measure tools → Format** sahəsinə 6-cı bölmədəki format mətnini yaz (məs. `#,0.00 "AZN"`). Siyahıda yoxdursa, `Custom` seç və format mətnini yapışdır.

**Çoxlu ölçü üçün qovluqlar (istəyə görə):** ölçünü seç → **Properties → Display folder**-ə yaz: `1 Satış`, `2 Mənfəət`, `3 Qaytarma`, `4 Zaman`, `5 Top-N`, `6 Kampaniya`. Ölçülər qovluqlara düzülür.

---

## 5. DAX ölçüləri

Tapşırıq 8 ölçü adını çəkir (Top-N iki ölçüdür) + "və s.". Bizdə **26** ölçü var:
- **9 məcburi**: Xalis satış, Mənfəət, Mənfəət marjası, Qaytarma faizi, Orta səbət dəyəri, Onlayn payı, YoY artım %, Məhsul reytinqi, Top 10 məhsulun satışı.
- **7 köməkçi** (başqa ölçülər onlardan istifadə edir): Maya dəyəri, Sifariş sayı, Satış sətri sayı, Keçən ilin xalis satışı, Qaytarma sayı, Geri ödəniş, Qaytarılan malın maya dəyəri.
- **10 əlavə**: Brüt satış, Endirim məbləği, Satılan ədəd, Qaytarma faizi (məbləğlə), Qaytarmadan sonra xalis satış, Qaytarmadan sonra mənfəət, Kampaniya satışı, Kampaniya payı %, Gündəlik orta satış, Kampaniya effekti %.

Kodu ölçü-ölçü yapışdır. **Sıra vacibdir:** sonrakı ölçülər əvvəlkilərə istinad edir (məs. `[Xalis satış]`).

### Qrup 1 — Satış

#### 5.1. Xalis satış (məcburi)
```dax
Xalis satış = SUM ( Satislar[Xalis satış] )
```
`SUM` — sütunu toplayır. `Xalis satış` sütunu Power Query-də hazırlanıb: `Miqdar × Vahid qiymət × (1 − Endirim)`, yəni **endirimdən sonrakı** məbləğ (bax `02_temizleme.md`, Q15).

#### 5.2. Brüt satış (əlavə)
```dax
Brüt satış = SUMX ( Satislar, Satislar[Miqdar] * Satislar[Vahid qiymət] )
```
`SUMX(cədvəl, düstur)` — cədvəlin **hər sətri üçün** düsturu hesablayır, sonra nəticələri toplayır. Burada hər sətirdə `Miqdar × Vahid qiymət` (endirimsiz məbləğ), sonra cəm. `SUM` yalnız hazır sütunu toplaya bilir, `SUMX` isə əvvəlcə sətirdə vurma edir.

#### 5.3. Endirim məbləği (əlavə)
```dax
Endirim məbləği = [Brüt satış] - [Xalis satış]
```
Müştəriyə endirim kimi verilən pul. Kampaniyaların "bahasını" göstərir.

#### 5.4. Satılan ədəd (əlavə)
```dax
Satılan ədəd = SUM ( Satislar[Miqdar] )
```

#### 5.5. Satış sətri sayı (köməkçi)
```dax
Satış sətri sayı = COUNTROWS ( Satislar )
```
`COUNTROWS` — cədvəldəki sətirləri sayır. Bir sətir = sifarişdə bir məhsul.

#### 5.6. Sifariş sayı (köməkçi)
```dax
Sifariş sayı = DISTINCTCOUNT ( Satislar[Sifariş No] )
```
`DISTINCTCOUNT` — sütunda **neçə fərqli** dəyər olduğunu sayır. Eyni sifariş nömrəsi 3 sətirdə olsa, 1 dəfə sayılır.

#### 5.7. Orta səbət dəyəri (məcburi)
```dax
Orta səbət dəyəri = DIVIDE ( [Xalis satış], [Sifariş sayı] )
```
`DIVIDE(a, b)` — `a / b` hesablayır. `b` sıfır və ya boş olanda xəta əvəzinə boş qaytarır. Ona görə hər bölmədə `/` yox, `DIVIDE` yazırıq. **Səbət** = bir sifariş (müştərinin bir dəfəyə aldığı hər şey).

#### 5.8. Onlayn payı (məcburi) — `VAR / RETURN`
```dax
Onlayn payı =
VAR OnlaynSatis = CALCULATE ( [Xalis satış], Filiallar[Kanal] = "Onlayn" )
VAR ButunKanallar = CALCULATE ( [Xalis satış], ALL ( Filiallar ) )
RETURN
    DIVIDE ( OnlaynSatis, ButunKanallar )
```
- `CALCULATE(ölçü, filtr)` — ölçünü **başqa filtrlə** hesablayır. DAX-ın ən vacib funksiyasıdır. Birinci sətir: "xalis satışı hesabla, amma yalnız onlayn filial üzrə".
- `ALL(cədvəl)` — o cədvəldəki bütün filtrləri ləğv edir ("hamısı"). İkinci sətir: "filial seçimindən asılı olmayaraq bütün kanalların satışı".
- `VAR` iki aralıq nəticəyə ad verir, `RETURN` onları bölür. Kod oxunaqlı olur.

Harada işlədilir: il, ay, kateqoriya, məhsul üzrə ("2025-də onlayn payı neçədir?"). `Filiallar[Kanal]` və ya `Filial adı` ilə vizualda mənasızdır: hər sətirdə eyni ümumi pay görünür. Kanal müqayisəsi üçün `[Xalis satış]`-ı `Kanal` üzrə qoy.

### Qrup 2 — Mənfəət

#### 5.9. Maya dəyəri (köməkçi)
```dax
Maya dəyəri = SUMX ( Satislar, Satislar[Miqdar] * RELATED ( Mehsullar[Maya dəyəri] ) )
```
`RELATED(sütun)` — əlaqə xətti ilə "1" tərəfindəki cədvələ gedib həmin sətrin dəyərini gətirir (Excel-dəki VLOOKUP kimi). Burada: hər satış sətri üçün məhsulun maya dəyərini `Mehsullar`-dan götürür, miqdara vurur. `SUMX` nəticələri toplayır. Bu ölçü `Mehsullar → Satislar` əlaqəsi olmadan işləmir.

#### 5.10. Mənfəət (məcburi)
```dax
Mənfəət = [Xalis satış] - [Maya dəyəri]
```
**Satış anındakı** mənfəət: müştəridən alınan pul minus malın bizə olan dəyəri. Qaytarmalar burada nəzərə alınmır (onlar 5.22-dədir).

#### 5.11. Mənfəət marjası (məcburi)
```dax
Mənfəət marjası = DIVIDE ( [Mənfəət], [Xalis satış] )
```
**Marja** = hər 1 AZN satışdan neçə qəpik mənfəət qalır. 27,42% = hər 100 AZN-dən 27,42 AZN.

### Qrup 3 — Zaman (YoY)

#### 5.12. Keçən ilin xalis satışı (köməkçi)
```dax
Keçən ilin xalis satışı = CALCULATE ( [Xalis satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )
```
`SAMEPERIODLASTYEAR(tarix sütunu)` — seçilmiş tarixləri **bir il geri** çəkir. 2025-Mart seçiləndə 2024-Martın günlərini qaytarır. Yalnız **Mark as date table** edilmiş tarix cədvəli ilə etibarlı işləyir.

#### 5.13. YoY artım % (məcburi) — `VAR / RETURN`
**YoY (year over year)** = bu ilin keçən ilin eyni dövrünə nisbətən dəyişməsi.
```dax
YoY artım % =
VAR BuIl = [Xalis satış]
VAR KecenIl = [Keçən ilin xalis satışı]
RETURN
    IF (
        HASONEVALUE ( Tarix[İl] ) && NOT ISBLANK ( BuIl ),
        DIVIDE ( BuIl - KecenIl, KecenIl )
    )
```
- `HASONEVALUE(sütun)` — həmin yerdə sütunun **tək bir** dəyəri varsa `TRUE` qaytarır. Burada: "yalnız bir il görünürsə hesabla". Filtrsiz kartda (2024 + 2025 birlikdə) YoY mənasızdır, ona görə boş qalır. Ay səviyyəsində də işləyir (bir ay = bir il).
- `ISBLANK(dəyər)` — dəyər boşdursa `TRUE`. `NOT` onu tərsinə çevirir. **Niyə lazımdır:** 2026-Yanvarda satış yoxdur (yalnız qaytarma var). Bu yoxlama olmasa, 2026 sətrində **−100%** görünərdi.
- 2024-də `KecenIl` boşdur (2023 datası yoxdur), `DIVIDE` boş qaytarır. Bu düzdür.
- **Sumqayıt Park (F05)** 2025-04-01-də açılıb. Onun 2025 YoY-i boşdur. Amma **fiziki kanalın** YoY-i (−1,51%) F05-in yeni satışını da içinə alır. F05-siz eyni filialların fiziki satışı **−14,21%** düşüb (13 272 618,16 → 11 387 121,01 AZN). Təqdimatda bunu ayrıca de.

### Qrup 4 — Top-N məhsullar

#### 5.14. Məhsul reytinqi (məcburi, Top-N)
```dax
Məhsul reytinqi =
IF (
    HASONEVALUE ( Mehsullar[Məhsul (kod)] ),
    RANKX ( ALLSELECTED ( Mehsullar[Məhsul (kod)] ), [Xalis satış] )
)
```
- `RANKX(siyahı, ölçü)` — siyahıdakı hər element üçün ölçünü hesablayır və sıra nömrəsi verir (ən böyük = 1).
- `ALLSELECTED(sütun)` — vizualın öz sətir filtrini götürür, amma slicer-də seçilənləri saxlayır. Nəticə: kateqoriya slicer-ində `Geyim` seçsən, reytinq yalnız geyim məhsulları arasında olur.
- `HASONEVALUE` — cəm sətrində və kartda reytinq mənasızdır, boş qalır.

**Top 10 cədvəli necə qurulur:** **Table** vizualı → `Mehsullar[Məhsul (kod)]`, `[Xalis satış]`, `[Məhsul reytinqi]`. Sonra **Filters** panelində `Məhsul (kod)` → **Filter type: Top N** → **Show items: Top 10** → **By value**-ya `[Xalis satış]`-ı at → **Apply filter**.

#### 5.15. Top 10 məhsulun satışı (məcburi, Top-N)
```dax
Top 10 məhsulun satışı =
CALCULATE ( [Xalis satış], TOPN ( 10, ALL ( Mehsullar[Məhsul (kod)] ), [Xalis satış] ) )
```
`TOPN(N, siyahı, ölçü)` — siyahıdan ölçüsü ən böyük olan N elementi seçir. `ALL(Mehsullar[Məhsul (kod)])` bütün 146 məhsulu verir, `TOPN` ən çox satılan 10-u seçir, `CALCULATE` yalnız onların satışını toplayır. Kartda "satışın neçə hissəsi 10 məhsuldan gəlir" sualına cavabdır.

### Qrup 5 — Qaytarma
Bu qrupdakı ölçüləri **filial, kanal, kampaniya üzrə istifadə etmə** (bax bölmə 1, "Diqqət"). Qaytarma öz tarixi ilə sayılır (satış tarixi ilə yox). Məsələn, 2025-12-28-də satılıb 2026-01-05-də qaytarılan məhsul 2026-Yanvarın qaytarmasıdır.

#### 5.16. Qaytarma sayı (köməkçi)
```dax
Qaytarma sayı = COUNTROWS ( Qaytarmalar )
```

#### 5.17. Geri ödəniş (köməkçi)
```dax
Geri ödəniş = SUM ( Qaytarmalar[Geri ödəniş] )
```

#### 5.18. Qaytarma faizi (məcburi)
```dax
Qaytarma faizi = DIVIDE ( [Qaytarma sayı], [Satış sətri sayı] )
```
Hər 100 satılan məhsul sətrindən neçəsi qaytarılıb. Satış **sətri** ilə bölürük, çünki hər qaytarma bir satış sətrinə aiddir (`Sətir açarı`). Sifariş sayı ilə bölsək, "sifarişin bir hissəsi qaytarıldı" ilə "bütün sifariş qaytarıldı" qarışardı.

#### 5.19. Qaytarma faizi (məbləğlə) (əlavə)
```dax
Qaytarma faizi (məbləğlə) = DIVIDE ( [Geri ödəniş], [Xalis satış] )
```
Satış pulunun neçə faizi geri qaytarılıb. Sətirlə faizdən (4,70%) kiçikdir (3,62%), çünki əsasən **ucuz** məhsullar (geyim) qaytarılır.

#### 5.20. Qaytarılan malın maya dəyəri (köməkçi)
```dax
Qaytarılan malın maya dəyəri = SUMX ( Qaytarmalar, Qaytarmalar[Say] * RELATED ( Mehsullar[Maya dəyəri] ) )
```
5.9 ilə eyni məntiq, amma `Qaytarmalar` cədvəli üzrə. Bu ölçü `Mehsullar → Qaytarmalar` əlaqəsi olmadan işləmir.

#### 5.21. Qaytarmadan sonra xalis satış (əlavə)
```dax
Qaytarmadan sonra xalis satış = [Xalis satış] - [Geri ödəniş]
```
Şirkətin cibində qalan satış pulu.

#### 5.22. Qaytarmadan sonra mənfəət (əlavə) — `VAR / RETURN`
```dax
Qaytarmadan sonra mənfəət =
VAR SatisQaytarmadanSonra = [Xalis satış] - [Geri ödəniş]
VAR MayaQaytarmadanSonra = [Maya dəyəri] - [Qaytarılan malın maya dəyəri]
RETURN
    SatisQaytarmadanSonra - MayaQaytarmadanSonra
```
**Sadə nümunə:** müştəri 100 AZN-ə köynək alır (maya dəyəri 70 AZN). Satış anında mənfəət **30 AZN**-dir. Sonra köynəyi qaytarır: biz 100 AZN geri veririk, amma köynək rəfə qayıdır. Yəni həm satış (100), həm maya (70) geri gedir. Mənfəət **0** olur. 100 AZN itirmirik, 30 AZN mənfəəti itiririk.

**Fərziyyə:** qaytarılan hər mal yenidən satıla bilər (anbara qayıdır). Datada malın sonrakı taleyi yazılmayıb. "Qüsurlu məhsul", "İşləmir", "Batareya şişib" səbəbli qaytarmalarda mal real həyatda silinə bilər. Onda itki bizim rəqəmdən böyük olar. Təqdimatda bu fərziyyəni de.

### Qrup 6 — Kampaniya effektivliyi

#### 5.23. Kampaniya satışı (əlavə)
```dax
Kampaniya satışı = CALCULATE ( [Xalis satış], NOT ISBLANK ( Satislar[Kampaniya açarı] ) )
```
Kampaniya endirimi ilə satılan malların xalis satışı. `Kampaniya açarı` boşdursa, satış kampaniyasızdır (Power Query onu `null` yazır, DAX-da bu BLANK-dır).

#### 5.24. Kampaniya payı % (əlavə)
```dax
Kampaniya payı % = DIVIDE ( [Kampaniya satışı], [Xalis satış] )
```

#### 5.25. Gündəlik orta satış (əlavə)
```dax
Gündəlik orta satış = DIVIDE ( [Xalis satış], DISTINCTCOUNT ( Satislar[Tarix] ) )
```
Satış olan bir günün orta xalis satışı. Satış olan günləri sayırıq, `Tarix` cədvəlinin günlərini yox. Səbəb: `Tarix`-də satışı olmayan 2026-Yanvar da var (skript yoxlayır: 2024–2025-in 731 gününün hamısında satış var).

`Tarix[Gün növü]` ilə cədvəldə qoysan, kampaniya günü və adi gün yan-yana görünür.

#### 5.26. Kampaniya effekti % (əlavə) — `VAR / RETURN`
```dax
Kampaniya effekti % =
VAR KampaniyaGunu =
    CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Kampaniya günü" )
VAR AdiGun =
    CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Adi gün", ALL ( Tarix[Kampaniya] ) )
RETURN
    IF ( NOT ISBLANK ( KampaniyaGunu ), DIVIDE ( KampaniyaGunu - AdiGun, AdiGun ) )
```
**Nə göstərir:** kampaniya günündə gündəlik satış adi gündən neçə faiz çoxdur. +53% = kampaniya günü adi gündən 1,53 dəfə çox satılır.
- `ALL ( Tarix[Kampaniya] )` — **niyə lazımdır:** cədvəldə sətir `Black Friday` olanda filtr "yalnız Black Friday günləri" deyir. Adi gün Black Friday günü ola bilməz, filtr ləğv edilməsə, `AdiGun` boş olardı. `ALL` bu filtri götürür. Müqayisə həmişə adi günlərin ortası ilə olur.
- `İl` filtri qalır. 2024-ün Black Friday-i 2024-ün adi günü ilə, 2025-inki 2025-in adi günü ilə müqayisə olunur.
- `IF ( NOT ISBLANK ( KampaniyaGunu ) ...)` — kampaniyası olmayan ayda (məs. 2025-Yanvar) nəticə **boş** olur, −100% yox.

**Məhdudiyyət (təqdimatda de):** bu ölçü kampaniyanın **günü** ilə adi günü müqayisə edir. Kampaniyanın əhatəsini nəzərə almır. "Məktəbə qayıdış" yalnız uşaq geyiminə aiddir, amma o günlərdə bütün mağazanın satışı ölçülür. Ona görə onun effekti kiçik görünür (+15–19%). Dəqiq baxmaq üçün slicer-də kateqoriya seç (məs. `Geyim`). Mövsüm təsiri də ayrılmır: dekabr təbii olaraq güclü aydır, "Yeni il" effektinin bir hissəsi mövsümdən gəlir.

---

## 6. Ölçülər cədvəli və cavab açarı

**"Power BI kartında bu rəqəmi görməlisən"** — **Card** vizualına ölçünü at, heç bir filtr/slicer seçmə. Rəqəmlər `scripts/03_model.py`-nin çıxışıdır.

Kart rəqəmi `40.79M` kimi qısa göstərirsə: vizualı seç → **Format → Visual → Callout value → Display units = None**. Ondalıq ayırıcı (vergül və ya nöqtə) Windows-un dil ayarından asılıdır, rəqəm eynidir. `0.0%` formatı bir rəqəm göstərir. Aşağıda dəqiq dəyər də yazılıb.

| # | Ölçü | DAX (qısa) | Format | Nə göstərir | Gözlənilən rəqəm (filtrsiz kart) |
|---|---|---|---|---|---|
| 5.1 | Xalis satış | `SUM ( Satislar[Xalis satış] )` | `#,0.00 "AZN"` | Endirimdən sonrakı satış | **40 788 701,53 AZN** |
| 5.2 | Brüt satış | `SUMX ( Satislar, Miqdar * Vahid qiymət )` | `#,0.00 "AZN"` | Endirimsiz satış | **43 261 327,25 AZN** |
| 5.3 | Endirim məbləği | `[Brüt satış] - [Xalis satış]` | `#,0.00 "AZN"` | Müştəriyə verilən endirim | **2 472 625,72 AZN** |
| 5.4 | Satılan ədəd | `SUM ( Satislar[Miqdar] )` | `#,0` | Neçə ədəd mal satılıb | **157 875** |
| 5.5 | Satış sətri sayı | `COUNTROWS ( Satislar )` | `#,0` | Neçə satış sətri (sifarişdə məhsul) | **139 014** |
| 5.6 | Sifariş sayı | `DISTINCTCOUNT ( Satislar[Sifariş No] )` | `#,0` | Neçə sifariş (səbət) | **91 453** |
| 5.7 | Orta səbət dəyəri | `DIVIDE ( [Xalis satış], [Sifariş sayı] )` | `#,0.00 "AZN"` | Bir sifarişin orta məbləği | **446,01 AZN** |
| 5.8 | Onlayn payı | `VAR … DIVIDE ( OnlaynSatis, ButunKanallar )` | `0.0%` | Satışın neçə faizi onlayn mağazadandır | **35,4%** (dəqiq 35,41%) |
| 5.9 | Maya dəyəri | `SUMX ( Satislar, Miqdar * RELATED ( Maya dəyəri ) )` | `#,0.00 "AZN"` | Satılan malın bizə olan dəyəri | **29 602 464,01 AZN** |
| 5.10 | Mənfəət | `[Xalis satış] - [Maya dəyəri]` | `#,0.00 "AZN"` | Satış anındakı mənfəət | **11 186 237,52 AZN** |
| 5.11 | Mənfəət marjası | `DIVIDE ( [Mənfəət], [Xalis satış] )` | `0.0%` | 1 AZN satışdan qalan mənfəət | **27,4%** (dəqiq 27,42%) |
| 5.12 | Keçən ilin xalis satışı | `CALCULATE ( …, SAMEPERIODLASTYEAR ( Tarix[Date] ) )` | `#,0.00 "AZN"` | Keçən ilin eyni dövrünün satışı | Kartda mənasızdır\*. İl üzrə: 6.1 |
| 5.13 | YoY artım % | `VAR … IF ( HASONEVALUE … DIVIDE … )` | `0.0%` | Satış keçən ilə nisbətən neçə % dəyişib | Kartda **boş** (düzdür). 2025 seçiləndə **16,2%** (dəqiq 16,18%) |
| 5.14 | Məhsul reytinqi | `RANKX ( ALLSELECTED ( Məhsul (kod) ), [Xalis satış] )` | `0` | Məhsulun satışa görə yeri | Kartda **boş**. Məhsul üzrə: 6.5 |
| 5.15 | Top 10 məhsulun satışı | `CALCULATE ( …, TOPN ( 10, ALL ( … ), … ) )` | `#,0.00 "AZN"` | Ən çox satılan 10 məhsulun satışı | **16 093 639,79 AZN** (satışın 39,46%-i) |
| 5.16 | Qaytarma sayı | `COUNTROWS ( Qaytarmalar )` | `#,0` | Neçə qaytarma olub | **6 528** |
| 5.17 | Geri ödəniş | `SUM ( Qaytarmalar[Geri ödəniş] )` | `#,0.00 "AZN"` | Müştərilərə qaytarılan pul | **1 476 835,53 AZN** |
| 5.18 | Qaytarma faizi | `DIVIDE ( [Qaytarma sayı], [Satış sətri sayı] )` | `0.0%` | 100 satış sətrindən neçəsi qaytarılıb | **4,7%** (dəqiq 4,70%) |
| 5.19 | Qaytarma faizi (məbləğlə) | `DIVIDE ( [Geri ödəniş], [Xalis satış] )` | `0.0%` | Satış pulunun neçə faizi geri verilib | **3,6%** (dəqiq 3,62%) |
| 5.20 | Qaytarılan malın maya dəyəri | `SUMX ( Qaytarmalar, Say * RELATED ( Maya dəyəri ) )` | `#,0.00 "AZN"` | Geri gələn malın bizə olan dəyəri | **1 008 582,19 AZN** |
| 5.21 | Qaytarmadan sonra xalis satış | `[Xalis satış] - [Geri ödəniş]` | `#,0.00 "AZN"` | Cibdə qalan satış pulu | **39 311 866,00 AZN** |
| 5.22 | Qaytarmadan sonra mənfəət | `VAR … SatisSonra - MayaSonra` | `#,0.00 "AZN"` | Qaytarmalardan sonra qalan mənfəət | **10 717 984,18 AZN** (468 253,34 AZN az) |
| 5.23 | Kampaniya satışı | `CALCULATE ( [Xalis satış], NOT ISBLANK ( Kampaniya açarı ) )` | `#,0.00 "AZN"` | Kampaniya endirimi ilə satış | **6 042 921,57 AZN** |
| 5.24 | Kampaniya payı % | `DIVIDE ( [Kampaniya satışı], [Xalis satış] )` | `0.0%` | Satışın neçə faizi kampaniya ilədir | **14,8%** (dəqiq 14,82%) |
| 5.25 | Gündəlik orta satış | `DIVIDE ( [Xalis satış], DISTINCTCOUNT ( Satislar[Tarix] ) )` | `#,0.00 "AZN"` | Bir günün orta satışı | **55 798,50 AZN** |
| 5.26 | Kampaniya effekti % | `VAR … DIVIDE ( KampaniyaGunu - AdiGun, AdiGun )` | `+0.0%;-0.0%;0.0%` | Kampaniya günü adi gündən neçə % çox satır | **+53,1%** (dəqiq 53,06%) |

\* Filtrsiz kartda `Keçən ilin xalis satışı` bütün aralığı (2024-01-01 — 2026-01-31) bir il geri çəkir. 2023 `Tarix`-də yoxdur, qalır 2024-01-01 — 2025-01-31: **20 515 958,80 AZN**. Bu rəqəm yalnız yoxlama üçündür, kartda istifadə etmə.

`+0.0%;-0.0%;0.0%` formatı müsbət rəqəmin önünə `+` qoyur (Custom format).

### 6.1. İllər üzrə — Table vizualı: sətirdə `Tarix[İl]`
| Ölçü | 2024 | 2025 | 2026 (yalnız Yanvar) |
|---|---|---|---|
| Xalis satış | 18 867 573,24 | 21 921 128,29 | *(boş)* |
| Keçən ilin xalis satışı | *(boş)* | 18 867 573,24 | 1 648 385,57\*\* |
| YoY artım % | *(boş)* | **16,18%** | *(boş)* |
| Mənfəət | 5 179 732,09 | 6 006 505,43 | *(boş)* |
| Mənfəət marjası | 27,45% | 27,40% | *(boş)* |
| Sifariş sayı | 42 247 | 49 206 | *(boş)* |
| Orta səbət dəyəri | 446,60 | 445,50 | *(boş)* |
| Onlayn payı | 29,65% | 40,37% | *(boş)* |
| Qaytarma sayı | 2 697 | 3 737 | 94 |
| Geri ödəniş | 630 308,98 | 831 770,91 | 14 755,64 |
| Qaytarma faizi | 4,21% | 4,99% | *(boş)* |
| Qaytarma faizi (məbləğlə) | 3,34% | 3,79% | *(boş)* |
| Qaytarmadan sonra mənfəət | 4 982 095,66 | 5 741 091,26 | −5 202,74\*\*\* |
| Kampaniya payı % | 14,82% | 14,81% | *(boş)* |
| Kampaniya effekti % | +55,69% | +48,20% | *(boş)* |

\*\* 2026-da `Tarix` yalnız Yanvardır, `SAMEPERIODLASTYEAR` onu 2025-Yanvara çəkir. Bu sətir yalnız qaytarmaları görmək üçündür.
\*\*\* 2026-Yanvar sətrində satış yoxdur, ona görə bu ölçü yalnız 94 qaytarmanın təsirini göstərir: −14 755,64 geri ödəniş + 9 552,90 geri gələn malın maya dəyəri = −5 202,74 AZN. İl vizualında `Tarix[İl]` filtrində 2026-nı çıxarmaq olar.

Skript yoxlayır: 2024 + 2025 xalis satışı = filtrsiz rəqəm; 2024 + 2025 + 2026 qaytarma sayı = 6 528.

### 6.2. Kanal × İl — Matrix: sətirdə `Filiallar[Kanal]`, sütunda `Tarix[İl]`
"Onlayn satış necə böyüyür?" sualı üçün.

| Kanal | Xalis satış 2024 | Xalis satış 2025 | YoY artım % (2025) |
|---|---|---|---|
| Fiziki | 13 272 618,16 | 13 072 635,86 | −1,51% |
| Onlayn | 5 594 955,08 | 8 848 492,44 | **+58,15%** |
| Fiziki, F05-siz (yoxlama, vizualda yoxdur) | 13 272 618,16 | 11 387 121,01 | −14,21% |

### 6.3. Aylar üzrə (2025) — Table: sətirdə `Tarix[İl-Ay]` (və ya `İl` slicer-də 2025, sətirdə `Ay`)
| Ay | Xalis satış | Keçən ilin xalis satışı | YoY artım % | Mənfəət marjası | Onlayn payı | Qaytarma faizi |
|---|---|---|---|---|---|---|
| Yanvar | 1 648 385,57 | 1 398 202,57 | +17,89% | 28,98% | 35,89% | 4,94% |
| Fevral | 1 576 209,09 | 1 286 221,02 | +22,55% | 29,83% | 35,17% | 5,01% |
| Mart | 1 825 999,16 | 1 611 797,43 | +13,29% | 25,17% | 38,68% | 4,44% |
| Aprel | 1 631 141,86 | 1 403 458,15 | +16,22% | 30,18% | 36,24% | 4,58% |
| May | 1 747 739,79 | 1 524 181,24 | +14,67% | 29,39% | 39,78% | 4,22% |
| İyun | 1 704 238,78 | 1 404 235,77 | +21,36% | 29,51% | 39,14% | 4,52% |
| İyul | 2 206 457,29 | 1 486 618,74 | +48,42% | 28,32% | 42,48% | 5,37% |
| Avqust | 1 613 171,41 | 1 451 295,75 | +11,15% | 30,35% | 39,13% | 5,69% |
| Sentyabr | 1 574 730,89 | 1 451 421,05 | +8,50% | 30,53% | 42,37% | 6,41% |
| Oktyabr | 1 816 806,98 | 1 554 938,43 | +16,84% | 29,57% | 43,29% | 5,35% |
| Noyabr | 2 643 366,50 | 2 200 815,38 | +20,11% | 16,28% | 43,58% | 3,19% |
| Dekabr | 1 932 880,98 | 2 094 387,69 | **−7,71%** | 27,29% | 44,96% | 6,75% |
| **Cəm 2025** | **21 921 128,29** | **18 867 573,24** | **+16,18%** | **27,40%** | **40,37%** | **4,99%** |

Skript yoxlayır: 12 ayın cəmi 2025-in il cəminə bərabərdir. (İyulda +48%: 2025-də yeni "Yay endirimi" kampaniyası olub. Noyabrda marja 16%: Black Friday 30% endirimlə. Bunların analizi 4-cü mərhələdədir.)

### 6.4. Kateqoriya iyerarxiyası üzrə — Table/Matrix: sətirdə `Kateqoriya iyerarxiyası`
**1-ci səviyyə — Kateqoriya:**

| Kateqoriya | Xalis satış | Mənfəət | Marja | Orta səbət | Qaytarma sayı | Qaytarma faizi | Qaytarmadan sonra mənfəət | Kampaniya effekti % |
|---|---|---|---|---|---|---|---|---|
| Elektronika | 30 023 770,55 | 6 177 739,10 | 20,58% | 575,85 | 2 091 | 3,26% | 5 975 973,19 | +54,43% |
| Aksesuar | 5 591 012,19 | 2 049 277,61 | 36,65% | 290,61 | 624 | 3,02% | 1 987 046,16 | +46,37% |
| Geyim | 5 173 918,79 | 2 959 220,81 | 57,19% | 115,04 | 3 813 | **7,04%** | 2 754 964,83 | +52,46% |

(Kateqoriya üzrə `Orta səbət dəyəri` = kateqoriyanın satışı / həmin kateqoriyadan mal olan sifarişlərin sayı. Bir sifarişdə həm telefon, həm köynək ola bilər. Ona görə 3 kateqoriyanın sifariş sayı cəmi (116 353) 91 453-dən böyükdür, bu normaldır.)

**2-ci səviyyə — Alt-kateqoriya** (drill down):

| Kateqoriya | Alt-kateqoriya | Xalis satış | Mənfəət | Marja | Qaytarma sayı | Qaytarma faizi |
|---|---|---|---|---|---|---|
| Elektronika | Telefonlar | 12 515 600,07 | 1 978 217,03 | 15,81% | 394 | 3,06% |
| Elektronika | Kompüter | 9 531 539,76 | 1 478 910,89 | 15,52% | 569 | 2,95% |
| Elektronika | Ev texnikası | 4 457 080,82 | 1 302 504,26 | 29,22% | 373 | 3,23% |
| Elektronika | Audio | 3 519 549,90 | 1 418 106,92 | 40,29% | 755 | 3,69% |
| Aksesuar | Ağıllı saat | 3 012 051,15 | 842 450,06 | 27,97% | 162 | 2,78% |
| Aksesuar | Saat | 1 771 798,87 | 758 706,62 | 42,82% | 204 | 3,31% |
| Aksesuar | Çanta | 807 162,17 | 448 120,93 | 55,52% | 258 | 2,98% |
| Geyim | Qadın | 2 954 674,68 | 1 736 061,24 | 58,76% | 1 509 | 7,14% |
| Geyim | Kişi | 1 608 976,44 | 914 099,31 | 56,81% | 1 441 | 7,06% |
| Geyim | Uşaq | 610 267,66 | 309 060,25 | 50,64% | 863 | 6,85% |

Skript yoxlayır: 10 alt-kateqoriyanın cəmi = filtrsiz xalis satış.

### 6.5. Top 10 məhsul — Table: `Məhsul (kod)`, `[Xalis satış]`, `[Məhsul reytinqi]`, Top N filtri = 10
| Məhsul reytinqi | Məhsul (kod) | Xalis satış | Ümumi satışdakı pay |
|---|---|---|---|
| 1 | Zentra Smartfon S 10 (TM-0003) | 2 983 501,39 | 7,31% |
| 2 | Novex Smartfon Classic 3 (TM-0008) | 2 702 659,93 | 6,63% |
| 3 | Orbix Smartfon Max 12 (TM-0004) | 2 389 091,29 | 5,86% |
| 4 | Zentra Noutbuk Plus 6 (TM-0022) | 2 277 368,93 | 5,58% |
| 5 | Zentra Smartfon X 7 (TM-0001) | 1 223 937,76 | 3,00% |
| 6 | Orbix Noutbuk X 2 (TM-0024) | 1 211 119,47 | 2,97% |
| 7 | Arcline Noutbuk Classic 4 (TM-0027) | 932 847,13 | 2,29% |
| 8 | Arcline Noutbuk Air 6 (TM-0028) | 859 445,68 | 2,11% |
| 9 | Zentra Noutbuk Classic 11 (TM-0025) | 772 656,15 | 1,89% |
| 10 | Zentra Smartfon Classic 10 (TM-0010) | 741 012,05 | 1,82% |
| | **Top 10 məhsulun satışı** | **16 093 639,79** | **39,46%** |

İlk 11 məhsulda bərabər rəqəm yoxdur (skript yoxlayır), ona görə `RANKX` və `TOPN` eyni sıranı verir. ("Pay" sütunu üçün ayrıca ölçü yazmadıq, Python-dan informasiyadır.)

### 6.6. Ən çox qaytarılan 10 məhsul — Table: `Məhsul (kod)`, `[Qaytarma sayı]`, `[Qaytarma faizi]`, `[Geri ödəniş]`
| Məhsul (kod) | Qaytarma sayı | Satış sətri sayı | Qaytarma faizi | Geri ödəniş | Ən çox səbəb\* |
|---|---|---|---|---|---|
| Novex AirBeat 3 (TM-0011) | 284 | 4 666 | 6,09% | 41 057,22 | İşləmir |
| Lilia Don Mini (TM-0093) | 118 | 1 313 | 8,99% | 7 738,62 | Rəng fərqlidir |
| Moda Line Don Air (TM-0087) | 106 | 1 345 | 7,88% | 4 762,75 | Ölçü uyğun gəlmədi |
| Balaca Məktəb forması Plus (TM-0112) | 105 | 1 239 | 8,47% | 3 438,81 | Fikrimi dəyişdim |
| Lilia Don Classic (TM-0089) | 101 | 1 335 | 7,57% | 5 736,30 | Ölçü uyğun gəlmədi |
| Lilia Don Lite (TM-0094) | 98 | 1 291 | 7,59% | 9 637,87 | Ölçü uyğun gəlmədi |
| Moda Line Köynək X (TM-0066) | 97 | 1 165 | 8,33% | 10 612,01 | Fikrimi dəyişdim |
| Balaca Məktəb forması Lite (TM-0109) | 97 | 1 243 | 7,80% | 3 768,51 | Fikrimi dəyişdim |
| Balaca Məktəb forması X (TM-0111) | 96 | 1 363 | 7,04% | 7 661,94 | Fikrimi dəyişdim |
| Moda Line Don Air (TM-0095) | 96 | 1 250 | 7,68% | 4 284,88 | Ölçü uyğun gəlmədi |

\* "Ən çox səbəb" ölçü deyil, Python-dan informasiyadır. Power BI-da: **Matrix** → sətirdə `Məhsul (kod)`, sütunda `Qaytarmalar[Səbəb]`, dəyərdə `[Qaytarma sayı]`.

### 6.7. Filial üzrə — Table: sətirdə `Filiallar[Filial adı]` (qaytarma ölçülərini **qoyma**)
| Filial | Xalis satış | Mənfəət | Marja | Sifariş sayı | Orta səbət |
|---|---|---|---|---|---|
| F00 Onlayn mağaza | 14 443 447,51 | 3 951 472,59 | 27,36% | 32 613 | 442,87 |
| F01 Gənclik Mall | 9 468 083,35 | 2 589 046,21 | 27,34% | 21 129 | 448,11 |
| F02 28 Mall | 8 641 107,43 | 2 396 198,25 | 27,73% | 19 373 | 446,04 |
| F03 Gəncə Mall | 4 847 804,73 | 1 334 493,01 | 27,53% | 10 652 | 455,11 |
| F04 Lənkəran Mərkəz | 1 702 743,65 | 464 081,24 | 27,25% | 3 783 | 450,10 |
| F05 Sumqayıt Park | 1 685 514,85 | 450 946,21 | 26,75% | 3 903 | 431,85 |

Skript yoxlayır: 6 filialın sifariş cəmi = 91 453 (hər sifariş bir filialdadır).

### 6.8. Kampaniya effektivliyi
**a) Gün növü üzrə** — Table: sətirdə `Tarix[Gün növü]`, dəyərlərdə `[Xalis satış]`, `[Gündəlik orta satış]`, `[Mənfəət marjası]`:

| Gün növü | Satış olan gün | Xalis satış | Gündəlik orta satış | Mənfəət marjası |
|---|---|---|---|---|
| Adi gün | 595 | 30 216 926,69 | 50 784,75 | 29,83% |
| Kampaniya günü | 136 | 10 571 774,84 | 77 733,64 | 20,56% |

`Kampaniya effekti %` = (77 733,64 − 50 784,75) / 50 784,75 = **+53,06%**.

**b) Kampaniya × İl** — Matrix: sətirdə `Tarix[İl]` və `Tarix[Kampaniya]` ((Blank)-ı filtrlə çıxar), dəyərlərdə `[Gündəlik orta satış]`, `[Kampaniya effekti %]`, `[Mənfəət marjası]`:

| İl | Kampaniya | Gün | Xalis satış | Gündəlik orta satış | Kampaniya effekti % | Mənfəət marjası |
|---|---|---|---|---|---|---|
| 2024 | 11.11 | 1 | 103 454,76 | 103 454,76 | +118,40% | 14,61% |
| 2024 | Black Friday | 7 | 1 070 863,66 | 152 980,52 | **+222,95%** | **2,32%** |
| 2024 | Məktəbə qayıdış | 27 | 1 527 402,30 | 56 570,46 | +19,42% | 29,79% |
| 2024 | Novruz endirimləri | 11 | 665 879,89 | 60 534,54 | +27,79% | 18,98% |
| 2024 | Yeni il | 12 | 909 989,68 | 75 832,47 | +60,09% | 23,56% |
| 2025 | 11.11 | 1 | 106 808,18 | 106 808,18 | +96,16% | 20,16% |
| 2025 | Black Friday | 7 | 1 238 471,82 | 176 924,55 | **+224,93%** | **1,46%** |
| 2025 | Məktəbə qayıdış | 27 | 1 684 188,12 | 62 377,34 | +14,56% | 29,87% |
| 2025 | Novruz endirimləri | 11 | 774 779,99 | 70 434,54 | +29,36% | 18,43% |
| 2025 | Yay endirimi | 20 | 1 554 576,91 | 77 728,85 | +42,75% | 27,51% |
| 2025 | Yeni il | 12 | 935 359,54 | 77 946,63 | +43,15% | 23,99% |

Adi gün ortası (müqayisə bazası): 2024 — **47 370,07 AZN**, 2025 — **54 449,28 AZN**.

**c) Kampaniya açarı üzrə** — Table: sətirdə `Kampaniyalar[Kampaniya açarı]`, dəyərlərdə `[Satış sətri sayı]`, `[Xalis satış]`, `[Endirim məbləği]`, `[Mənfəət marjası]`. Burada yalnız **endirim alan** satışlar görünür:

| Kampaniya açarı | Satış sətri | Xalis satış | Endirim məbləği | Mənfəət marjası |
|---|---|---|---|---|
| 11.11 2024 | 201 | 75 454,40 | 25 151,47 | 1,19% |
| 11.11 2025 | 211 | 65 914,22 | 21 971,41 | 3,30% |
| Black Friday 2024 | 4 643 | 1 070 863,66 | 458 941,57 | 2,32% |
| Black Friday 2025 | 5 254 | 1 238 471,82 | 530 773,64 | 1,46% |
| Məktəbə qayıdış 2024 | 1 734 | 74 766,70 | 18 691,67 | 44,17% |
| Məktəbə qayıdış 2025 | 1 964 | 84 359,88 | 21 089,97 | 44,21% |
| Novruz endirimləri 2024 | 2 382 | 665 879,89 | 117 508,22 | 18,98% |
| Novruz endirimləri 2025 | 2 751 | 774 779,99 | 136 725,88 | 18,43% |
| Yay endirimi 2025 | 1 858 | 147 081,81 | 49 027,27 | 47,02% |
| Yeni il 2024 | 3 016 | 909 989,68 | 101 109,96 | 23,56% |
| Yeni il 2025 | 3 218 | 935 359,54 | 103 928,84 | 23,99% |
| **Cəm** | **27 232** | **6 042 921,57** | | **14,79%** |

Kampaniyasız satışın marjası: **29,62%**. ("Hamısı" əhatəli kampaniyalarda (b) və (c)-də xalis satış eynidir, çünki o günlərdə hər satış endirim alır.)

---

## 7. Gizlədiləcək sütunlar və "Don't summarize"

**Niyə gizlədirik:** hesabat qurarkən sağdakı siyahıda yalnız lazım olanlar görünsün. Ən vacib səbəb: `Maya dəyəri` kimi sütunu vizuala birbaşa atsan, Power BI onu özü toplayır (146 məhsulun maya dəyərlərinin cəmi, mənasız rəqəm). Onun əvəzinə ölçü istifadə olunmalıdır.

Necə: **Model view**-da (və ya sağdakı **Data** panelində) sütuna sağ klik → **Hide in report view**. Sütun modeldə qalır, əlaqələr və ölçülər işləməyə davam edir.

| Cədvəl | Gizlət | Niyə |
|---|---|---|
| Satislar | `Tarix`, `Məhsul kodu`, `Filial kodu`, `Kampaniya açarı` | Açar (əlaqə) sütunlarıdır. Vizualda kataloqdakı sütunları işlət: `Tarix[Date]`, `Mehsullar[Məhsul (kod)]`, `Filiallar[Filial adı]`, `Kampaniyalar[Kampaniya açarı]` |
| Satislar | `Sifariş No`, `Sətir`, `Sətir açarı` | Texniki sütunlardır |
| Satislar | `Miqdar`, `Vahid qiymət`, `Endirim`, `Xalis satış` | Onların əvəzinə ölçülər var (`Satılan ədəd`, `Xalis satış`, `Endirim məbləği`) |
| Qaytarmalar | `Tarix`, `Məhsul kodu`, `Sifariş No`, `Sətir`, `Sətir açarı`, `Qaytarma ID` | Açar və texniki sütunlar |
| Qaytarmalar | `Say`, `Geri ödəniş` | Ölçülər var (`Qaytarma sayı`, `Geri ödəniş`) |
| Mehsullar | `Kod`, `Kateqoriya yolu` | Açar; yol artıq 3 sütuna bölünüb |
| Mehsullar | `Məhsul adı` | 26 ad təkrarlanır, vizualda fərqli məhsulları birləşdirər. `Məhsul (kod)` işlət |
| Mehsullar | `Maya dəyəri` | Ölçü var (`Maya dəyəri`) |
| Filiallar | `Filial kodu` | Açar. `Filial adı` işlət |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` | Yalnız sıralama üçündür (Sort by column) |

**Görünən qalır:** `Satislar[Ödəniş]`, `[Çatdırılma]`, `[Onlayn alt-kanal]`, `[Cins]`, `[Yaş qrupu]`, `[Müştəri adı]`, `[Miqdar mənfi idi]`; `Qaytarmalar[Səbəb]`; `Mehsullar[Kateqoriya]`, `[Alt-kateqoriya]`, `[Növ]`, `[Brend]`, `[Məhsul (kod)]`, `[Siyahı qiyməti]`, `Kateqoriya iyerarxiyası`; bütün `Filiallar` və `Kampaniyalar` sütunları (açar istisna); `Tarix`-in qalan sütunları.

**Don't summarize** — bu sütunlar rəqəmdir, Power BI onları vizualda özü toplayır (məs. yaşları cəmləyib mənasız böyük rəqəm göstərir): `Satislar[Yaş]`, `Mehsullar[Siyahı qiyməti]`, `Filiallar[Sahə (m²)]`, `Filiallar[İşçi sayı]`, `Kampaniyalar[Endirim]`, `Tarix[İl]`. Sütunu seç → **Column tools → Summarization → Don't summarize**. `Kampaniyalar[Endirim]`-ə həm də **Format → Percentage** ver (0,30 → 30%).

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Cədvəllər | 6: `Satislar` (139 014), `Qaytarmalar` (6 528), `Mehsullar` (146), `Filiallar` (6), `Kampaniyalar` (11), `Tarix` (762, DAX) + `_Ölçülər` |
| Əlaqələr | 6, hamısı 1:\*, Single, bağlanmayan sətir 0 |
| İyerarxiya | Kateqoriya (3) → Alt-kateqoriya (10) → Məhsul (kod) (146); əlavə Tarix iyerarxiyası |
| Ölçülər | 26 (9 məcburi + 7 köməkçi + 10 əlavə) |
| Xalis satış | 40 788 701,53 AZN (2024: 18 867 573,24; 2025: 21 921 128,29) |
| Mənfəət / marja | 11 186 237,52 AZN / 27,42% |
| Qaytarmadan sonra mənfəət | 10 717 984,18 AZN (468 253,34 AZN az) |
| Orta səbət | 446,01 AZN (91 453 sifariş) |
| Onlayn payı | 35,41% (2024: 29,65% → 2025: 40,37%) |
| YoY artım (2025) | +16,18%; onlayn +58,15%, fiziki −1,51% |
| Qaytarma faizi | 4,70% (sətirlə), 3,62% (məbləğlə); geyimdə 7,04% |
| Top 10 məhsul | 16 093 639,79 AZN = satışın 39,46%-i |
| Kampaniya effekti | Kampaniya günü gündəlik satış +53,06%; Black Friday +223–225%, amma marjası 1,5–2,3% |

## Yeni terminlər
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl (`Satislar`, `Qaytarmalar`).
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq (`Mehsullar`, `Filiallar`, `Kampaniyalar`, `Tarix`).
- **Ulduz sxemi (star schema)** — fakt ortada, kataloqlar ətrafında.
- **Əlaqə (relationship)** — iki cədvəli ortaq sütunla bağlayan xətt.
- **Kardinallıq 1:\*** — bir tərəfdə kod bir dəfə, o biri tərəfdə çox dəfə.
- **Filtr istiqaməti (Single)** — filtr yalnız kataloqdan fakta axır.
- **Fakt-fakt əlaqəsi** — iki fakt cədvəlinin birbaşa bağlanması. Biz qurmadıq (M1).
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur.
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik (`Tarix` cədvəlinin sütunları cədvəlin öz kodunun içindədir).
- **Tarix cədvəli** — hər gün bir sətir olan təqvim. **Mark as date table** — Power BI-a "rəsmi təqvim budur" demək.
- **İyerarxiya / drill down** — Kateqoriya → Alt-kateqoriya → Məhsul kimi pilləli sütunlar; vizualda bir səviyyə aşağı enmək.
- **Brüt / xalis satış** — endirimdən əvvəl / sonra.
- **Maya dəyəri** — malın şirkətə olan alış dəyəri.
- **Mənfəət marjası** — mənfəətin satışa nisbəti.
- **Səbət (sifariş)** — müştərinin bir dəfəyə aldığı hər şey.
- **YoY (year over year)** — ildən ilə dəyişmə faizi.
- **Top-N** — ən yaxşı N element (burada ən çox satılan 10 məhsul).
- **Kampaniya effekti** — kampaniya günündə satışın adi gündən nə qədər çox olması.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər.

## Təqdimatda belə deyə bilərsən
> Mən modeli ulduz sxemi kimi qurdum. Ortada iki fakt cədvəli var: satışlar və qaytarmalar. Ətrafında məhsul, filial, kampaniya kataloqları və təqvim durur. Qaytarmaları satışlara birbaşa bağlamadım, onları təqvim və məhsul vasitəsilə əlaqələndirdim. Belə olanda model sadə qalır və "hansı məhsul çox qaytarılır" sualına bir kliklə cavab vermək olur.
>
> Təqvimi 2026-cı ilin yanvarına qədər uzatdım, çünki 2025-in sonundakı 94 alışın qaytarılması yanvara düşür. Təqvim 31 dekabrda bitsəydi, bu qaytarmalar hesabatdan itərdi.
>
> 26 ölçü yazdım. Xalis satış iki ildə 40,8 milyon AZN-dir, mənfəət marjası 27,4%. Mənfəəti iki cür göstərdim: satış anında 11,19 milyon, qaytarmalardan sonra 10,72 milyon AZN.
>
> Kampaniya effektini ölçmək üçün hər günü "kampaniya günü" və ya "adi gün" kimi işarələdim. Kampaniya günlərində gündəlik satış 53% çoxdur. Amma Black Friday satışı üç dəfədən çox artırsa da, marjanı 2%-ə qədər endirir.

## Power BI-da sən nə etməlisən
Bu addımlar mərhələ 2-dən (sorğular yüklənib, **Close & Apply** edilib) sonra gəlir.

☐ 1. **Auto date/time-ı söndür** (bölmə 2, sonda).
☐ 2. **Tarix cədvəlini yarat:** **Modeling → New table** → bölmə 2-dəki kodu yapışdır → Enter. Table view-da **762** sətir görməlisən. `Gün növü` sütununda 136 "Kampaniya günü" olmalıdır. Yoxlamaq üçün: hesabat səhifəsinə **Card** qoy, `Tarix[Date]` at → **Count**. Yanına `Tarix[Gün növü]` slicer-i qoy və "Kampaniya günü" seç: **136**.
☐ 3. **Sort by column:** `Ay` → `Ay nömrəsi`, `Həftənin günü` → `Həftənin günü nömrəsi`.
☐ 4. **Mark as date table** → `Date`.
☐ 5. **Əlaqələri qur.** Solda **Model view** (üç qutu ikonu). Power BI yükləmə zamanı bəzi əlaqələri özü yaratmış ola bilər. **Home → Manage relationships**-ə bax:
   - `Satislar[Sətir açarı]` ↔ `Qaytarmalar[Sətir açarı]` əlaqəsi varsa → seç → **Delete**. (M1-ə bax.)
   - Bölmə 1-dəki cədvəldə olmayan hər hansı başqa əlaqə varsa → **Delete**.
   - Çatışmayan əlaqə üçün: **New** → yuxarıda kataloq (məs. `Mehsullar`, sütun `Kod`), aşağıda fakt (`Satislar`, sütun `Məhsul kodu`) → **Cardinality: One to many (1:\*)**, **Cross filter direction: Single** → OK.
   - Bunlar avtomatik bağlanmayacaq, çünki sütun adları fərqlidir: `Tarix[Date]` → `Satislar[Tarix]`, `Tarix[Date]` → `Qaytarmalar[Tarix]`, `Mehsullar[Kod]` → `Satislar[Məhsul kodu]`, `Mehsullar[Kod]` → `Qaytarmalar[Məhsul kodu]`. Onları əllə qur.
   - Sonda **Manage relationships**-də düz **6** sətir olmalıdır, hamısı **Active**, hamısında istiqamət **Single**.
☐ 6. **Model view-da səliqə:** `Satislar` və `Qaytarmalar`-ı aşağıya yan-yana qoy. `Tarix` və `Mehsullar`-ı onların arasına, yuxarıya çək (hər ikisinə bağlıdır). `Filiallar` və `Kampaniyalar`-ı `Satislar`-ın yanına qoy. Bunun ekran şəklini təqdimat üçün saxla.
☐ 7. **Kateqoriya iyerarxiyasını qur** (bölmə 3.1). Tarix iyerarxiyası istəyə görədir (3.2).
☐ 8. **`_Ölçülər` cədvəlini yarat** və 26 ölçünü **5.1 → 5.26 sırası ilə** əlavə et (bölmə 4 və 5). Hər birinə formatı ver (bölmə 6 cədvəli).
☐ 9. **Sütunları gizlət və Don't summarize** (bölmə 7).
☐ 10. **Yoxla:** boş səhifəyə bir neçə **Card** at (`Xalis satış`, `Mənfəət marjası`, `Orta səbət dəyəri`, `Onlayn payı`, `Qaytarma faizi`, `Kampaniya effekti %`). Rəqəmlər bölmə 6 cədvəli ilə eyni olmalıdır. Sonra 6.1 (il), 6.3 (ay), 6.4 (kateqoriya, drill down ilə), 6.5 (Top 10) və 6.8b (kampaniya) cədvəllərini qur və müqayisə et. Yoxlamadan sonra bu səhifəni silə bilərsən.
☐ 11. Fərq çıxsa: **ölçünün adını, DAX kodunu, gördüyün rəqəmi və vizualda nə seçildiyini** Claude-a göndər.

## Yoxlanmayanlar
- **DAX burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. Kod mətn kimi yazılıb, rəqəmlər Python-dan (`scripts/03_model.py`) gəlir. Python ölçülərin DAX-dakı məntiqini addım-addım təkrarlayır: eyni filtrlər, eyni bölmələr, boş nəticələr eyni yerdə.
- **Tarix cədvəlinin `Kampaniya` və `Gün növü` sütunları** (`MAXX` / `ISEMPTY` + `FILTER` başqa cədvələ baxır) Power BI-da yoxlanmayıb. Gözlənti: 136 kampaniya günü. Power BI "circular dependency" (dairəvi asılılıq) xətası versə, bu iki sütunu kodun içindən silib Claude-a yaz.
- Filtrsiz kartda `Keçən ilin xalis satışı` = 20 515 958,80 AZN gözləntisi `SAMEPERIODLASTYEAR`-ın "Tarix cədvəlində olmayan günləri qaytarmır" davranışına əsaslanır. Yoxlanmayıb. Dashboard-a təsiri yoxdur.
- **Qaytarma ölçüləri filial/kanal/kampaniya üzrə yanlış rəqəm verir** (bölmə 1, "Diqqət"). Bu, model qərarıdır, xəta deyil. Filial üzrə qaytarma lazım olsa, mərhələ 2-də `Qaytarmalar`-a `Filial kodu` əlavə etmək lazımdır.
- `Qaytarmadan sonra mənfəət` "qaytarılan mal anbara qayıdır" fərziyyəsinə əsaslanır. Datada malın sonrakı taleyi yoxdur.
- `Kampaniya effekti %` kampaniya günlərini adi günlərlə müqayisə edir. Kampaniyanın kateqoriya əhatəsini və mövsümü ayırmır (5.26).
- Python-un 2 rəqəmli faizləri ilə Power BI-ın `0.0%` formatı yuvarlaqlaşdırmada 0,1 fərqlənə bilər (məs. 22,55% → 22,5% və ya 22,6%). Bu, xəta deyil.
- Power BI menyu adları (Mark as date table, Sort by column, Top N filter) Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Köhnə versiyalarda yeri bir az fərqli ola bilər.
