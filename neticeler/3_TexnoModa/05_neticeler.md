# Nəticələr (insight) — 3_TexnoModa

## Qısaca (3 cümlə)
Rəhbərliyin 5 sualına (hansı kateqoriya, hansı filial, kampaniyalar, onlayn artım, qaytarmalar) Python ilə rəqəmlə cavab verdik və 12 qrafik çəkdik. Ən güclü nəticə: kampaniya günlərində gündəlik satış adi gündən **53,06%** çoxdur, amma gündəlik mənfəət cəmi **5,50%** çoxdur. Black Friday günü isə adi gündən **84%** az mənfəət gətirir (2025: gündə 2 583,56 vs 16 268,24 AZN). 7 nəticə, 2 gözlənilməyən nəticə, kampaniyalar barədə ayrıca rəy və 3 tövsiyə hazırdır.

## Nə üçün lazımdır?
Dashboard "nə baş verir" göstərir. Bu fayl isə "bu nə deməkdir və nə etməli" deyir. Həkim analiz cavabına baxıb diaqnoz qoyduğu kimi, biz də rəqəmlərə baxıb səbəb **ehtimalı** irəli sürürük.

> **Diqqət: rəqəmlərin birlikdə dəyişməsi (korrelyasiya) hələ səbəb demək deyil.** Məsələn, "onlayn böyüyür, fiziki filiallar düşür" faktdır. "Müştərilər filialdan onlayna keçir" isə ehtimaldır: datada müştəri ID-si yoxdur, eyni adamın kanal dəyişdiyini yoxlaya bilmirik. Ona görə mətndə "ehtimal ki" yazırıq.

## Necə etdik (addım-addım)
1. `temiz_data/` içindəki 5 cədvəli bir cədvəldə birləşdirdik (Power BI-dakı model əlaqələri kimi): hər satış sətrinin yanına məhsul, filial və həmin günün kampaniyası gəldi.
2. Ölçüləri **03-cü mərhələdəki DAX ölçüləri ilə eyni qayda ilə və eyni adlarla** hesabladıq. Skript əvvəlcə yoxlayır ki, ümumi rəqəmlər cavab açarı ilə eynidir (xalis satış 40 788 701,53 AZN, mənfəət 11 186 237,52 AZN, 91 453 sifariş, geri ödəniş 1 476 835,53 AZN).
3. Hər sual üçün ayrıca blokda cədvəl çap etdik və qrafik çəkdik.
4. Ədalətli müqayisə üçün **gündəlik orta** rəqəmlərdən istifadə etdik. Səbəb: Black Friday 7 gündür, adi günlər isə ildə ~300. Ümumi satışı müqayisə etsək, adi günlər sadəcə "gün çox olduğu üçün" qalib gələrdi. Eyni səbəbdən Sumqayıt Park (F05, 2025-04-01-də açılıb) üçün "gündə" və "m² başına" rəqəmlərə baxdıq.

Skripti işə salmaq (repo kökündən, ~5 saniyə):
```bash
.venv/bin/python neticeler/3_TexnoModa/scripts/04_analiz.py
```
Bütün rəqəmlər bu skriptin çıxışındandır. Qrafiklər `qrafikler/` qovluğuna yazılır.

**İki yeni termin:**
- **Gündəlik orta mənfəət** = mənfəət ÷ satış olan gün sayı. Dashboard üçün yeni ölçüdür (bax `04_dashboard_plani.md`, bölmə 0.1).
- **Əlavə mənfəət** = (kampaniya gününün mənfəəti − həmin ilin adi gününün mənfəəti) × kampaniya gün sayı. "Kampaniya olmasaydı, o günlər adi gün kimi keçərdi" fərziyyəsinə əsaslanır.

---

## Sual 1. Hansı kateqoriya daha gəlirlidir?

**Cavab:** Satışa görə **Elektronika**, hər 1 AZN-in gəlirliliyinə görə **Geyim**.

| Kateqoriya | Xalis satış (AZN) | Satış payı | Mənfəət (AZN) | Mənfəət payı | Mənfəət marjası | Qaytarmadan sonra mənfəət (AZN) |
|---|---|---|---|---|---|---|
| Elektronika | 30 023 770,55 | 73,6% | 6 177 739,10 | 55,2% | 20,58% | 5 975 973,19 |
| Geyim | 5 173 918,79 | 12,7% | 2 959 220,81 | 26,5% | **57,19%** | 2 754 964,83 |
| Aksesuar | 5 591 012,19 | 13,7% | 2 049 277,61 | 18,3% | 36,65% | 1 987 046,16 |

