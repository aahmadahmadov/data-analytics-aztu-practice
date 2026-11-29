# Nəticələr (insight) — 4_Elektronika

## Qısaca (3 cümlə)
Tapşırığın 6 analitik sualına Python ilə rəqəmlə cavab verdik və 13 qrafik çəkdik. Ən vacib tapıntı: 2024 Aprel və İyulun "çöküşü" real satış düşüşü deyil, **natamam datadır**. 2024-də açıq mağazaların satış yazmalı olduğu günlərin **20%-i boşdur**, ona görə **+19,8% illik artım şişirdilmiş görünür** (datası hər iki ildə tam olan 4 ayda fərq cəmi **−0,8%**-dir). 8 nəticə, 1 bonus nəticə və 3 tövsiyə hazırdır.

## Nə üçün lazımdır?
Dashboard "nə baş verir" göstərir, bu fayl isə "bu nə deməkdir və nə etməli" deyir. Həkim analiz cavabına baxıb diaqnoz qoyduğu kimi, biz də rəqəmlərə baxıb səbəb **ehtimalı** irəli sürürük.

> **Diqqət: iki şeyin birlikdə dəyişməsi (korrelyasiya) hələ səbəb demək deyil.** Məsələn, "kredit çeki nağd çekdən 2 dəfə böyükdür" faktdır. "Kredit insanları daha bahalı mal almağa vadar edir" isə ehtimaldır: bəlkə sadəcə bahalı malı kreditlə almaq rahatdır. Ona görə mətndə "ehtimal ki" yazırıq.

## Necə etdik (addım-addım)
1. `temiz_data/` içindəki 3 cədvəli birləşdirdik (Power BI-dakı model əlaqələri kimi). Hər satış sətrinin yanına mağaza (şəhər, format) və məhsul (kateqoriya, brend) məlumatı gəldi.
2. Ölçüləri **03-cü mərhələdəki DAX ölçüləri ilə eyni qayda ilə** hesabladıq. Skript əvvəlcə yoxlayır ki, ümumi rəqəmlər cavab açarı ilə eynidir: ümumi satış 371 141 404,62 AZN, 1 128 636 sətir, 672 495 çek, orta çek 574,49 AZN.
3. Hər sual üçün ayrıca blokda cədvəl çap etdik və qrafik çəkdik.
4. 2024-ün qəribə aylarını yoxlamaq üçün yeni anlayış işlətdik: **mağaza-gün** = bir mağazanın ən azı bir satış yazdığı bir gün. Məsələn, 22 mağaza 30 gün işləyibsə, 660 mağaza-gün olur. Bununla "mağazalar həmin gün satış yazıbmı?" sualına cavab veririk.

Skripti işə salmaq (repo kökündən, ~10 saniyə):
```bash
.venv/bin/python neticeler/4_Elektronika/scripts/04_analiz.py
```
Bütün rəqəmlər bu skriptin çıxışındandır. Qrafiklər `qrafikler/` qovluğuna yazılır. Yalnız 6-cı sualın qrafikindəki "xam" rəqəmlər `01_kesfiyyat.py`-nin çıxışından götürülüb (bax `01_kesfiyyat.md`).

**"Ümumi satış" nədir?** Mərhələ 2-dəki qərar: **xalis satış** = brutto satış − bütün endirimlər, qaytarmalar mənfi rəqəm kimi çıxılıb. Bütün məbləğlər 2024–2025 iki il birlikdədir (ayrıca deyilməyibsə).

---

## Sual 1. Ən çox satış edən 5 mağaza hansılardır və ümumi satışdakı payları nə qədərdir?

**Cavab:** 5 mağaza birlikdə satışın **62,8%-ni** verir (232 965 156,59 AZN). Qalan 30 mağaza cəmi **37,2%**.

| Reytinq | Mağaza | Şəhər | Ümumi satış (AZN) | Pay % |
|---|---|---|---|---|
| 1 | Nərimanov Mağazası | Bakı | 75 037 967,12 | 20,2% |
| 2 | Azadlıq Mağazası | Bakı | 65 890 181,45 | 17,8% |
| 3 | İnşaatçılar Mağazası | Bakı | 41 875 100,02 | 11,3% |
| 4 | Online Satış Mağazası | Onlayn | 29 943 142,85 | 8,1% |
| 5 | Əhmədli Mağazası | Bakı | 20 218 765,15 | 5,4% |
| | **Top 5 cəmi** | | **232 965 156,59** | **62,8%** |

