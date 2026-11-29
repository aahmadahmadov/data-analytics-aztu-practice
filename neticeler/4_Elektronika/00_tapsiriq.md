# Tapşırıq yoxlama siyahısı — 4_Elektronika

Mənbə: `4. Elektornika şəbəkəsi/Elektornika şəbəkəsi/Semestr_layihesi_Elektronika_Power_BI.docx`
Ssenari: Azərbaycanda 35 mağazası və onlayn satış kanalı olan elektronika şirkəti. Rəhbərlik satışı mağaza, region, kateqoriya və brend üzrə göstərən interaktiv Power BI hesabatı istəyir.
Data müxtəlif sistemlərdən "olduğu kimi" eksport olunub. Faylda **heç nə əl ilə dəyişdirilməməlidir**: bütün təmizləmə Power Query-də aparılır.

İşarələr: ☐ = hələ edilməyib, ☑ = edilib.

## Fayllar (tapşırıqda yazılan → qovluqda olan)

☐ Satış datası (fakt cədvəli) → `2024 Satışlar.xlsx` + `2025 Satışlar.xlsx` (iki fayl, birləşdirilməlidir)
☐ `Magaza_map_kirli.xlsx` (ölçü: Mağazalar) → `Magaza_map.xlsx`
☐ `Mehsullar_kirli.xlsx` (ölçü: Məhsullar, ~17 000 sətir) → `Mehsullar.xlsx`
☐ (tapşırıqda yoxdur) → `Odeme tipi map.xlsx` (ödəmə tipi xəritəsi)

## Mərhələ 1: Power Query ilə təmizləmə (30 bal)

Məqsəd: hər mağaza və hər məhsul ölçü cədvəlində **bir dəfə** görünür, satışın hər sətri bir mağazaya və bir məhsula bağlanır.

### Mağazalar cədvəli
☐ Başlıq sətirlərini, boş və lazımsız sətirləri təmizlə
☐ Mağaza kodlarını vahid formata sal: `BE-101`
☐ Mağaza adlarını standartlaşdır (boşluqlar, hərf ölçüsü, yazılış variantları)
☐ Təkrarlanan mağazaları sil. Hansı adı saxladığını izah et
☐ Addan əlavə sütunlar çıxar: **Şəhər** (Bakı / Sumqayıt / Gəncə …) və **Format** (Standart / Ekspress / Onlayn)

### Məhsullar cədvəli
☐ Başlıq, boş və yekun sətirlərini təmizlə
☐ Kateqoriya yolunu üç səviyyəyə böl: Kateqoriya 1 → Kateqoriya 2 → Kateqoriya 3
☐ Kateqoriya və brend adlarını standartlaşdır; brendsiz məhsulları bir qrupa yığ
☐ Məhsul kodunu satış datası ilə uyğun gələcək formaya sal (kodun **tipi** və **hərf ölçüsü** önəmlidir)
☐ Təkrar məhsul kodlarını sil

### Satış cədvəli
☐ Sütun tiplərini düzgün təyin et (tarix, ədəd, mətn)
☐ Mağaza və məhsul kodlarını ölçü cədvəlləri ilə eyni formata sal
☐ Uyğunlaşmayan kodları yoxla: neçə sətir heç bir mağazaya və ya məhsula bağlanmır? Nəticəni təqdimatda göstər

### Ümumi tələblər
☐ Hər Power Query addımının adı nə etdiyini göstərsin (məs. `Kodları standartlaşdır`, `Təkrarları sil`)
☐ Köməkçi cədvəllərdə (məs. adların mapping-i) **Enable load** söndürülsün

## Mərhələ 2: Data model (15 bal)

☐ Ulduz sxemi: mərkəzdə Satış, ətrafında Mağazalar (Mağaza kodu, 1:*), Məhsullar (Məhsul kodu, 1:*), Tarix (Tarix, 1:*)
☐ Tarix cədvəli DAX və ya Power Query ilə: il, rüb, ay (adı və nömrəsi), həftənin günü, həftəsonu əlaməti. **Mark as Date Table**
☐ Əlaqələr tək istiqamətli (Single); Many-to-many yoxdur
☐ Məhsullarda iyerarxiya: Kateqoriya 1 → Kateqoriya 2 → Kateqoriya 3 → Brend
☐ Ay adları təqvim sırası ilə (Sort by Column)
☐ Lazımsız sütunlar gizlədilir, ölçülər ayrıca `_Ölçülər` cədvəlində

## Mərhələ 3: DAX ölçüləri (20 bal)

Ən azı 10 ölçü: 8 məcburi + ən azı 2 öz seçimin. Hesablanmış sütun (calculated column) yox, ölçü (measure) istifadə et.

☐ Ümumi satış — satış məbləğinin cəmi (AZN)
☐ Satılan miqdar — satılan məhsul sayı
☐ Əməliyyat sayı — satış sətirlərinin sayı
☐ Orta çek — Ümumi satış / Əməliyyat sayı
☐ Keçən ilin satışı — `SAMEPERIODLASTYEAR`
☐ YoY artım % — bu il ilə keçən ilin müqayisəsi
☐ MTD / YTD satış — `TOTALMTD` / `TOTALYTD`
☐ Pay % — seçilmiş mağaza/kateqoriyanın ümumi satışdakı payı (`ALL` / `ALLSELECTED`)
☐ Əlavə ölçü 1 (təklif: Top 10 məhsul `TOPN`/`RANKX`, aktiv mağaza sayı, mağaza başına orta satış, 3 aylıq hərəkətli orta, MoM %)
☐ Əlavə ölçü 2
☐ Hər ölçünün formatı təyin edilib (AZN, %, tam ədəd)
☐ Bölmədə `DIVIDE` istifadə olunub
☐ Ən azı bir ölçüdə `VAR` / `RETURN`

