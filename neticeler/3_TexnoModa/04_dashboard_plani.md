# Dashboard planı — 3_TexnoModa

## Qısaca (3 cümlə)
Rəhbərliyin 5 sualı üçün **5 əsas səhifə + 1 drill-through səhifəsi + 1 tooltip səhifəsi** planlaşdırdıq (tapşırıq ən azı 3 səhifə istəyir). Hər səhifə bir suala cavab verir, slicer-lər (filtr düymələri) hər səhifədə eyni yerdədir, Kateqoriya → Alt-kateqoriya → Məhsul drill-down-u 2-ci və 5-ci səhifədədir. Hər vizualın yanında Power BI-da görünməli olan **yoxlama rəqəmi** var (Python skriptlərindən).

## Nə üçün lazımdır?
Dashboard = avtomobilin cihaz paneli. Sürücü hər şeyi bilmək istəmir, yalnız "sürət, yanacaq, xəbərdarlıq lampası". Rəhbər də 10 saniyədə əsas rəqəmi görməli, sonra istəsə kliklə dərinə enməlidir. Plan olmadan səhifə "hər şey bir yerdə" qarışıqlığına çevrilir.

> **Diqqət:** Bu plan bu kompüterdə Power BI-da **qurulmayıb** (Linux-dur). Vizual adları və menyular Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Rəqəmlər `scripts/03_model.py` və `scripts/04_analiz.py` çıxışındandır.

> **Ən vacib qayda — qaytarma və filial:** `Qaytarmalar` cədvəlində filial yoxdur. Ona görə **qaytarma ölçüləri** (`Qaytarma sayı`, `Geri ödəniş`, `Qaytarma faizi`, `Qaytarma faizi (məbləğlə)`, `Qaytarılan malın maya dəyəri`, `Qaytarmadan sonra xalis satış`, `Qaytarmadan sonra mənfəət`) **heç vaxt** `Filiallar[...]`, `Kampaniyalar[...]` sahələri ilə və ya Filial/Kanal slicer-i olan səhifədə göstərilmir. Göstərsən, hər filialda eyni ümumi rəqəm görünər (səhvdir). Bu plan buna görə qurulub: Kanal və Filial slicer-i yalnız Səhifə 3 və 4-dədir, orada qaytarma ölçüsü yoxdur.

---

## 0. Hazırlıq

### 0.1. İki yeni ölçü (27-ci və 28-ci)
03-cü mərhələdəki 26 ölçü dəyişmir. Kampaniya səhifəsi üçün **iki yeni ölçü** lazımdır. Səbəb: `[Kampaniya effekti %]` yalnız **satışı** ölçür. Black Friday-də satış +225% görünür, amma mənfəət düşür. Rəhbərlik ikisini yan-yana görməlidir.

`_Ölçülər` cədvəlində **New measure** (sıra ilə):

```dax
Gündəlik orta mənfəət = DIVIDE ( [Mənfəət], DISTINCTCOUNT ( Satislar[Tarix] ) )
```
- `[Gündəlik orta satış]` (5.25) ilə eyni məntiq, satış yerinə mənfəət. Satış olan günlərin sayına bölür.
- Format: `#,0.00 "AZN"`. Display folder: `6 Kampaniya`.

```dax
Kampaniya mənfəət effekti % =
VAR KampaniyaGunu =
    CALCULATE ( [Gündəlik orta mənfəət], Tarix[Gün növü] = "Kampaniya günü" )
VAR AdiGun =
    CALCULATE ( [Gündəlik orta mənfəət], Tarix[Gün növü] = "Adi gün", ALL ( Tarix[Kampaniya] ) )
RETURN
    IF ( NOT ISBLANK ( KampaniyaGunu ), DIVIDE ( KampaniyaGunu - AdiGun, AdiGun ) )
```
- `[Kampaniya effekti %]` (5.26) ilə **eyni** koddur, yalnız `[Gündəlik orta satış]` → `[Gündəlik orta mənfəət]` dəyişib. `ALL ( Tarix[Kampaniya] )` niyə lazımdır — 03, 5.26-ya bax.
- Format: `+0.0%;-0.0%;0.0%`. Display folder: `6 Kampaniya`.

| Harada | Gündəlik orta mənfəət | Kampaniya mənfəət effekti % |
|---|---|---|
| Card, filtrsiz | **15 302,65 AZN** | **+5,5%** (dəqiq 5,50%) |
| `Tarix[Gün növü]` üzrə | Adi gün 15 147,74 · Kampaniya günü 15 980,38 | — |
| `Tarix[İl]` üzrə | — | 2024 **+2,2%** (2,18%) · 2025 **+5,4%** (5,41%) |
| İl 2025, `Tarix[Kampaniya]` üzrə | Black Friday 2 583,56 · Novruz 12 980,76 · Məktəbə qayıdış 18 629,92 · Yeni il 18 701,51 · Yay endirimi 21 384,18 · 11.11 21 537,76 | Black Friday **−84,1%** · Novruz −20,2% · Məktəbə qayıdış +14,5% · Yeni il +15,0% · Yay endirimi +31,5% · 11.11 +32,4% |
| İl 2024, `Tarix[Kampaniya]` üzrə | Black Friday 3 554,68 · Novruz 11 489,47 · Məktəbə qayıdış 16 853,93 · Yeni il 17 864,74 · 11.11 15 110,92 | Black Friday **−74,8%** · Novruz −18,5% · Məktəbə qayıdış +19,5% · Yeni il +26,7% · 11.11 +7,1% |

