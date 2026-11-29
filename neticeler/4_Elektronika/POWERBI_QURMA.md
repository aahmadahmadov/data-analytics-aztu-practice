# Power BI-da yığma təlimatı (Windows) — 4_Elektronika

## Qısaca (3 cümlə)
Bu fayl Elektronika şəbəkəsi hesabatını (`.pbix`) Windows kompüterində **sıfırdan** qurmaq üçün addım-addım təlimatdır. Power BI-ı heç vaxt açmamış adam da bunu yuxarıdan aşağı izləyə bilər: hər addımda hansı düyməyə basmaq, hansı faylı hara yapışdırmaq və hansı rəqəmi görməli olduğun yazılıb. Bütün yoxlama rəqəmləri Python skriptlərindən gəlir (cavab açarı), yəni Power BI-da eyni rəqəm çıxmalıdır.

> **Vacib:** bu təlimatdakı M və DAX kodu Linux kompüterində yazılıb və **heç vaxt Power BI-da işə salınmayıb**. Rəqəmlər Python-dan gəlir. Fərq və ya xəta çıxsa, bölmə 14-ə bax. Orada həll yoxdursa, **xəta mətnini, sorğunun və addımın adını** (və ya ölçünün adını, gördüyün rəqəmi və vizualda nə seçildiyini) Claude-a göndər.

Təxmini vaxt: 4–5 saat (birinci dəfə). İki satış faylı birlikdə ~100 MB-dır, 1,1 milyon sətir var — yükləmə və yeniləmə uzun çəkir, bu normaldır. 31 ölçü və 6 səhifə var, tələsmə.

**Sözlər** (təlimatda tez-tez işlənir):
- **Sorğu (query)** — Power Query-də bir cədvəli yükləyən və təmizləyən addımlar zənciri. Hər `.m` faylı = bir sorğu.
- **Ölçü (measure)** — DAX düsturu. Hesabatda nə seçirsənsə, ona görə yenidən hesablanır.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl: `Satislar` (hər satış və ya qaytarma sətri).
- **Kataloq (ölçü cədvəli, dimension)** — kodları izah edən cədvəl: `Magazalar`, `Mehsullar`, `Tarix`.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-dakı rəqəmlər bunlarla eyni olmalıdır.

---

## Mündəricat
0. Hazırlıq (proqram, repo, xam data)
1. Power BI-ı açmaq və ilk ayarlar
2. `DataQovluq` parametri
3. Sorğuları yaratmaq (sıra ilə, 7 sorğu)
4. Power Query-də yoxlama (tiplər və rəqəmlər)
5. Close & Apply və sətir sayları
6. Tarix cədvəli, Sort by Column, Mark as Date Table
7. Əlaqələr (düz 3)
8. İyerarxiyalar
9. Sütunları gizlətmək və "Don't summarize"
10. `_Ölçülər` cədvəli və 31 ölçü
11. Dashboard səhifələri (4 əsas + drill-through + tooltip)
12. Yol dəyişmə testi (tapşırığın tələbi)
13. Yekun yoxlama cədvəli
14. Ən çox rast gəlinən xətalar
15. Saxlamaq və təhvil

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
☐ Açılan qovluqda `neticeler\4_Elektronika\power_query\` qovluğunu tap. İçində **7 fayl** olmalıdır:
`DataQovluq.m`, `Magaza_xeritesi.m`, `Odeme_tipi_xeritesi.m`, `Satislar_hazirliq.m`, `Magazalar.m`, `Mehsullar.m`, `Satislar.m`.

### 0.3. Xam datanı ayrıca götür (GitHub-da YOXDUR)
Xam data repo-nun kökündədir: **`4. Elektornika şəbəkəsi.zip`** faylı (indicə açdığın `data-analytics-aztu-practice-main` qovluğunun içində). Ayrıca heç kimdən almağa ehtiyac yoxdur. Zip ~95 MB-dır, ona görə repo-nun endirilməsi bir az çəkə bilər.

☐ `C:\` diskində `data` adlı qovluq yarat: **File Explorer → This PC → Local Disk (C:)** → boş yerə sağ klik → **New → Folder** → ad: `data`.
☐ `4. Elektornika şəbəkəsi.zip` faylına sağ klik → **Extract All…**.
☐ Açılan pəncərədə yolu **dəyiş**: `C:\data` yaz → **Extract**.
☐ Yoxla. Zip-in içində `Elektornika şəbəkəsi` adlı qovluq var, ona görə fayllar bu qovluğa düşəcək:
```
C:\data\Elektornika şəbəkəsi\
├── 2024 Satışlar.xlsx          (~47 MB)
├── 2025 Satışlar.xlsx          (~56 MB)
├── Magaza_map.xlsx
├── Mehsullar.xlsx
├── Odeme tipi map.xlsx
└── Semestr_layihesi_Elektronika_Power_BI.docx
```

> **Tələ 1: iç-içə qovluq.** Yolu dəyişmədən "Extract" etsən, Windows `...\4. Elektornika şəbəkəsi\Elektornika şəbəkəsi\` yaradır. Bu da işləyir. Qayda sadədir: **düzgün qovluq `2024 Satışlar.xlsx`-in birbaşa göründüyü qovluqdur.**

> **Tələ 2: pozulmuş hərflər.** Fayl adlarında `ş` var (`2024 Satışlar.xlsx`). Açılandan sonra ad `2024 SatÄ±ÅŸlar.xlsx` kimi görünsə, Windows zip-i düz açmayıb. Onda **7-Zip** proqramı ilə aç (pulsuz, `7-zip.org`): zip-ə sağ klik → **7-Zip → Extract to...**. **Faylların adını əl ilə dəyişmə** — M kodu dəqiq bu adları axtarır.

☐ **Xam fayllarda heç nəyi dəyişmə.** Excel-ləri açıb saxlama. Power BI onları yalnız oxuyur.

☐ Yolu yadda saxla. Ən asan yol: `2024 Satışlar.xlsx`-in göründüyü qovluqda yuxarıdakı **ünvan çubuğuna** bir klik → yol mavi seçilir → **Ctrl+C**. Notepad-ə yapışdır və **sonuna `\` əlavə et**:
```
C:\data\Elektornika şəbəkəsi\
```
Bu mətn sənin `DataQovluq` dəyərindir. Yolu əl ilə yazma (`ş`, `ə` səhv yazıla bilər) — kopyala.

### 0.4. `.m` fayllarını necə açmaq
`.m` faylı adi mətn faylıdır.
☐ `.m` faylına sağ klik → **Open with** → **Notepad** (siyahıda yoxdursa: **Choose another app** → **Notepad**).
☐ Notepad-də **Ctrl+A** (hamısını seç) → **Ctrl+C** (kopyala).

Alternativ: GitHub saytında faylı aç → sağ yuxarıda **Copy raw file** ikonu.

---

## 1. Power BI-ı açmaq və ilk ayarlar

☐ Power BI Desktop-u aç. Başlanğıc pəncərəsində **Blank report** (Boş hesabat) seç.
☐ Dərhal saxla ki, iş itməsin: **File → Save as** → `Soyad_Ad_Layihe.pbix` (bax: bölmə 15). İş boyu tez-tez **Ctrl+S** bas.

Növbəti ayarlar eyni pəncərədədir: **File → Options and settings → Options**. Solda iki bölmə var: **GLOBAL** (bütün fayllar üçün) və **CURRENT FILE** (yalnız bu fayl üçün).

☐ **Auto date/time-ı söndür.** Power BI hər tarix sütunu üçün gizli təqvim yaradır. Bizim öz `Tarix` cədvəlimiz olacaq, gizli təqvimlər artıqdır və faylı böyüdür.
**CURRENT FILE → Data Load** → **Time intelligence** altında **Auto date/time** işarəsini götür.

☐ **Əlaqələrin avtomatik yaradılmasını söndür.** Eyni səhifədə (**CURRENT FILE → Data Load**) **Relationships** altında **"Autodetect new relationships after data is loaded"** işarəsini götür.
Niyə: `Satislar`, `Magazalar` və `Mehsullar`-da eyni adlı sütunlar var (`Mağaza kodu`, `Məhsul kodu`). Power BI özü əlaqə yaradanda istiqaməti və ya kardinallığı səhv seçə bilər. 3 əlaqəni özümüz quracağıq (bölmə 7).

☐ **Privacy (məxfilik) yoxlamasını söndür.** **CURRENT FILE → Privacy** → **"Ignore the Privacy Levels and potentially improve performance"** seç.
Niyə: `Satislar` sorğusu iki fərqli faylın məlumatını birləşdirir (satış Excel-ləri və `Odeme tipi map.xlsx`). Power BI belə birləşmələrdə **Formula.Firewall** (təhlükəsizlik divarı) xətası və ya "Information is required about data privacy" sualı verə bilər. Bütün fayllar sənin kompüterindədir, internetə heç nə getmir, ona görə bu yoxlama burada lazımsızdır.

☐ **Xəritə vizualını aç** (Səhifə 2 üçün lazımdır). **GLOBAL → Security** → **Map and filled map visuals** → **Use Map and Filled Map visuals** işarələ.

☐ **OK** bas. Power BI "yenidən başlat" desə: saxla (**Ctrl+S**), bağla və yenidən aç.

---

## 2. `DataQovluq` parametri

**Parametr** = bir dəfə yazılıb bütün sorğularda istifadə olunan dəyər. Burada: xam data qovluğunun yolu. Başqa kompüterə keçəndə yalnız bunu dəyişirsən. Tapşırıq bunu tələb edir: "yol dəyişəndə `.pbix` xətasız yenilənməlidir".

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
| Current Value | bölmə 0.3-dəki yol, **sonunda `\`**. Məs. `C:\data\Elektornika şəbəkəsi\` |

☐ **OK**. Solda **Queries** siyahısında `DataQovluq` görünür, yanında dəyəri yazılıb.

> **Niyə sonda `\`?** Sorğular yolu belə qurur: `DataQovluq & "Mehsullar.xlsx"`. `\` olmasa, yol `...şəbəkəsi` + `Mehsullar.xlsx` = `...şəbəkəsiMehsullar.xlsx` olar və fayl tapılmaz.

**Yolu sonra dəyişmək lazım olsa:** Power Query Editor → **Home → Manage Parameters** → `DataQovluq` seç → **Current Value** dəyiş → OK → **Home → Refresh Preview**. (Hesabat pəncərəsindən: **Home → Transform data** düyməsinin altındakı ox → **Edit parameters**.)

(Alternativ yol: `DataQovluq.m` faylını bölmə 3-dəki kimi Blank Query-yə yapışdırmaq və içindəki `C:\Users\Ad\...` yolunu öz yolunla əvəz etmək. Amma **Manage Parameters** daha asandır. İkisini birlikdə etmə: iki `DataQovluq` olmamalıdır.)

---

## 3. Sorğuları yaratmaq (sıra ilə)

**Sıra vacibdir.** Sorğular bir-birinə adla istinad edir. Məsələn, `Magazalar` `Magaza_xeritesi`-ni çağırır. `Magaza_xeritesi` hələ yaradılmayıbsa, xəta çıxır: `The name 'Magaza_xeritesi' wasn't recognized`.

**Xəritə cədvəli (mapping)** = "kod → düzgün ad" siyahısı. `Magaza_xeritesi` heç bir fayl açmır: 35 mağazanın düzgün adı, şəhəri və formatı kodun içində yazılıb.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (**Formula.Firewall**): bir sorğu həm faylı özü açıb, həm də fayl açan başqa sorğuya (`Odeme_tipi_xeritesi`) istinad edirsə, xəta verir. Ona görə `Satislar_hazirliq` yalnız iki satış Excel-ini açır və təmizləyir (Addım 1–9). `Satislar` isə heç bir fayl açmır, yalnız iki hazır sorğunu birləşdirir (Addım 10–15).

