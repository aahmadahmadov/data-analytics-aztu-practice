# Təmizləmə — 1_FoodGo

## Qısaca (3 cümlə)
4 mənbəni (12 aylıq sifariş faylı, restoranlar, kuryerlər, hava) eyni addımlarla iki dəfə təmizlədik: bir dəfə Python-da (cavab açarı üçün), bir dəfə Power Query M kodu kimi (Power BI üçün). Nəticədə 123 500 sifariş, 61 restoran, 80 kuryer və 365 hava günü alındı. Bütün açarlar unikaldır, ölçü cədvəlinə bağlanmayan sifariş isə **0**-dır.

## Nə üçün lazımdır?
Fikirləş ki, 12 nəfər eyni kassa dəftərini öz bildiyi kimi doldurub. Biri `R-048` yazıb, biri `48`, biri `r-48`. Biri məbləği `6,93 AZN` yazıb, biri `₼6.93`. Kompüter üçün bunlar fərqli şeylərdir. Təmizləməsək:
- 25 109 sifariş heç bir restorana bağlanmaz (kəşfiyyatda tapdıq).
- Bir dənə `9999 AZN`-lik səhv sətir minlərlə adi sifarişin gəlirini "yeyər".
- İyulun məbləğləri ümumiyyətlə boş qalar (sütun adı fərqlidir).

Təmizləmə = hər sütunu **bir yazılışa**, **bir tipə** (rəqəm, tarix, mətn) salmaq və təkrarları silmək.

## Ümumi axın

```
Xam fayllar (dəyişmir)
   │
   ├── Python: scripts/02_temizleme.py  ──→ temiz_data/*.csv  (cavab açarı: düzgün rəqəmlər)
   │
   └── Power Query: power_query/*.m      ──→ Power BI modeli  (eyni addımlar, eyni sıra)
```

Python və M **eyni addımları eyni sırada** edir. `.m` fayllarında hər addımın üstündə `// Addım N` yazılıb. Bu nömrə Python skriptindəki `# Addım N` ilə eynidir. Bəzən bir Python addımı M-də 2–3 kiçik addım olur (məs. faylı açmaq, vərəqi seçmək, başlığı təyin etmək).

Addımların sırası həmişə belədir:
1. **Lazımsız sətirlər** (hesabat başlığı, CƏMİ, boş sətir).
2. **Tiplər** (qarışıq sütunları əvvəlcə mətn edirik, sonra hər biri öz tipinə keçir).
3. **Mətn standartlaşdırma** (kodlar, rayonlar, məbləğ və s.).
4. **Təkrarlar** (ən sonda, çünki `R-048` və `r-048` təmizlənməmiş halda fərqli görünür).

Skripti işə salmaq (repo kökündən, ~12 saniyə):
```bash
.venv/bin/python neticeler/1_FoodGo/scripts/02_temizleme.py
```

## Fayllar

| Fayl | Nədir | Enable load |
|---|---|---|
| `power_query/DataQovluq.m` | **Parametr**: xam data qovluğunun yolu | — (parametr) |
| `power_query/Rayon_xeritesi.m` | Köməkçi xəritə: 32 yazılış → 11 rayon | SÖNDÜR |
| `power_query/Odenis_xeritesi.m` | Köməkçi xəritə: 12 yazılış → 3 ödəniş üsulu | SÖNDÜR |
| `power_query/Legv_xeritesi.m` | Köməkçi xəritə: 9 yazılış → Bəli / Xeyr | SÖNDÜR |
| `power_query/Metbex_xeritesi.m` | Köməkçi xəritə: 16 yazılış → 10 mətbəx | SÖNDÜR |
| `power_query/Neqliyyat_xeritesi.m` | Köməkçi xəritə: 11 yazılış → 5 nəqliyyat növü | SÖNDÜR |
| `power_query/Sifarisler.m` | **Fakt cədvəli** (hər sifariş bir sətir) | AÇIQ |
| `power_query/Restoranlar.m` | Ölçü cədvəli (restoran kataloqu) | AÇIQ |
| `power_query/Kuryerler.m` | Ölçü cədvəli (kuryer kataloqu) | AÇIQ |
| `power_query/Hava.m` | Ölçü cədvəli (hər gün bir sətir) | AÇIQ |
| `temiz_data/Sifarisler.csv`, `Restoranlar.csv`, `Kuryerler.csv`, `Hava.csv` | Python-un təmiz nəticəsi (UTF-8). Git-ə düşmür, skriptlə yenidən yaranır | — |

