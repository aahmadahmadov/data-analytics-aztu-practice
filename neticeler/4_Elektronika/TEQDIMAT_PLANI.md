# Təqdimat planı — 4_Elektronika

## Qısaca (3 cümlə)
Bu fayl təqdimatın slayd-slayd planıdır: hər slaydda nə görünəcək və sən nə deyəcəksən. Tapşırığın limiti: **ən çox 10 slayd (PDF)** və **7–10 dəqiqə**, hesabat **canlı** göstərilməlidir. Planda 10 slayd, təxminən 9,5 dəqiqə var və tapşırığın istədiyi hər şey içindədir: 6 suala cavab, təmizləmədə 3 ən çətin problem, 3 tövsiyə (tələb: ən azı 2) və bonus nəticə.

## Hazırlıq
- Slaydları PowerPoint-də və ya Google Slides-da qur. Sonda **File → Export → PDF** (Google Slides-da **File → Download → PDF**). PDF-də 10 səhifədən çox olmamalıdır.
- Ekran şəkilləri Power BI-dan (`POWERBI_QURMA.md`-ni izləyərkən saxladıqların) və `qrafikler/` qovluğundandır.
- **Canlı demo** tapşırığın tələbidir. Slayd 5, 7 və 8-də Power BI-a keç. Kompüter problemi olsa, ekran şəkli ehtiyat kimi slaydda qalsın.
- `.pbix`-i təqdimatdan 5 dəqiqə əvvəl aç (1,1 milyon sətir var, açılış vaxt ala bilər). **Refresh etmə** — data artıq faylın içindədir.
- "Deyiləcək mətn"i əzbərləmə. Öz sözlərinlə de, rəqəmləri isə dəqiq de.
- Bir slayd = bir fikir. Slaydda az mətn, böyük rəqəm.

## Vaxt bölgüsü

| # | Slayd | Tapşırığın hansı tələbi | Vaxt |
|---|---|---|---|
| 1 | Başlıq və ssenari | — | 0:30 |
| 2 | Data və 3 ən çətin problem | 3 çətin problem | 1:15 |
| 3 | Təmizləmənin nəticəsi | Sual 6 | 0:45 |
| 4 | Model və DAX | Model, ölçülər | 0:50 |
| 5 | Canlı: Ümumi baxış və mövsümilik | Sual 4 | 1:00 |
| 6 | 2024 datası natamamdır | Sual 4, əsas nəticə | 1:00 |
| 7 | Canlı: Mağazalar | Sual 1, 2; drill-through | 1:15 |
| 8 | Canlı: Məhsullar | Sual 3, 5; drill-down | 1:00 |
| 9 | Bonus: ilin ən güclü günləri | Bonus | 0:45 |
| 10 | Tövsiyələr və yekun | 2+ tövsiyə | 1:00 |
| | **Cəmi** | | **~9:20** |

Vaxt çatmırsa: Slayd 9-u 30 saniyəyə endir (yalnız qrafik və bir cümlə).

---

## Slayd 1 — Elektronika şəbəkəsi: 2024–2025 satış analizi
**Ekranda:** başlıq "Elektronika şəbəkəsi — satış analizi, 2024–2025", sənin adın, qrup, tarix. Altında 3 böyük rəqəm: **35 mağaza + onlayn** · **1,1 mln satış sətri** · **371,1 mln AZN** xalis satış.

**Deyiləcək mətn:**
> Şirkət Azərbaycanda 35 mağazası və onlayn kanalı olan elektronika şəbəkəsidir. Rəhbərlik satışı mağaza, şəhər, kateqoriya və brend üzrə görmək istəyir. Mən iki illik datanı Power Query-də təmizlədim, model qurdum və Power BI-da interaktiv hesabat hazırladım. İki ildə xalis satış 371 milyon manatdır.

**Vaxt:** 0:30

## Slayd 2 — Data: 5 Excel faylı və 3 ən çətin problem
**Ekranda:** solda 5 fayl ikonu: `2024 Satışlar.xlsx`, `2025 Satışlar.xlsx` (birlikdə ~100 MB), `Magaza_map.xlsx`, `Mehsullar.xlsx`, `Odeme tipi map.xlsx`. Sağda 3 problem, hər biri "əvvəl → sonra":
1. Mağaza kodu **7 cür**: `BE305`, `BE - 203`, `be-143`, `305` → `BE-305`, `BE-203`, `BE-143`, `BE-305`
2. Məhsul kodu gah rəqəm, gah mətn; önündə `'` və `Kod:` → `'DL-C17` → `DL-C17`; `0230120002`-nin `0`-ı qorunur
3. Kateqoriya yolu `Home Category / Tableware / Porcelain/Ceramics` → 3 səviyyə; brend **936** yazılış → **340** brend + `Brendsiz`