### 0.2. Rəng palitrası (tema)
Bir əsas rəng + boz; qırmızı yalnız "pis", yaşıl yalnız "yaxşı" üçün.

| Rol | Rəng | Hex |
|---|---|---|
| Fon (səhifə) | açıq boz | `#F3F3F3` |
| Vizual fonu | ağ | `#FFFFFF` |
| Əsas rəng (barlar, xətlər, Onlayn) | mavi | `#2E6F9E` |
| İkinci dərəcəli (Fiziki, keçən il) | boz | `#B0B0B0` |
| Pis (mənfi YoY, zərər, yüksək qaytarma) | qırmızı | `#C0392B` |
| Yaxşı (artım) | yaşıl | `#27864A` |
| Mətn | tünd boz | `#333333` |

☐ **View → Themes → Customize current theme** → **Name and colors** → **Color 1** = `#2E6F9E`, **Color 2** = `#B0B0B0`, **Color 3** = `#5D6D7E`, **Color 4** = `#7FB3D5`, **Color 5** = `#E67E22` → **Apply**. Tema bütün səhifələrə avtomatik tətbiq olunur.
☐ Səhifə fonu: boş yerə klik → **Format page → Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.
☐ `Kanal` rəngləri hər yerdə eyni olsun: Line chart-da **Format → Lines → Colors**: Onlayn = `#2E6F9E`, Fiziki = `#B0B0B0`.

### 0.3. Ümumi stil qaydaları
- 3D, kölgə, qradiyent yoxdur. Grid xətləri: **Format → Gridlines → Off** (və ya açıq boz).
- Hər vizualın başlığı nəyi göstərdiyini deyir: "Kateqoriya üzrə mənfəət, 2024–2025 (AZN)", "Chart 1" yox. **Format → General → Title → Text**.
- Bar oxu 0-dan başlayır (Power BI-da default belədir, dəyişmə).
- Kartlarda rəqəm qısaldılır: **Format → Callout value → Display units = Millions** (40,79 mln AZN). Faizlər `0.0%`.
- Məhsul vizuallarında həmişə `Mehsullar[Məhsul (kod)]` (26 ad təkrarlanır, bax `03_model_ve_dax.md`, M7).
- Pie/donut istifadə etmirik. Pay üçün 100% stacked bar və ya sadə bar.

### 0.4. Səhifə şablonu (hər səhifədə eyni yerləşmə)
```
+--------------------------------------------------------------------+
| BAŞLIQ (mətn qutusu)                        [naviqasiya düymələri] |
+-----------+--------------------------------------------------------+
| SLICER-   | KPI kartları (sol yuxarıda ən vacibi)                  |
| LƏR       +--------------------------------------------------------+
| (sol      | Trend / əsas vizual                                    |
| sütun,    +---------------------------+----------------------------+
| hər       | Bölgü (sıralanmış bar)    | Matrix / Table             |
| səhifədə  |                           |                            |
| eyni)     +---------------------------+----------------------------+
|           | "Nə etməli" mətn qutusu (Səhifə 4 və 5)                |
+-----------+--------------------------------------------------------+
```

### 0.5. Slicer-lər (hər əsas səhifənin solunda, eyni sıra ilə)
**Slicer** = istifadəçinin kliklə filtr seçdiyi vizual.

| # | Slicer | Sahə | Stil | Hansı səhifələrdə | Niyə yalnız bunlarda |
|---|---|---|---|---|---|
| 1 | İl | `Tarix[İl]` | Tile (düymələr), Single select | 1, 2, 3, 4, 5 | Hamısında işləyir |
| 2 | Kateqoriya | `Mehsullar[Kateqoriya]` | Tile, Multi-select | 1, 2, 3, 4, 5 | Hər iki fakt `Mehsullar` ilə bağlıdır |
| 3 | Kanal | `Filiallar[Kanal]` | Tile | **yalnız 3, 4** | Qaytarmanı süzmür → qaytarma olan səhifələrdə yanlış rəqəm |
| 4 | Filial | `Filiallar[Filial adı]` | Dropdown, Multi-select | **yalnız 3** | Eyni səbəb |

