# Layihənin ümumi izahı — 1_FoodGo

> Bu fayl təqdimatdan əvvəl oxunmalıdır. Burada bütün layihə bir yerdə, sadə dillə izah olunur. Hər mərhələnin təfərrüatı öz faylındadır (keçidlər aşağıda).

## Qısaca (3 cümlə)
**FoodGo MMC** Bakıda yemək çatdıran şirkətdir və rəhbərlik 2025-ci ilin nəticələrini görmək istəyir: harada və nə vaxt sifariş çoxdur, çatdırılma niyə gecikir, hansı restoran və kuryer yaxşı/pis işləyir. Problem: data 15 fayla səpələnib və çox "çirklidir": eyni restoran kodu 9 cür yazılıb, 1 476 təkrar sətir, 88 dənə "9999 AZN"-lik səhv məbləğ, 3 fərqli tarix formatı var. Biz datanı təmizlədik, ulduz sxemi ilə model qurduq, 13 DAX ölçüsü yazdıq, 4 səhifəlik dashboard planladıq və ən vacib nəticəni tapdıq: gecikmələrin **71,1%-i** ilin cəmi **68 yağışlı/qarlı gününə** düşür.

## Nə üçün lazımdır?
Fikirləş ki, sənə 12 nəfərin öz bildiyi kimi doldurduğu kassa dəftərlərini veriblər. Biri `R-048` yazıb, biri `48`. Biri `6,93 AZN`, biri `₼6.93`. Bunları birbaşa toplasan, yanlış rəqəm alarsan. Bu layihə həmin dəftərləri **bir formaya salır**, sonra onlardan rəhbərin 10 saniyədə başa düşəcəyi **cihaz paneli** (dashboard) qurur.

---

## Böyük şəkil

```
 Xam data (15 fayl)
   │   12 aylıq sifariş Excel-i, Restoranlar.xlsx, Kuryerler.csv, Hava_2025.xlsx
   ▼
 1. Kəşfiyyat ─────── nə var, harada çirk var? (heç nə dəyişmir)
   ▼
 2. Təmizləmə ─────── Power Query (M kodu) + eyni addımlar Python-da
   │                  124 976 sətir → 123 500 təmiz sifariş
   ▼
 3. Model ─────────── ulduz sxemi: Sifarisler ortada, 4 kataloq ətrafında
   ▼
 4. Ölçülər (DAX) ─── 13 düstur: Gəlir, Sifariş sayı, Orta çek, MoM artım ...
   ▼
 5. Dashboard ─────── 4 əsas səhifə + drill-through + tooltip
   ▼
 6. Nəticələr ─────── 8 nəticə + 2 gözlənilməyən nəticə + 3 tövsiyə
```

**Niyə Python da var?** Bu layihə Linux kompüterində hazırlanıb, Power BI isə yalnız Windows-da işləyir. Ona görə hər addımı **iki dəfə** yazdıq: Power Query (M) kodu Power BI üçün, Python isə **cavab açarı** üçün. Cavab açarı = Python-da hesablanmış düzgün rəqəmlər. Power BI-da eyni rəqəmlər alınmalıdır. Fərq çıxsa, deməli harasa səhv var.

---

## Mərhələ 1 — Kəşfiyyat (datanı tanımaq)
Fayl: [`01_kesfiyyat.md`](01_kesfiyyat.md), skript: `scripts/01_kesfiyyat.py`

**Nə etdik:** 15 faylın hamısını oxuduq, heç birini dəyişmədik. Hər sütunda neçə cür yazılış olduğunu saydıq.

**Niyə:** Təmizləməyə başlamazdan əvvəl "nə ilə qarşılaşacağıq" siyahısı lazımdır. Yoxsa bir səhv gözdən qaçar.

**Necə işləyir (nümunə):** hər dəyəri "şablona" çevirdik: rəqəm → `9`, böyük hərf → `A`, kiçik hərf → `a`. Belə olanda `R-054` → `A-999`, `r-054` → `a-999`, `48` → `99`. Bir sütunda neçə şablon varsa, o qədər yazılış növü var.

**Nə tapdıq:**
- 124 976 sifariş sətri, onlardan 1 476-sı təkrardır. Unikal sifariş: **123 500**.
- `Restoran ID` 9 cür yazılıb. Xam halda **25 109** sifariş heç bir restorana bağlanmırdı.
- İyul faylında sütun adları fərqlidir: `Məbləğ` əvəzinə `Mebleg`.
- Tarix 3 formatdadır, biri Azərbaycanca ay adı ilə: `9 Dek 2025 18:58`.
- Hava cədvəli "geniş"dir: sətirlər = gün (1–31), sütunlar = ay.

