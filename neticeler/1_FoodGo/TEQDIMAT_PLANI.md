# Təqdimat planı — 1_FoodGo

## Qısaca (3 cümlə)
Bu fayl təqdimatın slayd-slayd planıdır: hər slaydda nə görünəcək və sən nə deyəcəksən. Tapşırıq (`OXU_MENI.txt`) slayd sayı və ya vaxt limiti **vermir**, ona görə standart format seçdik: **10 slayd, təxminən 9 dəqiqə** (7–10 dəq aralığı). Tapşırığın tələbi "ən azı 5 maraqlı nəticə"dir, planda 8 nəticə + 1 gözlənilməyən nəticə var.

## Hazırlıq
- Slaydları PowerPoint-də və ya Google Slides-da qur. Ekran şəkilləri Power BI-dan (`POWERBI_QURMA.md`-ni izləyərkən saxladıqların) və `qrafikler/` qovluğundandır.
- Mümkünsə, slayd 5 və 9-da **Power BI-ı canlı** göstər (slicer seç, drill-through et). İnternet və ya kompüter problemi olsa, ekran şəkli ehtiyat kimi slaydda qalsın.
- "Deyiləcək mətn"i əzbərləmə. Öz sözlərinlə de, rəqəmləri isə dəqiq de.
- Bir slayd = bir fikir. Slaydda az mətn, böyük rəqəm.

## Vaxt bölgüsü

| # | Slayd | Vaxt |
|---|---|---|
| 1 | Başlıq və ssenari | 0:30 |
| 2 | Data və onun problemləri | 1:00 |
| 3 | Təmizləmə (Power Query) | 1:00 |
| 4 | Model və DAX ölçüləri | 1:00 |
| 5 | Dashboard: ümumi baxış | 1:00 |
| 6 | Nəticə 1: yağış | 1:00 |
| 7 | Nəticə 2–4: harada və kim gecikir | 1:00 |
| 8 | Nəticə 5–8: reytinq, restoranlar, vaxt | 1:00 |
| 9 | Gözlənilməyən nəticə: K-017 | 0:45 |
| 10 | Tövsiyələr və yekun | 0:45 |
| | **Cəmi** | **~9:00** |

---

## Slayd 1 — FoodGo: 2025-ci ilin hesabatı
**Ekranda:** başlıq "FoodGo — 2025 yemək çatdırılması analizi", sənin adın, qrup, tarix. Altında rəhbərliyin 5 sualı kiçik şriftlə: Harada? Nə vaxt? Niyə gecikir? Hansı restoran? Hansı kuryer?

**Deyiləcək mətn:**
> FoodGo Bakıda yemək çatdıran şirkətdir. Rəhbərlik 2025-ci ilin nəticələrini görmək istəyir və 5 sual verib: sifariş harada və nə vaxt çoxdur, çatdırılma niyə gecikir, hansı restoran və kuryer yaxşı və ya pis işləyir. Mən bu suallara Power BI-da dashboard qurub cavab verdim.

**Vaxt:** 0:30

## Slayd 2 — Data: 15 fayl, çox "çirk"
**Ekranda:** solda 4 ikon: 12 aylıq Excel, Restoranlar.xlsx, Kuryerler.csv, Hava_2025.xlsx. Sağda 4 böyük rəqəm:
- **124 976** sətir, onlardan **1 476** təkrar
- Restoran kodu **9** cür yazılıb → **25 109** sifariş restoransız
- **88** sifarişdə məbləğ **9999 AZN**
- **3** tarix formatı (`9 Dek 2025`)

**Deyiləcək mətn:**
> Data 15 fayldan ibarət idi və "olduğu kimi" verilmişdi. Əvvəlcə heç nəyi dəyişmədən hər sütunu yoxladım. Gördüm ki, eyni restoran kodu 9 cür yazılıb, ona görə 25 mindən çox sifariş heç bir restorana bağlanmır. Üstəlik 1 476 təkrar sətir və 88 dənə 9999 manatlıq səhv məbləğ var idi.

**Vaxt:** 1:00

## Slayd 3 — Təmizləmə: Power Query
**Ekranda:** Power Query-nin **Applied Steps** panelinin ekran şəkli (Azərbaycanca addım adları görünsün). Yanında 3 "əvvəl → sonra" nümunəsi:
- ` r-48 `, `R48`, `48` → `R-048`
- `6,93 AZN`, `₼6.93` → `6.93`
- `Bakı - Nəsimi r.`, `NƏSİMİ` → `Nəsimi`