- Slicer stili: vizualı seç → **Format → Visual → Slicer settings → Options → Style** = Tile və ya Dropdown.
- İl slicer-ində 2026 görünəcək (yalnız qaytarma var). Onu gizlət: slicer seçili → **Filters** paneli → `İl` → **Basic filtering** → 2024 və 2025-i işarələ.
- **Single select** (İl): **Format → Slicer settings → Selection → Single select = On**. Heç nə seçilməyəndə 2 il birlikdə görünür.

---

## Səhifə 1 — Ümumi baxış

**Sual:** 2024–2025 necə keçdi, şirkət böyüyürmü və onlayn payı nə qədərdir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 6 KPI kartı (sol yuxarıdan) | **Card** (və ya **Card (new)**, bir vizualda 6 ölçü) | `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[YoY artım %]`, `[Orta səbət dəyəri]`, `[Onlayn payı]` | Əsas rəqəmlər bir baxışda | 40,79 mln AZN · 11,19 mln AZN · 27,4% · *(boş — İl seç)* · 446,01 AZN · 35,4%. **İl = 2025:** 21,92 mln · 6,01 mln · 27,4% · **+16,2%** · 445,50 · 40,4% |
| Aylıq satış, iki il | **Line chart** | X: `Tarix[Ay]`; Y: `[Xalis satış]`; Legend: `Tarix[İl]` | 2025 xətti 2024-dən yuxarıdır, Dekabr istisna | 2025: Noyabr 2 643 366,50 (zirvə), Dekabr 1 932 880,98 (2024: 2 094 387,69) |
| Onlayn payı, aylar üzrə | **Line chart** | X: `Tarix[İl-Ay]`; Y: `[Onlayn payı]` | Onlayn artımı bir xəttdə | 2024-01 = 23,7% · 2024-12 = 33,4% · 2025-12 = 45,0% |
| İl üzrə xülasə | **Matrix** | Rows: `Tarix[İl]`; Values: `[Xalis satış]`, `[Mənfəət]`, `[YoY artım %]`, `[Sifariş sayı]`, `[Onlayn payı]` | Rəqəmlərlə müqayisə | 2024: 18 867 573,24 · 2025: 21 921 128,29 · YoY 16,2% · sifariş 42 247 / 49 206 |

Qeydlər:
- `[YoY artım %]` kartı filtrsiz **boşdur** — bu düzdür (iki il birlikdə "keçən il" mənasızdır). Kartın altına mətn: "İl seçin".
- Matrix-də `Tarix[İl]` filtrində 2026-nı çıxar (Filters → İl → 2026 işarəsini götür).
- Ay oxunda Yanvar–Dekabr sırası `Sort by column` sayəsində düz olacaq (03, bölmə 2).
- Bu səhifədə qaytarma ölçüsü **yoxdur**, ona görə gələcəkdə Kanal slicer-i əlavə etsən belə səhv rəqəm çıxmaz.

## Səhifə 2 — Kateqoriya və məhsullar

**Sual:** Hansı kateqoriya daha gəlirlidir? (Kateqoriya → Alt-kateqoriya → Məhsul)

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| 4 KPI kartı | Card | `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarmadan sonra mənfəət]`, `[Top 10 məhsulun satışı]` | Kontekst | 11,19 mln · 27,4% · 10,72 mln · 16,09 mln AZN |
| Kateqoriya üzrə mənfəət (**drill-down**) | **Clustered bar chart**, azalan | Y: `Kateqoriya iyerarxiyası`; X: `[Mənfəət]`; Tooltip: **Kateqoriya tooltip** səhifəsi | Tapşırığın drill-down tələbi | Elektronika 6 177 739,10 · Geyim 2 959 220,81 · Aksesuar 2 049 277,61. ↓ Elektronika: Telefonlar 1 978 217,03 · Kompüter 1 478 910,89 · Audio 1 418 106,92 · Ev texnikası 1 302 504,26 |
| Alt-kateqoriya marjası | **Clustered bar chart**, azalan | Y: `Mehsullar[Alt-kateqoriya]`; X: `[Mənfəət marjası]` | Hansı alt-kateqoriya hər AZN-dən çox qazandırır | Qadın 58,8% · Kişi 56,8% · Çanta 55,5% · Uşaq 50,6% · Saat 42,8% · Audio 40,3% · Ev texnikası 29,2% · Ağıllı saat 28,0% · Telefonlar 15,8% · Kompüter 15,5% |
| Kateqoriya cədvəli | **Matrix** + drill-down | Rows: `Kateqoriya iyerarxiyası`; Values: `[Xalis satış]`, `[Mənfəət]`, `[Mənfəət marjası]`, `[Qaytarma faizi]`, `[Qaytarmadan sonra mənfəət]` | Rəqəmlər bir yerdə | Geyim: 5 173 918,79 · 2 959 220,81 · 57,2% · 7,0% · 2 754 964,83 |
| Top 10 məhsul | **Table** | `Mehsullar[Məhsul (kod)]`, `[Məhsul reytinqi]`, `[Xalis satış]`, `[Mənfəət marjası]`; Filters: Top N = 10 by `[Xalis satış]` | Top-N tələbi | 1. Zentra Smartfon S 10 (TM-0003) 2 983 501,39 … 10. Zentra Smartfon Classic 10 (TM-0010) 741 012,05 |

