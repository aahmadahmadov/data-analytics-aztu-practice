# Dashboard planı — 4_Elektronika

## Qısaca (3 cümlə)
Tapşırığın istədiyi 3 səhifəni (**Ümumi baxış, Mağazalar, Məhsullar**) və əlavə **Data keyfiyyəti** səhifəsini, üstəlik 1 **drill-through** (Mağaza detalı) və 1 **tooltip** səhifəsini planlaşdırdıq. Hər səhifə bir suala cavab verir, tarix / şəhər / kateqoriya slicer-ləri (filtr düymələri) bütün səhifələrdə eyni yerdədir və sinxrondur. Hər vizualın yanında Power BI-da görünməli olan **yoxlama rəqəmi** var (Python skriptindən).

## Nə üçün lazımdır?
Dashboard = avtomobilin cihaz paneli. Sürücü hər şeyi bilmək istəmir, yalnız "sürət, yanacaq, xəbərdarlıq lampası". Rəhbər də 10 saniyədə əsas rəqəmi görməli, sonra istəsə kliklə dərinə enməlidir (məs. Bakı → Nərimanov mağazası → onun telefon satışı). Plan olmadan səhifə "hər şey bir yerdə" qarışıqlığına çevrilir.

> **Diqqət:** Bu plan bu kompüterdə Power BI-da **qurulmayıb** (Linux-dur). Vizual adları və menyular Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Rəqəmlər `scripts/04_analiz.py` və `scripts/03_model.py` çıxışındandır. Ölçü adları `03_model_ve_dax.md` ilə eynidir.

**Tapşırığın dashboard tələbləri → bu plan:**

| Tələb (docx) | Harada |
|---|---|
| Ən azı 3 səhifə, hər səhifə bir suala cavab | Səhifə 1, 2, 3 (+ 4) |
| Ümumi baxış: KPI (satış, miqdar, orta çek, YoY %), aylıq trend, kateqoriya bölgüsü | Səhifə 1 |
| Mağazalar: reytinq, şəhər xəritəsi, format müqayisəsi | Səhifə 2 |
| Məhsullar: iyerarxiya ilə drill-down, Top 10 məhsul və brend, kateqoriya × ay matrisi | Səhifə 3 |
| Tarix, şəhər, kateqoriya slicer-ləri sinxron | Bölmə 0.5 və "Sinxron slicer-lər" |
| Drill-through (mağazaya sağ klik → detal) | Səhifə 5 |
| Xüsusi tooltip səhifəsi | Səhifə 6 |
| Vahid palitra, aydın başlıq, hər vizualda vahid | Bölmə 0.2, 0.3 |
| Naviqasiya düymələri | "Naviqasiya" bölməsi |

---

## 0. Hazırlıq

### 0.1. 3 yeni ölçü (29, 30, 31-ci)
03-cü mərhələdəki 28 ölçü dəyişmir. Dashboard üçün 3 yeni ölçü lazımdır. `_Ölçülər` cədvəlini seç → **Home → New measure** → kodu yapışdır → Enter.

**Niyə "mağaza-gün"?** Ekspress mağazalar ildə 70–108 gün işləyib, yeni mağazalar 1–3 ay, 2024-də isə bəzi aylarda mağazaların datası yoxdur. Ümumi cəmi müqayisə etsək, "az gün işləyən" həmişə uduzur. **Mağaza-gün** = bir mağazanın ən azı bir satış yazdığı bir gün. "Mağaza-gün başına satış" = bir mağaza bir iş günündə orta nə qədər satır. Bu ədalətli müqayisədir.

```dax
Mağaza-gün sayı =
COUNTROWS (
    SUMMARIZE ( Satislar, Satislar[Mağaza kodu], Satislar[Satış tarixi] )
)
```
- `SUMMARIZE(cədvəl, sütun1, sütun2)` — cədvəldən bu iki sütunun **fərqli cütlərinin** siyahısını qaytarır. Məsələn, `BE-104` 2025-03-08 tarixində 300 satış yazıbsa, siyahıda bir sətir olur.
- `COUNTROWS` — həmin siyahının sətirlərini sayır = neçə "mağaza + gün" cütü var.
- `Mağaza kodu` və `Satış tarixi` gizli sütunlardır (03, bölmə 8), amma DAX-da işlətmək olar.
- Format: `#,0`

```dax
Mağaza-gün başına satış = DIVIDE ( [Ümumi satış], [Mağaza-gün sayı] )
```
- Format: `#,0 "AZN"`

