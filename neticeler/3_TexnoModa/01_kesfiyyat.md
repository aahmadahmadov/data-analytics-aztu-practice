# Kəşfiyyat (datanı tanımaq) — 3_TexnoModa

## Qısaca (3 cümlə)
5 faylı (CSV, JSON, 2 vərəqli Excel və 2 Excel) oxudum və heç birini dəyişmədim. Satışlarda 140 404 sətir var. Onlardan 1 390-ı tam təkrardır, təmiz sətir 139 014-dür. Demək olar ki, hər sütunda "çirk" var: 2 tarix formatı, 22 filial yazılışı, 22 endirim yazılışı, 14 ödəniş yazılışı. Amma açarlar standart formaya salınanda **hər şey 100% uyğun gəlir**: məhsul kodları, filiallar və qaytarmaların hamısı (6 528-dən 6 528-i) öz satış sətrini tapır.

## Nə üçün lazımdır?
Fikirləş ki, sənə bir mağazanın iki illik kassa çeklərini veriblər. Bir kassir "10%" yazıb, biri "0.10", biri sadəcə "10". Biri filialı "28 Mall" yazıb, biri "28MALL". Hamısını toplamazdan əvvəl kimin necə yazdığını bilməlisən. Yoxsa Power BI "28 Mall" və "28MALL"-u iki ayrı filial sayacaq.

Kəşfiyyat = təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısını tutmaq. 2-ci mərhələ (təmizləmə) bu siyahını addım-addım icra edəcək.

## Necə etdik (addım-addım)
Skript: `neticeler/3_TexnoModa/scripts/01_kesfiyyat.py`. O, yalnız oxuyur, heç nə yazmır. Repo kökündən işə salmaq:
```bash
.venv/bin/python neticeler/3_TexnoModa/scripts/01_kesfiyyat.py
```
Skript tam dataya baxır, nümunə götürmür. Təxminən 4 saniyə çəkir.

1. **CSV-nin kodlaşmasını və ayırıcısını yoxladıq.** Faylın bütün baytlarını UTF-8 kimi açdıq, xəta olmadı. Başlıq sətrində simvolları saydıq: `,` = 10, `;` = 0, tab = 0, `|` = 2. Deməli ayırıcı vergüldür. `|` isə sütun adının içindədir: `Müştəri (Ad | Cins | Yaş)`.
   **Kodlaşma (encoding)** = mətnin baytlarla necə yazıldığı. Azərbaycan hərfləri (`ə`, `ş`) düzgün görünsün deyə Power Query-də `65001: Unicode (UTF-8)` seçilməlidir.
2. **CSV-ni iki dəfə oxuduq.** Əvvəlcə hər şeyi mətn kimi (`dtype=str`). Sonra `keep_default_na=False` ilə, yəni `N/A`, `null` kimi sözlər boş sayılmasın deyə. Nəticə: `N/A`/`null`/`None` yoxdur. "Boş" mənasında yalnız boş xana və `yoxdur` sözü var.
3. **Excel-in bütün vərəqlərinə baxdıq** (`pd.ExcelFile(yol).sheet_names`). `Mehsullar.xlsx`-də 2 vərəq var: `Elektronika` və `Geyim və Aksesuar`. Qalanlarında 1 vərəq var.
4. **JSON-un quruluşuna baxdıq.** O, iç-içədir (nested): hər qaytarmanın içində `sifaris` və `mehsul` adlı kiçik "qutular" var. `pd.json_normalize` ilə onları düz cədvələ açdıq: `sifaris.no`, `sifaris.setir`, `mehsul.kod`, `mehsul.say`.
5. **"Forma" yoxlaması.** Hər dəyəri şablona çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Məsələn, `TM-0054` → `AA-9999`, `tm-0054` → `aa-9999`. Bir sütunda neçə forma varsa, o qədər yazılış növü var.
   **Kod nümunəsi:** `sat["Məhsul kodu"].map(forma).value_counts()`. Bu sətir hər kodu şablona çevirir və hər şablonun neçə dəfə rast gəlindiyini sayır.