- Hər 100 AZN satışdan **Geyimdə 57,2 AZN**, **Elektronikada 20,6 AZN** mənfəət qalır.
- Alt-kateqoriyalarda ən çox mənfəəti **Telefonlar** gətirir (1 978 217,03 AZN, mənfəətin 17,7%-i). İkinci yerdə **Qadın geyimi**dir (1 736 061,24 AZN, 15,5%). Halbuki Qadın geyiminin satışı (2 954 674,68) Telefonlarınkından (12 515 600,07) qat-qat azdır.
- Ən aşağı marja: **Kompüter 15,52%** və **Telefonlar 15,81%**. Ən yüksək: Qadın 58,76%, Kişi 56,81%, Çanta 55,52%.
- Qaytarmalardan sonra da sıra dəyişmir: geyim ən çox qaytarılır (7,04%), amma marjası o qədər yüksəkdir ki, yenə də ikinci yerdədir.

![Kateqoriya: satış və mənfəət payı](qrafikler/01_kateqoriya_satis_menfeet.png)
![Alt-kateqoriya marjası](qrafikler/02_altkateqoriya_marja.png)

**Power BI-da:** Clustered bar chart, Y oxunda `Kateqoriya iyerarxiyası` (drill-down ilə Kateqoriya → Alt-kateqoriya → Məhsul), X oxunda `[Mənfəət]`, Tooltips-ə `[Mənfəət marjası]`. Yanında **Matrix**: sətirdə `Kateqoriya iyerarxiyası`, dəyərlərdə `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarmadan sonra mənfəət]`.

## Sual 2. Hansı filial daha gəlirlidir?

**Cavab:** **Onlayn mağaza (F00)** ən gəlirli "filial"dır: 2 ildə mənfəətin **35,3%-i** (3 951 472,59 AZN). Fiziki filiallardan **F01 Gənclik Mall** (2 589 046,21 AZN, 23,1%) və **F02 28 Mall** (2 396 198,25 AZN, 21,4%) öndədir. Ən zəifi **F04 Lənkəran Mərkəz**dir.

Bütün filiallarda marja demək olar eynidir (**26,75%–27,73%**), orta səbət də yaxındır (431,85–455,11 AZN). Yəni filiallar **qiymətlə yox, satış həcmi ilə** fərqlənir.

2025 üçün ədalətli müqayisə (F05 yalnız 274 gün işləyib):

| Filial | Gündəlik orta mənfəət (AZN) | İllik mənfəət / m² (AZN) | İllik mənfəət / işçi (AZN) | YoY artım % (2025) |
|---|---|---|---|---|
| F00 Onlayn mağaza | 6 614,2 | — (sahəsi yoxdur) | 96 568 | **+58,15%** |
| F01 Gənclik Mall | 3 233,5 | 2 810,1 | 65 569 | −17,54% |
| F02 28 Mall | 3 009,9 | **2 891,1** | 68 664 | −15,37% |
| F03 Gəncə Mall | 1 735,5 | 2 111,5 | 57 587 | −10,26% |
| F05 Sumqayıt Park | 1 645,8 | 1 937,8 | 50 059 | *(yeni, 2024 yoxdur)* |
| F04 Lənkəran Mərkəz | 639,8 | **898,1** | **25 946** | +0,70% |

- **F05** açılışdan 9 ay sonra gündəlik mənfəətdə artıq **F03 Gəncə Mall**-a çatıb (1 645,8 vs 1 735,5 AZN).
- **F04** hər kvadrat metrdən ildə 898,1 AZN mənfəət gətirir, F02 isə 2 891,1 AZN. İşçi başına da ən aşağıdır.

![Filial mənfəəti](qrafikler/03_filial_menfeet.png)
![Filial YoY](qrafikler/04_filial_yoy.png)

**Power BI-da:** Clustered bar chart (Y `Filiallar[Filial adı]`, X `[Mənfəət]`, azalan sıra). **Matrix**: sətirdə `Filiallar[Filial adı]`, sütunda `Tarix[İl]`, dəyərlərdə `[Xalis satış]`, `[YoY artım %]` (şərti formatlama: mənfi qırmızı). **Bu səhifədə qaytarma ölçülərini qoyma** — `Qaytarmalar`-da filial yoxdur, hər filialda eyni ümumi rəqəm görünər (bax `03_model_ve_dax.md`, bölmə 1).

