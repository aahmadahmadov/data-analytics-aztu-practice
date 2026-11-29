// Sorğu: Magazalar  |  Mənbə: Magaza_map.xlsx  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Magaza_xeritesi
// "Addım N" nömrələri scripts/02_temizleme.py-dakı (MAĞAZALAR bölməsi) addımlarla eynidir. Gözlənilən nəticə: 35 sətir.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Magaza_map.xlsx"), null, true),

    // Addım 1: "Mağazalar" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Mağazalar", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 2: Kodu boş olan sətirləri sil (boş və lazımsız sətirlər)
    #"Boş sətirləri sil" = Table.SelectRows(#"Başlıqları təyin et", each [#"Mağaza kodu"] <> null and Text.Trim(Text.From([#"Mağaza kodu"])) <> ""),

    // Addım 3: Kodu mətn tipinə çevir: 305 (rəqəm) → "305"
    #"Kodu mətnə çevir" = Table.TransformColumnTypes(#"Boş sətirləri sil", {{"Mağaza kodu", type text}, {"Mağaza adı", type text}}, "en-US"),

    // Addım 4: Kodu standartlaşdır: yalnız rəqəmləri saxla, "BE-" + 3 rəqəm. "be-143", "BE - 203", "305" → "BE-143", "BE-203", "BE-305"
    #"Kodları standartlaşdır" = Table.TransformColumns(#"Kodu mətnə çevir", {{"Mağaza kodu", each "BE-" & Text.PadStart(Text.Select(_, {"0".."9"}), 3, "0"), type text}}),

    // Addım 5: Xam adı sil (düzgün ad, şəhər və format xəritədən gələcək)
    #"Xam adı sil" = Table.RemoveColumns(#"Kodları standartlaşdır", {"Mağaza adı"}),

    // Addım 6: Magaza_xeritesi ilə kod üzrə birləşdir (Merge Queries, Left Outer)
    #"Xəritə ilə birləşdir" = Table.NestedJoin(#"Xam adı sil", {"Mağaza kodu"}, Magaza_xeritesi, {"Mağaza kodu"}, "Xəritə", JoinKind.LeftOuter),

    // Addım 6: Xəritədən Mağaza adı, Şəhər, Format sütunlarını aç
    #"Ad, şəhər və formatı aç" = Table.ExpandTableColumn(#"Xəritə ilə birləşdir", "Xəritə", {"Mağaza adı", "Şəhər", "Format"}, {"Mağaza adı", "Şəhər", "Format"}),

    // Addım 7: Təkrar mağazaları sil (kod üzrə) — 39 → 35. Təkrarlar indi tam eynidir (ad xəritədən gəlir)
    #"Təkrarları sil" = Table.Distinct(#"Ad, şəhər və formatı aç", {"Mağaza kodu"})
in
    #"Təkrarları sil"