6. **Açarları yoxladıq.** Əvvəlcə xam halda, sonra standart formaya salıb: **əvvəl:** `tm-0054`, `TM0054`, `TM-54`, `TM-0054 ` → **sonra:** `TM-0054`.
7. **Faylları bir-biri ilə yoxladıq.** Qaytarmanı satış sətrinə bağladıq, qiyməti kataloqla, endirimi kampaniyalarla müqayisə etdik.

## Fayllar və modeldəki rolu

| Fayl | Nə var | Sətir × sütun | Modeldə rolu |
|---|---|---|---|
| `Satislar_2024_2025.csv` | Hər sifarişin hər sətri: sifariş №, sətir №, tarix, filial, məhsul kodu, miqdar, vahid qiymət, endirim, müştəri, ödəniş, çatdırılma | 140 404 × 11 (təkrarsız: 139 014) | **Fakt cədvəli** (Satış) |
| `Qaytarmalar.json` | Hər qaytarma: ID, hansı sifariş/sətir, tarix, məhsul kodu, say, səbəb, geri ödəniş (AZN) | 6 528 × 8 (açılandan sonra) | **İkinci fakt cədvəli** (Qaytarma) |
| `Mehsullar.xlsx` (2 vərəq) | Kod, məhsul adı, kateqoriya yolu, brend, maya dəyəri, siyahı qiyməti | 64 + 82 = 146 × 6 | **Ölçü cədvəli** (Məhsul) |
| `Filiallar.xlsx` | Filial kodu, ad, şəhər, açılış tarixi, sahə (m²), işçi sayı | 6 × 6 | **Ölçü cədvəli** (Filial) |
| `Kampaniyalar.xlsx` | Kampaniya adı, başlama, bitmə, endirim (%), əhatə (hansı kateqoriya) | 11 × 5 | **Ölçü / köməkçi cədvəl** (Kampaniya) |

**Fakt cədvəli** = hər hadisənin (burada hər satış sətrinin) bir sətir olduğu əsas cədvəl.
**Ölçü cədvəli** (dimension) = fakt cədvəlindəki kodları "izah edən" kataloq. Məsələn, `TM-0054` kodunun hansı məhsul olduğunu göstərir.
**Sifariş** (`Sifariş No`) bir çekdir. **Sətir** (`Sətir`) çekdəki bir məhsuldur. Təkrarlar atılandan sonra bir sifarişdə 1–4 sətir var.

Əsas rəqəmlər (skript çıxışından):

| Göstərici | Dəyər |
|---|---|
| Satış sətri (xam) | 140 404 |
| Tam təkrar sətir | 1 390 |
| Satış sətri (təkrarsız) | 139 014 |
| Unikal sifariş | 91 453 (`TM-0000001` … `TM-0091453`, boşluq yoxdur) |
| Tarix aralığı | 2024-01-01 … 2025-12-31 (731 günün hamısında satış var) |
| İl üzrə sətir sayı (xam) | 2024: 64 712, 2025: 75 692 |
| Məhsul | 146 (hamısı ən azı 1 dəfə satılıb) |
| Filial | 6 (5 fiziki + onlayn) |
| Qaytarma | 6 528 (JSON-dakı `say` sahəsi də 6 528 — uyğundur) |
| Qaytarılan satış sətri payı | 4,70% (6 528 / 139 014) |
| Kampaniya | 11 sətir, 6 ad |

Filial üzrə xam sətir sayı (təkrarlar daxil): `F00` Onlayn 50 041, `F01` Gənclik Mall 32 309, `F02` 28 Mall 29 868, `F03` Gəncə Mall 16 379, `F05` Sumqayıt Park 6 070, `F04` Lənkəran Mərkəz 5 737.

