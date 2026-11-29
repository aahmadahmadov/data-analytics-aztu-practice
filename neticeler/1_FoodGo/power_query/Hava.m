// Sorğu: Hava  |  Mənbə: Hava_2025.xlsx (gün × ay geniş cədvəl)  |  Enable load: AÇIQ
// Lazım olan sorğu: DataQovluq
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 365 sətir.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Hava_2025.xlsx"), null, true),

    // Addım 1: "Hava" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Hava", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et (Gün, Yanvar, Fevral, ... Dekabr)
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 2: Geniş cədvəli uzun et (unpivot): hər (gün, ay) bir sətir. Boş xanalar (30 Fevral və s.) özü atılır
    #"Geniş cədvəli uzun et" = Table.UnpivotOtherColumns(#"Başlıqları təyin et", {"Gün"}, "Ay", "Hava"),

    // Addım 3: Ay adını nömrəyə çevir: "Yanvar" → 1 ... "Dekabr" → 12
    #"Ay nömrəsini əlavə et" = Table.AddColumn(#"Geniş cədvəli uzun et", "Ay nömrəsi", each
        List.PositionOf({"Yanvar", "Fevral", "Mart", "Aprel", "May", "İyun", "İyul", "Avqust", "Sentyabr", "Oktyabr", "Noyabr", "Dekabr"}, [Ay]) + 1, Int64.Type),

    // Addım 4: Gün + ay nömrəsi + 2025 → Tarix
    #"Tarix sütununu əlavə et" = Table.AddColumn(#"Ay nömrəsini əlavə et", "Tarix", each #date(2025, [Ay nömrəsi], Number.From([Gün])), type date),

    // Addım 5: "Günəşli / 31°C" xanasını "/" ilə iki sütuna böl
    #"Havanı iki sütuna böl" = Table.SplitColumn(#"Tarix sütununu əlavə et", "Hava", Splitter.SplitTextByDelimiter("/"), {"Hava vəziyyəti", "Temperatur"}),

    // Addım 5: Hər iki hissədə baş/son boşluqları sil
    #"Boşluqları təmizlə" = Table.TransformColumns(#"Havanı iki sütuna böl", {{"Hava vəziyyəti", Text.Trim, type text}, {"Temperatur", Text.Trim, type text}}),

    // Addım 6: Temperaturdan "°C" sil və tam ədədə çevir: "31°C" → 31
    #"Temperaturu rəqəmə çevir" = Table.TransformColumns(#"Boşluqları təmizlə", {{"Temperatur", each Number.FromText(Text.Replace(_, "°C", ""), "en-US"), Int64.Type}}),

    // Addım 7: Lazımsız sütunları sil, yalnız Tarix, Hava vəziyyəti, Temperatur qalsın
    #"Lazımsız sütunları sil" = Table.SelectColumns(#"Temperaturu rəqəmə çevir", {"Tarix", "Hava vəziyyəti", "Temperatur"}),

    // Addım 7: Tarixə görə sırala
    #"Tarixə görə sırala" = Table.Sort(#"Lazımsız sütunları sil", {{"Tarix", Order.Ascending}})
in
    #"Tarixə görə sırala"