## Mərhələ 2 — Təmizləmə (Power Query)
Fayl: [`02_temizleme.md`](02_temizleme.md), kod: `power_query/*.m`, skript: `scripts/02_temizleme.py`

**Nə etdik:** hər sütunu bir yazılışa və bir tipə saldıq, təkrarları sildik. 10 sorğu yazdıq: 1 parametr (qovluq yolu), 5 köməkçi xəritə, 4 əsas cədvəl.

**Niyə:** təmizləməsək, 25 min sifariş restoransız qalardı, İyulun məbləğləri boş olardı, 9999-lar gəliri şişirdərdi.

**Necə işləyir (nümunələr):**
- Kod: ` r-48 `, `R48`, `48` → yalnız rəqəmləri götür (`48`) → 3 rəqəmə tamamla (`048`) → `R-` əlavə et → **`R-048`**. Nəticə: 366 "kod" → 61 restoran, bağlanmayan 0.
- Məbləğ: `6,93 AZN` → `AZN`-i sil, vergülü nöqtə et → `6.93` → rəqəm.
- Müddət: `0:41` (saat:dəqiqə) → 0×60 + 41 = **41** dəq.
- Rayon: `Bakı - Nəsimi r.` → `Nəsimi`; `NƏSİMİ`, `Nesimi` → xəritə ilə → `Nəsimi`. 55 yazılış → 11 rayon.
- Səhv məbləğ (9999, mənfi, sıfır): sifarişi **silmədik**, məbləği boş (null) etdik və `Məbləğ şübhəli = Bəli` bayrağı qoyduq. Sifariş sayda qalır, gəlirə düşmür.

**Nəticə:** Sifarisler 123 500, Restoranlar 61, Kuryerler 80, Hava 365 sətir.

## Mərhələ 3 — Model və DAX
Fayl: [`03_model_ve_dax.md`](03_model_ve_dax.md), skript: `scripts/03_model.py`

**Nə etdik:** 4 cədvəli **ulduz sxemi** ilə bağladıq, DAX ilə **Tarix** cədvəli yaratdıq, 12 ölçü yazdıq (13-cü ölçü 4-cü mərhələdə əlavə olundu).

**Niyə:** model olmasa, "Suşi restoranlarının gəliri" kimi sual qurmaq olmaz: mətbəx bir cədvəldə, məbləğ başqa cədvəldədir.

**Necə işləyir:**
```
              Tarix (365 gün)
                   │
 Restoranlar ── Sifarisler ── Kuryerler
   (61)        (123 500)        (80)
                   │
               Hava (365 gün)
```
Hər xətt **1:\*** (bir-çox) əlaqədir: kataloqda `R-054` bir dəfədir, sifarişlərdə minlərlə dəfə. Filtr **Single** istiqamətlidir: restoran seçəndə sifarişlər süzülür.

**Gəlir nədir?** Ləğv edilməyən sifarişlərin `Məbləğ` cəmi:
```dax
Gəlir = CALCULATE ( SUM ( Sifarisler[Məbləğ] ), Sifarisler[Ləğv edilib?] = "Xeyr" )
```
Bu sətir nə edir: `SUM` məbləğləri toplayır, `CALCULATE` isə ona "yalnız ləğv edilməyənlər" filtrini əlavə edir. Nəticə: **2 191 048,73 AZN**.

**Gecikmə nədir?** Datada "vəd edilən vaxt" yoxdur. Ona görə qayda qoyduq: **45 dəqiqədən uzun = gecikib**. Niyə 45: sifarişlərin 75%-i 44 dəq-ə qədər çatır. Bu bizim fərziyyəmizdir.

## Mərhələ 4 — Dashboard planı
Fayl: [`04_dashboard_plani.md`](04_dashboard_plani.md)

**Nə etdik:** rəhbərliyin hər sualı üçün bir səhifə planladıq:

| Səhifə | Sual | Əsas vizual |
|---|---|---|
| 1. Ümumi baxış | 2025 necə keçdi, nə vaxt sifariş çoxdur? | 6 KPI kartı, aylıq gəlir + MoM, saat, həftənin günü |
| 2. Harada | Hansı rayon və restoran? | Rayon bar-ı, Mətbəx → Restoran drill-down, Top 10 |
| 3. Gecikmə | Niyə gecikir? | Hava üzrə gecikmə, rayon üzrə müddət, hava × nəqliyyat matrisi |
| 4. Kuryerlər | Hansı kuryer yaxşı/pis? | Scatter (müddət × reytinq), kuryer cədvəli |
| 5. Kuryer detalı | Bu kuryerin problemi nədir? | Drill-through səhifəsi |
| 6. Rayon tooltip | Bu rayonda hava necə təsir edir? | Gizli pop-up səhifə |

**Niyə:** dashboard = avtomobilin cihaz paneli. Rəhbər hər şeyi yox, əsas rəqəmi görməli, istəsə kliklə dərinə enməlidir.

**Necə işləyir (nümunə):** Hava slicer-ində `Yağışlı` seçirsən → bütün səhifələr yalnız yağışlı günləri göstərir: orta müddət 37,1 dəq-dən **50,2 dəq**-ə qalxır.

