# Təmizləmə — 3_TexnoModa

## Qısaca (3 cümlə)
5 mənbəni (satış CSV-si, qaytarma JSON-u, 2 vərəqli məhsul kataloqu, filiallar, kampaniyalar) eyni addımlarla iki dəfə təmizlədik: bir dəfə Python-da (cavab açarı üçün), bir dəfə Power Query M kodu kimi (Power BI üçün). Nəticədə 139 014 satış sətri, 6 528 qaytarma, 146 məhsul, 6 filial və 11 kampaniya alındı. Bütün açarlar unikaldır, ölçü cədvəlinə bağlanmayan sətir **0**-dır. Təmizlənmiş datada hər qaytarmanın geri ödənişi bizim formulla 6 528 / 6 528 dəqiq tutur.

## Nə üçün lazımdır?
Fikirləş ki, 6 mağazanın kassirləri iki il eyni dəftəri öz bildikləri kimi doldurublar. Biri endirimi `10%` yazıb, biri `0.10`, biri sadəcə `10`. Biri filialı `28MALL` yazıb, biri `28 Mall `. Kompüter üçün bunlar fərqli şeylərdir. Təmizləməsək:
- 25 078 satış sətri heç bir məhsula bağlanmaz (kodlar 7 formada yazılıb).
- 115 699 sətir heç bir filiala bağlanmaz.
- `10` endirimi "10 dəfə" kimi hesablanar və xalis satış mənfi çıxar.
- 1 390 təkrar sətir satışı şişirdər, qaytarmaları da ikiləşdirər (6 528 əvəzinə 6 598).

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
1. **Lazımsız sətirlər** (boş sətirlər).
2. **Tiplər** (mətn → tarix, rəqəm).
3. **Mətn standartlaşdırma** (kodlar, filial, ödəniş, brend, ad).
4. **Təkrarlar** (ən sonda).

Skripti işə salmaq (repo kökündən, ~3 saniyə):
```bash
.venv/bin/python neticeler/3_TexnoModa/scripts/02_temizleme.py
```

## Fayllar

| Fayl | Nədir | Enable load |
|---|---|---|
| `power_query/DataQovluq.m` | **Parametr**: xam data qovluğunun yolu | — (parametr) |
| `power_query/Filial_xeritesi.m` | Köməkçi xəritə: 21 filial yazılışı → 6 filial kodu | SÖNDÜR |
| `power_query/Odenis_xeritesi.m` | Köməkçi xəritə: 14 ödəniş yazılışı → 4 qrup | SÖNDÜR |
| `power_query/Brend_xeritesi.m` | Köməkçi xəritə: 24 brend yazılışı → 16 brend | SÖNDÜR |
| `power_query/Mehsullar.m` | Ölçü cədvəli (məhsul kataloqu, 2 vərəq birləşir) | AÇIQ |
| `power_query/Filiallar.m` | Ölçü cədvəli (filiallar) | AÇIQ |
| `power_query/Kampaniyalar.m` | Ölçü cədvəli (kampaniyalar) | AÇIQ |
| `power_query/Satislar_hazirliq.m` | Satışın 1-ci hissəsi: CSV-ni açır, Addım 1–22 | SÖNDÜR |
| `power_query/Satislar.m` | **Fakt cədvəli** (hər satış sətri bir sətir), Addım 23–29 | AÇIQ |
| `power_query/Qaytarmalar.m` | İkinci fakt cədvəli (hər qaytarma bir sətir) | AÇIQ |
| `temiz_data/Satislar.csv`, `Qaytarmalar.csv`, `Mehsullar.csv`, `Filiallar.csv`, `Kampaniyalar.csv` | Python-un təmiz nəticəsi (UTF-8). Git-ə düşmür, skriptlə yenidən yaranır | — |

**Xəritə cədvəli (mapping)** = iki sütunlu kiçik siyahı: `Yazılış` (datada necə yazılıb) → `Düzgün` (necə olmalıdır). Siyahıda olmayan yazılış çıxsa, Python dayanır (`assert`), Power Query isə həmin xanada **Error** göstərir. Yəni səhv gizli qalmır.

**Niyə satış iki sorğudur?** Power BI-ın təhlükəsizlik qaydası (**Formula.Firewall**) belədir: bir sorğu həm faylı özü açıb, həm də fayl açan başqa sorğuya (burada `Mehsullar`, `Kampaniyalar`) istinad edirsə, xəta verir. Ona görə `Satislar_hazirliq` yalnız CSV-ni açır və təmizləyir, `Satislar` isə yalnız sorğuları birləşdirir. Python-da bu bir blokdur, nömrələr eynidir.

---

## 1. Mehsullar (ölçü cədvəli)