### 3.1. Bir sorğunu yaratmağın 5 addımı (hər `.m` faylı üçün eyni)
1. Power Query Editor-də **Home → New Source → Blank Query**. Solda `Query1` adlı yeni sorğu yaranır.
2. **Home → Advanced Editor**. Açılan pəncərədə olan mətnin hamısını sil (**Ctrl+A → Delete**).
3. `.m` faylının bütün mətnini yapışdır (**Ctrl+V**) → **Done**. Pəncərənin altında "No syntax errors have been detected" yazısı olmalıdır.
4. Sağda **Query Settings → PROPERTIES → Name** sahəsində `Query1`-i sil, sorğunun adını yaz (aşağıdakı cədvəldən, hərfi-hərfinə). **Enter**.
5. **Enable load:** solda sorğunun adına **sağ klik**. Menyuda **Enable load** sözünün yanında işarə var.
   - Cədvəldə "SÖNDÜR" yazılıbsa → **Enable load**-a bas (işarə götürülür). Sorğunun adı *kursiv* (əyri) yazılır. Bu o deməkdir ki, sorğu modelə yüklənmir, yalnız başqa sorğulara kömək edir. Power BI "data silinəcək" kimi xəbərdarlıq versə → **Continue**.
   - "AÇIQ" yazılıbsa → heç nəyə toxunma (işarə qalır).

> `.m` faylının yuxarısındakı `//` ilə başlayan sətirlər **şərhdir** (izah). Onları da yapışdırmaq olar, Power BI onları oxumur.

> **Satış sorğuları yavaşdır.** `Satislar_hazirliq` və `Satislar`-ı seçəndə Power BI iki böyük Excel faylını oxuyur. Önizləmənin (ilk 1000 sətir) çıxması **1–3 dəqiqə** çəkə bilər, aşağıda "Loading..." yazılır. Bu normaldır, gözlə. Bu vaxt ərzində başqa sorğuya klikləmə.

### 3.2. Sorğular cədvəli — bu sıra ilə yarat

| Sıra | Fayl | Sorğu adı (Name) | Enable load | Nə edir | Yapışdırandan sonra gözlənilən |
|---|---|---|---|---|---|
| 0 | — (bölmə 2) | `DataQovluq` | — (parametrdir) | Xam data qovluğunun yolu | Yol mətni |
| 1 | `Magaza_xeritesi.m` | `Magaza_xeritesi` | **SÖNDÜR** | 35 kod → düzgün ad, şəhər, format | 4 sütun, 35 sətir |
| 2 | `Odeme_tipi_xeritesi.m` | `Odeme_tipi_xeritesi` | **SÖNDÜR** | `Odeme tipi map.xlsx`: `KREDIT` → `Kredit`, `NAGD`/`POST_TERMINAL` → `Nağd` | 2 sütun (`Ödəmə tipi`, `Ödəmə tip əsas`), 3 sətir |
| 3 | `Satislar_hazirliq.m` | `Satislar_hazirliq` | **SÖNDÜR** | İki satış faylını açır, birləşdirir, təmizləyir (Addım 1–9) | 18 sütun (önizləmə 1–3 dəq) |
| 4 | `Magazalar.m` | `Magazalar` | **AÇIQ** | Mağaza kataloqu | 4 sütun, 35 sətir |
| 5 | `Mehsullar.m` | `Mehsullar` | **AÇIQ** | Məhsul kataloqu | 5 sütun (`Məhsul kodu`, `Brend`, `Kateqoriya 1`, `Kateqoriya 2`, `Kateqoriya 3`) |
| 6 | `Satislar.m` | `Satislar` | **AÇIQ** | Fakt cədvəli (Addım 10–15) | 14 sütun (önizləmə 1–3 dəq) |

