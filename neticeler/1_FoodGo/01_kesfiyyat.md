# Kəşfiyyat (datanı tanımaq) — 1_FoodGo

## Qısaca (3 cümlə)
4 mənbədəki 15 faylı oxudum (12 aylıq sifariş faylı, restoranlar, kuryerlər, hava) və heç birini dəyişmədim. Sifarişlərdə 124 976 sətir var. Onlardan 1 476-sı təkrardır, unikal sifariş 123 500-dür. Demək olar ki, hər sütunda "çirk" var: 3 tarix formatı, 29 məbləğ yazılışı, 55 rayon yazılışı, 10 cür "ləğv edilib" cavabı. Açarlar (restoran və kuryer kodları) xam halda uyğun gəlmir, amma standart formaya salınanda 100% uyğun gəlir.

## Nə üçün lazımdır?
Fikirləş ki, sənə 12 ayrı kassa dəftəri veriblər. Biri "AZN" ilə yazıb, biri "₼" ilə, biri vergüllə. Hamısını toplamazdan əvvəl kimin necə yazdığını bilməlisən. Yoxsa "9999 AZN"-lik bir səhv sətir bütün ayın gəlirini şişirdəcək.
Kəşfiyyat = təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısını tutmaq. 2-ci mərhələ (təmizləmə) bu siyahını addım-addım icra edəcək.

## Necə etdik (addım-addım)
Skript: `neticeler/1_FoodGo/scripts/01_kesfiyyat.py` (yalnız oxuyur, heç nə yazmır). Repo kökündən işə salmaq:
```bash
.venv/bin/python neticeler/1_FoodGo/scripts/01_kesfiyyat.py
```
Tam dataya baxır, nümunə götürmür. Təxminən 15 saniyə çəkir.

1. **12 aylıq Excel faylını başlıqsız oxuduq.** Başlıq sətri 1-ci sətirdə deyil, Excel-də 4-cü sətirdədir. Ona görə skript `Sifariş ID` yazılan sətri özü tapır.
2. **Hər faylın bütün vərəqlərinə baxdıq** (`pd.ExcelFile(yol).sheet_names`). Hər faylda yalnız 1 vərəq var: sifarişlərdə `Hesabat`, digərlərində `Restoranlar` və `Hava`.
3. **"Forma" yoxlaması.** Hər dəyəri şablona çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Məsələn, `R-054` → `A-999`, `r-054` → `a-999`, `48` → `99`. Bir sütunda neçə forma varsa, o qədər yazılış növü var.
   **Kod nümunəsi:** `sif["Restoran ID"].map(forma).value_counts()`. Bu sətir hər kodu şablona çevirir və hər şablonun neçə dəfə rast gəlindiyini sayır.
4. **Açarları yoxladıq.** Əvvəlcə xam halda, sonra "rəqəmi çıxar, `R-` + 3 rəqəm et" qaydası ilə: **əvvəl:** ` r-48 `, `R48`, `48` → **sonra:** `R-048`.
5. **CSV faylının ilk baytlarını oxuduq.** Beləcə kodlaşmanı (encoding) və ayırıcını yoxladıq.
6. **Hava cədvəlini müvəqqəti "uzun" formaya çevirdik** (unpivot). Belə olanda hər günün 1 sətri olur və mövcud olmayan tarixləri (30 Fevral) görmək asanlaşır.

## Fayllar və modeldəki rolu

