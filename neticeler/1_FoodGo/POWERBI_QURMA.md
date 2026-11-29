# Power BI-da yığma təlimatı (Windows) — 1_FoodGo

## Qısaca (3 cümlə)
Bu fayl FoodGo hesabatını (`.pbix`) Windows kompüterində **sıfırdan** qurmaq üçün addım-addım təlimatdır. Power BI-ı heç vaxt açmamış adam da bunu yuxarıdan aşağı izləyə bilər: hər addımda hansı düyməyə basmaq, hansı faylı hara yapışdırmaq və hansı rəqəmi görməli olduğun yazılıb. Bütün yoxlama rəqəmləri Python skriptlərindən gəlir (cavab açarı), yəni Power BI-da eyni rəqəm çıxmalıdır.

> **Vacib:** bu təlimatdakı M və DAX kodu Linux kompüterində yazılıb və **heç vaxt Power BI-da işə salınmayıb**. Rəqəmlər Python-dan gəlir. Fərq və ya xəta çıxsa, bölmə 12-yə bax. Orada həll yoxdursa, **xəta mətnini, sorğunun və addımın adını** (və ya ölçünün adını və gördüyün rəqəmi) Claude-a göndər.

Təxmini vaxt: 2–3 saat (birinci dəfə).

**Sözlər** (təlimatda tez-tez işlənir):
- **Sorğu (query)** — Power Query-də bir cədvəli yükləyən və təmizləyən addımlar zənciri. Hər `.m` faylı = bir sorğu.
- **Ölçü (measure)** — DAX düsturu. Hesabatda nə seçirsənsə, ona görə yenidən hesablanır.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-dakı rəqəmlər bunlarla eyni olmalıdır.

---

## Mündəricat
0. Hazırlıq (proqram, fayllar)
1. Power BI-ı açmaq və ilk ayarlar
2. `DataQovluq` parametri
3. Sorğuları yaratmaq (sıra ilə)
4. Power Query-də yoxlama (tiplər və rəqəmlər)
5. Close & Apply və sətir sayları
6. Əlaqələr (model)
7. Tarix cədvəli, Sort by Column, Mark as date table, iyerarxiya
8. Sütunları gizlətmək və "Don't summarize"
9. `_Ölçülər` cədvəli və 13 ölçü
10. Dashboard səhifələri
11. Yekun yoxlama cədvəli
12. Ən çox rast gəlinən xətalar
13. Saxlamaq

---

## 0. Hazırlıq

### 0.1. Power BI Desktop-u qur (pulsuz)
☐ Windows-da **Start** menyusunu aç → **Microsoft Store** yaz → aç.
☐ Axtarışa `Power BI Desktop` yaz → Microsoft Corporation-ın tətbiqini seç → **Get** (və ya **Install**).
☐ Quraşdırma bitəndə **Open**. İlk açılışda giriş (sign in) pəncərəsi çıxsa, bağla (X). Hesab lazım deyil.

### 0.2. Repo-nu GitHub-dan endir
Repo = bu layihənin bütün kod və izah faylları (Power Query `.m` faylları, təlimatlar).

☐ Brauzerdə aç: `https://github.com/aahmadahmadov/data-analytics-aztu-practice`
☐ Yaşıl **Code** düyməsi → **Download ZIP**.
☐ Yüklənən `data-analytics-aztu-practice-main.zip` faylına sağ klik → **Extract All…** → **Extract**.
☐ Açılan qovluqda `neticeler\1_FoodGo\power_query\` qovluğunu tap. İçində 10 fayl olmalıdır:
`DataQovluq.m`, `Rayon_xeritesi.m`, `Odenis_xeritesi.m`, `Legv_xeritesi.m`, `Metbex_xeritesi.m`, `Neqliyyat_xeritesi.m`, `Sifarisler.m`, `Restoranlar.m`, `Kuryerler.m`, `Hava.m`.

### 0.3. Xam datanı ayrıca götür (GitHub-da YOXDUR)
Xam data (Excel və CSV faylları) böyükdür, ona görə GitHub-a yüklənməyib. Onu layihə sahibindən ayrıca almalısan: `1_FoodGo_Yemek_Catdirilmasi.zip` faylı (USB, e-poçt, Google Drive və s.).

☐ `C:\` diskində `data` adlı qovluq yarat: **File Explorer → This PC → Local Disk (C:)** → boş yerə sağ klik → **New → Folder** → ad: `data`.
☐ `1_FoodGo_Yemek_Catdirilmasi.zip` faylına sağ klik → **Extract All…**.
☐ Açılan pəncərədə yolu **dəyiş**: `C:\data` yaz → **Extract**.
☐ Yoxla. Bu qovluğu aç: `C:\data\1_FoodGo_Yemek_Catdirilmasi\`. İçində bunlar olmalıdır:
```
C:\data\1_FoodGo_Yemek_Catdirilmasi\
├── Sifarisler_aylar_uzre\     (12 fayl: FoodGo_01_Yanvar_2025.xlsx … FoodGo_12_Dekabr_2025.xlsx)
├── Restoranlar.xlsx
├── Kuryerler.csv
├── Hava_2025.xlsx
└── OXU_MENI.txt
```

> **Tələ: iç-içə qovluq.** Əgər yolu dəyişmədən "Extract" etsən, Windows çox vaxt `...\1_FoodGo_Yemek_Catdirilmasi\1_FoodGo_Yemek_Catdirilmasi\` yaradır (eyni ad iki dəfə). Bu halda düzgün yol **içdəki** qovluqdur, yəni `Restoranlar.xlsx`-in birbaşa göründüyü qovluq.

☐ **Xam fayllarda heç nəyi dəyişmə.** Excel-də açıb saxlama. Power BI onları yalnız oxuyur.

☐ Yolu yadda saxla. Ən asan yol: `Restoranlar.xlsx`-in göründüyü qovluqda yuxarıdakı **ünvan çubuğuna** bir klik → yol mavi seçilir → **Ctrl+C**. Notepad-ə yapışdır və **sonuna `\` əlavə et**:
```
C:\data\1_FoodGo_Yemek_Catdirilmasi\
```
Bu mətn sənin `DataQovluq` dəyərindir.

### 0.4. `.m` fayllarını necə açmaq
`.m` faylı adi mətn faylıdır.
☐ `.m` faylına sağ klik → **Open with** → **Notepad** (siyahıda yoxdursa: **Choose another app** → **Notepad**).
☐ Notepad-də **Ctrl+A** (hamısını seç) → **Ctrl+C** (kopyala).

Alternativ: GitHub saytında faylı aç → sağ yuxarıda **Copy raw file** ikonu.

---

## 1. Power BI-ı açmaq və ilk ayarlar

☐ Power BI Desktop-u aç. Başlanğıc pəncərəsində **Blank report** (Boş hesabat) seç.
☐ Dərhal saxla ki, iş itməsin: **File → Save as** → `Soyad_Ad_FoodGo.pbix` (bax: bölmə 13). İş boyu tez-tez **Ctrl+S** bas.

☐ **Auto date/time-ı söndür.** Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz Tarix cədvəlimiz olacaq, gizli təqvimlər artıqdır.
**File → Options and settings → Options** → sol tərəfdə **CURRENT FILE** bölməsində **Data Load** → **Time intelligence** altında **Auto date/time** işarəsini götür → **OK**.

☐ (Tövsiyə) Eyni pəncərədə **CURRENT FILE → Data Load → Relationships** bölməsində **"Autodetect new relationships after data is loaded"** işarəsini götür. Əlaqələri bölmə 6-da özümüz quracağıq. Belə olanda Power BI "artıq" əlaqə yaratmır.

---

## 2. `DataQovluq` parametri

**Parametr** = bir dəfə yazılıb bütün sorğularda istifadə olunan dəyər. Burada: xam data qovluğunun yolu. Başqa kompüterə keçəndə yalnız bunu dəyişirsən.

☐ **Home → Transform data** (lentdə, ikonun yuxarı hissəsinə bas). **Power Query Editor** adlı yeni pəncərə açılır. Bölmə 3 və 4 bu pəncərədə keçir.
☐ Power Query Editor-də **Home → Manage Parameters → New Parameter**.
☐ Pəncərəni belə doldur:
| Sahə | Dəyər |
|---|---|
| Name | `DataQovluq` (hərfi-hərfinə, böyük D və Q) |
| Description | boş qala bilər |
| Required | ☑ |
| Type | `Text` |
| Suggested Values | `Any value` |
| Current Value | bölmə 0.3-dəki yol, **sonunda `\`**. Məs. `C:\data\1_FoodGo_Yemek_Catdirilmasi\` |
☐ **OK**. Solda **Queries** siyahısında `DataQovluq` görünür, yanında dəyəri yazılıb.

> **Niyə sonda `\`?** Sorğular yolu belə qurur: `DataQovluq & "Restoranlar.xlsx"`. `\` olmasa, yol `...Catdirilmasi` + `Restoranlar.xlsx` = `...CatdirilmasiRestoranlar.xlsx` olar və fayl tapılmaz.

**Yolu sonra dəyişmək lazım olsa:** Power Query Editor → **Home → Manage Parameters** → `DataQovluq` seç → **Current Value** dəyiş → OK → **Home → Refresh Preview**.

(Alternativ yol: `DataQovluq.m` faylını bölmə 3-dəki kimi Blank Query-yə yapışdırmaq və içindəki `C:\Users\Ad\...` yolunu öz yolunla əvəz etmək. Amma **Manage Parameters** daha asandır.)

---

## 3. Sorğuları yaratmaq (sıra ilə)

**Sıra vacibdir.** Əsas sorğular (`Sifarisler`, `Restoranlar`, `Kuryerler`) xəritə sorğularına istinad edir. Xəritə hələ yaradılmayıbsa, xəta çıxır: `The name 'Rayon_xeritesi' wasn't recognized`.

