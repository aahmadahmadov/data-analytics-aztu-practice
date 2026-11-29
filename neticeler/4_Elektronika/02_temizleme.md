# Təmizləmə — 4_Elektronika

## Qısaca (3 cümlə)
4 mənbəni (2 illik satış faylı, mağazalar, məhsullar, ödəmə tipi) eyni addımlarla iki dəfə təmizlədik: bir dəfə Python-da (cavab açarı üçün), bir dəfə Power Query M kodu kimi (Power BI üçün). Nəticədə **1 128 636 satış sətri, 35 mağaza və 16 303 məhsul** alındı, bütün açarlar unikaldır. Mağazaya bağlanmayan satış **0**, məhsula bağlanmayan satış isə **2 sətir (69 AZN)**-dir: bu iki sətirdə məhsul kodu ümumiyyətlə boşdur.

## Nə üçün lazımdır?
Fikirləş ki, kassa dəftəri, mağaza siyahısı və məhsul kataloqu üç ayrı şöbədən gəlib. Kassa `BE-101` yazır, mağaza siyahısını tutan isə `BE101`, `be-117`, `BE - 203`, hətta sadəcə `305` yazıb. Kataloqda bir kod rəqəm kimi saxlanıb, o biri mətn kimi, bəzisinin önündə `'` və ya `Kod:` var. Kompüter üçün bunların hamısı fərqli kodlardır.

Təmizləməsək (rəqəmlər `01_kesfiyyat.md`-dən):
- satışın **56%**-i heç bir mağazaya bağlanmazdı;
- satışın **26%**-i heç bir məhsula bağlanmazdı;
- Power BI təkrar kodlara görə (mağazada 4, məhsulda 869) "bir-çox" əlaqəsini **ümumiyyətlə qura bilməzdi**.

Təmizləmə = hər sütunu **bir yazılışa** və **bir tipə** (rəqəm, tarix, mətn) salmaq, sonra təkrarları silmək.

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
1. **Lazımsız sətirlər** (hesabat başlığı, boş sətir, `Cəmi:` sətri).
2. **Tiplər** (kodlar mətn, məbləğlər rəqəm, tarix tarix).
3. **Mətn standartlaşdırma** (kodlar, adlar, brend, kateqoriya).
4. **Təkrarlar** (ən sonda, çünki `BE-122` və `BE122` təmizlənməmiş halda fərqli görünür).

Skripti işə salmaq (repo kökündən, **~75 saniyə**, çünki satış faylları 47 + 56 MB-dır):
```bash
.venv/bin/python neticeler/4_Elektronika/scripts/02_temizleme.py
```

## Fayllar

| Fayl | Nədir | Enable load |
|---|---|---|
| `power_query/DataQovluq.m` | **Parametr**: xam data qovluğunun yolu | — (parametr) |
| `power_query/Magaza_xeritesi.m` | Köməkçi xəritə: 35 mağaza kodu → düzgün ad, şəhər, format | SÖNDÜR |
| `power_query/Odeme_tipi_xeritesi.m` | Köməkçi: `Odeme tipi map.xlsx`-in təmizlənmiş forması (3 sətir) | SÖNDÜR |
| `power_query/Satislar_hazirliq.m` | Köməkçi: iki satış faylını açır, birləşdirir və təmizləyir (Addım 1–9) | SÖNDÜR |
| `power_query/Satislar.m` | **Fakt cədvəli** (hər satış/qaytarma sətri bir sətir). Addım 10–15 | AÇIQ |
| `power_query/Magazalar.m` | Ölçü cədvəli (mağaza kataloqu) | AÇIQ |
| `power_query/Mehsullar.m` | Ölçü cədvəli (məhsul kataloqu) | AÇIQ |
| `temiz_data/Satislar.csv`, `Magazalar.csv`, `Mehsullar.csv` | Python-un təmiz nəticəsi (UTF-8). Git-ə düşmür, skriptlə yenidən yaranır. `Satislar.csv` ~121 MB-dır | — |

- **Fakt cədvəli** = hər hadisənin (burada hər satış sətrinin) bir sətir olduğu əsas cədvəl.
- **Ölçü cədvəli** (dimension) = fakt cədvəlindəki kodları "izah edən" kataloq (`BE-104` = "Nərimanov Mağazası").
- **Xəritə cədvəli (mapping)** = "kod → düzgün ad" siyahısı. Python-da siyahıda olmayan kod çıxsa, skript dayanır (`assert`). Power Query-də isə həmin sətirdə boş (null) dəyər görünür.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (**Formula.Firewall**) belədir: bir sorğu həm faylı özü açıb, həm də fayl açan başqa sorğuya (burada `Odeme_tipi_xeritesi`) istinad edirsə, xəta verir. Ona görə `Satislar_hazirliq` yalnız Excel-ləri açıb təmizləyir, `Satislar` isə yalnız iki sorğunu birləşdirir. Python-da bu bir blokdur, addım nömrələri eynidir.

---

## 1. Odeme_tipi_xeritesi (köməkçi)

Nəticə: **3 sətir**. Modelə yüklənmir, yalnız `Satislar`-a ödəmə növünü verir.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı açır, `Sheet1` vərəqini seçir, 1-ci sətri başlıq edir | 3 sətir, sütunlar `Ödəmə tipi`, `Ödəmə tip əsas` |
| 2 | `Boşluqları təmizlə` | Hər iki sütunda baş/son boşluqları silir | `'NAGD '` → `NAGD`. Bu olmasa, **bütün 350 218 nağd satış** xəritədə tapılmazdı |
| 3 | `Nəğd yazılışını düzəlt` | Yazı səhvini düzəldir | `Nəğd` → `Nağd` |