- Yalnız ilk 2 mağaza (Nərimanov + Azadlıq) satışın **38,0%-ni** verir. Satışın yarısını cəmi **4 mağaza** gətirir (35-dən).
- Ən az satanlar 6 ekspress mağazadır. Sonuncu: `Ekspress Arazmarket Tbilisi` — 45 005 AZN.
- **Ehtiyat:** Onlayn mağazanın 4-cü yeri qismən 2024-ün natamam datası ilə bağlıdır. Onun 2 illik satışının **61,5%-i** fiziki mağazaların datasının natamam olduğu 7 aya düşür (bax Sual 4 və nəticə 2).

![Mağaza reytinqi](qrafikler/01_magaza_reytinqi.png)

**Power BI-da:** Clustered bar chart (sıralanmış): Y oxu `Magazalar[Mağaza adı]`, X oxu `[Ümumi satış]`, tooltip-ə `[Pay %]`. Yanında **Table**: `[Mağaza reytinqi]`, `Magazalar[Mağaza adı]`, `[Ümumi satış]`, `[Pay %]`. Top 5-in cəmi üçün: Table-da Filters → `Mağaza adı` → Top N = 5 by `[Ümumi satış]` → cəm sətrində Pay % = 62,8%.

## Sual 2. Bakı və regionlar arasında satış bölgüsü necədir? Ekspress mağazalar standart mağazalardan nə ilə fərqlənir?

### 2a. Bakı və regionlar
**Cavab:** Satışın üçdə ikisi Bakıdadır.

| Bölgə | Mağaza sayı | Ümumi satış (AZN) | Pay % | Bir mağazanın orta satışı (AZN) |
|---|---|---|---|---|
| Bakı | 17 (11 standart + 6 ekspress) | 253 862 030,33 | **68,4%** | 14 933 061 |
| Regionlar (11 şəhər) | 16 | 81 496 756,94 | **22,0%** | 5 093 547 |
| Onlayn | 1 | 29 943 142,85 | 8,1% | — |
| Naməlum (Çırağan, şəhəri bilinmir) | 1 | 5 839 474,50 | 1,6% | — |

- Orta Bakı mağazası orta regional mağazadan **2,9 dəfə** çox satır. Bakıda 6 zəif ekspress mağaza da var, onlarsız fərq daha böyük olardı.
- Bakının daxilində də satış cəmlənib: Bakı satışının **55,5%-i** iki mağazadandır (Nərimanov + Azadlıq).
- Regionlarda ən güclü şəhərlər: Sumqayıt 3,8%, Gəncə 3,3%, Xırdalan 2,8%, Şəki 2,6%. Ən zəif: İsmayıllı və Bərdə (hər biri 0,8%).

![Şəhər üzrə satış](qrafikler/02_seher_satis.png)

### 2b. Ekspress vs Standart
**Cavab:** Ekspress mağazalar demək olar ki, işləmir. Ekspress mağazaların hamısı Bakıdadır, ona görə onları **Bakıdakı standart mağazalarla** müqayisə edirik:

| Göstərici (Bakı) | Ekspress (6) | Standart (11) | Fərq |
|---|---|---|---|
| Bir mağazanın bir iş günündə satışı (mağaza-gün başına satış) | **926 AZN** | **40 205 AZN** | 43 dəfə |
| Bir mağazada gündə çek sayı | 1,9 | 71,3 | 37 dəfə |
| Orta çek | 487,99 AZN | 587,41 AZN | −17% |
| Bir çekdə orta sətir (məhsul) | 1,32 | 1,73 | — |

- 6 ekspress mağazanın 2 illik satışı birlikdə **489 805 AZN**-dir (şirkətin 0,1%-i).
- Ekspresslər **2024-ün iyulunda** açılıb (Tbilisi — 2024 dekabrda) və **hamısının son satışı 2025 iyunundadır** (01.06–23.06.2025). Yəni təxminən bir il işləyib.
- Hətta açıq olduqları dövrdə də hər gün satış yazmayıblar: 169–339 günlük dövrdə yalnız **69–108 gün** satış var.
- Ekspresslərdə telefon payı daha yüksəkdir: satışın **47,4%-i** `PHONES AND GADGETS` (standartda 35,2%). Ehtimal ki, kiçik nöqtədə əsasən telefon və aksesuar satılır.
- Ehtimal olunan səbəb: adlarına görə (`Rahatmarket`, `Bazarstore`, `Arazmarket`) bunlar supermarketlərin içindəki kiçik guşələrdir. Supermarket müştərisi böyük elektronika almağa gəlmir. Bu, datadan yox, adlardan çıxan fərziyyədir.

![Format üzrə mağaza-gün başına satış](qrafikler/03_format_magaza_gun.png)

**Onlayn haqqında ehtiyat:** qrafikdə Onlayn bir gündə 41 018 AZN ilə birincidir. Amma bu rəqəm 2024-ün boşluq aylarındakı sıçrayışla şişib (nəticə 2). Datası tam olan günlərdə Onlayn gündə orta **21 688 AZN** satır, yəni standart mağaza səviyyəsindədir.

