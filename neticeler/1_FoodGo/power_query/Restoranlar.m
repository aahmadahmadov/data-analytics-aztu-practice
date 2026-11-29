// Sorğu: Restoranlar  |  Mənbə: Restoranlar.xlsx  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Metbex_xeritesi, Rayon_xeritesi
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 61 sətir.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Restoranlar.xlsx"), null, true),

    // Addım 1: "Restoranlar" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Restoranlar", Kind = "Sheet"]}[Data],

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Vərəqi seç", [PromoteAllScalars = true]),

    // Addım 1: Bütün sütunları mətn tipinə çevir (tarix sonra ayrıca çevriləcək)
    #"Mətn tipinə çevir" = Table.TransformColumnTypes(#"Başlıqları təyin et", {
        {"Restoran ID", type text}, {"Restoran adı", type text}, {"Mətbəx", type text},
        {"Rayon", type text}, {"Açılış tarixi", type text}, {"Qiymət səviyyəsi", type text}}),

    // Addım 2: Baş/son boşluqları sil: "  Nizami" → "Nizami", "Nar Pizza   " → "Nar Pizza"
    #"Boşluqları təmizlə" = Table.TransformColumns(#"Mətn tipinə çevir", {
        {"Restoran adı", Text.Trim, type text}, {"Mətbəx", Text.Trim, type text}, {"Rayon", Text.Trim, type text}}),

    // Addım 3: Mətbəxi xəritə ilə düzəlt: "Sushi" → "Suşi", "Desert" → "Şirniyyat"
    #"Mətbəxi düzəlt" = Table.TransformColumns(#"Boşluqları təmizlə", {{"Mətbəx", each Metbex_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 4: Rayonu xəritə ilə düzəlt (sifarişlərdəki ilə eyni xəritə): "XƏTAİ" → "Xətai"
    #"Rayonu düzəlt" = Table.TransformColumns(#"Mətbəxi düzəlt", {{"Rayon", each Rayon_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 5: Açılış tarixini tarixə çevir: "18.04.2024" (gün.ay.il)
    #"Açılış tarixini tarixə çevir" = Table.TransformColumns(#"Rayonu düzəlt", {{"Açılış tarixi", each Date.FromText(_, [Format = "dd.MM.yyyy", Culture = "en-US"]), type date}}),

    // Addım 6: Təkrar restoranları sil (Restoran ID üzrə) — 63 → 61
    #"Təkrarları sil" = Table.Distinct(#"Açılış tarixini tarixə çevir", {"Restoran ID"})
in
    #"Təkrarları sil"