Nəticə: `KREDIT` → `Kredit`, `NAGD` → `Nağd`, `POST_TERMINAL` → `Nağd`.

## 2. Magazalar (ölçü cədvəli)

Nəticə: **39 → 35 sətir**, sütunlar `Mağaza kodu`, `Mağaza adı`, `Şəhər`, `Format`.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı açır, `Mağazalar` vərəqini seçir, 1-ci sətri başlıq edir | 39 sətir |
| 2 | `Boş sətirləri sil` | Kodu boş olan sətirləri silir | 39 → 39 (bu faylda boş sətir yoxdur, addım ehtiyat üçündür) |
| 3 | `Kodu mətnə çevir` | Kod sütununu mətn edir. Bir kod rəqəm kimi saxlanıb | `305` (rəqəm) → `"305"` (mətn) |
| 4 | `Kodları standartlaşdır` | Koddan yalnız rəqəmləri götürür, `BE-` + 3 rəqəm edir | `be-143` → `BE-143`, `BE - 203` → `BE-203`, `BE_308` → `BE-308`, `BE-103 ` → `BE-103`, `305` → `BE-305`. 38 yazılış → **35** kod |
| 5 | `Xam adı sil` | Xam adı atır, çünki düzgün ad xəritədən gələcək | `'  Bakıxanov Mağazası'`, `ÇIRAĞAN MAĞAZASI` → silinir |
| 6 | `Xəritə ilə birləşdir` | `Magaza_xeritesi` ilə kod üzrə birləşdirir (**Merge Queries**, Left Outer) | `BE-122` → cədvəl |
| 6 | `Ad, şəhər və formatı aç` | Xəritədən 3 sütunu açır | `BE-122` → `Xaçmaz ş. Mağazası`, `Xaçmaz`, `Standart` |
| 7 | `Təkrarları sil` | Kod üzrə təkrarları silir | 39 → **35** (`BE-122`, `BE-124`, `BE-127`, `BE-305`) |

Nəticə: Format — Standart 28, Ekspress 6, Onlayn 1. Şəhər — Bakı 17 (11 standart + 6 ekspress), Gəncə 2, Lənkəran 2, Sumqayıt 2, Şəki 2, Xırdalan 2, Bərdə 1, İsmayıllı 1, Mingəçevir 1, Quba 1, Şəmkir 1, Xaçmaz 1, Onlayn 1, Naməlum 1.

Python əlavə yoxlama edir: xəritədəki `Format` 39 xam adın hamısı ilə uyğundur (adında `Ekspress` olan → Ekspress, `Online` olan → Onlayn, qalanı → Standart). Yəni Format əl ilə "uydurulmayıb", addakı sözdən gəlir.

## 3. Mehsullar (ölçü cədvəli)