```dax
Şirkətdə pay % =
DIVIDE (
    [Ümumi satış],
    CALCULATE ( [Ümumi satış], ALL ( Magazalar ), ALL ( Mehsullar ) )
)
```
- `[Pay %]` (03-də) `ALLSELECTED` işlədir: ekranda görünən cəmə görə hesablayır. Drill-through və tooltip səhifəsində ekranda **yalnız bir mağaza** olur, ona görə `[Pay %]` orada **100%** göstərə bilər. `ALL` isə mağaza və məhsul filtrlərini tam götürür: "bu mağaza bütün şirkətin neçə faizidir". Tarix filtri qalır.
- Format: `0.0%`

| Harada | Gözlənilən rəqəm |
|---|---|
| Card, filtrsiz: `[Mağaza-gün sayı]` | **16 470** |
| Card, filtrsiz: `[Mağaza-gün başına satış]` | **22 534 AZN** (22 534,39) |
| `Tarix[İl]` üzrə | 2024: 7 029 / 24 026 AZN · 2025: 9 441 / 21 423 AZN |
| `Magazalar[Format]` üzrə | Standart 15 211 / 22 399 AZN · Onlayn 730 / 41 018 AZN · Ekspress 529 / 926 AZN |
| Nərimanov Mağazası | 688 / 109 067 AZN; `[Şirkətdə pay %]` = **20,2%** |

### 0.2. Rəng palitrası (tema)
Bir əsas rəng + boz; qırmızı yalnız "pis/diqqət" üçün (ekspress, natamam data), yaşıl yalnız "yaxşı" üçün.

| Rol | Rəng | Hex |
|---|---|---|
| Fon (səhifə) | açıq boz | `#F3F3F3` |
| Vizual fonu | ağ | `#FFFFFF` |
| Əsas rəng (barlar, 2025 xətti) | mavi | `#2E6F9E` |
| İkinci dərəcəli (2024 xətti, qalan barlar) | boz | `#B0B0B0` |
| Pis / diqqət | qırmızı | `#C0392B` |
| Yaxşı | yaşıl | `#27864A` |
| Mətn | tünd boz | `#333333` |

☐ **View → Themes → Customize current theme** → **Name and colors** → **Color 1** = `#2E6F9E`, **Color 2** = `#B0B0B0`, **Color 3** = `#5D6D7E`, **Color 4** = `#7FB3D5`, **Color 5** = `#E67E22` → **Apply**. Tema bütün səhifələrə avtomatik tətbiq olunur.
☐ Səhifə fonu: boş yerə klik → **Format page → Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.

### 0.3. Ümumi stil qaydaları
- 3D, kölgə, qradiyent yoxdur. Grid xətləri: **Format → Gridlines → Off** (və ya açıq boz). Pie/donut yoxdur — sıralanmış bar işlət.
- Hər vizualın başlığı nəyi və hansı vahidlə göstərdiyini deyir: "Mağaza üzrə ümumi satış (AZN)", "Chart 1" yox. **Format → General → Title → Text**.
- Bar oxu 0-dan başlayır (Power BI-da default belədir, dəyişmə).
- Kartlarda rəqəm qısaldılır: **Format → Callout value → Display units = Millions** (`371,14 mln AZN`), miqdar və say üçün **None** və ya **Thousands**.
- Barlar həmişə sıralanır: vizualın **⋯ → Sort axis → [ölçü] → Sort descending**.

### 0.4. Səhifə şablonu (hər səhifədə eyni yerləşmə)
```
+--------------------------------------------------------------------+
| BAŞLIQ (mətn qutusu)                     [naviqasiya düymələri]    |
+-----------+--------------------------------------------------------+
| SLICER-   | KPI kartları (sol yuxarıda ən vacibi)                  |
| LƏR       +--------------------------------------------------------+
| (sol      | Trend / əsas vizual                                    |
| sütun,    +---------------------------+----------------------------+
| hər       | Bölgü (sıralanmış bar)    | Bölgü / Matrix / Xəritə    |
| səhifədə  |                           |                            |
| eyni)     |                           |                            |
+-----------+---------------------------+----------------------------+
```

### 0.5. Slicer-lər (hər əsas səhifənin solunda, eyni sıra ilə)
**Slicer** = istifadəçinin kliklə filtr seçdiyi vizual. Tapşırıq tarix, şəhər və kateqoriya slicer-lərini istəyir.

| # | Slicer | Sahə | Stil | Hansı səhifələrdə (sinxron) |
|---|---|---|---|---|
| 1 | İl (tarix) | `Tarix[İl]` | Tile (düymələr) | 1, 2, 3, 4 |
| 2 | Ay (tarix) | `Tarix[Ay]` | Dropdown, Multi-select | 1, 2, 3, 4 |
| 3 | Şəhər | `Magazalar[Şəhər]` | Dropdown, Multi-select | 1, 2, 3, 4 |
| 4 | Kateqoriya | `Mehsullar[Kateqoriya 1]` | Dropdown, Multi-select | 1, 2, 3, 4 |
| 5 | Format | `Magazalar[Format]` | Tile | yalnız 2 |