Qeydlər:
- **Drill-down necə işləyir:** bar vizualını seç → yuxarıdakı **⬇ (Turn on drill down)** düyməsini bas → `Elektronika` zolağına klik → 4 alt-kateqoriya açılır → `Telefonlar`-a klik → məhsullar görünür. **⬆** geri qaytarır. **⇊ (Expand all down one level)** bütün kateqoriyaları bir səviyyə açır.
- Matrix-də drill: sətir başlığının yanındakı **+** işarəsi (Format → Row headers → **+/- icons = On**).
- **Top N filtri:** Table-ı seç → **Filters** → `Məhsul (kod)` → **Filter type = Top N** → **Show items: Top 10** → **By value**: `[Xalis satış]` → **Apply filter**.
- **Şərti formatlama:** Matrix-də **Format → Cell elements** → Series = `Mənfəət marjası` → **Data bars = On** (mavi). `Qaytarma faizi` üçün **Background color** → fx → Gradient, Maximum = `#C0392B`.
- Bu səhifədə Kanal/Filial slicer-i **yoxdur** (Matrix-də qaytarma ölçüləri var).
- Cədvəlin altında mətn: "Məhsula sağ klik → Drill through → Məhsul detalı".

## Səhifə 3 — Filiallar və onlayn kanal

**Sual:** Hansı filial daha gəlirlidir və onlayn satış necə böyüyür?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| 4 KPI kartı | Card | `[Xalis satış]`, `[Mənfəət]`, `[Onlayn payı]`, `[YoY artım %]` | Kontekst | İl = 2025: 21,92 mln · 6,01 mln · 40,4% · +16,2% |
| Filial üzrə mənfəət | **Clustered bar chart**, azalan | Y: `Filiallar[Filial adı]`; X: `[Mənfəət]` | Ən gəlirli filial | Onlayn mağaza 3 951 472,59 · Gənclik Mall 2 589 046,21 · 28 Mall 2 396 198,25 · Gəncə Mall 1 334 493,01 · Lənkəran Mərkəz 464 081,24 · Sumqayıt Park 450 946,21 |
| Filial × İl | **Matrix** + şərti formatlama | Rows: `Filiallar[Filial adı]`; Columns: `Tarix[İl]`; Values: `[Xalis satış]`, `[YoY artım %]` | Kim böyüyür, kim düşür | 2025 YoY: Onlayn +58,2% · Lənkəran +0,7% · Gəncə −10,3% · 28 Mall −15,4% · Gənclik −17,5% · Sumqayıt *(boş)* |
| Kanal üzrə aylıq satış | **Line chart** | X: `Tarix[İl-Ay]`; Y: `[Xalis satış]`; Legend: `Filiallar[Kanal]` | Onlayn xətti qalxır, fiziki düz/aşağı | 2024-01: Fiziki 1 066 423,61, Onlayn 331 778,97 · 2025-12: Fiziki 1 063 951,70, Onlayn 868 929,28 |
| Filial səmərəliliyi (2025) | **Table** | `Filiallar[Filial adı]`, `Filiallar[Sahə (m²)]`, `Filiallar[İşçi sayı]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`, `[Orta səbət dəyəri]` | Ədalətli müqayisə (F05 9 ay işləyib) | İl = 2025: Onlayn 6 614,2 · Gənclik 3 233,5 · 28 Mall 3 009,9 · Gəncə 1 735,5 · Sumqayıt 1 645,8 · Lənkəran 639,8 AZN/gün |
| Onlayn alt-kanal | **Stacked column chart** | X: `Tarix[İl]`; Y: `[Xalis satış]`; Legend: `Satislar[Onlayn alt-kanal]`; Visual filter: `Filiallar[Kanal]` = Onlayn | Website / Mobil tətbiq bərabər | 2025: Website 1 820 549,08 · Mobil tətbiq 1 774 580,38 · (Blank) 5 253 362,97 |

Qeydlər:
- **Matrix şərti formatlama:** **Format → Cell elements** → Series = `YoY artım %` → **Font color = On** → fx → **Rules**: `< 0` → `#C0392B`, `> 0` → `#27864A`.
- `Sahə (m²)` və `İşçi sayı` "Don't summarize" olmalıdır (03, bölmə 7). Onlayn mağazanın sahəsi boşdur — bu normaldır.
- Səhifənin aşağısına mətn: "Sumqayıt Park 2025-04-01-də açılıb, ona görə YoY yoxdur. Köhnə 4 fiziki filial Avqust–Dekabr 2025-də −27,75% düşüb."
- **Qaytarma ölçüsü bu səhifəyə qoyulmur** (Kanal və Filial slicer-i var).

## Səhifə 4 — Kampaniyalar