**Power BI-da:** Bölgə üçün: **Map** (Location `Magazalar[Şəhər]`, Bubble size `[Ümumi satış]`) və sıralanmış Clustered bar (Y `Magazalar[Şəhər]`, X `[Ümumi satış]`). Format üçün: Clustered bar (Y `Magazalar[Format]`, X `[Mağaza-gün başına satış]` — yeni ölçü, bax `04_dashboard_plani.md` bölmə 0.1) və Table (`Format`, `[Aktiv mağaza sayı]`, `[Ümumi satış]`, `[Pay %]`, `[Orta çek]`, `[Mağaza-gün başına satış]`).

## Sual 3. Hansı Kateqoriya 1 ən çox gəlir gətirir, hansı ən çox miqdarda satılır? Eyni kateqoriyadırmı?

**Cavab:** **Bəli, eynidir: `PHONES AND GADGETS`.** O, həm gəlirdə (131 963 299,52 AZN, **35,6%**), həm miqdarda (238 017 ədəd, **22,0%**) birincidir. Amma ikinci yerlər fərqlidir:

| Kateqoriya 1 | Satış (mln AZN) | Satış payı | Miqdar (ədəd) | Miqdar payı | 1 ədədin orta qiyməti (AZN) |
|---|---|---|---|---|---|
| PHONES AND GADGETS | 131,96 | **35,6%** | 238 017 | **22,0%** | 554 |
| HOME APPLIANCES | 108,62 | 29,3% | 151 468 | 14,0% | 717 |
| TV AND AV | 50,30 | 13,6% | 45 503 | 4,2% | 1 106 |
| SMALL HOME APPLIANCES | 38,01 | 10,2% | 210 266 | 19,5% | 181 |
| IT | 21,14 | 5,7% | 16 286 | 1,5% | 1 298 |
| SERVICE SALES | 7,43 | 2,0% | 150 521 | 13,9% | 49 |
| HOME CATEGORY | 5,84 | 1,6% | 147 334 | 13,6% | 40 |
| ACCESSORIES | 5,21 | 1,4% | 114 284 | 10,6% | 46 |
| GAMING AND ENTERTAINMENT | 2,62 | 0,7% | 5 835 | 0,5% | 449 |

- Gəlirdə 2-ci yer `HOME APPLIANCES` (soyuducu, paltaryuyan). Miqdarda isə 2-ci yer `SMALL HOME APPLIANCES` (çaydan, ütü və s.): satılan malların 19,5%-i, amma gəlirin yalnız 10,2%-i.
- Ucuz kateqoriyalar (`SERVICE SALES`, `HOME CATEGORY`, `ACCESSORIES`) birlikdə satılan malların **38%-i**dir, amma gəlirin cəmi 5%-i. `SERVICE SALES` əsasən zəmanət xidmətidir: məsələn, `VIP Zəmanət` 30 035 dəfə satılıb.
- `TV AND AV` və `IT` az satılır, amma bir ədədi 1 100–1 300 AZN-dir.

![Kateqoriya: satış və miqdar](qrafikler/04_kateqoriya_satis_miqdar.png)

**Power BI-da:** İki Clustered bar chart yan-yana: Y `Mehsullar[Kateqoriya 1]` (və ya `Kateqoriya iyerarxiyası`, drill-down üçün), X birində `[Ümumi satış]`, digərində `[Satılan miqdar]`. Hər ikisi azalan sıralı.

## Sual 4. Satışda mövsümilik varmı? Ən güclü və ən zəif aylar hansılardır?

### Əvvəlcə: 2024 Aprel və İyul niyə belə aşağıdır?
2024 Aprel (5,05 mln AZN) və İyul (6,19 mln AZN) qonşu aylardan 2–3 dəfə aşağıdır. Biz bunun **real düşüş yox, natamam data** olduğunu düşünürük. Sübutlar:

1. **Mağazalar birdən "susur".** 28.03.2024-də 22 mağaza satış yazıb. 29.03–26.04.2024 arası isə hər gün cəmi **2–4 mağaza**. 27.04-də yenə 22. Bakı, Gəncə, Quba, Şəki — müxtəlif şəhərlərdəki 20 mağaza eyni gün dayanıb, eyni gün başlayıb. Real biznesdə bu çox çətin baş verər.
2. **Örtük** (açıq mağazaların neçə faiz günündə satış var): 2024 Aprel **24,5%**, İyul **44,2%**, İyun 74,8%, Noyabr 72,0%, Dekabr 64,4%, 2025 Yanvar 79,2%. 2025 Fevraldan sonra hər ay **99–100%**.
3. Bütün 2024-də açıq mağazaların satış yazmalı olduğu **8 490 mağaza-gündən 1 713-ü boşdur** (örtük 79,8%). 2025-də 9 332-dən cəmi 168 (98,2%).
4. Bu dövrdə hər gün satış yazan yalnız iki mağaza var: **Zabrat** və **Onlayn** (29 günün 29-u). Onların satışı düşməyib, əksinə, artıb (nəticə 2).