**Vacib:** Power BI bu kompüterdə yoxdur. Dashboard-u Windows-da [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatı ilə qurmaq lazımdır.

## Mərhələ 5 — Nəticələr
Fayl: [`05_neticeler.md`](05_neticeler.md), skript: `scripts/04_analiz.py`, qrafiklər: `qrafikler/` (13 şəkil)

| # | Nəticə | Rəqəm |
|---|---|---|
| 1 | Yağış ikiqat zərbədir | Gecikmələrin 71,1%-i 68 yağışlı/qarlı gündə; yağışlı gündə gecikmə 62,3%, günəşlidə 6,7%; sifariş 42% çox |
| 2 | Uzaq rayonlar ən pis xidməti alır | Xəzər 54,2 dəq, Nəsimi 30,5 dəq |
| 3 | Axşam pik +6 dəqiqə | 19:00–20:59: 41,8 dəq, qalan saatlar 35,8 |
| 4 | Piyadalar 8 dəq gec | Piyada 44,2, avtomobil 35,8 dəq |
| 5 | Müştəri sürətə qiymət verir | ≤30 dəq reytinq 4,78; >60 dəq 3,02 |
| 6 | Suşi gəlirin lokomotividir | Sifarişin 13,6%-i, gəlirin 22,5%-i |
| 7 | Həftəsonu və ilin sonu yüklüdür | Həftəsonu gündə 376, iş günü 311 (+20,9%) |
| 8 | Yeni restoran sürətlə böyüyür | Lavaş & Co: İyun 63 → Dekabr 639 sifariş |
| Bonus 1 | K-017-nin reytinqi Avqustda çöküb | 4,59 → 3,16, sürəti dəyişməyib |
| Bonus 2 | Külək yalnız iki təkərliləri yavaşladır | Motosiklet/moped/velosiped +5,9–6,2 dəq, avtomobil +0,1 |

**Diqqət:** "birlikdə dəyişir" (korrelyasiya) hələ "səbəbdir" demək deyil. Ona görə nəticələrdə "ehtimal ki" deyirik.

---

## Rəqəmlərlə nəticə (cavab açarı)

| Göstərici | Dəyər |
|---|---|
| Sifariş sayı | 123 500 |
| Gəlir | 2 191 048,73 AZN |
| Orta çek | 18,58 AZN |
| Ləğv faizi | 4,34% (5 366 sifariş) |
| Orta çatdırılma müddəti | 37,07 dəq |
| Orta reytinq | 4,578 |
| Gecikmə faizi (> 45 dəq) | 21,65% |
| Gündə orta sifariş | 338,4 |
| Ən böyük MoM artım / düşüş | Mart +29,6% / Aprel −14,0% |

---

## Lüğət

**Data və təmizləmə**
- **Xam data** — şirkətin verdiyi, heç dəyişdirilməmiş fayllar.
- **Kəşfiyyat (EDA)** — datanı dəyişmədən tanımaq: nə var, harada səhv var.
- **Power Query** — Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə arxada bir M kodu sətri yazır.
- **M dili** — Power Query-nin dili. `let ... in` bloku addımlar zənciridir.
- **Applied Steps** — Power Query-də sağdakı addımlar siyahısı. Bizim addım adları Azərbaycancadır.
- **Sorğu (query)** — bir cədvəli yükləyən və təmizləyən addımlar zənciri.
- **Parametr** — bir dəfə yazılıb hər yerdə işlənən dəyər. Burada: `DataQovluq` (qovluq yolu).
- **Xəritə cədvəli (mapping)** — "səhv yazılış → düzgün yazılış" siyahısı.
- **Enable load** — sorğunun modelə yüklənib-yüklənməməsi. Xəritələr yüklənmir.
- **Null** — "dəyər yoxdur". 0 ilə eyni deyil: 0 ortalamaya qatılır, null qatılmır.
- **Bayraq sütunu (flag)** — sətri işarələyən `Bəli`/`Xeyr` sütunu (`Məbləğ şübhəli`).
- **Unpivot** — geniş cədvəli (gün × ay) uzun cədvələ çevirmək: hər xana bir sətir olur.
- **Kodlaşma (encoding), UTF-8** — hərflərin faylda necə saxlandığı. UTF-8 `ə`, `ş`, `ğ`-ni düz saxlayır.
- **Cavab açarı** — Python-da hesablanmış düzgün rəqəmlər. Power BI rəqəmləri bunlarla yoxlanır.

**Model**
- **Model** — cədvəllər və onların arasındakı əlaqələr.
- **Fakt cədvəli** — hər hadisənin (sifarişin) bir sətir olduğu əsas cədvəl: `Sifarisler`.
- **Ölçü cədvəli (dimension)** — hər obyektin bir dəfə yazıldığı kataloq: `Restoranlar`, `Kuryerler`, `Hava`, `Tarix`.
- **Ulduz sxemi (star schema)** — fakt cədvəli ortada, kataloqlar ətrafında. Çek kitabçası ortada, mağaza, məhsul, təqvim kataloqları ətrafında.
- **Açar (key)** — iki cədvəli birləşdirən ortaq sütun (`Restoran ID`).
- **Əlaqə (relationship)** — iki cədvəli açar ilə bağlayan xətt.
- **1:\* (bir-çox)** — kataloqda kod bir dəfə, faktda çox dəfə.
- **Single (filtr istiqaməti)** — filtr yalnız kataloqdan fakta axır.
- **Tarix cədvəli** — ilin hər günü bir sətir olan təqvim.
- **Mark as date table** — Power BI-a "rəsmi təqvim budur" demək. `DATEADD` kimi funksiyalar bundan sonra düz işləyir.
- **Sort by Column** — bir sütunu başqa sütuna görə sıralamaq (`Ay` → `Ay nömrəsi`), yoxsa aylar əlifba ilə düzülür.
- **İyerarxiya** — İl → Rüb → Ay → Gün kimi pilləli sütunlar.

**DAX və ölçülər**
- **DAX** — Power BI-ın düstur dili.
- **Ölçü (measure)** — seçilən filtrə görə hər dəfə yenidən hesablanan düstur ("kalkulyator").
- **Hesablanmış sütun (calculated column)** — hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Biz istifadə etmədik.
- **CALCULATE** — ölçünü əlavə filtrlə hesablayır. DAX-ın ən vacib funksiyası.
- **DIVIDE** — bölmə. Sıfıra bölmədə xəta yox, boş qaytarır.
- **VAR / RETURN** — aralıq nəticəyə ad vermək və sonda nəticəni qaytarmaq.
- **MoM (month over month)** — bu ayın keçən aya nisbətən dəyişməsi, %.
- **YoY (year over year)** — bu ilin keçən ilə nisbətən dəyişməsi. **Bizdə yoxdur**, çünki data yalnız 2025-dir.
- **KPI** — əsas göstərici (gəlir, sifariş sayı). Kartda böyük şriftlə göstərilir.
- **Gecikmə faizi** — çatdırılanların neçə faizi 45 dəq-dən uzun çəkib.
- **Gündə orta sifariş** — sifariş sayı ÷ gün sayı. Fərqli sayda günü olan qrupları ədalətli müqayisə edir.

**Dashboard**
- **Dashboard** — əsas rəqəmləri göstərən interaktiv hesabat.
- **Vizual** — qrafik, cədvəl və ya kart.
- **Card** — tək bir rəqəmi böyük göstərən vizual.
- **Slicer** — kliklə filtr seçilən vizual (filtr düyməsi).
- **Sinxron slicer** — bir səhifədə seçiləndə digər səhifələrdə də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Mətbəx → Restoran).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək (K-017 → Kuryer detalı).
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Şərti formatlama** — dəyərə görə xananın rəngini və ya ikonunu dəyişmək.
- **Scatter chart** — hər obyekt bir nöqtə, iki ölçü (X və Y) bir yerdə.
- **Matrix** — Excel-in pivot cədvəlinə bənzəyən vizual (sətir × sütun).