**Ölçü cədvəli** (dimension) = fakt cədvəlindəki kodları "izah edən" kataloq. Nəticə: **64 + 82 = 146 sətir**, 10 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə` | Excel faylını açır | `Mehsullar.xlsx` → 2 vərəq |
| 1 | `Elektronika vərəqi` | 1-ci vərəqi götürür, 1-ci sətri başlıq edir | 64 sətir |
| 1 | `Geyim və Aksesuar vərəqi` | 2-ci vərəqi götürür, 1-ci sətri başlıq edir | 82 sətir |
| 1 | `Vərəqləri birləşdir` | İki cədvəli alt-alta qoyur (**Append**) | 64 + 82 = **146** |
| 2 | `Boş sətirləri sil` | `Kod`-u boş olan sətirləri atır (ehtiyat üçün) | 146 → 146 |
| 2 | `Tipləri təyin et` | Kod, ad, yol, brend = mətn; Siyahı qiyməti = rəqəm | — |
| 3 | `Maya dəyərini rəqəmə çevir` | `AZN` sözünü silir, rəqəmə çevirir. Onsuz da rəqəm olanlara toxunmur | `19.13 AZN` → `19.13` (42 xana) |
| 4 | `Brend boşluqlarını sil` | Baş/son boşluqları silir | `  Orbix` → `Orbix`. Yazılış 27 → 24 |
| 5 | `Brendi düzəlt` | `Brend_xeritesi` ilə düzgün yazılışa salır | `NOVEX`, `novex` → `Novex`; `MODA LİNE` → `Moda Line`. 24 → **16** |
| 6 | `Kateqoriya sütunu` | Yolun 1-ci hissəsi | `Elektronika > Telefonlar > Smartfon` → `Elektronika` |
| 6 | `Alt-kateqoriya sütunu` | Yolun 2-ci hissəsi | → `Telefonlar` |
| 6 | `Növ sütunu` | Yolun **sonuncu** hissəsi. 2 səviyyəli yolda Növ = Alt-kateqoriya | → `Smartfon`; `Aksesuar > Saat` → `Saat` |
| 7 | `Unikal ad sütunu` | Ad + kod: vizualda eyni adlı məhsullar birləşməsin | `Denimo Cins şalvar Air` → `Denimo Cins şalvar Air (TM-0079)` |
| 8 | `Təkrarları sil` | `Kod` üzrə təkrar silir (yoxlama) | 146 → 146 |

Nəticə: 3 kateqoriya, 10 alt-kateqoriya, 14 növ. 2 səviyyəli yol: 32 məhsul (hamısı `Aksesuar`). `Məhsul adı`-nda 26 sətir təkrarlanır, `Məhsul (kod)`-da isə 0.

`Kateqoriya yolu` sütunu silinmir: kampaniyanın əhatəsini tapmaq üçün lazımdır (Satış, Addım 25).

## 2. Filiallar (ölçü cədvəli)

Nəticə: **6 sətir**, 7 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı və `Filiallar` vərəqini açır | 6 sətir |
| 1 | `Tipləri təyin et` | Mətn, rəqəm (`Sahə (m²)`), tam ədəd (`İşçi sayı`) | — |
| 2 | `Açılış tarixini tarixə çevir` | `gün.ay.il` mətnini tarixə çevirir | `01.03.2019` → 2019-03-01 |
| 3 | `Onlayn şəhərini düzəlt` | Tire işarəsini sözlə əvəz edir | `—` → `Onlayn` |
| 4 | `Kanal sütunu` | `F00` → `Onlayn`, qalan 5 filial → `Fiziki` | Fiziki 5, Onlayn 1 |

`F00`-ın `Sahə (m²)` xanası boş qalır. Belə olanda "m² başına satış" ölçüsü onlayn mağazanı özü nəzərə almır.

## 3. Kampaniyalar (ölçü cədvəli)

Nəticə: **11 sətir**, 6 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə`, `Vərəqi seç`, `Başlıqları təyin et` | Faylı və `Kampaniyalar` vərəqini açır | 11 sətir |
| 1 | `Tipləri təyin et` | `Başlama`, `Bitmə` = tarix | — |
| 2 | `Endirimi paya çevir` | `%`-i silir, 100-ə bölür | `15%` → `0.15` |
| 3 | `Kampaniya açarı sütunu` | Ad + başlama ili | `Black Friday` (2025-11-24) → `Black Friday 2025` |

**Açar (key)** = iki cədvəli birləşdirən sütun. Kampaniya adı tək başına açar ola bilməz: `Black Friday` iki ildə var. Ona görə ad + il.

## 4. Satislar (fakt cədvəli)

**Fakt cədvəli** = hər hadisənin (burada hər satış sətrinin) bir sətir olduğu əsas cədvəl. Nəticə: **140 404 → 139 014 sətir**, 19 sütun.