| Fayl | Nə var | Sətir × sütun | Modeldə rolu |
|---|---|---|---|
| `Sifarisler_aylar_uzre/*.xlsx` (12 fayl) | Hər sifariş: ID, tarix-saat, müştəri, restoran, kuryer, rayon, ödəniş, məbləğ, çatdırılma haqqı, müddət, reytinq, ləğv, qeyd | 124 976 × 13 (birləşmiş, təkrarlar daxil) | **Fakt cədvəli** |
| `Restoranlar.xlsx` | Restoran ID, ad, mətbəx, rayon, açılış tarixi, qiymət səviyyəsi (`$`/`$$`/`$$$`) | 63 × 6 (61 unikal ID) | **Ölçü cədvəli** (Restoran) |
| `Kuryerler.csv` | Kuryer kodu, soyad-ad, nəqliyyat, işə başlama, telefon | 80 × 5 | **Ölçü cədvəli** (Kuryer) |
| `Hava_2025.xlsx` | Hər gün üçün "Günəşli / 31°C" kimi mətn. Geniş cədvəldir: sətirlər = gün (1–31), sütunlar = ay | 31 × 13 → unpivot-dan sonra 365 real gün | **Ölçü cədvəli** (gün səviyyəsində, Tarix cədvəlinə bağlanacaq) |

**Fakt cədvəli** = hər hadisənin (burada hər sifarişin) bir sətir olduğu əsas cədvəl.
**Ölçü cədvəli** (dimension) = fakt cədvəlindəki kodları "izah edən" kataloq. Məsələn, `R-048` kodunun hansı restoran olduğunu göstərir.

Aylara görə sifariş sətirləri (təkrarlar daxil):

| Ay | Sətir | Ay | Sətir |
|---|---|---|---|
| Yanvar | 9 381 | İyul | 10 225 |
| Fevral | 8 915 | Avqust | 10 473 |
| Mart | 11 665 | Sentyabr | 10 096 |
| Aprel | 9 842 | Oktyabr | 10 837 |
| May | 10 326 | Noyabr | 11 415 |
| İyun | 9 512 | Dekabr | 12 289 |

Sifariş sütunlarında boş dəyər sayı: `Müştəri ID` 2 511, `Çatdırılma haqqı` 2 710, `Çatdırılma müddəti` 3 861, `Reytinq` 30 737, `Ləğv edilib?` 13 204, `Qeyd` 78 163. Qalan sütunlarda boş dəyər yoxdur.
Excel-dən oxunanda bütün sifariş sütunlarının tipi `object`-dir. Yəni rəqəmlər də, tarixlər də mətn kimi saxlanıb.

## Tapılan problemlər ("çirkli data" siyahısı)