**Analiz**
- **Insight (nəticə)** — rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb demək deyil.
- **Pik saat** — sifarişin ən çox olduğu saatlar (19:00–20:59).

---

## Müəllim soruşa bilər

**1. Niyə Python da istifadə etdin, tapşırıq Power BI-dır?**
Power BI Windows-da işləyir, layihə isə Linux-da hazırlanıb. Python-u yoxlama üçün işlətdim: eyni təmizləmə addımlarını orada da etdim və düzgün rəqəmləri (cavab açarını) aldım. Power BI-da eyni rəqəm çıxırsa, deməli M və DAX kodu düz işləyir.

**2. Ən çətin təmizləmə problemi nə idi?**
Eyni restoran kodunun 9 cür yazılması (`R-048`, `r-048`, `48`...). Xam halda 25 109 sifariş heç bir restorana bağlanmırdı. Kodun içindən yalnız rəqəmləri götürüb `R-` + 3 rəqəm formasına saldım, bağlanmayan sifariş 0 oldu.

**3. 9999 AZN məbləğləri niyə silmədin?**
Sifariş həqiqətən olub, sadəcə məbləğ səhv yazılıb. Silsəydim, sifariş sayı azalardı. Ona görə məbləği boş etdim və `Məbləğ şübhəli` bayrağı qoydum: sayda qalır, gəlirə düşmür. Saxlasaydım, 88 sətir gəlirə təxminən 880 min AZN uydurma pul əlavə edərdi.

**4. Gəliri necə hesabladın? Çatdırılma haqqı daxildirmi?**
Gəlir = ləğv edilməyən sifarişlərin `Məbləğ` cəmi: 2 191 048,73 AZN. Ləğv edilmiş sifarişdən pul gəlmir. Çatdırılma haqqı (221 295,30 AZN) ayrıca ölçüdür, gəlirə qatılmayıb.

**5. "Gecikmə" datada yoxdur, necə ölçdün?**
Qayda özüm qoydum: 45 dəqiqədən uzun = gecikib. Sifarişlərin 75%-i 44 dəqiqəyə qədər çatır, yəni 45-dən uzun "normaldan uzundur". Bu fərziyyədir, ölçüdə `VAR Hedd = 45` sətrini dəyişməklə başqa hədd sınamaq olar.

**6. Ulduz sxemi nədir və niyə lazımdır?**
Ortada fakt cədvəli (hər sifariş bir sətir), ətrafında kataloqlar (restoran, kuryer, tarix, hava). Bu, filtrləri sadə və sürətli edir: restoran seçəndə sifarişlər avtomatik süzülür. Bizdə 4 əlaqə var, hamısı bir-çox və bir istiqamətli.

**7. Niyə ayrıca Tarix cədvəli yaratdın, sifarişlərdə tarix var axı?**
Sifarişlərdə tarix var, amma MoM kimi zaman funksiyaları (`DATEADD`) boşluqsuz təqvim istəyir. Həm də ay adları, həftənin günü, rüb bir yerdə olur. Cədvəli "Mark as date table" ilə işarələdim.

**8. YoY niyə yoxdur?**
YoY = keçən illə müqayisə. Datamız yalnız 2025-dir, 2024 yoxdur. Ona görə aydan aya artım (MoM) hesabladım: ən böyük artım Mart (+29,6%), ən böyük düşüş Aprel (−14,0%).

**9. Ən maraqlı nəticən hansıdır?**
Yağış: yağışlı/qarlı günlər ilin 18,6%-idir, amma gecikmələrin 71,1%-i o günlərə düşür. Üstəlik həmin günlərdə sifariş 42% çox gəlir. Yəni şirkət ən çətin gündə ən çox iş alır. Gözlənilməyən nəticə isə K-017 kuryeridir: reytinqi Avqustda 4,59-dan 3,16-ya düşüb, sürəti isə dəyişməyib.

**10. Bu nəticələr səbəbdir, yoxsa yalnız müşahidə?**
Müşahidədir (korrelyasiya). Datada tıxac, məsafə, şikayət sütunu yoxdur. Ona görə "ehtimal ki" deyirəm. Məsələn, Martdakı sıçrayışı Novruzla izah edirəm, amma datada bayram sütunu yoxdur, bu yoxlanmayıb.

---

## Tapşırıq yoxlama siyahısı