- Slicer stili: vizualı seç → **Format → Visual → Slicer settings → Options → Style** = Tile və ya Dropdown.
- Hər slicer-də **Select all** seçimini aç: **Format → Slicer settings → Selection → Show "Select all" option = On**.
- İl slicer-ində heç nə seçilməyəndə `[YoY artım %]` kartı boş qalır (03, 5.9 — bu düzdür). Təqdimatda 2025-i seç.

---

## Səhifə 1 — Ümumi baxış

**Sual:** Şirkət necə işləyir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 5 KPI kartı (sol yuxarıdan) | **Card** (və ya **Card (new)**, bir vizualda 5 ölçü) | `[Ümumi satış]`, `[Satılan miqdar]`, `[Orta çek]`, `[YoY artım %]`, `[Çek sayı]` | Əsas rəqəmlər bir baxışda | 371,14 mln AZN · 1 079 516 ədəd · 574,49 AZN · *(boş)*; İl = 2025 → **19,8%** · 672 495 |
| Aylıq satış trendi | **Line chart** | X: `Tarix[Ay]`; Y: `[Ümumi satış]`; Legend: `Tarix[İl]` | İki ili üst-üstə müqayisə, mövsümilik | 2024 Aprel 5 050 089 · 2024 İyul 6 190 383 · 2025 Noyabr 22 843 247 AZN |
| Kateqoriya üzrə bölgü | **Clustered bar chart**, azalan | Y: `Mehsullar[Kateqoriya 1]`; X: `[Ümumi satış]`; Tooltips: `[Pay %]` | Nə satılır | PHONES AND GADGETS 131,96 mln (35,6%) · HOME APPLIANCES 108,62 mln (29,3%) |
| Ödəmə növü üzrə satış | **Clustered bar chart**, azalan | Y: `Satislar[Ödəmə tip əsas]`; X: `[Ümumi satış]`; Tooltips: `[Pay %]`, `[Orta çek]` | Kredit payı (59,3%) | Kredit 220 193 575 · Nağd 152 033 266 · Naməlum −1 085 436 AZN |
| Xəbərdarlıq qutusu | **Text box** | Mətn: "Diqqət: 2024-ün bəzi aylarında (Aprel, İyul, İyun, Noyabr, Dekabr) və 2025 Yanvarda mağazaların datası natamamdır. Bax: Data keyfiyyəti səhifəsi." | YoY-u səhv oxumamaq üçün | — |

Qeydlər:
- **Trend xəttinin rəngi:** **Format → Lines → Colors**: 2024 = `#B0B0B0`, 2025 = `#2E6F9E`. Line chart-da Y oxu 0-dan başlamaya bilər: **Format → Y axis → Range → Minimum = 0**.
- Ay oxunda Yanvar–Dekabr sırası `Sort by column` sayəsində düz olacaq (03, bölmə 2). Lazım olsa: **⋯ → Sort axis → Ay → Sort ascending**.
- `Ödəmə tip əsas`-da `Naməlum` mənfidir (boş ödəmə tipli sətirlərin çoxu qaytarmadır, 02, Q10). Bu normaldır.
- Kartlara alt yazı: **Format → Callout value**-un altında **Category label = On** və ya kartın başlığı "Ümumi satış (AZN), 2024–2025".

## Səhifə 2 — Mağazalar

**Sual:** Hansı mağaza və şəhər yaxşı/pis işləyir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 3 KPI kartı | Card | `[Aktiv mağaza sayı]`, `[Mağaza başına orta satış]`, `[Mağaza-gün başına satış]` | Kontekst | 35 · 10 604 040,13 AZN · 22 534 AZN |
| Mağaza reytinqi | **Clustered bar chart**, azalan | Y: `Magazalar[Mağaza adı]`; X: `[Ümumi satış]`; Tooltip: **Mağaza tooltip** səhifəsi | Ən yaxşı/pis bir baxışda | Nərimanov 75,04 mln · Azadlıq 65,89 · İnşaatçılar 41,88 · Online 29,94 · Əhmədli 20,22 mln AZN |
| Şəhərlərə görə xəritə | **Map** | Location: `Magazalar[Şəhər]`; Bubble size: `[Ümumi satış]`; Tooltips: `[Pay %]`, `[Aktiv mağaza sayı]`; Filters: `Şəhər` **is not** `Onlayn`, `Naməlum` | Coğrafi bölgü | Bakı 253,86 mln AZN (68,4%) · Sumqayıt 3,8% · Gəncə 3,3% |
| Format müqayisəsi | **Clustered bar chart** | Y: `Magazalar[Format]`; X: `[Mağaza-gün başına satış]` | Ekspress vs Standart, ədalətli | Onlayn 41 018 · Standart 22 399 · Ekspress 926 AZN |
| Format cədvəli | **Table** | `Magazalar[Format]`, `[Aktiv mağaza sayı]`, `[Ümumi satış]`, `[Pay %]`, `[Orta çek]`, `[Çek sayı]`, `[Mağaza-gün başına satış]` | Detal | Standart: 28 · 340 708 456,77 · 91,8% · Ekspress: 6 · 489 805,00 · 0,1% |
| Mağaza cədvəli | **Table** | `[Mağaza reytinqi]`, `Magazalar[Mağaza adı]`, `Magazalar[Şəhər]`, `Magazalar[Format]`, `[Ümumi satış]`, `[Pay %]`, `[Orta çek]`, `[Mağaza-gün başına satış]` | Detal; sağ klik → Drill through | Nərimanov: 1 · 20,2% |