**Xəritə cədvəli (mapping)** = iki sütunlu kiçik siyahı: `Yazılış` (datada necə yazılıb) → `Düzgün` (necə olmalıdır). Siyahıda olmayan yazılış çıxsa, Python dayanır (`assert`), Power Query isə həmin xanada **Error** göstərir. Yəni səhv gizli qalmır.

---

## 1. Sifarisler (fakt cədvəli)

Nəticə: **124 982 → 123 500 sətir**, 15 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə` | Qovluqdakı faylların siyahısını götürür | `Sifarisler_aylar_uzre\` → 12 fayl |
| 1 | `Yalnız xlsx faylları` | Yalnız `.xlsx` faylları saxlayır, Excel-in müvəqqəti `~$` fayllarını atır | — |
| 1 | `Vərəqləri aç` | Hər faylın `Hesabat` vərəqini açır | `Binary` → cədvəl |
| 1 | `Başlığa qədər sətirləri at` | `Sifariş ID` yazılan sətrə qədər hər şeyi atır | `FoodGo MMC — Sifarişlər üzrə aylıq hesabat` → silinir |
| 1 | `Başlıqları təyin et` | 1-ci sətri sütun adı edir | `Column1` → `Sifariş ID` |
| 1 | `İyul sütun adlarını düzəlt` | İyulda fərqli olan 2 adı düzəldir. Bu **birləşdirmədən əvvəl** olmalıdır | `Mebleg` → `Məbləğ`, `Catdirilma muddeti` → `Çatdırılma müddəti` |
| 1 | `Faylları birləşdir` | 12 cədvəli alt-alta qoyur | 12 cədvəl → 124 982 sətir, 13 sütun |
| 2 | `Yalnız sifariş sətirlərini saxla` | `FG-` ilə başlamayan sətirləri silir | `CƏMİ`, boş sətir → silinir. 124 982 → **124 976** |
| 3 | `Qeyd sütununu sil` | Analizə lazım olmayan sütunu silir | 13 → 12 sütun |
| 4 | `Mətn tipinə çevir` | Qarışıq sütunları mətn edir ki, mətn funksiyaları işləsin | Reytinq: `5` (rəqəm) və `5 ulduz` (mətn) → hər ikisi mətn |
| 5 | `Ay adlarını rəqəmlə əvəz et` | Azərbaycanca ay qısaltmasını rəqəmə çevirir | `9 Dek 2025 18:58` → `9.12.2025 18:58` |
| 6 | `Mətni tarix-saata çevir` | 2 qalan formatı tarix-saata çevirir | `2025-06-13 20:32:00` və `01.01.2025 17:20` → datetime. Oxunmayan: **0** |
| 7 | `Tarix sütunu əlavə et` | Yalnız gün olan sütun (Tarix cədvəli və Hava ilə əlaqə üçün) | `2025-01-01 17:20` → `2025-01-01` |
| 7 | `Saat sütunu əlavə et` | Saat (0–23) — "nə vaxt sifariş çoxdur" sualı üçün | `17:20` → `17` |
| 8 | `Restoran kodunu standartlaşdır` | Yalnız rəqəmləri saxlayır, `R-` + 3 rəqəm edir | ` r-48 `, `R48`, `48` → `R-048`. Unikal kod 366 → **61** |
| 9 | `Kuryer kodunu standartlaşdır` | Eyni qayda, `K-` + 3 rəqəm | `k-66`, `K-21` → `K-066`, `K-021`. Unikal kod 480 → **80** |
| 10 | `Rayondan Bakı sözünü sil` | İlk `-` işarəsinə qədər hissəni və sondakı ` r.` sözünü silir | `Bakı - Nəsimi r.` → `Nəsimi`. Yazılış 55 → 31 |
| 11 | `Rayon adlarını düzəlt` | `Rayon_xeritesi` ilə düzgün ada çevirir | `NƏSİMİ`, `Nesimi` → `Nəsimi`. 31 → **11** rayon |
| 12 | `Ödəniş üsulunu düzəlt` | `Odenis_xeritesi` ilə 3 dəyərə salır | `KART`, `Bank kartı` → `Kart`; `Apple Pay` → `Onlayn`. 12 → **3** |
| 13 | `Məbləğdən valyuta işarəsini sil` | `AZN`, `₼`, boşluqları silir, vergülü nöqtə edir | `6,93 AZN` → `6.93`, `₼16.32` → `16.32` |
| 14 | `Məbləği rəqəmə çevir` | Mətni onluq rəqəmə çevirir | `"6.93"` → `6.93` |
| 15 | `Şübhəli məbləğ bayrağı` | Yeni sütun: 9999, mənfi və ya 0 olan məbləğə `Bəli` yazır | `9999` → `Məbləğ şübhəli = Bəli`. Təkrarlar silinməzdən əvvəl: 9999 = 88, mənfi = 74, sıfır = 96 |
| 16 | `Şübhəli məbləği boş et` | Həmin məbləğləri null edir (sətir qalır) | `9999` → `null`. Sonra ən böyük məbləğ 169,22 AZN |
| 17 | `Çatdırılma haqqını rəqəmə çevir` | `yoxdur`, `-`, `N/A`, `null` mətnlərini null edir, qalanını rəqəmə çevirir | `yoxdur` → `null`, `"1.5"` → `1.5`. `0` (pulsuz çatdırılma) olduğu kimi qalır |
| 18 | `Müddətdə boş mətni null et` | `-`, `yoxdur`, `N/A`, `null` → null | `yoxdur` → `null` |
| 19 | `Müddətdən dəq sözünü sil` | `dəq` sözünü silir | `48 dəq` → `48` |
| 20 | `Müddəti dəqiqəyə çevir` | `saat:dəqiqə` formasını dəqiqəyə çevirir | `0:41` → `41`, `24` → `24`. Nəticə 10–128 dəq |
| 21 | `Reytinqdən ulduz sözünü sil` | `-` və `N/A` → null, `ulduz` sözünü silir | `5 ulduz` → `5`, `N/A` → `null` |
| 22 | `Reytinqi rəqəmə çevir` | Mətni tam ədədə çevirir | `"5"` → `5` |
| 23 | `Şkaladan kənar reytinqi null et` | 1–5 aralığında olmayanları null edir | `55`, `10`, `0` → `null` (təkrarlar silinməzdən əvvəl 260 sətir) |
| 24 | `Boş ləğvi Xeyr et` | Boş xananı `Xeyr` edir | boş → `Xeyr` |
| 25 | `Ləğv cavablarını düzəlt` | `Legv_xeritesi` ilə 2 dəyərə salır | `BƏLİ`, `Yes`, `1` → `Bəli`; `No`, `0` → `Xeyr` |
| 26 | `Təkrarları sil` | `Sifariş ID` üzrə təkrarları silir | 124 976 → **123 500** |

Son sütunlar: `Sifariş ID`, `Tarix və Saat`, `Müştəri ID`, `Restoran ID`, `Kuryer ID`, `Şəhər/Rayon`, `Ödəniş üsulu`, `Məbləğ`, `Çatdırılma haqqı`, `Çatdırılma müddəti`, `Reytinq`, `Ləğv edilib?`, `Tarix`, `Saat`, `Məbləğ şübhəli`.

## 2. Restoranlar (ölçü cədvəli)

Nəticə: **63 → 61 sətir**.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı açır, `Restoranlar` vərəqini seçir, 1-ci sətri başlıq edir | 63 sətir |
| 1 | `Mətn tipinə çevir` | Bütün sütunlar mətn olur | — |
| 2 | `Boşluqları təmizlə` | Ad, mətbəx və rayonda baş/son boşluqları silir | `'  Nizami'` → `Nizami`, `'Nar Pizza   '` → `Nar Pizza` |
| 3 | `Mətbəxi düzəlt` | `Metbex_xeritesi` ilə düzəldir | `Sushi`/`suşi` → `Suşi`; `FastFood` → `Fast-food`; `Desert` → `Şirniyyat`. 16 → **10** |
| 4 | `Rayonu düzəlt` | Sifarişlərdəki eyni `Rayon_xeritesi` ilə | `XƏTAİ`, `xətai` → `Xətai`. 14 → **11** |
| 5 | `Açılış tarixini tarixə çevir` | `gün.ay.il` mətnini tarixə çevirir | `18.04.2024` → 2024-04-18. Aralıq 2018-01-09 — 2025-06-01 |
| 6 | `Təkrarları sil` | `Restoran ID` üzrə təkrarı silir | 63 → **61** (`R-005` və `R-023`) |

## 3. Kuryerler (ölçü cədvəli)

Nəticə: **80 sətir** (təkrar yoxdur).

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə` | CSV-ni `;` ayırıcısı və UTF-8 (65001) kodlaşması ilə açır | `Nəqliyyat` düz görünür (`NÉ™qliyyat` yox) |
| 1 | `Başlıqları təyin et` | 1-ci sətri başlıq edir | — |
| 2 | `Telefonu sil` | Şəxsi məlumatdır, analizə lazım deyil | 5 → 4 sütun |
| 3 | `Adları hər söz böyük hərflə yaz` | `Text.Proper` | `KƏRİMOV RUSLAN` → `Kərimov Ruslan` (5 ad dəyişdi) |
| 4 | `Pozulmuş i hərfini düzəlt` | Böyük `İ` kiçiləndə yaranan gizli nöqtəni silir | `QASIMOV SƏBUHİ` → `Səbuhi̇` (gizli nöqtə) → `Qasimov Səbuhi` |
| 5 | `Nəqliyyatı düzəlt` | `Neqliyyat_xeritesi` ilə 5 növə salır | `moto` → `Motosiklet`, `Maşın`/`avto` → `Avtomobil`. 11 → **5** |
| 6 | `İşə başlama tarixini çevir` | `gün.ay.il` → tarix | `14.05.2021` → 2021-05-14 |
| 6 | `Kod tipini mətn et` | `Kuryer kodu` mətn olur | — |

