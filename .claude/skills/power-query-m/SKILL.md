---
name: power-query-m
description: Power BI üçün sadə, yeni başlayanın başa düşəcəyi Power Query M kodu yazma qaydaları - Azərbaycanca addım adları, fayl yolu parametri, qovluqdan faylları birləşdirmə, CSV/JSON/Excel yükləmə, mətn təmizləmə, unpivot, təkrarların silinməsi. M kodu, Power Query, təmizləmə addımları yazılanda istifadə et.
---

# Power Query M — sadə qaydalar

Power Query = Power BI-ın datanı yükləyib təmizləyən hissəsi. Hər düymə basışı arxada bir **M** sətri yaradır.
`let ... in` bloku addımlar zənciridir: hər addım əvvəlkinin nəticəsini götürür.

## 1. Addım adları — Azərbaycanca və nə etdiyini desin
```m
#"Kodları standartlaşdır"   ✔
#"Təkrarları sil"           ✔
#"Changed Type1", Custom1   ✘
```
Boşluqlu ad `#"..."` içində yazılır. Hər addımın üstünə `// ` ilə 1 sətir izah yaz.

## 2. Fayl yolu — parametr ilə (refresh xətasız olsun)
Ayrıca sorğu: **Home → Manage Parameters → New**: ad `DataQovluq`, tip Text, dəyər məs. `C:\Users\Ad\Desktop\FoodGo\` (sonda `\`).
Bütün sorğular yolu belə qurur: `File.Contents(DataQovluq & "Restoranlar.xlsx")`. Kompüter dəyişəndə yalnız parametri dəyişirsən.

## 3. Yükləmə şablonları
```m
// Excel vərəqi
Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Mehsullar.xlsx"), null, true),
#"Vərəqi seç" = Mənbə{[Item="Sheet1", Kind="Sheet"]}[Data],
#"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars=true]),

// CSV (nöqtəli vergül, UTF-8)
Mənbə = Csv.Document(File.Contents(DataQovluq & "Kuryerler.csv"), [Delimiter=";", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),

// JSON (qeydlər siyahısı)
Mənbə = Json.Document(File.Contents(DataQovluq & "Qaytarmalar.json")),
#"Cədvələ çevir" = Table.FromRecords(Mənbə),

// Qovluqdakı bütün Excel faylları (məs. 12 aylıq fayl) → bir cədvəl
Mənbə = Folder.Files(DataQovluq & "Sifarisler_aylar_uzre"),
#"Yalnız xlsx" = Table.SelectRows(Mənbə, each [Extension] = ".xlsx" and not Text.StartsWith([Name], "~$")),
#"Faylları aç" = Table.AddColumn(#"Yalnız xlsx", "Data", each Table.PromoteHeaders(Excel.Workbook([Content], null, true){0}[Data], [PromoteAllScalars=true])),
#"Birləşdir" = Table.Combine(#"Faylları aç"[Data]),
```
Qeyd: fayllarda sütun adları fərqlidirsə, `Table.Combine`-dan əvvəl adları eyniləşdir — kəşfiyyat faylında yoxla.

## 4. Təmizləmə şablonları
```m
#"Boş sətirləri sil"    = Table.SelectRows(t, each [Kod] <> null and Text.Trim(Text.From([Kod])) <> ""),
#"Yuxarı sətirləri at"  = Table.Skip(t, 3),
#"Boşluqları təmizlə"   = Table.TransformColumns(t, {{"Ad", each Text.Trim(Text.Clean(_)), type text}}),
#"Böyük hərfə çevir"    = Table.TransformColumns(t, {{"Kod", Text.Upper, type text}}),
#"Hər sözü böyük hərflə"= Table.TransformColumns(t, {{"Ad", Text.Proper, type text}}),
#"Yazılışı düzəlt"      = Table.ReplaceValue(t, "Baki", "Bakı", Replacer.ReplaceText, {"Şəhər"}),
#"Sütunu böl"           = Table.SplitColumn(t, "Kateqoriya yolu", Splitter.SplitTextByDelimiter(">"), {"Kateqoriya 1","Kateqoriya 2","Kateqoriya 3"}),
#"Rəqəmlə doldur"       = Table.TransformColumns(t, {{"Kod", each Text.PadStart(Text.From(_), 6, "0"), type text}}),
#"Tipləri təyin et"     = Table.TransformColumnTypes(t, {{"Tarix", type date}, {"Məbləğ", type number}, {"Miqdar", Int64.Type}}, "en-US"),
#"Geniş cədvəli uzun et"= Table.UnpivotOtherColumns(t, {"Gün"}, "Ay", "Temperatur"),
#"Şərti sütun"          = Table.AddColumn(t, "Format", each if Text.Contains([Ad], "Ekspress") then "Ekspress" else "Standart", type text),
#"Təkrarları sil"       = Table.Distinct(t, {"Kod"}),
#"Lazımsız sütunları sil"= Table.RemoveColumns(t, {"Qeyd"}),
```
(`t` yerinə əvvəlki addımın adını yaz.)

## 5. Bilməli olduğun tələlər
- **Hərf ölçüsü**: Power Query `"ab1"` və `"AB1"`-i fərqli sayır, amma Power BI modeli əlaqədə **eyni** sayır. Ona görə `Table.Distinct`-dən **əvvəl** kodları `Text.Upper` + `Text.Trim` et, yoxsa "duplicate value" xətası çıxar.
- **Rəqəm kimi kod**: `00123` Excel-də `123` olur. Kodu mətn (`type text`) saxla və lazım olsa `Text.PadStart` ilə doldur.
- **Onluq ayırıcı / tarix formatı**: tip təyin edərkən locale ver (`"en-US"` və ya `"az-Latn-AZ"`), datadakı formata görə.
- **Köməkçi (mapping) sorğular**: sağ klik → **Enable load** söndür — modelə düşməsin.
- **Sıra**: əvvəl sətir sil → sonra tip → sonra mətn təmizlə → sonra təkrar sil.

## 6. Hər `.m` faylının forması
```m
// Sorğu: Mağazalar  |  Mənbə: Magaza_map.xlsx  |  Enable load: AÇIQ
let
    // Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Magaza_map.xlsx"), null, true),
    ...
in
    #"Son addımın adı"
```
Power BI-da: **Home → Get Data → Blank Query → Advanced Editor** → mətni yapışdır → sorğunun adını dəyiş.