Python-un özü tipləri seçəndə (`dtype` verilmədən): `Sətir` → `int64`, `Vahid qiymət` → `float64`, **qalan 9 sütun mətndir (`str`)**. Yəni `Tarix`, `Miqdar` və `Endirim` rəqəm/tarix kimi oxunmur.

## Tapılan problemlər ("çirkli data" siyahısı)

### Satışlar (`Satislar_2024_2025.csv`)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| S1 | Tam təkrar sətirlər | Eyni sifariş, eyni sətir, bütün sütunlar eyni | 1 390 artıq sətir, 1 371 sifarişdə. 2 sətir 3 nüsxədir | Remove Duplicates (bütün sütunlar üzrə). Nəticə: 139 014. Bundan sonra (`Sifariş No`, `Sətir`) cütü unikaldır (təkrar: 0) |
| S2 | Tarix 2 formatda, mətn kimi | `2024-01-01` (ISO) və `45292` (Excel seriya nömrəsi) | ISO 133 391, seriya 7 013 | 5 rəqəmli dəyəri `1899-12-30 + N gün` et, qalanını ISO kimi oxu. Skriptdə oxunmayan tarix: 0. `45292` = 2024-01-01 |
| S3 | `Filial` 22 cür yazılıb, real filial isə 6-dır | `28 Mall`, `28 Mall ` (sonda boşluq), `28 mall`, `28MALL`; `Gənclik`, `GƏNCLİK MALL`, `Genclik Mall`; `Sumqayit Park`; `Lenkeran Merkez` | `Filial adı` ilə dəqiq tutan yalnız 24 705 sətir. 115 699 sətir tapılmır | 22 yazılışı filial koduna (`F00`–`F05`) çevirən **xəritə cədvəli** (mapping) qur. Skriptdə xəritədən kənarda qalan: 0. Bir sifarişin içində filial kodu həmişə eynidir (fərqli: 0) |
| S4 | Onlayn kanal 5 adla yazılıb | `Website` 10 149, `Mobil tətbiq` 10 101, `Onlayn` 10 000, `onlayn` 9 931, `Online` 9 860 | 50 041 (hamısı `F00`) | Hamısı `F00`. **Açıq qərar:** `Website` / `Mobil tətbiq` ayrıca "Kanal" sütunu kimi saxlansın? Amma ~29 800 sətir sadəcə "Onlayn" deyir, alt-kanalı bilinmir |
| S5 | `Məhsul kodu` 7 formada | `TM-0054`, `tm-0054`, `TM0054`, `TM-0054 ` (sonda boşluq), `TM-54`, `TM-154`, `TM-9` | Xam halda 730 unikal kod. 25 078 sətir kataloqda tapılmır | Rəqəmi çıxar → `TM-` + 4 rəqəm (`Text.PadStart`). Nəticə: 146 kod, tapılmayan: 0 |
| S6 | `Miqdar` mətndir, 3 formada | `1`, `1 ədəd`, `1.0` | `ədəd` ilə 13 961 (12 427 + 1 208 + 326), `.0` ilə 7 014 (6 198 + 658 + 158) | ` ədəd`-i sil, onluq rəqəmə, sonra tam ədədə çevir |
| S7 | Mənfi `Miqdar` | `-1`, `-2`, `-3` | 142 xam (128 + 11 + 3), təkrarsız 137 | **Açıq qərar.** Təklif: mütləq qiymət (`-1` → `1`). Səbəb: bu sətirlərdən 6-sı qaytarılıb və qaytarmada `say` = 1-dir, yəni əslində məhsul satılıb. Qaytarma kimi saymaq olmaz: qaytarmalar ayrıca JSON-dadır |
| S8 | `Vahid qiymət` = 0 | `0.00` | 274 xam (təkrarsız 270), 122 fərqli məhsulda | Qalan 140 130 sətirdə vahid qiymət **dəqiq** kataloqdakı `Siyahı qiyməti`-nə bərabərdir. Təklif: 0-ı `Siyahı qiyməti` ilə əvəz et. Sübut: bu sətirlərdən 11-i qaytarılıb və 11-nin də geri ödənişi = siyahı qiyməti × say × (1 − endirim) |
| S9 | `Endirim` 22 cür yazılıb | `10%`, `0.10`, `10`; `5%`, `0.05`, `5`; `0%`, `0`; `yoxdur`; boş | Boş 30 241, `yoxdur` 14 833, `0%` 15 156, `0` 14 954 … | Hamısını **pay**a çevir: `%` varsa və ya rəqəm ≥ 1-dirsə → ÷100; 1-dən kiçikdirsə olduğu kimi. Boş və `yoxdur` → 0. Sübut aşağıda (Açar uyğunluğu) |
| S10 | `Müştəri` 3 məlumat bir xanada | `Əhmədov Həsən \| K \| 61` | Hamısı (140 404) | `\|` ilə 3 sütuna böl: Ad, Cins, Yaş. Kənar boşluqları kəs |
| S11 | Qeydiyyatsız müştəri | `Qonaq` (`\|` yoxdur) | 27 313 | Ad = `Qonaq`, Cins və Yaş = boş (null) |
| S12 | Yaş boşdur | `Novruzov Kamran \| K \| ` | 3 308 | null. 1 833 sifarişdə eyni müştərinin yaşı başqa sətirdə var — oradan götürmək olar (**açıq qərar**) |
| S13 | Adda boşluq və hərf ölçüsü qarışıqdır | `  Zeynalova Fidan \| Q \| `, `orucova fidan`, `NOVRUZOV SƏBUHİ` | Kənar boşluq 4 609 (əvvəldə 1 351). Hamısı kiçik 1 806, hamısı böyük 2 323 | Trim + "Capitalize Each Word". **Diqqət:** `İ` hərfi kiçildiləndə pozulur (`SƏBUHİ` → `səbuhi̇`). Power Query-də nəticəni yoxla |
| S14 | Müştəri ID-si yoxdur, ad etibarlı açar deyil | Eyni ad + cins fərqli yaşlarla gəlir | 3 595 ad+cins cütündən 2 754-ü 2+ fərqli yaşla gəlir | Müştəri ölçü cədvəli **qurma**. Ad/Cins/Yaş satış cədvəlində atribut kimi qalsın (cins/yaş qrupu üzrə analiz üçün) |
| S15 | `Ödəniş` 14 cür yazılıb, real növ 4-dür | `Kart`/`kart`/`KART`/`Bank kartı`; `Nağd`/`nağd`/`Nagd`; `taksit 6`/`Taksit 6 ay`/`Taksit-6`/`Hissə-hissə 6 ay`; `Taksit-12`/`Taksit 12 ay`/`Hissə-hissə 12 ay` | Hamısı. Xam: Kart 70 995, Taksit 6 ay 28 800, Nağd 21 049, Taksit 12 ay 19 560 | Xəritə → 4 qrup. Bir sifarişin içində qrup həmişə eynidir (fərqli: 0) |
| S16 | `Çatdırılma` boşdur | boş | 90 363 | **Xəta deyil.** Boşlar dəqiq fiziki filial sətirləridir (fiziki + dolu: 0, onlayn + boş: 0). Təklif: boşu `Mağazada` et. Onlaynda: `Kuryer` 33 350, `Mağazadan götür` 16 691 |
| S17 | Sətir sonu Windows tipindədir | `\r\n` | Hamısı (140 405 sətir, başlıq daxil) | Problem deyil. Power Query və pandas bunu özü tanıyır |

