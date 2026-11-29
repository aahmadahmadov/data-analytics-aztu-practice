# Təqdimat planı — 3_TexnoModa

## Qısaca (3 cümlə)
Bu fayl təqdimatın slayd-slayd planıdır: hər slaydda nə görünəcək və sən nə deyəcəksən. Tapşırıq (`OXU_MENI.txt`) slayd sayı və ya vaxt limiti **vermir**, ona görə standart format seçdik: **10 slayd, təxminən 9,5 dəqiqə** (7–10 dəq aralığı). Tapşırığın tələbi "ən azı 5 nəticə + kampaniyaların effektivliyi barədə rəy"dir: planda 7 nəticə, 1 gözlənilməyən nəticə və kampaniyalar üçün ayrıca slayd var.

## Hazırlıq
- Slaydları PowerPoint-də və ya Google Slides-da qur. Ekran şəkilləri Power BI-dan (`POWERBI_QURMA.md`-ni izləyərkən saxladıqların) və `qrafikler/` qovluğundandır.
- Mümkünsə, slayd 5 və 8-də **Power BI-ı canlı** göstər (drill-down et, İl slicer-ində 2025 seç). Kompüter problemi olsa, ekran şəkli ehtiyat kimi slaydda qalsın.
- "Deyiləcək mətn"i əzbərləmə. Öz sözlərinlə de, rəqəmləri isə dəqiq de.
- Bir slayd = bir fikir. Slaydda az mətn, böyük rəqəm.
- Qrafik 11 (onlayn geyim qaytarması) **yalnız şəkildir** — Power BI modelində qurulmur (qaytarmada filial yoxdur).

## Vaxt bölgüsü

| # | Slayd | Vaxt |
|---|---|---|
| 1 | Başlıq və ssenari | 0:30 |
| 2 | Data və onun problemləri | 1:00 |
| 3 | Təmizləmə (Power Query) | 1:00 |
| 4 | Model və DAX ölçüləri | 1:00 |
| 5 | Dashboard: ümumi baxış | 1:00 |
| 6 | Nəticə 1 və 7: kateqoriya və filial | 1:00 |
| 7 | Nəticə 2 və 3: onlayn böyüyür, filiallar düşür | 1:00 |
| 8 | Kampaniyalar: rəy (Nəticə 4 və 5) | 1:15 |
| 9 | Qaytarmalar (Nəticə 6 + gözlənilməyən nəticə) | 1:00 |
| 10 | Tövsiyələr və yekun | 0:45 |
| | **Cəmi** | **~9:30** |

---

## Slayd 1 — TexnoModa: 2024–2025 satış analizi
**Ekranda:** başlıq "TexnoModa — elektronika və geyim satışları, 2024–2025", sənin adın, qrup, tarix. Altında rəhbərliyin 5 sualı kiçik şriftlə: Hansı kateqoriya? Hansı filial? Kampaniyalar işləyirmi? Onlayn necə böyüyür? Nə və niyə qaytarılır?

**Deyiləcək mətn:**
> TexnoModa 5 fiziki filialı və onlayn mağazası olan pərakəndə şirkətdir. Elektronika, geyim və aksesuar satır. Rəhbərlik 5 sual verib: hansı kateqoriya və filial gəlirlidir, kampaniyalar işləyirmi, onlayn necə böyüyür və nə niyə qaytarılır. Mən bu suallara Power BI-da dashboard qurub cavab verdim.

**Vaxt:** 0:30

## Slayd 2 — Data: 5 fayl, 3 format, çox "çirk"
**Ekranda:** solda 5 ikon: CSV (satış), JSON (qaytarma), Excel 2 vərəq (məhsul), Excel (filial), Excel (kampaniya). Sağda 4 böyük rəqəm:
- **140 404** satış sətri, onlardan **1 390** təkrar
- Endirim **22** cür: `10%`, `0.10`, `10`, `yoxdur`
- Filial **22** cür: `28 Mall`, `28MALL`, `Website`...
- Məhsul kodu **7** formada → **25 078** sətir məhsulsuz

