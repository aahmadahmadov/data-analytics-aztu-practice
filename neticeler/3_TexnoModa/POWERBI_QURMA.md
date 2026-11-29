# Power BI-da yığma təlimatı (Windows) — 3_TexnoModa

## Qısaca (3 cümlə)
Bu fayl TexnoModa hesabatını (`.pbix`) Windows kompüterində **sıfırdan** qurmaq üçün addım-addım təlimatdır. Power BI-ı heç vaxt açmamış adam da bunu yuxarıdan aşağı izləyə bilər: hər addımda hansı düyməyə basmaq, hansı faylı hara yapışdırmaq və hansı rəqəmi görməli olduğun yazılıb. Bütün yoxlama rəqəmləri Python skriptlərindən gəlir (cavab açarı), yəni Power BI-da eyni rəqəm çıxmalıdır.

> **Vacib:** bu təlimatdakı M və DAX kodu Linux kompüterində yazılıb və **heç vaxt Power BI-da işə salınmayıb**. Rəqəmlər Python-dan gəlir. Fərq və ya xəta çıxsa, bölmə 12-yə bax. Orada həll yoxdursa, **xəta mətnini, sorğunun və addımın adını** (və ya ölçünün adını, gördüyün rəqəmi və vizualda nə seçildiyini) Claude-a göndər.

Təxmini vaxt: 3–4 saat (birinci dəfə). 28 ölçü və 7 səhifə var, tələsmə.

**Sözlər** (təlimatda tez-tez işlənir):
- **Sorğu (query)** — Power Query-də bir cədvəli yükləyən və təmizləyən addımlar zənciri. Hər `.m` faylı = bir sorğu.
- **Ölçü (measure)** — DAX düsturu. Hesabatda nə seçirsənsə, ona görə yenidən hesablanır.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl. Bizdə iki fakt var: `Satislar` (hər satış sətri) və `Qaytarmalar` (hər qaytarma).
- **Kataloq (ölçü cədvəli, dimension)** — kodları izah edən cədvəl: `Mehsullar`, `Filiallar`, `Kampaniyalar`, `Tarix`.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-dakı rəqəmlər bunlarla eyni olmalıdır.

---

## Mündəricat
0. Hazırlıq (proqram, fayllar)
1. Power BI-ı açmaq və ilk ayarlar (Auto date/time, əlaqə avtomatikası, Privacy)
2. `DataQovluq` parametri
3. Sorğuları yaratmaq (sıra ilə, 10 sorğu)
4. Power Query-də yoxlama (tiplər və rəqəmlər)
5. Close & Apply və sətir sayları
6. Əlaqələr — birinci 4 əlaqə
7. Tarix cədvəli, Sort by Column, Mark as date table, son 2 əlaqə, iyerarxiyalar
8. Sütunları gizlətmək və "Don't summarize"
9. `_Ölçülər` cədvəli və 28 ölçü
10. Dashboard səhifələri (5 əsas + drill-through + tooltip)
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
☐ Açılan qovluqda `neticeler\3_TexnoModa\power_query\` qovluğunu tap. İçində **10 fayl** olmalıdır:
`DataQovluq.m`, `Filial_xeritesi.m`, `Odenis_xeritesi.m`, `Brend_xeritesi.m`, `Mehsullar.m`, `Filiallar.m`, `Kampaniyalar.m`, `Qaytarmalar.m`, `Satislar_hazirliq.m`, `Satislar.m`.

### 0.3. Xam datanı ayrıca götür (GitHub-da YOXDUR)
Xam data (CSV, JSON, Excel faylları) böyükdür, ona görə GitHub-a yüklənməyib. Onu layihə sahibindən ayrıca almalısan: `3_TexnoModa_Onlayn_Magaza.zip` faylı (USB, e-poçt, Google Drive və s.).

☐ `C:\` diskində `data` adlı qovluq yarat: **File Explorer → This PC → Local Disk (C:)** → boş yerə sağ klik → **New → Folder** → ad: `data`.
☐ `3_TexnoModa_Onlayn_Magaza.zip` faylına sağ klik → **Extract All…**.
☐ Açılan pəncərədə yolu **dəyiş**: `C:\data` yaz → **Extract**.
☐ Yoxla. Bu qovluğu aç: `C:\data\3_TexnoModa_Onlayn_Magaza\`. İçində bunlar olmalıdır:
```
C:\data\3_TexnoModa_Onlayn_Magaza\
├── Satislar_2024_2025.csv
├── Qaytarmalar.json
├── Mehsullar.xlsx
├── Filiallar.xlsx
├── Kampaniyalar.xlsx
└── OXU_MENI.txt
```

> **Tələ: iç-içə qovluq.** Zip-in içində artıq `3_TexnoModa_Onlayn_Magaza` qovluğu var. Yolu dəyişmədən "Extract" etsən, Windows çox vaxt `...\3_TexnoModa_Onlayn_Magaza\3_TexnoModa_Onlayn_Magaza\` yaradır (eyni ad iki dəfə). Bu halda düzgün yol **içdəki** qovluqdur, yəni `Satislar_2024_2025.csv`-nin birbaşa göründüyü qovluq.

☐ **Xam fayllarda heç nəyi dəyişmə.** CSV-ni və Excel-ləri Excel-də açıb saxlama (Excel CSV-ni saxlayanda tarixləri və kodlaşmanı poza bilər). Power BI onları yalnız oxuyur.

☐ Yolu yadda saxla. Ən asan yol: `Satislar_2024_2025.csv`-nin göründüyü qovluqda yuxarıdakı **ünvan çubuğuna** bir klik → yol mavi seçilir → **Ctrl+C**. Notepad-ə yapışdır və **sonuna `\` əlavə et**:
```
C:\data\3_TexnoModa_Onlayn_Magaza\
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
☐ Dərhal saxla ki, iş itməsin: **File → Save as** → `Soyad_Ad_TexnoModa.pbix` (bax: bölmə 13). İş boyu tez-tez **Ctrl+S** bas.

Növbəti 3 ayar eyni pəncərədədir: **File → Options and settings → Options**. Sol tərəfdə **CURRENT FILE** (cari fayl) bölməsinə bax.

☐ **Auto date/time-ı söndür.** Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz `Tarix` cədvəlimiz olacaq, gizli təqvimlər artıqdır.
**CURRENT FILE → Data Load** → **Time intelligence** altında **Auto date/time** işarəsini götür.

☐ **Əlaqələrin avtomatik yaradılmasını söndür.** Eyni səhifədə (**CURRENT FILE → Data Load**) **Relationships** altında **"Autodetect new relationships after data is loaded"** işarəsini götür.
Niyə: `Satislar` və `Qaytarmalar` cədvəllərində eyni adlı `Sətir açarı` sütunu var. Power BI onları özü bağlaya bilər, amma bu əlaqə bizə **lazım deyil** və filtrləri qarışdırır (bölmə 6). Əlaqələri özümüz quracağıq.

☐ **Privacy (məxfilik) yoxlamasını söndür.** **CURRENT FILE → Privacy** → **"Ignore the Privacy Levels and potentially improve performance"** seç.
Niyə: `Satislar` sorğusu 3 fərqli faylın məlumatını birləşdirir (CSV, `Mehsullar.xlsx`, `Kampaniyalar.xlsx`). Power BI belə birləşmələrdə "Formula.Firewall" (təhlükəsizlik divarı) xətası və ya "Information is required about data privacy" sualı verə bilər. Bütün fayllar sənin kompüterindədir, internetə heç nə getmir, ona görə bu yoxlama burada lazımsızdır.

☐ **OK** bas.

---

## 2. `DataQovluq` parametri

**Parametr** = bir dəfə yazılıb bütün sorğularda istifadə olunan dəyər. Burada: xam data qovluğunun yolu. Başqa kompüterə keçəndə yalnız bunu dəyişirsən.

☐ **Home → Transform data** (lentdə, ikonun yuxarı hissəsinə bas). **Power Query Editor** adlı yeni pəncərə açılır. Bölmə 2, 3 və 4 bu pəncərədə keçir.
☐ Power Query Editor-də **Home → Manage Parameters → New Parameter**.
☐ Pəncərəni belə doldur:

| Sahə | Dəyər |
|---|---|
| Name | `DataQovluq` (hərfi-hərfinə, böyük D və Q) |
| Description | boş qala bilər |
| Required | ☑ |
| Type | `Text` |
| Suggested Values | `Any value` |
| Current Value | bölmə 0.3-dəki yol, **sonunda `\`**. Məs. `C:\data\3_TexnoModa_Onlayn_Magaza\` |

☐ **OK**. Solda **Queries** siyahısında `DataQovluq` görünür, yanında dəyəri yazılıb.

> **Niyə sonda `\`?** Sorğular yolu belə qurur: `DataQovluq & "Mehsullar.xlsx"`. `\` olmasa, yol `...Onlayn_Magaza` + `Mehsullar.xlsx` = `...Onlayn_MagazaMehsullar.xlsx` olar və fayl tapılmaz.

**Yolu sonra dəyişmək lazım olsa:** Power Query Editor → **Home → Manage Parameters** → `DataQovluq` seç → **Current Value** dəyiş → OK → **Home → Refresh Preview**.

(Alternativ yol: `DataQovluq.m` faylını bölmə 3-dəki kimi Blank Query-yə yapışdırmaq və içindəki `C:\Users\Ad\...` yolunu öz yolunla əvəz etmək. Amma **Manage Parameters** daha asandır. İkisini birlikdə etmə: iki `DataQovluq` olmamalıdır.)

---

## 3. Sorğuları yaratmaq (sıra ilə)

**Sıra vacibdir.** Sorğular bir-birinə adla istinad edir. Məsələn, `Satislar_hazirliq` `Filial_xeritesi`-ni çağırır. `Filial_xeritesi` hələ yaradılmayıbsa, xəta çıxır: `The name 'Filial_xeritesi' wasn't recognized`.

**Xəritə cədvəli (mapping)** = iki sütunlu kiçik siyahı: `Yazılış` (datada necə yazılıb) → düzgün dəyər. Məs. `28MALL` → `F02`. Xəritələr heç bir fayl açmır, siyahı kodun içində yazılıb.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (**Formula.Firewall**): bir sorğu həm faylı özü açıb, həm də fayl açan başqa sorğuya (`Mehsullar`, `Kampaniyalar`) istinad edirsə, xəta verir. Ona görə `Satislar_hazirliq` yalnız CSV-ni açır və təmizləyir (Addım 1–22). `Satislar` isə heç bir fayl açmır, yalnız hazır sorğuları birləşdirir (Addım 23–29).

### 3.1. Bir sorğunu yaratmağın 5 addımı (hər `.m` faylı üçün eyni)
1. Power Query Editor-də **Home → New Source → Blank Query**. Solda `Query1` adlı yeni sorğu yaranır.
2. **Home → Advanced Editor**. Açılan pəncərədə olan mətnin hamısını sil (**Ctrl+A → Delete**).
3. `.m` faylının bütün mətnini yapışdır (**Ctrl+V**) → **Done**. Pəncərənin altında "No syntax errors have been detected" yazısı olmalıdır.
4. Sağda **Query Settings → PROPERTIES → Name** sahəsində `Query1`-i sil, sorğunun adını yaz (aşağıdakı cədvəldən, hərfi-hərfinə). **Enter**.
5. **Enable load:** solda sorğunun adına **sağ klik**. Menyuda **Enable load** sözünün yanında işarə var.
   - Cədvəldə "SÖNDÜR" yazılıbsa → **Enable load**-a bas (işarə götürülür). Sorğunun adı *kursiv* (əyri) yazılır. Bu o deməkdir ki, sorğu modelə yüklənmir, yalnız başqa sorğulara kömək edir. Power BI "data silinəcək" kimi xəbərdarlıq versə → **Continue**.
   - "AÇIQ" yazılıbsa → heç nəyə toxunma (işarə qalır).

> `.m` faylının yuxarısındakı `//` ilə başlayan sətirlər **şərhdir** (izah). Onları da yapışdırmaq olar, Power BI onları oxumur.

### 3.2. Sorğular cədvəli — bu sıra ilə yarat