### Məhsullar (`Mehsullar.xlsx`)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| M1 | Data 2 vərəqdədir | `Elektronika` (64), `Geyim və Aksesuar` (82) | 146 | Hər iki vərəqi yüklə, **Append Queries** ilə birləşdir. Sütun adları eynidir. `Kod` unikal: `TM-0001` … `TM-0146` |
| M2 | `Maya dəyəri` rəqəm və mətn qarışıqdır | `1789.46 AZN`, `19.13 AZN` | 42 | ` AZN`-i sil, onluq rəqəmə çevir. Çevrilməyən: 0 |
| M3 | `Brend` 27 cür yazılıb, real brend 16-dır | `Orbix`, `orbix`, `  Orbix`; `NOVEX`, `novex`; `MODA LİNE`; `URBANO` | 13 sətir (27 yazılışdan standart olmayanların cəmi) | Trim + hərf ölçüsünü düzəlt. `MODA LİNE` → `Moda Line` (İ problemi) |
| M4 | Məhsul adındakı brend `Brend` sütunu ilə uyğun deyil | `Zentra Smartfon X 7` → `Brend` = `Orbix` | 78 / 146 | **Açıq qərar.** Təklif: `Brend` sütununa inan (kataloq sahəsidir), addakı sözü brend sayma. Data uydurma olduğundan belədir |
| M5 | Eyni ad fərqli kodlarda | `Denimo Cins şalvar Air` 3 kodda (57.99, 46.99, 136.99 AZN) | 21 ad, 47 sətir | Açar həmişə `Kod` olsun. Vizualda adı `Ad (Kod)` kimi göstər, yoxsa Power BI eyni adlıları birləşdirər |
| M6 | Kateqoriya iyerarxiyası bərabər deyil | 3 səviyyə: `Elektronika > Telefonlar > Smartfon`; 2 səviyyə: `Aksesuar > Saat` | 3 səviyyə 114, 2 səviyyə 32 (bütün `Aksesuar`) | ` > ` ilə 3 sütuna böl: Kateqoriya, Alt-kateqoriya, Növ. 2 səviyyəlilərdə Növ = Alt-kateqoriya. **Açıq qərar:** drill-down 3 səviyyə (Kateqoriya → Alt-kateqoriya → Məhsul) yoxsa 4 (+ Növ) |
| M7 | "Aksesuar" sözü iki yerdə | Əsas kateqoriya `Aksesuar` və `Elektronika > Kompüter > Aksesuar` | 32 + 10 | Problem deyil, amma vizualda qarışmasın deyə yolun tamamını göstər |