Nəticə: 2024 Aprel və İyulu "zəif ay" saymaq olmaz. Səbəb ehtimal ki, mağazaların datasının eksportda çatışmamasıdır (və ya həmin günlərdə kassa sistemi işləməyib). Datada bunu təsdiqləyən sütun yoxdur — **dəqiq səbəb yoxlanmayıb**.

![Gündəlik aktiv mağaza sayı](qrafikler/06_gunluk_aktiv_magaza.png)
![Aylıq satış](qrafikler/05_ayliq_satis.png)

### Mövsümilik — cavab
**Cavab:** Bəli, mövsümilik var. Datası tam olan dövrə (**2025 Fevral–Dekabr**) baxırıq. Ayların gün sayı fərqli olduğu üçün **gündə orta satış** ilə müqayisə edirik:

| Yer | Ay (2025) | Gündə orta satış (AZN) |
|---|---|---|
| Ən güclü 1 | **Noyabr** | 761 442 |
| Ən güclü 2 | **Dekabr** | 719 776 |
| Ən güclü 3 | **Mart** | 609 804 |
| ... | Oktyabr, İyun, İyul, May | 557 000 – 600 000 |
| Ən zəif 3 | Fevral | 487 113 |
| Ən zəif 2 | Avqust | 480 747 |
| Ən zəif 1 | **Aprel** | 461 262 |

- Ən güclü ay ən zəifdən **1,65 dəfə** çox satır.
- **Noyabr–Dekabr** ilin zirvəsidir. Ehtimal ki, səbəb noyabrın sonundakı endirim günləri (Black Friday) və il sonu hədiyyələridir (bax bonus nəticə).
- **Mart** güclüdür, çünki 7–8 Mart günləri adi gündən 2,3 dəfə çox satış verir (bonus nəticə).
- 2025 Yanvar (gündə 335 232 AZN) ən aşağı görünür, amma onun örtüyü 79%-dir. Ona görə onu sıralamaya daxil etmirik. Yanvarın zəif olması ehtimal olunur (bayramdan sonra), amma dəqiq rəqəmi bilinmir.

### İllik artım (+19,8%) haqqında vacib qeyd
Hər iki ildə datası tam (99%+) olan cəmi 4 ay var: **Fevral, May, Sentyabr, Oktyabr**. Bu aylarda:
- 2024: 64 848 670 AZN → 2025: 64 338 158 AZN → **−0,8%**.
- Ayrı-ayrılıqda: Fevral −1,9%, May −4,5%, Sentyabr −22,8%, Oktyabr +36,4%.

Yəni 2025-in **+19,8%** artımının böyük hissəsi ehtimal ki, 2024-ün boş günlərindən gəlir, real satış artımından yox. 4 ay az nümunədir, ona görə "real artım 0%-dir" demirik. Deyirik: **"+19,8% rəqəminə hələ etibar etmək olmaz"**.

![Örtük və onlayn satış](qrafikler/07_ortuk_ve_onlayn.png)

**Power BI-da:** **Line chart**: X `Tarix[Ay]`, Y `[Ümumi satış]`, Legend `Tarix[İl]` (iki xətt). Natamam datanı göstərmək üçün ikinci **Line chart**: X `Tarix[Date]`, Y `[Aktiv mağaza sayı]` — Aprel 2024-də xəttin "çuxuru" aydın görünür.

## Sual 5. Top 10 brend ümumi satışın neçə faizidir?

**Cavab:** **80,1%** (297 387 350,56 AZN). `Brendsiz` qrupu (8-ci yerdə idi) real brend olmadığı üçün çıxarılıb.

| # | Brend | Pay % |
|---|---|---|
| 1 | SAMSUNG | **33,0%** |
| 2 | BOSCH | 10,2% |
| 3 | LG | 8,5% |
| 4 | APPLE | 8,2% |
| 5 | XIAOMI | 8,0% |
| 6 | HUAWEI | 3,5% |
| 7 | TEFAL | 3,3% |
| 8 | INDESIT | 2,0% |
| 9 | SONY | 1,9% |
| 10 | LENOVO | 1,6% |
| | **Top 10 cəmi** | **80,1%** |