**Sual:** Kampaniyalar nə qədər təsirli olub — satış **və** mənfəət baxımından?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 4 KPI kartı | Card | `[Kampaniya satışı]`, `[Kampaniya payı %]`, `[Kampaniya effekti %]`, `[Kampaniya mənfəət effekti %]` | Əsas mesaj: satış +53%, mənfəət +5,5% | 6,04 mln AZN · 14,8% · **+53,1%** · **+5,5%** |
| Satış effekti kampaniya üzrə | **Clustered bar chart** | Y: `Tarix[Kampaniya]`; X: `[Kampaniya effekti %]`; Legend: `Tarix[İl]`; Filters: `Kampaniya` is not blank | Hansı kampaniya satışı nə qədər artırır | Black Friday 2024 +222,9%, 2025 +224,9% · 11.11 +118,4% / +96,2% · Yeni il +60,1% / +43,2% · Yay endirimi (2025) +42,8% · Novruz +27,8% / +29,4% · Məktəbə qayıdış +19,4% / +14,6% |
| Mənfəət effekti kampaniya üzrə | **Clustered bar chart** | Y: `Tarix[Kampaniya]`; X: `[Kampaniya mənfəət effekti %]`; Legend: `Tarix[İl]` | Eyni kampaniya mənfəətə necə təsir edir | Black Friday **−74,8% / −84,1%** · Novruz −18,5% / −20,2% · qalanları müsbət (bölmə 0.1) |
| Kampaniya × İl detalı | **Matrix** | Rows: `Tarix[İl]` → `Tarix[Kampaniya]`; Values: `[Gündəlik orta satış]`, `[Gündəlik orta mənfəət]`, `[Mənfəət marjası]`, `[Kampaniya effekti %]`, `[Kampaniya mənfəət effekti %]` | Rəqəmlər bir yerdə | 2025 Black Friday: 176 924,55 · 2 583,56 · 1,5% · +224,9% · −84,1% |
| Black Friday-də kateqoriya marjası | **Clustered bar chart** | Y: `Mehsullar[Kateqoriya]`; X: `[Mənfəət marjası]`; Visual filter: `Tarix[Kampaniya]` = Black Friday | Elektronika zərərlə satılır | Geyim 43,4% · Aksesuar 14,3% · Elektronika **−6,7%** (2 il birlikdə) |
| Endirim alan satışlar | **Table** | `Kampaniyalar[Kampaniya açarı]`, `[Xalis satış]`, `[Endirim məbləği]`, `[Mənfəət marjası]` | Kampaniyanın "bahası" | Black Friday 2025: 1 238 471,82 · 530 773,64 · 1,46% · Cəm xalis satış 6 042 921,57 |

Qeydlər:
- **Kampaniya oxunda boş sətir:** hər iki bar vizualında **Filters → Tarix[Kampaniya] → (Blank)** işarəsini götür.
- **Mənfi barlar qırmızı:** mənfəət effekti vizualında **Format → Bars → Colors → fx** → **Rules**: `< 0` → `#C0392B`, `>= 0` → `#2E6F9E`. (Legend olan vizualda fx işləmirsə, Legend-i çıxar və İl slicer-ində 2025 seç.)
- **"Adi gün" xətti:** Matrix əvəzinə istəsən `[Gündəlik orta mənfəət]` bar-ı qur (İl = 2025) → **Analytics** paneli (böyüdücü şüşə ikonu) → **Constant line** → **Add** → Value = `16268` → Label "adi gün". Python qrafiki `qrafikler/05_kampaniya_gundelik_menfeet.png` belə görünür.
- **Kateqoriya slicer-i** burada vacibdir: `Geyim` seçəndə Məktəbə qayıdış və Yay endirimi effektini öz əhatəsində görürsən (03, 5.26 məhdudiyyəti).
- Bu səhifədə **qaytarma ölçüsü yoxdur** (Kanal slicer-i var).

## Səhifə 5 — Qaytarmalar