Yoxlanıb, problem yoxdur: maya dəyəri heç yerdə siyahı qiymətindən böyük deyil. Siyahı qiymətinə görə marja 13,7% … 65,2%, median 48,5%.

### Filiallar (`Filiallar.xlsx`)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| F1 | Onlayn "filial"ın şəhəri və sahəsi yoxdur | `F00`, `Onlayn mağaza`, Şəhər = `—`, Sahə = boş | 1 | `—` → `Onlayn`. Sahə boş qalsın (m² başına satış ölçüsündə F00 nəzərə alınmasın) |
| F2 | `Açılış tarixi` mətndir | `01.03.2019` (gün.ay.il) | 6 | Locale `az-AZ` və ya `ru-RU` ilə tarixə çevir (gün.ay.il) |
| F3 | Sumqayıt Park 2025-də açılıb | Açılış 2025-04-01, ilk satış 2025-04-01 | 1 filial | Xəta deyil. YoY-də "2024-də yoxdur" kimi izah et. Heç bir filialın açılışdan əvvəl satışı yoxdur (hər biri üçün: 0) |

### Kampaniyalar (`Kampaniyalar.xlsx`)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| K1 | `Endirim` mətndir | `15%` | 11 | `%`-i sil, ÷100 → 0.15 |
| K2 | `Əhatə` müxtəlif səviyyədədir | `Hamısı` 6, `Geyim > Uşaq` 2, `Elektronika` 2, `Geyim` 1 | 11 | Satış sətrinin `Kateqoriya yolu` bu mətnlə **başlayırsa** (və ya `Hamısı`-dırsa) kampaniyaya düşür |
| K3 | Ad təkrarlanır, açar yoxdur | `Black Friday` 2024 və 2025 | 6 ad, 11 sətir | Açar = Ad + İl (məs. `Black Friday 2025`) |
| K4 | `Yay endirimi` yalnız 2025-dədir | — | 1 | Kampaniyanı illər arası müqayisə edəndə qeyd et |