Nəticə: Motosiklet 26, Avtomobil 24, Velosiped 13, Moped 11, Piyada 6.

## 4. Hava (ölçü cədvəli, gün səviyyəsində)

Nəticə: **31 × 13 geniş cədvəl → 365 sətir**.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı və `Hava` vərəqini açır | 31 sətir × 13 sütun |
| 2 | `Geniş cədvəli uzun et` | **Unpivot**: hər (gün, ay) xanası bir sətir olur. Boş xanalar (30 Fevral kimi) özü atılır | 372 xana → **365** sətir |
| 3 | `Ay nömrəsini əlavə et` | Ay adının siyahıdakı yeri + 1 | `Mart` → `3` |
| 4 | `Tarix sütununu əlavə et` | 2025 + ay + gün | `Gün=5, Mart` → 2025-03-05 |
| 5 | `Havanı iki sütuna böl` | `/` işarəsi ilə bölür | `Günəşli / 31°C` → `Günəşli ` + ` 31°C` |
| 5 | `Boşluqları təmizlə` | Hər iki hissədə boşluqları silir | ` 31°C` → `31°C` |
| 6 | `Temperaturu rəqəmə çevir` | `°C`-ni silir, tam ədədə çevirir | `31°C` → `31`. Aralıq −4 … 38 °C |
| 7 | `Lazımsız sütunları sil` | Yalnız `Tarix`, `Hava vəziyyəti`, `Temperatur` qalır | — |
| 7 | `Tarixə görə sırala` | Tarixə görə sıralayır | — |

