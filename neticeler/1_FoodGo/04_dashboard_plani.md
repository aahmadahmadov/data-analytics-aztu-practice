# Dashboard planı — 1_FoodGo

## Qısaca (3 cümlə)
Rəhbərliyin 5 sualı üçün **4 əsas səhifə + 1 drill-through səhifəsi + 1 tooltip səhifəsi** planlaşdırdıq (tapşırıq ən azı 3 səhifə istəyir). Hər səhifə bir suala cavab verir, slicer-lər (filtr düymələri) hər səhifədə eyni yerdədir və bir-biri ilə sinxrondur. Hər vizualın yanında Power BI-da görünməli olan **yoxlama rəqəmi** var (Python skriptindən).

## Nə üçün lazımdır?
Dashboard = avtomobilin cihaz paneli. Sürücü hər şeyi bilmək istəmir, yalnız "sürət, yanacaq, xəbərdarlıq lampası". Rəhbər də 10 saniyədə əsas rəqəmi görməli, sonra istəsə kliklə dərinə enməlidir. Plan olmadan səhifə "hər şey bir yerdə" qarışıqlığına çevrilir.

> **Diqqət:** Bu plan bu kompüterdə Power BI-da **qurulmayıb** (Linux-dur). Vizual adları və menyular Power BI Desktop-un 2024–2025 versiyalarına görə yazılıb. Rəqəmlər `scripts/04_analiz.py` və `scripts/03_model.py` çıxışındandır.

---

## 0. Hazırlıq

### 0.1. Əlavə ölçü (13-cü): Gündə orta sifariş
03-cü mərhələdəki 12 ölçü dəyişmir. Dashboard üçün **bir yeni ölçü** lazımdır. Səbəb: ildə 156 günəşli, amma 4 qarlı gün var. `[Sifariş sayı]`-nı hava üzrə müqayisə etsək, günəşli günlər sadəcə "gün çox olduğu üçün" qalib çıxar. Gündə orta isə ədalətlidir.

`_Ölçülər` cədvəlində **New measure**:
```dax
Gündə orta sifariş = DIVIDE ( [Sifariş sayı], DISTINCTCOUNT ( Sifarisler[Tarix] ) )
```
- `DISTINCTCOUNT(sütun)` — sütundakı **fərqli** dəyərləri sayır. Burada: neçə fərqli gün var.
- Nəticə: sifariş sayı ÷ gün sayı. İlin hər günü sifariş var (skriptlə yoxlanıb: 365 gün), ona görə boş gün problemi yoxdur.
- Format: `#,0.0`

| Harada | Gözlənilən rəqəm |
|---|---|
| Card, filtrsiz | **338,4** |
| `Hava[Hava vəziyyəti]` üzrə | Qarlı 497,0 · Yağışlı 448,0 · Günəşli 315,3 · Küləkli 310,0 · Buludlu 309,3 |
| `Tarix[Həftənin günü]` üzrə | B.e. 319,9 · Ç.a. 307,5 · Çər. 303,5 · C.a. 311,4 · Cümə 380,0 · Şənbə 371,2 · Bazar 375,5 |
| `Tarix[Ay]` üzrə | Yanvar 299,0 … Mart 371,8 … Dekabr 391,7 |

### 0.2. Rəng palitrası (tema)
Bir əsas rəng + boz; qırmızı yalnız "pis", yaşıl yalnız "yaxşı" üçün.

| Rol | Rəng | Hex |
|---|---|---|
| Fon (səhifə) | açıq boz | `#F3F3F3` |
| Vizual fonu | ağ | `#FFFFFF` |
| Əsas rəng (bütün barlar, xətlər) | mavi | `#2E6F9E` |
| İkinci dərəcəli | boz | `#B0B0B0` |
| Pis (gecikmə, ləğv yüksək) | qırmızı | `#C0392B` |
| Yaxşı | yaşıl | `#27864A` |
| Mətn | tünd boz | `#333333` |

☐ **View → Themes → Customize current theme** → **Name and colors** → **Color 1** = `#2E6F9E`, **Color 2** = `#B0B0B0`, **Color 3** = `#5D6D7E`, **Color 4** = `#7FB3D5`, **Color 5** = `#E67E22` → **Apply**. Tema bütün səhifələrə avtomatik tətbiq olunur.
☐ Səhifə fonu: boş yerə klik → **Format page → Canvas background → Color** = `#F3F3F3`, **Transparency** = 0%.