## Sual 3. Kampaniyalar nə qədər təsirli olub?

**Cavab:** Satışa görə **çox təsirli**, mənfəətə görə **zəif**. Kampaniya günlərində gündəlik satış adi gündən **+53,06%** (77 733,64 vs 50 784,75 AZN), amma gündəlik mənfəət cəmi **+5,50%** çoxdur (15 980,38 vs 15 147,74 AZN). İki ildə kampaniyalara **1 584 919,89 AZN endirim** verilib, adi günlərlə müqayisədə əlavə mənfəət isə cəmi **86 397,13 AZN** olub.

Kampaniya bir-bir (müqayisə: həmin ilin adi günü; 2024 = gündə 47 370,07 AZN satış / 14 103,64 AZN mənfəət, 2025 = 54 449,28 / 16 268,24):

| İl | Kampaniya | Gün | Kampaniya effekti % (satış) | Mənfəət marjası | Mənfəət effekti % | Əlavə mənfəət (AZN) | Endirim məbləği (AZN) |
|---|---|---|---|---|---|---|---|
| 2024 | 11.11 | 1 | +118,40% | 14,61% | +7,14% | +1 007,28 | 25 151,47 |
| 2024 | Black Friday | 7 | **+222,95%** | **2,32%** | **−74,80%** | **−73 842,75** | 458 941,57 |
| 2024 | Məktəbə qayıdış | 27 | +19,42% | 29,79% | +19,50% | +74 257,77 | 18 691,67 |
| 2024 | Novruz endirimləri | 11 | +27,79% | 18,98% | −18,54% | −28 755,92 | 117 508,22 |
| 2024 | Yeni il | 12 | +60,09% | 23,56% | +26,67% | +45 133,19 | 101 109,96 |
| 2025 | 11.11 | 1 | +96,16% | 20,16% | +32,39% | +5 269,52 | 21 971,41 |
| 2025 | Black Friday | 7 | **+224,93%** | **1,46%** | **−84,12%** | **−95 792,76** | 530 773,64 |
| 2025 | Məktəbə qayıdış | 27 | +14,56% | 29,87% | +14,52% | +63 765,21 | 21 089,97 |
| 2025 | Novruz endirimləri | 11 | +29,36% | 18,43% | −20,21% | −36 162,33 | 136 725,88 |
| 2025 | Yay endirimi | 20 | +42,75% | 27,51% | +31,45% | **+102 318,75** | 49 027,27 |
| 2025 | Yeni il | 12 | +43,15% | 23,99% | +14,96% | +29 199,18 | 103 928,84 |

**Kampaniyanın öz kateqoriyasında** (əhatəsində) baxanda:
- **Məktəbə qayıdış** (yalnız uşaq geyimi, 20%): uşaq geyiminin gündəlik satışı **+344,03%** (2024) və **+339,13%** (2025), marja **44%** qalır. Ən təsirli kampaniyadır.
- **11.11** (yalnız elektronika, 25%): elektronika satışı +116,97% / +64,79%, amma marja **1,19% / 3,30%**.
- **Yay endirimi** (yalnız geyim, 25%): geyimin özü cəmi **+5,97%** artıb. Amma həmin günlərdə **endirimsiz** elektronika **+47,67%**, aksesuar **+50,55%** artıb. Ehtimal ki, kampaniya mağazaya müştəri gətirib və onlar başqa mallar da alıblar. Ya da bu artım kampaniya ilə əlaqəsizdir (məsələn, yay mövsümü). Datadan bunu ayırmaq olmur, **yoxlanmayıb**.
- **Black Friday**-də elektronika **zərərlə** satılıb: 2 ildə **−116 115,54 AZN** mənfəət (marja −6,68%). Aksesuar 14,28%, geyim 43,41% marja ilə qalıb.

![Kampaniya günü mənfəəti](qrafikler/05_kampaniya_gundelik_menfeet.png)
![Kampaniya effekti](qrafikler/06_kampaniya_effekti.png)