### Sifarişlər (12 aylıq fayl)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| S1 | Başlıq 4-cü sətirdədir. Üstdə hesabat adı, dövr və boş sətir var | `FoodGo MMC — Sifarişlər üzrə aylıq hesabat`, `Dövr: Yanvar 2025 \| Hazırlayan: Analitika şöbəsi` | Hər faylda 3 sətir (12 fayl) | Hər faylda ilk 3 sətri at (`Table.Skip(…, 3)`), sonra 1-ci sətri başlıq et (Use First Row as Headers) |
| S2 | Altda yekun və boş sətir var | `CƏMİ`, `11665 sifariş` | 3 faylda 2 sətir: Mart, Oktyabr, Dekabr | Yalnız `Sifariş ID` `FG-` ilə başlayan sətirləri saxla |
| S3 | **İyulda sütun adları fərqlidir** | `Mebleg` (`Məbləğ` əvəzinə), `Catdirilma muddeti` (`Çatdırılma müddəti` əvəzinə) | İyul faylı (10 225 sətir) | Birləşdirmədən **əvvəl** hər faylda bu iki sütunu düzgün adla əvəz et. Belə etməsək, Power Query sütunları adla birləşdirdiyi üçün İyulun məbləğ və müddəti boş qalacaq |
| S4 | Tam təkrar sətirlər | `FG-2025-000101` iki dəfə, bütün sütunlar eyni | 1 476 artıq sətir. 1 455 ID təkrarlanır, bəzisi 3 dəfə. Hamısı eyni ay faylının içindədir | `Sifariş ID` üzrə Remove Duplicates. Nəticə: **123 500** sətir (ID 1…123500, boşluq yoxdur) |
| S5 | Tarix 3 fərqli formatda, mətn kimi | Yan–Apr: `01.01.2025 17:20`; May–Avq: `2025-06-13 20:32:00`; Sen–Dek: `9 Dek 2025 18:58` (Azərbaycanca ay qısaltması) | 39 803 / 40 536 / 31 886 + 12 751 (gün 2 və 1 rəqəmli) | 3 formatı ayrı-ayrı oxu. 3-cü formatda `Sen/Okt/Noy/Dek` sözünü ay nömrəsi ilə əvəz et. Skriptdə 3 format birlikdə 0 oxunmayan tarix verdi. Bütün tarixlər öz faylının ayına düşür (uyğunsuz: 0) |
| S6 | `Restoran ID` 9 fərqli yazılışda | `R-048`, ` R-048 `, `r-048`, `R-48`, `R48`, `48`, `R7`, `R-7`, `7` | Xam halda 366 unikal kod. 25 109 sətir ölçü cədvəlində tapılmır | Rəqəmləri çıxar → `R-` + 3 rəqəm (`Text.PadStart`). Nəticə: 61 kod, hamısı tapılır |
| S7 | `Kuryer ID` eyni problem | ` K-075 `, `k-066`, `K18`, `K-21`, `47` | Xam halda 480 unikal kod. 10 278 sətir tapılmır | Eyni qayda, `K-` + 3 rəqəm. Nəticə: 80 kod, hamısı tapılır |
| S8 | `Şəhər/Rayon` 55 cür yazılıb, real rayon isə 11-dir | `Bakı - Nəsimi`, `Bakı-Nəsimi`, `Baki - Nesimi`, `BAKI - NƏSİMİ`, `Bakı - Nəsimi r.` | Bütün sütun (55 variant) | `Bakı -`/`Baki -` və `r.` sözlərini sil, boşluqları kəs. Sonra 11 rayonun hər yazılışını düzgün ada çevirən kiçik **xəritə cədvəli** (mapping) qur. Məs. `Nesimi` → `Nəsimi`, `Xetai` → `Xətai` |
| S9 | `Ödəniş üsulu` 12 yazılışda | `kart`/`KART`/`Kart`/`Bank kartı`; `nağd`/`NAĞD`/`Nağd`/`Nagd`; `Onlayn`/`Online`/`onlayn`; `Apple Pay` | Bütün sütun (12 variant) | Xəritə: → `Kart`, `Nağd`, `Onlayn`. `Apple Pay` (6 357) ya ayrıca qalsın, ya `Onlayn`-a qatılsın. **Qərar 2-ci mərhələdə verilməlidir** |
| S10 | `Məbləğ` mətndir, 29 formada: vergül/nöqtə, `AZN`, `₼` | `27,41`, `6,93 AZN`, `₼16.32`, `31.63` | Bütün 124 976 sətir mətndir | `AZN`, `₼` və boşluğu sil, `,` → `.`, sonra onluq rəqəmə çevir. Skriptdə bu qayda ilə çevrilə bilməyən sətir: 0 |
| S11 | `Məbləğ` = 9999 (qeyri-real) | `9999,00 AZN`, `₼9999.00`, `9999` | 88 | Boş (null) et. Ortalamaları və cəmi pozmasın |
| S12 | Mənfi `Məbləğ` | `-18.19`, `₼-6.40`, `-9,46 AZN` | 74 | Boş et (ehtiyatlı yol). Qaytarma (refund) ola bilər, amma bunu sübut edən sütun yoxdur |
| S13 | Sıfır `Məbləğ` | `0` | 96 | Ləğv ilə əlaqəsi **yoxlanmayıb**. Təklif: saxla, 2-ci mərhələdə ləğvlə müqayisə et |
| S14 | `Çatdırılma haqqı`: rəqəm və mətn qarışıqdır | `yoxdur`, `-` | `yoxdur` 534, `-` 516, boş 2 710 | Rəqəmə çevir, `-` və boş → null. `yoxdur` ya null olsun, ya 0 ("haqq yoxdur" mənasında). **Qərar ver və təqdimatda de.** `0` (6 464 sətir) pulsuz çatdırılmadır, saxla |
| S15 | `Çatdırılma müddəti` 3 formatda, mətn kimi | `48 dəq`, `24`, `0:41` (saat:dəq), `120 dəq` | `NN dəq` 59 419, `NN` 45 640, `0:NN` 14 438, 3 rəqəmli 25 + 15 | `dəq`-i sil. `0:41` → 0×60+41 = 41. Nəticə: 10–128 dəq, qeyri-real dəyər yoxdur |
| S16 | Müddətdə "boş" mənalı mətn | `-`, `yoxdur` | `-` 822, `yoxdur` 756, boş 3 861 | null et. **Bunlar ləğv edilmiş sifarişlərdir**: bütün "Bəli" sətirlərində müddət boşdur, bütün "Xeyr" sətirlərində müddət var |
| S17 | `Reytinq` mətn və rəqəm qarışıqdır | `5 ulduz`, `4 ulduz`, `-` | `X ulduz` cəmi 5 forma (6 522 + 2 610 + 534 + 120 + 20), `-` 10 240, boş 30 737 | ` ulduz`-u sil, rəqəmə çevir. `-` və boş → null |
| S18 | Qeyri-real reytinq (şkala 1–5-dir) | `0`, `10`, `55` | 0: 89, 10: 82, 55: 89 | null et. (`55` səhvən iki dəfə basılmış `5` ola bilər, amma bu **yoxlanmayıb**) |
| S19 | `Ləğv edilib?` 10 cür cavab | `Bəli`/`BƏLİ`/`bəli`/`Yes`/`1` və `Xeyr`/`xeyr`/`No`/`0` | Bəli tərəfi: 3 034 / 597 / 579 / 631 / 598. Boş: 13 204 | Xəritə → `Bəli` / `Xeyr`. **Boşları `Xeyr` et**, çünki 13 204 boş sətrin hamısında çatdırılma müddəti var (yəni çatdırılıb) |
| S20 | `Qeyd` sütununda mənasız dəyərlər var | `???` 7 787, `test` 7 813 | Boş 78 163 | Analiz üçün lazım deyil, sütunu çıxarmaq olar. `test` sifarişlərini **silmə**: median məbləğ 15,56 AZN (boşlarda 15,74), ləğv payı 4,1% (boşlarda 4,3%). Yəni bunlar adi sifarişlərdir |
| S21 | `Müştəri ID` boşdur | — | 2 511 | Olduğu kimi saxla (null). Müştəri ölçü cədvəli yoxdur. Unikal müştəri: 14 996 |
| S22 | Böyük `İ` hərfi kiçildiləndə pozulur | `BƏLİ` → `bəli̇`, `NƏSİMİ` → `nəsi̇mi̇` (Python `lower()` gizli nöqtə əlavə edir) | `BƏLİ` 597 və bütün `BAKI - …` sətirləri | `lower()`/`Text.Lower` ilə müqayisə etmə. Bütün yazılışları açıq siyahı (xəritə) ilə əvəz et |