### 0.3. Ümumi stil qaydaları
- 3D, kölgə, qradiyent yoxdur. Grid xətləri: **Format → Gridlines → Off** (və ya açıq boz).
- Hər vizualın başlığı nəyi göstərdiyini deyir: "Rayon üzrə sifariş sayı, 2025 (ədəd)", "Chart 1" yox. **Format → General → Title → Text**.
- Bar oxu 0-dan başlayır (Power BI-da default belədir, dəyişmə).
- Kartlarda rəqəm qısaldılır: **Format → Callout value → Display units = Millions** (Gəlir üçün "2,19 mln AZN"), qalanları **Auto**.
- Kuryer vizuallarında həmişə `Kuryerler[Kuryer kodu]` (4 ad iki dəfə təkrarlanır, bax: `03_model_ve_dax.md`).

### 0.4. Səhifə şablonu (hər səhifədə eyni yerləşmə)
```
+-------------------------------------------------------------+
| BAŞLIQ (mətn qutusu)                      [naviqasiya düymələri] |
+----------+--------------------------------------------------+
| SLICER-  | KPI kartları (sol yuxarıda ən vacibi)            |
| LƏR      +--------------------------------------------------+
| (sol     | Trend / əsas vizual                              |
| sütun,   +------------------------+-------------------------+
| hər      | Bölgü (bar)            | Bölgü / Matrix          |
| səhifədə |                        |                         |
| eyni)    |                        |                         |
+----------+------------------------+-------------------------+
```

### 0.5. Slicer-lər (hər əsas səhifənin solunda, eyni sıra ilə)
**Slicer** = istifadəçinin kliklə filtr seçdiyi vizual.

| # | Slicer | Sahə | Stil | Hansı səhifələrdə |
|---|---|---|---|---|
| 1 | Ay | `Tarix[Ay]` | Dropdown, Multi-select | 1, 2, 3, 4 |
| 2 | Hava | `Hava[Hava vəziyyəti]` | Tile (düymələr) | 1, 2, 3, 4 |
| 3 | Çatdırılma rayonu | `Sifarisler[Şəhər/Rayon]` | Dropdown | 1, 2, 3, 4 |
| 4 | Nəqliyyat | `Kuryerler[Nəqliyyat]` | Tile | 3, 4 |
| 5 | Mətbəx | `Restoranlar[Mətbəx]` | Dropdown | 2 |

Slicer stili: vizualı seç → **Format → Visual → Slicer settings → Options → Style** = Dropdown və ya Tile.

---

## Səhifə 1 — Ümumi baxış

**Sual:** 2025 necə keçdi və nə vaxt sifariş çoxdur?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi (filtrsiz) |
|---|---|---|---|---|
| 6 KPI kartı (sol yuxarıdan) | **Card** (və ya yeni **Card (new)**, bir vizualda 6 ölçü) | `[Gəlir]`, `[Sifariş sayı]`, `[Orta çek]`, `[Ləğv faizi]`, `[Orta çatdırılma müddəti]`, `[Orta reytinq]` | İlin əsas rəqəmləri bir baxışda | 2,19 mln AZN · 123 500 · 18,58 AZN · 4,3% · 37,1 dəq · 4,58 |
| Aylıq gəlir və artım | **Line and clustered column chart** | X: `Tarix[Ay]`; Column y-axis: `[Gəlir]`; Line y-axis: `[MoM artım %]` | Trend + aydan aya dəyişmə | Dekabr 211 311,76 AZN; Mart +29,6%, Aprel −14,0% |
| Saat üzrə sifariş | **Clustered column chart** | X: `Sifarisler[Saat]`; Y: `[Sifariş sayı]` | Nahar və axşam zirvəsi | 20:00 = 13 637, 19:00 = 12 413 |
| Həftənin günü | **Clustered column chart** | X: `Tarix[Həftənin günü]`; Y: `[Gündə orta sifariş]` | Həftəsonu +21% | Cümə 380,0, Çər. 303,5 |

Qeydlər:
- Saat vizualında X oxu: **Format → X axis → Type = Categorical** (yoxsa Power BI saatları kəsilməz rəqəm kimi göstərir). `Sifarisler[Saat]` "Don't summarize" olmalıdır (03, bölmə 7).
- Ay oxunda Yanvar–Dekabr sırası `Sort by column` sayəsində düz olacaq (03, bölmə 2). Vizualın **⋯ → Sort axis → Ay → Sort ascending**.
- Line + column vizualında Tarix iyerarxiyası istifadə etsən, ↓ oxları ilə Rüb → Ay → Gün səviyyəsinə enmək olar (drill-down).