**Power BI-da:** Clustered bar chart (Y `Tarix[Kampaniya]`, X `[Kampaniya effekti %]`), yanında eyni bar `[Kampaniya mənfəət effekti %]` ilə (yeni ölçü). **Matrix**: sətirdə `Tarix[İl]` → `Tarix[Kampaniya]`, dəyərlərdə `[Gündəlik orta satış]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`. Sətirdə `Kampaniyalar[Kampaniya açarı]` ilə **Table**: `[Kampaniya satışı]`, `[Endirim məbləği]`, `[Mənfəət marjası]`.

### Kampaniyaların effektivliyi barədə rəy (marja itkisi daxil)
1. **Kampaniyalar satışı artırır, mənfəəti demək olar artırmır.** Satış +53,06%, mənfəət +5,50%. 1 584 919,89 AZN endirimin qarşılığında 2 ildə cəmi 86 397,13 AZN əlavə mənfəət gəlib.
2. **Black Friday ən böyük satış, ən böyük itkidir.** Gündəlik satış 3 dəfədən çox artır (+223–225%), amma marja adi gündəki 29,83%-dən **1,5–2,3%**-ə düşür. Nəticədə Black Friday günü adi gündən **74,80% (2024) və 84,12% (2025) az mənfəət** gətirir. İki ildə 14 Black Friday gününün itkisi: **−169 635,51 AZN**. Səbəb ehtimal ki budur: 30% endirim elektronikanın 20,6% marjasından böyükdür, ona görə elektronika maya dəyərindən ucuz satılır.
3. **Novruz endirimləri (15%) də mənfəəti azaldır:** satış +28–29%, mənfəət −19–20%. İki ildə −64 918,25 AZN.
4. **Yaxşı işləyənlər:** Yay endirimi (+102 318,75 AZN), Məktəbə qayıdış (+74 257,77 və +63 765,21), Yeni il (+74 332,37, iki il birlikdə). Ortaq cəhət: ya endirim kiçikdir (Yeni il 10%), ya da yüksək marjalı geyimə verilir (marja endirimdən sonra da 44–47% qalır).
5. **Məhdudiyyət:** müqayisə "adi günün ortası" ilədir. Mövsüm (dekabr təbii güclüdür), kampaniyadan əvvəl müştərinin "gözləməsi" və kampaniyadan sonrakı düşüş ayrılmayıb.

## Sual 4. Onlayn satış necə böyüyür?

**Cavab:** Sürətlə və sabit. Onlayn satış 2024-də **5 594 955,08**, 2025-də **8 848 492,44 AZN**-dir (**+58,15%**). Onlayn payı **23,73%-dən** (Yanvar 2024) **44,96%-ə** (Dekabr 2025) qalxıb. 2025-in hər ayında pay 2024-ün eyni ayından yüksəkdir.

- **Artım sifariş sayından gəlir, səbətdən yox:** onlayn sifariş **+56,49%** (12 715 → 19 898), orta səbət cəmi +1,06% (440,03 → 444,69 AZN).
- **Bütün kateqoriyalarda eyni sürətlə:** 2025-də onlayn payı aksesuarda 40,23%, elektronikada 40,39%, geyimdə 40,35%-dir.
- **Website və Mobil tətbiq bərabər böyüyür:** Mobil tətbiq 1 106 064,29 → 1 774 580,38, Website 1 132 244,50 → 1 820 549,08 AZN. (Onlayn satışın böyük hissəsində alt-kanal yazılmayıb: 2025-də 5 253 362,97 AZN.)
- **Onlayn marjası fiziki ilə eynidir** (F00 27,36%, fiziki filiallar 26,75–27,73%). Yəni onlayn böyümə mənfəəti azaltmır.
- **Fiziki tərəf:** fiziki satış 13 272 618,16 → 13 072 635,86 AZN (−1,51%), yeni F05 daxil. Köhnə 4 filial (F01–F04) Yanvar–İyulda **−3,31%**, Avqust–Dekabrda isə **−27,75%** düşüb. Dekabrda −41,69% (bunun bir hissəsi təqvim effektidir, bax Bonus 2).

![Onlayn payı aylar üzrə](qrafikler/07_onlayn_payi_aylar.png)
![Onlayn və köhnə filiallar YoY](qrafikler/08_kanal_yoy_aylar.png)

