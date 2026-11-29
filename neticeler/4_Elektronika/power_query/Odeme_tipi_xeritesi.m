// Enable load: SÖNDÜR
// Sorğu: Odeme_tipi_xeritesi  |  Mənbə: Odeme tipi map.xlsx  |  Köməkçi xəritə: ödəmə kodu → ödəmə növü
// İstifadə edən sorğu: Satislar (Addım 10). Gözlənilən nəticə: 3 sətir.
// "Addım N" nömrələri scripts/02_temizleme.py-dakı (ÖDƏMƏ TİPİ XƏRİTƏSİ bölməsi) addımlarla eynidir.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Odeme tipi map.xlsx"), null, true),

    // Addım 1: "Sheet1" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Sheet1", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 2: Hər iki sütunda baş/son boşluqları sil: "NAGD " → "NAGD" (yoxsa bütün nağd satışlar tapılmaz)
    #"Boşluqları təmizlə" = Table.TransformColumns(#"Başlıqları təyin et", {
        {"Ödəmə tipi", Text.Trim, type text}, {"Ödəmə tip əsas", Text.Trim, type text}}),

    // Addım 3: Yazı səhvini düzəlt: "Nəğd" → "Nağd"
    #"Nəğd yazılışını düzəlt" = Table.ReplaceValue(#"Boşluqları təmizlə", "Nəğd", "Nağd", Replacer.ReplaceValue, {"Ödəmə tip əsas"})
in
    #"Nəğd yazılışını düzəlt"
