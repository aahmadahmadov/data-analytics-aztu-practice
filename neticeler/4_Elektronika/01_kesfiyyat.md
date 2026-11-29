# Kəşfiyyat (datanı tanımaq) — 4_Elektronika

## Qısaca (3 cümlə)
5 Excel faylını oxudum (2 illik satış faylı, mağazalar, məhsullar, ödəmə tipi) və heç birini dəyişmədim. Satışda 2 ildə **1 128 636 sətir** var. Satış faylının özü nisbətən təmizdir, əsas "çirk" ölçü cədvəllərindədir: mağaza kodu 7 formada yazılıb, 4 mağaza təkrarlanır, məhsul kataloqunda 869 təkrar kod, 352 brend 936 cür yazılıb, kateqoriyalar böyük-kiçik hərf və `&`/`And` ilə qarışıqdır.
Xam halda satışın 56%-i heç bir mağazaya, 26%-i heç bir məhsula bağlanmır. Kodlar standart formaya salınanda mağazada 0, məhsulda isə yalnız 2 sətir (69 AZN) bağlanmadan qalır.

## Nə üçün lazımdır?
Fikirləş ki, sənə üç ayrı şöbədən dəftər veriblər. Kassa `BE-101` yazır, mağaza siyahısını tutan isə `BE101`, `be-117`, `BE - 203`, hətta sadəcə `305` yazıb. Kompüter üçün bunlar fərqli kodlardır. Ona görə satışın yarısı "heç bir mağazaya aid deyil" kimi görünür.
Kəşfiyyat = təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısını tutmaq. 2-ci mərhələ (təmizləmə) bu siyahını addım-addım icra edəcək.

## Necə etdik (addım-addım)
Skript: `neticeler/4_Elektronika/scripts/01_kesfiyyat.py` (yalnız oxuyur, heç nə yazmır). Repo kökündən işə salmaq:
```bash
.venv/bin/python neticeler/4_Elektronika/scripts/01_kesfiyyat.py
```
Tam dataya baxır, nümunə götürmür. Satış faylları böyükdür (47 + 56 MB), ona görə skript **təxminən 1,5–2 dəqiqə** çəkir. Hər fayl yalnız bir dəfə oxunur.

1. **Bütün vərəqlərə baxdıq.** `openpyxl` ilə hər faylın vərəqlərini və ölçüsünü yoxladıq. Hər faylda yalnız 1 vərəq var: satışlarda `Sheet1`, mağazalarda `Mağazalar`, məhsullarda `Mehsullar`, ödəmədə `Sheet1`. Gizli vərəq yoxdur.
2. **Boş mətnləri ayrıca saydıq.** `pd.read_excel(..., keep_default_na=False)` istifadə etdik. Bu sətir pandas-a deyir: "`N/A`, `-` kimi mətnləri öz-özünə silmə, olduğu kimi saxla". Beləcə `N/A` yazılmış brendləri də saya bildik.
3. **"Forma" yoxlaması.** Hər dəyəri şablona çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Məsələn `BE-101` → `AA-999`, `be-117` → `aa-999`, `BE - 203` → `AA - 999`. Bir sütunda neçə forma varsa, o qədər yazılış növü var.
4. **Açarları pillə-pillə yoxladıq.** Əvvəl xam halda, sonra hər dəfə bir təmizləmə qaydası əlavə edərək. Beləcə hər qaydanın neçə sətri "xilas etdiyini" gördük (bax "Açar uyğunluğu").
5. **Hərf ölçüsünü `upper()` ilə müqayisə etdik, `lower()` ilə yox.** Azərbaycan `İ` hərfi `lower()`-də `i̇` olur (gizli nöqtə ilə). Bu, datada da var: `VİLLA D'ESTE` və `Vi̇lla D'Este`.

## Fayllar və modeldəki rolu