Hava vəziyyəti: Günəşli 156, Buludlu 87, Yağışlı 64, Küləkli 54, Qarlı 4 gün.

---

## Qəbul edilən qərarlar (hansı qərarı niyə verdim)

Kəşfiyyat bəzi sualları açıq qoymuşdu. Hər biri üçün sadə, təqdimatda izah oluna bilən bir yol seçdim.

| # | Sual | Qərar | Niyə |
|---|---|---|---|
| Q1 | `Apple Pay` ayrıca qalsın, yoxsa `Onlayn` olsun? | **`Onlayn`** | Hər ödəniş üsulunun yazılışları təxminən bərabər bölünüb: Kart 4 yazılış × ~17 000, Nağd 4 × ~7 700, Onlayn 3 × ~6 300. `Apple Pay` (6 357) Onlayn yazılışlarının ölçüsünə uyğundur. Yəni bu Onlayn-ın 4-cü yazılışına bənzəyir. Mənaca da Apple Pay onlayn ödənişdir. Nəticə: Kart 68 157, Nağd 30 507, Onlayn 24 836 sifariş |
| Q2 | `Çatdırılma haqqı = yoxdur` → 0 yoxsa null? | **null** (boş) | "Pulsuz çatdırılma" üçün datada ayrıca açıq `0` var (6 464 sətir). Ona görə `yoxdur` "pulsuzdur" demək olmaya da bilər. `-`, `N/A`, `null` ilə eyni qaydaya saldım: "məlumat yoxdur". Cəmə təsiri yoxdur. Ortalamaya qatılmır |
| Q3 | Mənfi, sıfır və 9999 məbləğlər | **Məbləğ = null + yeni `Məbləğ şübhəli = Bəli` sütunu.** Sifariş silinmir | Bunların ləğvlə əlaqəsi yoxdur: 254 şübhəli sifarişdən yalnız 14-ü ləğv edilib. Qaytarma və ya test olduğunu sübut edən sütun da yoxdur. Ona görə sifariş **sayında** qalır (sifariş olub), amma gəlirə və orta çekə düşmür. 9999-u saxlasaydıq, təkrarlar silinməzdən əvvəlki 88 sətir tək başına 879 912 AZN (88 × 9999) "uydurma gəlir" əlavə edərdi |
| Q4 | `R-023` mətbəxi: `Desert` yoxsa `Şirniyyat`? | Q5-in nəticəsi kimi özü həll olunur | `Desert` → `Şirniyyat` olandan sonra R-023-ün iki sətri tam eyni olur və `Təkrarları sil` birini atır. Seçim etməyə ehtiyac qalmır |
| Q5 | `Desert` və `Şirniyyat` birləşsin? | **Bəli → `Şirniyyat`** | Data özü onları sinonim kimi işlədir: eyni restoran (R-023 Xan Pastaxana) bir sətirdə `Desert`, digərində `Şirniyyat` yazılıb. Nəticə: 10 mətbəx |
| Q6 | Reytinq `0`, `10`, `55` | **null** (etibarsız) | Qayda sadədir: "1–5 şkalasından kənar hər şey etibarsızdır". `55` → `5` təxmin ola bilərdi, amma `10` üçün belə təxmin yoxdur (1? 5?). Təxmin etmək rəqəm uydurmaqdır. Bu 260 sətir ümumi reytinqli sifarişlərin (~83 min) içində çox kiçikdir |
| Q7 | Boş `Ləğv edilib?` | **`Xeyr`** | Kəşfiyyatda gördük ki, bu sətirlərin hamısında çatdırılma müddəti var. Skript sonda bunu yenidən yoxlayır: `müddət boşdur` ⇔ `Ləğv = Bəli` bütün 123 500 sətirdə doğrudur |
| Q8 | `Qeyd` (sifariş) və `Telefon` (kuryer) | **Silindi** | Rəhbərliyin suallarına lazım deyil. Telefon həm də şəxsi məlumatdır |
| Q9 | Təkrar sifarişlərdən hansı saxlanır? | **İstənilən biri** | Skript yoxlayır: eyni ID-li sətirlər bütün sütunlarda eynidir. Ona görə hansının qalması nəticəni dəyişmir |
| Q10 | "Gəlir" nədir? (3-cü mərhələ üçün təklif) | **Ləğv edilməyən sifarişlərin `Məbləğ` cəmi**. Çatdırılma haqqı ayrıca göstərilir | Ləğv edilmiş sifarişdən pul gəlmir. Bu təklifdir, son qərarı DAX mərhələsi verir. Hər iki variantın rəqəmi aşağıda var |