Nəticə: **17 240 Excel sətri → 16 303 məhsul**, sütunlar `Məhsul kodu`, `Brend`, `Kateqoriya 1`, `Kateqoriya 2`, `Kateqoriya 3`.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç` | Faylı və `Mehsullar` vərəqini açır | 17 240 sətir |
| 2 | `Başlığa qədər sətirləri at` | `Brand` yazılan sətrə qədər hər şeyi atır | `Məhsul kataloqu` və boş sətir → silinir. 17 240 → 17 238 |
| 3 | `Başlıqları təyin et` | 1-ci sətri sütun adı edir | `Column1` → `Brand`. 17 238 → 17 237 |
| 4 | `Sütun adlarını dəyiş` | Adları sadələşdirir | `Brand` → `Brend`, `Kateqoriya (ad1 / ad2 / ad3)` → `Kateqoriya yolu`, `Mehsulı kodu` → `Məhsul kodu` |
| 5 | `Boş və yekun sətirləri sil` | Kodu boş olan sətirləri silir | 63 tam boş sətir + `Cəmi: 17173 məhsul` + kodsuz `naməlum` sətri. 17 237 → **17 172** |
| 6 | `Mətn tipinə çevir` | Bütün sütunları mətn edir. 4 930 kod rəqəm kimi saxlanıb | `8027785070464` (rəqəm) → `"8027785070464"` (mətn) |
| 6 | `Boş xanaları boş mətn et` | Boş xananı (null) `""` edir ki, sonrakı mətn funksiyaları xəta verməsin | null → `""` |
| 7 | `Kodda boşluqları sil` | Kodun baş/son boşluğunu silir (699 kod) | `' FC8038/01'` → `FC8038/01` |
| 8 | `Öndəki apostrofu sil` | Kodun önündəki `'` işarəsini silir (357 kod) | `'DL-C17` → `DL-C17` |
| 9 | `Öndəki Kod sözünü sil` | `Kod:` sözünü və ardındakı boşluğu silir (349 kod) | `Kod: TZXLFD-A01` → `TZXLFD-A01` |
| 10 | `Brenddə boşluqları təmizlə` | Baş/son boşluqları silir, içdəki çoxlu boşluğu bir boşluq edir | `' Samsung  '` → `Samsung`. 936 yazılış → 654 |
| 11 | `Brendi böyük hərflə yaz` | Hamısını BÖYÜK hərflə yazır (`en-US` qaydası ilə) | `Acer`, `acer`, `ACER` → `ACER`. 654 → 352 |
| 12 | `Pozulmuş İ hərfini düzəlt` | `i` + gizli nöqtə böyüyəndə `I` + nöqtə olur; onu düzgün `İ` edir | `Vi̇lla D'Este` → `VİLLA D'ESTE` (indi `VİLLA D'ESTE` ilə eyni). 352 → 348 |
| 13 | `Brendsizləri bir qrupa yığ` | Brendsiz mənalı 8 yazılışı bir ada salır (517 sətir) | `NOBRAND` 105, `BRENDSIZ` 105, `-` 96, `NO BRAND` 93, `NO BRAND NAME` 81, boş 20, `N/A` 10, `NAMƏLUM` 7 → `Brendsiz`. 348 → **341** (`Brendsiz` daxil) |
| 14 | `Kateqoriya yolunu böl` | Yolu **yalnız ilk iki** `/` işarəsində bölür (Left-most delimiter, iki dəfə) | `Home Category / Tableware / Porcelain/Ceramics` → `Home Category` · `Tableware` · `Porcelain/Ceramics` (bütöv qalır) |
| 15 | `Boş 3-cü səviyyəni doldur` | 3-cü səviyyə yoxdursa, 2-ci səviyyənin adını yazır (1 məhsul) | `RDW1570`: `Small Home  Appliances / Small Kitchen Appliances` → 3-cü səviyyə = `Small Kitchen Appliances` |
| 16 | `Kateqoriyada boşluqları təmizlə` | 3 səviyyədə baş/son və artıq boşluqları silir | `'Small Home  Appliances '` → `Small Home Appliances`. Unikal: 29 / 69 / 187 |
| 17 | `Kateqoriyanı böyük hərflə yaz` | Hamısını BÖYÜK hərflə yazır | `Home Category`, `home category` → `HOME CATEGORY`. Unikal: 12 / 27 / 81 |
| 18 | `& işarəsini AND et` | `' & '` → `' AND '` (boşluqsuz `H&C` toxunulmur) | `TV & AV` → `TV AND AV`. Unikal: **9 / 25 / 78** |
| 19 | `Entertainment yazılışını düzəlt` | Yazı səhvini düzəldir | `GAMING AND ENTARTAINMENT` → `GAMING AND ENTERTAINMENT` |
| 20 | `Təkrarları sil` | Kod üzrə təkrarları silir. Bu nöqtədə eyni kodlu sətirlər **tam eynidir** (skript yoxlayır) | 17 172 → **16 303** |
| 20 | `Sütunları sırala` | Sütunları rahat sıraya qoyur | — |

Kateqoriya 1 üzrə məhsul sayı: HOME CATEGORY 6 527, ACCESSORIES 3 320, SMALL HOME APPLIANCES 1 784, PHONES AND GADGETS 1 640, HOME APPLIANCES 1 435, IT 779, TV AND AV 516, GAMING AND ENTERTAINMENT 212, SERVICE SALES 90.

## 4. Satislar_hazirliq + Satislar (fakt cədvəli)

Nəticə: **521 177 + 607 459 = 1 128 636 sətir** (heç bir sətir silinmir), 14 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `2024 faylı`, `2025 faylı` | Hər faylı açır, `Sheet1` vərəqini seçir, 1-ci sətri başlıq edir | 521 177 və 607 459 sətir, 18 sütun |
| 1 | `İki ili birləşdir` | İki cədvəli alt-alta qoyur (**Append**). Sütun adları və sırası eynidir | → 1 128 636 sətir |
| 2 | `Sütun adlarını dəyiş` | Adları sadələşdirir | `Mehsulı kodu` → `Məhsul kodu`, `Satış Miqdar` → `Miqdar`, `Gross_sales` → `Brutto satış` |
| 3 | `Tipləri təyin et` | Kodlar mətn, məbləğlər onluq ədəd, miqdar və invoys tam ədəd | `0230120002` **mətn** qalır (rəqəm olsaydı `230120002` olardı və kataloqla tutmazdı) |
| 4 | `Tarixi çevir` | Mətni tarixə çevirir, format açıq yazılır: `dd.MM.yyyy` | `"28.04.2024"` → 28 Aprel 2024. Oxunmayan 0. Aralıq 2024-01-01 — 2025-12-31 |
| 5 | `Mağaza kodunu standartlaşdır` | `Magazalar` ilə eyni qayda: `BE-` + 3 rəqəm | `BE-101` → `BE-101` (satışda kodlar onsuz da təmizdir, amma qayda eyni olmalıdır). 35 mağaza |
| 6 | `Məhsul kodunda boşluqları sil` | `Mehsullar` ilə eyni qayda (Trim) | dəyişən 0 |
| 7 | `Öndəki apostrofu sil` | `Mehsullar` ilə eyni qayda | dəyişən 0 |
| 8 | `Öndəki Kod sözünü sil` | `Mehsullar` ilə eyni qayda | dəyişən 0 |
| 9 | `Ödəmə tipini təmizlə` | Boşluqları silir, boş xananı `Naməlum` edir | boş → `Naməlum` (2 277 sətir) |
| — | *(burada `Satislar_hazirliq` bitir, `Satislar` başlayır: `Mənbə = Satislar_hazirliq`)* | | |
| 10 | `Ödəmə xəritəsi ilə birləşdir`, `Ödəmə növünü aç` | `Odeme_tipi_xeritesi` ilə birləşdirir, `Ödəmə tip əsas` sütununu açır | `POST_TERMINAL` → `Nağd`, `KREDIT` → `Kredit` |
| 11 | `Tapılmayan ödəməni Naməlum et` | Xəritədə olmayan (boş ödəmə tipli) sətirlərə `Naməlum` yazır | 2 277 sətir |
| 12 | `Endirim cəmini hesabla` | Yeni sütun `Endirim` = `Endirim1` + … + `Endirim6` | `Endirim1 = 120`, qalanları 0 → `Endirim = 120` |
| 13 | `Xalis satışı hesabla` | Yeni sütun `Xalis satış` = `Brutto satış` − `Endirim` | `2199 − 100` → `2099` |
| 14 | `Qaytarma bayrağı əlavə et` | Yeni sütun `Qaytarma?`: `Return` → `Bəli`, `Sales` → `Xeyr` | Bəli 33 563, Xeyr 1 095 073 |
| 15 | `Lazımsız sütunları sil` | 6 endirim sütunu, `Satıcı bonus`, `Hereketin adı` silinir | 22 → 14 sütun (18 xam + 4 yeni − 8) |