**Power BI-da:** **Line chart**: X `Tarix[İl-Ay]`, Y `[Onlayn payı]`. İkinci **Line chart**: X `Tarix[Ay]`, Y `[Xalis satış]`, Legend `Filiallar[Kanal]`, slicer-də İl. **Matrix**: sətirdə `Filiallar[Kanal]`, sütunda `Tarix[İl]`, dəyərdə `[Xalis satış]`, `[YoY artım %]`, `[Sifariş sayı]`, `[Orta səbət dəyəri]`.

## Sual 5. Hansı məhsullar çox qaytarılır və niyə?

**Cavab:** **Geyim** (bütün qaytarmaların 3 813-ü, 6 528-dən). Qaytarma faizi: Qadın **7,14%**, Kişi **7,06%**, Uşaq **6,85%**. Elektronika və aksesuar alt-kateqoriyaları 2,78–3,69% arasındadır.

**Niyə?** Səbəblər kateqoriyaya görə tam fərqlidir:
- **Geyim:** Ölçü uyğun gəlmədi (1 007), Fikrimi dəyişdim (957), Rəng fərqlidir (945), Keyfiyyət pisdir (904). "Ölçü" + "rəng" geyim qaytarmalarının **51,19%-i**dir. Ehtimal ki, müştəri paltarı almadan əvvəl geyinib baxmır və ya rəngi düz görmür.
- **Elektronika və aksesuar:** texniki səbəblər (İşləmir, Qüsurlu məhsul, Səs problemi, Batareya şişib) qaytarmaların **62,80%-i**dir.

**Konkret məhsullar:**
- **Novex AirBeat 3 (TM-0011)** — ən çox qaytarılan məhsul: **284** qaytarma (6,09%), geri ödəniş 41 057,22 AZN. Səbəblər: İşləmir 77, Səs problemi 65, Qüsurlu 59, **Batareya şişib 43**. Datadakı bütün 43 "Batareya şişib" qaytarması məhz bu məhsuldandır. Bu, keyfiyyət və **təhlükəsizlik** siqnalıdır.
- Faizə görə ən çox (≥500 satış sətri olanlar): Lilia Don Mini **8,99%** (Rəng fərqlidir), Balaca Məktəb forması Plus 8,47% (Fikrimi dəyişdim), Urbano Cins şalvar Classic 8,39% (Keyfiyyət pisdir), Moda Line Köynək X 8,33%, Urbano Cins şalvar Plus 8,30%.
- Qaytarma faizi artır: 2024 **4,21%**, 2025 **4,99%**. Qaytarmalar şirkətə 2 ildə **468 253,34 AZN** mənfəət itkisi verib.

![Alt-kateqoriya qaytarma faizi](qrafikler/09_qaytarma_altkateqoriya.png)
![Qaytarma səbəbləri](qrafikler/10_qaytarma_sebeb.png)

**Power BI-da:** Clustered bar chart (Y `Kateqoriya iyerarxiyası`, X `[Qaytarma faizi]`, drill-down ilə məhsula qədər). Clustered bar (Y `Qaytarmalar[Səbəb]`, X `[Qaytarma sayı]`). **Matrix**: sətirdə `Mehsullar[Məhsul (kod)]`, sütunda `Qaytarmalar[Səbəb]`, dəyərdə `[Qaytarma sayı]`, Top N = 10 by `[Qaytarma sayı]`. Line chart: X `Tarix[İl-Ay]`, Y `[Qaytarma faizi]`. Filial/kanal slicer-i bu səhifədə **olmamalıdır**.

---

## Təqdimat üçün nəticələr

Hər nəticə = rəqəm + müqayisə + səbəb ehtimalı.

**1. Elektronika satışı gətirir, geyim mənfəəti.** Elektronika satışın 73,6%-i, amma mənfəətin 55,2%-idir (marja 20,58%). Geyim satışın 12,7%-i, mənfəətin 26,5%-idir (marja 57,19%). Hər 100 AZN-dən geyimdə 57,2 AZN, elektronikada 20,6 AZN qalır. Ehtimal ki, elektronikada bazar rəqabəti qiyməti aşağı saxlayır, geyimdə isə öz brendlər yüksək əlavə qiymət verir.

**2. Onlayn mağaza artıq ən gəlirli "filial"dır və yeganə sürətlə böyüyən kanaldır.** Mənfəətin 35,3%-i, 2025-də +58,15% artım, işçi başına illik mənfəət 96 568 AZN (fiziki filiallarda 25 946–68 664). Artım yeni sifarişlərdən gəlir (+56,49%), səbət eyni qalır. Marja fiziki ilə eynidir, yəni onlayn böyümə "ucuz" deyil.