### Kəşfiyyatda görünməyən yeni tapıntı: gizli `N/A` və `null` mətnləri
Xam Excel xanalarında **mətn kimi** `N/A` və `null` yazılıb:
- `Reytinq`-də 10 331 `N/A`.
- `Çatdırılma müddəti`-ndə və `Çatdırılma haqqı`-nda `N/A`/`null`.

Rəqəmlər təkrarlar silinməzdən əvvəlkidir. Pandas Excel-i oxuyanda bunları səssizcə "boş" edirdi, ona görə kəşfiyyat onları "boş" kimi saydı. Power Query isə bunları mətn kimi görür. Biz onları açıq çevirməsəydik, `Number.FromText("N/A")` hər belə sətirdə **Error** verərdi. İndi Python onları mətn kimi oxuyur (`keep_default_na=False`) və hər iki tərəf onları eyni addımda null edir (Addım 17, 18, 21). Yekun rəqəmlər dəyişmədi, çünki onsuz da boş sayılırdılar. Amma M kodu indi xətasız işləməlidir.

---

## Rəqəmlərlə nəticə — yekun yoxlama (Power BI ilə müqayisə üçün)

Bütün rəqəmlər `02_temizleme.py`-nin çıxışından götürülüb. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli bir addım fərqli işləyib.