| Sıra | Fayl | Sorğu adı (Name) | Enable load | Nə edir | Yapışdırandan sonra gözlənilən |
|---|---|---|---|---|---|
| 0 | — (bölmə 2) | `DataQovluq` | — (parametrdir) | Xam data qovluğunun yolu | Yol mətni |
| 1 | `Filial_xeritesi.m` | `Filial_xeritesi` | **SÖNDÜR** | 21 filial yazılışı → 6 kod (F00–F05) | 2 sütun (`Yazılış`, `Filial kodu`), 21 sətir |
| 2 | `Odenis_xeritesi.m` | `Odenis_xeritesi` | **SÖNDÜR** | 14 ödəniş yazılışı → 4 qrup | 2 sütun (`Yazılış`, `Düzgün`), 14 sətir |
| 3 | `Brend_xeritesi.m` | `Brend_xeritesi` | **SÖNDÜR** | 24 brend yazılışı → 16 brend | 2 sütun (`Yazılış`, `Düzgün`), 24 sətir |
| 4 | `Mehsullar.m` | `Mehsullar` | **AÇIQ** | Məhsul kataloqu: 2 vərəqi birləşdirir | 10 sütun, 146 sətir |
| 5 | `Filiallar.m` | `Filiallar` | **AÇIQ** | Filiallar kataloqu + `Kanal` sütunu | 7 sütun, 6 sətir |
| 6 | `Kampaniyalar.m` | `Kampaniyalar` | **AÇIQ** | Kampaniyalar kataloqu + `Kampaniya açarı` | 6 sütun, 11 sətir |
| 7 | `Qaytarmalar.m` | `Qaytarmalar` | **AÇIQ** | İkinci fakt: JSON-u açır | 9 sütun |
| 8 | `Satislar_hazirliq.m` | `Satislar_hazirliq` | **SÖNDÜR** | Satışın 1-ci hissəsi: CSV-ni açır, Addım 1–22 | 16 sütun (təkrarlar hələ var) |
| 9 | `Satislar.m` | `Satislar` | **AÇIQ** | Fakt cədvəli: məhsul və kampaniya ilə birləşir, `Xalis satış`, təkrarları silir (Addım 23–29) | 19 sütun (önizləmə 10–60 saniyə çəkə bilər) |

☐ Bitəndə solda **Queries [10]** yazılmalıdır: 1 parametr, 4 kursiv köməkçi (`Filial_xeritesi`, `Odenis_xeritesi`, `Brend_xeritesi`, `Satislar_hazirliq`), 5 adi cədvəl (`Mehsullar`, `Filiallar`, `Kampaniyalar`, `Qaytarmalar`, `Satislar`).

> **Diqqət: ad dəqiq olmalıdır.** `Filial_xeritesi` yerinə `Filial xeritesi` (alt xətt yox) və ya `Filial_xeritesi ` (sonda boşluq) yazsan, `Satislar_hazirliq` xəta verəcək. `Satislar_hazirliq`-i `Satislar hazirliq` yazsan, `Satislar` xəta verəcək.

> **Sarı zolaq "Information is required about data privacy"** çıxsa: bölmə 1-dəki Privacy ayarı edilməyib. **Continue** → bütün mənbələr üçün **Organizational** seç → **Save**. Və ya Power Query-ni bağla, bölmə 1-dəki ayarı et, qayıt.

---

## 4. Power Query-də yoxlama (Close & Apply-dan əvvəl)

### 4.1. Bütün sütunlara baxmağı aç
☐ Lentdə **View** → ☑ **Column quality**, ☑ **Column distribution**, ☑ **Column profile**.
☐ Pəncərənin ən aşağı solunda **"Column profiling based on top 1000 rows"** yazısına bas → **"Column profiling based on entire data set"** seç. (Yoxsa yalnız ilk 1000 sətrə baxır.)

### 4.2. Xəta yoxlaması
☐ Hər əsas sorğunu (`Mehsullar`, `Filiallar`, `Kampaniyalar`, `Qaytarmalar`, `Satislar`) solda seç. Hər sütunun başlığının altında yaşıl/qırmızı zolaq var. **Error** hər sütunda **0%** olmalıdır.
☐ Sağda **APPLIED STEPS** (tətbiq olunan addımlar) siyahısında Azərbaycanca addım adlarını görəcəksən: `Mənbə`, `Başlıqları təyin et`, `Tarixi tarixə çevir`, `Endirimi paya çevir`, ... `Təkrarları sil`. Hər addıma bas → həmin addımdan sonrakı cədvəli görürsən. Xəta varsa, hansı addımda ilk dəfə çıxdığını tap (bölmə 12).
☐ `Satislar` üçün `Satislar_hazirliq`-ə də bax: orada Error 0% olmalıdır. Xəta orada başlayırsa, `Satislar` da xətalı olacaq.

### 4.3. Tiplər (sütun başlığındakı kiçik ikon)
İkonlar: `ABC` = mətn, `1.2` = onluq rəqəm, `123` = tam ədəd, təqvim = tarix, `ABC123` = "any" (tipsiz).
Tiplər `.m` kodunda artıq təyin olunub. **Heç nəyi dəyişmə**, yalnız yoxla. Power BI özü "Changed Type" adlı yeni addım əlavə edibsə, onu sil (addımın solundakı **X**).

| Cədvəl | Sütun | Tip (ikon) |
|---|---|---|
| Satislar | `Filial kodu`, `Məhsul kodu`, `Müştəri adı`, `Cins`, `Ödəniş`, `Miqdar mənfi idi`, `Onlayn alt-kanal`, `Yaş qrupu`, `Kampaniya açarı`, `Sətir açarı` | `ABC` (mətn) |
| Satislar | `Sifariş No`, `Çatdırılma` | `ABC` və ya `ABC123` — ikisi də normaldır, modelə mətn kimi yüklənir |
| Satislar | `Tarix` | tarix (saatsız) |
| Satislar | `Sətir`, `Miqdar`, `Yaş` | `123` (tam ədəd) |
| Satislar | `Vahid qiymət`, `Endirim`, `Xalis satış` | `1.2` (onluq) |
| Qaytarmalar | `Qaytarma ID`, `Sifariş No`, `Məhsul kodu`, `Səbəb`, `Sətir açarı` | `ABC` |
| Qaytarmalar | `Tarix` | tarix |
| Qaytarmalar | `Sətir`, `Say` | `123` |
| Qaytarmalar | `Geri ödəniş` | `1.2` |
| Mehsullar | `Kod`, `Məhsul adı`, `Kateqoriya yolu`, `Brend`, `Kateqoriya`, `Alt-kateqoriya`, `Növ`, `Məhsul (kod)` | `ABC` |
| Mehsullar | `Maya dəyəri`, `Siyahı qiyməti` | `1.2` |
| Filiallar | `Filial kodu`, `Filial adı`, `Şəhər`, `Kanal` | `ABC` |
| Filiallar | `Açılış tarixi` | tarix |
| Filiallar | `Sahə (m²)` | `1.2` |
| Filiallar | `İşçi sayı` | `123` |
| Kampaniyalar | `Kampaniya`, `Əhatə`, `Kampaniya açarı` | `ABC` |
| Kampaniyalar | `Başlama`, `Bitmə` | tarix |
| Kampaniyalar | `Endirim` | `1.2` (0,15 kimi pay, 15 yox) |

> **Kodlar mətn olmalıdır** (`TM-0054`, `F02`, `Black Friday 2025`). Rəqəmə çevrilsə, əlaqə qırılar.
> **`Endirim` pay olmalıdır** (0,10 = 10%). `10` görürsənsə, `Endirimi paya çevir` addımı işləməyib və xalis satış mənfi çıxacaq.

### 4.4. Power Query-də görünən yoxlama rəqəmləri
Sütuna bas → aşağıda **Column profile** statistikası çıxır (Count, Distinct, Min, Max). Rəqəmlər `02_temizleme.md`-dəndir.

| Sorğu → sütun və ya addım | Nə yoxlanır | Gözlənilən |
|---|---|---|
| `Mehsullar` → addım `Vərəqləri birləşdir` | İki vərəq birləşib | 146 sətir (64 + 82) |
| `Mehsullar[Kateqoriya]` / `[Alt-kateqoriya]` / `[Növ]` / `[Brend]` | distinct (fərqli dəyər) | 3 / 10 / 14 / 16 |
| `Mehsullar[Maya dəyəri]` | Error və boş | 0% / 0% (`AZN` sözü silinib) |
| `Filiallar[Kanal]` | dəyərlər | `Fiziki` 5, `Onlayn` 1 |
| `Filiallar[Şəhər]` (F00 sətri) | `—` əvəzinə | `Onlayn` |
| `Kampaniyalar[Kampaniya açarı]` | distinct | 11 (məs. `Black Friday 2025`) |
| `Qaytarmalar` | sətir (Count) | 6 528 |
| `Qaytarmalar[Səbəb]` | distinct | 9 |
| `Qaytarmalar[Tarix]` | Min / Max | 2024-01-02 / 2026-01-13 |
| `Satislar_hazirliq` | sətir (Count) | 140 404 (təkrarlar hələ var) |
| `Satislar_hazirliq[Tarix]` | Error | 0% (`45292` kimi Excel nömrələri 2024-01-01 olub) |
| `Satislar_hazirliq[Endirim]` | distinct | 7 (0; 0,05; 0,10; 0,15; 0,20; 0,25; 0,30) |
| `Satislar` → son addım | sətir (Count) | **139 014** |
| `Satislar[Filial kodu]` / `[Məhsul kodu]` | distinct | 6 / 146 |
| `Satislar[Ödəniş]` | distinct | 4 (Kart, Nağd, Taksit 6 ay, Taksit 12 ay) |
| `Satislar[Çatdırılma]` | distinct | 3 (Mağazada, Kuryer, Mağazadan götür) |
| `Satislar[Cins]` / `[Yaş qrupu]` | distinct | 3 / 6 |
| `Satislar[Miqdar]` | Min / Max | 1 / 3 (mənfi yoxdur) |
| `Satislar[Yaş]` | Min / Max | 17 / 68 |

Sətir sayını Power Query-də görmək çətindir (aşağıda "999+ rows" yazır). Column profile-da **Count** sətri sətir sayını göstərir. Dəqiq saylar bölmə 5-də, yükləmədən sonra yoxlanır.

---

## 5. Close & Apply və sətir sayları

☐ Power Query Editor-də **Home → Close & Apply**. Pəncərə bağlanır, cədvəllər modelə yüklənir. `Satislar` 140 404 sətri oxuyur və hər sətir üçün kampaniya axtarır, ona görə **1–5 dəqiqə** çəkə bilər.
☐ Yükləmə zamanı xəta pəncərəsi çıxsa → bölmə 12.
☐ Solda **Table view** (cədvəl ikonu, ikinci ikon). Sağda **Data** panelində cədvələ bas. Ekranın aşağı solunda sətir sayı yazılır:

| Cədvəl | Gözlənilən sətir |
|---|---|
| Satislar | **139 014** |
| Qaytarmalar | **6 528** |
| Mehsullar | **146** |
| Filiallar | **6** |
| Kampaniyalar | **11** |

☐ Sağdakı **Data** panelində yalnız bu 5 cədvəl olmalıdır. `Satislar_hazirliq` və ya xəritələr orada görünürsə, onların Enable load-u söndürülməyib: **Transform data** → sorğuya sağ klik → Enable load işarəsini götür → Close & Apply.

☐ **Sürətli yoxlama.** **Report view**-a (birinci ikon) keç. **Visualizations** panelində **Card** ikonuna bas. `Satislar` cədvəlindən `Xalis satış` sütununu kartın **Fields** sahəsinə sürüklə (Power BI onu özü toplayır, **Sum**). Kartda **40 788 701,53** görməlisən. İkinci kart: `Qaytarmalar[Geri ödəniş]` → **1 476 835,53**. Kart `40.79M` göstərirsə: kartı seç → **Format visual → Visual → Callout value → Display units = None**. Bu kartları sonra sil.

---

## 6. Əlaqələr — birinci 4 əlaqə

**Əlaqə (relationship)** = iki cədvəli ortaq sütunla bağlayan xətt. **1:\*** (bir-çox) = kataloqda hər kod bir dəfə, faktda çox dəfə. **Single** = filtr yalnız kataloqdan fakta axır (kateqoriya seçəndə satışlar süzülür, əksinə yox).

Modeldə cəmi **6 əlaqə** olacaq. Bu bölmədə 4-ü qurulur. Qalan 2-si (`Tarix` ilə) bölmə 7.4-də, `Tarix` cədvəli yarananda qurulur.

☐ Solda **Model view** (üçüncü ikon, üç qutu).
☐ **Home → Manage relationships**. Power BI özü bəzi əlaqələr yaradıbsa, burada görünəcək. **Aşağıdakı siyahıda olmayan hər əlaqəni seç → Delete.** Xüsusilə bunlar olmamalıdır:
   - `Satislar (Sətir açarı)` ↔ `Qaytarmalar (Sətir açarı)` — **mütləq sil.** Power BI bunu 1:1 və iki istiqamətli (Both) yaradır. Səbəb: iki fakt cədvəlini birbaşa bağlamırıq. Belə əlaqə filtrləri gözlənilməz yollarla axıdır və qaytarmaları satış filtrinə tabe edir. Qaytarmalar satışla `Tarix` və `Mehsullar` vasitəsilə əlaqələnir (`03_model_ve_dax.md`, M1).
   - `Satislar` ↔ `Qaytarmalar` arasında hər hansı başqa sütunla (`Sifariş No`, `Sətir`, `Məhsul kodu`, `Tarix`) əlaqə.
☐ Hər çatışmayan əlaqə üçün **New** bas və belə doldur:

| # | Yuxarı cədvəl (From) | Sütun | Aşağı cədvəl (To) | Sütun | Cardinality | Cross filter direction | Make active |
|---|---|---|---|---|---|---|---|
| 1 | `Satislar` | `Məhsul kodu` | `Mehsullar` | `Kod` | Many to one (\*:1) | Single | ☑ |
| 2 | `Satislar` | `Filial kodu` | `Filiallar` | `Filial kodu` | Many to one (\*:1) | Single | ☑ |
| 3 | `Satislar` | `Kampaniya açarı` | `Kampaniyalar` | `Kampaniya açarı` | Many to one (\*:1) | Single | ☑ |
| 4 | `Qaytarmalar` | `Məhsul kodu` | `Mehsullar` | `Kod` | Many to one (\*:1) | Single | ☑ |

Qeydlər:
- Pəncərədə cədvəli açılan siyahıdan seçirsən, sütunu isə aşağıdakı önizləmədə **sütun başlığına klikləyərək** seçirsən (sütun boz rəngə boyanır).
- Power BI bəzi versiyalarda cədvəlləri tərsinə göstərir (yuxarıda `Mehsullar`, aşağıda `Satislar`). Onda Cardinality **One to many (1:\*)** olmalıdır. Məna eynidir: "bir" tərəf həmişə kataloqdur.
- **1 və 4-cü əlaqəni Power BI heç vaxt özü yaratmır**, çünki sütun adları fərqlidir (`Məhsul kodu` ≠ `Kod`). Onları mütləq əllə qur.
- 3-cü əlaqədə `Satislar[Kampaniya açarı]`-nın çoxu boşdur (111 782 sətir = kampaniyasız satış). Bu normaldır, xəta deyil.
- Model view-da sütunu bir cədvəldən digərinin sütununun üstünə **sürükləmək** də əlaqə yaradır. Sonra xəttə iki klik edib ayarları yoxla.

☐ **Manage relationships**-də indi düz **4** sətir olmalıdır, hamısı **Active** (☑), hamısında istiqamət **Single**.

---

## 7. Tarix cədvəli

**Tarix cədvəli** = hər gün üçün bir sətir olan təqvim. Lazımdır, çünki "keçən il" (`SAMEPERIODLASTYEAR`) kimi funksiyalar yalnız boşluqsuz təqvimlə düz işləyir. Həm də ay adları, həftənin günü, **kampaniya günü** burada saxlanır.

**Niyə 2026-01-31-ə qədər?** Satış 2025-12-31-də bitir, amma 94 qaytarma (14 755,64 AZN) 2026-01-13-ə qədər gedir. Təqvim 31 dekabrda bitsəydi, bu qaytarmalar heç bir tarixə bağlanmazdı və itərdi.

### 7.1. Cədvəli yarat
☐ **Table view**-da lentdə **Table tools → New table** (və ya **Modeling → New table**). Yuxarıda formula çubuğu açılır.
☐ Orada yazılmış `Table = `-i sil və aşağıdakı kodu yapışdır → **Enter** (və ya çubuğun solundakı ✓):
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
Bu kod nə edir: `CALENDAR` 2024-01-01-dən 2026-01-31-ə qədər hər gün üçün bir sətir (`Date` sütunu) yaradır. `EOMONTH` son qaytarmanın ayının son gününü tapır. `ADDCOLUMNS` ona İl, Rüb, Ay, Həftənin günü sütunlarını əlavə edir. `Kampaniya` sütunu həmin gün gedən kampaniyanın adını yazır (yoxdursa boş). `Gün növü` isə "Kampaniya günü" və ya "Adi gün" yazır. Ətraflı izah: `03_model_ve_dax.md`, bölmə 2.

☐ **Yoxla:** `Tarix` cədvəlində **762** sətir, **11** sütun: `Date`, `İl`, `Rüb`, `Ay nömrəsi`, `Ay`, `İl-Ay`, `Həftənin günü nömrəsi`, `Həftənin günü`, `Həftəsonu`, `Kampaniya`, `Gün növü`.
☐ `Date` sütununa bas → **Column tools → Data type** = **Date** olmalıdır. "Date/time"-dırsa, **Date** seç.
☐ **Kampaniya günü sayı:** Report view-da **Card** qoy → `Tarix[Date]` at → sahənin yanındakı oxa bas → **Count**. **762** görməlisən. Yanına **Slicer** qoy → `Tarix[Gün növü]` → "Kampaniya günü" seç. Kart **136** göstərməlidir. Sonra hər ikisini sil.

> **"A circular dependency was detected" (dairəvi asılılıq) xətası çıxsa** — Power BI deyir ki, cədvəl özü-özünə istinad edir. Bunu Linux-da yoxlamaq mümkün olmayıb. Sıra ilə sına:
> 1. Kodun ilk iki `VAR` sətrini sabit tarixlərlə əvəz et (dəyərlər eynidir, yalnız avtomatik tapılmır):
>    ```dax
>    VAR IlkTarix = DATE ( 2024, 1, 1 )
>    VAR SonTarix = DATE ( 2026, 1, 31 )
>    ```
> 2. Yenə xəta varsa: kodun içindən `"Kampaniya", ...` və `"Gün növü", ...` bloklarını sil (`"Həftəsonu"` sətrinin sonundakı vergülü də sil). Cədvəl yarandıqdan sonra bu iki sütunu ayrıca əlavə et: `Tarix` cədvəli seçili → **Table tools → New column** → yapışdır → Enter, sonra ikincisi:
>    ```dax
>    Kampaniya =
>    VAR Gun = Tarix[Date]
>    RETURN
>        MAXX ( FILTER ( Kampaniyalar, Kampaniyalar[Başlama] <= Gun && Kampaniyalar[Bitmə] >= Gun ), Kampaniyalar[Kampaniya] )
>    ```
>    ```dax
>    Gün növü =
>    VAR Gun = Tarix[Date]
>    RETURN
>        IF ( ISEMPTY ( FILTER ( Kampaniyalar, Kampaniyalar[Başlama] <= Gun && Kampaniyalar[Bitmə] >= Gun ) ), "Adi gün", "Kampaniya günü" )
>    ```
> 3. Yenə alınmasa: xəta mətnini Claude-a göndər. Bu iki sütun olmadan yalnız kampaniya ölçüləri (5.26, 28) və Səhifə 4 işləmir, qalan hər şey işləyir.

### 7.2. Sort by Column (ayları təqvim sırası ilə düzmək)
Bunu etməsən, Power BI ayları əlifba ilə düzür: Aprel, Avqust, Dekabr... Bu səhvdir.
☐ **Table view** → `Tarix` cədvəli → `Ay` sütununun başlığına bas.
☐ **Column tools → Sort by column → Ay nömrəsi**.
☐ `Həftənin günü` sütununa bas → **Sort by column → Həftənin günü nömrəsi**.
(`Rüb` = Q1…Q4 və `İl-Ay` = 2024-01… əlifba ilə də düz sıralanır, onlara lazım deyil.)

### 7.3. Mark as date table
Power BI-a "rəsmi təqvim budur" deməkdir. Bundan sonra `SAMEPERIODLASTYEAR` bu cədvəllə düz işləyir.
☐ **Table view** → `Tarix` cədvəli seçili → **Table tools → Mark as date table**.
☐ Pəncərədə **Date column = `Date`** → "Validated successfully" yazısı çıxır → **OK**.
(Yeni versiyalarda bu bir açar (switch) kimidir: aç, sonra `Date` sütununu seç.)

### 7.4. Son 2 əlaqə: Tarix → Satislar və Tarix → Qaytarmalar
☐ **Model view → Home → Manage relationships → New**:

| # | Yuxarı cədvəl | Sütun | Aşağı cədvəl | Sütun | Cardinality | Cross filter direction |
|---|---|---|---|---|---|---|
| 5 | `Satislar` | `Tarix` | `Tarix` | `Date` | Many to one (\*:1) | Single |
| 6 | `Qaytarmalar` | `Tarix` | `Tarix` | `Date` | Many to one (\*:1) | Single |

☐ **Manage relationships**-də indi **düz 6** sətir olmalıdır, **hamısı Active**, hamısı **Single**:
1. `Satislar (Məhsul kodu)` → `Mehsullar (Kod)`
2. `Satislar (Filial kodu)` → `Filiallar (Filial kodu)`
3. `Satislar (Kampaniya açarı)` → `Kampaniyalar (Kampaniya açarı)`
4. `Qaytarmalar (Məhsul kodu)` → `Mehsullar (Kod)`
5. `Satislar (Tarix)` → `Tarix (Date)`
6. `Qaytarmalar (Tarix)` → `Tarix (Date)`

**Olmamalı olanlar:** `Satislar` ↔ `Qaytarmalar` (hər hansı sütunla), `Tarix` ↔ `Kampaniyalar`, `Filiallar` ↔ `Qaytarmalar`. Varsa, sil.

☐ **Model view-da səliqə:** `Satislar` və `Qaytarmalar`-ı aşağıya yan-yana qoy. `Tarix` və `Mehsullar`-ı onların arasına, yuxarıya çək (hər ikisi iki fakta bağlıdır). `Filiallar` və `Kampaniyalar`-ı `Satislar`-ın yanına qoy. Bu "qoşa ulduz"dur. **Ekran şəklini saxla** (Windows: **Win+Shift+S**) — təqdimat üçün lazımdır.

**Ulduz sxemi** = fakt cədvəli ortada, kataloqlar ətrafında, hər biri fakta bir xətlə bağlı. Bizdə iki fakt var, `Tarix` və `Mehsullar` ikisinə də bağlıdır.

> **Vacib məhdudiyyət.** `Qaytarmalar` yalnız `Tarix` və `Mehsullar` ilə bağlıdır, çünki JSON-da qaytarmanın filialı yazılmayıb. Ona görə qaytarma ölçülərini `Filiallar[...]`, `Kampaniyalar[...]` və ya `Satislar[Ödəniş]` ilə vizuala qoysan, **hər sətirdə eyni ümumi rəqəm** görünər (məs. hər filialda `Geri ödəniş` = 1 476 835,53). Bu xəta deyil, modelin qərarıdır. Dashboard planı buna görə qurulub (bölmə 10).

### 7.5. İyerarxiyalar
**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni. Vizualda ↓ (drill down) düyməsi ilə bir səviyyə aşağı enmək olur.

**Kateqoriya iyerarxiyası (tapşırıq tələb edir):**
☐ Sağda **Data** panelində `Mehsullar` cədvəlini aç → `Kateqoriya` sütununa sağ klik → **Create hierarchy**. `Kateqoriya Hierarchy` yaranır.
☐ `Alt-kateqoriya` sütununa sağ klik → **Add to hierarchy → Kateqoriya Hierarchy**.
☐ `Məhsul (kod)` sütununa sağ klik → **Add to hierarchy → Kateqoriya Hierarchy**.
☐ `Kateqoriya Hierarchy`-yə sağ klik → **Rename** → `Kateqoriya iyerarxiyası`.
☐ Yoxla: iyerarxiyanı aç, sıra belə olmalıdır: `Kateqoriya`, `Alt-kateqoriya`, `Məhsul (kod)`. Sıra səhvdirsə, səviyyəni dartıb yerinə çək.

> **Niyə `Məhsul adı` yox, `Məhsul (kod)`?** 26 məhsulun adı təkrarlanır. Məsələn, `Moda Line Don Air` iki fərqli məhsuldur: TM-0087 və TM-0095. `Məhsul adı` vizualda onları bir sətirdə toplayardı.

**Tarix iyerarxiyası (tövsiyə):**
☐ `Tarix` cədvəlində `İl` → **Create hierarchy**, sonra `Rüb`, `Ay`, `Date` sütunlarını bu sıra ilə **Add to hierarchy** et. Adını `Tarix iyerarxiyası` qoy.

---

## 8. Sütunları gizlətmək və "Don't summarize"

**Niyə:** `Maya dəyəri` kimi sütunu vizuala birbaşa atsan, Power BI onu özü toplayır (146 məhsulun maya dəyərlərinin cəmi — mənasız rəqəm). Onun əvəzinə ölçü işlənməlidir. Gizlətmək bu səhvin qarşısını alır. Gizli sütun modeldə qalır, əlaqələr və ölçülər işləyir.

☐ Sağda **Data** panelində (və ya Model view-da) sütuna sağ klik → **Hide in report view**. Bu sütunları gizlət:

| Cədvəl | Gizlət |
|---|---|
| Satislar | `Tarix`, `Məhsul kodu`, `Filial kodu`, `Kampaniya açarı`, `Sifariş No`, `Sətir`, `Sətir açarı`, `Miqdar`, `Vahid qiymət`, `Endirim`, `Xalis satış` |
| Qaytarmalar | `Tarix`, `Məhsul kodu`, `Sifariş No`, `Sətir`, `Sətir açarı`, `Qaytarma ID`, `Say`, `Geri ödəniş` |
| Mehsullar | `Kod`, `Kateqoriya yolu`, `Məhsul adı`, `Maya dəyəri` |
| Filiallar | `Filial kodu` |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` |

**Görünən qalır:** `Satislar[Ödəniş]`, `[Çatdırılma]`, `[Onlayn alt-kanal]`, `[Cins]`, `[Yaş]`, `[Yaş qrupu]`, `[Müştəri adı]`, `[Miqdar mənfi idi]`; `Qaytarmalar[Səbəb]`; `Mehsullar[Kateqoriya]`, `[Alt-kateqoriya]`, `[Növ]`, `[Brend]`, `[Məhsul (kod)]`, `[Siyahı qiyməti]`, `Kateqoriya iyerarxiyası`; `Filiallar` və `Kampaniyalar`-ın qalan sütunları; `Tarix`-in qalan sütunları.

> Bölmə 5-dəki "sürətli yoxlama" kartları gizli sütunlarla işləyirdi. Onları artıq silmisənsə, problem yoxdur. Bundan sonra yalnız ölçülər işlət.

☐ **Don't summarize:** bu sütunlar rəqəmdir, Power BI onları özü toplamağa çalışır (məs. yaşları cəmləyir). Sütunu seç → **Column tools → Summarization → Don't summarize**:
`Satislar[Yaş]`, `Mehsullar[Siyahı qiyməti]`, `Filiallar[Sahə (m²)]`, `Filiallar[İşçi sayı]`, `Kampaniyalar[Endirim]`, `Tarix[İl]`.
☐ `Kampaniyalar[Endirim]`-ə həm də format ver: **Column tools → Format → Percentage** (0,30 → 30%).

---

## 9. `_Ölçülər` cədvəli və 28 ölçü

**DAX** = Power BI-ın düstur dili (Excel düsturlarına bənzəyir, amma bütöv cədvəllərlə işləyir).

### 9.1. Boş "qovluq" cədvəli
☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.

### 9.2. Ölçü əlavə etmək
☐ Sağda **Data** panelində `_Ölçülər` cədvəlini seç → **Home → New measure**. Formula çubuğu açılır.
☐ Orada yazılmış `Measure = `-i sil, ölçünün kodunu **tam** yapışdır → **Enter**.
☐ Ölçü seçili ikən **Measure tools** lentində formatı ver (cədvəl 9.4).
☐ Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
☐ İlk ölçü yarandıqdan sonra `_Ölçülər` cədvəlindəki boş `Column1` sütununa sağ klik → **Delete from model** → Yes. Cədvəl kalkulyator ikonu alır və siyahının ən yuxarısına qalxır.
☐ (İstəyə görə) **Qovluqlar:** ölçünü seç → **Properties → Display folder** sahəsinə qrupun adını yaz (`1 Satış`, `2 Mənfəət`, `3 Zaman`, `4 Top-N`, `5 Qaytarma`, `6 Kampaniya`). 28 ölçü qovluqlara düzülür, axtarmaq asanlaşır.

**Sıra vacibdir:** sonrakı ölçülər əvvəlkilərə istinad edir (`[Xalis satış]` kimi). 1-dən 28-ə qədər sıra ilə əlavə et.

### 9.3. 28 ölçünün kodu
Hər ölçünün sadə izahı: `03_model_ve_dax.md` (bölmə 5, ölçü 1–26) və `04_dashboard_plani.md` (bölmə 0.1, ölçü 27–28).

**Qrup 1 — Satış (`1 Satış`)**

**1. Xalis satış** (məcburi)
```dax
Xalis satış = SUM ( Satislar[Xalis satış] )
```

**2. Brüt satış**
```dax
Brüt satış = SUMX ( Satislar, Satislar[Miqdar] * Satislar[Vahid qiymət] )
```

**3. Endirim məbləği**
```dax
Endirim məbləği = [Brüt satış] - [Xalis satış]
```

**4. Satılan ədəd**
```dax
Satılan ədəd = SUM ( Satislar[Miqdar] )
```

**5. Satış sətri sayı**
```dax
Satış sətri sayı = COUNTROWS ( Satislar )
```

**6. Sifariş sayı**
```dax
Sifariş sayı = DISTINCTCOUNT ( Satislar[Sifariş No] )
```

**7. Orta səbət dəyəri** (məcburi)
```dax
Orta səbət dəyəri = DIVIDE ( [Xalis satış], [Sifariş sayı] )
```

**8. Onlayn payı** (məcburi)
```dax
Onlayn payı =
VAR OnlaynSatis = CALCULATE ( [Xalis satış], Filiallar[Kanal] = "Onlayn" )
VAR ButunKanallar = CALCULATE ( [Xalis satış], ALL ( Filiallar ) )
RETURN
    DIVIDE ( OnlaynSatis, ButunKanallar )