Addım 1–22 `Satislar_hazirliq` sorğusunda, Addım 23–29 `Satislar` sorğusundadır. Mötərizədəki saylar təkrarlar silinməzdən əvvəlkidir.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə` | CSV-ni açır: ayırıcı vergül, kodlaşma UTF-8 (65001) | 140 404 sətir, 11 sütun, hamısı mətn |
| 1 | `Başlıqları təyin et` | 1-ci sətri sütun adı edir | `Column1` → `Sifariş No` |
| 2 | `Sətir nömrəsini rəqəmə çevir` | Tam ədəd edir | `"1"` → `1` (dəyərlər 1–4) |
| 3 | `Tarixi tarixə çevir` | `-` varsa ISO kimi oxuyur, yoxsa Excel seriya nömrəsi kimi | `2024-01-01` və `45292` → 2024-01-01. ISO 133 391, seriya 7 013, oxunmayan **0** |
| 4 | `Miqdardan ədəd sözünü sil` | `ədəd` sözünü silir | `2 ədəd` → `2` (13 961 sətir) |
| 5 | `Miqdarı rəqəmə çevir` | Tam ədədə çevirir | `"1.0"` → `1` |
| 6 | `Mənfi miqdar bayrağı` | Yeni sütun `Miqdar mənfi idi`: mənfi olana `Bəli` | `-1` → `Bəli` (142 sətir; təkrarsız **137**) |
| 7 | `Miqdarı müsbət et` | Mütləq qiymət | `-1` → `1`. Nəticə 1–3 |
| 8 | `Vahid qiyməti rəqəmə çevir` | Onluq rəqəm (nöqtə ilə, `en-US`) | `"189.99"` → `189.99`. 0 olan: 274 (təkrarsız **270**) |
| 9 | `Endirimi paya çevir` | `%` varsa və ya rəqəm ≥ 1-dirsə 100-ə bölür. Boş və `yoxdur` → 0 | `10%`, `0.10`, `10` → `0.10`; `yoxdur` → `0`. 22 yazılış → 7 dəyər (0; 0,05; 0,10; 0,15; 0,20; 0,25; 0,30) |
| 10 | `Məhsul kodunu standartlaşdır` | Yalnız rəqəmləri saxlayır, `TM-` + 4 rəqəm | `tm-0054`, `TM0054`, `TM-54` → `TM-0054`. Unikal 730 → **146** |
| 11 | `Filial boşluqlarını sil` | Baş/son boşluqları silir | `28 Mall ` → `28 Mall`. 22 → 21 yazılış |
| 12 | `Onlayn alt-kanal sütunu` | Yalnız `Website` / `Mobil tətbiq` yazılanda doldurur | `Website` → `Website`; `Onlayn`, `28 Mall` → boş |
| 13 | `Filial kodunu tap` | `Filial_xeritesi` ilə koda çevirir | `28MALL` → `F02`, `Website` → `F00` |
| 13 | `Filial sütununu adlandır` | Sütun adı `Filial kodu` olur | 21 yazılış → **6** kod |
| 14 | `Ödənişi düzəlt` | `Odenis_xeritesi` ilə 4 qrupa salır | `KART`, `Bank kartı` → `Kart`; `Hissə-hissə 6 ay` → `Taksit 6 ay`. 14 → **4** |
| 15 | `Boş çatdırılmanı Mağazada et` | Boş xananı sözlə doldurur | boş → `Mağazada` (90 363 sətir, hamısı fiziki filial) |
| 16 | `Müştəri sütununu böl` | `\|` ilə 3 sütuna bölür | `Əhmədov Həsən \| K \| 61` → `Əhmədov Həsən`, `K`, `61`. `Qonaq` → Cins və Yaş null (27 313) |
| 17 | `Müştəri boşluqlarını sil` | 3 sütunda baş/son boşluq | `  Zeynalova Fidan ` → `Zeynalova Fidan`. Unikal ad 5 113 → 3 596 |
| 18 | `Gizli nöqtəni sil` | Görünməyən `U+0307` simvolunu silir | `i̇smayılov` → `ismayılov` (67 sətir) |
| 19 | `Adı düzəlt` | Hər söz böyük hərflə, **Azərbaycan qaydası ilə** (`I` → `ı`, `İ` → `i`) | `QASIMOV SƏBUHİ` → `Qasımov Səbuhi`. Unikal ad 3 596 → **1 842** |
| 20 | `Cinsi tam yaz` | Hərfi sözə çevirir | `K` → `Kişi`, `Q` → `Qadın`, null → `Naməlum` |
| 21 | `Yaşı rəqəmə çevir` | Tam ədəd. Boş yaş null qalır | `"61"` → `61`. Aralıq 17–68 |
| 22 | `Yaş qrupu sütunu` | 5 qrup + `Naməlum` | `61` → `55+`; null → `Naməlum` |
| 23 | `Mənbə` (Satislar) | `Satislar_hazirliq`-in nəticəsini götürür | — |
| 23 | `Məhsulla birləşdir` | **Merge Queries**: `Məhsul kodu` = `Mehsullar[Kod]` | — |
| 23 | `Məhsul sütunlarını aç` | Yalnız `Siyahı qiyməti` və `Kateqoriya yolu` gəlir | 140 404 → 140 404 (sətir artmır) |
| 24 | `Sıfır qiyməti əvəz et` | `Vahid qiymət` = 0 olan yerdə siyahı qiymətini yazır | `TM-0000085`, `TM-0038`: `0.00` → `95.99`. 274 sətir (təkrarsız 270) |
| 24 | `Vahid qiymət tipini təyin et` | Əvəzləmədən sonra tip yenə rəqəm | — |
| 25 | `Kampaniyaları yaddaşa al` | Kampaniyalar cədvəlini bir dəfə oxuyur (`Table.Buffer`) ki, 140 000 dəfə oxunmasın | — |
| 25 | `Kampaniya açarını tap` | Tarix kampaniya günlərinə düşürsə **və** kateqoriya yolu `Əhatə` ilə başlayırsa (və ya `Hamısı`), açarı yazır | 2025-11-28, Elektronika → `Black Friday 2025`. Kampaniyada 27 499 (təkrarsız **27 232**) |
| 26 | `Köməkçi sütunları sil` | `Siyahı qiyməti`, `Kateqoriya yolu` silinir (Mehsullar-da var) | — |
| 27 | `Xalis satış sütunu` | Miqdar × Vahid qiymət × (1 − Endirim) | `1 × 189.99 × (1 − 0.05)` → `180.49` |
| 28 | `Sətir açarı sütunu` | Sifariş No + `-` + Sətir | `TM-0000008`, `1` → `TM-0000008-1` |
| 29 | `Təkrarları sil` | `Sifariş No` + `Sətir` üzrə təkrar silir | 140 404 → **139 014** |

Son sütunlar (19): `Sifariş No`, `Sətir`, `Tarix`, `Filial kodu`, `Məhsul kodu`, `Miqdar`, `Vahid qiymət`, `Endirim`, `Müştəri adı`, `Cins`, `Yaş`, `Ödəniş`, `Çatdırılma`, `Miqdar mənfi idi`, `Onlayn alt-kanal`, `Yaş qrupu`, `Kampaniya açarı`, `Xalis satış`, `Sətir açarı`. (Python CSV-sində sütun sırası bir az fərqlidir, tərkib eynidir.)

## 5. Qaytarmalar (ikinci fakt cədvəli)

Nəticə: **6 528 sətir**, 9 sütun.

| # | Addım adı (Power Query) | Nə edir (sadə dildə) | Əvvəl → Sonra nümunə |
|---|---|---|---|
| 1 | `Mənbə` | JSON faylını açır (UTF-8) | Record: `menbe`, `yaradilib`, `say`, `qaytarmalar` |
| 1 | `Qaytarmalar siyahısı` | Yalnız `qaytarmalar` siyahısını götürür | 6 528 element (List) |
| 1 | `Cədvələ çevir` | Siyahını cədvələ çevirir | hər qaytarma bir sətir |
| 1 | `Sifariş sahəsini aç` | İç-içə `sifaris` sahəsini **Expand** edir | `{no, setir}` → `Sifariş No`, `Sətir` |
| 1 | `Məhsul sahəsini aç` | İç-içə `mehsul` sahəsini açır | `{kod, say}` → `Məhsul kodu`, `Say` |
| 2 | `Sütun adlarını dəyiş` | Azərbaycanca adlar | `geri_odenis_azn` → `Geri ödəniş` |
| 2 | `Sütunları sırala` | Sıra Python-dakı kimi | — |
| 3 | `Tarixi tarixə çevir` | Saatı atır, yalnız gün qalır | `2024-01-07T10:00:00` → 2024-01-07. Aralıq 2024-01-02 … 2026-01-13 |
| 3 | `Tipləri təyin et` | Tam ədəd, rəqəm, mətn | — |
| 4 | `Sətir açarı sütunu` | Satışdakı kimi açar | `TM-0000008-1` |

---

## Qəbul edilən qərarlar (hansı qərarı niyə verdim)

Kəşfiyyat bəzi sualları açıq qoymuşdu. Hər biri üçün sadə, təqdimatda izah oluna bilən bir yol seçdim.

| # | Sual | Qərar | Niyə |
|---|---|---|---|
| Q1 | Mənfi miqdar (`-1`, `-2`, `-3`) | **Mütləq qiymət** (`-1` → `1`) + bayraq sütunu `Miqdar mənfi idi` | Bu sətirlərdən 6-sı qaytarılıb və qaytarmada `say` = 1-dir, yəni məhsul həqiqətən satılıb. Qaytarmalar ayrıca JSON-dadır, ona görə mənfi sətri "qaytarma" saymaq onu iki dəfə saymaq olardı. Təmizlənmiş datada qaytarılan **hər** sətirdə `Say` = satışdakı `Miqdar` (6 528 / 6 528). Bayraq qalır ki, lazım olsa 137 sətri ayrıca görmək olsun |
| Q2 | Kanal necə göstərilsin? | `Filiallar[Kanal]` = `Fiziki` / `Onlayn`. Satışda ayrıca `Onlayn alt-kanal` (yalnız `Website` / `Mobil tətbiq`) | Kanal filialdan asılıdır (F00 = onlayn), ona görə ölçü cədvəlində durur. Alt-kanal isə hər satış sətrinə aiddir. Onlayn sətirlərin təxminən 60%-də yalnız `Onlayn`/`Online` yazılıb, alt-kanal məlum deyil. Ona görə onu uydurmuruq, boş saxlayırıq |
| Q3 | Kateqoriya iyerarxiyası | **Kateqoriya → Alt-kateqoriya → Məhsul** (drill-down). `Növ` əlavə sütun | Tapşırıq 3 səviyyə deyir. 2 səviyyəli yollarda (`Aksesuar > Saat`) `Növ` = `Alt-kateqoriya`, ona görə heç bir məhsulda boş səviyyə yoxdur |
| Q4 | Brend: `Brend` sütunu yoxsa məhsul adındakı söz? | **`Brend` sütunu** | Kataloqda brend üçün ayrıca sahə var. 78 / 146 məhsulda ad başqa brend deyir, amma data uydurmadır və hansının düz olduğunu yoxlamaq olmur. Sütun daha "rəsmi" mənbədir |
| Q5 | 2026-cı il qaytarmaları (94 sətir) | **Qalır** | Bunlar 2025-in sonundakı satışların qaytarılmasıdır. Tarix cədvəli 2025-12-31-də bitsə, onlar itə bilər. Bu qərarı 3-cü mərhələ (Tarix cədvəli, DAX) verəcək. Bizim iş — onları silməmək |
| Q6 | Boş yaş | **Doldurulmur** (null). `Yaş qrupu` = `Naməlum` | Təxmin etmək rəqəm uydurmaqdır. `Naməlum` sadəcə vizualda "(Blank)" əvəzinə oxunaqlı ad olsun deyədir |
| Q7 | Müştəri ölçü cədvəli | **Qurulmur.** Cins, Yaş, Yaş qrupu satış cədvəlində qalır | Müştəri ID-si yoxdur. Eyni ad fərqli yaşlarla gəlir, ad etibarlı açar deyil. Tapşırıq müştəri sayı istəmir |
| Q8 | Vahid qiymət = 0 (270 sətir) | **Siyahı qiyməti ilə əvəz** | Qalan bütün sətirlərdə vahid qiymət dəqiq siyahı qiymətinə bərabərdir. Təmizləmədən sonra bu **bütün** 139 014 sətirdə doğrudur. Sübut: bu sətirlərdən 11-i qaytarılıb, onların geri ödənişi siyahı qiyməti ilə tam tutur |
| Q9 | Boş və `yoxdur` endirim | **0** | Boş/`yoxdur` endirimli 2 069 qaytarılmış sətrin hamısında geri ödəniş = tam qiymət (kəşfiyyat) |
| Q10 | Boş `Çatdırılma` | **`Mağazada`** | Boşlar dəqiq fiziki filial sətirləridir. Bu xəta deyil, "çatdırılma olmayıb" deməkdir |
| Q11 | Müştəri adının hərfləri | Azərbaycan qaydası ilə "hər söz böyük hərflə" | Adi `lower()` / `Text.Proper` `QASIMOV`-u `Qasimov` edir (`ı` itir), `SƏBUHİ`-ni `Səbuhi̇` (gizli nöqtə ilə). Biz `I` → `ı`, `İ` → `i` qaydasını açıq yazdıq. `Ilkin` / `İlkin`, `Ismayilov` / `İsmayılov` kimi transliterasiya fərqləri düzəldilmir. Ad heç bir rəqəmə təsir etmir |
| Q12 | Brendin hərfləri | **Açıq xəritə** (`Brend_xeritesi`), `Text.Proper` yox | Eyni `İ` problemi (`MODA LİNE`). 24 yazılışlıq siyahı həm qısadır, həm də 100% nəzarətdədir |
| Q13 | Təkrar satış sətirlərindən hansı saxlanır? | **İstənilən biri** | Skript yoxlayır: eyni (`Sifariş No`, `Sətir`) olan sətirlər bütün sütunlarda eynidir. Ona görə hansının qalması nəticəni dəyişmir |
| Q14 | Kampaniya satışa necə bağlanır? | Satışa `Kampaniya açarı` sütunu | Qayda: tarix kampaniya aralığında **və** məhsulun kateqoriya yolu `Əhatə` ilə başlayır (və ya `Hamısı`). Kampaniyalar üst-üstə düşmür, bir sətir ən çox 1 kampaniyaya düşür (skript yoxlayır). Yoxlama: kampaniyaya düşən 27 232 sətrin hamısında endirim kampaniya faizinə bərabərdir |
| Q15 | `Xalis satış` sütunu Power Query-də yoxsa DAX-da? | Power Query-də sütun | Formul sadədir və sətir səviyyəsindədir. DAX ölçüsü sadəcə `SUM` olacaq. Python ilə müqayisə də asanlaşır |

---

## Rəqəmlərlə nəticə — yekun yoxlama (Power BI ilə müqayisə üçün)

Bütün rəqəmlər `02_temizleme.py`-nin çıxışından götürülüb. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli bir addım fərqli işləyib.

### Cədvəllər və açarlar
"Bağlanmayan sətir" = faktdakı kodun ölçü cədvəlində tapılmaması.

| Cədvəl | Sətir | Açar | Açar unikaldırmı |
|---|---|---|---|
| Satislar | 139 014 | `Sətir açarı` (= `Sifariş No` + `Sətir`) | Bəli |
| Qaytarmalar | 6 528 | `Qaytarma ID` (həm də `Sətir açarı`) | Bəli |
| Mehsullar | 146 | `Kod` | Bəli |
| Filiallar | 6 | `Filial kodu` | Bəli |
| Kampaniyalar | 11 | `Kampaniya açarı` | Bəli |

| Əlaqə | Bağlanmayan sətir | Onların məbləği |
|---|---|---|
| `Satislar[Məhsul kodu]` → `Mehsullar[Kod]` | **0** (xam halda 25 078 idi) | 0,00 AZN |
| `Satislar[Filial kodu]` → `Filiallar[Filial kodu]` | **0** (xam halda 115 699 idi) | 0,00 AZN |
| `Satislar[Kampaniya açarı]` → `Kampaniyalar[Kampaniya açarı]` (dolu olanlar) | **0** | 0,00 AZN |
| `Qaytarmalar[Sətir açarı]` → `Satislar[Sətir açarı]` | **0** | 0,00 AZN |
| `Qaytarmalar[Məhsul kodu]` → `Mehsullar[Kod]` | **0** | 0,00 AZN |

Əlavə yoxlamalar:
- Qaytarma × satış birləşməsi: təkrarlar silinməzdən əvvəl **6 598**, silinəndən sonra **6 528**. Yəni birləşmə ikiləşmir.
- Geri ödəniş = `Say × Vahid qiymət × (1 − Endirim)` (±0,01 AZN): **6 528 / 6 528**. Bu, endirim və qiymət təmizləməsinin düzgün olduğunun sübutudur.
- Qaytarma məhsul kodu = satış məhsul kodu: 6 528 / 6 528.

### Cavab açarı (əsas göstəricilər)
| Göstərici | Dəyər |
|---|---|
| Satış sətri | 139 014 |
| Sifariş sayı | 91 453 |
| Satılan ədəd (Miqdar cəmi) | 157 875 |
| Brüt satış (Miqdar × Vahid qiymət) | 43 261 327,25 AZN |
| Endirim məbləği | 2 472 625,72 AZN |
| **Xalis satış** (`Xalis satış` cəmi) | **40 788 701,53 AZN** |
| Maya dəyəri cəmi (Miqdar × Maya dəyəri) | 29 602 464,01 AZN |
| Mənfəət (xalis − maya, qaytarmalar çıxılmadan) | 11 186 237,52 AZN |
| Mənfəət marjası | 27,42% |
| Orta səbət (xalis / sifariş) | 446,01 AZN |
| Onlayn payı (xalis satışda) | 35,41% |
| Qaytarma sayı / qaytarılan ədəd | 6 528 / 7 446 |
| **Geri ödəniş cəmi** | **1 476 835,53 AZN** |
| Qaytarma faizi (sətir / məbləğ) | 4,70% / 3,62% |
| 2026-cı il qaytarmaları | 94 sətir, 14 755,64 AZN |
| Kampaniyaya düşən satış | 27 232 sətir, 6 042 921,57 AZN |
| `Miqdar mənfi idi = Bəli` | 137 sətir |

### İl, kanal, filial, kateqoriya üzrə (xalis satış, AZN)
| İl | Sətir | Sifariş | Xalis satış |
|---|---|---|---|
| 2024 | 64 094 | 42 247 | 18 867 573,24 |
| 2025 | 74 920 | 49 206 | 21 921 128,29 |

| Kanal | 2024 | 2025 |
|---|---|---|
| Fiziki | 13 272 618,16 | 13 072 635,86 |
| Onlayn | 5 594 955,08 | 8 848 492,44 |

| Filial | Sətir | Xalis satış |
|---|---|---|
| F00 Onlayn mağaza | 49 545 | 14 443 447,51 |
| F01 Gənclik Mall | 31 995 | 9 468 083,35 |
| F02 28 Mall | 29 558 | 8 641 107,43 |
| F03 Gəncə Mall | 16 233 | 4 847 804,74 |
| F04 Lənkəran Mərkəz | 5 681 | 1 702 743,65 |
| F05 Sumqayıt Park (2025-04-01-dən) | 6 002 | 1 685 514,85 |

| Kateqoriya | Sətir | Xalis satış |
|---|---|---|
| Elektronika | 64 167 | 30 023 770,55 |
| Aksesuar | 20 667 | 5 591 012,19 |
| Geyim | 54 180 | 5 173 918,79 |

Sətir sayları (təkrarsız):
- Ödəniş: Kart 70 289, Taksit 6 ay 28 525, Nağd 20 840, Taksit 12 ay 19 360.
- Çatdırılma: Mağazada 89 469, Kuryer 33 018, Mağazadan götür 16 527.
- Cins: Kişi 56 220, Qadın 55 751, Naməlum 27 043.
- Yaş qrupu: 17-24: 16 599, 25-34: 20 858, 35-44: 21 027, 45-54: 21 131, 55+: 29 072, Naməlum: 30 327.
- Onlayn alt-kanal: Website 10 038, Mobil tətbiq 10 011, boş 118 965.
- Qaytarma səbəbləri: Fikrimi dəyişdim 1 471, Ölçü uyğun gəlmədi 1 007, Rəng fərqlidir 945, Keyfiyyət pisdir 904, İşləmir 572, Qüsurlu məhsul 550, Səs problemi 540, Səhv məhsul gəldi 496, Batareya şişib 43.

---

## Power BI-da necə istifadə etmək (addım-addım)

> **Vacib:** xam data GitHub-da **yoxdur** (`.gitignore`-dadır). Windows kompüterə `3_TexnoModa_Onlayn_Magaza` qovluğunu ayrıca köçür (zip-dən aç). İçində `Satislar_2024_2025.csv`, `Qaytarmalar.json`, `Mehsullar.xlsx`, `Filiallar.xlsx`, `Kampaniyalar.xlsx` olmalıdır.

**Sıra vacibdir:** sorğular bir-birinə istinad edir. Hələ yaradılmamış sorğuya istinad olsa, Power BI xəta verəcək: `The name 'Filial_xeritesi' wasn't recognized`. Bu sıra ilə yarat:

1. `DataQovluq` (parametr)
2. `Filial_xeritesi`, `Odenis_xeritesi`, `Brend_xeritesi` (köməkçi, yüklənmir)
3. `Mehsullar`, `Filiallar`, `Kampaniyalar`, `Qaytarmalar`
4. `Satislar_hazirliq` (köməkçi, yüklənmir)
5. `Satislar`

☐ 1. Power BI Desktop-u aç → **Home → Transform data**. Power Query Editor pəncərəsi açılır.

☐ 2. **Parametri yarat.** Power Query Editor-də **Home → Manage Parameters → New Parameter**:
- Name: `DataQovluq` (hərfi-hərfinə belə)
- Type: `Text`
- Current Value: öz kompüterindəki yol, **sonunda `\` ilə**. Məs. `C:\Users\Ali\Desktop\data-analytics-aztu-practice\3_TexnoModa_Onlayn_Magaza\`
- OK.

(Alternativ: `DataQovluq.m`-i 3-cü addımdakı kimi Blank Query-yə yapışdır və içindəki yolu dəyiş.)

☐ 3. **Hər köməkçi sorğu üçün** (`Filial_xeritesi`, `Odenis_xeritesi`, `Brend_xeritesi`, sonra `Satislar_hazirliq`):
1. **Home → New Source → Blank Query**.
2. **Home → Advanced Editor**. İçindəki hər şeyi sil, `.m` faylının bütün mətnini yapışdır → **Done**.
3. Sağda **Query Settings → Properties → Name**-ə fayl adını yaz (məs. `Filial_xeritesi`, `.m`-siz). Ad hərfi-hərfinə eyni olmalıdır, çünki digər sorğular onu bu adla çağırır.
4. Solda sorğunun adına sağ klik → **Enable load**-un yanındakı işarəni götür. Ad *kursivlə* görünəcək, yəni modelə yüklənmir.

☐ 4. **Hər əsas sorğu üçün** (`Mehsullar`, `Filiallar`, `Kampaniyalar`, `Qaytarmalar`, ən sonda `Satislar`): 3-cü addımın 1–3-cü bəndlərini təkrarla. Enable load **açıq** qalsın. (`Satislar_hazirliq` `Mehsullar`-dan sonra, `Satislar`-dan əvvəl yaradılmalıdır.)

☐ 5. **Privacy (məxfilik) sualı çıxsa.** Power BI bəzən sarı zolaqda "Information is required about data privacy" yazır. **Continue** bas və bütün mənbələr üçün eyni səviyyəni seç (məs. **Organizational**) → **Save**. Yenə də `Formula.Firewall` xətası çıxsa: **File → Options and settings → Options → CURRENT FILE → Privacy → "Ignore the Privacy Levels and potentially improve performance"** → OK.

☐ 6. **Yoxla.** Hər sorğunu seç. Sağdakı **Applied Steps**-də Azərbaycanca addım adlarını görəcəksən. Hər addıma basıb nəticəyə baxa bilərsən.
- **View → Column quality**-ni işarələ. Aşağıda "Column profiling based on top 1000 rows" yazısına bas → **based on entire data set**.
- Hər sütunda **Error = 0%** olmalıdır. Error varsa, həmin addıma bas və xətalı xananı aç.

☐ 7. **Home → Close & Apply.** Satislar 140 000 sətri və kampaniya axtarışını işlədiyi üçün yükləmə bir neçə dəqiqə çəkə bilər.

☐ 8. **Sətir saylarını müqayisə et.** Solda **Table view**-a keç (cədvəl ikonu) və cədvəli seç. Aşağı solda yazılan sətir sayı belə olmalıdır: Satislar **139 014**, Qaytarmalar **6 528**, Mehsullar **146**, Filiallar **6**, Kampaniyalar **11**. (`Satislar_hazirliq` və xəritələr bu siyahıda görünməməlidir.)

☐ 9. (İstəyə görə) Sürətli yoxlama: hesabat səhifəsinə **Card** vizualı qoy, `Satislar[Xalis satış]` sahəsini at → Sum. **40 788 701,53** görməlisən. İkinci Card: `Qaytarmalar[Geri ödəniş]` → Sum = **1 476 835,53**.

## Ən çətin 3 problem (təqdimat üçün)

1. **Endirim 22 cür yazılıb və 3 fərqli "dildə" danışır.** `10%`, `0.10` və `10` eyni şeydir, amma kompüter üçün `10` = "10 dəfə". Üstəlik boş xana və `yoxdur` sözü var. Həll: bir qayda: "`%` varsa və ya rəqəm ≥ 1-dirsə, 100-ə böl". Qaydanın düz olduğunu **müstəqil mənbə** ilə sübut etdik: qaytarmaların geri ödənişi bizim formulla 6 528 / 6 528 kuruşuna qədər tutur.
2. **Təkrarlar gizli şəkildə başqa cədvəli pozur.** 1 390 təkrar satış sətri təkcə satışı şişirtmir. Qaytarmaları satışa birləşdirəndə hər təkrar qaytarmanı da ikiləşdirir: 6 528 əvəzinə 6 598. Həll: təkrarları `Sifariş No + Sətir` açarı ilə sildik və birləşmədən sonra sətir sayının dəyişmədiyini `assert` ilə yoxladıq.
3. **`İ` hərfi və gizli simvollar.** Azərbaycan dilində `I` ↔ `ı` və `İ` ↔ `i` cütləri var, ingilis dilində yox. Adi "kiçik hərfə çevir" funksiyası `QASIMOV`-u `qasimov` edir, `SƏBUHİ`-ni isə görünməyən nöqtəli `səbuhi̇` edir. Həll: brend üçün açıq xəritə, adlar üçün Azərbaycan mədəniyyəti (`az-Latn-AZ`) ilə çevirmə. Nəticədə unikal ad sayı 3 596-dan 1 842-yə düşdü (eyni adamın 2–3 yazılışı birləşdi).

(Əlavə: 2 vərəqli Excel, iç-içə JSON, 2 tarix formatı, onlardan biri Excel seriya nömrəsi: `45292` = 2024-01-01.)

## Yeni terminlər
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yaradır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir, hər addım əvvəlkinin nəticəsini götürür.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adlarımız orada görünür.
- **Parametr** — bir dəfə yazılıb hər yerdə istifadə olunan dəyər (burada qovluq yolu).
- **Xəritə cədvəli (mapping)** — "səhv yazılış → düzgün yazılış" siyahısı.
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Köməkçi sorğular yüklənmir.
- **Append** — iki cədvəli alt-alta qoymaq (Mehsullar-ın 2 vərəqi).
- **Merge** — iki cədvəli ortaq sütunla yan-yana birləşdirmək (Excel-dəki VLOOKUP kimi).
- **Expand** — iç-içə sahəni (JSON-dakı `sifaris: {no, setir}`) ayrı sütunlara açmaq.
- **Formula.Firewall** — Power BI-ın təhlükəsizlik yoxlaması: fərqli mənbələri bir sorğuda qarışdırmağa məhdudiyyət qoyur. Həlli: sorğunu ikiyə bölmək.
- **Pay** — faizin 1-ə bölünmüş forması: 10% = 0,10.
- **Bayraq sütunu (flag)** — sətri işarələyən `Bəli`/`Xeyr` sütunu (burada `Miqdar mənfi idi`).
- **Null** — "dəyər yoxdur". 0 ilə eyni deyil: 0 ortalamaya qatılır, null qatılmır.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI-da alınan rəqəmləri bunlarla yoxlayırıq.
- **assert** — Python-da "bu doğru olmalıdır" yoxlaması. Doğru deyilsə, skript dayanır.

## Təqdimatda belə deyə bilərsən
> Mən təmizləməni iki dəfə, eyni addımlarla etdim: Python-da düzgün rəqəmləri (cavab açarını) almaq üçün, Power Query-də isə Power BI üçün. Hər addımın adı Azərbaycancadır və nə etdiyini deyir, məsələn "Endirimi paya çevir".
>
> Ən böyük risk endirim idi: eyni 10% üç cür yazılmışdı. Qaydamın düz olduğunu qaytarmaların geri ödənişi ilə yoxladım: 6 528 qaytarmanın hamısında mənim hesabladığım məbləğ CRM-dəki ilə kuruşuna qədər eyni çıxdı.
>
> Təmizləmədən sonra heç bir satış sətri məhsulsuz və ya filialsız qalmadı. Xalis satış iki ildə 40,8 milyon AZN-dir, onun 35% onlayn kanaldan gəlir.

## Yoxlanmayanlar
- **M kodu burada işə salınmayıb.** Bu kompüter Linux-dur, Power BI yoxdur. `.m` faylları mətn kimi yazılıb. Yalnız sadə sintaksis yoxlaması edilib: mötərizələr balanslıdır, hər addım əvvəlkinə istinad edir, son addım `in`-dən sonra yazılıb. Xəritələrin Python ilə eyni olduğu skriptlə yoxlanıb (3/3 eyni). **Power BI-da xəta çıxsa, xəta mətnini (və hansı sorğu və addımda çıxdığını) Claude-a göndər.**
- Ən riskli M yerləri (ilk bunlara bax):
  - `Adı düzəlt` (Addım 19): `Text.Proper(Text.Lower(_, "az-Latn-AZ"), "az-Latn-AZ")`. Power BI-ın Azərbaycan mədəniyyətində `I`/`İ`-ni Python-dakı kimi çevirməsi **yoxlanmayıb**. Fərq olsa, yalnız `Müştəri adı` sütunu dəyişir, heç bir rəqəm yox.
  - `Tarixi tarixə çevir` (Addım 3): `Date.From(45292)` Excel seriya nömrəsini tarixə çevirməlidir (sənədlərə görə belədir).
  - `Kampaniya açarını tap` (Addım 25): hər sətir üçün 11 sətirlik cədvəldə axtarış. Yavaş olsa belə, nəticə düz olmalıdır. Kampaniyaya düşən sətir sayı 27 232 olmalıdır.
  - `Formula.Firewall` / Privacy: satış ona görə ikiyə bölünüb. Yenə çıxsa, yuxarıdakı 5-ci addıma bax.
- Mənfi miqdarın (Q1) mənası datada yazılmayıb. "Mütləq qiymət" qərarı 6 qaytarılmış sətrə əsaslanır, qalan 131 üçün sübut yoxdur.
- `Ilkin` / `İlkin`, `Ismayilov` / `İsmayılov` kimi yazılışlar ayrı ad kimi qalır. 1 842 unikal ad real müştəri sayı **deyil**.
- Brendin düzgünlüyü (Q4) yoxlana bilməz: data uydurmadır.