### Cədvəllər və açarlar
**Açar (key)** = iki cədvəli birləşdirən ortaq sütun. "Bağlanmayan sətir" = sifarişdəki kodun ölçü cədvəlində tapılmaması.

| Cədvəl | Sətir | Açar | Açar unikaldırmı |
|---|---|---|---|
| Sifarisler | 123 500 | `Sifariş ID` | Bəli |
| Restoranlar | 61 | `Restoran ID` | Bəli |
| Kuryerler | 80 | `Kuryer kodu` | Bəli |
| Hava | 365 | `Tarix` | Bəli |

| Əlaqə | Bağlanmayan sifariş | Onların məbləği |
|---|---|---|
| `Sifarisler[Restoran ID]` → `Restoranlar[Restoran ID]` | **0** (xam halda 25 109 idi) | 0,00 AZN |
| `Sifarisler[Kuryer ID]` → `Kuryerler[Kuryer kodu]` | **0** (xam halda 10 278 idi) | 0,00 AZN |
| `Sifarisler[Tarix]` → `Hava[Tarix]` | **0** | 0,00 AZN |

### Cavab açarı (əsas göstəricilər)
| Göstərici | Dəyər |
|---|---|
| Sifariş sayı (hamısı) | 123 500 |
| Ləğv edilən sifariş | 5 366 (4,34%) |
| Şübhəli məbləğli sifariş (Məbləğ = null) | 254 (onlardan 14-ü ləğv edilib) |
| **Gəlir** = ləğv edilməyən sifarişlərin məbləğ cəmi | **2 191 048,73 AZN** |
| Bütün etibarlı məbləğlərin cəmi (ləğvlər daxil) | 2 289 913,03 AZN |
| Orta çek (ləğv edilməyən, etibarlı məbləğ) | 18,58 AZN |
| Çatdırılma haqqı cəmi (ləğv edilməyən) | 221 295,30 AZN |
| Orta çatdırılma müddəti | 37,07 dəq |
| Orta reytinq | 4,578 (reytinqli sifariş 82 734) |
| Boş dəyərlər: Məbləğ / Haqq / Müddət / Reytinq | 254 / 3 714 / 5 366 / 40 766 |
| Ödəniş üsulu: Kart / Nağd / Onlayn | 68 157 / 30 507 / 24 836 |

Rayon üzrə sifariş sayı: Nəsimi 18 587, Yasamal 17 022, Xətai 15 745, Nərimanov 14 493, Binəqədi 11 688, Səbail 11 543, Nizami 10 557, Sabunçu 7 860, Suraxanı 6 710, Xəzər 5 303, Qaradağ 3 992.

### Aylar üzrə (ləğv edilməyən sifarişlər) — MoM yoxlaması üçün
| Ay | Sifariş | Gəlir (AZN) | Ay | Sifariş | Gəlir (AZN) |
|---|---|---|---|---|---|
| Yanvar | 8 868 | 165 401,65 | İyul | 9 706 | 180 031,22 |
| Fevral | 8 443 | 156 687,26 | Avqust | 9 967 | 186 931,64 |
| Mart | 10 904 | 203 105,88 | Sentyabr | 9 575 | 178 151,13 |
| Aprel | 9 300 | 174 618,89 | Oktyabr | 10 265 | 187 410,14 |
| May | 9 748 | 180 202,07 | Noyabr | 10 759 | 198 085,69 |
| İyun | 9 057 | 169 111,40 | Dekabr | 11 542 | 211 311,76 |

---

## Power BI-da necə istifadə etmək (addım-addım)