| Fayl | Nə var | Sətir × sütun | Modeldə rolu |
|---|---|---|---|
| `2024 Satışlar.xlsx` | Hər satış/qaytarma sətri: tarix, çek (sənəd), məhsul, müştəri, mağaza, ödəmə tipi, `Gross_sales`, miqdar, 6 endirim, maya dəyəri, satıcı bonusu | 521 177 × 18 | **Fakt cədvəli** (Satış) |
| `2025 Satışlar.xlsx` | Eyni 18 sütun, eyni sıra ilə | 607 459 × 18 | **Fakt cədvəli** (2024 ilə birləşdirilir) |
| `Magaza_map.xlsx` | Mağaza adı + mağaza kodu | 39 × 2 → 35 unikal mağaza | **Ölçü cədvəli** (Mağazalar) |
| `Mehsullar.xlsx` | Brend, kateqoriya yolu (`ad1 / ad2 / ad3`), məhsul kodu | Excel-də 17 240 sətir → 17 173 data sətri → 16 303 unikal kod (+1 kodsuz sətir) | **Ölçü cədvəli** (Məhsullar) |
| `Odeme tipi map.xlsx` | `KREDIT`/`NAGD`/`POST_TERMINAL` → `Kredit`/`Nəğd` | 3 × 2 | Köməkçi cədvəl (tapşırıqda yoxdur, istəyə görə) |

**Fakt cədvəli** = hər hadisənin (burada hər satış sətrinin) bir sətir olduğu əsas cədvəl.
**Ölçü cədvəli** (dimension) = fakt cədvəlindəki kodları "izah edən" kataloq. Məsələn, `BE-104` kodunun "Nərimanov Mağazası" olduğunu göstərir.

Satış faylları haqqında əsas faktlar:
- 2024 və 2025 fayllarının **sütun adları və sırası eynidir**. Yalnız `Endirim2` və `Endirim3` 2024-də tam ədəd, 2025-də onluq ədəddir. Birləşdirmə (Append) problem yaratmayacaq.
- Tarix aralığı: **2024-01-01 — 2025-12-31**. 2024-də 366, 2025-də 365 gün var, yəni heç bir gün buraxılmayıb. Hər sətrin tarixi öz faylının ilinə düşür.
- `İnvoys nömrəsi` hər sətirdə unikaldır (1 128 636 / 1 128 636). İki il arasında ortaq invoys və ya çek yoxdur.
- `Sənəd nömrəsi` = çek nömrəsi. Unikal çek sayı: **698 251**. Bir çekdə bir neçə məhsul ola bilər. Çek nömrəsi mağaza kodu ilə başlayır (`BE-1012893747` → `BE-101`): 1 128 630 sətirdə bu belədir.
- Mağaza kodları satışda tam təmizdir: hamısı `BE-999` formasındadır. 2024-də 31, 2025-də 35 mağaza var. `BE-141`, `BE-142`, `BE-143`, `BE-144` yalnız 2025-də var (yeni açılmış mağazalar).

Cəmlər (skript çıxışından, AZN):

| İl | Gross_sales (endirimsiz) | Endirim cəmi | Gross − endirim | Miqdar (ədəd) |
|---|---|---|---|---|
| 2024 | 181 842 351 | 12 960 498 | ≈168,88 mln | 497 897 |
| 2025 | 221 766 781 | 19 507 229 | ≈202,26 mln | 581 619 |
| Cəmi | 403 609 132 | 32 467 727 | 371 141 405 | 1 079 516 |

Bu cəmlərə qaytarmalar (mənfi rəqəmlər) **daxildir**. Qaytarmasız `Sales` sətirləri: 2024 — 189 722 180 AZN, 2025 — 230 455 693 AZN. Qaytarmalar: 2024 — −7 879 829 AZN, 2025 — −8 688 912 AZN.

## Tapılan problemlər ("çirkli data" siyahısı)