### Restoranlar.xlsx

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| R1 | Tam təkrar sətir | `R-005 Bulvar Pastaxana Desert Nizami` 2 dəfə | 1 | Remove Duplicates |
| R2 | Eyni ID, fərqli mətbəx | `R-023 Xan Pastaxana`: bir sətirdə `Desert`, digərində `Şirniyyat` | 2 sətir (1 ID) | ID üzrə 1 sətir saxla. Nəticə: **61** restoran. Hansı mətbəx düzdür — **yoxlanmayıb**. Təklif: faylda ilk gələn sətri (`Desert`) saxla və bunu təqdimatda qeyd et |
| R3 | `Mətbəx` 16 yazılışda | `Sushi`/`Suşi`/`suşi`; `Şirniyyat`/`Sirniyyat`; `Fast-food`/`FastFood`/`Fast food` | 16 variant, 63 sətir | Xəritə → `Suşi`, `Şirniyyat`, `Fast-food`. `Desert` və `Şirniyyat`-ın birləşdirilib-birləşdirilməyəcəyini 2-ci mərhələ qərara alsın |
| R4 | `Rayon`: boşluq və hərf ölçüsü | `'  Nizami'`, `'Yasamal   '`, `XƏTAİ`, `xətai`, `NƏSİMİ` | 18 variant (real 11). 4 dəyərdə baş/son boşluq var | Trim + xəritə (S8 ilə eyni rayon siyahısı) |
| R5 | `Restoran adı` sonunda/əvvəlində boşluq | `'Badam Trattoria   '`, `'  Dadlı Mətbəx'`, `'Sahil Kofe   '`, `'Nar Pizza   '` | 4 | Trim |
| R6 | `Açılış tarixi` mətndir | `18.04.2024` (dd.MM.yyyy) | 63 | Tarixə çevir (culture: `az-Latn-AZ` və ya formatı açıq göstər) |