Aşağıda: **124 976 → 123 500** sifariş, bağlanmayan kod **0**.

**Deyiləcək mətn:**
> Təmizləməni Power Query-də etdim və hər addıma nə etdiyini deyən Azərbaycanca ad verdim. Kodları bir formaya saldım, məbləğdən valyuta işarəsini sildim, 55 cür yazılmış rayonu 11 rayona endirdim. 9999 kimi səhv məbləğləri silmədim, "şübhəli" kimi işarələdim: sifariş sayda qalır, amma gəliri pozmur.

**Vaxt:** 1:00

## Slayd 4 — Model: ulduz sxemi və 13 ölçü
**Ekranda:** Power BI **Model view** ekran şəkli (ortada `Sifarisler`, ətrafında `Restoranlar`, `Kuryerler`, `Tarix`, `Hava`). Sağda ölçülərin siyahısı: Gəlir, Sifariş sayı, Orta çek, Ləğv faizi, Orta müddət, Orta reytinq, MoM artım %, Gecikmə faizi, Gündə orta sifariş və s.

**Deyiləcək mətn:**
> Modeli ulduz sxemi kimi qurdum: ortada sifarişlər, ətrafında restoranlar, kuryerlər, təqvim və hava. Havanı ayrıca kataloq etdim ki, "yağışlı günlərdə nə olur" sualına bir kliklə cavab verim. 13 DAX ölçüsü yazdım. Gəliri yalnız ləğv edilməyən sifarişlər üzrə hesabladım. Gecikmə üçün qayda qoydum: 45 dəqiqədən uzun.

**Vaxt:** 1:00

## Slayd 5 — Dashboard: 2025 bir baxışda
**Ekranda:** Səhifə 1 (Ümumi baxış) ekran şəkli. 6 KPI: **2,19 mln AZN** gəlir · **123 500** sifariş · **18,58 AZN** orta çek · **4,3%** ləğv · **37,1 dəq** · **4,58** reytinq. Aylıq gəlir qrafiki.
Canlı demo varsa: Hava slicer-ində `Yağışlı` seç.

**Deyiləcək mətn:**
> Dashboard 4 səhifədir, hər səhifə rəhbərliyin bir sualına cavab verir. İl ərzində 123 500 sifariş və 2,19 milyon manat gəlir olub. Sifariş il boyu artıb: Yanvarda gündə 299, Dekabrda 392. Ən böyük aylıq artım Martdadır, +29,6%.

**Vaxt:** 1:00

## Slayd 6 — Nəticə 1: Yağış ikiqat zərbədir
**Ekranda:** `qrafikler/06_hava_gecikme.png` (və ya Səhifə 3-dəki "Hava üzrə gecikmə" bar-ı). Böyük rəqəm: **71,1%**. Altında: yağışlı gün gecikmə **62,3%**, günəşli **6,7%**; yağışlı gündə sifariş **+42%**.

**Deyiləcək mətn:**
> Ən güclü nəticə havadır. Yağışlı və qarlı günlər ilin cəmi 68 günüdür, amma gecikmələrin 71 faizi bu günlərə düşür. Yağışlı gündə sifarişlərin 62 faizi gecikir, günəşli gündə cəmi 7 faizi. Üstəlik yağışda sifariş 42% çox gəlir: şirkət ən çətin gündə ən çox iş alır.

**Vaxt:** 1:00

## Slayd 7 — Nəticə 2–4: Harada və kim gecikir
**Ekranda:** 3 kiçik blok:
- `07_rayon_muddet.png`: **Xəzər 54,2 dəq** vs **Nəsimi 30,5 dəq**
- `04_saat_sifaris.png` və ya Səhifə 3 saat xətti: **19:00–21:00 +6 dəq**
- `08_neqliyyat_muddet.png`: **Piyada 44,2** vs **Avtomobil 35,8 dəq**

**Deyiləcək mətn:**
> İkinci amil ünvandır: Xəzərə sifariş Nəsimiyə nisbətən 24 dəqiqə gec çatır. Maraqlıdır ki, restoranın öz yeri təsir etmir, yalnız müştərinin rayonu təsir edir. Üçüncüsü axşam pikidir: 19:00–21:00 arası hər havada 6 dəqiqə əlavə gəlir. Dördüncüsü nəqliyyatdır: piyada kuryerlər hər rayonda təxminən 8 dəqiqə gec çatdırır.