Yoxlanıb, problem yoxdur: `Başlama` və `Bitmə` artıq tarix tipindədir, bitmə heç yerdə başlamadan əvvəl deyil, kampaniyalar üst-üstə düşmür (0 cüt).

### Qaytarmalar (`Qaytarmalar.json`)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| Q1 | JSON iç-içədir | `{"sifaris": {"no": "TM-0000008", "setir": 1}, "mehsul": {"kod": "TM-0112", "say": 1}}` | 6 528 | Power Query: `qaytarmalar` siyahısına gir → To Table → Expand (2 dəfə: `sifaris` və `mehsul`). Üst səviyyədə `menbe`, `yaradilib`, `say` meta sahələri var, onlar lazım deyil |
| Q2 | Tarixdə saat həmişə `10:00`-dır | `2024-01-07T10:00:00` | 6 528 (10:00 olmayan: 0) | Yalnız tarix hissəsini götür (Date tipinə çevir) |
| Q3 | Qaytarma tarixi dövrdən kənara çıxır | `2026-01-13` | 94 (2026-cı il) | **Açıq qərar.** Tarix cədvəlini 2026-01-31-ə qədər uzat **və ya** qaytarmanı satış tarixinə görə göstər |
| Q4 | Qaytarılan sətrin satışdakı miqdarı mənfidir | Satışda `-1`, qaytarmada `say` = 1 | 6 | S7 həll ediləndə (mütləq qiymət) özü düzəlir |

Yoxlanıb, problem yoxdur: `qaytarma_id` təkrarı 0, (`sifaris.no`, `sifaris.setir`) təkrarı 0, boş dəyər 0, məhsul kodları hamısı `TM-9999` formasında. Səbəblər 9 növdür (ən çox `Fikrimi dəyişdim` 1 471). Qaytarma satışdan 1–14 gün sonra olur (median 7).

## Açar uyğunluğu

**Açar** = iki cədvəli birləşdirən sütun (məs. məhsul kodu satışı kataloqa bağlayır).

| Əlaqə | Açar | Xam halda | Standartlaşdırandan sonra |
|---|---|---|---|
| Satış → Məhsul | `Məhsul kodu` → `Kod` | 25 078 sətir tapılmır (584 "kod") | **0 tapılmayan.** 146 kodun hamısı satılıb |
| Satış → Filial | `Filial` (ad) → `Filial kodu` | 115 699 sətir `Filial adı` ilə tutmur | Xəritə ilə **0 tapılmayan** |
| Qaytarma → Satış sətri | (`sifaris.no`, `sifaris.setir`) → (`Sifariş No`, `Sətir`) | — | **6 528 / 6 528 tapılır.** Məhsul kodu da hər birində eynidir (fərqli: 0) |
| Qaytarma → Məhsul | `mehsul.kod` → `Kod` | 146 kod, hamısı təmiz | 0 tapılmayan |
| Satış → Kampaniya | Tarix aralığı + Əhatə | — | Aşağıya bax |

**Diqqət — təkrarlar birləşməni pozur.** Qaytarmaları **xam** satışla birləşdirəndə 6 528 əvəzinə 6 598 sətir alınır. Səbəb: təkrar satış sətri qaytarmanı da ikiləşdirir. Ona görə əvvəlcə S1 (təkrarları silmək), sonra birləşdirmə.