- Satışın yarısını cəmi **3 brend** verir (SAMSUNG + BOSCH + LG = 51,7%).
- Qalan **330 brend** birlikdə 17,9%, `Brendsiz` 2,0%.
- Top 10 **məhsulun** 9-u SAMSUNG-dur (2 telefon, 3 televizor, 3 soyuducu, 1 paltaryuyan). 10-cusu `VIP Zəmanət` xidmətidir. Ən çox satan məhsul `A515 64GB BLACK` (SAMSUNG telefon): 3 109 851 AZN, 4 741 ədəd.

![Top 10 brend](qrafikler/08_top10_brend.png)

**Power BI-da:** Card `[Top 10 brend payı %]` (80,1%). Clustered bar: Y `Mehsullar[Brend]`, X `[Ümumi satış]`, Filters → `Brend` → **is not** `Brendsiz` + **Top N = 10** by `[Ümumi satış]`.

## Sual 6. Mağazaya və ya məhsula bağlanmayan neçə sətir qaldı və bu nə qədər məbləğdir?

**Cavab:** **2 sətir, 69 AZN** (ümumi satışın 0,00002%-i).
- Mağazaya bağlanmayan: **0** sətir.
- Məhsula bağlanmayan: **2** sətir. Hər ikisində `Məhsul kodu` ümumiyyətlə boşdur, yəni kodu düzəltmək mümkün deyil:

| Tarix | Çek | Mağaza | Xalis satış |
|---|---|---|---|
| 16.06.2025 | `BE-1243495405` | `BE-124` | 40 AZN |
| 17.08.2025 | `BE-1193590859` | `BE-119` | 29 AZN |

Xam halda vəziyyət çox pis idi: satışın **56%-i** (631 512 sətir) heç bir mağazaya, **26%-i** (293 530 sətir) heç bir məhsula bağlanmırdı. Qrafik məhsul kodunun addım-addım təmizlənməsini göstərir:

![Bağlanmayan sətirlər](qrafikler/09_baglanmayan_setir.png)

**Power BI-da:** İki Card: `[Bağlanmayan sətir]` (2) və `[Bağlanmayan məbləğ]` (69,00 AZN). Kateqoriya vizuallarında görünən `(Blank)` sətri də elə bu 2 sətirdir.

---

## Data təmizləmədə 3 ən çətin problem (təqdimat üçün)
Rəqəmlər `01_kesfiyyat.py` və `02_temizleme.py` çıxışındandır (ətraflı: `02_temizleme.md`).

1. **Eyni mağaza kodu 7 cür yazılıb.** `BE-101`, `BE-103 ` (sonda boşluq), `BE305`, `BE - 203`, `BE_308`, `be-143`, hətta sadəcə `305` (rəqəm). Xam halda satışın 56%-i heç bir mağazaya bağlanmırdı. Həll: koddan yalnız rəqəmləri götürüb `BE-` + 3 rəqəm formasına saldıq. 38 yazılış → 35 mağaza, bağlanmayan 0. 4 mağaza həm Azərbaycan, həm latın hərfləri ilə iki dəfə yazılmışdı (`Xaçmaz ş. Mağazası` / `Xacmaz s. Magazasi`) — Azərbaycan hərfli adı saxladıq.
2. **Məhsul kodunun tipi və "zibili".** Kataloqda 4 930 kod rəqəm, qalanı mətn idi; 699 kodun kənarında boşluq, 357-nin önündə `'`, 349-un önündə `Kod:` vardı. Satışda 104 kod `0` ilə başlayır (`0230120002`): rəqəmə çevrilsəydi, `0` itərdi. Həll: kodu mətn saxlayıb 3 addımda təmizlədik. Bağlanmayan 293 530 sətirdən 2-yə düşdü.
3. **Kateqoriya yolu və brendlər.** `Home Category / Tableware / Porcelain/Ceramics` — 3-cü səviyyənin adında da `/` var, ona görə yalnız ilk iki `/`-də böldük. Hərf ölçüsü və `&`/`And` qarışığı 29 "Kateqoriya 1" yaratmışdı, real 9-dur. Brend 936 cür yazılıb, real 340 brend; brendsizlər 8 cür (`NOBRAND`, `-`, `N/A`...) → bir `Brendsiz` qrupu.

---

## Təqdimat üçün nəticələr

Hər nəticə = rəqəm + müqayisə + səbəb ehtimalı.

**1. 2024-ün datası natamamdır və +19,8% artım şişirdilib.** 2024-də açıq mağazaların satış yazmalı olduğu günlərin **20%-i boşdur** (1 713 mağaza-gün), 2025-də cəmi 2% (168). 29.03–26.04.2024 arası 22 mağazadan hər gün yalnız 2–4-ü satış yazıb. Datası hər iki ildə tam olan 4 ayda satış demək olar dəyişməyib (**−0,8%**). Ehtimal ki, bəzi mağazaların satışı eksportda çatışmır. Bu yoxlanmadan "2025-də satış 20% artıb" demək təhlükəlidir.