## Mərhələ 4: Dashboard (15 bal)

☐ Ən azı 3 səhifə, hər səhifə bir suala cavab verir
☐ Səhifə 1 "Ümumi baxış" (Şirkət necə işləyir?): KPI kartları (satış, miqdar, orta çek, YoY %), aylıq satış trendi, kateqoriya üzrə bölgü
☐ Səhifə 2 "Mağazalar" (Hansı mağaza və şəhər yaxşı/pis işləyir?): mağaza reytinqi, şəhərlərə görə xəritə, format müqayisəsi (Standart / Ekspress / Onlayn)
☐ Səhifə 3 "Məhsullar" (Nə satılır?): kateqoriya iyerarxiyası ilə drill-down, Top 10 məhsul və brend, kateqoriya × ay matrisi
☐ Bütün səhifələrdə tarix, şəhər və kateqoriya slicer-ləri sinxron (Sync slicers)
☐ Ən azı bir Drill-through səhifəsi (mağazaya sağ klik → həmin mağazanın detalları)
☐ Ən azı bir xüsusi Tooltip səhifəsi
☐ Vahid rəng palitrası, aydın başlıqlar, hər vizualda vahid (AZN, ədəd, %)
☐ Səhifələr arasında naviqasiya düymələri

## Mərhələ 5: Analitik suallar və təqdimat (20 bal)

Hər cavab rəqəmlə və onu göstərən vizualla.

☐ 1. Ən çox satış edən 5 mağaza hansılardır və ümumi satışdakı payları nə qədərdir?
☐ 2. Bakı və regionlar arasında satış bölgüsü necədir? Ekspress mağazalar standart mağazalardan nə ilə fərqlənir?
☐ 3. Hansı Kateqoriya 1 ən çox gəlir gətirir, hansı ən çox miqdarda satılır? Eyni kateqoriyadırmı?
☐ 4. Satışda mövsümilik varmı? Ən güclü və ən zəif aylar hansılardır?
☐ 5. Top 10 brend ümumi satışın neçə faizidir?
☐ 6. Mağazaya və ya məhsula bağlanmayan neçə sətir qaldı və bu nə qədər məbləğdir?
☐ Təqdimat 7–10 dəqiqə: hesabatı canlı göstər
☐ Data təmizləmədə 3 ən çətin problemi izah et
☐ Rəhbərliyə data əsaslı ən azı 2 tövsiyə
☐ Bonus (+5): datada tələb olunmayan maraqlı bir nəticə

## Təhvil

☐ `Soyad_Ad_Layihe.pbix`
☐ Təqdimat slaydları: PDF, ən çox 10 slayd
☐ Qısa izah hesabatı: 1–2 səhifə (təmizləmə addımları, model, 6 suala cavablar)
☐ `.pbix` data mənbəyi yolu dəyişdiriləndə (Data source settings) xətasız yenilənməlidir → fayl yolu **parametr** kimi saxlanmalıdır
☐ Əsasən standart vizuallar (xarici vizual icazəlidir, amma əsas deyil)
☐ Fərdi iş: eyni `.pbix` və ya eyni Power Query addımları = hər iki işə 0 bal

## Qiymətləndirmə (100 + 5 bonus)

| Mərhələ | Bal | Tam bal üçün |
|---|---|---|
| 1. Power Query təmizləmə | 30 | Bütün kodlar uyğunlaşır, təkrar yoxdur, addımlar adlandırılıb |
| 2. Data model | 15 | Düzgün ulduz sxemi, Tarix cədvəli, iyerarxiya |
| 3. DAX ölçüləri | 20 | 10+ düzgün işləyən və formatlanmış ölçü |
| 4. Dashboard | 15 | 3+ səhifə, drill-through, tooltip, sinxron slicer-lər |
| 5. Analitik suallar və təqdimat | 20 | 6 suala rəqəmlə cavab, 2 əsaslandırılmış tövsiyə |
| Bonus | +5 | Tələb olunmayan maraqlı nəticə |

## Uyğunsuzluqlar (tapşırıq ↔ qovluq)

- **Fayl adları tapşırıqdakından fərqlidir:** tapşırıqda `Magaza_map_kirli.xlsx` və `Mehsullar_kirli.xlsx`, qovluqda `Magaza_map.xlsx` və `Mehsullar.xlsx`.
- Tapşırıq "üç fayl" deyir. Qovluqda **5 data faylı** var: satış **iki ayrı faylda** (`2024 Satışlar.xlsx`, `2025 Satışlar.xlsx`), üstəlik tapşırıqda adı çəkilməyən `Odeme tipi map.xlsx`. Ödəmə tipi xəritəsi məcburi deyil; istifadə edilsə 4-cü (kiçik) ölçü cədvəli və ya köməkçi cədvəl olur.
- Tapşırıq "tarix, mağaza kodu, məhsul kodu, miqdar, məbləğ" deyir. Faylda isə bir "məbləğ" yoxdur: `Gross_sales` (endirimsiz) və 6 endirim sütunu (`Endirim1`…`Endirim6`) var. "Ümumi satış" ölçüsünün hansı rəqəmə (brutto və ya endirimdən sonra) əsaslanacağı **qərar tələb edir** (bax `01_kesfiyyat.md`).
- Satışda qaytarmalar da var (`Hereketin adı = Return`, mənfi miqdar və məbləğ). Tapşırıq bunlar barədə heç nə demir.
- Tapşırıq "35 mağaza" deyir. Bu rəqəm 2025 satış faylındakı mağaza kodlarının sayı ilə üst-üstə düşür (bax `01_kesfiyyat.md`).