### Magaza_map.xlsx (Mağazalar)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| M1 | Mağaza kodu **7 formada** yazılıb | `BE-101` (17), `BE-103 ` (sonda boşluq, 7), `BE305` (tire yox, 5), `BE - 203` (5), `BE_308` (2), `be-143` (2), `305` (rəqəm, 1) | 22 / 39 sətir standart deyil | Kodu mətnə çevir → yalnız rəqəmləri saxla → `"BE-" & Text.PadStart(rəqəm, 3, "0")`. Nəticə: 35 kod, hamısı `BE-999` |
| M2 | Kod sütununda mətn və rəqəm qarışıqdır | `305` rəqəm, qalanları mətn | 1 | Sütunun tipini əvvəlcə **Text** et, sonra standartlaşdır |
| M3 | **Təkrar mağazalar** (eyni kod, fərqli ad) | `BE-122`: `Xaçmaz ş. Mağazası` / `Xacmaz s. Magazasi`; `BE-124`: `Xırdalan ş. 2 saylı Mağaza` / `Xirdalan s. 2 sayli Magaza`; `BE-127`: `Bərdə ş. Mağazası` / `Berde s. Magazasi`; `BE-305`: `İsmayıllı Mağazası` / `Ismayilli Magazasi` | 4 kod, 8 sətir → 4 artıq | Kod üzrə 1 sətir saxla. **Azərbaycan hərfləri ilə düz yazılmış adı saxla** (`Xaçmaz ş. Mağazası` və s.), çünki o, rəsmi yazılışdır. Ən sadə yol: adların mapping cədvəli və ya "əvvəl düz adı olan sətri sırala, sonra Remove Duplicates" |
| M4 | Adlarda artıq boşluq | `'  Bakıxanov Mağazası'`, `'  Zabrat Mağazası'`, `'Qara  Qarayev  Mağazası'`, `'Sumqayıt  ş.  3  saylı  Mağaza'` | Kənarda 2, içində 2+ boşluq 6 | `Text.Trim` + içdəki çoxlu boşluğu bir boşluğa endir |
| M5 | Hərf ölçüsü qarışıqdır | `ÇIRAĞAN MAĞAZASI`, `MƏRDƏKAN MAĞAZASI`, `ŞƏKI Ş. MAĞAZASI`, `EKSPRESS RAHATMARKET QALA`, `quba mağazası`, `şəmkir ş. mağazası`, `lənkəran ş. 2 saylı mağaza` | Tam böyük 4, kiçik hərflə başlayan 3 | `Text.Proper` **işlətmə** (`İ` pozula bilər, `ş.` → `Ş.` olar). 35 mağaza azdır: hər kod üçün düzgün adı əl ilə yazılmış **mapping cədvəli** (Kod → Ad, Şəhər, Format) ən etibarlı yoldur |
| M6 | Azərbaycan hərfləri əvəzinə latın hərfləri və qısaltmalar | `Insaatcilar Magazasi`, `Nerimanov Magazasi`, `Ukrayna dairesi magazasi`, `Sumqayit S. 2sayli Magaza`, `Xırdalan ş. mağ.`, `28 May  Magazası` | bir neçə ad | Eyni mapping cədvəli ilə düzəlt |
| M7 | Şəhər və Format sütunu yoxdur | Yalnız ad var | 35 mağaza | Mapping cədvəlinə iki sütun əlavə et (aşağıdakı təklifə bax) |

**Format** (addan çıxır, datadan sayılıb): `Ekspress` sözlü 6 mağaza (`BE-203`…`BE-208`), `Online` sözlü 1 (`BE-201`), qalan 28 → `Standart`. Kodun ilk rəqəmi də bunu təsdiq edir: 1xx = 24, 2xx = 7 (onlayn + 6 ekspress), 3xx = 4.

**Şəhər** (təklif, mağaza adına əsasən; datada şəhər sütunu yoxdur):

| Şəhər | Mağazalar |
|---|---|
| Bakı | `BE-101` Azadlıq, `BE-102` Əhmədli, `BE-103` İnşaatçılar, `BE-104` Nərimanov, `BE-105` Bakıxanov, `BE-116` Qara Qarayev, `BE-121` Mərdəkan, `BE-123` Zabrat, `BE-128` Ə.Rəcəbli, `BE-129` 28 May, `BE-144` Ukrayna dairəsi + 6 ekspress (`BE-203`…`BE-208`: Qala, Y.Günəşli, İnşaatçılar, Qarayev, H.Aslanov, Tbilisi) |
| Sumqayıt | `BE-308` (2 saylı), `BE-143` (3 saylı) |
| Xırdalan | `BE-117`, `BE-124` (2 saylı) |
| Gəncə | `BE-118`, `BE-141` (2 saylı) |
| Lənkəran | `BE-119`, `BE-142` (2 saylı) |
| Şəki | `BE-120`, `BE-130` (2 saylı) |
| Mingəçevir / Şəmkir / Xaçmaz / Bərdə / İsmayıllı / Quba | `BE-113` / `BE-114` / `BE-122` / `BE-127` / `BE-305` / `BE-306` |
| **Açıq sual** | `BE-302` "Çırağan Mağazası" — addan şəhər aydın deyil. `BE-201` "Online Satış" — şəhər yox, `Onlayn` yazmaq olar |

Bakı rayonlarının (Azadlıq, Zabrat, Mərdəkan …) Bakıya aid olması datadan yox, ümumi bilikdəndir. Xırdalanın ayrıca şəhər, yoxsa "Abşeron" kimi göstəriləcəyi də qərar tələb edir.