**3. Köhnə fiziki filiallar ilin ikinci yarısında kəskin düşüb.** F01–F04 Yanvar–İyulda −3,31%, Avqust–Dekabrda −27,75%. Eyni vaxtda onlayn payı 39–45%-ə qalxıb. Ehtimal ki, müştərilər onlayna keçir. F05-in açılışı (Sumqayıt) tək səbəb ola bilməz, çünki Bakıdan uzaq Gəncə Mall da −10,26% düşüb. Müştəri ID-si olmadığı üçün bu **yoxlanmayıb**.

**4. Black Friday satış bayramı, mənfəət itkisidir.** Gündəlik satış +223–225%, amma marja 1,5–2,3%. Black Friday günü adi gündən 74,80% (2024) və 84,12% (2025) az mənfəət gətirir. Elektronika bu günlərdə maya dəyərindən ucuz satılıb: 2 ildə −116 115,54 AZN. Səbəb ehtimal ki, 30% endirimin elektronikanın 20,6% marjasından böyük olmasıdır.

**5. Ən təsirli kampaniya ən kiçiyidir: Məktəbə qayıdış.** Uşaq geyimində gündəlik satış +339–344%, marja 44% qalır. 2 ildə +138 022,98 AZN əlavə mənfəət (74 257,77 + 63 765,21). Yeni il (10% endirim) də mənfəəti artırır (+14,96–26,67%). Ehtimal ki, kiçik endirim və ya yüksək marjalı mal "satış artır, mənfəət qalır" balansını verir.

**6. Geyim qaytarması ölçü və rəngdən gəlir, elektronika qaytarması qüsurdan.** Geyim qaytarma faizi 7,04%, elektronika 3,26%. Geyimdə səbəblərin 51,19%-i "ölçü" və "rəng"dir. Elektronika və aksesuarda 62,80%-i texniki problemdir. Bir məhsul (Novex AirBeat 3) 284 qaytarma ilə liderdir və bütün 43 "batareya şişib" halı ondadır.

**7. Lənkəran filialı ən az səmərəlidir.** F04 hər m²-dən ildə 898,1 AZN mənfəət gətirir (F02: 2 891,1 AZN), işçi başına 25 946 AZN (F02: 68 664 AZN). Gündəlik mənfəət 639,8 AZN, F05 isə 9 ayda 1 645,8 AZN-ə çatıb. Ehtimal ki, səbəb kiçik şəhər bazarıdır. Lakin F04 satışını saxlayan yeganə köhnə filialdır (+0,70%).

### Bonus 1 (gözlənilməyən). Onlayn alınan geyim 4,6 dəfə çox qaytarılır
Bu nəticə yalnız **Python araşdırmasıdır**. Qaytarmalar cədvəlində filial yoxdur. Burada hər qaytarmanı satış sətrinə `Sətir açarı` ilə bağladıq (6 528-in hamısı bağlandı). Power BI modelində bu əlaqə yoxdur, ona görə bu tapıntı **dashboard-da yox, təqdimatda şəkil kimi** göstərilir.

| Kateqoriya | Fiziki filialda qaytarma faizi | Onlayn qaytarma faizi |
|---|---|---|
| Aksesuar | 3,00% | 3,05% |
| Elektronika | 3,25% | 3,27% |
| **Geyim** | **3,09%** | **14,09%** |

- Elektronika və aksesuarda kanal fərqi yoxdur. Yalnız **onlayn geyim** fərqlənir.
- Onlayn geyim geyim satış sətirlərinin **35,9%-i**, amma geyim qaytarmalarının **71,8%-i**dir (19 437 sətirdən 2 739 qaytarma).
- Kuryerlə (14,17%) və "mağazadan götür" ilə (13,93%) eynidir. Yəni problem çatdırılmada deyil. Ehtimal ki, səbəb müştərinin paltarı **görmədən və geyinmədən** almasıdır.
- Bütün 4 səbəb onlaynda eyni dərəcədə çoxdur (məs. Ölçü 288 fiziki / 719 onlayn, Rəng 292 / 653).
- Onlayn geyim qaytarmaları: geri ödəniş **256 985,73 AZN**, itən mənfəət **146 807,52 AZN** — bütün qaytarmalardan itən mənfəətin **31,4%-i**.
- 2024 → 2025 qaytarma faizinin artması (4,21% → 4,99%) ehtimal ki buradan gəlir: onlayn geyimin faizi dəyişməyib (14,39% → 13,90%), amma onun satış sətri 7 639-dan 11 798-ə qalxıb.