**2. Mağazalar "susanda" onlayn satış sıçrayır.** Fiziki mağazaların yarıdan azının satış yazdığı 75 gündə Onlayn mağaza gündə orta **94 782 AZN** satıb. Normal (95%+ örtüklü) günlərdə isə **21 688 AZN** — 4,4 dəfə az. Onlayn mağazanın 2 illik satışının **61,5%-i** boşluq olan 7 aya düşür. Sənəd nömrələri hər yerdə öz mağazasının koduna uyğundur (99,9995%), yəni sətirlər "səhv mağazaya" yazılmayıb. İki ehtimal var: (a) həmin günlərdə fiziki mağazaların satışı onlayn sistem üzərindən keçirilib; (b) mağazalar bağlı olub və müştərilər onlayna keçib. Datada hansının doğru olduğunu bilmək mümkün deyil.

**3. Satış bir neçə mağazada cəmlənib.** 35 mağazadan 4-ü satışın yarısını verir. Nərimanov və Azadlıq birlikdə **38,0%**. Bakı satışın **68,4%-i**, 16 regional mağaza isə 22,0%. Orta Bakı mağazası orta regional mağazadan 2,9 dəfə çox satır. Ehtimal ki, səbəb Bakının əhali və gəlir üstünlüyüdür, amma bu həm də risk deməkdir: Nərimanov bir ay bağlansa, şirkət satışının beşdə birini itirər.

**4. Ekspress formatı uğursuz olub.** 6 ekspress mağaza bir iş günündə orta **926 AZN** satıb, Bakıdakı standart mağaza **40 205 AZN** (43 dəfə çox). Gündə 1,9 çek, standartda 71,3. Hamısı 2024 iyulunda açılıb, 2025 iyununda satış dayanıb. Ehtimal ki, supermarket içindəki kiçik nöqtə elektronika üçün uyğun yer deyil.

**5. Satışın 59%-i kreditlədir.** Kreditlə satış **220,2 mln AZN** (59,3%), nağd 152,0 mln (41,0%). Kredit çeki orta **805,33 AZN**, nağd çek **406,53 AZN** (2 dəfə kiçik). Telefonlarda kredit payı **73,7%**, `HOME CATEGORY`-də 33,3%. Ehtimal ki, bahalı malı insanlar hissə-hissə ödəməyi seçir. (Qeyd: ödəmə xəritəsində `POST_TERMINAL` "Nağd" sayılır, bax `02_temizleme.md` Q9. Kredit rəqəminə təsir etmir.)

**6. Endirim satışdan sürətli artır.** Endirim faizi 2024-də **7,1%**, 2025-də **8,8%**. Brutto satış +22,0% artıb, endirim məbləği isə **+50,5%**. Ən çox `SERVICE SALES`-də (3,7% → 10,7%) və `ACCESSORIES`-də (14,1% → 19,6%). Ehtimal ki, 2025-də aksiyalar çoxalıb. Endirimin satışı nə qədər artırdığını bu datadan demək olmur.

![Endirim kateqoriya üzrə](qrafikler/11_endirim_kateqoriya_il.png)

**7. SAMSUNG-dan asılılıq böyükdür.** SAMSUNG tək satışın **33,0%-i**dir — 2-ci brenddən (BOSCH, 10,2%) 3 dəfə çox. Ən çox satan 10 məhsulun 9-u SAMSUNG-dur. Ehtimal ki, şirkət SAMSUNG-un əsas distribyutorlarından biridir. Bu, həm güc (yaxşı şərtlər), həm risk (tədarük problemi = satışın üçdə biri) deməkdir.

**8. Həftənin ən güclü günləri cümə axşamı və cümədir, həftəsonu yox.** Datası tam olan dövrdə (Fev–Dek 2025) bir mağaza C.a. və Cümə günü orta **27 533 AZN**, Şənbə və Bazar **20 122 AZN** satır (+36,8%). Bu, pərakəndə üçün gözlənilməzdir (adətən həftəsonu güclü olur). Səbəbi datada yoxdur. Ehtimal: kampaniyalar həftə ortasına düşür (aşağıdakı bonusda ən güclü günlərin çoxu Çər./C.a./Cümədir).

![Həftənin günü](qrafikler/12_heftenin_gunu.png)