### Mehsullar.xlsx (Məhsullar)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| P1 | Başlıq 3-cü sətirdədir. Üstdə hesabat adı və boş sətir var | 1-ci sətir: `Məhsul kataloqu`, 2-ci sətir boş | 2 sətir | `Remove Top Rows` (2) → `Use First Row as Headers` |
| P2 | Ortada boş sətirlər, sonda yekun sətri | Boş sətir; son sətir `Cəmi: 17173 məhsul` | Tam boş 63, yekun 1 | Kodu boş olan sətirləri filtr et (bu həm boşları, həm yekunu atır) |
| P3 | Kodu və kateqoriyası boş, brendi `naməlum` olan sətir | `naməlum`, `''`, `''` | 1 | Sil (kodu yoxdur, heç nəyə bağlana bilməz). Bax "Açar uyğunluğu" — satışdakı 2 boş kodlu sətir məhz buna "yapışır" |
| P4 | **Kodun tipi qarışıqdır**: bəzi kodlar rəqəm, bəzisi mətn | `8027785070464` (rəqəm), `108K3EA` (mətn) | Rəqəm 4 930, mətn 12 243 | Sütunu **Text** et. Rəqəm kodların ən uzunu 13 rəqəmdir, yəni dəqiqlik itmir. Satışda isə bütün kodlar mətndir və 104 unikal kod `0` ilə başlayır (`0230120002`). Rəqəm tipində bu `0` itərdi |
| P5 | Kodun kənarında boşluq | `' FC8038/01'`, `'B1ZMI09505-19  '` | 699 | `Text.Trim` |
| P6 | Kodun önündə apostrof `'` (Excel-in "mətn" işarəsi səhvən dəyərə düşüb) | `'DL-C17`, `'6.295-772.0`, `'PS4/ST` | 357 | Öndəki `'`-i sil |
| P7 | Kodun önündə `Kod:` sözü | `Kod: TZXLFD-A01`, `Kod: A032 2/32GB BLUE` | 349 | Öndəki `Kod:` + boşluğu sil |
| P8 | **Təkrar məhsul kodları** | `A4/J90S`, `8691138229184` (3 dəfə) | Xam 781 təkrar; P4–P7-dən sonra **869** təkrar (849 kod, ən çox 3 dəfə). Tam eyni sətir: 518 | Kod təmizləndikdən **sonra** Remove Duplicates (kod üzrə). Nəticə: 16 303 məhsul. Təkrarlar arasında brend və ya kateqoriya ziddiyyəti yoxdur (bax P9–P11-dən sonrakı yoxlama) |
| P9 | Kodda kiçik hərflər var | `2110008700000000600001k`, `Gigaset A415 BLACK`, `RC-116mBLK` | Kataloqda 680 kod; satışda 329 unikal kod (81 815 sətir) | **Hərf ölçüsünü dəyişmə.** Yalnız hərf ölçüsü ilə fərqlənən iki fərqli kod yoxdur (0) və satışla kataloq arasında yalnız hərf ölçüsünə görə tutmayan kod da yoxdur (0) |
| P10 | Brend 936 cür yazılıb, real brend 352-dir | `ACER`/`Acer`/`acer`, `Apple`/`APPLE`/`apple`, `LG`/`lg` | 189 brendin birdən çox yazılışı var; 1 289 dəyərin kənarında boşluq var | Trim + çoxlu boşluğu sil + vahid hərf ölçüsü (məs. `Text.Upper`, ya da hər brend üçün ən çox işlənən yazılış). `İ` hərfinə diqqət: `VİLLA D'ESTE` / `Vi̇lla D'Este`, `İsma` / `i̇sma` |
| P11 | **Brendsiz məhsullar 8 cür** yazılıb | `NoBrand` 105, `Brendsiz` 105, `-` 96, `No brand` 93, `No Brand Name` 81, boş 20, `N/A` 10, `naməlum` 8 | 518 | Hamısını bir qrupa yığ: `Brendsiz` |
| P12 | Kateqoriya yolunda `/` ətrafında boşluq bəzən var, bəzən yox | `Home Category / Tableware / Glassware` və `Home Category/Kitchenware/Kitchen Accessories` | Boşluqsuz `/`: 1 879 (Porcelain/Ceramics daxil). İçində 2+ boşluq: 3 550 | Bölmədən sonra hər hissəni Trim et, çoxlu boşluğu sil |
| P13 | **3-cü səviyyənin adında `/` var** | `Home Category / Tableware / Porcelain/Ceramics` | 903 | Split Column by Delimiter → `/` → **Left-most delimiter** seçimi ilə **iki dəfə** böl: əvvəl `ad1` + qalan, sonra qalanı `ad2` + `ad3`. "Each occurrence" seçsən, `Ceramics` ayrıca sütuna düşəcək və ya itəcək |
| P14 | Bir kateqoriyada yalnız 2 səviyyə var | `Small Home  Appliances / Small Kitchen Appliances` | 1 | 3-cü səviyyəni boş saxla və ya 2-ci səviyyənin adını təkrarla. **Qərar ver** |
| P15 | Kateqoriya adlarında hərf ölçüsü və `&`/`And` qarışığı | `Home Category`/`HOME CATEGORY`/`home category`; `TV & AV`/`TV And AV`; `Phones & Gadgets`/`Phones And Gadgets` | Səviyyə 1: xam 32 ad → hərf ölçüsündən sonra 12 → `&`=`And` saydıqda **9**. Səviyyə 2: 70 → 28 → 26. Səviyyə 3: 187 → 81 → 78 (rəqəmlərə 1–2 boş dəyər daxildir) | Hər səviyyədə Trim + vahid hərf ölçüsü + `&` → `And` (və ya əksinə). 9 əsas kateqoriya: Accessories, Gaming And Entartainment, Home Appliances, Home Category, IT, Phones And Gadgets, Service Sales, Small Home Appliances, TV And AV |
| P16 | Yazı səhvi və kəsik adlar | `Entartainment` (düzü `Entertainment`; 3-cü səviyyədə `Gaming And Entertainment Accs` düz yazılıb), `Non Kitchen Sha` | 257 + 1 063 | İstəyə görə düzəlt (`Entertainment`). Düzəltsən, təqdimatda de |