![Qaytarma kanal üzrə](qrafikler/11_bonus_qaytarma_kanal.png)

### Bonus 2 (gözlənilməyən). Dekabr 2025-in −7,71% düşüşü təqvim effektidir
03-cü mərhələdə Dekabr 2025 yeganə mənfi ay idi: 2 094 387,69 → 1 932 880,98 AZN (−7,71%). Səbəb: **Black Friday 2024** 25 noyabr – **1 dekabr** idi, yəni onun 1 günü (191 087,30 AZN) Dekabra düşüb. Black Friday 2025 isə 30 noyabrda bitib. Bu gün çıxılanda Dekabr **+1,55%** artıb (1 903 300,40 → 1 932 880,98). Noyabr + Dekabr birlikdə **+6,54%**-dir. Yəni Dekabrda "problem" yoxdur, ayları müqayisə edərkən kampaniya tarixlərinə baxmaq lazımdır.

![Dekabr YoY](qrafikler/12_dekabr_yoy.png)

---

## Tövsiyələr (rəhbərlik üçün)

**1. Black Friday-də elektronikaya 30% endirimi azaltmaq.** Black Friday-də elektronika 2 ildə −116 115,54 AZN zərərlə satılıb (marja −6,68%). Black Friday günü adi gündən 84% az mənfəət gətirir (2025: 2 583,56 vs 16 268,24 AZN). Müqayisə üçün Yeni il (10% endirim) satışı +43–60% artırır və marja 23,6–24,0% qalır. Təklif: elektronikaya Black Friday-də 10–15% endirim, 30% isə yalnız geyim və aksesuara (Black Friday-də geyim marjası 43,41%).

**2. Onlayn geyim qaytarmasını azaltmaq.** Onlayn geyim 14,09% qaytarılır, fiziki filialda 3,09%. Bu, qaytarmadan itən mənfəətin 31,4%-idir (146 807,52 AZN). Saytda dəqiq ölçü cədvəli, "mənə hansı ölçü uyğundur" köməkçisi, real rəngli fotolar. Onlayn geyim fiziki səviyyəyə ensəydi, 2 ildə **2 138** qaytarma az olardı. Ayrıca: **Novex AirBeat 3**-ü tədarükçü ilə yoxlamaq (284 qaytarma, 43 batareya şişməsi — təhlükəsizlik riski).

**3. Onlayn kanala sərmayə, köhnə filialların planını yenidən baxmaq.** Onlayn +58,15% böyüyür, marja eynidir (27,36%), işçi başına illik mənfəət 96 568 AZN. Köhnə 4 filial Avqust–Dekabrda −27,75% düşüb. F04 Lənkəran m² başına ildə 898,1 AZN mənfəət gətirir (F02: 2 891,1). Təklif: filiallarda "onlayn sifariş — mağazadan götür" xidmətini gücləndirmək (artıq 16 527 satış sətri bu yolla gedir) və F04-ün sahəsini/kirayəsini yenidən dəyərləndirmək.

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Ən gəlirli kateqoriya (mənfəət) | Elektronika, 6 177 739,10 AZN (marja 20,58%) |
| Ən yüksək marjalı kateqoriya | Geyim, 57,19% |
| Ən gəlirli filial | F00 Onlayn mağaza, 3 951 472,59 AZN (35,3%) |
| Ən gəlirli fiziki filial | F01 Gənclik Mall, 2 589 046,21 AZN |
| Kampaniya günü: satış / mənfəət effekti | +53,06% / +5,50% |
| Black Friday 2025: gündəlik mənfəət | 2 583,56 vs adi gün 16 268,24 AZN (−84,12%) |
| Kampaniya endirimi vs əlavə mənfəət (2 il) | 1 584 919,89 vs 86 397,13 AZN |
| Onlayn artım 2025 | +58,15%; payı 23,73% (Yan 2024) → 44,96% (Dek 2025) |
| Köhnə 4 fiziki filial, Avq–Dek 2025 | −27,75% |
| Qaytarma faizi: geyim / elektronika | 7,04% / 3,26% |
| Onlayn geyim / fiziki geyim qaytarması | 14,09% / 3,09% (yalnız Python) |
| Ən çox qaytarılan məhsul | Novex AirBeat 3, 284 qaytarma |