```

**Qrup 2 — Mənfəət (`2 Mənfəət`)**

**9. Maya dəyəri**
```dax
Maya dəyəri = SUMX ( Satislar, Satislar[Miqdar] * RELATED ( Mehsullar[Maya dəyəri] ) )
```

**10. Mənfəət** (məcburi)
```dax
Mənfəət = [Xalis satış] - [Maya dəyəri]
```

**11. Mənfəət marjası** (məcburi)
```dax
Mənfəət marjası = DIVIDE ( [Mənfəət], [Xalis satış] )
```

**Qrup 3 — Zaman (`3 Zaman`)**

**12. Keçən ilin xalis satışı**
```dax
Keçən ilin xalis satışı = CALCULATE ( [Xalis satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )
```

**13. YoY artım %** (məcburi)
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

**Qrup 4 — Top-N (`4 Top-N`)**

**14. Məhsul reytinqi** (məcburi)
```dax
Məhsul reytinqi =
IF (
    HASONEVALUE ( Mehsullar[Məhsul (kod)] ),
    RANKX ( ALLSELECTED ( Mehsullar[Məhsul (kod)] ), [Xalis satış] )
)
```

**15. Top 10 məhsulun satışı** (məcburi)
```dax
Top 10 məhsulun satışı =
CALCULATE ( [Xalis satış], TOPN ( 10, ALL ( Mehsullar[Məhsul (kod)] ), [Xalis satış] ) )
```

**Qrup 5 — Qaytarma (`5 Qaytarma`)** — bu ölçüləri filial, kanal, kampaniya üzrə **işlətmə** (bölmə 7.4, "Vacib məhdudiyyət").

**16. Qaytarma sayı**
```dax
Qaytarma sayı = COUNTROWS ( Qaytarmalar )
```

**17. Geri ödəniş**
```dax
Geri ödəniş = SUM ( Qaytarmalar[Geri ödəniş] )
```

**18. Qaytarma faizi** (məcburi)
```dax
Qaytarma faizi = DIVIDE ( [Qaytarma sayı], [Satış sətri sayı] )
```

**19. Qaytarma faizi (məbləğlə)**
```dax
Qaytarma faizi (məbləğlə) = DIVIDE ( [Geri ödəniş], [Xalis satış] )
```

**20. Qaytarılan malın maya dəyəri**
```dax
Qaytarılan malın maya dəyəri = SUMX ( Qaytarmalar, Qaytarmalar[Say] * RELATED ( Mehsullar[Maya dəyəri] ) )
```

**21. Qaytarmadan sonra xalis satış**
```dax
Qaytarmadan sonra xalis satış = [Xalis satış] - [Geri ödəniş]
```

**22. Qaytarmadan sonra mənfəət**
```dax
Qaytarmadan sonra mənfəət =
VAR SatisQaytarmadanSonra = [Xalis satış] - [Geri ödəniş]
VAR MayaQaytarmadanSonra = [Maya dəyəri] - [Qaytarılan malın maya dəyəri]
RETURN
    SatisQaytarmadanSonra - MayaQaytarmadanSonra
```

**Qrup 6 — Kampaniya (`6 Kampaniya`)**

**23. Kampaniya satışı**
```dax
Kampaniya satışı = CALCULATE ( [Xalis satış], NOT ISBLANK ( Satislar[Kampaniya açarı] ) )
```

**24. Kampaniya payı %**
```dax
Kampaniya payı % = DIVIDE ( [Kampaniya satışı], [Xalis satış] )
```

**25. Gündəlik orta satış**
```dax
Gündəlik orta satış = DIVIDE ( [Xalis satış], DISTINCTCOUNT ( Satislar[Tarix] ) )
```

**26. Kampaniya effekti %**
```dax
Kampaniya effekti % =
VAR KampaniyaGunu =
    CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Kampaniya günü" )
VAR AdiGun =
    CALCULATE ( [Gündəlik orta satış], Tarix[Gün növü] = "Adi gün", ALL ( Tarix[Kampaniya] ) )
RETURN
    IF ( NOT ISBLANK ( KampaniyaGunu ), DIVIDE ( KampaniyaGunu - AdiGun, AdiGun ) )
```

**27. Gündəlik orta mənfəət** (dashboard üçün yeni)
```dax
Gündəlik orta mənfəət = DIVIDE ( [Mənfəət], DISTINCTCOUNT ( Satislar[Tarix] ) )
```

**28. Kampaniya mənfəət effekti %** (dashboard üçün yeni)
```dax
Kampaniya mənfəət effekti % =
VAR KampaniyaGunu =
    CALCULATE ( [Gündəlik orta mənfəət], Tarix[Gün növü] = "Kampaniya günü" )
VAR AdiGun =
    CALCULATE ( [Gündəlik orta mənfəət], Tarix[Gün növü] = "Adi gün", ALL ( Tarix[Kampaniya] ) )
RETURN
    IF ( NOT ISBLANK ( KampaniyaGunu ), DIVIDE ( KampaniyaGunu - AdiGun, AdiGun ) )
```

> **Ölçü adındakı `%`, mötərizə, Azərbaycan hərfləri** problem deyil. Amma ad kodda necə yazılıbsa, digər ölçülərdə də elə yazılmalıdır (`[Xalis satış]`, `[Gündəlik orta mənfəət]`).

### 9.4. Formatlar və filtrsiz kart yoxlaması

**Format necə verilir:** ölçünü seç → **Measure tools** lentində:
- `#,0` → **Format: Whole number**, vergül (`,`) düyməsini aç.
- `0` → **Format: Whole number**.
- `0.0%` → **Format: Percentage**, ondalıq sayı = 1.
- `#,0.00 "AZN"` və `+0.0%;-0.0%;0.0%` → **Format** açılan siyahısında **Custom** seç (bəzi versiyalarda format sahəsinə birbaşa yazmaq olur) və mətni olduğu kimi yapışdır. İkincisi müsbət rəqəmin önünə `+` qoyur.

**Yoxlama:** boş səhifəyə **Card** vizualı qoy, ölçünü **Fields** sahəsinə sürüklə. Heç bir filtr/slicer seçilməsin. Kart `40.79M` kimi qısaldırsa: **Format visual → Visual → Callout value → Display units = None**.

| # | Ölçü | Format | Gözlənilən rəqəm (filtrsiz Card) |
|---|---|---|---|
| 1 | Xalis satış | `#,0.00 "AZN"` | **40 788 701,53 AZN** |
| 2 | Brüt satış | `#,0.00 "AZN"` | **43 261 327,25 AZN** |
| 3 | Endirim məbləği | `#,0.00 "AZN"` | **2 472 625,72 AZN** |
| 4 | Satılan ədəd | `#,0` | **157 875** |
| 5 | Satış sətri sayı | `#,0` | **139 014** |
| 6 | Sifariş sayı | `#,0` | **91 453** |
| 7 | Orta səbət dəyəri | `#,0.00 "AZN"` | **446,01 AZN** |
| 8 | Onlayn payı | `0.0%` | **35,4%** (dəqiq 35,41%) |
| 9 | Maya dəyəri | `#,0.00 "AZN"` | **29 602 464,01 AZN** |
| 10 | Mənfəət | `#,0.00 "AZN"` | **11 186 237,52 AZN** |
| 11 | Mənfəət marjası | `0.0%` | **27,4%** (dəqiq 27,42%) |
| 12 | Keçən ilin xalis satışı | `#,0.00 "AZN"` | 20 515 958,80 AZN (yalnız yoxlama; kartda işlətmə, bax "Yoxlanmayanlar") |
| 13 | YoY artım % | `0.0%` | **boş** (düzdür: iki il birlikdə "keçən il" mənasızdır) |
| 14 | Məhsul reytinqi | `0` | **boş** (düzdür: kartda tək məhsul yoxdur) |
| 15 | Top 10 məhsulun satışı | `#,0.00 "AZN"` | **16 093 639,79 AZN** |
| 16 | Qaytarma sayı | `#,0` | **6 528** |
| 17 | Geri ödəniş | `#,0.00 "AZN"` | **1 476 835,53 AZN** |
| 18 | Qaytarma faizi | `0.0%` | **4,7%** (dəqiq 4,70%) |
| 19 | Qaytarma faizi (məbləğlə) | `0.0%` | **3,6%** (dəqiq 3,62%) |
| 20 | Qaytarılan malın maya dəyəri | `#,0.00 "AZN"` | **1 008 582,19 AZN** |
| 21 | Qaytarmadan sonra xalis satış | `#,0.00 "AZN"` | **39 311 866,00 AZN** |
| 22 | Qaytarmadan sonra mənfəət | `#,0.00 "AZN"` | **10 717 984,18 AZN** |
| 23 | Kampaniya satışı | `#,0.00 "AZN"` | **6 042 921,57 AZN** |
| 24 | Kampaniya payı % | `0.0%` | **14,8%** (dəqiq 14,82%) |
| 25 | Gündəlik orta satış | `#,0.00 "AZN"` | **55 798,50 AZN** |
| 26 | Kampaniya effekti % | `+0.0%;-0.0%;0.0%` | **+53,1%** (dəqiq 53,06%) |
| 27 | Gündəlik orta mənfəət | `#,0.00 "AZN"` | **15 302,65 AZN** |
| 28 | Kampaniya mənfəət effekti % | `+0.0%;-0.0%;0.0%` | **+5,5%** (dəqiq 5,50%) |

Ondalıq ayırıcı (vergül və ya nöqtə) Windows-un dil ayarından asılıdır. `40,788,701.53` və `40 788 701,53` eyni rəqəmdir. `0.0%` formatı yuvarlaqlaşdırır, 0,1 fərq xəta deyil.

### 9.5. İllər üzrə yoxlama (YoY işləyirmi?)
☐ Boş səhifəyə **Table** vizualı qoy. **Columns** sahəsinə sırayla: `Tarix[İl]`, `[Xalis satış]`, `[Keçən ilin xalis satışı]`, `[YoY artım %]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[Sifariş sayı]`, `[Onlayn payı]`, `[Qaytarma sayı]`, `[Geri ödəniş]`.

| İl | Xalis satış | Keçən ilin | YoY | Mənfəət | Marja | Sifariş | Onlayn payı | Qaytarma sayı | Geri ödəniş |
|---|---|---|---|---|---|---|---|---|---|
| 2024 | 18 867 573,24 | *(boş)* | *(boş)* | 5 179 732,09 | 27,45% | 42 247 | 29,65% | 2 697 | 630 308,98 |
| 2025 | 21 921 128,29 | 18 867 573,24 | **16,18%** | 6 006 505,43 | 27,40% | 49 206 | 40,37% | 3 737 | 831 770,91 |
| 2026 | *(boş)* | 1 648 385,57 | *(boş)* | *(boş)* | *(boş)* | *(boş)* | *(boş)* | 94 | 14 755,64 |

2026 sətri yalnız Yanvarın qaytarmalarıdır. `Keçən ilin` sütununda 2026 üçün rəqəm görünməsi normaldır (2025-Yanvarın satışıdır).

### 9.6. Kanal × İl (onlayn artım)
☐ **Matrix**: **Rows** = `Filiallar[Kanal]`; **Columns** = `Tarix[İl]`; **Values** = `[Xalis satış]`, `[YoY artım %]`.

| Kanal | 2024 | 2025 | YoY 2025 |
|---|---|---|---|
| Fiziki | 13 272 618,16 | 13 072 635,86 | −1,51% |
| Onlayn | 5 594 955,08 | 8 848 492,44 | **+58,15%** |

### 9.7. Kateqoriya iyerarxiyası (drill-down işləyirmi?)
☐ **Matrix**: **Rows** = `Kateqoriya iyerarxiyası`; **Values** = `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarma sayı]`, `[Qaytarma faizi]`.

| Kateqoriya | Xalis satış | Mənfəət | Marja | Qaytarma sayı | Qaytarma faizi |
|---|---|---|---|---|---|
| Elektronika | 30 023 770,55 | 6 177 739,10 | 20,58% | 2 091 | 3,26% |
| Aksesuar | 5 591 012,19 | 2 049 277,61 | 36,65% | 624 | 3,02% |
| Geyim | 5 173 918,79 | 2 959 220,81 | 57,19% | 3 813 | **7,04%** |

☐ `Elektronika`-nın yanındakı **+** işarəsinə bas (görünmürsə: **Format visual → Visual → Row headers → +/- icons = On**). 4 alt-kateqoriya açılmalıdır: Telefonlar 12 515 600,07 · Kompüter 9 531 539,76 · Ev texnikası 4 457 080,82 · Audio 3 519 549,90.

### 9.8. Kampaniya yoxlaması (Tarix[Gün növü] işləyirmi?)
☐ **Table**: `Tarix[Gün növü]`, `[Xalis satış]`, `[Gündəlik orta satış]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`.

| Gün növü | Xalis satış | Gündəlik orta satış | Gündəlik orta mənfəət | Marja |
|---|---|---|---|---|
| Adi gün | 30 216 926,69 | 50 784,75 | 15 147,74 | 29,83% |
| Kampaniya günü | 10 571 774,84 | 77 733,64 | 15 980,38 | 20,56% |

☐ **Matrix**: **Rows** = `Tarix[İl]`, altına `Tarix[Kampaniya]`; **Values** = `[Kampaniya effekti %]`, `[Kampaniya mənfəət effekti %]`, `[Mənfəət marjası]`. **Filters** panelində `Kampaniya` → **(Blank)** işarəsini götür. Gözlənilən (Black Friday): 2024 → **+222,95%** / **−74,8%** / 2,32%; 2025 → **+224,93%** / **−84,1%** / 1,46%. Qalan kampaniyalar: `03_model_ve_dax.md` bölmə 6.8b və `04_dashboard_plani.md` bölmə 0.1.

### 9.9. Top 10 məhsul
☐ **Table**: `Mehsullar[Məhsul (kod)]`, `[Xalis satış]`, `[Məhsul reytinqi]`. **Filters** panelində `Məhsul (kod)` → **Filter type = Top N** → **Show items: Top**, `10` → **By value** sahəsinə `[Xalis satış]` sürüklə → **Apply filter**.
Gözlənilən: 1. Zentra Smartfon S 10 (TM-0003) 2 983 501,39 · 2. Novex Smartfon Classic 3 (TM-0008) 2 702 659,93 · 3. Orbix Smartfon Max 12 (TM-0004) 2 389 091,29 … 10. Zentra Smartfon Classic 10 (TM-0010) 741 012,05. Tam siyahı: `03_model_ve_dax.md`, 6.5.

### 9.10. Aylar üzrə 2025 (istəyə görə)
☐ **Table**: `Tarix[Ay]`, `[Xalis satış]`, `[YoY artım %]`. Səhifəyə **İl** slicer-i qoy → 2025.
Gözlənilən: Yanvar 1 648 385,57 (+17,89%) · İyul 2 206 457,29 (+48,42%) · Noyabr 2 643 366,50 (+20,11%) · **Dekabr 1 932 880,98 (−7,71%)**. Dekabrın mənfi olması düzdür: 2024-ün Black Friday-inin 1 günü Dekabra düşüb (`05_neticeler.md`, Bonus 2). Tam cədvəl: `03_model_ve_dax.md`, 6.3.

☐ Yoxlamadan sonra bu yoxlama səhifəsini silə bilərsən (səhifə sekmesinə sağ klik → **Delete page**), ya da sona qədər saxla.

---

## 10. Dashboard səhifələri

**Dashboard** = bir neçə səhifədə əsas rəqəmləri göstərən interaktiv hesabat. Plan: `04_dashboard_plani.md`. **5 əsas səhifə + 1 drill-through + 1 tooltip** səhifəsi (tapşırıq ən azı 3 istəyir).

> **Ən vacib qayda.** Qaytarma ölçüləri (16–22) heç vaxt `Kanal` və ya `Filial` slicer-i olan səhifədə, `Filiallar[...]` və ya `Kampaniyalar[...]` sahəsi ilə bir vizualda olmamalıdır. Ona görə Kanal slicer-i yalnız Səhifə 3 və 4-də, Filial slicer-i yalnız Səhifə 3-dədir. Bu səhifələrdə qaytarma ölçüsü yoxdur.

### 10.0. Vizual qoymağın ümumi qaydası
1. Səhifədə boş yerə klik (heç nə seçili olmasın).
2. Sağda **Visualizations** panelində vizualın ikonuna bas (siçanı üstünə gətirəndə adı çıxır). Səhifədə boş çərçivə yaranır.
3. Çərçivə seçili ikən sağda **Data** panelindən sahəni (sütun və ya ölçü) Visualizations panelinin aşağısındakı **"quyulara"** (field wells: X-axis, Y-axis, Legend, Values və s.) sürüklə.
4. Başlıq: **Format visual (fırça ikonu) → General → Title → Text**. Məs. "Kateqoriya üzrə mənfəət, 2024–2025 (AZN)".
5. Sıralama: vizualın sağ yuxarı küncündə **⋯ (More options) → Sort axis** → ölçünü seç → **Sort descending** (azalan).

**Vizual adları** (Visualizations panelində):

| Bizim ad | Power BI-da ad | Quyular |
|---|---|---|
| Kart | Card | Fields |
| Üfüqi bar | Clustered bar chart | Y-axis (kateqoriya), X-axis (rəqəm), Legend |
| Yığılmış sütun | Stacked column chart | X-axis, Y-axis, Legend |
| Xətt | Line chart | X-axis, Y-axis, Legend |
| Cədvəl | Table | Columns |
| Matris (pivot cədvəl) | Matrix | Rows, Columns, Values |
| Filtr düyməsi | Slicer | Field |

### 10.1. Tema və səhifə fonu (bir dəfə)
☐ **View → Themes → Customize current theme** → **Name and colors**: **Color 1** = `#2E6F9E`, **Color 2** = `#B0B0B0`, **Color 3** = `#5D6D7E`, **Color 4** = `#7FB3D5`, **Color 5** = `#E67E22` → **Apply**.
☐ Səhifədə boş yerə klik → **Format page** (fırça) → **Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.
☐ Rənglərin mənası: mavi `#2E6F9E` = əsas (və Onlayn), boz `#B0B0B0` = ikinci dərəcəli (və Fiziki), qırmızı `#C0392B` = pis (mənfi, zərər), yaşıl `#27864A` = yaxşı (artım).

### 10.2. Slicer-lər (filtr düymələri)
**Slicer** = istifadəçinin kliklə filtr seçdiyi vizual. Hər əsas səhifənin **sol** sütununda, eyni sıra ilə.

| # | Slicer başlığı | Field | Stil | Səhifələr |
|---|---|---|---|---|
| 1 | İl | `Tarix[İl]` | Tile, **Single select** | 1, 2, 3, 4, 5 |
| 2 | Kateqoriya | `Mehsullar[Kateqoriya]` | Tile, Multi-select | 1, 2, 3, 4, 5 |
| 3 | Kanal | `Filiallar[Kanal]` | Tile | **yalnız 3, 4** |
| 4 | Filial | `Filiallar[Filial adı]` | Dropdown, Multi-select | **yalnız 3** |

- Stil: slicer-i seç → **Format visual → Visual → Slicer settings → Options → Style** = Tile və ya Dropdown.
- Single select (İl): **Format visual → Visual → Slicer settings → Selection → Single select = On**. Heç nə seçilməyəndə 2 il birlikdə görünür.
- **İl slicer-ində 2026-nı gizlət** (o ildə yalnız qaytarma var): slicer seçili → sağda **Filters** paneli → `İl` → **Basic filtering** → yalnız 2024 və 2025-i işarələ.

### 10.3. Səhifə 1 — Ümumi baxış
**Sual:** 2024–2025 necə keçdi, şirkət böyüyürmü və onlayn payı nə qədərdir?
☐ Səhifə sekmesinə (aşağıda "Page 1") iki klik → ad: `Ümumi baxış`.
☐ Yuxarıya başlıq: **Insert → Text box** → "TexnoModa — 2024–2025 ümumi baxış".
☐ Solda slicer 1 (İl) və 2 (Kateqoriya).

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| 6 KPI kartı (yuxarıda, yan-yana) | 6 ayrı **Card** | Hər karta bir ölçü: `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[YoY artım %]`, `[Orta səbət dəyəri]`, `[Onlayn payı]` | Filtrsiz: 40,79 mln · 11,19 mln · 27,4% · *(boş)* · 446,01 · 35,4%. **İl = 2025:** 21,92 mln · 6,01 mln · 27,4% · **+16,2%** · 445,50 · 40,4% |
| Aylıq satış, iki il | **Line chart** | X-axis: `Tarix[Ay]`; Y-axis: `[Xalis satış]`; Legend: `Tarix[İl]` | 2025: Noyabr 2 643 366,50 (zirvə), Dekabr 1 932 880,98 (2024: 2 094 387,69) |
| Onlayn payı, aylar üzrə | **Line chart** | X-axis: `Tarix[İl-Ay]`; Y-axis: `[Onlayn payı]` | 2024-01 = 23,7% · 2024-12 = 33,4% · 2025-12 = 45,0% |
| İl üzrə xülasə | **Matrix** | Rows: `Tarix[İl]`; Values: `[Xalis satış]`, `[Mənfəət]`, `[YoY artım %]`, `[Sifariş sayı]`, `[Onlayn payı]` | Bölmə 9.5-dəki cədvəl (2024 və 2025 sətirləri) |

Qeydlər:
- Pul kartlarında **Format visual → Visual → Callout value → Display units = Millions** (40,79 mln). Qalan kartlarda **Auto**.
- `[YoY artım %]` kartı filtrsiz **boşdur** — bu düzdür. Kartın altına kiçik mətn qutusu: "YoY üçün İl seçin".
- Matrix və hər iki Line chart-da 2026-nı çıxar: vizualı seç → **Filters → İl** → 2026 işarəsini götür.
- Ay oxu Yanvar → Dekabr düzülməlidir. Düzülmürsə: bölmə 7.2.
- Line chart rəngləri: **Format visual → Visual → Lines → Colors**: 2025 = `#2E6F9E`, 2024 = `#B0B0B0`.

### 10.4. Səhifə 2 — Kateqoriya və məhsullar (drill-down)
**Sual:** Hansı kateqoriya daha gəlirlidir? (Kateqoriya → Alt-kateqoriya → Məhsul)
☐ Səhifə sekmesinə sağ klik → **Duplicate page** (başlıq, slicer, fon hazır qalır). Ad: `Kateqoriya və məhsullar`. Köhnə qrafikləri sil (seç → Delete), slicer-ləri saxla. Başlığı dəyiş.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 4 KPI | 4 **Card** | `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarmadan sonra mənfəət]`, `[Top 10 məhsulun satışı]` | 11,19 mln · 27,4% · 10,72 mln · 16,09 mln AZN |
| Kateqoriya üzrə mənfəət (**drill-down**) | **Clustered bar chart**, azalan | Y-axis: `Kateqoriya iyerarxiyası`; X-axis: `[Mənfəət]` | Elektronika 6 177 739,10 · Geyim 2 959 220,81 · Aksesuar 2 049 277,61. ↓ Elektronika: Telefonlar 1 978 217,03 · Kompüter 1 478 910,89 · Audio 1 418 106,92 · Ev texnikası 1 302 504,26 |
| Alt-kateqoriya marjası | **Clustered bar chart**, azalan | Y-axis: `Mehsullar[Alt-kateqoriya]`; X-axis: `[Mənfəət marjası]` | Qadın 58,8% · Kişi 56,8% · Çanta 55,5% · Uşaq 50,6% · Saat 42,8% · Audio 40,3% · Ev texnikası 29,2% · Ağıllı saat 28,0% · Telefonlar 15,8% · Kompüter 15,5% |
| Kateqoriya cədvəli | **Matrix** | Rows: `Kateqoriya iyerarxiyası`; Values: `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarma faizi]`, `[Qaytarmadan sonra mənfəət]` | Geyim: 5 173 918,79 · 2 959 220,81 · 57,2% · 7,0% · 2 754 964,83 |
| Top 10 məhsul | **Table** | Columns: `Mehsullar[Məhsul (kod)]`, `[Məhsul reytinqi]`, `[Xalis satış]`, `[Mənfəət marjası]`; Top N filtri (aşağıda) | 1. Zentra Smartfon S 10 (TM-0003) 2 983 501,39 … 10. Zentra Smartfon Classic 10 (TM-0010) 741 012,05 |

Qeydlər:
- **Drill-down necə işləyir:** bar vizualını seç → vizualın yuxarısında **⬇ (Turn on drill down)** düyməsini bas → `Elektronika` zolağına klik → 4 alt-kateqoriya açılır → `Telefonlar`-a klik → məhsullar görünür. **⬆** geri qaytarır. **⇊ (Expand all down one level)** bütün kateqoriyaları bir səviyyə açır.
- Matrix-də drill: **Format visual → Visual → Row headers → +/- icons = On**, sonra sətrin yanındakı **+**.
- **Top N filtri:** Table-ı seç → **Filters** → `Məhsul (kod)` → **Filter type = Top N** → **Show items: Top**, `10` → **By value**: `[Xalis satış]` → **Apply filter**.
- **Şərti formatlama** (Matrix): **Format visual → Visual → Cell elements** → Series = `Mənfəət marjası` → **Data bars = On**. Series = `Qaytarma faizi` → **Background color = On** → **fx** → Format style = **Gradient**, Minimum ağ, Maximum `#C0392B`.
- Bu səhifədə Kanal/Filial slicer-i **yoxdur** (Matrix-də qaytarma ölçüləri var).
- Cədvəlin altına mətn qutusu: "Məhsula sağ klik → Drill through → Məhsul detalı".

### 10.5. Səhifə 3 — Filiallar və onlayn kanal
**Sual:** Hansı filial daha gəlirlidir və onlayn satış necə böyüyür?
☐ Səhifə 1-i **Duplicate page** → ad: `Filiallar və onlayn`. Köhnə qrafikləri sil. Solda slicer 3 (Kanal) və 4 (Filial) əlavə et.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| 4 KPI | 4 **Card** | `[Xalis satış]`, `[Mənfəət]`, `[Onlayn payı]`, `[YoY artım %]` | İl = 2025: 21,92 mln · 6,01 mln · 40,4% · +16,2% |
| Filial üzrə mənfəət | **Clustered bar chart**, azalan | Y-axis: `Filiallar[Filial adı]`; X-axis: `[Mənfəət]` | Filtrsiz: Onlayn mağaza 3 951 472,59 · Gənclik Mall 2 589 046,21 · 28 Mall 2 396 198,25 · Gəncə Mall 1 334 493,01 · Lənkəran Mərkəz 464 081,24 · Sumqayıt Park 450 946,21 |
| Filial × İl | **Matrix** | Rows: `Filiallar[Filial adı]`; Columns: `Tarix[İl]`; Values: `[Xalis satış]`, `[YoY artım %]` | 2025 YoY: Onlayn +58,2% · Lənkəran +0,7% · Gəncə −10,3% · 28 Mall −15,4% · Gənclik −17,5% · Sumqayıt *(boş)* |
| Kanal üzrə aylıq satış | **Line chart** | X-axis: `Tarix[İl-Ay]`; Y-axis: `[Xalis satış]`; Legend: `Filiallar[Kanal]` | 2024-01: Fiziki 1 066 423,61, Onlayn 331 778,97 · 2025-12: Fiziki 1 063 951,70, Onlayn 868 929,28 |
| Filial səmərəliliyi | **Table** | Columns: `Filiallar[Filial adı]`, `Filiallar[Sahə (m²)]`, `Filiallar[İşçi sayı]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`, `[Orta səbət dəyəri]` | İl = 2025, `Gündəlik orta mənfəət`: Onlayn 6 614,2 · Gənclik 3 233,5 · 28 Mall 3 009,9 · Gəncə 1 735,5 · Sumqayıt 1 645,8 · Lənkəran 639,8 AZN |
| Onlayn alt-kanal | **Stacked column chart** | X-axis: `Tarix[İl]`; Y-axis: `[Xalis satış]`; Legend: `Satislar[Onlayn alt-kanal]`; vizualın filtri: `Filiallar[Kanal]` = Onlayn | 2025: Website 1 820 549,08 · Mobil tətbiq 1 774 580,38 · (Blank) 5 253 362,97 |

Qeydlər:
- **Matrix şərti formatlama:** **Format visual → Visual → Cell elements** → Series = `YoY artım %` → **Font color = On** → **fx** → Format style = **Rules**: `< 0` → `#C0392B`, `> 0` → `#27864A`.
- Line chart rəngləri: Onlayn = `#2E6F9E`, Fiziki = `#B0B0B0`.
- Vizual filtri (Onlayn alt-kanal üçün): vizualı seç → **Filters** paneli → **Filters on this visual** → `Filiallar[Kanal]`-ı oraya sürüklə → yalnız `Onlayn` işarələ. `(Blank)` = onlayn satışın alt-kanalı yazılmayan hissəsi, bu normaldır.
- Onlayn mağazanın `Sahə (m²)` xanası boşdur — normaldır.
- Səhifənin aşağısına mətn qutusu: "Sumqayıt Park 2025-04-01-də açılıb, ona görə YoY yoxdur. Köhnə 4 fiziki filial Avqust–Dekabr 2025-də −27,75% düşüb."
- **Qaytarma ölçüsü bu səhifəyə qoyulmur.**

### 10.6. Səhifə 4 — Kampaniyalar
**Sual:** Kampaniyalar nə qədər təsirli olub — satış **və** mənfəət baxımından?
☐ Səhifə 3-ü **Duplicate page** → ad: `Kampaniyalar`. Köhnə qrafikləri sil. `Filial` slicer-ini sil (Kanal qalsın).

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 4 KPI | 4 **Card** | `[Kampaniya satışı]`, `[Kampaniya payı %]`, `[Kampaniya effekti %]`, `[Kampaniya mənfəət effekti %]` | 6,04 mln AZN · 14,8% · **+53,1%** · **+5,5%** |
| Satış effekti | **Clustered bar chart** | Y-axis: `Tarix[Kampaniya]`; X-axis: `[Kampaniya effekti %]`; Legend: `Tarix[İl]` | Black Friday 2024 +222,9%, 2025 +224,9% · 11.11 +118,4% / +96,2% · Yeni il +60,1% / +43,2% · Yay endirimi (2025) +42,8% · Novruz +27,8% / +29,4% · Məktəbə qayıdış +19,4% / +14,6% |
| Mənfəət effekti | **Clustered bar chart** | Y-axis: `Tarix[Kampaniya]`; X-axis: `[Kampaniya mənfəət effekti %]`; Legend: `Tarix[İl]` | Black Friday **−74,8% / −84,1%** · Novruz −18,5% / −20,2% · Məktəbə qayıdış +19,5% / +14,5% · Yeni il +26,7% / +15,0% · 11.11 +7,1% / +32,4% · Yay endirimi (2025) +31,5% |
| Kampaniya × İl detalı | **Matrix** | Rows: `Tarix[İl]`, altına `Tarix[Kampaniya]`; Values: `[Gündəlik orta satış]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`, `[Kampaniya effekti %]`, `[Kampaniya mənfəət effekti %]` | 2025 Black Friday: 176 924,55 · 2 583,56 · 1,5% · +224,9% · −84,1% |
| Black Friday-də kateqoriya marjası | **Clustered bar chart** | Y-axis: `Mehsullar[Kateqoriya]`; X-axis: `[Mənfəət marjası]`; vizualın filtri: `Tarix[Kampaniya]` = Black Friday | Geyim 43,4% · Aksesuar 14,3% · Elektronika **−6,7%** (2 il birlikdə) |
| Endirim alan satışlar | **Table** | Columns: `Kampaniyalar[Kampaniya açarı]`, `[Xalis satış]`, `[Endirim məbləği]`, `[Mənfəət marjası]` | Black Friday 2025: 1 238 471,82 · 530 773,64 · 1,46%. Cəm xalis satış 6 042 921,57 |

Qeydlər:
- **Kampaniya oxunda boş sətir:** hər iki bar vizualında və Matrix-də **Filters → `Kampaniya`** → **(Blank)** işarəsini götür (kampaniyasız günlər).
- **Mənfi barlar qırmızı:** mənfəət effekti vizualında **Format visual → Visual → Bars → Colors → fx** → Format style = **Rules**: `< 0` → `#C0392B`, `>= 0` → `#2E6F9E`. Legend olan vizualda **fx** görünmürsə: Legend-dən `Tarix[İl]`-i çıxar və İl slicer-ində 2025 seç.
- **"Adi gün" xətti (istəyə görə):** `[Gündəlik orta mənfəət]` bar-ı qur (Y `Tarix[Kampaniya]`), İl = 2025 → **Analytics** paneli (böyüdücü şüşə ikonu) → **Constant line → Add** → Value = `16268` → Label "adi gün". Python qrafiki `qrafikler/05_kampaniya_gundelik_menfeet.png` belə görünür.
- **Kateqoriya slicer-i** burada vacibdir: `Geyim` seçəndə Məktəbə qayıdış və Yay endirimi öz əhatəsində görünür.
- **Qaytarma ölçüsü bu səhifəyə qoyulmur** (Kanal slicer-i var).

### 10.7. Səhifə 5 — Qaytarmalar (drill-down)
**Sual:** Hansı məhsullar çox qaytarılır və niyə?
☐ Səhifə 2-ni **Duplicate page** (orada Kanal slicer-i yoxdur) → ad: `Qaytarmalar`. Köhnə qrafikləri sil.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 5 KPI | 5 **Card** | `[Qaytarma sayı]`, `[Qaytarma faizi]`, `[Qaytarma faizi (məbləğlə)]`, `[Geri ödəniş]`, `[Qaytarmadan sonra mənfəət]` | 6 528 · 4,7% · 3,6% · 1,48 mln AZN · 10,72 mln AZN |
| Qaytarma faizi (**drill-down**) | **Clustered bar chart**, azalan | Y-axis: `Kateqoriya iyerarxiyası`; X-axis: `[Qaytarma faizi]` | Geyim 7,0% · Elektronika 3,3% · Aksesuar 3,0%. ↓ Geyim: Qadın 7,1% · Kişi 7,1% · Uşaq 6,8% |
| Qaytarma səbəbləri | **Clustered bar chart**, azalan | Y-axis: `Qaytarmalar[Səbəb]`; X-axis: `[Qaytarma sayı]` | Fikrimi dəyişdim 1 471 · Ölçü uyğun gəlmədi 1 007 · Rəng fərqlidir 945 · Keyfiyyət pisdir 904 · İşləmir 572 · Qüsurlu məhsul 550 · Səs problemi 540 · Səhv məhsul gəldi 496 · Batareya şişib 43 |
| Məhsul × Səbəb | **Matrix** | Rows: `Mehsullar[Məhsul (kod)]`; Columns: `Qaytarmalar[Səbəb]`; Values: `[Qaytarma sayı]`; Top N = 10 by `[Qaytarma sayı]` | Novex AirBeat 3 (TM-0011): cəmi 284; İşləmir 77, Səs problemi 65, Qüsurlu 59, Batareya şişib 43 |
| Qaytarma faizi aylar üzrə | **Line chart** | X-axis: `Tarix[İl-Ay]`; Y-axis: `[Qaytarma faizi]` | İl = 2024: 4,21% · İl = 2025: 4,99%; 2025-11 = 3,19%, 2025-12 = 6,75% |

Qeydlər:
- **Kanal və Filial slicer-i bu səhifədə OLMAMALIDIR** (bölmə 10.10-da yoxlanır).
- Matrix rəngi: **Format visual → Visual → Cell elements → Background color = On → fx → Gradient**: Minimum `#FFFFFF`, Maximum `#C0392B`.
- Line chart-da 2026-01 nöqtəsi boş olacaq (o ayda satış yoxdur, yalnız qaytarma). Bu düzdür.
- Səhifənin aşağısına mətn qutusu: "Qaytarma filial/kanal üzrə göstərilmir: CRM eksportunda qaytarmanın filialı yoxdur."
- Onlayn geyimin qaytarması (14,09% vs 3,09%) bu modeldə **göstərilə bilməz**. Onu təqdimatda `qrafikler/11_bonus_qaytarma_kanal.png` şəkli ilə göstər.

### 10.8. Səhifə 6 — Məhsul detalı (drill-through)
**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin məhsul üçün** açılır.

☐ Yeni səhifə (aşağıda **+**) → ad: `Məhsul detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelinin aşağısında **Drill through** sahəsinə `Mehsullar[Məhsul (kod)]` sürüklə.
☐ **Keep all filters = Off**. Səbəb: mənbə səhifədə Kanal seçilibsə, satış süzülər, qaytarma süzülməz — rəqəmlər uyğunsuz olar.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (Novex AirBeat 3, TM-0011) |
|---|---|---|---|
| Məhsul adı | **Card** | Fields: `Mehsullar[Məhsul (kod)]` (açılan oxdan **First** seç) | Novex AirBeat 3 (TM-0011) |
| 5 KPI | 5 **Card** | `[Xalis satış]`, `[Mənfəət marjası]`, `[Qaytarma sayı]`, `[Qaytarma faizi]`, `[Geri ödəniş]` | 672 997,23 AZN · 42,98% · 284 · 6,1% · 41 057,22 AZN |
| Aylıq satış | **Line chart** | X-axis: `Tarix[İl-Ay]`; Y-axis: `[Xalis satış]` | — |
| Qaytarma səbəbləri | **Clustered bar chart** | Y-axis: `Qaytarmalar[Səbəb]`; X-axis: `[Qaytarma sayı]` | İşləmir 77 · Səs problemi 65 · Qüsurlu məhsul 59 · Batareya şişib 43 · Səhv məhsul gəldi 21 · Fikrimi dəyişdim 19 |

☐ Yuxarı solda geri düyməsi (←) avtomatik çıxır. Çıxmasa: **Insert → Buttons → Back**.
☐ Səhifə sekmesinə sağ klik → **Hide page** (naviqatorda görünməsin, drill-through yenə işləyir).
☐ **Yoxla:** Səhifə 5-də Matrix-də `Novex AirBeat 3 (TM-0011)`-ə sağ klik → **Drill through → Məhsul detalı**. Yuxarıdakı rəqəmlər görünməlidir. Səhifə 2-nin Top 10 cədvəlindən də işləməlidir. Geri qayıtmaq üçün ← düyməsinə **Ctrl + klik**.

### 10.9. Səhifə 7 — Kateqoriya tooltip (gizli)
**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik pəncərə.

☐ Yeni səhifə → ad: `Kateqoriya tooltip`.
☐ Boş yerə klik → **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip**.
☐ 4 kiçik **Card**: `[Mənfəət marjası]`, `[Orta səbət dəyəri]`, `[Qaytarma faizi]`, `[Qaytarmadan sonra mənfəət]` (kiçik şrift, başlıqsız).
☐ Səhifə 2-dəki "Kateqoriya üzrə mənfəət" bar-ını seç → **Format visual → General → Tooltips → Type = Report page → Page = Kateqoriya tooltip**.
☐ `Kateqoriya tooltip` sekmesinə sağ klik → **Hide page**.
☐ **Yoxla:** Səhifə 2-də `Geyim` bar-ının üstünə gəl → 57,2% · 115,04 AZN · 7,0% · 2 754 964,83 AZN.
(Bu tooltip-i Səhifə 3 və 4-ə qoşma: orada Kanal slicer-i var, qaytarma rəqəmi yanlış olar.)

### 10.10. Sinxron slicer-lər
**Sinxron slicer** = bir səhifədə seçim edəndə digər səhifələrdə də eyni seçim olur.
☐ Səhifə 1-də `İl` slicer-ini seç → **View → Sync slicers**. Sağda panel açılır, hər səhifə üçün iki sütun: **sinxron** (🔄 ikonu) və **görünən** (👁 ikonu).
☐ `İl` və `Kateqoriya` üçün Səhifə 1, 2, 3, 4, 5-də **hər ikisini** işarələ. `Məhsul detalı` və `Kateqoriya tooltip` üçün **heç birini** işarələmə.
☐ Səhifə 3-də `Kanal` slicer-ini seç → **yalnız `Filiallar və onlayn` və `Kampaniyalar`** işarələnsin. Səhifə 1, 2, 5, 6, 7 boş qalmalıdır.
☐ `Filial` slicer-i yalnız Səhifə 3-dədir, sinxron lazım deyil.
(Duplicate page ilə köçürülmüş slicer-lər artıq hər səhifədədir. Power BI "eyni slicer-i sinxronlaşdıraq?" soruşsa → **Sync**.)
☐ **Yoxla:** Səhifə 3-də Kanal = Onlayn seç → Səhifə 5-ə keç → `Qaytarma sayı` yenə **6 528** olmalıdır. Sonra Kanal seçimini təmizlə (slicer-in sağ yuxarısında silgi ikonu).

### 10.11. Naviqasiya düymələri
☐ Səhifə 1-də **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr yaranır (gizli səhifələr düşmür).
☐ Düymə rəngi: **Format → Style → Fill**: State = Selected → `#2E6F9E`, State = Default → `#B0B0B0`.
☐ Düyməni yuxarı sağa çək. **Ctrl+C** → digər 4 əsas səhifədə **Ctrl+V** (eyni yerə yapışır).
☐ Power BI Desktop-da düyməyə **Ctrl + klik** ilə basılır.

### 10.12. "Nə etməli" qutuları
**Insert → Text box** (rəqəmlər `05_neticeler.md`-dən):
☐ **Səhifə 4-ün aşağısı:** "Black Friday günü adi gündən 84% az mənfəət gətirir (2025). Elektronika Black Friday-də 2 ildə −116 115,54 AZN zərərlə satılıb → elektronikaya 30% əvəzinə 10–15% endirim."
☐ **Səhifə 5-in aşağısı:** "Onlayn geyim 14,09% qaytarılır, mağazada 3,09% → saytda ölçü cədvəli və real foto. Novex AirBeat 3: 284 qaytarma, 43 batareya şişməsi → tədarükçünü yoxla."
☐ **Səhifə 3-ün aşağısı:** "Onlayn +58,15%, köhnə 4 filial Avqust–Dekabrda −27,75% → onlayna sərmayə; Lənkəranın (898,1 AZN/m²) xərclərini yenidən dəyərləndir."

☐ Hər səhifə bitəndə **ekran şəklini** saxla (Win+Shift+S). Təqdimatda lazım olacaq.

---

## 11. Yekun yoxlama cədvəli

Hamısı filtrsizdir (heç bir slicer seçilməyib), əgər başqa yazılmayıbsa. "Power BI-da alınan" sütununu özün doldur.

| # | Nə | Gözlənilən rəqəm (Python) | Power BI-da alınan | Fərq olsa nəyi yoxlamalı |
|---|---|---|---|---|
| 1 | `Satislar` sətir sayı | 139 014 | | 140 404 → `Satislar` sorğusunun son addımı `Təkrarları sil` yoxdur. Çox az → `DataQovluq` səhv fayla baxır |
| 2 | `Qaytarmalar` sətir | 6 528 | | `Qaytarmalar siyahısı` / `Cədvələ çevir` addımları |
| 3 | `Mehsullar` sətir | 146 | | 64 və ya 82 → `Vərəqləri birləşdir` (iki vərəqdən biri düşüb) |
| 4 | `Filiallar` / `Kampaniyalar` sətir | 6 / 11 | | Vərəq adı (`Filiallar`, `Kampaniyalar`) |
| 5 | `Tarix` sətir / kampaniya günü | 762 / 136 | | 731 → `SonTarix` `Qaytarmalar`-dan yox, `Satislar`-dan götürülüb. 136 deyil → `Kampaniyalar[Başlama]`/`[Bitmə]` tipi tarix deyil |
| 6 | Əlaqələr | 6, hamısı Active, \*:1, Single | | Bölmə 6 və 7.4. `Sətir açarı` əlaqəsi qalıbsa, sil |
| 7 | `[Xalis satış]` | 40 788 701,53 AZN | | Mənfi və ya çox kiçik → `Endirim` pay deyil (`Endirimi paya çevir`). Böyük → təkrarlar silinməyib (№1) |
| 8 | `[Brüt satış]` | 43 261 327,25 AZN | | `Sıfır qiyməti əvəz et` (Addım 24) işləməyib |
| 9 | `[Sifariş sayı]` | 91 453 | | `COUNTROWS` yox, `DISTINCTCOUNT ( Satislar[Sifariş No] )` olmalıdır |
| 10 | `[Orta səbət dəyəri]` | 446,01 AZN | | Çox kiçikdirsə, məxrəcdə sətir sayı (№9) işlənib |
| 11 | `[Maya dəyəri]` | 29 602 464,01 AZN | | Az çıxır → `Maya dəyərini rəqəmə çevir` (42 "AZN" mətni). Boş → `Mehsullar → Satislar` əlaqəsi yoxdur |
| 12 | `[Mənfəət]` / `[Mənfəət marjası]` | 11 186 237,52 AZN / 27,42% | | №7 və №11 |
| 13 | `[Onlayn payı]` | 35,41% | | 100% və ya boş → `Filiallar[Kanal]` sütunu (`Kanal sütunu` addımı) və ya `Filiallar` əlaqəsi |
| 14 | `[YoY artım %]`, İl = 2025 | 16,18% | | Boş → Mark as date table (7.3) və ya `Tarix → Satislar` əlaqəsi (7.4) |
| 15 | Kanal × İl: Onlayn YoY 2025 | +58,15% | | №13, №14 |
| 16 | `[Top 10 məhsulun satışı]` | 16 093 639,79 AZN | | `ALL ( Mehsullar[Məhsul (kod)] )` yazılıb? |
| 17 | Top 10-un 1-cisi | Zentra Smartfon S 10 (TM-0003), 2 983 501,39 | | Top N filtrinin **By value** sahəsi `[Xalis satış]`-dır? |
| 18 | `[Qaytarma sayı]` / `[Geri ödəniş]` | 6 528 / 1 476 835,53 AZN | | №2 |
| 19 | `[Qaytarma faizi]` | 4,70% | | №1 və №2 |
| 20 | `[Qaytarmadan sonra mənfəət]` | 10 717 984,18 AZN | | Boş → `Mehsullar → Qaytarmalar` əlaqəsi (№4 əlaqə) |
| 21 | İl = 2026: `[Qaytarma sayı]` / `[Geri ödəniş]` | 94 / 14 755,64 AZN | | Boş → `Tarix` 2026-01-31-ə qədər deyil və ya `Tarix → Qaytarmalar` əlaqəsi yoxdur |
| 22 | `[Kampaniya satışı]` | 6 042 921,57 AZN | | `Kampaniya açarını tap` addımı (Addım 25); Power Query-də dolu `Kampaniya açarı` 27 232 sətir olmalıdır |
| 23 | `[Kampaniya effekti %]` | +53,06% | | `Tarix[Gün növü]` (№5) |
| 24 | `[Gündəlik orta mənfəət]` / `[Kampaniya mənfəət effekti %]` | 15 302,65 AZN / +5,50% | | Ölçü 27 və 28-in kodu |
| 25 | Black Friday 2025: satış / mənfəət effekti | +224,93% / −84,12% | | Matrix-də İl → Kampaniya; `ALL ( Tarix[Kampaniya] )` yazılıb? |
| 26 | Kateqoriya: Elektronika / Geyim / Aksesuar `[Xalis satış]` | 30 023 770,55 / 5 173 918,79 / 5 591 012,19 | | `Mehsullar` əlaqəsi, `Kateqoriya sütunu` addımı |
| 27 | Filial: Onlayn mağaza `[Xalis satış]` | 14 443 447,51 AZN | | `Filial_xeritesi` (`Website`, `Mobil tətbiq` → F00) |
| 28 | Səhifə 3-də Kanal = Onlayn, Səhifə 5-də `[Qaytarma sayı]` | 6 528 | | Kanal slicer-i Səhifə 5 ilə sinxronlaşdırılıb (10.10) |
| 29 | Vizualda "(Blank)" sətri | yalnız `Tarix[Kampaniya]` və `Onlayn alt-kanal`-da (normal) | | Başqa yerdədirsə: həmin kataloqun əlaqəsi yoxdur və ya kod uyğun gəlmir |

Fərq tapıb həll edə bilmirsənsə: **sətrin nömrəsini, gördüyün rəqəmi, vizualda nə seçildiyini** Claude-a göndər.

---

## 12. Ən çox rast gəlinən xətalar və həlli

| Xəta mətni (və ya əlamət) | Səbəb | Həll |
|---|---|---|
| `DataSource.Error: Could not find file 'C:\...\Satislar_2024_2025.csv'` (və ya `Mehsullar.xlsx`, `Qaytarmalar.json`) | `DataQovluq` yolu səhvdir | **Home → Manage Parameters → DataQovluq → Current Value**-nu yoxla: (1) sonunda `\` var? (2) qovluq iç-içədir? (bölmə 0.3-dəki tələ) (3) yolda hərf səhvi? File Explorer-də yolu yenidən kopyala. Sonra **Refresh Preview** |
| `Expression.Error: The name 'Filial_xeritesi' wasn't recognized` (və ya `DataQovluq`, `Odenis_xeritesi`, `Brend_xeritesi`, `Satislar_hazirliq`, `Mehsullar`, `Kampaniyalar`) | Sorğu yaradılmayıb və ya adı fərqli yazılıb | Solda sorğu adını yoxla. Sağ klik → **Rename** → adı hərfi-hərfinə yaz (alt xətt, sonda boşluq yox). Sıra: bölmə 3.2 |
| `Expression.Error: The key didn't match any rows in the table` | (1) Xəritədə olmayan yazılış çıxıb (filial, ödəniş və ya brend). (2) Vərəq adı fərqlidir (`Elektronika`, `Geyim və Aksesuar`, `Filiallar`, `Kampaniyalar`) | Xətalı xanaya bas (Error sözünə) → hansı dəyər olduğunu gör. Xam fayl fərqli versiyadırsa, onu yenidən zip-dən aç. Xəta mətnini və dəyəri Claude-a göndər |
| `DataFormat.Error: We couldn't convert to Number` / `...to Date` | Tip çevirmə xətası: mətndə gözlənilməyən dəyər var | Applied Steps-də xətanın ilk çıxdığı addımı tap (`Tarixi tarixə çevir`, `Miqdarı rəqəmə çevir`, `Endirimi paya çevir`, `Maya dəyərini rəqəmə çevir`, `Açılış tarixini tarixə çevir`). Xətalı xanaya bas, dəyəri gör. Claude-a göndər |
| `Expression.Error: ... Format ...` (tarix addımında) | Köhnə Power BI versiyası `Date.FromText(..., [Format=...])` seçimini tanımır | Power BI Desktop-u Microsoft Store-dan yenilə (**Library → Get updates**) |
| `Formula.Firewall: Query 'Satislar' (step ...) references other queries or steps, so it may not directly access a data source. Please rebuild this data combination.` | Power BI-ın məxfilik qoruması | (1) Bölmə 1-dəki **Privacy → Ignore the Privacy Levels** ayarı edilib? (2) `Satislar` sorğusunun ilk addımı `Mənbə = Satislar_hazirliq` olmalıdır (fayl açmamalıdır). `Satislar.m`-i yenidən tam yapışdır. (3) Sonra **Home → Refresh Preview** |
| Sarı zolaq: "Information is required about data privacy" | Privacy səviyyələri təyin olunmayıb | **Continue** → bütün mənbələr üçün **Organizational** → **Save**. Və ya bölmə 1-dəki Privacy ayarını et |
| Adlarda `Ã¶`, `Ã‰™` kimi pozulmuş hərflər (`Ã–dÉ™niÅŸ`) | CSV UTF-8 kimi oxunmayıb | `Satislar_hazirliq.m`-i yenidən tam yapışdır (`Mənbə` addımında `Encoding = 65001` olmalıdır) |
| `Müştəri adı`-nda `Qasimov` (`ı` əvəzinə `i`) kimi yazılışlar | `az-Latn-AZ` mədəniyyəti gözləniləndən fərqli işləyib | Heç bir rəqəmə təsir etmir. Lazım deyilsə toxunma, Claude-a yaz |
| `Column 'Kod' in Table 'Mehsullar' contains a duplicate value 'TM-0054' and this is not allowed for columns on the one side of a many-to-one relationship` (və ya `Filial kodu`, `Kampaniya açarı`, `Date`) | Kataloqda təkrar kod qalıb | **Transform data** → həmin sorğu → son addımlara bax (`Mehsullar`-da `Təkrarları sil`). `Kampaniya açarı`-nda təkrar → `Kampaniya açarı sütunu` addımı ili əlavə etməyib. `Tarix[Date]`-də təkrar → DAX kodunu yenidən yapışdır. Sonra Close & Apply |
| Əlaqə yaradarkən: `You can't create a relationship between these two columns because one of the columns must have unique values` | Səhv sütun seçilib və ya Cardinality tərsdir | "Bir" tərəf həmişə kataloqdur (`Mehsullar`, `Filiallar`, `Kampaniyalar`, `Tarix`). Cardinality-ni **Many to one** / **One to many** ilə düzəlt |
| `Satislar` ↔ `Qaytarmalar` arasında 1:1 (və ya iki oxlu) xətt | Power BI `Sətir açarı` ilə özü əlaqə yaradıb | **Manage relationships** → həmin əlaqəni **Delete**. Düz 6 əlaqə qalmalıdır (7.4) |
| Əlaqə boz qırıq xətlə görünür (inactive) və ya "ambiguous" xəbərdarlığı | Artıq əlaqə var | **Manage relationships** → yalnız bölmə 7.4-dəki 6 əlaqə qalsın, hamısı Active, Single. Artığını **Delete** |
| Relationship: `data types don't match` | `Tarix[Date]` tarix-saat, `Satislar[Tarix]` tarixdir | `Tarix[Date]` → **Column tools → Data type = Date** |
| `A circular dependency was detected` (Tarix cədvəli və ya əlaqə qurarkən) | `Tarix` cədvəli `Satislar`/`Qaytarmalar`/`Kampaniyalar`-a baxır | Bölmə 7.1-dəki qutu: əvvəlcə sabit tarixlər, sonra `Kampaniya`/`Gün növü`-nü ayrıca sütun kimi |
| Mark as date table: "validation failed" | `Date` sütununda təkrar və ya boş dəyər, və ya tip Date deyil | DAX kodunu yenidən yapışdır, `Date` tipini **Date** et |
| Aylar Aprel, Avqust, Dekabr... sırası ilə | Sort by Column edilməyib | Bölmə 7.2 |
| Kartda `40.79M` | Qısaltma (Display units) | **Format visual → Callout value → Display units = None** (yoxlama üçün) |
| `[YoY artım %]` kartı boşdur | Filtrsiz iki il birlikdədir | Xəta deyil. İl slicer-ində 2025 seç → 16,2% |
| 2026 sətrində `YoY artım %` = −100% | Ölçüdə `NOT ISBLANK ( BuIl )` şərti yoxdur | Ölçü 13-ün kodunu yenidən tam yapışdır |
| Hər filialda `Geri ödəniş` = 1 476 835,53 (eyni rəqəm) | Qaytarmada filial yoxdur, `Filiallar` → `Qaytarmalar` əlaqəsi yoxdur | Xəta deyil, modelin qərarıdır. Qaytarma ölçüsünü filial/kanal vizualından çıxar (bölmə 7.4, "Vacib məhdudiyyət") |
| Kampaniya vizualında `(Blank)` adlı sətir | Kampaniyasız günlər | **Filters → Kampaniya → (Blank)** işarəsini götür |
| Başqa vizualda `(Blank)` sətri | Faktda kataloqda olmayan kod var və ya əlaqə yoxdur | Əlaqəni yoxla (bölmə 6). Kodlar `TM-0054`, `F02` formasındadır? |
| Ölçü yazanda: `The syntax for ... is incorrect` və ya `Cannot find name '[Xalis satış]'` | Kod tam kopyalanmayıb və ya istinad olunan ölçü hələ yoxdur | Kodu yenidən tam yapışdır. Sıra 1 → 28 gözlənilib? |
| Close & Apply çox uzun çəkir | `Satislar` 140 404 sətir üçün kampaniya axtarır | Gözlə (5 dəqiqəyə qədər normaldır). Kompüter zəifdirsə, digər proqramları bağla |

---

## 13. Saxlamaq

Tapşırıq faylında (`OXU_MENI.txt`) `.pbix` üçün ad formatı **verilməyib**. Tövsiyə olunan ad: `Soyad_Ad_TexnoModa.pbix` (öz soyadın və adınla, məs. `Aliyev_Ali_TexnoModa.pbix`). Müəllim başqa format deyibsə, onu işlət.

☐ **File → Save as** → yer: repo qovluğunda `neticeler\3_TexnoModa\` → ad: `Soyad_Ad_TexnoModa.pbix` → **Save**.
☐ Faylı bağla və yenidən aç. Bütün səhifələr və rəqəmlər yerindədirsə, iş bitib.
☐ `.pbix`-i layihə sahibinə ver (USB, Drive və ya GitHub-a yüklə).

> `.pbix` xam data yolunu (`DataQovluq`) özündə saxlayır. Başqa kompüterdə **Refresh** etmək üçün orada da xam data olmalı və `DataQovluq` dəyişdirilməlidir (bölmə 2, "Yolu sonra dəyişmək"). Refresh etmədən açanda isə son yüklənmiş data görünür.

---

## Yoxlanmayanlar
- **Bu təlimat Power BI-da baştan-başa sınanmayıb.** M və DAX kodu Linux-da yazılıb. Rəqəmlər Python skriptlərindən (`02_temizleme.py`, `03_model.py`, `04_analiz.py`) gəlir.
- **Ən riskli yerlər** (xəta olsa, ilk bunlara bax): `Tarix` cədvəlinin `Kampaniya`/`Gün növü` sütunları (circular dependency ehtimalı); `Satislar`-ın `Kampaniya açarını tap` addımı (yavaş ola bilər); `Tarixi tarixə çevir` (`Date.From` Excel seriya nömrəsini çevirməlidir); `Adı düzəlt` (`az-Latn-AZ`, yalnız ad sütununa təsir edir).
- `Formula.Firewall` xətasının çıxıb-çıxmayacağı yoxlanmayıb. Satış buna görə iki sorğuya bölünüb və Privacy ayarı əvvəlcədən söndürülür.
- "Autodetect relationships" söndürülməsə, Power BI-ın konkret olaraq hansı əlaqələri yaradacağı yoxlanmayıb. Ona görə hər halda **düz 6 əlaqə** yoxlanır.
- Filtrsiz kartda `Keçən ilin xalis satışı` = 20 515 958,80 AZN gözləntisi `SAMEPERIODLASTYEAR`-ın davranışına əsaslanır. Dashboard-a təsiri yoxdur.
- Məhsul detalı səhifəsində Novex AirBeat 3-ün `Xalis satış` (672 997,23 AZN) və `Mənfəət marjası` (42,98%) rəqəmləri `scripts/04_analiz.py`-nin sonunda çap olunur.
- Legend-li bar vizualında şərti rəng (fx) Power BI versiyasından asılı olaraq işləməyə bilər — alternativ yazılıb.
- Menyu adları Power BI Desktop-un 2024–2025 versiyalarına görədir. Yeni versiyada düymə bir az fərqli yerdə ola bilər (məs. **Format visual** bölmələri, **Mark as date table** açarı).
- Windows-un "Extract All" pəncərəsinin iç-içə qovluq yaratması Windows versiyasından asılıdır. Ona görə həmişə `Satislar_2024_2025.csv`-nin göründüyü qovluğu götür.