**Qiymət və endirimin sübutu (qaytarmanın geri ödənişi ilə).** JSON-da `geri_odenis_azn` var. Onu satış sətrindən hesabladıq: `Vahid qiymət × say × (1 − endirim)`.
- 6 528-dən **6 517**-də dəqiq tutur (±0,01 AZN). Qalan 11 = qiyməti 0 olan sətirlər (S8). Onlarda da siyahı qiyməti ilə hesablayanda 11/11 tutur.
- Endirimi boş və ya `yoxdur` olan 2 069 qaytarılmış sətrin **hamısında** geri ödəniş = tam qiymət. Deməli boş = 0% endirim.
- Nəticə: `Vahid qiymət` **endirimdən əvvəlki** qiymətdir. Xalis satış = `Miqdar × Vahid qiymət × (1 − Endirim)`. S9-dakı çevirmə qaydası (`10`, `0.10`, `10%` → 0,10) düzdür.

**Kampaniyalar satış tarixləri ilə.** Hər 11 kampaniyanın günlərində satış var. Kampaniyanın əhatəsinə düşən hər sətirdə endirim **dəqiq** kampaniya faizinə bərabərdir:

| Kampaniya | Tarix | Endirim | Əhatə | Həmin günlərdə sətir | Əhatəyə düşən | Endirimi kampaniya ilə eyni |
|---|---|---|---|---|---|---|
| Novruz endirimləri | 2024-03-15 … 03-25 | 15% | Hamısı | 2 395 | 2 395 | 2 395 |
| Məktəbə qayıdış | 2024-08-20 … 09-15 | 20% | Geyim > Uşaq | 6 132 | 1 754 | 1 754 |
| 11.11 | 2024-11-11 | 25% | Elektronika | 399 | 201 | 201 |
| Black Friday | 2024-11-25 … 12-01 | 30% | Hamısı | 4 693 | 4 693 | 4 693 |
| Yeni il | 2024-12-20 … 12-31 | 10% | Hamısı | 3 045 | 3 045 | 3 045 |
| Novruz endirimləri | 2025-03-15 … 03-25 | 15% | Hamısı | 2 773 | 2 773 | 2 773 |
| Yay endirimi | 2025-07-01 … 07-20 | 25% | Geyim | 5 178 | 1 876 | 1 876 |
| Məktəbə qayıdış | 2025-08-20 … 09-15 | 20% | Geyim > Uşaq | 6 824 | 1 982 | 1 982 |
| 11.11 | 2025-11-11 | 25% | Elektronika | 473 | 215 | 215 |
| Black Friday | 2025-11-24 … 11-30 | 30% | Hamısı | 5 314 | 5 314 | 5 314 |
| Yeni il | 2025-12-20 … 12-31 | 10% | Hamısı | 3 251 | 3 251 | 3 251 |

(Sətir sayları xamdır, təkrarlar daxil.)

- Kampaniyaya düşən sətir: 27 499. Kənarda: 112 905.
- 15–30% endirim kampaniyadan kənarda **heç vaxt** yoxdur (0). Kənarda yalnız 0%, 5%, 10% və boş var.
- Orta gündəlik satış sətri: kampaniya günü **297,6**, adi gün **167,9** (xam, təkrarlar daxil). Bu, kampaniya effektinin ilk işarəsidir. Dəqiq təhlil 4-cü mərhələdə.
- `11.11` kampaniyasının əhatəsi `Elektronika`-dır. `Aksesuar > Ağıllı saat` ona düşmür və datada da 25% almır.