Son sütunlar: `Ödəmə tipi`, `İnvoys nömrəsi`, `Satış tarixi`, `Sənəd nömrəsi` (çek), `Məhsul kodu`, `Müştəri kodu`, `Brutto satış`, `Miqdar`, `Maya dəyəri`, `Mağaza kodu`, `Ödəmə tip əsas`, `Endirim`, `Xalis satış`, `Qaytarma?`.

---

## Qəbul edilən qərarlar (hansı qərarı niyə verdim)

| # | Sual | Qərar | Niyə |
|---|---|---|---|
| Q1 | "Ümumi satış" hansı rəqəmdir? | **Xalis satış** = `Gross_sales` − bütün 6 endirim | Mağazaya real daxil olan pul endirimdən sonrakı məbləğdir. Brutto (403,6 mln) endirimləri (32,5 mln) "gəlir" kimi göstərərdi. Brutto da cədvəldə qalır, istəsən ayrıca göstərilə bilər |
| Q2 | Qaytarmalar (33 563 sətir) | **Silinmir.** Mənfi rəqəmlə qalır + `Qaytarma?` bayrağı | Mənfi miqdar və məbləğ cəmi avtomatik "qaytarma çıxılmış" edir. Bayraq isə "qaytarma nə qədərdir?" sualına bir filtrlə cavab verir |
| Q3 | "Demək olar ki, təkrar" 41 919 sətir (invoysdan başqa hər şey eyni) | **Saxlanır** | Hər sətrin `İnvoys nömrəsi` fərqlidir və ardıcıldır (eyni məhsulun kassada ayrı-ayrı oxudulması kimi). Tam eyni sətir 0-dır. Silsəydik, real satışı silmək riski olardı |
| Q4 | Mağaza adı necə düzəlsin? | **35 mağaza üçün açıq xəritə** (Kod → Ad, Şəhər, Format). `Text.Proper` yox | `Text.Proper` `ş.` → `Ş.` edir və `İ` hərfini poza bilər. Latın variantları (`Xacmaz s. Magazasi`) isə heç bir funksiya ilə düzəlmir. 35 sətirlik siyahı ən etibarlı və ən aydın yoldur |
| Q5 | Təkrar mağazalardan hansı ad saxlanır? | **Azərbaycan hərfləri ilə düz yazılmış ad** | `BE-122`: `Xaçmaz ş. Mağazası` (✔) / `Xacmaz s. Magazasi`; `BE-124`: `Xırdalan ş. 2 saylı Mağaza` (✔) / `Xirdalan s. 2 sayli Magaza`; `BE-127`: `Bərdə ş. Mağazası` (✔) / `Berde s. Magazasi`; `BE-305`: `İsmayıllı Mağazası` (✔) / `Ismayilli Magazasi`. Latın variant klaviatura məhdudiyyətinin nəticəsidir, rəsmi yazılış deyil |
| Q6 | Digər adlar | Yalnız yazılış düzəldi, söz dəyişmədi | `Xırdalan ş. mağ.` → `Xırdalan ş. Mağazası`, `Sumqayit S. 2sayli Magaza` → `Sumqayıt ş. 2 saylı Mağaza`, `Ukrayna dairesi magazasi` → `Ukrayna dairəsi Mağazası`, `28 May  Magazası` → `28 May Mağazası`, `ÇIRAĞAN MAĞAZASI` → `Çırağan Mağazası` |
| Q7 | Şəhər | Addan çıxarılır. **Onlayn mağaza → `Onlayn`**, **Xırdalan ayrıca şəhər**, **`BE-302` Çırağan → `Naməlum`** | Çırağan adından şəhər bilinmir, uydurmamaq üçün `Naməlum`. Bakı rayonları (Azadlıq, Əhmədli, Zabrat, Mərdəkan, 28 May, Ukrayna dairəsi …) və 6 ekspress mağaza (Qala, Y.Günəşli, İnşaatçılar, Qarayev, H.Aslanov, Tbilisi) **Bakı** yazılıb. Bu, datadan yox, ümumi bilikdəndir. `Tbilisi` = Bakıdakı Tbilisi prospekti kimi qəbul edilib (yoxlanmayıb) |
| Q8 | Format | Adda `Ekspress` → Ekspress (6), `Online` → Onlayn (1), qalanı Standart (28) | Kodun ilk rəqəmi də bunu təsdiqləyir: 2xx kodlar = onlayn + 6 ekspress. Python bu uyğunluğu `assert` ilə yoxlayır |
| Q9 | Ödəmə tipi | Faylda olduğu kimi: `POST_TERMINAL` → `Nağd`. Yalnız boşluq və `Nəğd` → `Nağd` düzəlişi | Xəritə şirkətin öz faylıdır, mənbə budur. **Qeyd:** POS-terminal adətən kartla ödənişdir. Əgər bu doğrudursa, "Nağd" rəqəmi (647 081 sətir) əslində 350 218 nağd + 296 863 POS-dur. Orijinal kod `Ödəmə tipi` sütununda qalır, ona görə lazım olsa ayrıca göstərmək olar |
| Q10 | Boş ödəmə tipi (2 277 sətir) | `Naməlum` | Silmək satışı itirərdi. 2 238-i qaytarmadır, ona görə `Naməlum` qrupunun xalis cəmi mənfidir (−1,09 mln AZN) |
| Q11 | Brend və kateqoriya hansı hərf ölçüsündə? | **BÖYÜK hərf** (`Text.Upper(_, "en-US")`) | Ən sadə və Python ilə M-də **eyni nəticə verən** qayda. `Text.Proper` `IT` → `It`, `TV` → `Tv` edərdi. "Ən çox işlənən yazılışı seç" qaydası isə M-də qruplaşdırma tələb edir (çətin). `"en-US"` vacibdir: kompüterin dili Azərbaycan dilidirsə, `Text.Upper("i")` → `İ` olar və Python ilə üst-üstə düşməz |
| Q12 | `&` yoxsa `And`? | **`AND`** | Səviyyə 1-də `And` yazılışı açıq çoxluqdadır (`Phones And Gadgets` 1 511 / `Phones & Gadgets` 48). Bir qayda bütün səviyyələrə tətbiq olunur, ona görə 2-ci səviyyədə `Phones & Tabs` da `PHONES AND TABS` olur |
| Q13 | 2 səviyyəli kateqoriya (1 məhsul) | 3-cü səviyyə = 2-ci səviyyə | Boş qalsaydı, drill-down-da `(Blank)` görünərdi. Bu addım təmizləmədən **əvvəl** gəlir ki, 3-cü səviyyə də eyni qaydalarla təmizlənsin |
| Q14 | `Entartainment` | → `ENTERTAINMENT` | Açıq yazı səhvidir: 3-cü səviyyədə eyni söz düz yazılıb (`Gaming And Entertainment Accs`) |
| Q15 | Brendsizlər | Hamısı → `Brendsiz` | 8 yazılış eyni mənadır. `Brendsiz` adi hərflə yazılıb ki, böyük hərfli real brendlərdən fərqlənsin |
| Q16 | Məhsul kodunun hərf ölçüsü | **Dəyişmir** | Yalnız hərf ölçüsü ilə fərqlənən iki kod yoxdur (skript `assert` ilə yoxlayır). Kodu dəyişmək satışla uyğunluğu poza bilərdi |
| Q17 | Bağlanmayan sətirlər | **Silinmir, sayılır** | Tapşırıq "uyğunlaşmayan sətirləri say" deyir (6-cı sual). Power BI bunları vizuallarda `(Blank)` kimi göstərəcək |
| Q18 | Silinən sütunlar | `Endirim1`–`Endirim6` (cəmi `Endirim` sütunundadır), `Satıcı bonus` (5 743 boş mətn, analizə lazım deyil), `Hereketin adı` (`Qaytarma?` onu əvəz edir) | Model sadə qalsın. `Müştəri kodu` toxunulmadan saxlanılıb (müştəri cədvəli yoxdur, amma bonus analiz üçün lazım ola bilər) |