## Səhifə 2 — Harada: rayonlar və restoranlar

**Sual:** Sifariş və gəlir harada çoxdur, hansı restoran yaxşı/pis işləyir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| 3 KPI kartı | Card | `[Gəlir]`, `[Orta çek]`, `[Ləğv faizi]` | Kontekst | 2,19 mln AZN · 18,58 · 4,3% |
| Rayon üzrə sifariş | **Clustered bar chart**, azalan sıra | Y: `Sifarisler[Şəhər/Rayon]`; X: `[Sifariş sayı]`; Tooltip: **Rayon tooltip** səhifəsi | Ən çox sifariş verən rayonlar | Nəsimi 18 587 … Qaradağ 3 992 |
| Mətbəx → Restoran | **Clustered bar chart** + drill-down | Y: `Restoranlar[Mətbəx]`, altına `Restoranlar[Restoran adı]`; X: `[Gəlir]` | Mətbəxdən konkret restorana enmək | Suşi 493 998,86 AZN; Kofe 110 032,54 AZN |
| Top 10 restoran | **Clustered bar chart** | Y: `Restoranlar[Restoran adı]`; X: `[Gəlir]`; Filters: Top N = 10 by `[Gəlir]` | Ən yaxşı 10 restoran | Ulduz Suşi Bar 122 006,59 AZN |
| Restoran cədvəli | **Table** | `Restoranlar[Restoran adı]`, `Restoranlar[Mətbəx]`, `[Gəlir]`, `[Gəlir payı %]`, `[Orta çek]`, `[Ləğv faizi]`, `[Orta reytinq]` | Detal; başlığa klik = sıralama | Ulduz Suşi Bar 5,6%; Qala Kofe 4 700,37 AZN |

Qeydlər:
- **Top N filtri:** vizualı seç → **Filters** paneli → `Restoran adı` → **Filter type = Top N** → **Show items: Top 10** → **By value** sahəsinə `[Gəlir]` at → **Apply filter**.
- **Şərti formatlama** (cədvəldə): **Format → Cell elements** → Series = `Ləğv faizi` → **Background color = On** → fx → **Format style = Gradient**, Minimum = ağ, Maximum = `#C0392B`. Eynisini `Gəlir` üçün Maximum = `#2E6F9E` ilə et.
- **Xəritə (Map) niyə yoxdur?** Bakı rayon adları (Nəsimi, Xətai…) Bing xəritəsində bəzən səhv yerə düşür və internet tələb edir. Sıralanmış bar daha dəqiqdir. İstəsən əlavə et: `Şəhər/Rayon` → **Column tools → Data category = City**, vizual **Map**, amma nəticəni yoxla.

## Səhifə 3 — Çatdırılma və gecikmə

**Sual:** Çatdırılma niyə gecikir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| 3 KPI kartı | Card | `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | Kontekst | 37,1 dəq · 21,7% · 4,58 |
| Hava üzrə gecikmə | **Clustered bar chart**, azalan | Y: `Hava[Hava vəziyyəti]`; X: `[Gecikmə faizi]` | Ən güclü amil | Qarlı 86,5% · Yağışlı 62,3% · Küləkli 15,5% · Günəşli 6,7% · Buludlu 6,6% |
| Rayon üzrə müddət | **Clustered bar chart**, azalan | Y: `Sifarisler[Şəhər/Rayon]`; X: `[Orta çatdırılma müddəti]`; Tooltip: **Rayon tooltip** | Uzaq rayonlar | Xəzər 54,2 · Qaradağ 51,8 … Nəsimi 30,5 dəq |
| Saat üzrə müddət | **Line chart** | X: `Sifarisler[Saat]` (Categorical); Y: `[Orta çatdırılma müddəti]` | 19–20 pik | 19:00 = 41,7, 20:00 = 41,9, qalan saatlar 32,7–36,1 dəq |
| Hava × nəqliyyat | **Matrix** + şərti formatlama | Rows: `Kuryerler[Nəqliyyat]`; Columns: `Hava[Hava vəziyyəti]`; Values: `[Orta çatdırılma müddəti]` | İki amil birlikdə; küləkdə iki təkərlilər | Piyada × Qarlı 70,0; Avtomobil × Küləkli 31,3; Motosiklet × Küləkli 37,5 dəq |

Qeydlər:
- **Matrix rəngi:** **Format → Cell elements → Background color = On → fx → Gradient**: Minimum `#FFFFFF`, Maximum `#C0392B`. Uzun müddət qırmızı görünəcək.
- **Gecikmə həddi** (45 dəq) bizim fərziyyəmizdir. Səhifənin aşağısına mətn qutusu qoy: "Gecikmə = çatdırılma 45 dəqiqədən uzun (FoodGo-nun rəsmi həddi datada yoxdur)".
- Slicer-də `Yağışlı` seçəndə bütün səhifə yalnız yağışlı günləri göstərir: Xəzər bar-ı uzanır, saat xətti yuxarı qalxır. Təqdimatda bunu canlı göstər.