## Yeni terminlər
- **Insight (nəticə)** — datadan çıxan, hərəkətə keçməyə dəyən tapıntı: rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb-nəticə demək deyil.
- **Gündəlik orta satış / mənfəət** — satış (mənfəət) ÷ satış olan gün sayı. Fərqli uzunluqda olan dövrləri (7 günlük Black Friday və 300 adi gün) ədalətli müqayisə edir.
- **Kampaniya effekti %** — kampaniya günündə gündəlik satış adi gündən neçə faiz çoxdur. **Kampaniya mənfəət effekti %** — eynisi, mənfəət üçün.
- **Əlavə mənfəət** — kampaniya günlərinin mənfəəti adi günlərdən nə qədər çox (və ya az) olub.
- **Əhatə** — kampaniyanın endirim verdiyi məhsullar (məs. "Geyim > Uşaq").
- **Təqvim effekti** — rəqəmin dəyişməsi biznesdən yox, tarixlərin fərqli düşməsindən gəlir (Black Friday-in bir günü Dekabra düşdü).
- **m² başına mənfəət** — filialın hər kvadrat metrinin il ərzində gətirdiyi mənfəət. Böyük və kiçik mağazaları ədalətli müqayisə edir.

## Təqdimatda belə deyə bilərsən
> Mən kampaniyaları yalnız satışla yox, mənfəətlə də ölçdüm. Kampaniya günlərində satış 53% artır, amma mənfəət cəmi 5,5%. Ən böyük nümunə Black Friday-dir: satış üç dəfə artır, amma o gün şirkət adi gündən 84% az qazanır, çünki elektronika maya dəyərindən ucuz satılır.
> Onlayn mağaza artıq ən gəlirli filialdır və satışın təxminən yarısına çatıb. Köhnə filiallar isə ilin ikinci yarısında 28% düşüb.
> Ən maraqlı tapıntım: onlayn alınan geyim mağazada alınandan 4,6 dəfə çox qaytarılır, elektronikada isə fərq yoxdur. Bu, ölçü cədvəli və foto ilə həll oluna bilən konkret problemdir.

## Power BI-da sən nə etməlisən
☐ Dashboard-u `04_dashboard_plani.md` ilə qur (2 yeni ölçü daxil).
☐ Hər səhifədə vizualın rəqəmini bu faylla müqayisə et (məs. `[Kampaniya effekti %]` Black Friday 2025 = 224,9%).
☐ Qrafik 11 (onlayn geyim qaytarması) və 12 (Dekabr) şəkillərini təqdimatda istifadə et. Onları Power BI-da qurma: 11 üçün modeldə əlaqə yoxdur, 12 isə tək dəfəlik izahdır.

## Yoxlanmayanlar
- **Səbəblər yoxlanmayıb.** Bütün "ehtimal ki" cümlələri fərziyyədir. Datada müştəri ID-si, rəqib qiymətləri, ölçü məlumatı, kirayə xərci yoxdur.
- **Mənfəət** = xalis satış − maya dəyəri. Kirayə, maaş, çatdırılma, reklam xərcləri datada yoxdur. Real "filial mənfəəti" daha aşağıdır, F04-ün vəziyyəti ehtimal ki daha pisdir.
- **Əlavə mənfəət** "kampaniya olmasaydı, gün adi gün kimi keçərdi" fərziyyəsinə əsaslanır. Mövsüm, kampaniyadan əvvəl gözləmə və sonrakı düşüş ayrılmayıb.
- **Bonus 1** (kanal üzrə qaytarma) yalnız Python-dadır. Power BI-da qurmaq üçün mərhələ 2-də `Qaytarmalar`-a `Filial kodu` əlavə etmək lazımdır.
- **Yay endirimi** günlərində endirimsiz elektronikanın artımının səbəbi yoxlanmayıb.
- Kiçik fərqlər (məs. filial marjaları 26,75–27,73%) təsadüf ola bilər. Statistik test etmədik.
- Qrafiklər Python-da çəkilib. Power BI-da eyni vizual bir az fərqli görünəcək, amma rəqəmlər eyni olmalıdır.