### Kəşfiyyatla fərq: brend sayı
Kəşfiyyat "352 real brend" demişdi. Bu, yalnız Trim + boşluq + BÖYÜK hərfdən sonrakı saydır (Addım 11). Sonra 2 addım da var: gizli nöqtəli `İ` düzəlişi 4 təkrar yazılışı birləşdirir (352 → 348), brendsiz 8 yazılış bir qrup olur (348 → 341). Yekun: **340 real brend + `Brendsiz`**.

---

## Rəqəmlərlə nəticə — yekun yoxlama (Power BI ilə müqayisə üçün)

Bütün rəqəmlər `02_temizleme.py`-nin çıxışından götürülüb. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli bir addım fərqli işləyib.

### Cədvəllər və açarlar
**Açar (key)** = iki cədvəli birləşdirən ortaq sütun. "Bağlanmayan sətir" = satışdakı kodun ölçü cədvəlində tapılmaması.

| Cədvəl | Sətir | Açar | Açar unikaldırmı |
|---|---|---|---|
| Satislar | 1 128 636 | `İnvoys nömrəsi` | Bəli |
| Magazalar | 35 | `Mağaza kodu` | Bəli |
| Mehsullar | 16 303 | `Məhsul kodu` | Bəli (hərf ölçüsünə baxmadan da) |