**Sual:** Hansı məhsullar çox qaytarılır və niyə?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 5 KPI kartı | Card | `[Qaytarma sayı]`, `[Qaytarma faizi]`, `[Qaytarma faizi (məbləğlə)]`, `[Geri ödəniş]`, `[Qaytarmadan sonra mənfəət]` | Kontekst | 6 528 · 4,7% · 3,6% · 1,48 mln AZN · 10,72 mln AZN |
| Qaytarma faizi (**drill-down**) | **Clustered bar chart**, azalan | Y: `Kateqoriya iyerarxiyası`; X: `[Qaytarma faizi]` | Geyim 2 dəfədən çox | Geyim 7,0% · Elektronika 3,3% · Aksesuar 3,0%. ↓ Geyim: Qadın 7,1% · Kişi 7,1% · Uşaq 6,8% |
| Qaytarma səbəbləri | **Clustered bar chart**, azalan | Y: `Qaytarmalar[Səbəb]`; X: `[Qaytarma sayı]` | "Niyə?" sualı | Fikrimi dəyişdim 1 471 · Ölçü uyğun gəlmədi 1 007 · Rəng fərqlidir 945 · Keyfiyyət pisdir 904 · İşləmir 572 · Qüsurlu 550 · Səs problemi 540 · Səhv məhsul 496 · Batareya şişib 43 |
| Məhsul × Səbəb | **Matrix** + şərti formatlama | Rows: `Mehsullar[Məhsul (kod)]`; Columns: `Qaytarmalar[Səbəb]`; Values: `[Qaytarma sayı]`; Filters: Top N = 10 by `[Qaytarma sayı]` | Hər məhsulun əsas səbəbi | Novex AirBeat 3 (TM-0011): cəmi 284; İşləmir 77, Səs problemi 65, Qüsurlu 59, Batareya şişib 43 |
| Qaytarma faizi aylar üzrə | **Line chart** | X: `Tarix[İl-Ay]`; Y: `[Qaytarma faizi]` | Artım var | 2024 il: 4,21% · 2025 il: 4,99%; 2025-11 = 3,19%, 2025-12 = 6,75% |

Qeydlər:
- **Kanal və Filial slicer-i bu səhifədə OLMAMALIDIR.** Sync slicers panelində bu səhifə üçün işarələri götür (aşağıda).
- Səhifənin aşağısına mətn qutusu: "Qaytarma filial/kanal üzrə göstərilmir: CRM eksportunda qaytarmanın filialı yoxdur."
- **Matrix rəngi:** **Format → Cell elements → Background color = On → fx → Gradient**: Minimum `#FFFFFF`, Maximum `#C0392B`.
- Line chart-da 2026-01 nöqtəsi boş olacaq (o ayda satış yoxdur, yalnız qaytarma). Bu düzdür.
- Onlayn geyim qaytarması (14,09% vs 3,09%) bu modeldə **göstərilə bilməz**. Onu təqdimatda `qrafikler/11_bonus_qaytarma_kanal.png` şəkli ilə göstər.

## Səhifə 6 — Məhsul detalı (drill-through)

**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin məhsul üçün** açılır.

**Sual:** Bu məhsul necə satılır və niyə qaytarılır?

| Vizual | Tip | Sahələr / ölçülər | Yoxlama rəqəmi (Novex AirBeat 3, TM-0011) |
|---|---|---|---|
| Məhsul adı | **Card** | `Mehsullar[Məhsul (kod)]` (First) | Novex AirBeat 3 (TM-0011) |
| 5 KPI | Card | `[Xalis satış]`, `[Mənfəət marjası]`, `[Qaytarma sayı]`, `[Qaytarma faizi]`, `[Geri ödəniş]` | … · … · 284 · 6,1% · 41 057,22 AZN |
| Aylıq satış | **Line chart** | X: `Tarix[İl-Ay]`; Y: `[Xalis satış]` | — |
| Qaytarma səbəbləri | Clustered bar | Y: `Qaytarmalar[Səbəb]`; X: `[Qaytarma sayı]` | İşləmir 77 · Səs problemi 65 · Qüsurlu 59 · Batareya şişib 43 · Səhv məhsul 21 · Fikrimi dəyişdim 19 |

Necə qurulur:
☐ Yeni səhifə → adı `Məhsul detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelində **Drill through** sahəsinə `Mehsullar[Məhsul (kod)]` at.
☐ **Keep all filters = Off**. Səbəb: mənbə səhifədə Kanal seçilibsə, satış süzülər, qaytarma süzülməz — rəqəmlər uyğunsuz olar.
☐ Power BI yuxarı solda avtomatik **geri düyməsi** (←) qoyur. Görünmürsə: **Insert → Buttons → Back**.
☐ Yoxla: Səhifə 5-də Matrix-də `Novex AirBeat 3 (TM-0011)`-ə sağ klik → **Drill through → Məhsul detalı**. Səhifə 2-nin Top 10 cədvəlindən də işləyir.
(`Xalis satış` və `Mənfəət marjası` bu məhsul üçün skriptdə ayrıca çap olunmayıb — yoxlanmayıb.)

## Səhifə 7 — Kateqoriya tooltip (gizli)

**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik "pop-up" səhifə.

**Sual:** Bu kateqoriya/alt-kateqoriya qısaca necədir?

| Vizual | Tip | Sahələr / ölçülər | Yoxlama (Geyim üzərində) |
|---|---|---|---|
| 4 kiçik kart | Card | `[Mənfəət marjası]`, `[Orta səbət dəyəri]`, `[Qaytarma faizi]`, `[Qaytarmadan sonra mənfəət]` | 57,2% · 115,04 AZN · 7,0% · 2 754 964,83 AZN |

Necə qurulur:
☐ Yeni səhifə → adı `Kateqoriya tooltip`.
☐ **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip** (kiçik ölçü, 320×240).
☐ Kartları yerləşdir (kiçik şrift, başlıqsız).
☐ Səhifə 2-dəki "Kateqoriya üzrə mənfəət" bar-ını seç → **Format → General → Tooltips → Type = Report page → Page = Kateqoriya tooltip**.
☐ Səhifə sekmesinə sağ klik → **Hide page**.
☐ Yoxla: Səhifə 2-də `Geyim` bar-ının üstünə gəl → tooltip-də marja 57,2%, qaytarma 7,0%.
(Bu tooltip-i Səhifə 3 və 4-ə qoşma: orada Kanal slicer-i var, qaytarma rəqəmi yanlış olar.)

---

## Naviqasiya
☐ Hər əsas səhifənin yuxarı sağına: **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr avtomatik yaranır (gizli tooltip səhifəsi düşmür). Drill-through səhifəsini də gizlət (sekməyə sağ klik → **Hide page**), yoxsa naviqatorda görünür.
☐ Düymə rəngi: **Format → Style → Fill** = `#2E6F9E` (State = Selected), `#B0B0B0` (State = Default).
☐ Naviqatoru bir səhifədə düzəlt → **Ctrl+C** → digər səhifələrə **Ctrl+V** (eyni yerə yapışır).
☐ Power BI Desktop-da düyməyə basmaq üçün **Ctrl + klik** lazımdır. Publish olunanda adi klik kifayətdir.