Səviyyə 1 kateqoriyaların sətir sayı (kataloqda, təkrarlar daxil): Home Category 6 756, Accessories 3 516, Small Home Appliances 1 943, Phones And Gadgets 1 672, Home Appliances 1 507, IT 800, TV And AV 620, Gaming And Entartainment 257, Service Sales 101.

### Satış faylları (2024 + 2025)

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| S1 | Satış iki faylda | `2024 Satışlar.xlsx`, `2025 Satışlar.xlsx` | 521 177 + 607 459 | Hər ikisini yüklə → `Append Queries`. Və ya Folder ilə. Sütunlar eynidir |
| S2 | Tarix **mətn** kimi saxlanıb | `28.04.2024` (dd.MM.yyyy) | 1 128 636 (hamısı, 1 forma) | Tipini Date et, **Using Locale** → Azerbaijani və ya `en-GB` (gün.ay.il). Yoxsa ABŞ formatı ilə `04.05` = 5 Aprel oxunar. Skriptdə 0 oxunmayan tarix |
| S3 | **Qaytarmalar** satışla eyni cədvəldədir | `Hereketin adı = Return`, `Satış Miqdar = -1`, `Gross_sales = -1399`, çek `…RT` ilə bitir | 33 563 (2024: 16 419, 2025: 17 144). Hamısında miqdar mənfidir; 33 545-də məbləğ mənfi, 18-də 0 | Silmə. Mənfi rəqəmlər "Ümumi satış"-ı avtomatik **xalis** (qaytarma çıxılmış) edir. İstəsən ayrıca "Qaytarma məbləği" ölçüsü yaz. **Qərar ver** |
| S4 | Bir "məbləğ" sütunu yoxdur: brutto + 6 endirim | `Gross_sales = 1399`, `Endirim1 = 120` | `Endirim1` 460 880 sətirdə ≠0, `Endirim2` 5 531, `Endirim3` 53 653. **`Endirim4`–`Endirim6` hər yerdə 0-dır** | Təklif: "Ümumi satış" = `Gross_sales − (Endirim1 + … + Endirim6)` (xalis, 371,1 mln AZN). Alternativ: yalnız `Gross_sales` (403,6 mln AZN). **Qərar ver və təqdimatda de.** Endirim4–6 sütunlarını sil |
| S5 | `Gross_sales` sətrin cəmidir, vahid qiymət deyil | Miqdar 3, `Gross_sales` 2 397 (`HSU-12HTM03/R2-19`) | Miqdarı >1 olan sətirlər azdır | Miqdarla **vurma**. Sadəcə cəmlə |
| S6 | `Satıcı bonus` sütununda mətn və rəqəm qarışığı | Boş mətn `''` | 5 743 (2024: 5 706, 2025: 37) | Modelə lazım deyil → sil. Saxlasan, Decimal Number et (boş → null) |
| S7 | `Ödəmə tipi` boşdur | `''` | 2 277 (Return 2 238, Sales 39) | `Naməlum` ilə əvəz et (Replace Values). Ödəmə tipi modelin məcburi hissəsi deyil |
| S8 | `Mehsulı kodu` boşdur | `''` (16.06.2025, `BE-124`, 40 AZN; 17.08.2025, `BE-119`, 29 AZN) | 2 sətir, 69 AZN | Silmə. Bunlar 6-cı suala cavabdır: "məhsula bağlanmayan sətirlər" |
| S9 | Kod mətn kimi saxlanıb, amma rəqəmə oxşayır | `0230120002`, `8027785070464` | 196 066 sətir; 104 unikal kod `0` ilə başlayır | Tipi **Text** saxla. Power Query avtomatik `Changed Type` addımı bunu rəqəmə çevirsə, `0` itəcək və kodlar tutmayacaq |
| S10 | "Demək olar ki, təkrar" sətirlər: `İnvoys nömrəsi`-ndən başqa hər şey eyni | Çek `BE-1012733313`, `VIPZ M1001-2000`, 75 AZN — 3 sətir, invoys `3201826`, `3201827`, `3201828` | 67 471 sətir, 25 552 qrup → 41 919 "artıq". Qrupların median invoys fərqi 1 | **Silmə (təklif).** İnvoys nömrəsi hər sətirdə unikaldır və ardıcıldır. Bu, eyni məhsulun kassada ayrı-ayrı oxudulmasına bənzəyir (məs. 3 televizora 3 zəmanət). Tam təkrar sətir (bütün sütunlar eyni) **0**-dır. Bu qərarı təqdimatda izah et |
| S11 | Sıfır məbləğli satışlar | `03-110-06` 3 273, `PAKET-BE` 2 125, `VIPZ HEDIYYE` 296 | 5 777 `Sales` sətri | Saxla. Bunlar xidmət, paket və hədiyyə kodlarıdır. Ortalama çekə təsir edir — bunu bil |
| S12 | `Müştəri kodu` qarışıqdır | `K-555` 21 061 sətir (ehtimal ki, "anonim müştəri"), `ER` 479, `K` 3, sonda `.`/`..` 77, `***` 47, kiçik hərfli `k-` 68 | 97 forma | Modelə lazım deyil (müştəri ölçü cədvəli yoxdur). Bonus analizi üçün istifadə etsən, `K-555`-i ayrıca qrupla |
| S13 | Kiçik anomaliyalar | 6 çek `BE-` ilə yox, `STF-`/`SİF-` ilə başlayır; 3 `Return` sətrinin çeki `RT` ilə bitmir | 6 / 3 | Toxunma. Mağaza kodu bu sətirlərdə də doludur |
| S14 | `Maya dəyəri` = 0 | — | 102 314 | Tapşırıqda mənfəət tələb olunmur. Mənfəət hesablasan, bunu nəzərə al. **Yoxlanmayıb** |