☐ Bitəndə solda **Queries [7]** yazılmalıdır: 1 parametr, 3 kursiv köməkçi (`Magaza_xeritesi`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq`), 3 adi cədvəl (`Magazalar`, `Mehsullar`, `Satislar`).

> **Diqqət: ad dəqiq olmalıdır.** `Magaza_xeritesi` yerinə `Magaza xeritesi` (alt xətt yox) və ya `Magaza_xeritesi ` (sonda boşluq) yazsan, `Magazalar` xəta verəcək. `Satislar_hazirliq`-i `Satislar hazirliq` yazsan, `Satislar` xəta verəcək.

> **Sarı zolaq "Information is required about data privacy"** çıxsa: bölmə 1-dəki Privacy ayarı edilməyib. **Continue** → bütün mənbələr üçün **Organizational** seç → **Save**. Və ya Power Query-ni bağla, bölmə 1-dəki ayarı et, qayıt.

---

## 4. Power Query-də yoxlama (Close & Apply-dan əvvəl)

### 4.1. Sütunlara baxmağı aç
☐ Lentdə **View** → ☑ **Column quality**, ☑ **Column distribution**, ☑ **Column profile**.
☐ `Magazalar` və `Mehsullar` üçün: pəncərənin ən aşağı solunda **"Column profiling based on top 1000 rows"** yazısına bas → **"Column profiling based on entire data set"** seç. (Yoxsa yalnız ilk 1000 sətrə baxır.)
☐ **`Satislar` və `Satislar_hazirliq` üçün bunu etmə** — 1,1 milyon sətrin profili çox uzun çəkir. Satış rəqəmlərini bölmə 5-də, yükləmədən sonra yoxlayacağıq.

### 4.2. Xəta və addım adları yoxlaması
☐ Hər əsas sorğunu (`Magazalar`, `Mehsullar`, `Satislar`) solda seç. Hər sütunun başlığının altında yaşıl/qırmızı zolaq var. **Error** hər sütunda **0%** olmalıdır.
☐ Sağda **APPLIED STEPS** (tətbiq olunan addımlar) siyahısında Azərbaycanca addım adlarını görəcəksən: `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et`, `Kodları standartlaşdır`, ... `Təkrarları sil`. Hər addıma bas → həmin addımdan sonrakı cədvəli görürsən. Xəta varsa, hansı addımda ilk dəfə çıxdığını tap (bölmə 14).
☐ Siyahıda **`Changed Type`** adlı addım **olmamalıdır** (Power BI onu bəzən özü əlavə edir). Varsa, addımın solundakı **X** ilə sil. Səbəb: o, məhsul kodunu rəqəmə çevirib öndəki `0`-ı itirə bilər (`0230120002` → `230120002`) və kodlar tutmaz.
☐ Bu ekranın (məs. `Mehsullar`-ın Applied Steps-i) **ekran şəklini saxla** — təqdimatda lazımdır (**Win+Shift+S**).

### 4.3. Tiplər (sütun başlığındakı kiçik ikon)
İkonlar: `ABC` = mətn, `1.2` = onluq rəqəm, `123` = tam ədəd, təqvim = tarix, `ABC123` = "any" (tipsiz).
Tiplər `.m` kodunda artıq təyin olunub. **Heç nəyi dəyişmə**, yalnız yoxla.

| Cədvəl | Sütun | Tip (ikon) |
|---|---|---|
| Satislar | `Ödəmə tipi`, `Sənəd nömrəsi`, `Məhsul kodu`, `Müştəri kodu`, `Mağaza kodu`, `Qaytarma?` | `ABC` (mətn) |
| Satislar | `Ödəmə tip əsas` | `ABC` və ya `ABC123` — ikisi də normaldır |
| Satislar | `Satış tarixi` | tarix (saatsız, **Date/Time yox**) |
| Satislar | `İnvoys nömrəsi`, `Miqdar` | `123` (tam ədəd) |
| Satislar | `Brutto satış`, `Maya dəyəri`, `Endirim`, `Xalis satış` | `1.2` (onluq) |
| Magazalar | `Mağaza kodu`, `Mağaza adı`, `Şəhər`, `Format` | `ABC` |
| Mehsullar | `Məhsul kodu`, `Brend`, `Kateqoriya 1`, `Kateqoriya 2`, `Kateqoriya 3` | `ABC` |

> **Məhsul kodu mütləq mətn (`ABC`) olmalıdır.** Rəqəmə çevrilsə, `0230120002` kimi kodların öndəki `0`-ı itər, `8027785070464` kimi 13 rəqəmli kodlar isə `8.03E+12` (elmi format) kimi görünə bilər. Hər iki halda satış kataloqla tutmaz və `(Blank)` böyüyər.

### 4.4. Power Query-də görünən yoxlama rəqəmləri
Sütuna bas → aşağıda **Column profile** statistikası çıxır (Count, Distinct, Min, Max). Rəqəmlər `02_temizleme.md`-dəndir.

| Sorğu → sütun və ya addım | Nə yoxlanır | Gözlənilən |
|---|---|---|
| `Odeme_tipi_xeritesi` | sətirlər | 3: `KREDIT` → `Kredit`, `NAGD` → `Nağd`, `POST_TERMINAL` → `Nağd` (`Nəğd` yox, `NAGD ` sonda boşluqsuz) |
| `Magazalar` → addım `Başlıqları təyin et` | xam sətir | 39 |
| `Magazalar` → son addım `Təkrarları sil` | sətir (Count) | **35** |
| `Magazalar[Mağaza kodu]` | hamısı `BE-999` formasında | `BE-101` ... `BE-308`, distinct 35, boş yoxdur |
| `Magazalar[Format]` | dəyərlər | Standart 28, Ekspress 6, Onlayn 1 |
| `Magazalar[Şəhər]` | dəyərlər | Bakı 17, Gəncə 2, Lənkəran 2, Sumqayıt 2, Şəki 2, Xırdalan 2, Bərdə, İsmayıllı, Mingəçevir, Quba, Şəmkir, Xaçmaz, Onlayn, Naməlum — hər biri 1 |
| `Magazalar[Mağaza adı]` | boş (null) | 0% (boşdursa, kod xəritədə tapılmayıb) |
| `Mehsullar` → addım `Başlığa qədər sətirləri at` | sətir | 17 238 |
| `Mehsullar` → addım `Başlıqları təyin et` | sətir | 17 237 |
| `Mehsullar` → addım `Boş və yekun sətirləri sil` | sətir | 17 172 |
| `Mehsullar` → son addım `Sütunları sırala` | sətir (Count) | **16 303** |
| `Mehsullar[Kateqoriya 1]` / `[Kateqoriya 2]` / `[Kateqoriya 3]` | distinct | **9 / 25 / 78** |
| `Mehsullar[Brend]` | distinct | **341** (340 brend + `Brendsiz`) |
| `Mehsullar[Kateqoriya 3]` | `/` işarəli ad bütöv qalıbmı | `PORCELAIN/CERAMICS` görünməlidir (`CERAMICS` tək yox) |
| `Mehsullar`, kod `RDW1570` (filtrlə tap) | 2 səviyyəli kateqoriya | `Kateqoriya 3` = `SMALL KITCHEN APPLIANCES` |
| `Mehsullar`, kod `8027785070464` | rəqəm kimi saxlanmış kod mətn olubmu | `8027785070464` (elmi format `8.03E+12` yox) |
| `Mehsullar[Kateqoriya 1]` | yazı səhvi düzəlibmi | `GAMING AND ENTERTAINMENT` (`ENTARTAINMENT` yox) |

Bir kodu tapmaq üçün: sütun başlığındakı ox → **Text Filters → Equals** → kodu yaz → OK. Yoxlayandan sonra bu filtr addımını **mütləq sil** (Applied Steps-də son addımın solundakı **X**). Yoxsa kataloqda yalnız bir məhsul qalar.

Sətir sayını Power Query-də görmək çətindir (aşağıda "999+ rows" yazır). Column profile-da **Count** sətri sətir sayını göstərir. Dəqiq saylar bölmə 5-də, yükləmədən sonra yoxlanır.

---

## 5. Close & Apply və sətir sayları

☐ Power Query Editor-də **Home → Close & Apply**. Pəncərə bağlanır, cədvəllər modelə yüklənir.

> **Bu addım uzun çəkəcək.** Power BI iki böyük Excel faylını (~100 MB) tam oxuyur, 1,1 milyon sətri təmizləyir. Kompüterdən asılı olaraq **bir neçə dəqiqədən 20+ dəqiqəyə qədər** çəkə bilər (dəqiq vaxt yoxlanmayıb). Pəncərədə sətir sayı artırsa, hər şey qaydasındadır. **Cancel basma.** Digər proqramları (brauzer, Excel) bağlamaq kömək edir.

☐ Yükləmə zamanı xəta pəncərəsi çıxsa → bölmə 14.
☐ Solda **Table view** (cədvəl ikonu, ikinci ikon). Sağda **Data** panelində cədvələ bas. Ekranın aşağı solunda sətir sayı yazılır:

| Cədvəl | Gözlənilən sətir |
|---|---|
| Satislar | **1 128 636** |
| Magazalar | **35** |
| Mehsullar | **16 303** |

☐ Sağdakı **Data** panelində yalnız bu 3 cədvəl olmalıdır. `Satislar_hazirliq` və ya xəritələr orada görünürsə, onların Enable load-u söndürülməyib: **Transform data** → sorğuya sağ klik → Enable load işarəsini götür → Close & Apply.

☐ **Sürətli yoxlama.** **Report view**-a (birinci ikon) keç. **Visualizations** panelində **Card** ikonuna bas. `Satislar` cədvəlindən `Xalis satış` sütununu kartın **Fields** sahəsinə sürüklə (Power BI onu özü toplayır, **Sum**). Kartda **371 141 404,62** görməlisən. Kart `371.14M` göstərirsə: kartı seç → **Format visual → Visual → Callout value → Display units = None**.
İkinci kart: `Satislar[Brutto satış]` → **403 609 132,00**. Üçüncü: `Satislar[Miqdar]` → **1 079 516**. Bu kartları sonra sil.

> Ondalıq ayırıcı (vergül və ya nöqtə) və min ayırıcı Windows-un dil ayarından asılıdır: `371,141,404.62` və `371 141 404,62` eyni rəqəmdir.

---

## 6. Tarix cədvəli

**Tarix cədvəli** = hər gün üçün bir sətir olan təqvim. Lazımdır, çünki "keçən il" (`SAMEPERIODLASTYEAR`), "ilin əvvəlindən" (`TOTALYTD`) kimi funksiyalar yalnız boşluqsuz, tam təqvimlə düz işləyir. Həm də ay adı, rüb, həftənin günü burada saxlanır.

### 6.1. Cədvəli yarat
☐ **Table view**-da lentdə **Table tools → New table** (və ya **Modeling → New table**). Yuxarıda formula çubuğu açılır.
☐ Orada yazılmış `Table = `-i sil və aşağıdakı kodu yapışdır → **Enter** (və ya çubuğun solundakı ✓):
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
Bu kod nə edir: ən kiçik satış tarixinin ilinin 1 yanvarından (2024-01-01) ən böyük satış tarixinin ilinin 31 dekabrına (2025-12-31) qədər hər gün üçün bir sətir yaradır (`CALENDAR`) və yanına il, rüb, ay, həftənin günü sütunlarını əlavə edir (`ADDCOLUMNS`). İzahın tam variantı: `03_model_ve_dax.md`, bölmə 2.

☐ **Yoxla:** sağda **Data** panelində `Tarix` cədvəli yarandı. Ona bas → aşağı solda **731** sətir (2024: 366 gün + 2025: 365 gün). 9 sütun: `Date`, `İl`, `Rüb`, `Ay nömrəsi`, `Ay`, `İl-Ay`, `Həftənin günü nömrəsi`, `Həftənin günü`, `Həftəsonu`.
☐ `Date` sütununu seç → **Column tools → Data type** = **Date** olmalıdır (Date/Time yox). Deyilsə, **Date** seç.

### 6.2. Sort by Column (ayları təqvim sırası ilə düzmək)
Bunu etməsən, Power BI ayları əlifba ilə düzəcək: Aprel, Avqust, Dekabr... Bu səhvdir.
☐ **Table view** → `Tarix` cədvəli → `Ay` sütununun başlığına bas → lentdə **Column tools → Sort by column → Ay nömrəsi**.
☐ `Həftənin günü` sütununa bas → **Sort by column → Həftənin günü nömrəsi**.
(`Rüb` və `İl-Ay` əlifba ilə də düz sıralanır, onlar üçün lazım deyil.)

### 6.3. Mark as Date Table
Bu, Power BI-a "rəsmi təqvim budur" deməkdir.
☐ **Table view** → `Tarix` cədvəlini seç → **Table tools → Mark as date table**.
☐ Açılan pəncərədə **Date column = `Date`** seç. "Validated successfully" yazısı çıxmalıdır → **OK**.
(Yeni versiyalarda bu düymə açar kimi görünür: aç, sonra sütunu seç.)

### 6.4. `İl` sütununu toplamamaq
`Tarix[İl]` rəqəmdir. Power BI onu vizualda özü toplayır (2024 + 2025 = 4049 kimi mənasız rəqəm).
☐ `Tarix[İl]` sütununu seç → **Column tools → Summarization → Don't summarize**.

---

## 7. Əlaqələr (düz 3)

**Əlaqə (relationship)** = iki cədvəli ortaq sütunla bağlayan xətt. **1:\*** (bir-çox) = kataloqda hər kod bir dəfə, faktda çox dəfə. **Single** = filtr yalnız kataloqdan fakta axır (mağaza seçəndə satışlar süzülür, əksinə yox).

☐ Solda **Model view** (üçüncü ikon, üç qutu).
☐ **Home → Manage relationships**. Bölmə 1-də Autodetect söndürülüb, ona görə siyahı boş olmalıdır. Orada nəsə varsa, **aşağıdakı 3-dən başqa hər əlaqəni seç → Delete**.
☐ Hər əlaqə üçün **New** bas və belə doldur:

| # | Yuxarı cədvəl (From) | Sütun | Aşağı cədvəl (To) | Sütun | Cardinality | Cross filter direction | Make active |
|---|---|---|---|---|---|---|---|
| 1 | `Satislar` | `Mağaza kodu` | `Magazalar` | `Mağaza kodu` | Many to one (\*:1) | Single | ☑ |
| 2 | `Satislar` | `Məhsul kodu` | `Mehsullar` | `Məhsul kodu` | Many to one (\*:1) | Single | ☑ |
| 3 | `Satislar` | `Satış tarixi` | `Tarix` | `Date` | Many to one (\*:1) | Single | ☑ |

Qeydlər:
- Pəncərədə cədvəli açılan siyahıdan seçirsən, sütunu isə aşağıdakı önizləmədə **sütun başlığına klikləyərək** seçirsən (sütun boz rəngə boyanır).
- Power BI bəzi versiyalarda cədvəlləri tərsinə göstərir (yuxarıda `Magazalar`, aşağıda `Satislar`). Onda Cardinality **One to many (1:\*)** olmalıdır. Məna eynidir: "bir" tərəf həmişə kataloqdur (`Magazalar`, `Mehsullar`, `Tarix`).
- Model view-da sütunu bir cədvəldən digərinin sütununun üstünə **sürükləmək** də əlaqə yaradır. Sonra xəttə iki klik edib ayarları yoxla.

☐ **Manage relationships**-də indi düz **3** sətir olmalıdır, hamısı **Active** (☑), hamısında istiqamət **Single**. Many-to-many yoxdur.
☐ **Səliqə:** `Satislar`-ı ortaya-aşağıya, 3 kataloqu yuxarıya və yanlara çək. Ulduz görünsün. **Ekran şəklini saxla** (Slayd 4 üçün).

---

## 8. İyerarxiyalar

**İyerarxiya** = sütunların "böyükdən kiçiyə" pilləkəni. Qrafikdə **drill down** (aşağı enmək) üçün lazımdır.

### 8.1. Kateqoriya iyerarxiyası (tapşırıq tələb edir)
☐ Sağda **Data** panelində `Mehsullar` cədvəlini aç.
☐ `Kateqoriya 1` sütununa sağ klik → **Create hierarchy**. `Kateqoriya 1 Hierarchy` adlı yeni element yaranır.
☐ `Kateqoriya 2` sütununa sağ klik → **Add to hierarchy → Kateqoriya 1 Hierarchy**.
☐ Eynisini `Kateqoriya 3`, sonra `Brend` üçün et (**məhz bu sıra ilə**).
☐ `Kateqoriya 1 Hierarchy`-yə sağ klik → **Rename** → `Kateqoriya iyerarxiyası`.
☐ İyerarxiyanı aç (ox) və sıranı yoxla: `Kateqoriya 1`, `Kateqoriya 2`, `Kateqoriya 3`, `Brend`. Sıra səhvdirsə, səviyyəni dartıb düz yerə qoy.

### 8.2. Tarix iyerarxiyası (tövsiyə olunur)
☐ `Tarix` cədvəlində `İl` sütununa sağ klik → **Create hierarchy**.
☐ `Rüb`, `Ay`, `Date` sütunlarını bu sıra ilə **Add to hierarchy → İl Hierarchy** ilə əlavə et.
☐ **Rename** → `Tarix iyerarxiyası`.

---

## 9. Sütunları gizlətmək və "Don't summarize"

**Niyə:** hesabat qurarkən sağdakı siyahıda yalnız lazım olanlar görünsün. Ölçülər həmişə düzgün düsturu işlədir, xam sütunları isə səhv toplamaq (Average, Count) asandır.

Necə: **Model view**-da (və ya sağdakı **Data** panelində) sütuna sağ klik → **Hide in report view**. Sütun modeldə qalır, əlaqələr və ölçülər işləməyə davam edir. Bir neçə sütunu birlikdə seçmək üçün **Ctrl + klik**.

| Cədvəl | Gizlət |
|---|---|
| Satislar | `Mağaza kodu`, `Məhsul kodu`, `Satış tarixi` (açar sütunlar — vizualda kataloqun sütunlarını işlət) |
| Satislar | `İnvoys nömrəsi`, `Sənəd nömrəsi`, `Müştəri kodu` |
| Satislar | `Brutto satış`, `Endirim`, `Xalis satış`, `Miqdar`, `Maya dəyəri` (əvəzinə ölçülər var) |
| Tarix | `Ay nömrəsi`, `Həftənin günü nömrəsi` (yalnız sıralama üçündür) |

**Görünən qalır:** `Satislar[Ödəmə tipi]`, `[Ödəmə tip əsas]`, `[Qaytarma?]`; bütün `Magazalar` və `Mehsullar` sütunları və `Kateqoriya iyerarxiyası`; `Tarix`-in qalan sütunları.

> Bölmə 5-dəki "sürətli yoxlama" kartlarını hələ silməmisənsə, indi sil — gizli sütunlar vizualda xəbərdarlıq ikonu göstərəcək.

---

## 10. `_Ölçülər` cədvəli və 31 ölçü

### 10.1. Boş "qovluq" cədvəli
☐ **Home → Enter data**. Heç nə yazma. Aşağıda **Name**: `_Ölçülər` → **Load**.
☐ İlk ölçünü yaratdıqdan sonra (10.2) `_Ölçülər`-dəki boş `Column1` sütununa sağ klik → **Delete from model** (və ya **Hide in report view**). Cədvəl kalkulyator ikonu ilə siyahının ən yuxarısına keçir.

### 10.2. Ölçü əlavə etmək
1. Sağda **Data** panelində `_Ölçülər` cədvəlini seç.
2. **Home → New measure** (və ya **Table tools → New measure**). Yuxarıda formula çubuğu açılır, içində `Measure = ` yazılıb.
3. Onu sil, aşağıdakı kod blokunu **tam** yapışdır → **Enter**. Ölçünün adı `=` işarəsindən əvvəlki hissədir.
4. **Format:** ölçü seçili ikən lentdə **Measure tools → Format** açılan siyahısı → **Custom** seç → yanındakı sahəyə kod blokunun altında yazılan format mətnini yapışdır (məs. `#,0.00 "AZN"`). Siyahıda **Custom** yoxdursa: **Model view** → ölçünü seç → sağda **Properties → Formatting → Format = Custom → Custom format**.
5. Ölçü səhv cədvəldə yaranıbsa: ölçünü seç → **Measure tools → Home table → `_Ölçülər`**.
6. (İstəyə görə) **Model view** → ölçünü seç → **Properties → Display folder** → qrup adını yaz (aşağıdakı başlıqlardakı kimi: `1 Əsas`, `2 Zaman` ...).

**Ölçüləri 1 → 31 sırası ilə yarat.** Sonrakı ölçülər əvvəlkilərə istinad edir (`[Ümumi satış]` kimi). Mötərizədə `03: 5.N` = həmin ölçünün `03_model_ve_dax.md`-dəki nömrəsi (orada hər ölçünün ətraflı izahı var).

### 10.3. 31 ölçünün kodu

**Qrup 1 — Əsas (`1 Əsas`)**

**1. Ümumi satış** (məcburi; 03: 5.1) — format `#,0.00 "AZN"`
```dax
Ümumi satış = SUM ( Satislar[Xalis satış] )
```

**2. Satılan miqdar** (məcburi; 03: 5.2) — format `#,0`
```dax
Satılan miqdar = SUM ( Satislar[Miqdar] )
```

**3. Əməliyyat sayı** (məcburi; 03: 5.3) — format `#,0`
```dax
Əməliyyat sayı = COUNTROWS ( Satislar )
```

**4. Çek sayı** (03: 5.4) — format `#,0`
```dax
Çek sayı =
CALCULATE (
    DISTINCTCOUNT ( Satislar[Sənəd nömrəsi] ),
    Satislar[Qaytarma?] = "Xeyr"
)
```

**5. Satış (qaytarmasız)** (03: 5.5) — format `#,0.00 "AZN"`
```dax
Satış (qaytarmasız) = CALCULATE ( [Ümumi satış], Satislar[Qaytarma?] = "Xeyr" )
```

**6. Orta çek** (məcburi, `VAR / RETURN`; 03: 5.6) — format `#,0.00 "AZN"`
```dax
Orta çek =
VAR SatisMeblegi = [Satış (qaytarmasız)]
VAR Cekler = [Çek sayı]
RETURN
    DIVIDE ( SatisMeblegi, Cekler )
```

**7. Orta çek (sətir üzrə)** (tapşırığın hərfi düsturu; 03: 5.7) — format `#,0.00 "AZN"`
```dax
Orta çek (sətir üzrə) = DIVIDE ( [Ümumi satış], [Əməliyyat sayı] )
```

**Qrup 2 — Zaman (`2 Zaman`)** — yalnız bölmə 6.3 (Mark as date table) edildikdən sonra etibarlı işləyir.

**8. Keçən ilin satışı** (məcburi; 03: 5.8) — format `#,0.00 "AZN"`
```dax
Keçən ilin satışı = CALCULATE ( [Ümumi satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )
```

**9. YoY artım %** (məcburi, `VAR / RETURN`; 03: 5.9) — format `0.0%`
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

**10. Satış MTD** (məcburi; 03: 5.10) — format `#,0.00 "AZN"`
```dax
Satış MTD = TOTALMTD ( [Ümumi satış], Tarix[Date] )
```

**11. Satış YTD** (məcburi; 03: 5.11) — format `#,0.00 "AZN"`
```dax
Satış YTD = TOTALYTD ( [Ümumi satış], Tarix[Date] )
```

**12. Keçən ayın satışı** (03: 5.12) — format `#,0.00 "AZN"`
```dax
Keçən ayın satışı = CALCULATE ( [Ümumi satış], DATEADD ( Tarix[Date], -1, MONTH ) )
```

**13. MoM artım %** (`VAR / RETURN`; 03: 5.13) — format `0.0%`
```dax
MoM artım % =
VAR BuAy = [Ümumi satış]
VAR KecenAy = [Keçən ayın satışı]
RETURN
    IF ( HASONEVALUE ( Tarix[İl-Ay] ), DIVIDE ( BuAy - KecenAy, KecenAy ) )
```

**Qrup 3 — Pay və reytinq (`3 Pay və reytinq`)**

**14. Pay %** (məcburi; 03: 5.14) — format `0.0%`
```dax
Pay % =
DIVIDE (
    [Ümumi satış],
    CALCULATE ( [Ümumi satış], ALLSELECTED ( Magazalar ), ALLSELECTED ( Mehsullar ) )
)
```

**15. Mağaza reytinqi** (03: 5.15) — format `0`
```dax
Mağaza reytinqi =
IF (
    HASONEVALUE ( Magazalar[Mağaza adı] ),
    RANKX ( ALLSELECTED ( Magazalar[Mağaza adı] ), [Ümumi satış] )
)
```

**16. Top 10 brend satışı** (`VAR / RETURN`; 03: 5.16) — format `#,0.00 "AZN"`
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

**17. Top 10 brend payı %** (5-ci sual; 03: 5.17) — format `0.0%`
```dax
Top 10 brend payı % = DIVIDE ( [Top 10 brend satışı], [Ümumi satış] )
```

**Qrup 4 — Endirim, qaytarma, mənfəət (`4 Endirim, qaytarma, mənfəət`)**

**18. Brutto satış** (03: 5.18) — format `#,0.00 "AZN"`
```dax
Brutto satış = SUM ( Satislar[Brutto satış] )
```

**19. Endirim məbləği** (03: 5.19) — format `#,0.00 "AZN"`
```dax
Endirim məbləği = SUM ( Satislar[Endirim] )
```

**20. Endirim faizi** (03: 5.20) — format `0.0%`
```dax
Endirim faizi = DIVIDE ( [Endirim məbləği], [Brutto satış] )
```

**21. Qaytarma məbləği** (03: 5.21) — format `#,0.00 "AZN"`
```dax
Qaytarma məbləği = CALCULATE ( [Ümumi satış], Satislar[Qaytarma?] = "Bəli" )
```

**22. Qaytarma faizi** (`VAR / RETURN`; 03: 5.22) — format `0.0%`
```dax
Qaytarma faizi =
VAR Qaytarilan = - [Qaytarma məbləği]
VAR Satilan = [Satış (qaytarmasız)]
RETURN
    DIVIDE ( Qaytarilan, Satilan )
```

**23. Mənfəət** (təxmini — dashboard-da işlədilmir; 03: 5.23) — format `#,0.00 "AZN"`
```dax
Mənfəət = [Ümumi satış] - SUM ( Satislar[Maya dəyəri] )
```

**24. Marja %** (təxmini — dashboard-da işlədilmir; 03: 5.24) — format `0.0%`
```dax
Marja % = DIVIDE ( [Mənfəət], [Ümumi satış] )
```
> 23 və 24 niyə işlədilmir: 85 235 satış sətrində `Maya dəyəri = 0`-dır, belə satış bütün məbləği ilə "mənfəət" sayılır. Ölçülər modeldə qalır, amma rəqəmlər etibarlı deyil.

**Qrup 5 — Mağaza və yoxlama (`5 Mağaza və yoxlama`)**

**25. Aktiv mağaza sayı** (03: 5.25) — format `#,0`
```dax
Aktiv mağaza sayı = DISTINCTCOUNT ( Satislar[Mağaza kodu] )
```

**26. Mağaza başına orta satış** (03: 5.26) — format `#,0.00 "AZN"`
```dax
Mağaza başına orta satış = DIVIDE ( [Ümumi satış], [Aktiv mağaza sayı] )
```

**27. Bağlanmayan sətir** (6-cı sual, `VAR / RETURN`; 03: 5.27) — format `#,0`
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

**28. Bağlanmayan məbləğ** (6-cı sual; 03: 5.28) — format `#,0.00 "AZN"`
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

**Qrup 6 — Dashboard üçün yeni (`6 Dashboard`)** — `04_dashboard_plani.md`, bölmə 0.1

**29. Mağaza-gün sayı** — format `#,0`
```dax
Mağaza-gün sayı =
COUNTROWS (
    SUMMARIZE ( Satislar, Satislar[Mağaza kodu], Satislar[Satış tarixi] )
)
```

**30. Mağaza-gün başına satış** — format `#,0 "AZN"`
```dax
Mağaza-gün başına satış = DIVIDE ( [Ümumi satış], [Mağaza-gün sayı] )
```

**31. Şirkətdə pay %** — format `0.0%`
```dax
Şirkətdə pay % =
DIVIDE (
    [Ümumi satış],
    CALCULATE ( [Ümumi satış], ALL ( Magazalar ), ALL ( Mehsullar ) )
)
```

### 10.4. Formatlar və filtrsiz kart yoxlaması
Boş səhifəyə **Card** qoy, ölçünü kartın **Fields** sahəsinə at, **heç bir filtr/slicer seçmə**. Kartda qısaltma (`371.14M`) varsa: **Format visual → Visual → Callout value → Display units = None**. Bir kartı **Ctrl+C / Ctrl+V** ilə çoxaldıb ölçünü dəyişmək daha tezdir.

| # | Ölçü | Format | Kartda gözlənilən (filtrsiz) |
|---|---|---|---|
| 1 | Ümumi satış | `#,0.00 "AZN"` | **371 141 404,62 AZN** |
| 2 | Satılan miqdar | `#,0` | **1 079 516** |
| 3 | Əməliyyat sayı | `#,0` | **1 128 636** |
| 4 | Çek sayı | `#,0` | **672 495** |
| 5 | Satış (qaytarmasız) | `#,0.00 "AZN"` | **386 339 603,52 AZN** |
| 6 | Orta çek | `#,0.00 "AZN"` | **574,49 AZN** |
| 7 | Orta çek (sətir üzrə) | `#,0.00 "AZN"` | **328,84 AZN** |
| 8 | Keçən ilin satışı | `#,0.00 "AZN"` | 168 881 853,00 AZN\* |
| 9 | YoY artım % | `0.0%` | **boş** (düzdür). İl = 2025 → **19,8%** |
| 10 | Satış MTD | `#,0.00 "AZN"` | 22 313 055,62 AZN\* (2025 Dekabr) |
| 11 | Satış YTD | `#,0.00 "AZN"` | 202 259 551,62 AZN\* (bütün 2025) |
| 12 | Keçən ayın satışı | `#,0.00 "AZN"` | 348 828 349,00 AZN\* (kartda mənasızdır) |
| 13 | MoM artım % | `0.0%` | **boş** (düzdür) |
| 14 | Pay % | `0.0%` | **100,0%** |
| 15 | Mağaza reytinqi | `0` | **boş** (düzdür) |
| 16 | Top 10 brend satışı | `#,0.00 "AZN"` | **297 387 350,56 AZN** |
| 17 | Top 10 brend payı % | `0.0%` | **80,1%** |
| 18 | Brutto satış | `#,0.00 "AZN"` | **403 609 132,00 AZN** |
| 19 | Endirim məbləği | `#,0.00 "AZN"` | **32 467 727,38 AZN** |
| 20 | Endirim faizi | `0.0%` | **8,0%** |
| 21 | Qaytarma məbləği | `#,0.00 "AZN"` | **−15 198 198,90 AZN** |
| 22 | Qaytarma faizi | `0.0%` | **3,9%** |
| 23 | Mənfəət | `#,0.00 "AZN"` | 93 994 227,25 AZN (təxmini) |
| 24 | Marja % | `0.0%` | 25,3% (təxmini) |
| 25 | Aktiv mağaza sayı | `#,0` | **35** |
| 26 | Mağaza başına orta satış | `#,0.00 "AZN"` | **10 604 040,13 AZN** |
| 27 | Bağlanmayan sətir | `#,0` | **2** |
| 28 | Bağlanmayan məbləğ | `#,0.00 "AZN"` | **69,00 AZN** |
| 29 | Mağaza-gün sayı | `#,0` | **16 470** |
| 30 | Mağaza-gün başına satış | `#,0 "AZN"` | **22 534 AZN** |
| 31 | Şirkətdə pay % | `0.0%` | **100,0%** (Nərimanov üçün 20,2%) |

\* Filtrsiz kartdakı zaman ölçüləri yalnız yoxlama üçündür: `Keçən ilin satışı` = 2024-ün cəmi, `Satış MTD`/`YTD` son tarixi (2025-12-31) götürür. Dashboard-da bu ölçülər il/ay seçimi ilə işlədilir. İzah: `03_model_ve_dax.md`, bölmə 6.

> `Bağlanmayan sətir` və `Bağlanmayan məbləğ` 1,1 milyon sətri tək-tək yoxlayır. Kart bir neçə saniyə "fırlana" bilər, normaldır.

### 10.5. Kəsiklər üzrə yoxlama (Table vizualı)
**Table** vizualı qur (Visualizations → **Table**), **Columns** sahəsinə əvvəl sütunu, sonra ölçüləri at.

**İllər üzrə** — `Tarix[İl]` + ölçülər:

| Ölçü | 2024 | 2025 | Cəm sətri |
|---|---|---|---|
| Ümumi satış | 168 881 853,00 | 202 259 551,62 | 371 141 404,62 |
| Əməliyyat sayı | 521 177 | 607 459 | 1 128 636 |
| Çek sayı | 311 595 | 360 900 | 672 495 |
| Orta çek | 565,32 | 582,40 | 574,49 |
| Keçən ilin satışı | *(boş)* | 168 881 853,00 | 168 881 853,00 |
| YoY artım % | *(boş)* | **19,8%** | *(boş)* |
| Endirim faizi | 7,1% | 8,8% | 8,0% |
| Aktiv mağaza sayı | 31 | 35 | 35 |
| Mağaza-gün sayı | 7 029 | 9 441 | 16 470 |
| Mağaza-gün başına satış | 24 026 | 21 423 | 22 534 |

**Aylar üzrə (seçmə)** — `Tarix[İl-Ay]` + `[Ümumi satış]`, `[MoM artım %]`, `[YoY artım %]`, `[Satış YTD]`:

| İl-Ay | Ümumi satış | MoM % | YoY % | Satış YTD |
|---|---|---|---|---|
| 2024-04 | 5 050 089,00 | −71,6% | *(boş)* | 53 033 383,00 |
| 2024-07 | 6 190 383,00 | −45,8% | *(boş)* | 88 735 625,00 |
| 2025-04 | 13 837 847,00 | −26,8% | +174,0% | 56 773 130,00 |
| 2025-11 | 22 843 247,00 | +22,9% | +41,7% | 179 946 496,00 |
| 2025-12 | 22 313 055,62 | −2,3% | +72,4% | 202 259 551,62 |

Bütün 24 ay: `03_model_ve_dax.md`, bölmə 7.2.

**Mağazalar** — `Magazalar[Mağaza adı]` + `[Mağaza reytinqi]`, `[Ümumi satış]`, `[Pay %]`:

| Reytinq | Mağaza | Ümumi satış | Pay % |
|---|---|---|---|
| 1 | Nərimanov Mağazası | 75 037 967,12 | 20,2% |
| 2 | Azadlıq Mağazası | 65 890 181,45 | 17,8% |
| 3 | İnşaatçılar Mağazası | 41 875 100,02 | 11,3% |
| 4 | Online Satış Mağazası | 29 943 142,85 | 8,1% |
| 5 | Əhmədli Mağazası | 20 218 765,15 | 5,4% |
| 35 | Ekspress Arazmarket Tbilisi | 45 005,00 | 0,0% |

**Format** — `Magazalar[Format]`: Standart 340 708 456,77 (91,8%) · Onlayn 29 943 142,85 (8,1%) · Ekspress 489 805,00 (0,1%).

**Kateqoriya 1** — `Mehsullar[Kateqoriya 1]`: PHONES AND GADGETS 131 963 299,52 (35,6%) · HOME APPLIANCES 108 620 140,11 (29,3%) · TV AND AV 50 303 679,85 (13,6%) · SMALL HOME APPLIANCES 38 010 793,72 (10,2%) · IT 21 140 697,75 (5,7%) · SERVICE SALES 7 428 763,95 (2,0%) · HOME CATEGORY 5 842 814,85 (1,6%) · ACCESSORIES 5 213 586,77 (1,4%) · GAMING AND ENTERTAINMENT 2 617 559,10 (0,7%) · **(Blank) 69,00** (bu, 6-cı sualın 2 sətridir — normaldır).

**Ödəmə növü** — `Satislar[Ödəmə tip əsas]`: Kredit 220 193 575,00 · Nağd 152 033 265,72 · Naməlum −1 085 436,10 AZN.

Yoxlamadan sonra bu yoxlama səhifəsini sil (səhifə sekmesinə sağ klik → **Delete page**) və ya saxla, amma sonda gizlət.

---

## 11. Dashboard səhifələri

Plan və izah: `04_dashboard_plani.md`. Burada yalnız "hansı vizual, hansı sahə hara" yazılıb.

### 11.0. Vizual qoymağın ümumi qaydası
1. Səhifədə boş yerə klik (heç bir vizual seçili olmasın).
2. Sağda **Visualizations** panelində vizualın ikonuna bas (məs. **Clustered bar chart**). Səhifədə boş çərçivə yaranır.
3. **Data** panelindən sahəni (sütun və ya ölçü) panelin aşağısındakı "quyulara" sürüklə: **X-axis**, **Y-axis**, **Legend**, **Values**, **Tooltips** və s.
4. Başlıq: vizual seçili ikən **Format visual** (fırça ikonu) → **General → Title → Text** → nə göstərdiyini və vahidi yaz (məs. "Mağaza üzrə ümumi satış (AZN)").
5. Sıralama: vizualın sağ yuxarısındakı **⋯ → Sort axis → [ölçü]** → **Sort descending**.
6. Hər vizualı qurandan sonra cədvəldəki **yoxlama rəqəmini** müqayisə et.

### 11.1. Tema və səhifə fonu (bir dəfə)
☐ **View → Themes → Customize current theme** → **Name and colors**: Color 1 = `#2E6F9E` (mavi, əsas), Color 2 = `#B0B0B0` (boz), Color 3 = `#5D6D7E`, Color 4 = `#7FB3D5`, Color 5 = `#E67E22` → **Apply**.
☐ Səhifədə boş yerə klik → **Format page → Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.
Qırmızı (`#C0392B`) yalnız "pis/diqqət" üçün, yaşıl (`#27864A`) yalnız "yaxşı" üçün işlədilir.

### 11.2. Slicer-lər (filtr düymələri) — Səhifə 1-in solunda
**Slicer** = kliklə filtr seçilən vizual. Səhifə 1-də qur, sonra **Duplicate page** ilə digər səhifələrə köçəcək.

| # | Slicer | Sahə | Stil (**Format visual → Visual → Slicer settings → Options → Style**) |
|---|---|---|---|
| 1 | İl | `Tarix[İl]` | Tile |
| 2 | Ay | `Tarix[Ay]` | Dropdown |
| 3 | Şəhər | `Magazalar[Şəhər]` | Dropdown |
| 4 | Kateqoriya | `Mehsullar[Kateqoriya 1]` | Dropdown |

☐ Hər slicer: **Visualizations → Slicer** → **Field**-ə sahəni at → stili seç → **Slicer settings → Selection → Show "Select all" option = On**.
☐ Dördünü sol sütunda bu sıra ilə alt-alta düz.

### 11.3. Səhifə 1 — Ümumi baxış ("Şirkət necə işləyir?")
☐ Səhifə sekmesinə (aşağıda `Page 1`) iki klik → ad: `Ümumi baxış`. Yuxarıya başlıq: **Insert → Text box** → "Elektronika şəbəkəsi — ümumi baxış, 2024–2025".

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 5 KPI | 5 **Card** (və ya bir **Card (new)**) | Fields: `[Ümumi satış]`, `[Satılan miqdar]`, `[Orta çek]`, `[YoY artım %]`, `[Çek sayı]` | 371,14 mln AZN · 1 079 516 · 574,49 AZN · *(boş)*; İl = 2025 → **19,8%** · 672 495 |
| Aylıq satış trendi | **Line chart** | X-axis: `Tarix[Ay]`; Y-axis: `[Ümumi satış]`; Legend: `Tarix[İl]` | 2024 Aprel 5 050 089 · 2024 İyul 6 190 383 · 2025 Noyabr 22 843 247 AZN |
| Kateqoriya bölgüsü | **Clustered bar chart**, azalan | Y-axis: `Mehsullar[Kateqoriya 1]`; X-axis: `[Ümumi satış]`; Tooltips: `[Pay %]` | PHONES AND GADGETS 131,96 mln (35,6%) · HOME APPLIANCES 108,62 mln (29,3%) |
| Ödəmə növü | **Clustered bar chart**, azalan | Y-axis: `Satislar[Ödəmə tip əsas]`; X-axis: `[Ümumi satış]`; Tooltips: `[Pay %]`, `[Orta çek]` | Kredit 220 193 575 · Nağd 152 033 266 · Naməlum −1 085 436 AZN |
| Xəbərdarlıq | **Text box** | "Diqqət: 2024-ün bəzi aylarında (Aprel, İyul, İyun, Noyabr, Dekabr) və 2025 Yanvarda mağazaların datası natamamdır. Bax: Data keyfiyyəti səhifəsi." | — |

Qeydlər:
- Kartlarda qısaltma: **Format visual → Callout value → Display units = Millions** (`371,14 mln`), miqdar və say üçün **None**.
- Trend xəttinin rəngi: **Format visual → Lines → Colors**: 2024 = `#B0B0B0`, 2025 = `#2E6F9E`. **Y-axis → Range → Minimum = 0**.
- Ay oxu Yanvar → Dekabr sırası ilə olmalıdır (bölmə 6.2). Deyilsə: **⋯ → Sort axis → Ay → Sort ascending**.
- `Naməlum` ödəmə növü mənfidir (boş ödəmə tipli sətirlərin çoxu qaytarmadır). Normaldır.

### 11.4. Səhifə 2 — Mağazalar ("Hansı mağaza və şəhər yaxşı/pis işləyir?")
☐ `Ümumi baxış` sekmesinə sağ klik → **Duplicate page** → yeni səhifənin adı: `Mağazalar`. Slicer-lər, başlıq, fon qalır; köhnə vizualları sil (seç → **Delete**). Başlığı dəyiş.
☐ Əlavə slicer: **Format** — `Magazalar[Format]`, Tile (yalnız bu səhifədə).

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 3 KPI | 3 **Card** | `[Aktiv mağaza sayı]`, `[Mağaza başına orta satış]`, `[Mağaza-gün başına satış]` | 35 · 10 604 040,13 AZN · 22 534 AZN |
| Mağaza reytinqi | **Clustered bar chart**, azalan | Y-axis: `Magazalar[Mağaza adı]`; X-axis: `[Ümumi satış]` (tooltip: 11.8) | Nərimanov 75,04 mln · Azadlıq 65,89 · İnşaatçılar 41,88 · Online 29,94 · Əhmədli 20,22 mln AZN |
| Şəhər xəritəsi | **Map** | Location: `Magazalar[Şəhər]`; Bubble size: `[Ümumi satış]`; Tooltips: `[Pay %]`, `[Aktiv mağaza sayı]` | Bakı 253,86 mln AZN (68,4%) · Sumqayıt 3,8% · Gəncə 3,3% |
| Format müqayisəsi | **Clustered bar chart** | Y-axis: `Magazalar[Format]`; X-axis: `[Mağaza-gün başına satış]` | Onlayn 41 018 · Standart 22 399 · Ekspress 926 AZN |
| Format cədvəli | **Table** | Columns: `Magazalar[Format]`, `[Aktiv mağaza sayı]`, `[Ümumi satış]`, `[Pay %]`, `[Orta çek]`, `[Çek sayı]`, `[Mağaza-gün başına satış]` | Standart: 28 · 340 708 456,77 · 91,8%; Ekspress: 6 · 489 805,00 · 0,1% |
| Mağaza cədvəli | **Table** | Columns: `[Mağaza reytinqi]`, `Magazalar[Mağaza adı]`, `Magazalar[Şəhər]`, `Magazalar[Format]`, `[Ümumi satış]`, `[Pay %]`, `[Orta çek]`, `[Mağaza-gün başına satış]` | Nərimanov: 1 · 20,2% |

**Xəritəni qurmaq:**
☐ Bölmə 1-dəki **Map and filled map visuals** ayarı edilib? (Edilməyibsə, Map vizualı boz qalır.)
☐ **Data** panelində `Magazalar[Şəhər]` sütununu seç → **Column tools → Data category = City**. Sütunun yanında qlobus ikonu çıxır.
☐ Map vizualını seç → **Filters** panelində (vizualın sağında) `Şəhər` → **Basic filtering** → `Onlayn` və `Naməlum` işarəsini götür (onların xəritədə yeri yoxdur).
☐ **Yoxla:** bütün dairələr Azərbaycanda olmalıdır. İnternet bağlantısı lazımdır.
☐ **Bir şəhər başqa ölkəyə düşsə** (məs. `Quba`, `Şəki`, `Bərdə`), iki ehtiyat yol var:
   1. Map-i sil, yerinə **Clustered bar chart** qoy: Y-axis `Magazalar[Şəhər]`, X-axis `[Ümumi satış]`, azalan. Tapşırığın "şəhərlərə görə bölgü" şərti yenə ödənir.
   2. **Transform data** → `Magazalar` sorğusu → **Add Column → Custom Column** → New column name: `Yer`, formula: `[Şəhər] & ", Azerbaijan"` → OK. Applied Steps-də yeni addıma sağ klik → **Rename** → `Yer sütunu əlavə et` (addım adları Azərbaycanca olmalıdır). **Close & Apply**. Sonra `Magazalar[Yer]` → **Data category = Place**, Map-də Location = `Yer`.

Digər qeydlər:
- Format bar-ında Ekspress-i qırmızı et: vizualı seç → **Format visual → Bars → Colors** → `Ekspress` = `#C0392B`.
- Mağaza cədvəlində data bar: **Format visual → Cell elements** → Series = `Ümumi satış` → **Data bars = On**.
- Cədvəlin altına mətn: "Mağazaya sağ klik → Drill through → Mağaza detalı". Format bar-ının altına: "Onlayn rəqəmi 2024-ün natamam data aylarında şişib."

### 11.5. Səhifə 3 — Məhsullar ("Nə satılır?")
☐ `Ümumi baxış` sekmesinə sağ klik → **Duplicate page** → ad: `Məhsullar`. Köhnə vizualları sil.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (filtrsiz) |
|---|---|---|---|
| 3 KPI | 3 **Card** | `[Top 10 brend payı %]`, `[Satılan miqdar]`, `[Endirim faizi]` | 80,1% · 1 079 516 · 8,0% |
| Kateqoriya drill-down | **Clustered bar chart**, azalan | Y-axis: `Mehsullar` → `Kateqoriya iyerarxiyası` (bütöv iyerarxiyanı at); X-axis: `[Ümumi satış]` | Yuxarı səviyyə: PHONES AND GADGETS 131,96 mln ... GAMING AND ENTERTAINMENT 2,62 mln; `(Blank)` 69 AZN |
| Top 10 brend | **Clustered bar chart**, azalan | Y-axis: `Mehsullar[Brend]`; X-axis: `[Ümumi satış]`; Filters: aşağıya bax | SAMSUNG 122,58 mln · BOSCH 37,87 · LG 31,40 · APPLE 30,57 · XIAOMI 29,69 · ... · LENOVO 5,91 mln AZN |
| Top 10 məhsul | **Table** | Columns: `Mehsullar[Məhsul kodu]`, `Mehsullar[Brend]`, `Mehsullar[Kateqoriya 3]`, `[Ümumi satış]`, `[Satılan miqdar]`; Filters: Top N = 10 | 1-ci: `A515 64GB BLACK`, SAMSUNG, 3 109 851,00 AZN, 4 741 ədəd |
| Kateqoriya × ay | **Matrix** | Rows: `Kateqoriya iyerarxiyası`; Columns: `Tarix[İl]`, sonra `Tarix[Ay]`; Values: `[Ümumi satış]` | İl səviyyəsində: PHONES 2024 59 548 221,00 / 2025 72 415 078,52; IT 2024 10 891 207,00 / 2025 10 249 490,75 |

**Top N filtri (Top 10 brend və Top 10 məhsul üçün):**
☐ Vizualı seç → **Filters** paneli → `Brend` (və ya `Məhsul kodu`) kartını aç → **Filter type = Top N** → **Show items: Top** `10` → **By value** sahəsinə `[Ümumi satış]` ölçüsünü sürüklə → **Apply filter**.
☐ Brend vizualında əlavə: eyni `Brend` sahəsini Filters panelinə bir də at → **Basic filtering** → **Select all** → `Brendsiz`-in işarəsini götür. (`Brendsiz` real brend deyil, amma 8-ci yerdədir.)

**Drill-down necə işləyir:** vizualın üstündəki oxlardan **tək aşağı ox** (Drill down rejimi) düyməsini aç → `PHONES AND GADGETS` bar-ına bas → onun Kateqoriya 2-ləri açılır → yenə bas → Kateqoriya 3 → Brend. **Yuxarı ox** = bir səviyyə geri.

**Matrix rəngi:** **Format visual → Cell elements → Background color = On → fx → Gradient**: Minimum `#FFFFFF`, Maximum `#2E6F9E`. **Row subtotals** və **Column subtotals** açıq qalsın. İllərin içində ayları açmaq üçün matrisin üstündəki **Expand all down one level** (ikiqat aşağı ox) düyməsi.

### 11.6. Səhifə 4 — Data keyfiyyəti ("Dataya nə qədər etibar etmək olar?")
☐ `Ümumi baxış` → **Duplicate page** → ad: `Data keyfiyyəti`. Köhnə vizualları sil.

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama |
|---|---|---|---|
| 2 kart (6-cı sual) | 2 **Card** | `[Bağlanmayan sətir]`, `[Bağlanmayan məbləğ]` | **2** · **69,00 AZN** |
| Gündə satış yazan mağaza | **Line chart** | X-axis: `Tarix[Date]`; Y-axis: `[Aktiv mağaza sayı]` | 2024-03-28 = 22; 2024-03-29 ... 2024-04-26 = 2–4; 2024-04-27 = 22 |
| Mağaza × ay örtüyü | **Matrix** | Rows: `Magazalar[Mağaza adı]`; Columns: `Tarix[İl-Ay]`; Values: `[Mağaza-gün sayı]` | Sütun cəmi: 2024-04 = **162**, 2024-07 = **364**, 2025-04 = **789**; ümumi cəm **16 470** |
| İzah | **Text box** | "Hər gün satış yazan mağaza sayı 29.03–26.04.2024 arası 22-dən 2–4-ə düşüb. Datası hər iki ildə tam olan 4 ayda (Fev, May, Sen, Okt) satış 2024: 64,85 mln, 2025: 64,34 mln AZN (−0,8%)." | — |

Qeydlər:
- Line chart-da X oxu `Tarix[Date]` iyerarxiya kimi (İl → Rüb → Ay → Gün) açılsa: **X-axis** sahəsində `Date`-in yanındakı oxa bas → **Date** seç (**Date Hierarchy** yox). Bölmə 1-də Auto date/time söndürülübsə, bu problem olmur.
- Matrix rəngi: **Background color → fx → Gradient**: Minimum `#C0392B`, Center `#FFFFFF`, Maximum `#2E6F9E`.

### 11.7. Səhifə 5 — Mağaza detalı (drill-through)
**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin mağaza üçün** açılır.

☐ Yeni səhifə (aşağıda **+**) → ad: `Mağaza detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelinin aşağısında **Drill through** sahəsinə `Magazalar[Mağaza adı]` sürüklə.
☐ **Keep all filters = On** (İl/Şəhər/Kateqoriya seçimi də ötürülür).

| Vizual | Power BI vizualı | Hansı sahə hara | Yoxlama (Nərimanov Mağazası, filtrsiz) |
|---|---|---|---|
| Ad, şəhər, format | 3 **Card** | `Magazalar[Mağaza adı]`, `Magazalar[Şəhər]`, `Magazalar[Format]` (Fields-də açılan oxdan **First** seç) | Nərimanov Mağazası · Bakı · Standart |
| 6 KPI | 6 **Card** | `[Ümumi satış]`, `[Şirkətdə pay %]`, `[Orta çek]`, `[Çek sayı]`, `[Qaytarma faizi]`, `[Mağaza-gün başına satış]` | 75 037 967,12 AZN · 20,2% · 574,49 AZN · 136 475 · 4,3% · 109 067 AZN |
| Aylıq trend | **Line chart** | X-axis: `Tarix[İl-Ay]`; Y-axis: `[Ümumi satış]` | İl cəmi: 2024 — 33 395 495,00; 2025 — 41 642 472,12 AZN |
| Kateqoriya bölgüsü | **Clustered bar chart**, azalan | Y-axis: `Mehsullar[Kateqoriya 1]`; X-axis: `[Ümumi satış]` | PHONES AND GADGETS 31,7% · HOME APPLIANCES 27,1% · TV AND AV 14,0% |
| Top 5 brend | **Clustered bar chart**, azalan | Y-axis: `Mehsullar[Brend]`; X-axis: `[Ümumi satış]`; Filters: Top N = 5 by `[Ümumi satış]` | SAMSUNG 20 833 440,35 · BOSCH 9 325 428,27 · APPLE 7 600 632,75 AZN |

☐ **`[Pay %]` və `[Mağaza reytinqi]`-ni bu səhifədə işlətmə:** ekranda bir mağaza olduğu üçün 100% və 1 göstərəcəklər. Əvəzinə `[Şirkətdə pay %]`.
☐ Yuxarı solda geri düyməsi (←) avtomatik çıxır. Çıxmasa: **Insert → Buttons → Back**.
☐ Səhifə sekmesinə sağ klik → **Hide page** (naviqatorda görünməsin, drill-through yenə işləyir).
☐ **Yoxla:** Səhifə 2-də Mağaza cədvəlində (və ya reytinq bar-ında) `Nərimanov Mağazası`-na sağ klik → **Drill through → Mağaza detalı** → yuxarıdakı rəqəmlər. Geri qayıtmaq üçün ← düyməsinə **Ctrl + klik**.
☐ Nərimanovun orta çeki (574,49 AZN) şirkətin orta çeki ilə təsadüfən eynidir (dəqiq: 574,488 və 574,487). Səhv deyil.

### 11.8. Səhifə 6 — Mağaza tooltip (gizli)
**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik pəncərə.

☐ Yeni səhifə → ad: `Mağaza tooltip`.
☐ Boş yerə klik → **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip** (kiçik ölçü).
☐ 4 kiçik **Card**: `[Ümumi satış]`, `[Şirkətdə pay %]`, `[Orta çek]`, `[Mağaza-gün başına satış]` (kiçik şrift, **Category label = On**).
☐ Mini **Line chart**: X-axis `Tarix[İl-Ay]`, Y-axis `[Ümumi satış]` (başlıqsız).
☐ Səhifə 2-də **Mağaza reytinqi** bar-ını seç → **Format visual → General → Tooltips → Type = Report page → Page = Mağaza tooltip**. Eynisini **Xəritə** üçün et.
☐ `Mağaza tooltip` sekmesinə sağ klik → **Hide page**.
☐ **Yoxla:** `Nərimanov Mağazası` bar-ının üstünə gəl → 75 037 967,12 AZN · 20,2% · 574,49 AZN · 109 067 AZN. Xəritədə Bakının üstünə gəl → `[Şirkətdə pay %]` = 68,4%.

### 11.9. Sinxron slicer-lər
**Sinxron slicer** = bir səhifədə seçim edəndə digər səhifələrdə də eyni seçim olur.
☐ Səhifə 1-də `İl` slicer-ini seç → **View → Sync slicers**. Sağda panel açılır, hər səhifə üçün iki sütun var: **sinxron** (iki oxlu dairə ikonu) və **görünən** (göz ikonu).
☐ `Ümumi baxış`, `Mağazalar`, `Məhsullar`, `Data keyfiyyəti` üçün **hər ikisini** işarələ. `Mağaza detalı` və `Mağaza tooltip` üçün **yalnız sinxron** (filtr işləsin, slicer görünməsin).
☐ Eynisini `Ay`, `Şəhər`, `Kateqoriya` slicer-ləri üçün et.
(Duplicate page ilə köçürülmüş slicer-lər artıq hər səhifədədir. Power BI "eyni slicer-i sinxronlaşdıraq?" soruşsa → **Sync**.)
☐ `Format` slicer-i yalnız `Mağazalar`-dadır, sinxron lazım deyil.
☐ **Yoxla:** Səhifə 1-də Şəhər = `Gəncə` seç → Səhifə 2-yə keç → slicer-də də `Gəncə` seçilib, xəritədə yalnız Gəncə. Sonra seçimi təmizlə (slicer-in sağ yuxarısında silgi ikonu).

### 11.10. Naviqasiya düymələri
☐ Səhifə 1-də **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr yaranır (gizli səhifələr düşmür).
☐ Düymə rəngi: **Format → Style → Fill**: State = Selected → `#2E6F9E`, State = Default → `#B0B0B0`.
☐ Düyməni yuxarı sağa çək. **Ctrl+C** → digər 3 əsas səhifədə **Ctrl+V** (eyni yerə yapışır).
☐ Power BI Desktop-da düyməyə **Ctrl + klik** ilə basılır.

### 11.11. "Nə etməli" qutusu (tövsiyələr)
☐ Səhifə 4-ün (və ya 1-in) aşağısına **Insert → Text box**:
1. 2024-də 1 713 mağaza-gün boşdur → datanı yenidən eksport etmək; o vaxta qədər +19,8% artıma etibar etməmək (tam aylarda −0,8%).
2. Ekspress mağaza gündə 926 AZN, Bakı standart 40 205 AZN satır → yeni mağazaları standart formatda açmaq.
3. 26–28 Noyabr və 7–8 Mart adi gündən 2,1–2,3 dəfə çox satış verir, satışın 59%-i kreditlədir → bu günlərə stok, kassir və kredit tərəfdaşı hazırlığı.

☐ Hər səhifə bitəndə **ekran şəklini** saxla (Win+Shift+S). Təqdimatda lazım olacaq.

---

## 12. Yol dəyişmə testi (tapşırığın tələbi)

Tapşırıq: "`.pbix` faylı data mənbəyi yolu dəyişdirildikdə xətasız yenilənməlidir". Bizdə yol bir yerdədir — `DataQovluq` parametri. Bunu sına:

☐ 1. Faylı saxla (**Ctrl+S**) və Power BI-ı bağla.
☐ 2. File Explorer-də `C:\data` qovluğunun adını dəyiş: sağ klik → **Rename** → `data2`. İndi fayllar `C:\data2\Elektornika şəbəkəsi\`-dədir.
☐ 3. `.pbix`-i aç → **Home → Refresh**. Xəta gözlənilir: `Could not find file 'C:\data\Elektornika şəbəkəsi\...'`. Bu, sübutdur ki, yol həqiqətən parametrdən gəlir. Xəta pəncərəsini bağla.
☐ 4. **Home → Transform data** düyməsinin altındakı **ox → Edit parameters** → `DataQovluq` = `C:\data2\Elektornika şəbəkəsi\` (sonda `\`) → **OK**. Sarı zolaqda **Apply changes** çıxsa, bas.
☐ 5. **Home → Refresh**. Bir neçə dəqiqə gözlə (bölmə 5-dəki kimi). Xəta olmamalıdır.
☐ 6. **Yoxla:** `[Ümumi satış]` kartı yenə **371 141 404,62 AZN**, `Satislar` **1 128 636** sətir.
☐ 7. **File → Options and settings → Data source settings** aç: siyahıda 5 Excel faylı yeni yolla (`C:\data2\...`) görünməlidir. Bizim faylda yol parametrdədir, ona görə dəyişikliyi burada yox, **Edit parameters** ilə edirik. **Close**.
☐ 8. Qovluğun adını geri `data` et və parametri də geri qaytar (və ya `data2` ilə saxla — ikisi də düzdür). Bu testi təqdimatda da göstərə bilərsən.

---

## 13. Yekun yoxlama cədvəli

Hamısı filtrsizdir (heç bir slicer seçilməyib), əgər başqa yazılmayıbsa. "Power BI-da alınan" sütununu özün doldur.

| # | Nə | Gözlənilən rəqəm (Python) | Power BI-da alınan | Fərq olsa nəyi yoxlamalı |
|---|---|---|---|---|
| 1 | `Satislar` sətir sayı | 1 128 636 | | Yarısı qədər (521 177 və ya 607 459) → `İki ili birləşdir` addımı; bir fayl tapılmayıb |
| 2 | `Magazalar` sətir sayı | 35 | | 39 → `Təkrarları sil` addımı yoxdur. 35-dən az → `Kodları standartlaşdır` |
| 3 | `Mehsullar` sətir sayı | 16 303 | | 17 172 → `Təkrarları sil` yoxdur. 16 304 → kodsuz `naməlum` sətri qalıb (`Boş və yekun sətirləri sil`) |
| 4 | `Tarix` sətir sayı | 731 | | Başqa rəqəm → DAX kodunu yenidən yapışdır; `Satış tarixi` tarix tipidir? |
| 5 | Əlaqələr | 3, hamısı Active, \*:1, Single | | Bölmə 7. Artıq əlaqəni sil |
| 6 | `[Ümumi satış]` | 371 141 404,62 AZN | | Çox böyük (403 609 132) → brutto toplanıb, `Xalis satış` sütununu yoxla. Az → №1 |
| 7 | `[Satılan miqdar]` / `[Əməliyyat sayı]` | 1 079 516 / 1 128 636 | | №1 |
| 8 | `[Çek sayı]` | 672 495 | | 698 251 → `Qaytarma?` filtri yoxdur (ölçü 4). 1 128 636 → `COUNTROWS` yazılıb, `DISTINCTCOUNT` olmalıdır |
| 9 | `[Orta çek]` / `[Orta çek (sətir üzrə)]` | 574,49 / 328,84 AZN | | №8 |
| 10 | `[YoY artım %]`, İl = 2025 | 19,8% | | Boş → Mark as date table (6.3) və ya `Tarix` əlaqəsi (7). İl seçilməyibsə boşdur — düzdür |
| 11 | `[Keçən ilin satışı]`, İl = 2025 | 168 881 853,00 AZN | | №10 |
| 12 | `[Satış YTD]`, İl-Ay = 2025-12 | 202 259 551,62 AZN | | №10 |
| 13 | `[Pay %]` Nərimanov / Top 5 cəmi | 20,2% / 62,8% | | `ALLSELECTED` yazılıb? Mağaza əlaqəsi |
| 14 | `[Top 10 brend payı %]` | 80,1% | | Fərqlidir → ölçü 16-da `Brendsiz` filtri yazılıb? `Mehsullar[Brend]` distinct 341-dir? (bölmə 4.4) |
| 15 | `[Endirim faizi]` / `[Qaytarma faizi]` | 8,0% / 3,9% | | `Endirim cəmini hesabla` addımı; `Qaytarma?` dəyərləri `Bəli`/`Xeyr` |
| 16 | `[Qaytarma məbləği]` | −15 198 198,90 AZN | | Boş → `Qaytarma?` sütununda `Bəli` yoxdur (`Qaytarma bayrağı əlavə et`) |
| 17 | `[Aktiv mağaza sayı]` 2024 / 2025 | 31 / 35 | | Mağaza əlaqəsi |
| 18 | `[Bağlanmayan sətir]` / `[Bağlanmayan məbləğ]` | 2 / 69,00 AZN | | Çox böyük → məhsul kodu rəqəmə çevrilib (`Changed Type` addımı, bölmə 4.2) və ya kod təmizləmə addımları (Trim, `'`, `Kod:`) işləməyib |
| 19 | Kateqoriya vizualında `(Blank)` | 69,00 AZN (yalnız bu) | | Böyükdürsə → №18 |
| 20 | Kateqoriya 1 sayı / ən böyüyü | 9 / PHONES AND GADGETS 131 963 299,52 | | 9-dan çox → `Kateqoriyanı böyük hərflə yaz`, `& işarəsini AND et` |
| 21 | Format: Ekspress `[Ümumi satış]` | 489 805,00 AZN | | `Magaza_xeritesi` |
| 22 | Bakı `[Ümumi satış]` | 253 862 030,33 AZN (68,4%) | | `Magaza_xeritesi[Şəhər]` |
| 23 | `[Mağaza-gün sayı]` / `[Mağaza-gün başına satış]` | 16 470 / 22 534 AZN | | Ölçü 29 kodu (`SUMMARIZE` iki sütunla) |
| 24 | Format üzrə `[Mağaza-gün başına satış]` | Onlayn 41 018 · Standart 22 399 · Ekspress 926 | | №23 |
| 25 | Drill-through: Nərimanov `[Ümumi satış]` / `[Şirkətdə pay %]` | 75 037 967,12 / 20,2% | | 100% görünürsə, `[Pay %]` işlədilib — `[Şirkətdə pay %]` qoy |
| 26 | Top 10 məhsulun 1-cisi | `A515 64GB BLACK`, 3 109 851,00 AZN | | Top N filtrinin **By value** sahəsi `[Ümumi satış]`-dır? |
| 27 | Ödəmə: Kredit / Nağd | 220 193 575,00 / 152 033 265,72 AZN | | `Odeme_tipi_xeritesi`: `NAGD ` boşluğu silinib? (`Boşluqları təmizlə`) |
| 28 | Yol dəyişmə testi (bölmə 12) | Xətasız, 371 141 404,62 | | Bölmə 12, addım 4 |

Fərq tapıb həll edə bilmirsənsə: **sətrin nömrəsini, gördüyün rəqəmi, vizualda nə seçildiyini** Claude-a göndər.

---

## 14. Ən çox rast gəlinən xətalar və həlli

| Xəta mətni (və ya əlamət) | Səbəb | Həll |
|---|---|---|
| `DataSource.Error: Could not find file 'C:\...\2024 Satışlar.xlsx'` (və ya başqa fayl) | `DataQovluq` yolu səhvdir | **Home → Manage Parameters → DataQovluq → Current Value**-nu yoxla: (1) sonunda `\` var? (2) qovluq iç-içədir? (bölmə 0.3, Tələ 1) (3) yolda hərf səhvi? File Explorer-dən yenidən kopyala. Sonra **Refresh Preview** |
| Yol düzdür, amma yenə "Could not find file", qovluqda ad `SatÄ±ÅŸlar` kimidir | Zip açılarkən `ş`, `ı` pozulub | Bölmə 0.3, Tələ 2: 7-Zip ilə yenidən aç. Faylın adını əl ilə dəyişmə |
| `Expression.Error: The name 'Magaza_xeritesi' wasn't recognized` (və ya `DataQovluq`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq`) | Sorğu yaradılmayıb və ya adı fərqli yazılıb | Solda sorğu adını yoxla. Sağ klik → **Rename** → adı hərfi-hərfinə yaz (alt xətt, sonda boşluq yox). Sıra: bölmə 3.2 |
| `Expression.Error: The key didn't match any rows in the table` (`Vərəqi seç` addımında) | Excel-də vərəqin adı fərqlidir (`Sheet1`, `Mağazalar`, `Mehsullar` gözlənilir) | Faylı Excel-də aç (saxlamadan!), aşağıdakı vərəq adına bax. Xam fayl fərqli versiyadırsa, zip-dən yenidən aç. Claude-a yaz |
| `Expression.Error: The column 'Mehsulı kodu' of the table wasn't found` (və ya `Gross_sales`, `Satış Miqdar`, `Kateqoriya (ad1 / ad2 / ad3)`) | Excel-də sütun başlığı fərqlidir və ya başlıq sətri yanlış yerdədir | `Başlıqları təyin et` addımına bas, sütun adlarına bax. Xam fayl dəyişdirilməyib? Claude-a yaz |
| `DataFormat.Error: We couldn't parse the input provided as a Date value` (`Tarixi çevir` addımı) | Tarix mətni `dd.MM.yyyy` formatında deyil | Xətalı xanaya bas, dəyəri gör. Claude-a göndər |
| `Expression.Error` ... `Format` sözü ilə (`Tarixi çevir` addımı) | Köhnə Power BI versiyası `Date.FromText(..., [Format = ...])` seçimini tanımır | Power BI Desktop-u Microsoft Store-dan yenilə (**Library → Get updates**) |
| `Formula.Firewall: Query 'Satislar' (step ...) references other queries or steps, so it may not directly access a data source. Please rebuild this data combination.` | Power BI-ın məxfilik qoruması | (1) Bölmə 1-dəki **Privacy → Ignore the Privacy Levels** ayarı edilib? (2) `Satislar` sorğusunun ilk addımı `Mənbə = Satislar_hazirliq` olmalıdır (fayl açmamalıdır) — `Satislar.m`-i yenidən tam yapışdır. (3) **Home → Refresh Preview** |
| Sarı zolaq: "Information is required about data privacy" | Privacy səviyyələri təyin olunmayıb | **Continue** → bütün mənbələr üçün **Organizational** → **Save**. Və ya bölmə 1-dəki Privacy ayarını et |
| Önizləmə "Loading..." yazır və uzun dəyişmir | Satış faylları böyükdür | 3–5 dəqiqə gözlə. Olmasa, **Home → Refresh Preview**. Başqa sorğuya klikləmə |
| Close & Apply çox uzun çəkir / "not enough memory" | 1,1 milyon sətir, ~100 MB Excel | Gözlə (20+ dəqiqə ola bilər). Brauzeri, Excel-i bağla. Power BI-ın 64-bit versiyası (Store versiyası 64-bitdir) |
| `Column 'Məhsul kodu' in Table 'Mehsullar' contains a duplicate value '...' and this is not allowed for columns on the one side of a many-to-one relationship` | Kataloqda təkrar kod qalıb | **Transform data** → `Mehsullar` → son addımlar `Təkrarları sil`, `Sütunları sırala` var? `Changed Type` addımı əlavə olunubsa, sil (kodlar rəqəmə çevrilib birləşə bilər). Close & Apply |
| Eyni xəta `Magazalar[Mağaza kodu]` üçün (`BE-122` kimi) | `Təkrarları sil` addımı işləməyib | `Magazalar.m`-i yenidən tam yapışdır |
| `Mehsullar[Məhsul kodu]`-nda `8.03E+12` kimi kodlar | Kod rəqəm kimi qalıb, sonra mətnə çevrilib | `Mətn tipinə çevir` addımından əvvəl `Changed Type` var? Sil. `Mehsullar.m`-i yenidən yapışdır |
| Əlaqə yaradarkən: `You can't create a relationship between these two columns because one of the columns must have unique values` | Səhv sütun seçilib və ya Cardinality tərsdir | "Bir" tərəf həmişə kataloqdur (`Magazalar`, `Mehsullar`, `Tarix`). Cardinality-ni **Many to one** / **One to many** ilə düzəlt |
| Relationship: `data types don't match` (Tarix əlaqəsi) | `Tarix[Date]` və ya `Satislar[Satış tarixi]` Date/Time tipindədir | Hər ikisində **Column tools → Data type = Date** |
| `A circular dependency was detected` (Tarix əlaqəsini qurarkən) | `Tarix` cədvəli `Satislar`-ın MIN/MAX-ına baxır | Tarix kodunda iki `VAR` sətrini sabit tarixlərlə əvəz et: `VAR IlkTarix = DATE ( 2024, 1, 1 )` və `VAR SonTarix = DATE ( 2025, 12, 31 )`. Nəticə eynidir (731 gün) |
| Mark as date table: "validation failed" | `Date` sütununda təkrar və ya boş dəyər, və ya tip Date deyil | DAX kodunu yenidən yapışdır, `Date` tipini **Date** et |
| Aylar Aprel, Avqust, Dekabr... sırası ilə | Sort by Column edilməyib | Bölmə 6.2 |
| Vizualda `İl` toplanıb (`4049`) | Summarization | Bölmə 6.4 |
| Kartda `371.14M` | Qısaltma (Display units) | **Format visual → Callout value → Display units = None** (yoxlama üçün) |
| `[YoY artım %]` və ya `[MoM artım %]` kartı boşdur | Filtrsiz iki il (bir çox ay) birlikdədir | Xəta deyil. İl slicer-ində 2025 seç → 19,8% |
| Kateqoriya / brend vizualında `(Blank)` sətri, 69 AZN | Məhsul kodu boş olan 2 satış sətri | Xəta deyil — 6-cı sualın cavabıdır. Gizlətmək istəsən: vizualın **Filters → Kateqoriya 1 → is not blank** |
| `(Blank)` böyük məbləğlə və ya mağaza vizualında | Kodlar uyğun gəlmir və ya əlaqə yoxdur | Bölmə 7 (əlaqə var?), bölmə 4.2 (`Changed Type` yoxdur?), bölmə 13 №18 |
| Drill-through səhifəsində `[Pay %]` = 100%, reytinq = 1 | Ekranda bir mağaza var (`ALLSELECTED`) | Xəta deyil. `[Şirkətdə pay %]` işlət (11.7) |
| Map vizualı boz / "Map and filled map visuals are disabled" | Təhlükəsizlik ayarı | Bölmə 1: **GLOBAL → Security → Map and filled map visuals** → işarələ, Power BI-ı yenidən aç |
| Xəritədə şəhər başqa ölkədədir | Bing/Azure adı səhv tapıb | Bölmə 11.4, ehtiyat yollar |
| Ölçü yazanda: `The syntax for ... is incorrect` və ya `Cannot find name '[Ümumi satış]'` | Kod tam kopyalanmayıb və ya istinad olunan ölçü hələ yoxdur | Kodu yenidən tam yapışdır. Sıra 1 → 31 gözlənilib? |
| `Bağlanmayan sətir` kartı yavaş açılır | 1,1 milyon sətri tək-tək yoxlayır | Normaldır. Çox yavaşdırsa, iki kartı ayrıca "Data keyfiyyəti" səhifəsində saxla (artıq oradadır) |
| Rəqəmdə vergül/nöqtə fərqlidir (`371,141,404.62`) | Windows dil ayarı | Xəta deyil, rəqəm eynidir |

---

## 15. Saxlamaq və təhvil

Tapşırığın ad formatı: **`Soyad_Ad_Layihe.pbix`** (öz soyadın və adınla, məs. `Aliyev_Ali_Layihe.pbix`).

☐ Bütün səhifələrdə slicer seçimlərini təmizlə (filtrsiz vəziyyət).
☐ Səhifə 1-i (`Ümumi baxış`) seçili qoy — fayl açılanda o görünəcək.
☐ **File → Save as** → yer: repo qovluğunda `neticeler\4_Elektronika\` → ad: `Soyad_Ad_Layihe.pbix` → **Save**.
☐ Faylı bağla və yenidən aç. Bütün səhifələr və rəqəmlər yerindədirsə, iş bitib.
☐ `.pbix`-i təhvil ver (USB, Drive və ya müəllimin dediyi yol). Faylın ölçüsü yoxlanmayıb (1,1 milyon sətir içindədir). **100 MB-dan böyükdürsə, GitHub onu qəbul etmir** — Drive və ya USB ilə ver.

> `.pbix` xam data yolunu (`DataQovluq`) özündə saxlayır. Başqa kompüterdə **Refresh** etmək üçün orada da xam data olmalı və `DataQovluq` dəyişdirilməlidir (bölmə 12). Refresh etmədən açanda isə son yüklənmiş data görünür.

**Təhvil siyahısı** (tapşırıq):
☐ `Soyad_Ad_Layihe.pbix`
☐ Təqdimat slaydları — PDF, ən çox 10 slayd (`TEQDIMAT_PLANI.md`)
☐ Qısa izah hesabatı — 1–2 səhifə (`QISA_IZAH.md` → Word → PDF)

---

## Yoxlanmayanlar
- **Bu təlimat Power BI-da baştan-başa sınanmayıb.** M və DAX kodu Linux-da yazılıb. Rəqəmlər Python skriptlərindən (`02_temizleme.py`, `03_model.py`, `04_analiz.py`) gəlir.
- **Ən riskli yerlər** (xəta olsa, ilk bunlara bax): `Tarixi çevir` (`Date.FromText` + `Format`); `Kateqoriya yolunu böl` (`Porcelain/Ceramics` bütöv qalmalıdır); `Mehsullar`-ın `Boş 3-cü səviyyəni doldur` addımı (`RDW1570`); 13 rəqəmli kodun mətnə çevrilməsi (`8027785070464`); Formula.Firewall.
- **Close & Apply və Refresh vaxtı** ölçülməyib. ~100 MB Excel üçün "bir neçə dəqiqədən 20+ dəqiqəyə" təxmindir.
- `Autodetect relationships` söndürülməsə Power BI-ın hansı əlaqələri yaradacağı yoxlanmayıb. Ona görə hər halda **düz 3 əlaqə** yoxlanır.
- `Tarix` cədvəlinin `Satislar`-a istinadı ilə əlaqə qurulanda "circular dependency" çıxıb-çıxmayacağı yoxlanmayıb — ehtiyat həll xəta cədvəlindədir.
- Xəritənin `Quba`, `Şəki`, `Bərdə`, `Xırdalan` kimi adları Azərbaycanda tapacağı yoxlanmayıb.
- Windows-un "Extract All" pəncərəsinin `ş` hərfli fayl adlarını düz açması yoxlanmayıb (zip-də UTF-8 işarəsi var, adətən düz açılır).
- Bölmə 12-də **Data source settings → Change Source** düyməsinin parametrli yolda işləyib-işləməməsi yoxlanmayıb. Ona görə yol **Edit parameters** ilə dəyişdirilir.
- `.pbix`-in ölçüsü və açılma sürəti yoxlanmayıb.
- Menyu adları Power BI Desktop-un 2024–2025 versiyalarına görədir. Yeni versiyada düymə bir az fərqli yerdə ola bilər (məs. **Format visual** bölmələri, **Mark as date table** açarı, **Card (new)**).