**Vaxt:** 1:00

## Slayd 8 — Nəticə 5–8: Reytinq, restoranlar, vaxt
**Ekranda:** 4 qısa sətir və bir şəkil (`09_muddet_reytinq.png` — bu qrafik Power BI-da yoxdur, yalnız şəkil kimi):
- ≤30 dəq reytinq **4,78**, >60 dəq **3,02**
- Suşi: sifarişin **13,6%-i**, gəlirin **22,5%-i**; ən zəif 5 restoran — kofe evləri
- Həftəsonu gündə **376**, iş günü **311** (+20,9%)
- Lavaş & Co: İyun **63** → Dekabr **639** sifariş

**Deyiləcək mətn:**
> Müştəri reytinqi restorana yox, sürətə görə verir: 30 dəqiqəyə çatan sifariş 4,78 alır, bir saatdan uzun çəkən 3,02. Gəlirin lokomotivi suşidir: sifarişlərin 13,6 faizi, amma gəlirin 22,5 faizi. Həftəsonu iş günlərindən 21% çox sifariş gəlir. Yeni açılan Lavaş & Co isə 6 ayda sifarişlərini 10 dəfə artırıb.

**Vaxt:** 1:00

## Slayd 9 — Gözlənilməyən nəticə: K-017
**Ekranda:** `12_K017_reytinq_aylar.png` və ya Power BI-da **Kuryer detalı** səhifəsi (Səhifə 4-də K-017-yə sağ klik → Drill through). Böyük rəqəm: **4,59 → 3,16**.
Canlı demo varsa: drill-through-u göstər.

**Deyiləcək mətn:**
> Ən gözlənilməyən tapıntı bir kuryerdir: K-017. Onun reytinqi Yanvar–İyulda 4,59 idi, Avqustdan sonra 3,16-ya düşüb. Qalan 79 kuryer 4,39–4,66 arasındadır. Amma sürəti dəyişməyib, yəni səbəb gecikmə deyil. Bunu rəhbərlik müştəri şikayətlərindən yoxlamalıdır.

**Vaxt:** 0:45

## Slayd 10 — Tövsiyələr və yekun
**Ekranda:** 3 tövsiyə, hər biri bir sətir:
1. Yağışlı günlərdə və 19:00–21:00 arası **əlavə avtomobilli kuryer**
2. Piyada kuryerlər — **yaxın ünvanlar və ya velosiped**
3. **K-017** ilə söhbət və müştəri rəylərinin yoxlanması

Aşağıda kiçik şriftlə: "Səbəblər fərziyyədir: datada tıxac, məsafə, şikayət sütunu yoxdur."

**Deyiləcək mətn:**
> Üç tövsiyəm var. Birincisi, yağış proqnozu olan günlərdə və axşam pikində əlavə avtomobilli kuryer çıxarmaq, çünki avtomobil küləkdən də təsirlənmir. İkincisi, piyada kuryerləri yaxın ünvanlara göndərmək və ya velosipedə keçirmək. Üçüncüsü, K-017-nin vəziyyətini yoxlamaq. Qeyd edim ki, bunlar müşahidədir, səbəbləri təsdiqləmək üçün əlavə data lazımdır. Təşəkkür edirəm, suallarınızı gözləyirəm.

**Vaxt:** 0:45

---

## Suallara hazırlıq
Ən ehtimal olunan suallar və qısa cavablar: [`IZAH.md`](IZAH.md), "Müəllim soruşa bilər" bölməsi.

## Power BI-da sən nə etməlisən
☐ `POWERBI_QURMA.md`-ni izləyərkən bu ekran şəkillərini saxla: Applied Steps (`Sifarisler`), Model view, Səhifə 1, Səhifə 3, Kuryer detalı (K-017).
☐ Təqdimatdan əvvəl canlı demonu bir dəfə məşq et: `Yağışlı` slicer-i və K-017 drill-through.

## Yoxlanmayanlar
- Slayd vaxtları təxminidir, ucadan oxunaraq ölçülməyib. Məşq edəndə saat tut.
- Tapşırıqda slayd/vaxt limiti yoxdur. Müəllim limit deyibsə, slayd 7 və 8-i birləşdirmək olar.
- Power BI ekran şəkilləri hələ yoxdur (dashboard Windows-da qurulmalıdır).