### Odeme tipi map.xlsx

| # | Problem | Nümunə | Nə qədər sətir | Necə həll ediləcək (təklif) |
|---|---|---|---|---|
| O1 | Kodun sonunda boşluq | `'NAGD '` (satışda `'NAGD'`) | 1 / 3 | Trim. Trim olmasa satışın 350 218 sətri (bütün nağd) map-də tapılmır |
| O2 | Yazı səhvi | `Nəğd` (düzü `Nağd`) | 2 | `Nağd` ilə əvəz et |
| O3 | Məna sualı | `POST_TERMINAL` → `Nəğd`. POS-terminal adətən kartla ödənişdir | 1 | Mapping-i olduğu kimi saxla və ya `Kart` et. **Qərar ver** (bu fayl tapşırıqda yoxdur, ödəmə vizualı məcburi deyil) |

## Açar uyğunluğu

**Açar** (key) = iki cədvəli birləşdirən ortaq sütun. Məsələn, satışdakı `Mağaza kodu` mağazalar cədvəlindəki `Mağaza kodu` ilə eyni olmalıdır.

Hər addımda bir təmizləmə qaydası əlavə edilir. Rəqəmlər = satışın neçə sətri ölçü cədvəlində **tapılmır**.

| Açar | Qayda | Tapılmayan sətir | Unikal kod | Gross_sales |
|---|---|---|---|---|
| Satış → Mağazalar | xam (olduğu kimi) | 631 512 (56,0%) | 18 | 214,0 mln AZN (53,0%) |
| | yalnız Trim | 142 802 (12,7%) | 11 | 53,5 mln AZN (13,3%) |
| | hər iki tərəf `BE-999` | **0** | 0 | 0 |
| Satış → Məhsullar | xam (rəqəm ≠ mətn) | 293 530 (26,0%) | 6 003 | 69,0 mln AZN (17,1%) |
| | hamısı mətn | 102 786 (9,1%) | 1 302 | 44,3 mln AZN (11,0%) |
| | + Trim | 56 782 (5,0%) | 653 | 21,8 mln AZN (5,4%) |
| | + öndəki `'` silinib | 31 396 (2,8%) | 319 | 9,8 mln AZN (2,4%) |
| | + öndəki `Kod:` silinib | **2** (boş kod) | 1 (`''`) | 69 AZN |
| Satış → Ödəmə tipi | xam | 352 495 (31,2%) | 2 | 81,7 mln AZN |
| | Trim | 2 277 (boş ödəmə tipi) | 1 | −1,2 mln AZN (əsasən qaytarma) |