**Deyiləcək mətn:**
> Satış faylları nisbətən təmiz idi, problem kataloqlarda idi. Birincisi, eyni mağaza kodu 7 cür yazılmışdı, hətta sadəcə 305 rəqəmi kimi. Koddan yalnız rəqəmləri götürüb hamısını BE tire üç rəqəm formasına saldım. İkincisi, məhsul kodunun bir hissəsi rəqəm idi: rəqəmə çevirsəydim, öndəki sıfırlar itərdi, ona görə kodu mətn saxlayıb boşluğu, apostrofu və "Kod:" sözünü sildim. Üçüncüsü, kateqoriya adının içində də slash var idi, ona görə yalnız ilk iki slash-da böldüm.

**Vaxt:** 1:15

## Slayd 3 — Təmizləmə: 56%-dən 0-a
**Ekranda:** `qrafikler/09_baglanmayan_setir.png` (məhsul kodu addım-addım: 293 530 → 2 sətir). Yanında Power Query **Applied Steps** ekran şəkli (`Mehsullar` sorğusu, Azərbaycanca addım adları). Aşağıda böyük cədvəl:

| | Xam | Təmizlənmiş |
|---|---|---|
| Mağazaya bağlanmayan | 56% (631 512 sətir) | **0** |
| Məhsula bağlanmayan | 26% (293 530 sətir) | **2 sətir, 69 AZN** |

Kiçik: 39 → 35 mağaza, 17 240 → 16 303 məhsul (869 təkrar silindi).

**Deyiləcək mətn:**
> Hər Power Query addımına nə etdiyini deyən Azərbaycanca ad verdim, məsələn "Kodları standartlaşdır". Xam halda satışın 56 faizi heç bir mağazaya bağlanmırdı, indi 0. Məhsula bağlanmayan cəmi 2 sətir qaldı, 69 manat — bu altıncı sualın cavabıdır. Bu iki sətirdə məhsul kodu ümumiyyətlə boşdur, onları silmədim, hesabatda "Blank" kimi görünür.

**Vaxt:** 0:45

## Slayd 4 — Model: ulduz sxemi və 31 ölçü
**Ekranda:** Power BI **Model view** ekran şəkli: ortada `Satislar`, ətrafında `Magazalar`, `Mehsullar`, `Tarix` (3 xətt, 1:\*). Sağda ölçülərin siyahısı (qısa): Ümumi satış, Satılan miqdar, Əməliyyat sayı, Orta çek, Keçən ilin satışı, YoY %, MTD, YTD, Pay %, Top 10 brend payı %, Mağaza reytinqi, MoM %, Mağaza-gün başına satış ... Aşağıda: **Orta çek 574,49 AZN** (unikal çekə) vs **328,84 AZN** (sətrə).

**Deyiləcək mətn:**
> Model ulduz sxemidir: ortada satış cədvəli, ətrafında mağazalar, məhsullar və DAX ilə yaratdığım təqvim. Hər əlaqə bir-çox və tək istiqamətlidir. 31 ölçü yazdım, hamısı ayrıca "_Ölçülər" cədvəlindədir və hər birinin rəqəmini Python-da əvvəlcədən hesablayıb yoxladım. Orta çeki iki cür hesabladım: tapşırıqdakı kimi sətrə bölsək 329 manat, amma bir çekdə orta 1,6 məhsul var, ona görə real orta alış 574 manatdır.

**Vaxt:** 0:50

## Slayd 5 — Canlı: Ümumi baxış və mövsümilik
**Ekranda (ehtiyat şəkil):** Səhifə 1 (Ümumi baxış) ekran şəkli. KPI-lar: **371,14 mln AZN** · **1 079 516 ədəd** · **574,49 AZN** orta çek · İl = 2025: **YoY +19,8%**. Aylıq satış xətti (2024 boz, 2025 mavi).
Kiçik cədvəl (2025, gündə orta satış): Noyabr **761 442** · Dekabr **719 776** · Mart **609 804** ... Aprel **461 262 AZN**.

**Canlı demo:** İl slicer-ində 2025 seç → YoY kartı 19,8% göstərir. Sonra 2024 Aprel nöqtəsini göstər.