## Səhifə 4 — Kuryerlər

**Sual:** Hansı kuryerlər yaxşı/pis işləyir?

| Vizual | Tip | Sahələr / ölçülər | Niyə | Yoxlama rəqəmi |
|---|---|---|---|---|
| Kuryer xəritəsi | **Scatter chart** | Values: `Kuryerler[Kuryer kodu]`; X: `[Orta çatdırılma müddəti]`; Y: `[Orta reytinq]`; Legend: `Kuryerler[Nəqliyyat]` | 80 kuryer bir baxışda; K-017 tək aşağıda, piyadalar sağda | K-017: X 37,0, Y 3,96 |
| Nəqliyyat üzrə müddət | **Clustered bar chart**, azalan | Y: `Kuryerler[Nəqliyyat]`; X: `[Orta çatdırılma müddəti]` | Piyada +8 dəq | Piyada 44,2 · Moped 36,9 · Motosiklet 36,8 · Velosiped 36,8 · Avtomobil 35,8 |
| Kuryer cədvəli | **Table** + şərti formatlama | `Kuryerler[Kuryer kodu]`, `Kuryerler[Soyad Ad]`, `Kuryerler[Nəqliyyat]`, `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | Detal; sağ klik → Drill through | K-019 34,96 dəq (ən sürətli); K-070 44,64 dəq (ən yavaş) |

Qeydlər:
- **Cədvəldə ikonlar:** **Format → Cell elements** → Series = `Orta reytinq` → **Icons = On** → fx → **Format style = Rules**: `>= 4,5` yaşıl, `>= 4,2` sarı, `< 4,2` qırmızı. K-017 (3,96) qırmızı görünəcək.
- **Scatter-də etiket:** **Format → Category label = On** — hər nöqtənin yanında kuryer kodu görünür.
- Cədvəlin altında mətn: "Sağ klik → Drill through → Kuryer detalı".

## Səhifə 5 — Kuryer detalı (drill-through)

**Drill-through** = başqa səhifədəki sətrə sağ klik → bu səhifə **yalnız həmin kuryer üçün** açılır.

**Sual:** Bu kuryerin problemi nədir və nə vaxt başlayıb?

| Vizual | Tip | Sahələr / ölçülər | Yoxlama rəqəmi (K-017) |
|---|---|---|---|
| Kuryer adı | **Card** | `Kuryerler[Soyad Ad]` (First) | İsmayılova Səma |
| 4 KPI | Card | `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]`, `[Orta reytinq]` | 1 545 · 37,0 dəq · 21,6% · 3,96 |
| Aylar üzrə reytinq | **Line chart** | X: `Tarix[Ay]`; Y: `[Orta reytinq]` | Yanvar–İyul 4,44–4,73; Avqust 3,20 … Dekabr 3,15 |
| Aylar üzrə müddət | **Line chart** | X: `Tarix[Ay]`; Y: `[Orta çatdırılma müddəti]` | 32,9–42,1 dəq, Avqustda sıçrayış yoxdur |
| Hava üzrə müddət | Clustered bar | Y: `Hava[Hava vəziyyəti]`; X: `[Orta çatdırılma müddəti]` | — |

Necə qurulur:
☐ Yeni səhifə → adı `Kuryer detalı`.
☐ Səhifədə boş yerə klik → **Visualizations** panelində **Drill through** sahəsinə `Kuryerler[Kuryer kodu]` at.
☐ **Keep all filters = On** (Ay/Hava slicer seçimi də ötürülür).
☐ Power BI yuxarı solda avtomatik **geri düyməsi** (←) qoyur. Görünmürsə: **Insert → Buttons → Back**.
☐ Yoxla: Səhifə 4-də cədvəldə `K-017` sətrinə sağ klik → **Drill through → Kuryer detalı**.

## Səhifə 6 — Rayon tooltip (gizli)

**Tooltip səhifəsi** = siçanı vizualın üstünə gətirəndə açılan kiçik "pop-up" səhifə.

**Sual:** Bu rayonda vəziyyət hava üzrə necədir?

| Vizual | Tip | Sahələr / ölçülər |
|---|---|---|
| 3 kiçik kart | Card | `[Sifariş sayı]`, `[Orta çatdırılma müddəti]`, `[Gecikmə faizi]` |
| Hava üzrə gecikmə | Clustered bar | Y: `Hava[Hava vəziyyəti]`; X: `[Gecikmə faizi]` |

Necə qurulur:
☐ Yeni səhifə → adı `Rayon tooltip`.
☐ **Format page → Page information → Allow use as tooltip = On**.
☐ **Format page → Canvas settings → Type = Tooltip** (kiçik ölçü, 320×240).
☐ Vizualları yerləşdir (kiçik şrift, başlıqsız kartlar).
☐ Səhifə 2 və 3-dəki rayon bar-ını seç → **Format → General → Tooltips → Type = Report page → Page = Rayon tooltip**.
☐ Səhifə sekmesinə sağ klik → **Hide page** (istifadəçi bu səhifəni ayrıca görməsin).
☐ Yoxla: Səhifə 3-də `Xəzər` bar-ının üstünə gəl → tooltip-də orta müddət 54,2 dəq, gecikmə 68,2% görünməlidir.

---

## Naviqasiya
☐ Hər əsas səhifənin yuxarı sağına: **Insert → Buttons → Navigator → Page navigator**. Bütün görünən səhifələr üçün düymələr avtomatik yaranır (gizli tooltip və drill-through səhifələri düşmür).
☐ Düymə rəngi: **Format → Style → Fill** = `#2E6F9E` (seçilmiş səhifə), boz (`#B0B0B0`) qalanlar üçün (**State = Selected / Default**).
☐ Naviqatoru bir səhifədə düzəlt → **Ctrl+C** → digər səhifələrə **Ctrl+V** (eyni yerə yapışır).
☐ Power BI Desktop-da düyməyə basmaq üçün **Ctrl + klik** lazımdır. Publish olunanda adi klik kifayətdir.