### Bonus (gözlənilməyən). İlin ən güclü günləri: Noyabr sonu və 8 Mart
İki ilin ən çox satış olan 10 günündən **7-si** iki dövrə düşür: **26–28 Noyabr** (5 gün) və **8 Mart** (2 gün).
- **7–8 Mart:** gündə orta **1,31 mln AZN** — Martın qalan günlərindən **2,3 dəfə** çox. Bu, hər iki ildə eynidir (2024: 1 305 920 vs 573 256; 2025: 1 308 460 vs 561 621). 7–8 Mart-da kiçik məişət texnikasının (`NON KITCHEN SHA`, `SMALL KITCHEN APPLIANCES`) satışdakı payı bütün ilə nisbətən 1,24 dəfə yüksəkdir. Ehtimal ki, Qadınlar günü hədiyyələridir.
- **26–28 Noyabr:** 2024-də gündə 1,18 mln (ayın ortası 0,54 mln), 2025-də 1,57 mln (ayın ortası 0,76 mln) — təxminən 2,1–2,2 dəfə. Ehtimal ki, Black Friday kampaniyasıdır. İki ilin ən güclü günü: **27.11.2024 — 2,02 mln AZN**.
- Datada "kampaniya" və ya "bayram" sütunu yoxdur. Bu nəticə tarixlərdən çıxarılıb, səbəb yoxlanmayıb.

![Ən güclü günlər](qrafikler/13_en_guclu_gunler.png)

### Əlavə müşahidə: yeni mağazalar
2025 Oktyabr–Noyabrda 4 yeni standart mağaza açılıb (Sumqayıt 3, Ukrayna dairəsi, Lənkəran 2, Gəncə 2). Dekabrda onlar bir iş günündə orta **20 648 AZN** satıb, bütün standart mağazaların ortası 24 500 AZN-dir. Yəni ilk ayda artıq orta səviyyənin ~84%-dədirlər. `Ukrayna dairəsi Mağazası` gündə 42 932 AZN ilə ortadan yuxarıdır. Yeni mağazalar 2025 Q4 satışının 5,8%-ni verib (3,72 mln AZN).

![Kredit payı kateqoriya üzrə](qrafikler/10_kredit_payi_kateqoriya.png)

---

## Tövsiyələr (rəhbərlik üçün)

**1. Əvvəlcə 2024 datasını tamamlamaq, sonra artımdan danışmaq.** 2024-də 1 713 mağaza-gün boşdur, ən çox 29.03–26.04, İyun–Avqust və Noyabr 2024–Yanvar 2025. IT şöbəsi həmin günlərin satışını mağaza kassalarından yenidən eksport etməlidir. O vaxta qədər illik müqayisəni yalnız datası tam olan aylarla (Fev, May, Sen, Okt) aparmaq lazımdır: orada artım +19,8% yox, −0,8%-dir. Dashboard-a "gündə neçə mağaza satış yazıb" xətti qoymaq lazımdır ki, belə boşluq gələcəkdə dərhal görünsün.

**2. Ekspress formatını bərpa etməmək, yeni mağazaları standart formatda açmaq.** Ekspress mağaza bir iş günündə 926 AZN, Bakı standart mağazası 40 205 AZN satır (43 dəfə fərq). Yeni açılan 4 standart mağaza isə ilk ayında orta mağazanın ~84%-nə çatıb. Regionlarda bir mağaza orta 5,1 mln AZN gətirir və 11 şəhərdə cəmi 16 mağaza var. Yəni yeni standart mağaza (məsələn, satışı güclü Sumqayıt və Gəncədə) ekspress nöqtədən qat-qat səmərəlidir.

**3. Kampaniya təqvimini datadan qurmaq.** 26–28 Noyabr və 7–8 Mart adi gündən 2,1–2,3 dəfə çox satış verir, cümə axşamı və cümə həftəsonundan 37% güclüdür. Bu günlərə əvvəlcədən stok (xüsusən SAMSUNG telefonları — ən çox satan 2 məhsul) və əlavə kassir planlamaq lazımdır. Satışın 59%-i kreditlədir, telefonlarda 74% — kampaniya günlərində kredit tərəfdaşlarının (bank) təsdiq sürəti də hazır olmalıdır. Endirim isə satışdan sürətli artır (+50,5% vs +22,0%): hər kampaniyanın gətirdiyi əlavə satışı ölçmək lazımdır.

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Top 5 mağaza payı | 62,8% (Nərimanov 20,2%) |
| Bakı / Regionlar / Onlayn | 68,4% / 22,0% / 8,1% |
| Ekspress vs Bakı standart (mağaza-gün başına) | 926 vs 40 205 AZN |
| Gəlirdə və miqdarda 1-ci kateqoriya | PHONES AND GADGETS (35,6% / 22,0%) |
| Ən güclü / zəif ay (2025, gündə) | Noyabr 761 442 / Aprel 461 262 AZN |
| Top 10 brend payı | 80,1% (SAMSUNG 33,0%) |
| Bağlanmayan sətir | 2 sətir, 69 AZN |
| 2024 boş mağaza-gün | 1 713 / 8 490 (örtük 79,8%) |
| YoY: bütün il / tam data olan 4 ay | +19,8% / −0,8% |
| Kredit payı / kredit vs nağd orta çek | 59,3% / 805,33 vs 406,53 AZN |
| Endirim faizi 2024 → 2025 | 7,1% → 8,8% |
| 7–8 Mart vs Martın adi günü | 2,3 dəfə |