**Deyiləcək mətn:**
> Bu, ümumi baxış səhifəsidir. 2025-i seçəndə satış 2024-ə nisbətən 19,8 faiz artmış görünür. Mövsümilik var: 2025-də ən güclü aylar Noyabr, Dekabr və Mart, ən zəifi Aprel; fərq 1,65 dəfədir. Amma 2024-ün aprel və iyulunda qəribə çuxur var — növbəti slaydda onun nə olduğunu göstərəcəm.

**Vaxt:** 1:00

## Slayd 6 — Əsas tapıntı: 2024 datası natamamdır
**Ekranda:** `qrafikler/06_gunluk_aktiv_magaza.png` (və ya Səhifə 4-ün "gündə satış yazan mağaza sayı" xətti). Üç böyük rəqəm:
- 29.03–26.04.2024: hər gün **2–4 mağaza** (normal 22)
- 2024-də **1 713 / 8 490** mağaza-gün boş (2025-də 168 / 9 332)
- Hər iki ildə tam olan 4 ayda (Fev, May, Sen, Okt): **−0,8%**, bütün ildə **+19,8%**

**Deyiləcək mətn:**
> Aprel çuxurunu yoxlayanda gördüm ki, 28 martda 22 mağaza satış yazıb, ertəsi gündən bir ay boyunca isə hər gün cəmi 2–4 mağaza. Müxtəlif şəhərlərdəki mağazalar eyni gün dayanıb, eyni gün başlayıb — bu, satış düşüşü yox, datanın çatışmamasına oxşayır. Datası hər iki ildə tam olan dörd ayda satış demək olar dəyişməyib, mənfi 0,8 faiz. Ona görə 19,8 faizlik artıma hələ etibar etmək olmaz. Səbəbi datadan bilinmir, bunu şirkətin IT şöbəsi yoxlamalıdır.

**Vaxt:** 1:00

## Slayd 7 — Canlı: Mağazalar (Sual 1 və 2)
**Ekranda (ehtiyat şəkil):** Səhifə 2 ekran şəkli və ya `qrafikler/01_magaza_reytinqi.png` + `03_format_magaza_gun.png`. Böyük rəqəmlər:
- Top 5 mağaza: **62,8%** (Nərimanov 20,2%, Azadlıq 17,8%, İnşaatçılar 11,3%, Onlayn 8,1%, Əhmədli 5,4%)
- Bakı **68,4%**, regionlar 22,0%, onlayn 8,1%
- Ekspress: bir iş günündə **926 AZN**, Bakı standart **40 205 AZN** (43 dəfə)

**Canlı demo:** Mağaza cədvəlində `Nərimanov Mağazası`-na sağ klik → **Drill through → Mağaza detalı** (75 037 967,12 AZN, şirkətin 20,2%-i). Geri qayıt. Sonra reytinq bar-ının üstünə siçanı gətir → tooltip.

**Deyiləcək mətn:**
> Ən çox satan 5 mağaza satışın 63 faizini verir, tək Nərimanov beşdə birini. Satışın üçdə ikisi Bakıdadır. Ekspress mağazaları ədalətli müqayisə etmək üçün bir iş gününə düşən satışı hesabladım: ekspress gündə 926 manat satır, Bakıdakı standart mağaza 40 min — 43 dəfə çox. Ekspresslər 2024 iyulunda açılıb və 2025 iyununda satış dayanıb. Nərimanova sağ klikləyəndə onun detal səhifəsi açılır.

**Vaxt:** 1:15

## Slayd 8 — Canlı: Məhsullar (Sual 3 və 5)
**Ekranda (ehtiyat şəkil):** Səhifə 3 ekran şəkli və ya `qrafikler/04_kateqoriya_satis_miqdar.png` + `08_top10_brend.png`. Böyük rəqəmlər:
- **PHONES AND GADGETS** — gəlirdə də (35,6%), miqdarda da (22,0%) birinci
- 2-ci yer: gəlirdə HOME APPLIANCES (29,3%), miqdarda SMALL HOME APPLIANCES (19,5%)
- Top 10 brend: **80,1%**; SAMSUNG tək **33,0%**

**Canlı demo:** Kateqoriya bar-ında drill-down rejimini aç → `PHONES AND GADGETS`-ə bas → alt kateqoriyalar → brendlər. Yuxarı ox ilə geri qayıt.