**Xəritə cədvəli (mapping)** = iki sütunlu kiçik siyahı: `Yazılış` (datada necə yazılıb) → `Düzgün` (necə olmalıdır). Məs. `NƏSİMİ` → `Nəsimi`.

### 3.1. Bir sorğunu yaratmağın 5 addımı (hər `.m` faylı üçün eyni)
1. Power Query Editor-də **Home → New Source → Blank Query**. Solda `Query1` adlı yeni sorğu yaranır.
2. **Home → Advanced Editor**. Açılan pəncərədə olan mətnin hamısını sil (**Ctrl+A → Delete**).
3. `.m` faylının bütün mətnini yapışdır (**Ctrl+V**) → **Done**. Pəncərənin altında "No syntax errors have been detected" yazısı olmalıdır.
4. Sağda **Query Settings → PROPERTIES → Name** sahəsində `Query1`-i sil, sorğunun adını yaz (aşağıdakı cədvəldən, hərfi-hərfinə). Enter.
5. **Enable load:** solda sorğunun adına **sağ klik**. Menyuda **Enable load** sözünün yanında işarə var.
   - "SÖNDÜR" yazılıbsa → **Enable load**-a bas (işarə götürülür). Sorğunun adı *kursiv* (əyri) yazılır. Bu o deməkdir ki, sorğu modelə yüklənmir, yalnız başqa sorğulara kömək edir.
   - "AÇIQ" yazılıbsa → heç nəyə toxunma (işarə qalır).

> `.m` faylının yuxarısındakı `//` ilə başlayan sətirlər **şərhdir** (izah). Onları da yapışdırmaq olar, Power BI onları oxumur.

### 3.2. Sorğular cədvəli — bu sıra ilə yarat

| Sıra | Fayl | Sorğu adı (Name) | Enable load | Nə edir | Yapışdırandan sonra gözlənilən |
|---|---|---|---|---|---|
| 0 | — (bölmə 2) | `DataQovluq` | — (parametrdir) | Xam data qovluğunun yolu | Yol mətni |
| 1 | `Rayon_xeritesi.m` | `Rayon_xeritesi` | **SÖNDÜR** | 32 yazılış → 11 rayon | 2 sütun (`Yazılış`, `Düzgün`), 32 sətir |
| 2 | `Odenis_xeritesi.m` | `Odenis_xeritesi` | **SÖNDÜR** | 12 yazılış → Kart / Nağd / Onlayn | 12 sətir |
| 3 | `Legv_xeritesi.m` | `Legv_xeritesi` | **SÖNDÜR** | 9 yazılış → Bəli / Xeyr | 9 sətir |
| 4 | `Metbex_xeritesi.m` | `Metbex_xeritesi` | **SÖNDÜR** | 16 yazılış → 10 mətbəx | 16 sətir |
| 5 | `Neqliyyat_xeritesi.m` | `Neqliyyat_xeritesi` | **SÖNDÜR** | 11 yazılış → 5 nəqliyyat növü | 11 sətir |
| 6 | `Sifarisler.m` | `Sifarisler` | **AÇIQ** | Fakt cədvəli: 12 aylıq faylı birləşdirir və təmizləyir | 15 sütun (yükləmə 10–60 saniyə çəkə bilər) |
| 7 | `Restoranlar.m` | `Restoranlar` | **AÇIQ** | Restoran kataloqu | 6 sütun |
| 8 | `Kuryerler.m` | `Kuryerler` | **AÇIQ** | Kuryer kataloqu | 4 sütun |
| 9 | `Hava.m` | `Hava` | **AÇIQ** | Hər gün üçün hava | 3 sütun |

**Fakt cədvəli** = hər sifarişin bir sətir olduğu əsas cədvəl. **Kataloq (ölçü cədvəli)** = kodları izah edən cədvəl (hansı restoran, hansı kuryer).

☐ Bitəndə solda **Queries [10]** yazılmalıdır: 1 parametr, 5 kursiv xəritə, 4 adi cədvəl.

> **Diqqət: ad dəqiq olmalıdır.** `Rayon_xeritesi` yerinə `Rayon xeritesi` (alt xətt yox) və ya `Rayon_xeritesi ` (sonda boşluq) yazsan, `Sifarisler` xəta verəcək.

---

## 4. Power Query-də yoxlama (Close & Apply-dan əvvəl)

### 4.1. Bütün sütunlara baxmağı aç
☐ Lentdə **View** → ☑ **Column quality**, ☑ **Column distribution**, ☑ **Column profile**.
☐ Pəncərənin ən aşağı solunda **"Column profiling based on top 1000 rows"** yazısına bas → **"Column profiling based on entire data set"** seç. (Yoxsa yalnız ilk 1000 sətrə baxır.)

### 4.2. Xəta yoxlaması
☐ Hər əsas sorğunu (`Sifarisler`, `Restoranlar`, `Kuryerler`, `Hava`) solda seç. Hər sütunun başlığının altında yaşıl/qırmızı zolaq var. **Error** hər sütunda **0%** olmalıdır.
☐ Sağda **APPLIED STEPS** (tətbiq olunan addımlar) siyahısında Azərbaycanca addım adlarını görəcəksən: `Mənbə`, `Yalnız xlsx faylları`, `Vərəqləri aç`, ... `Təkrarları sil`. Hər addıma bas → həmin addımdan sonrakı cədvəli görürsən. Xəta varsa, hansı addımda ilk dəfə çıxdığını tap (bölmə 12).

### 4.3. Tiplər (sütun başlığındakı kiçik ikon)
İkonlar: `ABC` = mətn, `1.2` = onluq rəqəm, `123` = tam ədəd, təqvim = tarix, təqvim+saat = tarix-saat.
Tiplər `.m` kodunda artıq təyin olunub. **Heç nəyi dəyişmə**, yalnız yoxla. Power BI özü "Changed Type" adlı yeni addım əlavə edibsə, onu sil (addımın solundakı **X**).

| Cədvəl | Sütun | Tip (ikon) |
|---|---|---|
| Sifarisler | `Sifariş ID`, `Müştəri ID`, `Restoran ID`, `Kuryer ID`, `Şəhər/Rayon`, `Ödəniş üsulu`, `Ləğv edilib?`, `Məbləğ şübhəli` | `ABC` (mətn) |
| Sifarisler | `Tarix və Saat` | tarix-saat |
| Sifarisler | `Tarix` | tarix |
| Sifarisler | `Məbləğ`, `Çatdırılma haqqı` | `1.2` (onluq) |
| Sifarisler | `Çatdırılma müddəti`, `Reytinq`, `Saat` | `123` (tam ədəd) |
| Restoranlar | `Restoran ID`, `Restoran adı`, `Mətbəx`, `Rayon`, `Qiymət səviyyəsi` | `ABC` |
| Restoranlar | `Açılış tarixi` | tarix |
| Kuryerler | `Kuryer kodu`, `Soyad Ad`, `Nəqliyyat` | `ABC` |
| Kuryerler | `İşə başlama` | tarix |
| Hava | `Tarix` | tarix |
| Hava | `Hava vəziyyəti` | `ABC` |
| Hava | `Temperatur` | `123` |