Mənbə: `1_FoodGo_Yemek_Catdirilmasi/OXU_MENI.txt`. ☑ = Linux-da hazırdır. ☐ = Power BI-da (Windows-da) edilməlidir. Bütün Power BI addımları [`POWERBI_QURMA.md`](POWERBI_QURMA.md)-dədir.

| Bənd | Linux-da hazır (kod, rəqəm, izah) | Power BI-da |
|---|---|---|
| 1. Bütün faylları yüklə | ☑ 10 `.m` sorğusu yazılıb, Python-da yüklənib | ☐ Sorğuları yapışdır (QURMA §2–3) |
| 1. 12 aylıq faylı birləşdir | ☑ `Sifarisler.m`: Folder + İyul adlarının düzəlişi | ☐ Close & Apply, 123 500 sətir yoxla (§5) |
| 1. Datanı təmizlə | ☑ 26 addım (Sifarisler) + 3 kataloq, Python ilə eyni | ☐ Error = 0% yoxla (§4) |
| 1. Addım adlarını dəyiş | ☑ Hamısı Azərbaycanca (`Restoran kodunu standartlaşdır` və s.) | ☐ Applied Steps-də görünür (avtomatik) |
| 2. Ulduz sxemi | ☑ Plan + Python-da açar yoxlaması (bağlanmayan 0) | ☐ 4 əlaqəni qur (§6, §7.4) |
| 2. Ayrıca Tarix cədvəli | ☑ DAX kodu yazılıb | ☐ New table + Mark as date table (§7) |
| 3. ≥ 8 DAX ölçüsü | ☑ 13 ölçü (7 məcburi + 6 əlavə), hər birinin cavab açarı var | ☐ `_Ölçülər` cədvəlində yarat (§9) |
| 3. Gəlir, Sifariş sayı, Orta çek, Orta müddət, Ləğv faizi, Orta reytinq, MoM | ☑ Hamısı 13 ölçünün içindədir | ☐ (§9) |
| 4. ≥ 3 səhifəlik interaktiv dashboard | ☑ 4 + 2 səhifəlik plan, 13 Python qrafiki | ☐ Səhifələri qur (§10) |
| 5. ≥ 5 maraqlı nəticə | ☑ 8 nəticə + 2 bonus + 3 tövsiyə (`05_neticeler.md`) | ☐ Təqdimat slaydları (`TEQDIMAT_PLANI.md`), dashboard ekran şəkilləri |

Rəhbərliyin 5 sualı (harada, nə vaxt, niyə gecikir, restoranlar, kuryerlər): ☑ Python ilə rəqəmlə cavablandırılıb (`05_neticeler.md`), ☐ dashboard-da göstərilməlidir.

---

## Təqdimatda belə deyə bilərsən
> FoodGo-nun datası 15 fayla səpələnmişdi və çox çirkli idi: eyni restoran kodu 9 cür yazılmışdı, 88 sifarişdə məbləğ 9999 AZN idi. Mən əvvəlcə datanı Power Query-də təmizlədim, sonra ulduz sxemi qurdum və 13 DAX ölçüsü yazdım.
> Ən vacib tapıntım: gecikmələrin 71 faizi ilin cəmi 68 yağışlı və qarlı gününə düşür. Həmin günlərdə sifariş də 42% çox olur. Ona görə rəhbərliyə yağışlı günlər üçün əlavə avtomobilli kuryer təklif edirəm.

## Power BI-da sən nə etməlisən
☐ [`POWERBI_QURMA.md`](POWERBI_QURMA.md) təlimatını yuxarıdan aşağı izlə (2–3 saat).
☐ Bölmə 11-dəki yoxlama cədvəlini doldur: hər rəqəm Python rəqəmi ilə eyni olmalıdır.
☐ Hər səhifənin və Model view-un ekran şəklini saxla.
☐ [`TEQDIMAT_PLANI.md`](TEQDIMAT_PLANI.md) üzrə slaydları hazırla.

## Yoxlanmayanlar
- **M və DAX kodu Power BI-da işə salınmayıb** (bu kompüter Linux-dur). Bütün rəqəmlər Python skriptlərindəndir.
- Dashboard qurulmayıb, yalnız plan var.
- Səbəblər (yağış → gecikmə, Novruz → Mart sıçrayışı, K-017-nin reytinqi) fərziyyədir. Datada bunları təsdiqləyən sütun yoxdur.
- 45 dəqiqəlik gecikmə həddi bizim seçimimizdir, FoodGo-nun rəsmi həddi məlum deyil.
