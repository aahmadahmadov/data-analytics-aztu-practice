// Sorğu: Kampaniyalar  |  Mənbə: Kampaniyalar.xlsx  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 11 sətir, 6 sütun.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Kampaniyalar.xlsx"), null, true),

    // Addım 1: "Kampaniyalar" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Kampaniyalar", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 1: Tipləri təyin et (Başlama və Bitmə Excel-də artıq tarixdir)
    #"Tipləri təyin et" = Table.TransformColumnTypes(#"Başlıqları təyin et", {
        {"Kampaniya", type text}, {"Başlama", type date}, {"Bitmə", type date},
        {"Endirim", type text}, {"Əhatə", type text}}, "en-US"),

    // Addım 2: Endirimi paya çevir: "15%" → 0.15
    #"Endirimi paya çevir" = Table.TransformColumns(#"Tipləri təyin et", {{"Endirim", each
        Number.FromText(Text.Replace(_, "%", ""), "en-US") / 100, type number}}),

    // Addım 3: Kampaniya açarı = Ad + İl: "Black Friday 2025" (eyni ad iki ildə təkrarlanır)
    #"Kampaniya açarı sütunu" = Table.AddColumn(#"Endirimi paya çevir", "Kampaniya açarı", each
        [Kampaniya] & " " & Text.From(Date.Year([Başlama])), type text)
in
    #"Kampaniya açarı sütunu"