### Kuryerler.csv

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| K1 | Kodlaşma UTF-8 BOM-dur, ayırıcı `;`-dir | İlk baytlar `EF BB BF`. Başlıq: `Kuryer kodu;Soyad Ad;Nəqliyyat;İşə başlama;Telefon` | Bütün fayl. Sətir sonu LF-dir (CRLF yox) | Power Query: Delimiter = Semicolon, File Origin = `65001: Unicode (UTF-8)`. Yoxsa `ə`, `ş` pozulacaq |
| K2 | `Nəqliyyat` 11 yazılışda | `moto`/`Motosiklet`; `avto`/`Maşın`/`Avtomobil`; `Velo`/`Velosiped`/`velosiped`; `Piyada`/`piyada`; `Moped` | 80 | Xəritə → `Motosiklet`, `Avtomobil`, `Velosiped`, `Piyada`, `Moped` |
| K3 | `Telefon` 5 formatda | `0550122283`, `077 514 39 72`, `(10) 622-51-99`, `994 10 0161033`, `+994…` | 80 | Analiz üçün lazım deyil. Sütunu çıxar (şəxsi məlumatdır, dashboard-a lazım deyil) |
| K4 | `Soyad Ad`: bəzi adlar tam böyük hərflədir. 3 ad iki dəfə təkrarlanır | `AAAAAAA AAAAAA` forması 2 sətir. `Məmmədov Murad`, `Orucov Ramil`, `Kərimova Aysel` 2-şər dəfə | 2 + 3 | `Text.Proper`. Təkrar adlar **səhv deyil**, kodları fərqlidir (təkrar kod 0). Vizualda ad + kod göstər |
| K5 | `İşə başlama` mətndir | `14.05.2021` | 80 | Tarixə çevir |

### Hava_2025.xlsx

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| H1 | **Geniş (pivot) cədvəldir**: gün × ay | Sətir `Gün=1`, sütunlar `Yanvar`…`Dekabr` | 31 × 12 = 372 xana | `Gün` seçili → Unpivot Other Columns → `Ay`, `Hava` sütunları |
| H2 | Mövcud olmayan tarixlər (boş xanalar) | 29/30/31 Fevral, 31 Aprel/İyun/Sentyabr/Noyabr | 7 xana (hamısı boş) | Unpivot boşları özü atır, yoxsa filtr et. Nəticə: **365** gün, real günlərdə boş xana 0 |
| H3 | Bir xanada iki məlumat | `Günəşli / 31°C`, `Küləkli / -2°C` | 365 | `/` ilə böl → `Hava vəziyyəti` (Günəşli 156, Buludlu 87, Yağışlı 64, Küləkli 54, Qarlı 4) + `Temperatur` (`°C` sil, tam ədəd; −4…38) |
| H4 | Tarix sütunu yoxdur, yalnız gün nömrəsi və ay adı var | `Gün=5`, `Ay=Mart` | 365 | Ay adını nömrəyə çevir (Yanvar=1 …) → `#date(2025, ay, gün)` |
| H5 | Temperatur bəzi aylarda qəribədir (uydurma data) | Ay ortası: May 14,6°C, Sentyabr 31,8°C, Oktyabr 13,9°C, Noyabr 17,1°C | — | **Düzəltmə**, data belədir. Sadəcə təqdimatda "data təlim üçün uydurulub" de |