## Sinxron slicer-lər
☐ Səhifə 1-də 3 slicer qur (Ay, Hava, Çatdırılma rayonu).
☐ Birini seç → **View → Sync slicers**. Açılan paneldə hər səhifə üçün 2 işarə var: 👁 (görünsün) və 🔄 (işləsin/sinxron olsun).
☐ Səhifə 1, 2, 3, 4 üçün **hər ikisini** işarələ. Power BI slicer-i digər səhifələrə **eyni yerdə** köçürür.
☐ Eynisini qalan iki slicer üçün et. `Nəqliyyat` slicer-ini Səhifə 3-də qur və yalnız 3, 4 üçün sinxronla. `Mətbəx` yalnız Səhifə 2-dədir, sinxron lazım deyil.

## Rəhbərlik üçün "nə etməli" qutusu
Səhifə 3-ün aşağısına mətn qutusu (**Insert → Text box**), 3 tövsiyə (rəqəmlər `05_neticeler.md`-dən):
1. Gecikmələrin 71,1%-i yağışlı/qarlı 68 günə düşür → yağış proqnozu olan günlərdə və 19:00–21:00 arası əlavə avtomobilli kuryer.
2. Piyada kuryerlər hər rayonda 7,7–8,8 dəq gec çatdırır → yaxın ünvanlar və ya velosiped.
3. K-017-nin reytinqi Avqustdan 3,16-ya düşüb, sürəti normaldır → müştəri şikayətlərini yoxla.

---