> **Vacib:** xam data GitHub-da **yoxdur** (çox böyükdür, `.gitignore`-dadır). Windows kompüterə `1_FoodGo_Yemek_Catdirilmasi` qovluğunu ayrıca köçür (zip-dən aç). İçində `Sifarisler_aylar_uzre\`, `Restoranlar.xlsx`, `Kuryerler.csv`, `Hava_2025.xlsx` olmalıdır.

**Sıra vacibdir:** əvvəl parametr, sonra 5 xəritə, ən sonda 4 əsas sorğu. Əsas sorğular xəritələrə istinad edir. Xəritə hələ yoxdursa, Power BI xəta verəcək: `The name 'Rayon_xeritesi' wasn't recognized`.

☐ 1. Power BI Desktop-u aç → **Home → Transform data**. Power Query Editor pəncərəsi açılır.

☐ 2. **Parametri yarat.** Power Query Editor-də **Home → Manage Parameters → New Parameter**:
- Name: `DataQovluq` (hərfi-hərfinə belə)
- Type: `Text`
- Current Value: öz kompüterindəki yol, **sonunda `\` ilə**. Məs. `C:\Users\Ali\Desktop\data-analytics-aztu-practice\1_FoodGo_Yemek_Catdirilmasi\`
- OK.

(Alternativ: `DataQovluq.m`-i 3-cü addımdakı kimi Blank Query-yə yapışdır və içindəki yolu dəyiş.)

☐ 3. **Hər xəritə sorğusu üçün** (`Rayon_xeritesi`, `Odenis_xeritesi`, `Legv_xeritesi`, `Metbex_xeritesi`, `Neqliyyat_xeritesi`):
1. **Home → New Source → Blank Query**.
2. **Home → Advanced Editor**. İçindəki hər şeyi sil, `.m` faylının bütün mətnini yapışdır → **Done**.
3. Sağda **Query Settings → Properties → Name**-ə fayl adını yaz (məs. `Rayon_xeritesi`, `.m`-siz).
4. Solda sorğunun adına sağ klik → **Enable load**-un yanındakı işarəni götür. Ad *kursivlə* görünəcək, yəni modelə yüklənmir.

☐ 4. **Hər əsas sorğu üçün** (`Sifarisler`, `Restoranlar`, `Kuryerler`, `Hava`): 3-cü addımın 1–3-cü bəndlərini təkrarla. Enable load **açıq** qalsın.

☐ 5. **Yoxla.** Hər sorğunu seç. Sağdakı **Applied Steps**-də Azərbaycanca addım adlarını görəcəksən. Hər addıma basıb nəticəyə baxa bilərsən.
- **View → Column quality**-ni işarələ. Aşağıda "Column profiling based on top 1000 rows" yazısına bas → **based on entire data set**.
- Hər sütunda **Error = 0%** olmalıdır. Error varsa, həmin addıma bas və xətalı xananı aç.

☐ 6. **Home → Close & Apply.** Sifarisler 12 faylı oxuduğu üçün yükləmə bir neçə dəqiqə çəkə bilər.

☐ 7. **Sətir saylarını müqayisə et.** Solda **Table view**-a keç (cədvəl ikonu) və cədvəli seç. Aşağı solda yazılan sətir sayı belə olmalıdır: Sifarisler **123 500**, Restoranlar **61**, Kuryerler **80**, Hava **365**.

☐ 8. (İstəyə görə) Sürətli yoxlama: hesabat səhifəsinə **Card** vizualı qoy, `Məbləğ` sahəsini at → Sum. Filter-də `Ləğv edilib? = Xeyr` seç. **2 191 048,73** görməlisən.

## Ən çətin 3 problem (təqdimat üçün)

1. **Eyni kod 9 cür yazılıb.** `R-048`, ` R-048 `, `r-048`, `R-48`, `R48`, `48`... Xam halda 25 109 sifariş heç bir restorana bağlanmırdı. Həll: kodun içindən yalnız rəqəmləri götürdük və `R-` + 3 rəqəm formasına saldıq (`Text.Select` + `Text.PadStart`). Nəticə: 366 "kod" → 61 restoran, bağlanmayan 0.
2. **Bir səhv rəqəm bütün hesabatı korlaya bilərdi.** 88 sifarişdə məbləğ `9999` idi. Bu, 88 × 9999 = 879 912 AZN uydurma gəlir deməkdir, halbuki illik real gəlir ~2,19 mln AZN-dir. Mənfi və sıfır məbləğlər də var idi. Həll: sifarişi silmədik (sayda qalır), amma məbləği boş etdik və `Məbləğ şübhəli` bayrağı qoyduq. Beləcə həm şəffafdır, həm gəliri pozmur.
3. **Gizli fərqlər: İyul sütun adları və "N/A" mətnləri.** İyulda `Məbləğ` əvəzinə `Mebleg` yazılıb. Power Query faylları sütun adına görə birləşdirir, ona görə xəbərdarlıq etmədən bütün İyul məbləğlərini boş qoyardı. Həll: adları birləşdirmədən **əvvəl** düzəltdik. Eyni cür, `N/A` və `null` sözləri xanaya **mətn** kimi yazılıb. Python bunları özü gizlədirdi, Power Query isə xəta verərdi. Dərs: "boş görünən" hər şeyi açıq yoxlamaq lazımdır.

(Əlavə: 3 tarix formatı, onlardan biri Azərbaycanca ay adı ilə: `9 Dek 2025`.)

## Yeni terminlər
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yaradır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir, hər addım əvvəlkinin nəticəsini götürür.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adlarımız orada görünür.
- **Parametr** — bir dəfə yazılıb hər yerdə istifadə olunan dəyər (burada qovluq yolu). Kompüter dəyişəndə yalnız onu dəyişirsən.
- **Xəritə cədvəli (mapping)** — "səhv yazılış → düzgün yazılış" siyahısı.
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Köməkçi sorğular yüklənmir, yalnız başqa sorğulara kömək edir.
- **Null** — "dəyər yoxdur". 0 ilə eyni deyil: 0 ortalamaya qatılır, null qatılmır.
- **Bayraq sütunu (flag)** — sətri "işarələyən" `Bəli`/`Xeyr` sütunu (burada `Məbləğ şübhəli`).
- **Unpivot** — geniş cədvəli (gün × ay) uzun cədvələ çevirmək: hər xana bir sətir olur.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-da alınan rəqəmləri bunlarla yoxlayırıq.
- **assert** — Python-da "bu doğru olmalıdır" yoxlaması. Doğru deyilsə, skript dayanır.

## Təqdimatda belə deyə bilərsən
> Mən təmizləməni iki dəfə, eyni addımlarla etdim: Python-da düzgün rəqəmləri (cavab açarını) almaq üçün, Power Query-də isə Power BI üçün. Hər addımın adı Azərbaycancadır və nə etdiyini deyir, məsələn "Restoran kodunu standartlaşdır".
> Ən böyük problem kodların 9 cür yazılması idi: 25 mindən çox sifariş heç bir restorana bağlanmırdı. Kodları bir formaya saldıqdan sonra bağlanmayan sifariş 0 oldu.
> 9999 AZN kimi səhv məbləğləri silmədim, "şübhəli" kimi işarələdim. Beləcə sifariş sayı düz qaldı, gəlir isə 880 min AZN-lik uydurma rəqəmdən qorundu.

## Yoxlanmayanlar
- **M kodu burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. `.m` faylları mətn kimi yazılıb. Yalnız sadə sintaksis yoxlaması edilib: mötərizələr balanslıdır, hər addım əvvəlkinə istinad edir. Python məntiqi addım-addım eynidir. **Power BI-da xəta çıxsa, xəta mətnini (və hansı sorğu və addımda çıxdığını) Claude-a göndər.**
- Ən riskli M yerləri (ilk bunlara bax): `DateTime.FromText(..., [Format=...])` (köhnə Power BI versiyalarında `Format` seçimi olmaya bilər), `Text.Proper`-in böyük `İ` ilə davranışı (Addım 4 ehtiyat üçün var) və İyul faylının `Table.Combine`-dan əvvəl düzgün adlandırılması.
- Python xəritələrinin `.m` xəritələri ilə eyni olduğu skriptlə yoxlanıb (5/5 eyni). Python-un `.title()` və Power Query-nin `Text.Proper` funksiyalarının bütün 80 adda eyni nəticə verməsi **yoxlanmayıb**. Dəyişən cəmi 5 addır.
- Mənfi, sıfır və 9999 məbləğlərin biznes mənası (qaytarma? test?) hələ də məlum deyil. Biz sadəcə onları gəlirdən çıxardıq.
- `Desert` = `Şirniyyat` fərziyyəsi yalnız R-023 nümunəsinə əsaslanır.
- `Apple Pay` → `Onlayn` qərarı say bölgüsünə və məntiqə əsaslanır, mənbədən təsdiqlənməyib.