## Açar uyğunluğu

**Açar** (key) = iki cədvəli birləşdirən ortaq sütun. Məsələn, sifarişdəki `Restoran ID` restoranlar cədvəlindəki `Restoran ID` ilə eyni olmalıdır.

| Açar | Xam halda | Standartlaşdırılandan sonra (`R-`/`K-` + 3 rəqəm) |
|---|---|---|
| Sifariş `Restoran ID` → `Restoranlar[Restoran ID]` | Sifarişlərdə 366 unikal kod. **305 kod / 25 109 sətir tapılmır** | 61 kod, **tapılmayan 0**. Sifarişi olmayan restoran da 0-dır |
| Sifariş `Kuryer ID` → `Kuryerler[Kuryer kodu]` | Sifarişlərdə 480 unikal kod. **400 kod / 10 278 sətir tapılmır** | 80 kod, **tapılmayan 0**. Sifarişi olmayan kuryer də 0-dır |
| Sifariş tarixi (gün) → Hava (gün) | — | Sifarişli gün 365, havada tapılmayan gün **0** |

Qeydlər:
- Ölçü cədvəllərinin özündəki kodlar təmizdir: hamısı `R-999` və `K-999` formasındadır. Çirk yalnız sifariş fayllarındadır.
- `Restoranlar.xlsx`-də 63 sətir var, amma standart kod 61-dir (R1, R2). Model qurmazdan əvvəl təkrarlar mütləq silinməlidir. Yoxsa Power BI "bir-çox" (1:*) əlaqəsini yarada bilməyəcək.
- Ehtiyatlı ol: `48` kimi yalnız rəqəmdən ibarət kodu rəqəm tipinə çevirsən, `R-048` alınmaz. Kodu **mətn** kimi saxla.

## Rəqəmlərlə nəticə

| Göstərici | Dəyər |
|---|---|
| Fayl sayı | 15 (12 sifariş + 3 ölçü) |
| Sifariş sətri (xam, birləşmiş) | 124 976 |
| Tam təkrar sətir | 1 476 |
| Unikal sifariş (təmizləmədən sonra gözlənilən) | 123 500 |
| Restoran: sətir / unikal | 63 / 61 |
| Kuryer: sətir / unikal | 80 / 80 |
| Hava: real gün | 365 |
| Tarix aralığı | 2025-01-01 00:06 — 2025-12-31 23:59 |
| Restoran ID: xam tapılmayan sətir → standartdan sonra | 25 109 → 0 |
| Kuryer ID: xam tapılmayan sətir → standartdan sonra | 10 278 → 0 |
| Qeyri-real məbləğ (9999 / mənfi / 0) | 88 / 74 / 96 |
| Qeyri-real reytinq (0 / 10 / 55) | 89 / 82 / 89 |
| Çatdırılma müddəti (oxunanlar) | min 10, median 35, max 128 dəq |
| Ən çox sifariş olan saat (xam) | 20:00–20:59 (13 788), 19:00 (12 565), 13:00 (11 718) |

**2-ci mərhələ üçün yoxlama rəqəmləri:** təmizlənmiş sifariş cədvəli 123 500 sətir, restoran 61, kuryer 80, hava 365 sətir olmalıdır. Restoran və kuryer açarlarında tapılmayan sətir 0 olmalıdır.
(Diqqət: yuxarıdakı problem sayları təkrarlar silinməzdən **əvvəl**kidir. Təmizləmədən sonra bir az fərqlənə bilər.)