> **Restoran ID və Kuryer ID mətn olmalıdır.** Rəqəmə çevrilsə, `R-048` alınmaz və əlaqə qırılar.

### 4.4. Power Query-də görünən yoxlama rəqəmləri
Column profile (sütuna bas, aşağıda statistika çıxır) ilə yoxla. Rəqəmlər `02_temizleme.md`-dəndir.

| Sorğu → sütun | Nə yoxlanır | Gözlənilən |
|---|---|---|
| `Sifarisler` → addım `Faylları birləşdir` (Applied Steps-də bas) | Birləşmiş sətir | 124 982 |
| `Sifarisler` → addım `Yalnız sifariş sətirlərini saxla` | Yekun/boş sətirlər atılıb | 124 976 |
| `Sifarisler` → son addım | Sətir (təkrarlar silinib) | 123 500 |
| `Sifarisler[Şəhər/Rayon]` | distinct (fərqli dəyər) | 11 |
| `Sifarisler[Ödəniş üsulu]` | distinct | 3 (Kart, Nağd, Onlayn) |
| `Sifarisler[Ləğv edilib?]` | distinct | 2 (Bəli, Xeyr) |
| `Sifarisler[Restoran ID]` / `[Kuryer ID]` | distinct | 61 / 80 |
| `Sifarisler[Məbləğ]` | Max | 169,22 |
| `Sifarisler[Çatdırılma müddəti]` | Min / Max | 10 / 128 |
| `Restoranlar` | sətir, `Mətbəx` distinct, `Rayon` distinct | 61, 10, 11 |
| `Kuryerler` | sətir, `Nəqliyyat` distinct | 80, 5 |
| `Hava` | sətir, `Hava vəziyyəti` distinct, `Temperatur` Min/Max | 365, 5, −4 / 38 |

Sətir sayını Power Query-də görmək çətindir (aşağıda "999+ rows" yazır). Dəqiq saylar bölmə 5-də, yükləmədən sonra yoxlanır. Column profile-da **Count** sətri sətir sayını göstərir.

---

## 5. Close & Apply və sətir sayları

☐ Power Query Editor-də **Home → Close & Apply**. Pəncərə bağlanır, cədvəllər modelə yüklənir. `Sifarisler` 12 faylı oxuduğu üçün 1–5 dəqiqə çəkə bilər.
☐ Yükləmə zamanı xəta pəncərəsi çıxsa → bölmə 12.
☐ Solda **Table view** (cədvəl ikonu, ikinci ikon). Sağda **Data** panelində cədvələ bas. Ekranın aşağı solunda sətir sayı yazılır:

| Cədvəl | Gözlənilən sətir |
|---|---|
| Sifarisler | **123 500** |
| Restoranlar | **61** |
| Kuryerler | **80** |
| Hava | **365** |

☐ Sağdakı **Data** panelində yalnız bu 4 cədvəl olmalıdır. Xəritələr (`Rayon_xeritesi` və s.) orada görünürsə, onların Enable load-u söndürülməyib: **Transform data** → sorğuya sağ klik → Enable load işarəsini götür → Close & Apply.

---

## 6. Əlaqələr (model)

**Əlaqə (relationship)** = iki cədvəli ortaq sütunla bağlayan xətt. **1:\*** (bir-çox) = kataloqda hər kod bir dəfə, faktda çox dəfə. **Single** = filtr yalnız kataloqdan fakta axır (restoran seçəndə sifarişlər süzülür, əksinə yox).

Bu bölmədə **3 əlaqə** qurulur. 4-cü (Tarix) bölmə 7-də, Tarix cədvəli yarananda qurulur.

☐ Solda **Model view** (üçüncü ikon, üç qutu).
☐ **Home → Manage relationships**. Power BI özü bəzi əlaqələr yaradıbsa, burada görünəcək. Aşağıdakı siyahıda olmayan hər əlaqəni seç → **Delete**.
☐ Hər çatışmayan əlaqə üçün **New** bas və belə doldur:

| # | Yuxarı cədvəl (From) | Sütun | Aşağı cədvəl (To) | Sütun | Cardinality | Cross filter direction | Make active |
|---|---|---|---|---|---|---|---|
| 1 | `Sifarisler` | `Restoran ID` | `Restoranlar` | `Restoran ID` | Many to one (\*:1) | Single | ☑ |
| 2 | `Sifarisler` | `Kuryer ID` | `Kuryerler` | `Kuryer kodu` | Many to one (\*:1) | Single | ☑ |
| 3 | `Sifarisler` | `Tarix` | `Hava` | `Tarix` | Many to one (\*:1) | Single | ☑ |

Qeydlər:
- Pəncərədə cədvəli açılan siyahıdan seçirsən, sütunu isə aşağıdakı önizləmədə **sütun başlığına klikləyərək** seçirsən (sütun boz rəngə boyanır).
- Power BI bəzi versiyalarda cədvəlləri tərsinə göstərir (yuxarıda `Restoranlar`, aşağıda `Sifarisler`). Onda Cardinality **One to many (1:\*)** olmalıdır. Məna eynidir: "bir" tərəf kataloqdur.
- **Kuryerler əlaqəsini Power BI heç vaxt özü yaratmır**, çünki sütun adları fərqlidir (`Kuryer ID` ≠ `Kuryer kodu`). Onu mütləq əllə qur.
- Model view-da sütunu bir cədvəldən digərinin sütununun üstünə **sürükləmək** də əlaqə yaradır. Sonra xəttə iki klik edib ayarları yoxla.

☐ **Manage relationships**-də indi düz **3** sətir olmalıdır, hamısı **Active** (☑).

---

## 7. Tarix cədvəli

**Tarix cədvəli** = ilin hər günü üçün bir sətir olan təqvim. Lazımdır, çünki "keçən ay" (`DATEADD`) kimi funksiyalar yalnız boşluqsuz təqvimlə düz işləyir. Həm də ay adları, həftənin günü burada saxlanır.

### 7.1. Cədvəli yarat
☐ **Table view**-da lentdə **Table tools → New table** (və ya **Modeling → New table**). Yuxarıda formula çubuğu açılır.
☐ Orada yazılmış `Table = `-i sil və aşağıdakı kodu yapışdır → **Enter** (və ya çubuğun solundakı ✓):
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
Bu kod nə edir: `CALENDAR` 2025-01-01-dən 2025-12-31-ə qədər hər gün üçün bir sətir (`Date` sütunu) yaradır. `ADDCOLUMNS` ona İl, Rüb, Ay, Həftənin günü kimi sütunlar əlavə edir. Ətraflı izah: `03_model_ve_dax.md`, bölmə 2.

☐ **Yoxla:** `Tarix` cədvəlində **365** sətir, 9 sütun: `Date`, `İl`, `Rüb`, `Ay nömrəsi`, `Ay`, `İl-Ay`, `Həftənin günü nömrəsi`, `Həftənin günü`, `Həftəsonu`.
☐ `Date` sütununa bas → **Column tools → Data type** = **Date** olmalıdır. "Date/time"-dırsa, **Date** seç.

### 7.2. Sort by Column (ayları təqvim sırası ilə düzmək)
Bunu etməsən, Power BI ayları əlifba ilə düzür: Aprel, Avqust, Dekabr... Bu səhvdir.
☐ **Table view** → `Tarix` cədvəli → `Ay` sütununun başlığına bas.
☐ **Column tools → Sort by column → Ay nömrəsi**.
☐ `Həftənin günü` sütununa bas → **Sort by column → Həftənin günü nömrəsi**.

### 7.3. Mark as date table
Power BI-a "rəsmi təqvim budur" deməkdir. Bundan sonra `DATEADD` bu cədvəllə işləyir.
☐ **Table view** → `Tarix` cədvəli seçili → **Table tools → Mark as date table**.
☐ Pəncərədə **Date column = `Date`** → "Validated successfully" yazısı çıxır → **OK**.
(Yeni versiyalarda bu bir açar (switch) kimidir: aç, sonra `Date` sütununu seç.)

### 7.4. 4-cü əlaqə: Tarix → Sifarisler
☐ **Model view → Home → Manage relationships → New**:

| # | Yuxarı cədvəl | Sütun | Aşağı cədvəl | Sütun | Cardinality | Cross filter direction |
|---|---|---|---|---|---|---|
| 4 | `Sifarisler` | `Tarix` | `Tarix` | `Date` | Many to one (\*:1) | Single |