Qeydlər:
- **Xəritəni qurmaq:**
  ☐ **File → Options and settings → Options → Security → Map and filled map visuals** = On (yeni versiyalarda bu olmadan Map vizualı işləmir). Yenidən aç.
  ☐ Data panelində `Magazalar[Şəhər]` seç → **Column tools → Data category = City**. Sütunun yanında qlobus ikonu çıxacaq.
  ☐ **Visualizations → Map** → Location = `Şəhər`, Bubble size = `[Ümumi satış]`.
  ☐ Vizualın **Filters** panelində `Şəhər` → **Basic filtering** → `Onlayn` və `Naməlum` işarəsini götür.
  ☐ Yoxla: bütün dairələr Azərbaycan xəritəsində olmalıdır. Bir şəhər başqa ölkəyə düşsə (məs. `Quba`, `Şəki`), bax "Yoxlanmayanlar".
- **Format müqayisəsində niyə `[Mağaza-gün başına satış]`?** `[Ümumi satış]` ilə Ekspress (0,1%) sadəcə "kiçik" görünür. Gündəlik satış isə göstərir ki, işlədiyi gündə də 24 dəfə az satır. Ekspress bar-ını qırmızı et: vizualı seç → **Format → Bars → Colors** → `Ekspress` = `#C0392B`.
- **Onlayn haqqında qeyd** (vizualın altında kiçik mətn): "Onlayn rəqəmi 2024-ün natamam data aylarında şişib (bax 05_neticeler.md, nəticə 2)."
- **Format slicer-i** (Tile: Standart / Ekspress / Onlayn) yalnız bu səhifədədir.
- **Şərti formatlama** (Mağaza cədvəli): **Format → Cell elements** → Series = `Ümumi satış` → **Data bars = On**, Positive bar = `#2E6F9E`.
- Cədvəlin altında mətn: "Mağazaya sağ klik → Drill through → Mağaza detalı".

## Səhifə 3 — Məhsullar

**Sual:** Nə satılır?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 3 KPI kartı | Card | `[Top 10 brend payı %]`, `[Satılan miqdar]`, `[Endirim faizi]` | Kontekst | 80,1% · 1 079 516 · 8,0% |
| Kateqoriya iyerarxiyası (drill-down) | **Clustered bar chart**, azalan | Y: `Kateqoriya iyerarxiyası` (Kateqoriya 1 → 2 → 3 → Brend); X: `[Ümumi satış]` | Kateqoriyadan brendə enmək | Ən yuxarı səviyyə: PHONES AND GADGETS 131,96 mln … GAMING AND ENTERTAINMENT 2,62 mln; `(Blank)` 69 AZN |
| Top 10 brend | **Clustered bar chart**, azalan | Y: `Mehsullar[Brend]`; X: `[Ümumi satış]`; Filters: `Brend` **is not** `Brendsiz` + **Top N = 10** by `[Ümumi satış]` | 5-ci sual | SAMSUNG 122,58 mln · BOSCH 37,87 · LG 31,40 · … · LENOVO 5,91 mln AZN |
| Top 10 məhsul | **Table** | `Mehsullar[Məhsul kodu]`, `Mehsullar[Brend]`, `Mehsullar[Kateqoriya 3]`, `[Ümumi satış]`, `[Satılan miqdar]`; Filters: `Məhsul kodu` → **Top N = 10** by `[Ümumi satış]` | Ən çox satan konkret mallar | 1. `A515 64GB BLACK` SAMSUNG 3 109 851,00 AZN, 4 741 ədəd · 9-cu `VIP Zəmanət` 1 330 322,65 AZN |
| Kateqoriya × ay matrisi | **Matrix** + şərti formatlama | Rows: `Kateqoriya iyerarxiyası`; Columns: `Tarix[İl]`, `Tarix[Ay]`; Values: `[Ümumi satış]` | İki ölçü birlikdə: hansı kateqoriya hansı ayda | İl səviyyəsində: PHONES 2024 59 548 221,00 / 2025 72 415 078,52; IT 2024 10 891 207,00 / 2025 10 249 490,75 |