**Deyiləcək mətn:**
> Üçüncü sualın cavabı: bəli, eyni kateqoriyadır — telefonlar həm gəlirdə, həm miqdarda birincidir. Amma ikinci yerlər fərqlidir: böyük məişət texnikası pul gətirir, kiçik məişət texnikası isə çox ədəd satılır. Top 10 brend satışın 80 faizidir, tək SAMSUNG üçdə biri. Ən çox satan 10 məhsulun 9-u SAMSUNG-dur — bu, həm güc, həm risk deməkdir.

**Vaxt:** 1:00

## Slayd 9 — Bonus: ilin ən güclü günləri
**Ekranda:** `qrafikler/13_en_guclu_gunler.png`. Böyük rəqəmlər:
- **26–28 Noyabr:** adi gündən 2,1–2,2 dəfə; ən güclü gün **27.11.2024 — 2,02 mln AZN**
- **7–8 Mart:** gündə **1,31 mln AZN**, Martın adi günündən **2,3 dəfə** (hər iki ildə)
- Kiçik: C.a. və Cümə həftəsonundan **+36,8%** güclüdür (`12_heftenin_gunu.png`)

**Deyiləcək mətn:**
> Tapşırıqda soruşulmayan bir şey tapdım: iki ilin ən güclü 10 günündən 7-si iki dövrə düşür — Noyabrın sonu və 8 Mart. Bu günlərdə satış adi gündən iki dəfədən çoxdur və hər iki ildə təkrarlanır. Ehtimal ki, Black Friday və Qadınlar günü hədiyyələridir, amma datada kampaniya sütunu olmadığı üçün bunu sübut edə bilmirəm.

**Vaxt:** 0:45

## Slayd 10 — Tövsiyələr və yekun
**Ekranda:** 3 tövsiyə, hər biri bir sətir + rəqəm:
1. **2024 datasını yenidən eksport et.** 1 713 mağaza-gün boşdur; o vaxta qədər illik müqayisəni yalnız tam aylarla apar (−0,8%, +19,8% yox). Dashboard-da "gündə neçə mağaza satış yazıb" xətti qalsın.
2. **Ekspress yox, standart mağaza aç.** Ekspress gündə 926 AZN, Bakı standart 40 205 AZN; yeni 4 standart mağaza ilk ayda orta səviyyənin ~84%-nə çatıb.
3. **Kampaniya günlərinə hazırlıq.** 26–28 Noyabr və 7–8 Mart: stok (SAMSUNG telefonları), kassir, kredit tərəfdaşı — satışın 59%-i kreditlədir.

Aşağıda kiçik şriftlə: "Səbəblər fərziyyədir: datada kampaniya, bayram və mağazanın açıq/bağlı olması məlumatı yoxdur."

**Deyiləcək mətn:**
> Üç tövsiyəm var. Birincisi, 2024 datasını tamamlamaq: o vaxta qədər "satış 20 faiz artıb" demək təhlükəlidir. İkincisi, ekspress formatını bərpa etməmək, yeni mağazaları standart formatda açmaq — yeni açılan standart mağazalar ilk ayda artıq orta səviyyəyə yaxındır. Üçüncüsü, Noyabr sonu və 8 Mart üçün əvvəlcədən stok, kassir və kredit hazırlığı, çünki satışın 59 faizi kreditlədir. Təşəkkür edirəm, suallarınızı gözləyirəm.

**Vaxt:** 1:00

---

## Suallara hazırlıq
Ən ehtimal olunan suallar və qısa cavablar: [`IZAH.md`](IZAH.md), "Müəllim soruşa bilər" bölməsi.

## Power BI-da sən nə etməlisən
☐ `POWERBI_QURMA.md`-ni izləyərkən bu ekran şəkillərini saxla (**Win+Shift+S**): Applied Steps (`Mehsullar`), Model view, Səhifə 1 (İl = 2025), Səhifə 2, Səhifə 3 (drill-down açıq), Səhifə 4, Mağaza detalı (Nərimanov).
☐ Canlı demonu təqdimatdan əvvəl bir dəfə məşq et: İl = 2025 seçimi, Nərimanova sağ klik → drill-through, kateqoriya drill-down. Hər demodan sonra slicer seçimini təmizlə.
☐ Slaydları PDF et, səhifə sayını yoxla (≤ 10).

## Yoxlanmayanlar
- Slayd vaxtları təxminidir, ucadan oxunaraq ölçülməyib. Məşq edəndə saat tut.
- Power BI ekran şəkilləri hələ yoxdur (dashboard Windows-da qurulmalıdır).
- `.pbix`-in təqdimat kompüterində nə qədər tez açılacağı yoxlanmayıb (1,1 milyon sətir).