Qeydlər:
- Mağaza: satışdakı 35 kodun hamısı map-də var, map-dəki 35 kodun hamısının satışı var.
- Məhsul: kataloqdakı bütün kodların satışı var (satılmayan məhsul 0).
- **Boş kod tələsi:** satışdakı 2 boş kodlu sətir kataloqdakı `naməlum` sətrinin boş kodu ilə formal olaraq "tutur". Bu, real uyğunluq deyil. Təklif: `naməlum` sətrini kataloqdan sil (P3) → onda **6-cı sualın cavabı: mağazaya bağlanmayan 0 sətir, məhsula bağlanmayan 2 sətir (69 AZN)**. Power BI belə sətirləri vizuallarda `(Blank)` kimi göstərir.
- Hərf ölçüsü: Power Query-nin **Merge** əməliyyatı hərf ölçüsünü fərqləndirir, Power BI-ın **əlaqəsi** (relationship) isə fərqləndirmir. Bu datada fərq yaratmır: hər iki yoxlama eyni nəticə verdi (0 tapılmayan).
- Təkrar kodlar silinmədən Power BI "bir-çox" (1:*) əlaqəsini **yarada bilməyəcək**: mağazada 4, məhsulda 869 təkrar var.

## Rəqəmlərlə nəticə

| Göstərici | Dəyər |
|---|---|
| Fayl sayı | 5 Excel (2 satış + 3 map) + 1 tapşırıq `.docx` |
| Satış sətri (2024 + 2025) | 521 177 + 607 459 = 1 128 636 |
| Unikal çek (`Sənəd nömrəsi`) | 698 251 |
| Satış / Qaytarma sətri | 1 095 073 / 33 563 |
| Tam təkrar satış sətri | 0 |
| Mağaza: sətir → unikal | 39 → 35 |
| Məhsul: Excel sətri → data sətri → unikal kod | 17 240 → 17 173 → 16 303 |
| Brend: xam yazılış → real | 936 → 352 (brendsiz 518 sətir, 8 yazılış) |
| Kateqoriya 1: xam → real | 32 → 9 |
| Gross_sales cəmi | 403 609 132 AZN |
| Endirim cəmi | 32 467 727 AZN |
| Gross − endirim | 371 141 405 AZN |
| Satılan miqdar (qaytarmalar çıxılmış) | 1 079 516 ədəd |
| Mağazaya bağlanmayan sətir (standartdan sonra) | 0 |
| Məhsula bağlanmayan sətir (standartdan sonra) | 2 (69 AZN) |

Aylara görə sətir sayı (təhlil üçün maraqlıdır): 2024-də Aprel (20 539) və İyul (16 166) digər aylardan xeyli azdır; 2025-də Noyabr (71 662) ən yüksəkdir. Ən çox satış olan günlər Noyabrın sonudur (25–28 Noyabr, "Black Friday" ola bilər — **yoxlanmayıb**).

**2-ci mərhələ üçün yoxlama rəqəmləri:** Mağazalar 35 sətir, Məhsullar 16 303 sətir (və ya `naməlum` saxlanırsa 16 304), Satış 1 128 636 sətir (heç nə silinmir). Mağaza açarında tapılmayan 0, məhsul açarında 2 sətir olmalıdır.