| Əlaqə | Bağlanmayan satış sətri | Onların məbləği |
|---|---|---|
| `Satislar[Mağaza kodu]` → `Magazalar[Mağaza kodu]` | **0** (xam halda 631 512 idi) | 0 AZN |
| `Satislar[Məhsul kodu]` → `Mehsullar[Məhsul kodu]` | **2** (xam halda 293 530 idi) | 69 AZN (brutto = xalis) |

Bağlanmayan 2 sətir — hər ikisində məhsul kodu **boşdur**:

| Tarix | Çek (`Sənəd nömrəsi`) | Mağaza | Xalis satış | Miqdar |
|---|---|---|---|---|
| 2025-06-16 | `BE-1243495405` | `BE-124` | 40 AZN | 1 |
| 2025-08-17 | `BE-1193590859` | `BE-119` | 29 AZN | 1 |

Əks istiqamət: satışı olmayan mağaza 0, satışı olmayan məhsul 0.

### Cavab açarı (il üzrə)

| Göstərici | 2024 | 2025 | Cəmi |
|---|---|---|---|
| Sətir sayı (əməliyyat sayı) | 521 177 | 607 459 | **1 128 636** |
| Qaytarma sətri (`Qaytarma? = Bəli`) | 16 419 | 17 144 | 33 563 |
| Brutto satış (AZN) | 181 842 351,00 | 221 766 781,00 | 403 609 132,00 |
| Endirim (AZN) | 12 960 498,00 | 19 507 229,38 | 32 467 727,38 |
| **Xalis satış (AZN)** = "Ümumi satış" | **168 881 853,00** | **202 259 551,62** | **371 141 404,62** |
| Qaytarmaların xalis cəmi (AZN) | −7 269 001,00 | −7 929 197,90 | −15 198 198,90 |
| Miqdar (ədəd, qaytarma çıxılmış) | 497 897 | 581 619 | 1 079 516 |
| Unikal çek (`Sənəd nömrəsi`) | 324 327 | 373 924 | 698 251 |

Əlavə yoxlama rəqəmləri:

| Göstərici | Dəyər |
|---|---|
| Qaytarmasız (yalnız `Qaytarma? = Xeyr`) xalis satış | 386 339 603,52 AZN |
| Orta çek = Xalis satış / sətir sayı | 328,84 AZN |
| `Ödəmə tip əsas` üzrə xalis satış: Kredit / Nağd / Naməlum | 220 193 575,00 / 152 033 265,72 / −1 085 436,10 AZN |
| `Ödəmə tip əsas` üzrə sətir: Nağd / Kredit / Naməlum | 647 081 / 479 278 / 2 277 |
| 2025-ci il artımı (xalis, YoY) | 202 259 551,62 / 168 881 853,00 − 1 ≈ **+19,8%** |

Kəşfiyyatla müqayisə: brutto (403 609 132), endirim (32 467 727) və miqdar (1 079 516) `01_kesfiyyat.md`-dəki rəqəmlərlə eynidir — skript bunu `assert` ilə yoxlayır.

---

## Power BI-da necə istifadə etmək (addım-addım)

> **Vacib:** xam data GitHub-da **yoxdur** (çox böyükdür, `.gitignore`-dadır). Windows kompüterə `4. Elektornika şəbəkəsi\Elektornika şəbəkəsi\` qovluğunu ayrıca köçür (zip-dən aç). İçində `2024 Satışlar.xlsx`, `2025 Satışlar.xlsx`, `Magaza_map.xlsx`, `Mehsullar.xlsx`, `Odeme tipi map.xlsx` olmalıdır. **Fayl adlarını dəyişmə** (`Satışlar`-dakı `ş` də daxil).

**Sıra vacibdir:** əvvəl parametr, sonra köməkçilər, ən sonda əsas sorğular. Əsas sorğular köməkçilərə istinad edir. Köməkçi hələ yoxdursa, Power BI xəta verəcək: `The name 'Magaza_xeritesi' wasn't recognized`.

Sıra: `DataQovluq` → `Magaza_xeritesi` → `Odeme_tipi_xeritesi` → `Satislar_hazirliq` → `Magazalar` → `Mehsullar` → `Satislar`.

☐ 1. Power BI Desktop-u aç → **Home → Transform data**. Power Query Editor pəncərəsi açılır.

☐ 2. **Parametri yarat.** Power Query Editor-də **Home → Manage Parameters → New Parameter**:
- Name: `DataQovluq` (hərfi-hərfinə belə)
- Type: `Text`
- Current Value: öz kompüterindəki yol, **sonunda `\` ilə**. Məs. `C:\Users\Ali\Desktop\data-analytics-aztu-practice\4. Elektornika şəbəkəsi\Elektornika şəbəkəsi\`
- OK.

(Alternativ: `DataQovluq.m`-in mətnini 3-cü addımdakı kimi Blank Query-yə yapışdır və içindəki yolu dəyiş.)

☐ 3. **Hər köməkçi sorğu üçün** (`Magaza_xeritesi`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq`):
1. **Home → New Source → Blank Query** (Get Data → Blank Query ilə eynidir).
2. **Home → Advanced Editor**. İçindəki hər şeyi sil, `.m` faylının bütün mətnini yapışdır → **Done**.
3. Sağda **Query Settings → Properties → Name**-ə fayl adını yaz (məs. `Magaza_xeritesi`, `.m`-siz).
4. Solda sorğunun adına sağ klik → **Enable load**-un yanındakı işarəni götür. Ad *kursivlə* görünəcək, yəni modelə yüklənmir.