Qeydlər:
- **Drill-down necə işləyir:** vizualın üstündəki oxlardan **tək aşağı ox** (Drill down rejimi) düyməsini aç → `PHONES AND GADGETS` bar-ına bas → onun Kateqoriya 2-ləri açılır. **Yuxarı ox** = bir səviyyə geri. **İkiqat ox** (Expand all) = bütün kateqoriyalar üçün bir səviyyə aşağı.
- **Top N filtri:** vizualı seç → **Filters** paneli → `Brend` (və ya `Məhsul kodu`) → **Filter type = Top N** → **Show items: Top 10** → **By value** sahəsinə `[Ümumi satış]` at → **Apply filter**. Brend vizualında əlavə olaraq `Brend` → **Basic filtering** → `Brendsiz` işarəsini götür.
- Məhsul adı datada yoxdur, ona görə məhsulu `Məhsul kodu` + `Brend` + `Kateqoriya 3` ilə göstəririk.
- **Matrix:** Columns-a əvvəl `İl`, sonra `Ay` at. Matrisin üstündəki **Expand all down one level** (ikiqat ox) ilə illərin içində aylar açılır. **Format → Cell elements → Background color = On → fx → Gradient**: Minimum `#FFFFFF`, Maximum `#2E6F9E`. 2024 Aprel və İyul sütunları açıq rəngdə görünəcək — natamam datadır.
- Matrisdə **Row subtotals** və **Column subtotals** açıq qalsın (cəm sətri = Sual 3-ün cavabı).

## Səhifə 4 — Data keyfiyyəti (əlavə, 6-cı sual və natamam data)

**Sual:** Dataya nə qədər etibar etmək olar?

Tapşırıq 3 səhifə istəyir, bu səhifə əlavədir. Amma 6-cı sualın cavabını və ən vacib nəticəni (2024 boşluqları) canlı göstərmək üçün çox faydalıdır.

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| 2 kart | Card | `[Bağlanmayan sətir]`, `[Bağlanmayan məbləğ]` | 6-cı sual | **2** · **69,00 AZN** |
| Gündə satış yazan mağaza sayı | **Line chart** | X: `Tarix[Date]`; Y: `[Aktiv mağaza sayı]` | Boşluqlar bir baxışda | 2024-03-28 = 22; 2024-03-29 … 2024-04-26 = 2–4; 2024-04-27 = 22 |
| Mağaza × ay örtüyü | **Matrix** + şərti formatlama | Rows: `Magazalar[Mağaza adı]`; Columns: `Tarix[İl-Ay]`; Values: `[Mağaza-gün sayı]` | Hansı mağaza hansı ay "susub" | Sütun cəmi: 2024-04 = **162**, 2024-07 = **364**, 2025-04 = **789**; ümumi cəm 16 470 |
| İzah qutusu | **Text box** | "Hər gün satış yazan mağaza sayı 29.03–26.04.2024 arası 22-dən 2–4-ə düşüb. Datası hər iki ildə tam olan 4 ayda (Fev, May, Sen, Okt) satış 2024: 64,85 mln, 2025: 64,34 mln AZN (−0,8%)." | Nəticəni sözlə demək | — |

Qeydlər:
- `[Aktiv mağaza sayı]` gündə satış yazan mağazaları sayır (ekspresslər də daxil). 2024 Martda ekspress hələ açılmamışdı, ona görə rəqəmlər Python qrafiki ilə (`qrafikler/06_gunluk_aktiv_magaza.png`) eynidir.
- **Matrix rəngi:** **Format → Cell elements → Background color = On → fx → Gradient**: Minimum `#C0392B` (az gün = qırmızı), Center `#FFFFFF`, Maximum `#2E6F9E`. Boş xanalar (mağaza hələ açılmayıb) ağ qalır.
- Bu səhifədə slicer-lər də sinxrondur (məs. Şəhər = Gəncə seçəndə yalnız Gəncə mağazaları).

## Səhifə 5 — Mağaza detalı (drill-through)

**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin mağaza üçün** açılır.

**Sual:** Bu mağaza necə işləyir, nə satır?