## Yeni terminlər
- **Kəşfiyyat (EDA)** — datanı dəyişmədən "tanımaq": neçə sətir var, hansı sütunlar var, harada səhv var.
- **Fakt cədvəli** — hər hadisənin (sifarişin) bir sətir olduğu əsas cədvəl.
- **Ölçü cədvəli (dimension)** — kodları izah edən kataloq (restoran, kuryer, tarix).
- **Açar (key)** — iki cədvəli birləşdirən ortaq sütun.
- **Unpivot** — geniş cədvəli (gün × ay) "uzun" cədvələ çevirmək. Nəticədə hər gün bir sətir olur.
- **Kodlaşma (encoding)** — hərflərin faylda baytlarla necə yazıldığı. UTF-8 `ə`, `ş`, `ğ` hərflərini düz saxlayır.
- **BOM** — UTF-8 faylının əvvəlindəki 3 gizli bayt (`EF BB BF`). "Bu fayl UTF-8-dir" deməkdir.
- **Ayırıcı (delimiter)** — CSV-də sütunları ayıran simvol (burada `;`).
- **Null** — "dəyər yoxdur". 0 ilə eyni deyil: 0 ortalamaya qatılır, null qatılmır.
- **Xəritə cədvəli (mapping)** — "səhv yazılış → düzgün yazılış" siyahısı.

## Təqdimatda belə deyə bilərsən
> Mən əvvəlcə heç nəyi dəyişmədən 15 faylın hamısını oxudum və hər sütunda hansı yazılışların olduğunu saydım. Gördüm ki, eyni restoran kodu 9 cür yazılıb (`R-048`, `r-048`, `48`…). Ona görə xam halda 25 mindən çox sifariş heç bir restorana bağlanmırdı. Kodları bir formaya saldıqdan sonra hamısı bağlandı.
> Həmçinin 1 476 təkrar sətir, 88 dənə "9999 AZN"-lik səhv məbləğ və 3 fərqli tarix formatı tapdım. Bunları təmizləməsəydim, gəlir və orta çek yanlış çıxardı.

## Power BI-da sən nə etməlisən
Bu mərhələdə Power BI-da heç nə qurulmur. Amma datanı öz gözünlə görmək istəsən (Windows kompüterdə):
☐ Home → Get Data → Folder → `Sifarisler_aylar_uzre` qovluğunu seç → **Transform Data** (Combine-a hələ basma)
☐ Bir faylın `Content` sütunundakı `Binary`-yə bas və başlığın 4-cü sətirdə olduğunu gör
☐ View lentində ☑ Column quality, ☑ Column distribution, ☑ Column profile işarələ
☐ Ekranın aşağı solunda "Column profiling based on top 1000 rows" yazısına bas → **based on entire data set** seç (yoxsa yalnız 1000 sətrə baxır)
☐ `Kuryerler.csv` üçün: Get Data → Text/CSV → File Origin `65001: Unicode (UTF-8)`, Delimiter `Semicolon` olduğunu yoxla
☐ Heç nəyi **Close & Apply** etmə. Bu sadəcə baxışdır, təmizləmə 2-ci mərhələdədir

## Yoxlanmayanlar
- Power Query (M) burada işə salınmayıb, çünki bu kompüter Linux-dur. Bütün rəqəmlər Python (pandas) skriptindəndir.
- Power Query-nin Folder → Combine funksiyasının İyul faylındakı fərqli sütun adları ilə necə davranacağı Power BI-da **sınanmayıb**. Yuxarıdakı xəbərdarlıq (S3) Power Query-nin ümumi qaydasına əsaslanır.
- Mənfi, sıfır və 9999 məbləğlərin biznes mənası (qaytarma? test?) yoxlanmayıb. Datada bunu göstərən sütun yoxdur.
- `R-023`-ün düzgün mətbəxi (`Desert` və ya `Şirniyyat`) yoxlanmayıb.
- `Çatdırılma haqqı = yoxdur` ifadəsinin "0 AZN" yoxsa "məlumat yoxdur" demək olduğu yoxlanmayıb.
- `Apple Pay`-in ayrıca kateqoriya kimi qalması və ya `Onlayn`-a qatılması — qərar verilməyib.
- Reytinq `55`-in `5` olduğu ehtimalı yoxlanmayıb.