☐ 4. **Hər əsas sorğu üçün** (`Magazalar`, `Mehsullar`, `Satislar`): 3-cü addımın 1–3-cü bəndlərini təkrarla. Enable load **açıq** qalsın.

☐ 5. **Privacy (məxfilik) sualı çıxsa.** Sarı zolaqda "Information is required about data privacy" yazılsa: **Continue** → bütün mənbələr üçün eyni səviyyəni seç (məs. **Organizational**) → **Save**. Yenə də `Formula.Firewall` xətası çıxsa: **File → Options and settings → Options → CURRENT FILE → Privacy → "Ignore the Privacy Levels and potentially improve performance"** → OK.

☐ 6. **Yoxla.** Hər sorğunu seç. Sağdakı **Applied Steps**-də Azərbaycanca addım adlarını görəcəksən.
- Siyahıda `Changed Type` adlı avtomatik addım **olmamalıdır**. Varsa, onu sil (✕) — o, məhsul kodunu rəqəmə çevirib öndəki `0`-ı itirə bilər.
- **View → Column quality**-ni işarələ. Aşağıda "Column profiling based on top 1000 rows" yazısına bas → **based on entire data set** (satışda yavaş ola bilər).
- Hər sütunda **Error = 0%** olmalıdır. Error varsa, həmin addıma bas və xətalı xananı aç.

☐ 7. **Home → Close & Apply.** Satış 1,1 mln sətirdir, yükləmə bir neçə dəqiqə çəkə bilər.

☐ 8. **Sətir saylarını müqayisə et.** Solda **Table view**-a keç (cədvəl ikonu) və cədvəli seç. Aşağı solda yazılan sətir sayı belə olmalıdır: Satislar **1 128 636**, Magazalar **35**, Mehsullar **16 303**.

☐ 9. (İstəyə görə) Sürətli yoxlama: hesabat səhifəsinə **Card** vizualı qoy, `Xalis satış` sahəsini at → Sum. **371 141 404,62** görməlisən. Filter-də `Qaytarma? = Bəli` seçsən: **−15 198 198,90**.

☐ 10. **Yol dəyişəndə** (başqa kompüter): yalnız **Home → Transform data → Edit parameters → DataQovluq**-u dəyiş → **Refresh**. Heç bir sorğuya toxunmaq lazım deyil.

## Ən çətin 3 problem (təqdimat üçün)

1. **Eyni mağaza kodu 7 cür yazılıb.** `BE-101`, `BE-103 ` (sonda boşluq), `BE305`, `BE - 203`, `BE_308`, `be-143`, hətta sadəcə `305` (rəqəm). Xam halda satışın **56%**-i heç bir mağazaya bağlanmırdı. Həll: koddan yalnız rəqəmləri götürdük və `BE-` + 3 rəqəm formasına saldıq (`Text.Select` + `Text.PadStart`). Nəticə: 38 yazılış → 35 mağaza, bağlanmayan satış 0. Üstəlik 4 mağaza həm düz Azərbaycanca, həm latın hərfləri ilə iki dəfə yazılmışdı (`Xaçmaz ş. Mağazası` / `Xacmaz s. Magazasi`). Düzgün adı xəritə ilə saxladıq.
2. **Məhsul kodunun tipi və "zibili".** Kataloqda 4 930 kod rəqəm, qalanı mətn idi; 699 kodun kənarında boşluq, 357-nin önündə `'`, 349-un önündə `Kod:` vardı. Satışda isə 104 kod `0` ilə başlayır (`0230120002`) — rəqəmə çevrilsəydi `0` itərdi. Həll: kodu **mətn** saxladıq, sonra 3 addımda (Trim → `'` → `Kod:`) təmizlədik. Bağlanmayan satış 293 530 sətirdən **2**-yə düşdü (onların da kodu ümumiyyətlə boşdur).
3. **Kateqoriya yolu və brendlər.** Kateqoriya `Home Category / Tableware / Porcelain/Ceramics` kimi yazılıb: 3-cü səviyyənin adında da `/` var. Adi "hər `/`-də böl" `Ceramics`-i ayrıca sütuna atardı. Həll: yalnız ilk iki `/`-də böldük. Üstəlik hərf ölçüsü və `&`/`And` qarışığı səviyyə 1-də 29 adı yaratmışdı, real isə 9-dur. Brend 936 cür yazılıb (`Acer`/`ACER`/`acer`), real 340 brend + brendsizlər 8 cür. Gizli tələ: `Vi̇lla` sözündəki `i` əslində `i` + görünməz nöqtədir və böyük hərfə çevriləndə `VİLLA` ilə eyni olmur — ayrıca addımla düzəltdik.

(Əlavə: kəşfiyyatda tapılan 41 919 "demək olar ki, təkrar" satış sətrini silmədik — hər birinin invoys nömrəsi fərqlidir.)

