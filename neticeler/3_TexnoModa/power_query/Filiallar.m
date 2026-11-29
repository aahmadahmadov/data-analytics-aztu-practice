// Sorğu: Filiallar  |  Mənbə: Filiallar.xlsx  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 6 sətir, 7 sütun.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Filiallar.xlsx"), null, true),

    // Addım 1: "Filiallar" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Filiallar", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 1: Tipləri təyin et (Açılış tarixi hələ mətndir, növbəti addımda tarixə çevrilir)
    #"Tipləri təyin et" = Table.TransformColumnTypes(#"Başlıqları təyin et", {
        {"Filial kodu", type text}, {"Filial adı", type text}, {"Şəhər", type text},
        {"Açılış tarixi", type text}, {"Sahə (m²)", type number}, {"İşçi sayı", Int64.Type}}, "en-US"),

    // Addım 2: Açılış tarixini tarixə çevir: "01.03.2019" (gün.ay.il) → 2019-03-01
    #"Açılış tarixini tarixə çevir" = Table.TransformColumns(#"Tipləri təyin et", {{"Açılış tarixi", each
        Date.FromText(_, [Format = "dd.MM.yyyy", Culture = "en-US"]), type date}}),

    // Addım 3: Onlayn mağazanın şəhəri "—" → "Onlayn"
    #"Onlayn şəhərini düzəlt" = Table.ReplaceValue(#"Açılış tarixini tarixə çevir", "—", "Onlayn", Replacer.ReplaceValue, {"Şəhər"}),

    // Addım 4: Kanal sütunu: F00 → "Onlayn", qalan 5 filial → "Fiziki"
    #"Kanal sütunu" = Table.AddColumn(#"Onlayn şəhərini düzəlt", "Kanal", each if [Filial kodu] = "F00" then "Onlayn" else "Fiziki", type text)
in
    #"Kanal sütunu"