| Vizual | Tip | Sahələr / ölçülər | Yoxlama rəqəmi (Nərimanov Mağazası, filtrsiz) |
|---|---|---|---|
| Mağaza adı, şəhər, format | **Card (new)** və ya 3 Card | `Magazalar[Mağaza adı]`, `Magazalar[Şəhər]`, `Magazalar[Format]` (First) | Nərimanov Mağazası · Bakı · Standart |
| 6 KPI | Card | `[Ümumi satış]`, `[Şirkətdə pay %]`, `[Orta çek]`, `[Çek sayı]`, `[Qaytarma faizi]`, `[Mağaza-gün başına satış]` | 75 037 967,12 AZN · 20,2% · 574,49 AZN · 136 475 · 4,3% · 109 067 AZN |
| Aylıq trend | **Line chart** | X: `Tarix[İl-Ay]`; Y: `[Ümumi satış]` | İl cəmi: 2024 — 33 395 495,00; 2025 — 41 642 472,12 AZN |
| Kateqoriya bölgüsü | **Clustered bar chart**, azalan | Y: `Mehsullar[Kateqoriya 1]`; X: `[Ümumi satış]` | PHONES AND GADGETS 31,7% · HOME APPLIANCES 27,1% · TV AND AV 14,0% |
| Top 5 brend | **Clustered bar chart**, azalan | Y: `Mehsullar[Brend]`; X: `[Ümumi satış]`; Filters: Top N = 5 | SAMSUNG 20 833 440,35 · BOSCH 9 325 428,27 · APPLE 7 600 632,75 AZN |

Necə qurulur:
☐ Yeni səhifə → adı `Mağaza detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelinin aşağısında **Drill through** sahəsinə `Magazalar[Mağaza adı]` at.
☐ **Keep all filters = On** (İl/Şəhər/Kateqoriya slicer seçimi də ötürülür).
☐ Power BI yuxarı solda avtomatik **geri düyməsi** (←) qoyur. Görünmürsə: **Insert → Buttons → Back**.
☐ **`[Pay %]` və `[Mağaza reytinqi]`-ni bu səhifədə işlətmə:** onlar `ALLSELECTED` ilə "ekranda görünən mağazalara" görə hesablanır, burada isə yalnız bir mağaza var → 100% və 1 göstərəcəklər. Əvəzinə `[Şirkətdə pay %]` (bölmə 0.1).
☐ Yoxla: Səhifə 2-də Mağaza reytinqi bar-ında (və ya cədvəldə) `Nərimanov Mağazası`-na sağ klik → **Drill through → Mağaza detalı** → yuxarıdakı rəqəmlər.
☐ Maraqlı fakt: Nərimanovun orta çeki (574,49 AZN) şirkətin orta çeki ilə təsadüfən eynidir (dəqiq: 574,488 və 574,487). Bu, səhv deyil.

## Səhifə 6 — Mağaza tooltip (gizli)

**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik "pop-up" səhifə.

**Sual:** Bu mağaza haqqında qısa: nə qədər satır, nə vaxt?

| Vizual | Tip | Sahələr / ölçülər |
|---|---|---|
| 4 kiçik kart | Card | `[Ümumi satış]`, `[Şirkətdə pay %]`, `[Orta çek]`, `[Mağaza-gün başına satış]` |
| Mini trend | Line chart (başlıqsız, oxlar kiçik) | X: `Tarix[İl-Ay]`; Y: `[Ümumi satış]` |

Necə qurulur:
☐ Yeni səhifə → adı `Mağaza tooltip`.
☐ **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip** (kiçik ölçü, 320×240).
☐ Vizualları yerləşdir (kiçik şrift, kartlarda Category label = On).
☐ Səhifə 2-də **Mağaza reytinqi** bar-ını seç → **Format → General → Tooltips → Type = Report page → Page = Mağaza tooltip**. Eynisini **Xəritə** üçün et (orada şəhərin cəmi görünəcək).
☐ Səhifə sekmesinə sağ klik → **Hide page** (istifadəçi bu səhifəni ayrıca görməsin).
☐ Yoxla: `Nərimanov Mağazası` bar-ının üstünə gəl → 75 037 967,12 AZN, 20,2%, 574,49 AZN, 109 067 AZN. Xəritədə Bakı üzərinə gəl → `[Şirkətdə pay %]` = 68,4%.

---

## Naviqasiya
☐ Hər əsas səhifənin yuxarı sağına: **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr avtomatik yaranır (gizli tooltip səhifəsi düşmür). Drill-through səhifəsi də görünməsin: `Mağaza detalı` sekmesinə sağ klik → **Hide page** (drill-through gizli səhifədə də işləyir).
☐ Düymə rəngi: **Format → Style → Fill** = `#2E6F9E` (**State = Selected**), `#B0B0B0` (**State = Default**).
☐ Naviqatoru bir səhifədə düzəlt → **Ctrl+C** → digər səhifələrə **Ctrl+V** (eyni yerə yapışır).
☐ Power BI Desktop-da düyməyə basmaq üçün **Ctrl + klik** lazımdır. Publish olunanda adi klik kifayətdir.