## Yeni terminlər
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yaradır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir, hər addım əvvəlkinin nəticəsini götürür.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adlarımız orada görünür.
- **Parametr** — bir dəfə yazılıb hər yerdə istifadə olunan dəyər (burada qovluq yolu). Kompüter dəyişəndə yalnız onu dəyişirsən.
- **Append** — iki cədvəli alt-alta birləşdirmək (2024 + 2025).
- **Merge (birləşdirmə)** — iki cədvəli ortaq sütun üzrə yan-yana birləşdirmək (Excel-dəki VLOOKUP kimi).
- **Xəritə cədvəli (mapping)** — "kod → düzgün ad" siyahısı.
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Köməkçi sorğular yüklənmir, yalnız başqa sorğulara kömək edir.
- **Formula.Firewall** — Power BI-ın təhlükəsizlik yoxlaması: fayl açan sorğu fayl açan başqa sorğu ilə qarışanda xəta verir. Həlli: sorğunu ikiyə bölmək.
- **Brutto / xalis satış** — brutto = endirimdən əvvəlki məbləğ; xalis = endirim çıxılandan sonra.
- **Bayraq sütunu (flag)** — sətri "işarələyən" `Bəli`/`Xeyr` sütunu (burada `Qaytarma?`).
- **Null** — "dəyər yoxdur". Boş mətn (`""`) ilə eyni deyil, mətn funksiyaları null-da xəta verə bilər.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-da alınan rəqəmləri bunlarla yoxlayırıq.
- **assert** — Python-da "bu doğru olmalıdır" yoxlaması. Doğru deyilsə, skript dayanır.

## Təqdimatda belə deyə bilərsən
> Mən təmizləməni iki dəfə, eyni addımlarla etdim: Python-da düzgün rəqəmləri (cavab açarını) almaq üçün, Power Query-də isə Power BI üçün. Hər addımın adı Azərbaycancadır və nə etdiyini deyir, məsələn "Kodları standartlaşdır".
> Ən böyük problem kodlar idi: mağaza kodu 7 cür yazılmışdı, məhsul kodu isə gah rəqəm, gah mətn idi, önündə `'` və `Kod:` vardı. Xam halda satışın yarısından çoxu heç bir mağazaya bağlanmırdı. Təmizləmədən sonra mağazaya bağlanmayan satış 0, məhsula bağlanmayan isə 2 sətir (69 AZN) qaldı — onların kodu ümumiyyətlə boşdur.
> Satış kimi endirimdən sonrakı xalis məbləği götürdüm: 2 ildə 371,1 mln AZN. Qaytarmaları silmədim, mənfi rəqəm kimi saxlayıb ayrıca bayraqla işarələdim.

## Power BI-da sən nə etməlisən
Yuxarıdakı "Power BI-da necə istifadə etmək" bölməsindəki ☐ 1–10 addımları. Ən vacibləri:
☐ `DataQovluq` parametrini öz yolunla yarat (sonda `\`)
☐ 3 köməkçi sorğuda **Enable load**-u söndür
☐ Close & Apply-dan sonra sətir saylarını (1 128 636 / 35 / 16 303) və `Xalis satış` cəmini (371 141 404,62) yoxla

## Yoxlanmayanlar
- **M kodu burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. `.m` faylları mətn kimi yazılıb. Yalnız sadə yoxlama edilib: mötərizələr balanslıdır, hər addım adı unikaldır və istinad olunan addımların hamısı mövcuddur. Python-dakı xəritə (35 mağaza) və brendsiz siyahısı `.m` fayllarındakı ilə skriptlə müqayisə olunub — eynidir. **Power BI-da xəta çıxsa, xəta mətnini (və hansı sorğu və addımda çıxdığını) Claude-a göndər.**
- Ən riskli M yerləri (ilk bunlara bax):
  - `Date.FromText(_, [Format = "dd.MM.yyyy", Culture = "en-US"])` — çox köhnə Power BI versiyalarında `Format` seçimi olmaya bilər.
  - `Splitter.SplitTextByEachDelimiter({"/", "/"}, ...)` — 3-cü sütunda `Porcelain/Ceramics` bütöv qalmalıdır; `Kateqoriya 3`-də `CERAMICS` tək görünsə, bu addım fərqli işləyib.
  - `Mehsullar` Addım 15 (`Table.ReplaceValue` sətir funksiyaları ilə) — `RDW1570` məhsulunda `Kateqoriya 3 = SMALL KITCHEN APPLIANCES` olmalıdır.
  - Rəqəm kimi saxlanmış 13 rəqəmli kodun (`8027785070464`) mətnə çevriləndə elmi formata (`8.03E+12`) düşməməsi. Düşsə, satış həmin kodlarla tutmayacaq.
  - `Formula.Firewall` / Privacy: satış buna görə ikiyə bölünüb. Yenə çıxsa, yuxarıdakı 5-ci addıma bax.
- Python-un `str.upper()` funksiyası ilə Power Query-nin `Text.Upper(_, "en-US")` funksiyasının bütün 654 brend yazılışında eyni nəticə verməsi **yoxlanmayıb** (brendlərdə ASCII-dən başqa yalnız Azərbaycan hərfləri, 2 kiril hərfi və `—` var).
- Bakı rayonlarının və ekspress mağazaların Bakıda olması, `Tbilisi` = Bakıdakı Tbilisi prospekti — ümumi bilikdəndir, datadan yoxlanmayıb. `BE-302` Çırağan-ın şəhəri məlum deyil.
- `POST_TERMINAL`-ın həqiqətən nağd olduğu yoxlanmayıb (bax Q9).
- 41 919 "demək olar ki, təkrar" sətrin həqiqətən ayrı alış olduğu sübut olunmayıb (bax Q3).
- `Müştəri kodu` təmizlənməyib (97 forma, `K-555` və s.) — model üçün lazım deyil.