## Yeni terminlər
- **Insight (nəticə)** — datadan çıxan, hərəkətə keçməyə dəyən tapıntı: rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb-nəticə demək deyil.
- **Mağaza-gün** — bir mağazanın ən azı bir satış yazdığı bir gün. "Mağaza-gün başına satış" = bir mağazanın bir iş günündə orta satışı. Az gün işləyən mağazaları (ekspress, yeni mağazalar) ədalətli müqayisə edir.
- **Örtük** — açıq mağazaların neçə faiz günündə satış var. 100% = hər mağaza hər gün satış yazıb.
- **Natamam data** — bəzi günlərin/mağazaların satışı faylda yoxdur. Rəqəm aşağı görünür, amma real satış aşağı olmaya bilər.
- **Konsentrasiya** — satışın az sayda mağaza və ya brenddə cəmlənməsi.
- **Mövsümilik** — satışın il ərzində təkrarlanan qalxıb-enməsi (məs. hər Noyabr güclü).

## Təqdimatda belə deyə bilərsən
> Mən aylıq satış qrafikində 2024 Aprel və İyulda böyük çuxur gördüm. Əvvəlcə bunu zəif ay saydım, amma yoxlayanda gördüm ki, həmin günlərdə 22 mağazadan cəmi 2–4-ü satış yazıb. Yəni bu, satışın düşməsi yox, datanın natamam olmasıdır.
> Ona görə 2025-in +19,8% artımına ehtiyatla baxıram: datası hər iki ildə tam olan aylarda satış demək olar eynidir.
> Mağazalarda isə vəziyyət aydındır: satışın üçdə ikisi Bakıdadır, beşdə biri tək Nərimanov mağazasıdır. Ekspress mağazalar isə gündə cəmi 2 çek vurub və bir ildən sonra bağlanıb.
> Ən maraqlı tapıntım: ilin ən güclü günləri Noyabrın sonu və 8 Martdır — o günlərdə satış adi gündən iki dəfədən çoxdur.

## Power BI-da sən nə etməlisən
☐ Dashboard-u `04_dashboard_plani.md` ilə qur.
☐ Hər səhifədə vizualın rəqəmini bu faylla müqayisə et (məs. Mağaza reytinqində Nərimanov = 75 037 967,12 AZN, 20,2%).
☐ Qrafik 06 (gündəlik aktiv mağaza) və 07 (örtük və onlayn) şəkillərini təqdimatda istifadə et: natamam data nəticəsi bunlarla ən aydın görünür. 06-nın oxşarını Power BI-da da qurmaq olar (`[Aktiv mağaza sayı]` × `Tarix[Date]`).

## Yoxlanmayanlar
- **Səbəblər yoxlanmayıb.** Bütün "ehtimal ki" cümlələri fərziyyədir. Datada kampaniya, bayram, mağazanın açıq/bağlı olması, kassa sistemi kimi sütunlar yoxdur.
- **2024 boşluqlarının səbəbi** (eksport çatışmır, yoxsa mağazalar həqiqətən bağlı olub) yoxlanmayıb. Bunu yalnız şirkətin IT şöbəsi təsdiq edə bilər.
- **"Gözlənilən mağaza-gün"** belə hesablanıb: hər mağaza üçün ilk satış günündən son satış gününə qədər hər gün. Mağaza bu dövrdə həqiqətən bağlı olubsa (təmir və s.), boş gün "natamam data" sayılıb. Ekspress mağazalar bu hesablamaya daxil edilməyib, çünki onlar ümumiyyətlə hər gün işləməyib.
- **"Tam data olan aylar" müqayisəsi** cəmi 4 aya əsaslanır və aylar arasında fərq böyükdür (−22,8% ... +36,4%). Real illik artımı dəqiq demək üçün 2024-ün itən datası lazımdır.
- Ekspress mağazaların supermarket içində olması **adlarından çıxarılıb**, yoxlanmayıb.
- `POST_TERMINAL`-ın "Nağd" sayılması şirkətin xəritəsindəndir. POS terminal əslində kart ödənişi ola bilər (bax `02_temizleme.md`, Q9).
- `Mənfəət` və `Marja %` bu faylda işlədilməyib: maya dəyəri 85 235 satış sətrində 0-dır (bax `03_model_ve_dax.md`).
- Qrafiklər Python-da çəkilib. Power BI-da eyni vizual bir az fərqli görünəcək, amma rəqəmlər eyni olmalıdır.
