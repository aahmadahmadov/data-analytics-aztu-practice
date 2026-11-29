---
name: dax-measures
description: Power BI-da ulduz sxemi, Tarix cədvəli (DAX ilə, Azərbaycanca ay adları) və yeni başlayan üçün izahlı DAX ölçü şablonları - cəm, say, orta çek, faiz, YoY, MoM, MTD/YTD, pay %, Top N, format qaydaları. DAX, measure, ölçü, Tarix cədvəli, star schema deyiləndə istifadə et.
---

# DAX ölçüləri — sadə qaydalar

**Ölçü (measure)** = hesabatda filtrə görə yenidən hesablanan düstur (məs. seçilmiş ayın satışı).
**Hesablanmış sütun** = hər sətirdə bir dəfə hesablanıb saxlanan dəyər. Tapşırıqlar ölçü istəyir.

## 1. Ulduz sxemi
- Ortada **fakt cədvəli** (hər əməliyyat bir sətir: Satış, Sifarişlər).
- Ətrafında **ölçü cədvəlləri** (hər obyekt bir dəfə: Mağazalar, Məhsullar, Tarix, Kuryerlər).
- Əlaqə: ölçü cədvəlinin unikal açarı → faktdakı eyni sütun. **1:\***, **Single** istiqamət. Many-to-many yox.
- Model görünüşündə: ölçü cədvəlini yuxarıya, faktı aşağıya qoy — "ulduz" görünsün.

## 2. Tarix cədvəli (Modeling → New Table)
```dax
Tarix =
VAR IlkTarix = DATE ( YEAR ( MIN ( Satış[Tarix] ) ), 1, 1 )
VAR SonTarix = DATE ( YEAR ( MAX ( Satış[Tarix] ) ), 12, 31 )
RETURN
ADDCOLUMNS (
    CALENDAR ( IlkTarix, SonTarix ),
    "İl", YEAR ( [Date] ),
    "Rüb", "Q" & QUARTER ( [Date] ),
    "Ay nömrəsi", MONTH ( [Date] ),
    "Ay", SWITCH ( MONTH ( [Date] ),
        1, "Yanvar", 2, "Fevral", 3, "Mart", 4, "Aprel", 5, "May", 6, "İyun",
        7, "İyul", 8, "Avqust", 9, "Sentyabr", 10, "Oktyabr", 11, "Noyabr", 12, "Dekabr" ),
    "İl-Ay", FORMAT ( [Date], "YYYY-MM" ),
    "Həftənin günü nömrəsi", WEEKDAY ( [Date], 2 ),
    "Həftənin günü", SWITCH ( WEEKDAY ( [Date], 2 ),
        1, "B.e.", 2, "Ç.a.", 3, "Çər.", 4, "C.a.", 5, "Cümə", 6, "Şənbə", 7, "Bazar" ),
    "Həftəsonu", IF ( WEEKDAY ( [Date], 2 ) >= 6, "Həftəsonu", "İş günü" )
)
```
Sonra: `Ay` sütunu → **Sort by Column → Ay nömrəsi** (eyni şey Həftənin günü üçün). Cədvəl → **Mark as Date Table** → `Date`. Əlaqə: `Tarix[Date]` → `Satış[Tarix]`.

## 3. `_Ölçülər` cədvəli
**Home → Enter Data** → boş cədvəl, ad `_Ölçülər` → Load. Bütün ölçüləri bu cədvəldə yarat (Measure tools → Home table).

## 4. Ölçü şablonları
```dax
Ümumi satış = SUM ( Satış[Məbləğ] )                                  -- format: #,0 "AZN"
Satılan miqdar = SUM ( Satış[Miqdar] )                               -- #,0
Əməliyyat sayı = COUNTROWS ( Satış )                                  -- #,0
Orta çek = DIVIDE ( [Ümumi satış], [Əməliyyat sayı] )                 -- #,0.00 "AZN"
Ləğv faizi = DIVIDE ( CALCULATE ( [Əməliyyat sayı], Satış[Status] = "Ləğv" ), [Əməliyyat sayı] )   -- 0.0%

Keçən ilin satışı = CALCULATE ( [Ümumi satış], SAMEPERIODLASTYEAR ( Tarix[Date] ) )
YoY artım % =
VAR BuIl = [Ümumi satış]
VAR KecenIl = [Keçən ilin satışı]
RETURN DIVIDE ( BuIl - KecenIl, KecenIl )                              -- 0.0%

Keçən ayın satışı = CALCULATE ( [Ümumi satış], DATEADD ( Tarix[Date], -1, MONTH ) )
MoM artım % = DIVIDE ( [Ümumi satış] - [Keçən ayın satışı], [Keçən ayın satışı] )

Satış MTD = TOTALMTD ( [Ümumi satış], Tarix[Date] )
Satış YTD = TOTALYTD ( [Ümumi satış], Tarix[Date] )

Pay % = DIVIDE ( [Ümumi satış], CALCULATE ( [Ümumi satış], ALLSELECTED ( Mağazalar ) ) )

Məhsul reytinqi = RANKX ( ALL ( Məhsullar[Məhsul adı] ), [Ümumi satış] )
Top 10 məhsulun satışı = CALCULATE ( [Ümumi satış], TOPN ( 10, ALL ( Məhsullar[Məhsul adı] ), [Ümumi satış] ) )
3 aylıq hərəkətli orta = AVERAGEX ( DATESINPERIOD ( Tarix[Date], MAX ( Tarix[Date] ), -3, MONTH ), [Ümumi satış] )
```
Cədvəl və sütun adlarını layihənin real adları ilə əvəz et.

## 5. Funksiyalar bir cümlə ilə (izah faylına da köçür)
- `SUM` — sütunu toplayır. `COUNTROWS` — sətirləri sayır.
- `DIVIDE(a, b)` — `a/b`, amma `b = 0` olanda xəta əvəzinə boş qaytarır.
- `CALCULATE(ölçü, filtr)` — ölçünü başqa filtrlə hesablayır. DAX-ın ən vacib funksiyası.
- `ALL(...)` — o cədvəldəki/sütundakı filtrləri ləğv edir ("hamısı"). `ALLSELECTED` — yalnız slicer-də seçilənləri saxlayır.
- `SAMEPERIODLASTYEAR` — eyni dövrü bir il əvvələ çəkir. `DATEADD` — istənilən qədər geri/irəli çəkir.
- `TOTALMTD / TOTALYTD` — ayın / ilin əvvəlindən bu günə qədər cəm.
- `RANKX` — sıralama nömrəsi verir. `TOPN` — ən yaxşı N-i seçir.
- `VAR ... RETURN` — aralıq nəticəyə ad verib sonra istifadə etmək (oxunaqlı və sürətli).

## 6. Format qaydaları
- Pul: `#,0 "AZN"` və ya `#,0.00 "AZN"` · Faiz: `0.0%` · Say: `#,0`
- Hər bölmədə `DIVIDE`. Ən azı bir ölçüdə `VAR / RETURN`.
- Faktdakı açar və texniki sütunları gizlət (sağ klik → Hide in report view).