## Sinxron slicer-lər
**Sinxron slicer** = bir səhifədə seçilən filtr digər səhifələrdə də eyni seçilir (məs. Səhifə 1-də "Bakı" seçsən, Səhifə 2 və 3 də Bakını göstərir).

☐ Səhifə 1-də 4 slicer qur (İl, Ay, Şəhər, Kateqoriya) — sol sütunda, bölmə 0.5-dəki sıra ilə.
☐ Birini seç → **View → Sync slicers**. Açılan paneldə hər səhifə üçün 2 sütun var: **Sync** (🔄, seçim ötürülsün) və **Visible** (👁, slicer görünsün).
☐ Səhifə 1, 2, 3, 4 üçün **hər ikisini** işarələ. Power BI slicer-i digər səhifələrə **eyni yerdə** köçürür.
☐ `Mağaza detalı` və `Mağaza tooltip` üçün **Sync = işarəli, Visible = boş** (filtr işləsin, slicer görünməsin).
☐ Qalan 3 slicer üçün təkrarla. `Format` slicer-i yalnız Səhifə 2-dədir, sinxron lazım deyil.
☐ Yoxla: Səhifə 1-də Şəhər = `Gəncə` seç → Səhifə 2-yə keç → slicer-də də `Gəncə` seçilib, xəritədə yalnız Gəncə.

## Rəhbərlik üçün "nə etməli" qutusu
Səhifə 1-in aşağısına (və ya Səhifə 4-ə) mətn qutusu (**Insert → Text box**), 3 tövsiyə (rəqəmlər `05_neticeler.md`-dən):
1. 2024-də 1 713 mağaza-gün boşdur → datanı yenidən eksport etmək; o vaxta qədər +19,8% artıma etibar etməmək (tam aylarda −0,8%).
2. Ekspress mağaza gündə 926 AZN, Bakı standart 40 205 AZN satır → yeni mağazaları standart formatda açmaq.
3. 26–28 Noyabr və 7–8 Mart adi gündən 2,1–2,3 dəfə çox satış verir, satışın 59%-i kreditlədir → bu günlərə stok, kassir və kredit tərəfdaşı hazırlığı.

---

## Power BI-da addım-addım qurma (sıra ilə)
☐ 1. 03-cü mərhələ tam bitib: 28 ölçü, 3 əlaqə, Tarix cədvəli, `Kateqoriya iyerarxiyası`.
☐ 2. 3 yeni ölçünü əlavə et (bölmə 0.1), formatlarını ver. Card-da `[Mağaza-gün sayı]` = 16 470 görməlisən.
☐ 3. Temanı və səhifə fonunu qur (0.2).
☐ 4. Səhifə 1-in adını dəyiş: səhifə sekmesinə iki klik → `Ümumi baxış`. Yuxarıya başlıq: **Insert → Text box** → "Elektronika şəbəkəsi — ümumi baxış, 2024–2025".
☐ 5. Səhifə 1-in slicer-lərini sol sütuna qur (0.5).
☐ 6. Səhifə 1-in vizuallarını cədvəl üzrə qur. Hər vizualda: sahələri at → başlığı yaz → yoxlama rəqəmini müqayisə et.
☐ 7. Səhifəni çoxalt: sekmeyə sağ klik → **Duplicate page**. Bu yolla başlıq, slicer, fon hazır qalır. Köhnə vizualları sil, Səhifə 2-ni (`Mağazalar`) qur. Səhifə 3 (`Məhsullar`) və 4 (`Data keyfiyyəti`) üçün təkrarla.
☐ 8. Sinxron slicer-ləri yoxla (**View → Sync slicers**).
☐ 9. Səhifə 5 (drill-through) və Səhifə 6 (tooltip) qur, ikisini də gizlət.
☐ 10. Naviqatoru əlavə et.
☐ 11. **Yoxlama turu:** filtrsiz hər səhifədə yoxlama rəqəmlərinə bax. Sonra İl slicer-ində `2025` seç → Səhifə 1-də `[YoY artım %]` = **19,8%**, `[Ümumi satış]` = 202,26 mln AZN olmalıdır.
☐ 12. Faylı saxla: **File → Save as** → `Soyad_Ad_Layihe.pbix` (öz soyadın və adınla, məs. `Ahmadov_Ahmad_Layihe.pbix` — tapşırığın tələbidir).
☐ 13. Rəqəm fərqlənirsə: **ölçünün adı, vizualda nə seçildiyi və gördüyün rəqəmi** Claude-a göndər.

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Əsas səhifələr | 4 (tapşırıq: ≥ 3) |
| Köməkçi səhifələr | 1 drill-through + 1 tooltip |
| Vizual sayı (əsas səhifələrdə) | ~25 |
| Slicer-lər | 5 (4-ü — tarix ×2, şəhər, kateqoriya — 4 səhifədə sinxron) |
| Yeni ölçü | 3 (`Mağaza-gün sayı`, `Mağaza-gün başına satış`, `Şirkətdə pay %`), cəmi 31 |

