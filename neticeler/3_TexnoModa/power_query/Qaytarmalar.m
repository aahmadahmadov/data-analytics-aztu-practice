// Sorğu: Qaytarmalar  |  Mənbə: Qaytarmalar.json (iç-içə JSON)  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 6 528 sətir, 9 sütun.
let
    // Addım 1: JSON faylını aç (UTF-8)
    Mənbə = Json.Document(File.Contents(DataQovluq & "Qaytarmalar.json"), 65001),

    // Addım 1: Yalnız "qaytarmalar" siyahısını götür (menbe, yaradilib, say — meta sahələrdir, lazım deyil)
    #"Qaytarmalar siyahısı" = Mənbə[qaytarmalar],

    // Addım 1: Siyahını cədvələ çevir: hər qaytarma bir sətir
    #"Cədvələ çevir" = Table.FromRecords(#"Qaytarmalar siyahısı"),

    // Addım 1: İç-içə "sifaris" sahəsini aç: {no, setir} → 2 sütun
    #"Sifariş sahəsini aç" = Table.ExpandRecordColumn(#"Cədvələ çevir", "sifaris", {"no", "setir"}, {"Sifariş No", "Sətir"}),

    // Addım 1: İç-içə "mehsul" sahəsini aç: {kod, say} → 2 sütun
    #"Məhsul sahəsini aç" = Table.ExpandRecordColumn(#"Sifariş sahəsini aç", "mehsul", {"kod", "say"}, {"Məhsul kodu", "Say"}),

    // Addım 2: Qalan sütun adlarını Azərbaycanca et
    #"Sütun adlarını dəyiş" = Table.RenameColumns(#"Məhsul sahəsini aç", {
        {"qaytarma_id", "Qaytarma ID"}, {"tarix", "Tarix"}, {"sebeb", "Səbəb"}, {"geri_odenis_azn", "Geri ödəniş"}}),

    // Addım 2: Sütunların sırasını Python-dakı kimi et
    #"Sütunları sırala" = Table.ReorderColumns(#"Sütun adlarını dəyiş", {
        "Qaytarma ID", "Sifariş No", "Sətir", "Tarix", "Məhsul kodu", "Say", "Səbəb", "Geri ödəniş"}),

    // Addım 3: Tarixdən yalnız gün hissəsini götür: "2024-01-07T10:00:00" → 2024-01-07 (saat həmişə 10:00-dır)
    #"Tarixi tarixə çevir" = Table.TransformColumns(#"Sütunları sırala", {{"Tarix", each
        Date.FromText(Text.Start(_, 10), [Format = "yyyy-MM-dd", Culture = "en-US"]), type date}}),

    // Addım 3: Qalan tipləri təyin et
    #"Tipləri təyin et" = Table.TransformColumnTypes(#"Tarixi tarixə çevir", {
        {"Qaytarma ID", type text}, {"Sifariş No", type text}, {"Sətir", Int64.Type},
        {"Məhsul kodu", type text}, {"Say", Int64.Type}, {"Səbəb", type text}, {"Geri ödəniş", type number}}, "en-US"),

    // Addım 4: Sətir açarı = Sifariş No + "-" + Sətir: "TM-0000008-1" (Satislar[Sətir açarı] ilə bağlanır)
    #"Sətir açarı sütunu" = Table.AddColumn(#"Tipləri təyin et", "Sətir açarı", each [Sifariş No] & "-" & Text.From([Sətir]), type text)
in
    #"Sətir açarı sütunu"