## Yeni terminlər
- **Kəşfiyyat (EDA)** — datanı dəyişmədən "tanımaq": neçə sətir var, hansı sütunlar var, harada səhv var.
- **Fakt cədvəli** — hər hadisənin (satış sətrinin) bir sətir olduğu əsas cədvəl.
- **Ölçü cədvəli (dimension)** — kodları izah edən kataloq (mağaza, məhsul, tarix).
- **Açar (key)** — iki cədvəli birləşdirən ortaq sütun.
- **Mapping (xəritə) cədvəli** — "səhv yazılış → düzgün yazılış" siyahısı. Burada 35 mağaza üçün Kod → Ad, Şəhər, Format.
- **Gross / xalis satış** — Gross = endirimdən əvvəlki məbləğ; xalis = endirim çıxılandan sonra.
- **Append** — iki cədvəli alt-alta birləşdirmək (2024 + 2025).
- **Trim** — mətnin əvvəlindəki və sonundakı boşluqları silmək.
- **Apostrof prefiksi** — Excel-də `'0123` yazanda `'` "bunu mətn kimi saxla" deməkdir. Bu faylda `'` səhvən dəyərin özünə düşüb.

## Təqdimatda belə deyə bilərsən
> Mən əvvəlcə heç nəyi dəyişmədən 5 faylın hamısını oxudum. Gördüm ki, satış faylı təmizdir, amma mağaza siyahısında eyni kod 7 cür yazılıb (`BE-101`, `BE101`, `be-117`, `BE - 203`, hətta sadəcə `305`). Ona görə xam halda satışın 56%-i heç bir mağazaya bağlanmırdı.
> Məhsul kataloqunda isə kodların bir hissəsi rəqəm, bir hissəsi mətn idi, bəzilərinin önündə `'` və ya `Kod:` yazılmışdı. Bu dörd qaydanı ardıcıl tətbiq edəndə bağlanmayan sətirlər 293 mindən 2-yə düşdü.

## Power BI-da sən nə etməlisən
Bu mərhələdə Power BI-da heç nə qurulmur. Amma datanı öz gözünlə görmək istəsən (Windows kompüterdə):
☐ Home → Get Data → Excel workbook → `Magaza_map.xlsx` → `Mağazalar` vərəqini seç → **Transform Data**
☐ `Mağaza kodu` sütununun başlığındakı tip ikonuna bax. Qarışıq tip (`ABC123`) görsən, bu P4/M2 problemidir
☐ View lentində ☑ Column quality, ☑ Column distribution, ☑ Column profile işarələ
☐ Ekranın aşağı solunda "Column profiling based on top 1000 rows" yazısına bas → **based on entire data set** seç
☐ `Mehsullar.xlsx`-i aç və ilk 2 sətrin (`Məhsul kataloqu`, boş) başlıq olmadığını gör
☐ Satış faylları böyükdür (1,1 mln sətir): Power Query önizləməsi yavaş ola bilər, səbirli ol
☐ Heç nəyi **Close & Apply** etmə. Bu sadəcə baxışdır, təmizləmə 2-ci mərhələdədir

## Yoxlanmayanlar
- Power Query (M) burada işə salınmayıb, çünki bu kompüter Linux-dur. Bütün rəqəmlər Python (pandas) skriptindəndir.
- Power Query-nin qarışıq tipli kod sütununu (`Mehsulı kodu`) avtomatik hansı tipə çevirəcəyi **sınanmayıb**. Təklif: avtomatik `Changed Type` addımını sil və tipi əl ilə Text et.
- Şəhər bölgüsü mağaza adına əsaslanır. `BE-302` "Çırağan"-ın hansı şəhərdə olduğu və Bakı rayonlarının siyahısı datadan yoxlanmayıb.
- "Demək olar ki, təkrar" 41 919 sətrin həqiqətən ayrı alış olduğu sübut olunmayıb. Bu, invoys nömrəsinin unikallığına və ardıcıllığına əsaslanan ehtimaldır.
- `POST_TERMINAL`-ın nağd, yoxsa kart olduğu yoxlanmayıb.
- Qaytarmaların hansı satışa aid olduğu (çek-çek bağlantısı) yoxlanmayıb.
- `K-555` müştəri kodunun "anonim müştəri" olduğu ehtimaldır, yoxlanmayıb.
- Noyabr sonundakı zirvənin kampaniya (Black Friday) ilə əlaqəsi yoxlanmayıb — datada kampaniya sütunu yoxdur.