## Yeni terminlər
- **Dashboard** — bir və ya bir neçə səhifədə əsas rəqəmləri göstərən interaktiv hesabat.
- **KPI kartı (Card)** — tək bir vacib rəqəmi böyük şriftlə göstərən vizual.
- **Slicer** — istifadəçinin kliklə filtr seçdiyi vizual. **Sinxron slicer** — bir səhifədə seçiləndə digərlərində də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Kateqoriya 1 → 2 → 3 → Brend).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək, həmin obyektlə süzülmüş.
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Matrix** — Excel-in "pivot table"-ı kimi: sətirdə bir sahə, sütunda digər sahə, xanada ölçü.
- **Şərti formatlama (conditional formatting)** — dəyərə görə xananın rəngini dəyişmək.
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Mağaza-gün** — bir mağazanın satış yazdığı bir gün; fərqli sayda gün işləyən mağazaları ədalətli müqayisə edir.
- **Data category = City** — Power BI-a "bu sütun şəhər adıdır" demək; xəritə onu koordinata çevirir.

## Təqdimatda belə deyə bilərsən
> Dashboard-u tapşırığın 3 sualına görə 3 səhifəyə böldüm: şirkət necə işləyir, mağazalar və məhsullar. Dördüncü səhifə dataya nə qədər etibar etmək olduğunu göstərir. Hər səhifədə solda eyni filtrlər var: məsələn, "Gəncə" seçəndə bütün səhifələr yalnız Gəncəni göstərir.
> Mağaza cədvəlində Nərimanova sağ klikləyib onun detal səhifəsinə keçirəm: şirkətin satışının beşdə biri bu mağazadandır.
> Data keyfiyyəti səhifəsində görünür ki, 2024 Aprelində 22 mağazadan yalnız 2–4-ü satış yazıb. Ona görə illik artım rəqəminə ehtiyatla baxmaq lazımdır.

## Power BI-da sən nə etməlisən
☐ Yuxarıdakı "addım-addım qurma" siyahısını sıra ilə et.
☐ Hər səhifəni bitirəndə ekran şəklini saxla (təqdimat üçün).
☐ `.pbix`-i `Soyad_Ad_Layihe.pbix` adı ilə saxla (bax `POWERBI_QURMA.md`).

## Yoxlanmayanlar
- **Dashboard Power BI-da qurulmayıb**, DAX burada işə salınmayıb. Yoxlama rəqəmləri Python-dan gəlir (`scripts/04_analiz.py`, `scripts/03_model.py`).
- 3 yeni ölçü Power BI-da yoxlanmayıb. `Mağaza-gün sayı` üçün Python-da `groupby(["Mağaza kodu", "Satış tarixi"])` qrupları sayılıb — `SUMMARIZE` ilə eyni məntiq. 1,1 milyon sətirdə `SUMMARIZE` bir az yavaş ola bilər; yavaşlasa, Claude-a yaz.
- `[Pay %]` və `[Mağaza reytinqi]`-nin drill-through və tooltip səhifələrində 100% / 1 göstərəcəyi DAX-ın `ALLSELECTED` davranışına əsaslanan gözləntidir, Power BI-da yoxlanmayıb. Ona görə orada `[Şirkətdə pay %]` təklif olunur.
- **Xəritə:** Bing/Azure xəritəsinin `Quba`, `Şəki`, `Bərdə`, `Xırdalan` kimi adları düzgün Azərbaycanda tapacağı yoxlanmayıb, internet bağlantısı lazımdır. Bir şəhər səhv yerə düşsə, iki yol var: (1) xəritənin yerinə sıralanmış bar (Y `Magazalar[Şəhər]`, X `[Ümumi satış]`) — tapşırıq şərtini "şəhərlərə görə bölgü" kimi yenə ödəyir; (2) Power Query-də `Magazalar` sorğusuna **Add Column → Custom Column** → ad `Yer`, düstur `[Şəhər] & ", Azerbaijan"` → Map-də Location = `Yer` (Data category = Place). Bu Power Query sütunudur, DAX hesablanmış sütunu deyil.
- Menyu adları (Sync slicers, Page navigator, Card (new), Map and filled map visuals) Power BI-ın versiyasından asılı olaraq bir az fərqli yerdə ola bilər.
- Mağaza × ay matrisində (Səhifə 4) 35 sətir × 24 sütun var; kiçik ekranda sürüşdürmə lazım ola bilər.