**Deyiləcək mətn:**
> Data 5 fayldan ibarət idi: CSV, iç-içə JSON və Excel, biri iki vərəqli. Əvvəlcə heç nəyi dəyişmədən hər sütunu yoxladım. Gördüm ki, eyni 10% endirim üç cür yazılıb, filial 22 cür yazılıb, məhsul kodları 7 formadadır. Üstəlik 1 390 təkrar sətir var idi və onlar qaytarmaları da ikiləşdirirdi.

**Vaxt:** 1:00

## Slayd 3 — Təmizləmə: Power Query və sübut
**Ekranda:** Power Query-nin **Applied Steps** panelinin ekran şəkli (`Satislar_hazirliq`, Azərbaycanca addım adları görünsün). Yanında 3 "əvvəl → sonra" nümunəsi:
- `10%`, `0.10`, `10` → `0,10`
- `tm-0054`, `TM0054`, `TM-54` → `TM-0054`
- `45292` → `2024-01-01`

Aşağıda böyük: **6 528 / 6 528** qaytarmanın geri ödənişi bizim formulla tutur. **140 404 → 139 014** sətir, bağlanmayan kod **0**.

**Deyiləcək mətn:**
> Təmizləməni Power Query-də etdim, hər addıma Azərbaycanca ad verdim. Endirim üçün bir qayda qoydum: faiz işarəsi varsa və ya rəqəm birdən böyükdürsə, yüzə böl. Qaydamı müstəqil mənbə ilə yoxladım: qaytarmaların geri ödənişi 6 528-in hamısında mənim hesabladığım məbləğlə kuruşuna qədər eyni çıxdı. Təmizləmədən sonra heç bir satış məhsulsuz və ya filialsız qalmadı.

**Vaxt:** 1:00

## Slayd 4 — Model: qoşa ulduz və 28 ölçü
**Ekranda:** Power BI **Model view** ekran şəkli: aşağıda `Satislar` və `Qaytarmalar`, yuxarıda `Tarix` və `Mehsullar` (ikisinə də bağlı), yanda `Filiallar` və `Kampaniyalar`. Sağda ölçülərin siyahısı: Xalis satış, Mənfəət, Mənfəət marjası, Qaytarma faizi, Orta səbət dəyəri, Onlayn payı, YoY artım %, Top 10, Kampaniya effekti %, Kampaniya mənfəət effekti %...

**Deyiləcək mətn:**
> Modeldə iki fakt cədvəli var: satışlar və qaytarmalar. Onları birbaşa bağlamadım, təqvim və məhsul kataloqu vasitəsilə əlaqələndirdim ki, filtrlər qarışmasın. Təqvimi 2026-cı ilin yanvarına qədər uzatdım, çünki 94 qaytarma ora düşür. 28 DAX ölçüsü yazdım, Python-da hesabladığım rəqəmlərlə yoxladım.

**Vaxt:** 1:00

## Slayd 5 — Dashboard: 2 il bir baxışda
**Ekranda:** Səhifə 1 (Ümumi baxış) ekran şəkli. KPI-lar: **40,79 mln AZN** xalis satış · **11,19 mln AZN** mənfəət · **27,4%** marja · **446,01 AZN** orta səbət · **35,4%** onlayn payı. İl = 2025: **YoY +16,2%**. Aylıq satış xətti (2024 boz, 2025 mavi).
Canlı demo varsa: Səhifə 2-də Elektronika → Telefonlar → smartfonlar drill-down-u göstər.

**Deyiləcək mətn:**
> Dashboard 5 əsas səhifədir, hər biri rəhbərliyin bir sualına cavab verir. İki ildə xalis satış 40,8 milyon manat, mənfəət 11,2 milyon, marja 27,4 faizdir. 2025-də satış 16 faiz artıb. Dekabr 2025 yeganə düşən aydır, amma bu, təqvim effektidir: 2024-ün Black Friday-inin bir günü Dekabra düşmüşdü.