☐ **Manage relationships**-də indi **düz 4** sətir olmalıdır, **hamısı Active**:
1. `Sifarisler (Restoran ID)` → `Restoranlar (Restoran ID)`
2. `Sifarisler (Kuryer ID)` → `Kuryerler (Kuryer kodu)`
3. `Sifarisler (Tarix)` → `Hava (Tarix)`
4. `Sifarisler (Tarix)` → `Tarix (Date)`

**Olmamalı olanlar:** `Tarix` ↔ `Hava` əlaqəsi, `Restoranlar[Rayon]` ↔ `Sifarisler[Şəhər/Rayon]` əlaqəsi. Varsa, sil. (Birincisi rayon restoranın yeridir, ikincisi müştərinin ünvanıdır, fərqli şeylərdir.)

☐ **Model view-da səliqə:** `Sifarisler`-i ortaya sürüklə, 4 kataloqu (`Restoranlar`, `Kuryerler`, `Hava`, `Tarix`) ətrafına. Ulduz görünsün. **Ekran şəklini saxla** (Windows: **Win+Shift+S**) — təqdimat üçün lazımdır.

**Ulduz sxemi** = fakt cədvəli ortada, kataloqlar ətrafında, hər biri fakta bir xətlə bağlı.

### 7.5. İyerarxiya (tövsiyə olunur)
**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni (İl → Rüb → Ay → Gün). Qrafikdə ↓ oxu ilə aşağı enmək olur.
☐ Sağda **Data** panelində `Tarix` cədvəlini aç → `İl` sütununa sağ klik → **Create hierarchy**. `İl Hierarchy` yaranır.
☐ `Rüb`-a sağ klik → **Add to hierarchy → İl Hierarchy**. Sonra eyni ilə `Ay`, sonra `Date` (bu sıra ilə).
☐ `İl Hierarchy`-yə sağ klik → **Rename** → `Tarix iyerarxiyası`.
☐ Eyni yolla `Restoranlar`-da: `Mətbəx` → **Create hierarchy**, sonra `Restoran adı` əlavə et. Ad: `Mətbəx iyerarxiyası`. (Səhifə 2-də lazımdır.)

---

## 8. Sütunları gizlətmək və "Don't summarize"

**Niyə:** `Məbləğ` sütununu vizuala birbaşa atsan, Power BI onu özü toplayır, **ləğvlər daxil**. Bu səhv rəqəmdir. Onun əvəzinə `[Gəlir]` ölçüsü işlənməlidir. Gizlətmək bu səhvin qarşısını alır. Gizli sütun modeldə qalır, əlaqələr və ölçülər işləyir.

☐ Sağda **Data** panelində sütuna sağ klik → **Hide in report view**. Bu sütunları gizlət:

| Cədvəl | Gizlət |
|---|---|
| Sifarisler | `Restoran ID`, `Kuryer ID`, `Tarix`, `Sifariş ID`, `Müştəri ID`, `Tarix və Saat`, `Məbləğ`, `Çatdırılma haqqı`, `Çatdırılma müddəti`, `Reytinq` |
| Hava | `Tarix` |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` |

Görünən qalır: `Sifarisler[Saat]`, `[Şəhər/Rayon]`, `[Ödəniş üsulu]`, `[Ləğv edilib?]`, `[Məbləğ şübhəli]` və kataloqların qalan sütunları.

☐ **Don't summarize:** bu 3 sütun rəqəmdir, Power BI onları özü toplamağa çalışır (məs. saatları cəmləyir). Sütunu seç → **Column tools → Summarization → Don't summarize**:
`Sifarisler[Saat]`, `Hava[Temperatur]`, `Tarix[İl]`.

---

## 9. `_Ölçülər` cədvəli və 13 ölçü

**DAX** = Power BI-ın düstur dili (Excel düsturlarına bənzəyir, amma bütöv cədvəllərlə işləyir).

### 9.1. Boş "qovluq" cədvəli
☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.

### 9.2. Ölçü əlavə etmək
☐ Sağda **Data** panelində `_Ölçülər` cədvəlini seç → **Home → New measure**. Formula çubuğu açılır.
☐ Orada yazılmış `Measure = `-i sil, ölçünün kodunu **tam** yapışdır → **Enter**.
☐ Ölçü seçili ikən **Measure tools** lentində formatı ver (cədvəl 9.4).
☐ Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
☐ İlk ölçü yarandıqdan sonra `_Ölçülər` cədvəlindəki boş `Column1` sütununa sağ klik → **Delete from model** → Yes. Cədvəl kalkulyator ikonu alır və siyahının ən yuxarısına qalxır.

**Sıra vacibdir:** sonrakı ölçülər əvvəlkilərə istinad edir (`[Sifariş sayı]` kimi). 1-dən 13-ə qədər sıra ilə əlavə et.

### 9.3. 13 ölçünün kodu

**1. Sifariş sayı**
```dax
Sifariş sayı = COUNTROWS ( Sifarisler )
```

**2. Ləğv edilən sifariş**
```dax
Ləğv edilən sifariş = CALCULATE ( [Sifariş sayı], Sifarisler[Ləğv edilib?] = "Bəli" )
```

**3. Ləğv faizi**
```dax
Ləğv faizi = DIVIDE ( [Ləğv edilən sifariş], [Sifariş sayı] )
```

**4. Gəlir**
```dax
Gəlir = CALCULATE ( SUM ( Sifarisler[Məbləğ] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
```

**5. Orta çek**
```dax
Orta çek =
VAR Gelir = [Gəlir]
VAR CekSayi =
    CALCULATE ( COUNT ( Sifarisler[Məbləğ] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
RETURN
    DIVIDE ( Gelir, CekSayi )
```

**6. Orta çatdırılma müddəti**
```dax
Orta çatdırılma müddəti = AVERAGE ( Sifarisler[Çatdırılma müddəti] )
```

**7. Orta reytinq**
```dax
Orta reytinq = AVERAGE ( Sifarisler[Reytinq] )
```

**8. Keçən ayın gəliri**
```dax
Keçən ayın gəliri = CALCULATE ( [Gəlir], DATEADD ( Tarix[Date], -1, MONTH ) )
```

**9. MoM artım %**
```dax
MoM artım % =
VAR BuAy = [Gəlir]
VAR KecenAy = [Keçən ayın gəliri]
RETURN
    IF ( HASONEVALUE ( Tarix[İl-Ay] ), DIVIDE ( BuAy - KecenAy, KecenAy ) )
```

**10. Çatdırılma haqqı**
```dax
Çatdırılma haqqı = CALCULATE ( SUM ( Sifarisler[Çatdırılma haqqı] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
```

**11. Gecikmə faizi**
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

**12. Gəlir payı %**
```dax
Gəlir payı % = DIVIDE ( [Gəlir], CALCULATE ( [Gəlir], ALLSELECTED ( Restoranlar ) ) )
```

**13. Gündə orta sifariş**
```dax
Gündə orta sifariş = DIVIDE ( [Sifariş sayı], DISTINCTCOUNT ( Sifarisler[Tarix] ) )
```

Hər ölçünün sadə izahı `03_model_ve_dax.md` (bölmə 5) və `04_dashboard_plani.md` (bölmə 0.1) fayllarındadır.

> **Ölçü adındakı `?`, `%`, Azərbaycan hərfləri** problem deyil. Amma ad kodda necə yazılıbsa, digər ölçülərdə də elə yazılmalıdır (`[Gəlir]`, `[Sifariş sayı]`).

### 9.4. Formatlar və filtrsiz kart yoxlaması

**Format necə verilir:** ölçünü seç → **Measure tools** lentində:
- `#,0` → **Format: Whole number**, vergül (`,`) düyməsini aç.
- `0.0%` → **Format: Percentage**, ondalıq sayı = 1.
- `0.00` / `#,0.0` → **Format: Decimal number**, ondalıq sayı = 2 / 1, vergül düyməsi aç.
- `#,0.00 "AZN"`, `0.0 "dəq"` → **Format** açılan siyahısında **Custom** seç (bəzi versiyalarda format sahəsinə birbaşa yazmaq olur) və mətni olduğu kimi yapışdır.

**Yoxlama:** boş səhifəyə **Card** vizualı qoy (Visualizations panelində "123" ikonlu kart), ölçünü **Fields** sahəsinə sürüklə. Heç bir filtr/slicer seçilməsin.
Kart `2.19M` kimi qısaldırsa: vizualı seç → **Format visual → Visual → Callout value → Display units = None**.

| # | Ölçü | Format | Gözlənilən rəqəm (filtrsiz Card) |
|---|---|---|---|
| 1 | Sifariş sayı | `#,0` | **123 500** |
| 2 | Ləğv edilən sifariş | `#,0` | **5 366** |
| 3 | Ləğv faizi | `0.0%` | **4,3%** (dəqiq 4,34%) |
| 4 | Gəlir | `#,0.00 "AZN"` | **2 191 048,73 AZN** |
| 5 | Orta çek | `#,0.00 "AZN"` | **18,58 AZN** |
| 6 | Orta çatdırılma müddəti | `0.0 "dəq"` | **37,1 dəq** (dəqiq 37,07) |
| 7 | Orta reytinq | `0.00` | **4,58** (dəqiq 4,578) |
| 8 | Keçən ayın gəliri | `#,0.00 "AZN"` | 1 979 736,97 AZN (yalnız yoxlama üçün, dashboard-da kartda işlətmə; bu rəqəm Power BI-da yoxlanmayıb) |
| 9 | MoM artım % | `0.0%` | **boş** (düzdür: bütün il üçün MoM mənasızdır) |
| 10 | Çatdırılma haqqı | `#,0.00 "AZN"` | **221 295,30 AZN** |
| 11 | Gecikmə faizi | `0.0%` | **21,7%** (dəqiq 21,65%) |
| 12 | Gəlir payı % | `0.0%` | **100,0%** |
| 13 | Gündə orta sifariş | `#,0.0` | **338,4** |

Ondalıq ayırıcı (vergül və ya nöqtə) Windows-un dil ayarından asılıdır. `2,191,048.73` və `2 191 048,73` eyni rəqəmdir.

### 9.5. Aylar üzrə yoxlama (MoM)
☐ Boş səhifəyə **Table** vizualı qoy. **Columns** sahəsinə sırayla: `Tarix[Ay]`, `[Sifariş sayı]`, `[Gəlir]`, `[Keçən ayın gəliri]`, `[MoM artım %]`.
☐ Ayların sırası Yanvar → Dekabr olmalıdır (əlifba yox). Deyilsə: bölmə 7.2.

| Ay | Sifariş sayı | Gəlir (AZN) | MoM artım % |
|---|---|---|---|
| Yanvar | 9 270 | 165 401,65 | *(boş)* |
| Fevral | 8 810 | 156 687,26 | −5,3% |
| Mart | 11 527 | 203 105,88 | +29,6% |
| Aprel | 9 726 | 174 618,89 | −14,0% |
| May | 10 204 | 180 202,07 | +3,2% |
| İyun | 9 400 | 169 111,40 | −6,2% |
| İyul | 10 104 | 180 031,22 | +6,5% |
| Avqust | 10 349 | 186 931,64 | +3,8% |
| Sentyabr | 9 977 | 178 151,13 | −4,7% |
| Oktyabr | 10 709 | 187 410,14 | +5,2% |
| Noyabr | 11 280 | 198 085,69 | +5,7% |
| Dekabr | 12 144 | 211 311,76 | +6,7% |
| Cəm | 123 500 | 2 191 048,73 | *(boş)* |

**İyul sətrinə xüsusi bax.** İyul faylında sütun adları fərqlidir (`Mebleg`). Gəlir İyulda boşdursa, `Sifarisler` sorğusunun `İyul sütun adlarını düzəlt` addımı işləməyib.

### 9.6. Hava üzrə yoxlama (Hava əlaqəsi işləyirmi?)
☐ Table: `Hava[Hava vəziyyəti]`, `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Gündə orta sifariş]`.

| Hava vəziyyəti | Sifariş sayı | Orta müddət (dəq) | Gecikmə faizi | Gündə orta sifariş |
|---|---|---|---|---|
| Günəşli | 49 189 | 32,0 | 6,7% | 315,3 |
| Buludlu | 26 908 | 31,9 | 6,6% | 309,3 |
| Yağışlı | 28 675 | 50,2 | 62,3% | 448,0 |
| Küləkli | 16 740 | 35,7 | 15,5% | 310,0 |
| Qarlı | 1 988 | 62,7 | 86,5% | 497,0 |

☐ Yoxlamadan sonra bu yoxlama səhifəsini silə bilərsən (səhifə sekmesinə sağ klik → **Delete page**), ya da sona qədər saxla.

---

## 10. Dashboard səhifələri

**Dashboard** = bir neçə səhifədə əsas rəqəmləri göstərən interaktiv hesabat. Plan: `04_dashboard_plani.md`. 4 əsas səhifə + 1 drill-through + 1 tooltip səhifəsi.

### 10.0. Vizual qoymağın ümumi qaydası
1. Səhifədə boş yerə klik (heç nə seçili olmasın).
2. Sağda **Visualizations** panelində vizualın ikonuna bas (siçanı üstünə gətirəndə adı çıxır). Səhifədə boş çərçivə yaranır.
3. Çərçivə seçili ikən sağda **Data** panelindən sahəni (sütun və ya ölçü) Visualizations panelinin aşağısındakı **"quyulara"** (field wells: X-axis, Y-axis, Values və s.) sürüklə.
4. Başlıq: **Format visual (fırça ikonu) → General → Title → Text**. Məs. "Rayon üzrə sifariş sayı, 2025 (ədəd)".
5. Sıralama: vizualın sağ yuxarı küncündə **⋯ (More options) → Sort axis** → ölçünü seç → **Sort descending** (azalan).

**Vizual adları** (Visualizations panelində):
| Bizim ad | Power BI-da ad | Quyular |
|---|---|---|
| Kart | Card | Fields |
| Üfüqi bar | Clustered bar chart | Y-axis (kateqoriya), X-axis (rəqəm) |
| Şaquli sütun | Clustered column chart | X-axis (kateqoriya), Y-axis (rəqəm) |
| Xətt | Line chart | X-axis, Y-axis |
| Xətt + sütun | Line and clustered column chart | X-axis, Column y-axis, Line y-axis |
| Cədvəl | Table | Columns |
| Matris (pivot cədvəl) | Matrix | Rows, Columns, Values |
| Nöqtə qrafiki | Scatter chart | Values, X Axis, Y Axis, Legend |
| Filtr düyməsi | Slicer | Field |

### 10.1. Tema və səhifə fonu (bir dəfə)
☐ **View → Themes → Customize current theme** → **Name and colors**: **Color 1** = `#2E6F9E`, **Color 2** = `#B0B0B0`, **Color 3** = `#5D6D7E`, **Color 4** = `#7FB3D5`, **Color 5** = `#E67E22` → **Apply**.
☐ Səhifədə boş yerə klik → **Format page** (fırça) → **Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.

### 10.2. Slicer-lər (filtr düymələri)
**Slicer** = istifadəçinin kliklə filtr seçdiyi vizual. Hər əsas səhifənin **sol** sütununda, eyni sıra ilə.

| # | Slicer başlığı | Field | Stil | Səhifələr |
|---|---|---|---|---|
| 1 | Ay | `Tarix[Ay]` | Dropdown | 1, 2, 3, 4 |
| 2 | Hava | `Hava[Hava vəziyyəti]` | Tile | 1, 2, 3, 4 |
| 3 | Çatdırılma rayonu | `Sifarisler[Şəhər/Rayon]` | Dropdown | 1, 2, 3, 4 |
| 4 | Nəqliyyat | `Kuryerler[Nəqliyyat]` | Tile | 3, 4 |
| 5 | Mətbəx | `Restoranlar[Mətbəx]` | Dropdown | 2 |

Stil: slicer-i seç → **Format visual → Visual → Slicer settings → Options → Style** = Dropdown və ya Tile.

### 10.3. Səhifə 1 — Ümumi baxış
☐ Səhifə sekmesinə (aşağıda "Page 1") iki klik → ad: `Ümumi baxış`.
☐ Yuxarıya başlıq: **Insert → Text box** → "FoodGo — 2025 ümumi baxış".
☐ Solda slicer 1, 2, 3.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 6 KPI kartı (yuxarıda, yan-yana) | 6 ayrı **Card** | Hər karta bir ölçü → Fields: `[Gəlir]`, `[Sifariş sayı]`, `[Orta çek]`, `[Ləğv faizi]`, `[Orta çatdırılma müddəti]`, `[Orta reytinq]` | 2,19 mln AZN · 123 500 · 18,58 AZN · 4,3% · 37,1 dəq · 4,58 |
| Aylıq gəlir və artım | **Line and clustered column chart** | X-axis: `Tarix[Ay]`; Column y-axis: `[Gəlir]`; Line y-axis: `[MoM artım %]` | Dekabr 211 311,76 AZN; Mart +29,6%; Aprel −14,0% |
| Saat üzrə sifariş | **Clustered column chart** | X-axis: `Sifarisler[Saat]`; Y-axis: `[Sifariş sayı]` | 20:00 = 13 637; 19:00 = 12 413 |
| Həftənin günü | **Clustered column chart** | X-axis: `Tarix[Həftənin günü]`; Y-axis: `[Gündə orta sifariş]` | Cümə 380,0; Çər. 303,5 |

Qeydlər:
- Gəlir kartında **Format visual → Visual → Callout value → Display units = Millions** (2,19 mln). Qalan kartlarda **Auto**.
- Saat vizualında **Format visual → Visual → X-axis → Type = Categorical**. Yoxsa saatlar kəsilməz rəqəm kimi göstərilir.
- Ay oxu: **⋯ → Sort axis → Ay → Sort ascending** (Yanvar → Dekabr).

### 10.4. Səhifə 2 — Harada: rayonlar və restoranlar
☐ Səhifə sekmesinə sağ klik → **Duplicate page** (başlıq, slicer, fon hazır qalır). Ad: `Harada`. Köhnə qrafikləri sil (seç → Delete), slicer-ləri saxla. Solda slicer 5 (Mətbəx) əlavə et.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| 3 KPI | 3 **Card** | `[Gəlir]`, `[Orta çek]`, `[Ləğv faizi]` | 2,19 mln AZN · 18,58 · 4,3% |
| Rayon üzrə sifariş | **Clustered bar chart**, azalan | Y-axis: `Sifarisler[Şəhər/Rayon]`; X-axis: `[Sifariş sayı]` | Nəsimi 18 587 … Qaradağ 3 992 |
| Mətbəx → Restoran | **Clustered bar chart** | Y-axis: `Mətbəx iyerarxiyası` (və ya `Restoranlar[Mətbəx]`, altına `Restoranlar[Restoran adı]`); X-axis: `[Gəlir]` | Suşi 493 998,86 AZN; Kofe 110 032,54 AZN |
| Top 10 restoran | **Clustered bar chart** | Y-axis: `Restoranlar[Restoran adı]`; X-axis: `[Gəlir]`; Top N filtri (aşağıda) | Ulduz Suşi Bar 122 006,59 AZN |
| Restoran cədvəli | **Table** | Columns: `Restoranlar[Restoran adı]`, `Restoranlar[Mətbəx]`, `[Gəlir]`, `[Gəlir payı %]`, `[Orta çek]`, `[Ləğv faizi]`, `[Orta reytinq]` | Ulduz Suşi Bar 5,6% |

Qeydlər:
- **Top N:** vizualı seç → sağda **Filters** paneli → `Restoran adı` → **Filter type = Top N** → **Show items: Top**, `10` → **By value** sahəsinə `[Gəlir]` sürüklə → **Apply filter**.
- **Drill-down** (mətbəxdən restorana enmək): vizualın yuxarısında **↓** (Drill down) düyməsini aç, sonra bir bar-a klik.
- **Şərti formatlama** (cədvəldə): **Format visual → Visual → Cell elements** → Series = `Ləğv faizi` → **Background color = On** → **fx** → Format style = **Gradient**, Minimum ağ, Maximum `#C0392B`.

### 10.5. Səhifə 3 — Çatdırılma və gecikmə
☐ Səhifə 1-i **Duplicate page** → ad: `Gecikmə`. Köhnə qrafikləri sil. Solda slicer 4 (Nəqliyyat) əlavə et.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| 3 KPI | 3 **Card** | `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | 37,1 dəq · 21,7% · 4,58 |
| Hava üzrə gecikmə | **Clustered bar chart**, azalan | Y-axis: `Hava[Hava vəziyyəti]`; X-axis: `[Gecikmə faizi]` | Qarlı 86,5% · Yağışlı 62,3% · Küləkli 15,5% · Günəşli 6,7% · Buludlu 6,6% |
| Rayon üzrə müddət | **Clustered bar chart**, azalan | Y-axis: `Sifarisler[Şəhər/Rayon]`; X-axis: `[Orta çatdırılma müddəti]` | Xəzər 54,2 · Qaradağ 51,8 … Nəsimi 30,5 dəq |
| Saat üzrə müddət | **Line chart** | X-axis: `Sifarisler[Saat]` (Type = Categorical); Y-axis: `[Orta çatdırılma müddəti]` | 19:00 = 41,7; 20:00 = 41,9 dəq; qalan saatlar 32,7–36,1 |
| Hava × nəqliyyat | **Matrix** | Rows: `Kuryerler[Nəqliyyat]`; Columns: `Hava[Hava vəziyyəti]`; Values: `[Orta çatdırılma müddəti]` | Piyada × Qarlı 70,0; Avtomobil × Küləkli 31,3; Motosiklet × Küləkli 37,5 dəq |
| Qeyd mətni | **Text box** (aşağıda) | "Gecikmə = çatdırılma 45 dəqiqədən uzun (FoodGo-nun rəsmi həddi datada yoxdur)" | — |

☐ Matrix rəngi: **Format visual → Visual → Cell elements → Background color = On → fx → Gradient**, Minimum `#FFFFFF`, Maximum `#C0392B`.
☐ **Canlı yoxlama:** Hava slicer-ində `Yağışlı` seç → KPI kartlarında **50,2 dəq** və **62,3%** görünməlidir. Sonra seçimi təmizlə (slicer-in sağ yuxarısında silgi ikonu).

### 10.6. Səhifə 4 — Kuryerlər
☐ Səhifə 3-ü **Duplicate page** → ad: `Kuryerlər`. Köhnə qrafikləri sil (Nəqliyyat slicer-i qalsın).

> **Kuryer vizuallarında həmişə `Kuryerler[Kuryer kodu]` işlət, `Soyad Ad` yox.** 80 kuryerdən 4 ad iki dəfə təkrarlanır: `Kərimov Ruslan` (K-009, K-060), `Kərimova Aysel` (K-024, K-040), `Məmmədov Murad` (K-003, K-049), `Orucov Ramil` (K-010, K-041). Yalnız ad qoysan, Power BI iki fərqli adamı bir sətirdə toplayır. Cədvəldə adı kodun **yanına** əlavə etmək olar.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| Kuryer xəritəsi | **Scatter chart** | Values: `Kuryerler[Kuryer kodu]`; X Axis: `[Orta çatdırılma müddəti]`; Y Axis: `[Orta reytinq]`; Legend: `Kuryerler[Nəqliyyat]` | K-017: X 37,0, Y 3,96 (tək aşağıda) |
| Nəqliyyat üzrə müddət | **Clustered bar chart**, azalan | Y-axis: `Kuryerler[Nəqliyyat]`; X-axis: `[Orta çatdırılma müddəti]` | Piyada 44,2 · Moped 36,9 · Motosiklet 36,8 · Velosiped 36,8 · Avtomobil 35,8 |
| Kuryer cədvəli | **Table** | Columns: `Kuryerler[Kuryer kodu]`, `Kuryerler[Soyad Ad]`, `Kuryerler[Nəqliyyat]`, `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | K-019 34,96 dəq (ən sürətli); K-070 44,64 dəq (ən yavaş) |

☐ Scatter-də kodlar görünsün: **Format visual → Visual → Category label = On**.
☐ Cədvəldə ikonlar: **Cell elements** → Series = `Orta reytinq` → **Icons = On** → **fx** → Format style = **Rules**: `>= 4,5` yaşıl, `>= 4,2` sarı, `< 4,2` qırmızı. K-017 (3,96) qırmızı olmalıdır.
☐ Cədvəlin altına mətn: "Sağ klik → Drill through → Kuryer detalı".

### 10.7. Səhifə 5 — Kuryer detalı (drill-through)
**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin kuryer üçün** açılır.

☐ Yeni səhifə (aşağıda **+**) → ad: `Kuryer detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelinin aşağısında **Drill through** sahəsinə `Kuryerler[Kuryer kodu]` sürüklə.
☐ **Keep all filters = On**.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (K-017) |
|---|---|---|---|
| Kuryer adı | **Card** | Fields: `Kuryerler[Soyad Ad]` (açılan oxdan **First** seç) | İsmayılova Səma |
| 4 KPI | 4 **Card** | `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | 1 545 · 37,0 dəq · 21,6% · 3,96 |
| Aylar üzrə reytinq | **Line chart** | X-axis: `Tarix[Ay]`; Y-axis: `[Orta reytinq]` | Yanvar–İyul 4,44–4,73; Avqust 3,20 … Dekabr 3,15 |
| Aylar üzrə müddət | **Line chart** | X-axis: `Tarix[Ay]`; Y-axis: `[Orta çatdırılma müddəti]` | 32,9–42,1 dəq, Avqustda sıçrayış yoxdur |
| Hava üzrə müddət | **Clustered bar chart** | Y-axis: `Hava[Hava vəziyyəti]`; X-axis: `[Orta çatdırılma müddəti]` | — (yoxlama rəqəmi yoxdur) |

☐ Yuxarı solda geri düyməsi (←) avtomatik çıxır. Çıxmasa: **Insert → Buttons → Back**.
☐ **Yoxla:** Səhifə 4-də cədvəldə `K-017` sətrinə sağ klik → **Drill through → Kuryer detalı**. Yuxarıdakı rəqəmlər görünməlidir. Geri qayıtmaq üçün ← düyməsinə **Ctrl + klik**.

### 10.8. Səhifə 6 — Rayon tooltip (gizli)
**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik pəncərə.

☐ Yeni səhifə → ad: `Rayon tooltip`.
☐ Boş yerə klik → **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip**.
☐ Vizuallar: 3 kiçik **Card** (`[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`) + **Clustered bar chart** (Y-axis: `Hava[Hava vəziyyəti]`, X-axis: `[Gecikmə faizi]`).
☐ Səhifə 2 və 3-dəki rayon bar-ını seç → **Format visual → General → Tooltips → Type = Report page → Page = Rayon tooltip**.
☐ `Rayon tooltip` sekmesinə sağ klik → **Hide page**.
☐ **Yoxla:** Səhifə 3-də `Xəzər` bar-ının üstünə gəl → sifariş 5 303, orta müddət 54,2 dəq, gecikmə 68,2%.

### 10.9. Sinxron slicer-lər
**Sinxron slicer** = bir səhifədə seçim edəndə digər səhifələrdə də eyni seçim olur.
☐ Səhifə 1-də `Ay` slicer-ini seç → **View → Sync slicers**. Sağda panel açılır, hər səhifə üçün iki sütun: **sinxron** (🔄 ikonu) və **görünən** (👁 ikonu).
☐ `Ümumi baxış`, `Harada`, `Gecikmə`, `Kuryerlər` üçün **hər ikisini** işarələ.
☐ Eynisini `Hava` və `Çatdırılma rayonu` slicer-ləri üçün et. `Nəqliyyat` slicer-ini yalnız `Gecikmə` və `Kuryerlər` üçün sinxronla.
(Duplicate page ilə köçürülmüş slicer-lər artıq hər səhifədədir. Sync slicers onları bir-birinə bağlayır. Power BI "eyni slicer-i sinxronlaşdıraq?" soruşsa → **Sync**.)

### 10.10. Naviqasiya düymələri
☐ Səhifə 1-də **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr yaranır (gizli səhifələr düşmür).
☐ Düyməni yuxarı sağa çək. **Ctrl+C** → digər 3 əsas səhifədə **Ctrl+V**.
☐ Power BI Desktop-da düyməyə **Ctrl + klik** ilə basılır.

### 10.11. "Nə etməli" qutusu (Səhifə 3-ün aşağısı)
☐ **Insert → Text box**, bu 3 tövsiyəni yaz (rəqəmlər `05_neticeler.md`-dən):
1. Gecikmələrin 71,1%-i yağışlı/qarlı 68 günə düşür → yağış proqnozu olan günlərdə və 19:00–21:00 arası əlavə avtomobilli kuryer.
2. Piyada kuryerlər hər rayonda 7,7–8,8 dəq gec çatdırır → yaxın ünvanlar və ya velosiped.
3. K-017-nin reytinqi Avqustdan 3,16-ya düşüb, sürəti normaldır → müştəri şikayətlərini yoxla.

☐ Hər səhifə bitəndə **ekran şəklini** saxla (Win+Shift+S). Təqdimatda lazım olacaq.

---

## 11. Yekun yoxlama cədvəli

Hamısı filtrsizdir (heç bir slicer seçilməyib), əgər başqa yazılmayıbsa. "Power BI-da alınan" sütununu özün doldur.

| # | Nə | Gözlənilən rəqəm (Python) | Power BI-da alınan | Fərq olsa nəyi yoxlamalı |
|---|---|---|---|---|
| 1 | `Sifarisler` sətir sayı | 123 500 | | 124 976 → `Təkrarları sil` addımı yoxdur. 124 982 → `Yalnız sifariş sətirlərini saxla` işləməyib. Çox az → `DataQovluq` səhv qovluğu göstərir (bütün 12 fayl oxunmayıb) |
| 2 | `Restoranlar` sətir | 61 | | 63 → `Təkrarları sil` addımı və ya `Mətbəxi düzəlt` (Desert → Şirniyyat) işləməyib |
| 3 | `Kuryerler` sətir | 80 | | Fayl `;` ayırıcısı ilə oxunmayıb (`Mənbə` addımı) |
| 4 | `Hava` sətir | 365 | | 372 → boş xanalar atılmayıb (`Geniş cədvəli uzun et`) |
| 5 | `Tarix` sətir | 365 | | DAX kodu tam yapışdırılmayıb |
| 6 | Əlaqələr | 4, hamısı Active, \*:1, Single | | Bölmə 6 və 7.4 |
| 7 | `[Sifariş sayı]` | 123 500 | | №1 ilə eyni |
| 8 | `[Ləğv edilən sifariş]` | 5 366 | | `Ləğv edilib?`-də 2-dən çox dəyər var → `Legv_xeritesi` |
| 9 | `[Ləğv faizi]` | 4,34% | | №7, №8 |
| 10 | `[Gəlir]` | 2 191 048,73 AZN | | Təxminən 180 min az → İyul məbləği boşdur (`İyul sütun adlarını düzəlt`). Çox böyük (~880 min artıq) → 9999-lar null olmayıb (`Şübhəli məbləği boş et`). Vergül/nöqtə səhvi → `Məbləğdən valyuta işarəsini sil` |
| 11 | `[Orta çek]` | 18,58 AZN | | 18,55 → məxrəcdə `COUNT` yox, `COUNTROWS` yazılıb |
| 12 | `[Orta çatdırılma müddəti]` | 37,07 dəq | | `0:41` formatı çevrilməyib (`Müddəti dəqiqəyə çevir`) |
| 13 | `[Orta reytinq]` | 4,578 | | 55/10/0 null olmayıb (`Şkaladan kənar reytinqi null et`) |
| 14 | `[Çatdırılma haqqı]` | 221 295,30 AZN | | `Çatdırılma haqqını rəqəmə çevir` |
| 15 | `[Gecikmə faizi]` | 21,65% | | `VAR Hedd = 45` dəyişdirilib? |
| 16 | `[Gündə orta sifariş]` | 338,4 | | `DISTINCTCOUNT ( Sifarisler[Tarix] )` — `Tarix` tipi tarix-saat olarsa, çox gün sayılar |
| 17 | `[Gəlir payı %]` | 100,0% | | — |
| 18 | `[MoM artım %]` Mart / Aprel | +29,6% / −14,0% | | Hamısı boşdursa → Mark as date table (7.3) və ya Tarix əlaqəsi (7.4) |
| 19 | Ödəniş üsulu üzrə `[Sifariş sayı]` | Kart 68 157 · Nağd 30 507 · Onlayn 24 836 | | `Odenis_xeritesi` |
| 20 | Rayon üzrə `[Sifariş sayı]` | Nəsimi 18 587 · Yasamal 17 022 · Xətai 15 745 · Nərimanov 14 493 · Binəqədi 11 688 · Səbail 11 543 · Nizami 10 557 · Sabunçu 7 860 · Suraxanı 6 710 · Xəzər 5 303 · Qaradağ 3 992 | | `Rayon_xeritesi`, `Rayondan Bakı sözünü sil` |
| 21 | Hava `Yağışlı` seçiləndə müddət / gecikmə | 50,2 dəq / 62,3% | | Hava əlaqəsi (№3, bölmə 6) |
| 22 | Top restoran `[Gəlir]` | Ulduz Suşi Bar 122 006,59 AZN | | Restoran əlaqəsi |
| 23 | K-017 `[Orta reytinq]` | 3,96 | | Kuryer əlaqəsi (`Kuryer ID` → `Kuryer kodu`) |
| 24 | Vizualda "(Blank)" sətri | olmamalıdır | | Hansı kataloqdan sahə qoyulubsa, onun əlaqəsi yoxdur və ya kod uyğun gəlmir |

Fərq tapıb həll edə bilmirsənsə: **sətrin nömrəsini, gördüyün rəqəmi, vizualda nə seçildiyini** Claude-a göndər.

---

## 12. Ən çox rast gəlinən xətalar və həlli

| Xəta mətni (və ya əlamət) | Səbəb | Həll |
|---|---|---|
| `DataSource.Error: Could not find a part of the path 'C:\...\Sifarisler_aylar_uzre'` və ya `Could not find file '...Restoranlar.xlsx'` | `DataQovluq` yolu səhvdir | **Home → Manage Parameters → DataQovluq → Current Value**-nu yoxla: (1) sonunda `\` var? (2) qovluq iç-içədir? (bölmə 0.3-dəki tələ) (3) yolda hərf səhvi? File Explorer-də yolu yenidən kopyala. Sonra **Refresh Preview** |
| `Expression.Error: The name 'Rayon_xeritesi' wasn't recognized` (və ya `DataQovluq`, `Odenis_xeritesi`...) | Sorğu yaradılmayıb və ya adı fərqli yazılıb | Solda sorğu adını yoxla. Sağ klik → **Rename** → adı hərfi-hərfinə yaz (alt xətt, sonda boşluq yox) |
| `Expression.Error: The key didn't match any rows in the table` | (1) Xəritədə olmayan yazılış çıxıb. (2) Vərəq adı fərqlidir (`Hesabat`, `Restoranlar`, `Hava`) | Xətalı xanaya bas (Error sözünə) → hansı dəyər olduğunu gör. Xam fayl fərqli versiyadırsa, onu yenidən zip-dən aç. Xəta mətnini və dəyəri Claude-a göndər |
| `DataFormat.Error: We couldn't convert to Number` / `...to DateTime` | Tip çevirmə xətası: mətndə gözlənilməyən dəyər var | Applied Steps-də xətanın ilk çıxdığı addımı tap (adı: `Məbləği rəqəmə çevir`, `Mətni tarix-saata çevir` və s.). Xətalı xanaya bas, dəyəri gör. Claude-a göndər |
| `Expression.Error: ... Format ...` (tarix addımında) | Köhnə Power BI versiyası `DateTime.FromText(..., [Format=...])` seçimini tanımır | Power BI Desktop-u Microsoft Store-dan yenilə (**Library → Get updates**) |
| `Formula.Firewall: Query 'Sifarisler' (step ...) references other queries or steps, so it may not directly access a data source` | Power BI-ın məxfilik (privacy) qoruması | **File → Options and settings → Options → CURRENT FILE → Privacy → "Ignore the Privacy Levels and potentially improve performance"** → OK → Refresh |
| Kuryerlər cədvəlində `NÉ™qliyyat`, `KÉ™rimov` kimi pozulmuş hərflər | CSV UTF-8 kimi oxunmayıb | `Kuryerler.m`-i yenidən tam yapışdır (`Mənbə` addımında `Encoding = 65001` olmalıdır) |
| `Column 'Restoran ID' in Table 'Restoranlar' contains a duplicate value 'R-005' and this is not allowed for columns on the one side of a many-to-one relationship` | Kataloqda təkrar kod qalıb | **Transform data** → `Restoranlar` → son addım `Təkrarları sil` olmalıdır. `Mətbəxi düzəlt` addımında xəta yoxdur? Sonra Close & Apply. (`Kuryerler` və ya `Hava` üçün eyni məntiq) |
| Əlaqə yaradarkən: `You can't create a relationship between these two columns because one of the columns must have unique values` | Səhv sütun seçilib və ya Cardinality tərsdir | "Bir" tərəf həmişə kataloqdur (`Restoranlar`, `Kuryerler`, `Hava`, `Tarix`). Cardinality-ni **Many to one** / **One to many** ilə düzəlt |
| Əlaqə boz qırıq xətlə görünür (inactive) və ya "ambiguous" xəbərdarlığı | Artıq əlaqə var (məs. `Tarix` ↔ `Hava`) | **Manage relationships** → siyahıda yalnız bölmə 7.4-dəki 4 əlaqə qalsın. Artığını **Delete**, qalanların hamısı Active olsun |
| Relationship: `data types don't match` | `Tarix[Date]` tarix-saat, `Sifarisler[Tarix]` tarixdir | `Tarix[Date]` → **Column tools → Data type = Date** |
| Mark as date table: "validation failed" | `Date` sütununda təkrar və ya boş dəyər, və ya tip Date deyil | DAX kodunu yenidən yapışdır, `Date` tipini **Date** et |
| Aylar Aprel, Avqust, Dekabr... sırası ilə | Sort by Column edilməyib | Bölmə 7.2 |
| Kartda `2.19M` | Qısaltma (Display units) | **Format visual → Callout value → Display units = None** (yoxlama üçün) |
| Vizualda `(Blank)` adlı sətir | Fakt cədvəlində kataloqda olmayan kod var və ya əlaqə yoxdur | Əlaqəni yoxla (bölmə 6). Kodlar `R-048` formasındadır? (`Restoran kodunu standartlaşdır` addımı) |
| `Məbləğ` cəmi çox böyük çıxır | Sütun birbaşa vizuala atılıb (ləğvlər daxil) | Sütunu yox, `[Gəlir]` ölçüsünü işlət. Sütunları gizlət (bölmə 8) |
| Ölçü yazanda: `The syntax for ... is incorrect` | Kod tam kopyalanmayıb və ya ölçü adı fərqlidir | Kodu yenidən tam yapışdır. İstinad etdiyi ölçü (`[Gəlir]` və s.) artıq yaradılıbmı? (sıra 1 → 13) |
| Close & Apply çox uzun çəkir | 12 Excel faylı oxunur | Gözlə (5 dəqiqəyə qədər normaldır). Kompüter zəifdirsə, digər proqramları bağla |

---

## 13. Saxlamaq

Tapşırıq faylında (`OXU_MENI.txt`) `.pbix` üçün ad formatı **verilməyib**. Tövsiyə olunan ad: `Soyad_Ad_FoodGo.pbix` (öz soyadın və adınla, məs. `Aliyev_Ali_FoodGo.pbix`). Müəllim başqa format deyibsə, onu işlət.

☐ **File → Save as** → yer: repo qovluğunda `neticeler\1_FoodGo\` → ad: `Soyad_Ad_FoodGo.pbix` → **Save**.
☐ Faylı bağla və yenidən aç. Bütün səhifələr və rəqəmlər yerindədirsə, iş bitib.
☐ `.pbix`-i layihə sahibinə ver (USB, Drive və ya GitHub-a yüklə).

> `.pbix` xam data yolunu (`DataQovluq`) özündə saxlayır. Başqa kompüterdə **Refresh** etmək üçün orada da xam data olmalı və `DataQovluq` dəyişdirilməlidir (bölmə 2, "Yolu sonra dəyişmək"). Refresh etmədən açanda isə son yüklənmiş data görünür.

---

## Yoxlanmayanlar
- **Bu təlimat Power BI-da baştan-başa sınanmayıb.** M və DAX kodu Linux-da yazılıb. Rəqəmlər Python skriptlərindən (`02_temizleme.py`, `03_model.py`, `04_analiz.py`) gəlir.
- Menyu adları Power BI Desktop-un 2024–2025 versiyalarına görədir. Yeni versiyada düymə bir az fərqli yerdə ola bilər (məs. **Format visual** panelinin bölmələri, **Mark as date table** açarı).
- `Keçən ayın gəliri` filtrsiz kartda 1 979 736,97 AZN gözləntisi `DATEADD`-in davranışına əsaslanır, Power BI-da yoxlanmayıb. Dashboard-a təsiri yoxdur.
- Windows-un "Extract All" pəncərəsinin iç-içə qovluq yaratması Windows versiyasından asılıdır. Ona görə həmişə `Restoranlar.xlsx`-in göründüyü qovluğu götür.
- `Formula.Firewall` xətasının çıxıb-çıxmayacağı yoxlanmayıb. Xəritə sorğuları heç bir fayla müraciət etmir, ona görə ehtimal ki çıxmayacaq. Çıxsa, həlli cədvəldədir.