## Sinxron slicer-lər
☐ Səhifə 1-də `İl` və `Kateqoriya` slicer-lərini qur.
☐ Birini seç → **View → Sync slicers**. Açılan paneldə hər səhifə üçün 2 işarə var: 👁 (görünsün) və 🔄 (sinxron olsun).
☐ `İl` və `Kateqoriya` üçün Səhifə 1, 2, 3, 4, 5-də **hər ikisini** işarələ. Səhifə 6 və 7-də **heç birini** işarələmə.
☐ `Kanal` slicer-ini Səhifə 3-də qur → Sync slicers-də **yalnız Səhifə 3 və 4** işarələnsin. **Səhifə 1, 2, 5, 6, 7 boş qalmalıdır.**
☐ `Filial` slicer-ini yalnız Səhifə 3-də qur, sinxron lazım deyil.
☐ Yoxla: Səhifə 3-də Kanal = Onlayn seç → Səhifə 5-ə keç → Qaytarma sayı yenə **6 528** olmalıdır (Kanal oraya ötürülməyib).

## Rəhbərlik üçün "nə etməli" qutusu
Səhifə 4 və 5-in aşağısına mətn qutusu (**Insert → Text box**). Rəqəmlər `05_neticeler.md`-dən:
1. **Səhifə 4:** Black Friday günü adi gündən 84% az mənfəət gətirir (2025), elektronika bu günlərdə −116 115,54 AZN zərərlə satılıb → elektronikaya 30% əvəzinə 10–15% endirim (Yeni il 10%-lə marja 24% qalır).
2. **Səhifə 5:** Onlayn geyim 14,09% qaytarılır, mağazada 3,09% → saytda ölçü cədvəli və real foto. Novex AirBeat 3: 284 qaytarma, 43 batareya şişməsi → tədarükçünü yoxla.
3. **Səhifə 3:** Onlayn +58,15%, köhnə 4 filial Avqust–Dekabrda −27,75% → onlayna sərmayə, F04 Lənkəranın (898,1 AZN/m²) xərclərini yenidən dəyərləndir.

---