**Vaxt:** 1:00

## Slayd 6 — Nəticə 1 və 7: Elektronika satış gətirir, geyim mənfəət
**Ekranda:** `qrafikler/01_kateqoriya_satis_menfeet.png` (və ya Səhifə 2-nin kateqoriya bar-ı). İki böyük rəqəm: Elektronika **satışın 73,6%-i, marja 20,6%** · Geyim **satışın 12,7%-i, marja 57,2%**. Aşağıda kiçik: Lənkəran **898,1 AZN/m²** vs 28 Mall **2 891,1 AZN/m²** (`03_filial_menfeet.png`).

**Deyiləcək mətn:**
> Satışın dörddə üçünü elektronika gətirir, amma hər 100 manatdan cəmi 20,6 manat mənfəət qalır. Geyimdə isə 57 manat qalır. Ona görə geyim satışın 13 faizi olsa da, mənfəətin 26,5 faizini verir. Filiallarda marja eynidir, fərq yalnız həcmdədir. Ən zəifi Lənkərandır: hər kvadrat metrdən 28 Mall-dan təxminən üç dəfə az qazanır.

**Vaxt:** 1:00

## Slayd 7 — Nəticə 2 və 3: Onlayn böyüyür, köhnə filiallar düşür
**Ekranda:** `qrafikler/07_onlayn_payi_aylar.png` (və ya Səhifə 1-in onlayn payı xətti): **23,7% → 45,0%**. Yanında `08_kanal_yoy_aylar.png`. Böyük rəqəmlər: Onlayn **+58,15%** (2025) · köhnə 4 filial Avqust–Dekabr **−27,75%**. Kiçik: onlayn — mənfəətin **35,3%-i**, ən gəlirli "filial".

**Deyiləcək mətn:**
> Onlayn mağaza artıq ən gəlirli filialdır: mənfəətin 35 faizi. 2025-də onlayn satış 58 faiz artıb və payı 24 faizdən 45 faizə qalxıb. Artım səbətdən yox, yeni sifarişlərdən gəlir, marja da fiziki ilə eynidir. Eyni vaxtda köhnə 4 filial ilin ikinci yarısında 28 faiz düşüb. Ehtimal ki, müştərilər onlayna keçir, amma müştəri ID-si olmadığı üçün bunu sübut edə bilmirəm.

**Vaxt:** 1:00

## Slayd 8 — Kampaniyalar: satışı artırır, mənfəəti yox
**Ekranda:** Səhifə 4-ün ekran şəkli — iki bar yan-yana: satış effekti və mənfəət effekti (və ya `qrafikler/06_kampaniya_effekti.png` + `05_kampaniya_gundelik_menfeet.png`). Böyük rəqəmlər:
- Kampaniya günü: satış **+53,1%**, mənfəət **+5,5%**
- Black Friday 2025: satış **+224,9%**, mənfəət **−84,1%** (gündə 2 583,56 vs 16 268,24 AZN)
- Elektronika Black Friday-də: **−116 115,54 AZN** (marja −6,68%)
- Ən yaxşısı: Məktəbə qayıdış — uşaq geyimi **+339–344%**, marja **44%**

Canlı demo varsa: İl slicer-ində 2025 seç, Black Friday barlarını göstər.

**Deyiləcək mətn:**
> Kampaniyaları satışla yox, mənfəətlə də ölçdüm. Kampaniya günlərində satış 53 faiz artır, amma mənfəət cəmi 5,5 faiz. İki ildə 1,58 milyon manat endirim verilib, əlavə mənfəət isə cəmi 86 min olub. Black Friday ən böyük satış, amma ən böyük itkidir: 30 faiz endirim elektronikanın 20 faizlik marjasından böyükdür, elektronika zərərlə satılır. Ən yaxşı kampaniya kiçik Məktəbə qayıdışdır: uşaq geyimi satışı 4 dəfədən çox artır, marja 44 faiz qalır. Rəyim: endirim marjadan kiçik olmalıdır.