## Yeni terminlər
- **Kəşfiyyat (EDA)** — datanı dəyişmədən oxuyub nə olduğunu, harada problem olduğunu tapmaq.
- **Fakt cədvəli** — hər hadisənin bir sətir olduğu əsas cədvəl (burada satış sətri və qaytarma).
- **Ölçü cədvəli (dimension)** — kodları izah edən kataloq (Məhsul, Filial, Kampaniya).
- **Açar (key)** — cədvəlləri birləşdirən sütun. Bəzən 2 sütundan ibarət olur: (`Sifariş No`, `Sətir`).
- **Kodlaşma (encoding)** — mətnin baytlarla yazılma qaydası. Burada UTF-8.
- **Ayırıcı (delimiter)** — CSV-də sütunları ayıran simvol. Burada vergül.
- **Excel seriya nömrəsi** — Excel tarixi 1899-12-30-dan bəri keçən gün sayı kimi saxlayır. `45292` = 2024-01-01.
- **İç-içə JSON (nested)** — bir sahənin içində başqa sahələr olan JSON. Power Query-də "Expand" ilə açılır.
- **Xəritə cədvəli (mapping)** — "bu yazılış → bu düzgün dəyər" siyahısı. Məs. `28MALL` → `F02`.
- **Pay (fraction)** — faizin 1-ə bölünmüş forması: 10% = 0,10.
- **Siyahı qiyməti** — kataloqdakı rəsmi qiymət, endirimdən əvvəl.

## Təqdimatda belə deyə bilərsən
> Mən əvvəlcə 5 faylın hamısını dəyişmədən oxudum. Satışlarda 140 404 sətir gördüm, amma 1 390-ı təkrar idi. Filial 22 cür, endirim 22 cür, ödəniş 14 cür yazılmışdı. Məsələn, eyni 10% endirim `10%`, `0.10` və `10` kimi yazılıb.
>
> Endirimi düzgün başa düşdüyümü yoxlamaq üçün qaytarmalardakı geri ödəniş məbləğindən istifadə etdim. 6 528 qaytarmadan 6 517-də mənim formulum kuruşuna qədər tutdu. Qalan 11-də satış qiyməti səhvən 0 yazılmışdı.
>
> Kampaniyaları da yoxladım: 15–30% endirim yalnız kampaniya günlərində var. Kampaniya günlərində gündə orta 298 satış sətri olur, adi günlərdə isə 168.

## Power BI-da sən nə etməlisən
Bu mərhələdə Power BI-da heç nə etmirsən. Amma faylları yükləyəndə bunları bil:

☐ CSV: **Get Data → Text/CSV** → faylı seç → pəncərədə **File Origin** = `65001: Unicode (UTF-8)`, **Delimiter** = `Comma` olsun → **Transform Data** (Load yox!).
☐ Power Query sütun tiplərini özü təxmin edir (Changed Type addımı). `Tarix`, `Miqdar`, `Endirim` üçün bu təxmin səhvdir. 2-ci mərhələnin M kodu tipləri təmizləmədən **sonra** təyin edəcək.
☐ `Mehsullar.xlsx`: **Get Data → Excel Workbook** → Navigator pəncərəsində **hər iki vərəqə** (`Elektronika`, `Geyim və Aksesuar`) işarə qoy.
☐ JSON: **Get Data → JSON** → `qaytarmalar` sətrində **List** sözünə klik → **To Table** → sütun başlığındakı ikili ox düyməsi (Expand) ilə aç.

## Yoxlanmayanlar
- Power Query və DAX bu kompüterdə işə salınmayıb (Linux). Yuxarıdakı "Power BI-da" addımları yalnız təlimatdır.
- Mənfi miqdarların (S7) mənası datada yazılmayıb. "Mütləq qiymət" təklifi 6 qaytarma sətrinə əsaslanır, qalan 131-i üçün sübut yoxdur.
- Məhsul adı ilə `Brend` uyğunsuzluğunun (M4) hansının düz olduğu yoxlana bilməz. Data uydurmadır.
- Müştəri adlarının hərf ölçüsü düzəldiləndən sonra neçə unikal müştəri qalacağı hesablanmayıb (3 596 — Qonaq daxil, hərf ölçüsü düzəldilməmiş say).
- Kampaniya effekti yalnız "gündəlik sətir sayı" ilə baxılıb. Gəlir, mənfəət və kampaniyadan əvvəl/sonra müqayisəsi 4-cü mərhələdədir.