## Power BI-da addım-addım qurma (sıra ilə)
☐ 1. 03-cü mərhələ tam bitib: 12 ölçü, 4 əlaqə, Tarix cədvəli.
☐ 2. **Gündə orta sifariş** ölçüsünü əlavə et (bölmə 0.1), format `#,0.0`. Card-da 338,4 görməlisən.
☐ 3. Temanı və səhifə fonunu qur (0.2).
☐ 4. Səhifə 1-in adını dəyiş: səhifə sekmesinə iki klik → `Ümumi baxış`. Yuxarıya başlıq: **Insert → Text box** → "FoodGo — 2025 ümumi baxış".
☐ 5. Səhifə 1-in slicer-lərini sol sütuna qur (0.5).
☐ 6. Səhifə 1-in vizuallarını cədvəl üzrə qur. Hər vizualda: sahələri at → başlığı yaz → yoxlama rəqəmini müqayisə et.
☐ 7. Səhifəni çoxalt: sekmeyə sağ klik → **Duplicate page**. Bu yolla başlıq, slicer, fon hazır qalır. Köhnə vizualları sil, Səhifə 2-ni qur. Səhifə 3 və 4 üçün təkrarla.
☐ 8. Sinxron slicer-ləri yoxla (View → Sync slicers).
☐ 9. Səhifə 5 (drill-through) və Səhifə 6 (tooltip) qur.
☐ 10. Naviqatoru əlavə et.
☐ 11. **Yoxlama turu:** filtrsiz hər səhifədə yoxlama rəqəmlərinə bax. Sonra Hava slicer-ində `Yağışlı` seç → Səhifə 3-də KPI kartında orta müddət **50,2 dəq**, gecikmə **62,3%** olmalıdır.
☐ 12. Rəqəm fərqlənirsə: **ölçünün adı, vizualda nə seçildiyi və gördüyün rəqəmi** Claude-a göndər.

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Əsas səhifələr | 4 (tapşırıq: ≥ 3) |
| Köməkçi səhifələr | 1 drill-through + 1 tooltip |
| Vizual sayı (əsas səhifələrdə) | ~20 |
| Slicer-lər | 5 (3-ü 4 səhifədə sinxron) |
| Yeni ölçü | 1 (`Gündə orta sifariş`), cəmi 13 |

## Yeni terminlər
- **Dashboard** — bir və ya bir neçə səhifədə əsas rəqəmləri göstərən interaktiv hesabat.
- **KPI kartı (Card)** — tək bir vacib rəqəmi böyük şriftlə göstərən vizual.
- **Slicer** — istifadəçinin kliklə filtr seçdiyi vizual. **Sinxron slicer** — bir səhifədə seçiləndə digərlərində də eyni seçim olur.
- **Drill-down** — eyni vizualda iyerarxiya üzrə aşağı enmək (Mətbəx → Restoran).
- **Drill-through** — sağ kliklə ayrıca detal səhifəsinə keçmək, həmin obyektlə süzülmüş.
- **Tooltip səhifəsi** — siçanı vizualın üstünə gətirəndə açılan kiçik səhifə.
- **Şərti formatlama (conditional formatting)** — dəyərə görə xananın rəngini/ikonunu dəyişmək.
- **Top N filtri** — yalnız ən böyük N dəyəri göstərmək.
- **Scatter chart** — hər obyekt bir nöqtə, iki ölçü (X və Y) bir yerdə.

## Təqdimatda belə deyə bilərsən
> Dashboard-u rəhbərliyin suallarına görə 4 səhifəyə böldüm: ümumi baxış, harada, niyə gecikir və kuryerlər. Hər səhifədə solda eyni filtrlər var. Məsələn, "Yağışlı" seçəndə bütün səhifələr yalnız yağışlı günləri göstərir.
> Kuryer cədvəlində K-017-yə sağ klikləyib onun detal səhifəsinə keçirəm: burada görünür ki, reytinqi Avqustda birdən düşüb, sürəti isə dəyişməyib.

## Power BI-da sən nə etməlisən
☐ Yuxarıdakı "addım-addım qurma" siyahısını sıra ilə et.
☐ Hər səhifəni bitirəndə ekran şəklini saxla (təqdimat üçün).
☐ Bitəndə `.pbix`-i **File → Save as** ilə `Soyad_Ad_FoodGo.pbix` adı ilə saxla (bax `POWERBI_QURMA.md`).

## Yoxlanmayanlar
- **Dashboard Power BI-da qurulmayıb**, DAX burada işə salınmayıb. Yoxlama rəqəmləri Python-dan gəlir (`scripts/04_analiz.py`, `scripts/03_model.py`).
- `Gündə orta sifariş` ölçüsünün `DISTINCTCOUNT(Sifarisler[Tarix])` ilə Python-dakı `nunique` eyni nəticə verməlidir; Power BI-da yoxlanmayıb.
- Menyu adları (Sync slicers, Page navigator, Card (new)) Power BI-ın versiyasından asılı olaraq bir az fərqli yerdə ola bilər.
- Map vizualının Bakı rayonlarını düzgün tapıb-tapmayacağı yoxlanmayıb, ona görə planda yoxdur.