**Vaxt:** 1:15

## Slayd 9 — Qaytarmalar: geyim ölçüyə, elektronika qüsura görə
**Ekranda:** solda Səhifə 5-in səbəb bar-ı və ya `qrafikler/10_qaytarma_sebeb.png`: geyim **7,04%**, elektronika **3,26%**. Ortada: **Novex AirBeat 3** — **284** qaytarma, **43** batareya şişməsi (hamısı bu məhsulda). Sağda **gözlənilməyən nəticə** — `qrafikler/11_bonus_qaytarma_kanal.png`: onlayn geyim **14,09%** vs mağazada **3,09%** (4,6 dəfə). Kiçik qeyd: "yalnız Python analizi".

**Deyiləcək mətn:**
> Geyim elektronikadan iki dəfə çox qaytarılır və səbəblər tam fərqlidir: geyimdə ölçü və rəng, elektronikada texniki qüsur. Bir qulaqlıq, Novex AirBeat 3, 284 qaytarma ilə liderdir və datadakı bütün 43 "batareya şişib" halı ondadır, bu təhlükəsizlik məsələsidir. Ən gözlənilməyən tapıntım: onlayn alınan geyim mağazada alınandan 4,6 dəfə çox qaytarılır, elektronikada isə fərq yoxdur. Bunu Python-da tapdım, çünki Power BI modelində qaytarmanın filialı yoxdur.

**Vaxt:** 1:00

## Slayd 10 — Tövsiyələr və yekun
**Ekranda:** 3 tövsiyə, hər biri bir sətir:
1. Black Friday-də elektronikaya **10–15%** endirim, 30% yalnız geyim və aksesuara
2. Onlayn geyim: **ölçü cədvəli, real foto**; Novex AirBeat 3-ü tədarükçü ilə yoxla
3. **Onlayna sərmayə**, Lənkəran filialının xərclərini yenidən dəyərləndir

Aşağıda kiçik şriftlə: "Səbəblər fərziyyədir: datada müştəri ID-si, kirayə və reklam xərcləri yoxdur."

**Deyiləcək mətn:**
> Üç tövsiyəm var. Birincisi, Black Friday-də elektronikaya endirimi 10–15 faizə endirmək: Yeni il 10 faiz endirimlə satışı 43–60 faiz artırır və marja 24 faiz qalır. İkincisi, onlayn geyim üçün dəqiq ölçü cədvəli və real fotolar: bu, qaytarmadan itən mənfəətin 31 faizidir. Üçüncüsü, onlayna sərmayə və Lənkəran filialının xərclərinə yenidən baxmaq. Bunlar müşahidədir, səbəbləri təsdiqləmək üçün əlavə data lazımdır. Təşəkkür edirəm, suallarınızı gözləyirəm.

**Vaxt:** 0:45

---

## Suallara hazırlıq
Ən ehtimal olunan suallar və qısa cavablar: [`IZAH.md`](IZAH.md), "Müəllim soruşa bilər" bölməsi.

## Power BI-da sən nə etməlisən
☐ `POWERBI_QURMA.md`-ni izləyərkən bu ekran şəkillərini saxla: Applied Steps (`Satislar_hazirliq`), Model view, Səhifə 1, Səhifə 2 (drill-down açıq), Səhifə 4, Səhifə 5.
☐ Təqdimatdan əvvəl canlı demonu bir dəfə məşq et: Elektronika → Telefonlar drill-down və İl = 2025 seçimi Səhifə 4-də.

## Yoxlanmayanlar
- Slayd vaxtları təxminidir, ucadan oxunaraq ölçülməyib. Məşq edəndə saat tut.
- Tapşırıqda slayd/vaxt limiti yoxdur. Müəllim daha qısa limit deyibsə, slayd 6 və 7-ni birləşdirmək olar.
- Power BI ekran şəkilləri hələ yoxdur (dashboard Windows-da qurulmalıdır).