## Power BI-da addım-addım qurma (sıra ilə)
☐ 1. 03-cü mərhələ tam bitib: 26 ölçü, 6 əlaqə, Tarix cədvəli, `Kateqoriya iyerarxiyası`.
☐ 2. İki yeni ölçünü əlavə et (bölmə 0.1). Card-da `Gündəlik orta mənfəət` = 15 302,65, `Kampaniya mənfəət effekti %` = +5,5% görməlisən.
☐ 3. Temanı və səhifə fonunu qur (0.2).
☐ 4. Səhifə 1-in adını dəyiş: sekməyə iki klik → `Ümumi baxış`. Yuxarıya başlıq: **Insert → Text box** → "TexnoModa — 2024–2025 ümumi baxış".
☐ 5. Sol sütuna `İl` və `Kateqoriya` slicer-lərini qur (0.5). İl filtrində 2026-nı gizlət.
☐ 6. Səhifə 1-in vizuallarını cədvəl üzrə qur. Hər vizualda: sahələri at → başlığı yaz → yoxlama rəqəmini müqayisə et.
☐ 7. Səhifəni çoxalt: sekməyə sağ klik → **Duplicate page**. Başlıq, slicer, fon hazır qalır. Köhnə vizualları sil, Səhifə 2-ni (`Kateqoriya və məhsullar`) qur. Drill-down-u yoxla (Elektronika → Telefonlar → məhsullar).
☐ 8. Eyni yolla Səhifə 3 (`Filiallar və onlayn`), Səhifə 4 (`Kampaniyalar`), Səhifə 5 (`Qaytarmalar`). Səhifə 3-də `Kanal` və `Filial` slicer-lərini əlavə et.
☐ 9. Sinxron slicer-ləri qur və **Səhifə 5-də Kanal slicer-inin olmadığını** yoxla.
☐ 10. Səhifə 6 (drill-through) və Səhifə 7 (tooltip) qur.
☐ 11. Naviqatoru əlavə et.
☐ 12. **Yoxlama turu:** filtrsiz hər səhifədə yoxlama rəqəmlərinə bax. Sonra İl = 2025 seç → Səhifə 1-də `YoY artım %` = **16,2%**, `Onlayn payı` = **40,4%**. Səhifə 4-də İl = 2025 → Black Friday `Kampaniya mənfəət effekti %` = **−84,1%**.
☐ 13. **File → Save as** → `Soyad_Ad_TexnoModa.pbix` (öz soyadın və adınla).
☐ 14. Rəqəm fərqlənirsə: **ölçünün adı, DAX kodu, vizualda nə seçildiyi və gördüyün rəqəmi** Claude-a göndər.

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Əsas səhifələr | 5 (tapşırıq: ≥ 3) |
| Köməkçi səhifələr | 1 drill-through (Məhsul detalı) + 1 tooltip (Kateqoriya) |
| Drill-down | Kateqoriya → Alt-kateqoriya → Məhsul (Səhifə 2 və 5) |
| Vizual sayı (əsas səhifələrdə) | ~25 |
| Slicer-lər | 4 (İl və Kateqoriya 5 səhifədə sinxron; Kanal 2 səhifədə; Filial 1 səhifədə) |
| Yeni ölçülər | 2 (`Gündəlik orta mənfəət`, `Kampaniya mənfəət effekti %`), cəmi 28 |

## Yeni terminlər
- **Dashboard** — bir və ya bir neçə səhifədə əsas rəqəmləri göstərən interaktiv hesabat.
- **KPI kartı (Card)** — tək bir vacib rəqəmi böyük şriftlə göstərən vizual.
- **Slicer** — istifadəçinin kliklə filtr seçdiyi vizual. **Sinxron slicer** — bir səhifədə seçiləndə digərlərində də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Kateqoriya → Alt-kateqoriya → Məhsul).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək, həmin obyektlə süzülmüş.
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Şərti formatlama (conditional formatting)** — dəyərə görə xananın rəngini/ikonunu dəyişmək.
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Constant line** — qrafikə sabit müqayisə xətti çəkmək (məs. "adi gün" səviyyəsi).

## Təqdimatda belə deyə bilərsən
> Dashboard-u rəhbərliyin suallarına görə 5 səhifəyə böldüm: ümumi baxış, kateqoriyalar, filiallar və onlayn, kampaniyalar, qaytarmalar. Kateqoriya səhifəsində Elektronikaya klikləyib telefonlara, oradan konkret smartfona enə bilirəm.
> Kampaniya səhifəsində iki bar yan-yanadır: satış effekti və mənfəət effekti. Black Friday birincidə ən uzun, ikincidə ən aşağı bardır. Bu, kampaniya haqqında əsas fikrimdir.
> Qaytarma səhifəsində kanal filtri qəsdən yoxdur: datada qaytarmanın hansı filialda olduğu yazılmayıb, ona görə yanlış rəqəm göstərməmək üçün onu çıxardım.

## Power BI-da sən nə etməlisən
☐ Yuxarıdakı "addım-addım qurma" siyahısını sıra ilə et.
☐ Hər səhifəni bitirəndə ekran şəklini saxla (təqdimat üçün).
☐ Bitəndə `.pbix`-i `Soyad_Ad_TexnoModa.pbix` adı ilə saxla (bax `POWERBI_QURMA.md`).

## Yoxlanmayanlar
- **Dashboard Power BI-da qurulmayıb**, DAX burada işə salınmayıb. Yoxlama rəqəmləri Python-dan gəlir (`scripts/03_model.py`, `scripts/04_analiz.py`).
- İki yeni ölçü (`Gündəlik orta mənfəət`, `Kampaniya mənfəət effekti %`) Python-da DAX məntiqi ilə hesablanıb, Power BI-da yoxlanmayıb.
- Legend-li bar vizualında şərti rəng (fx) Power BI versiyasından asılı olaraq işləməyə bilər — alternativ qeyd edilib.
- `Kampaniya effekti %` vizualında Legend = `Tarix[İl]` ilə hər il öz adi günü ilə müqayisə olunur (03, 5.26). Gözlənti budur, Power BI-da yoxlanmayıb.
- Məhsul detalı səhifəsində AirBeat 3-ün `Xalis satış` və `Mənfəət marjası` rəqəmi skriptdə ayrıca çap olunmayıb.
- Menyu adları (Sync slicers, Page navigator, Card (new), Constant line) Power BI-ın versiyasından asılı olaraq bir az fərqli yerdə ola bilər.
