// Enable load: SÖNDÜR
// Sorğu: Satislar_hazirliq  |  Mənbə: "2024 Satışlar.xlsx" + "2025 Satışlar.xlsx"  |  Köməkçi sorğu
// Lazım olan sorğular: DataQovluq. İstifadə edən sorğu: Satislar.
// Bu sorğu yalnız faylları açır və təmizləyir (Addım 1–9). Ödəmə xəritəsi ilə birləşdirmə Satislar sorğusundadır —
// Power BI-ın Formula.Firewall qaydasına görə: fayl açan sorğu fayl açan başqa sorğuya istinad etməməlidir.
// "Addım N" nömrələri scripts/02_temizleme.py-dakı (SATIŞLAR bölməsi) addımlarla eynidir. Gözlənilən nəticə: 1 128 636 sətir.
let
    // Addım 1: 2024 faylını aç, "Sheet1" vərəqini seç, 1-ci sətri başlıq et
    #"2024 faylı" = Table.PromoteHeaders(
        Excel.Workbook(File.Contents(DataQovluq & "2024 Satışlar.xlsx"), null, true){[Item = "Sheet1", Kind = "Sheet"]}[Data],
        [PromoteAllScalars = true]),

    // Addım 1: 2025 faylını eyni qayda ilə aç
    #"2025 faylı" = Table.PromoteHeaders(
        Excel.Workbook(File.Contents(DataQovluq & "2025 Satışlar.xlsx"), null, true){[Item = "Sheet1", Kind = "Sheet"]}[Data],
        [PromoteAllScalars = true]),

    // Addım 1: İki ili alt-alta birləşdir (Append). Sütun adları və sırası eynidir
    #"İki ili birləşdir" = Table.Combine({#"2024 faylı", #"2025 faylı"}),

    // Addım 2: Sütun adlarını sadələşdir
    #"Sütun adlarını dəyiş" = Table.RenameColumns(#"İki ili birləşdir", {
        {"Mehsulı kodu", "Məhsul kodu"}, {"Satış Miqdar", "Miqdar"}, {"Gross_sales", "Brutto satış"}}),

    // Addım 3: Tipləri təyin et: kodlar mətn (öndəki 0 itməsin!), məbləğlər onluq ədəd, miqdar və invoys tam ədəd
    // Tarix hələ mətn qalır — növbəti addımda formatla çevrilir. "Satıcı bonus"-a toxunmuruq (sonra silinir)
    #"Tipləri təyin et" = Table.TransformColumnTypes(#"Sütun adlarını dəyiş", {
        {"Ödəmə tipi", type text}, {"Sənəd nömrəsi", type text}, {"Məhsul kodu", type text},
        {"Müştəri kodu", type text}, {"Mağaza kodu", type text}, {"Hereketin adı", type text}, {"Satış tarixi", type text},
        {"Brutto satış", type number}, {"Endirim1", type number}, {"Endirim2", type number}, {"Endirim3", type number},
        {"Endirim4", type number}, {"Endirim5", type number}, {"Endirim6", type number}, {"Maya dəyəri", type number},
        {"Miqdar", Int64.Type}, {"İnvoys nömrəsi", Int64.Type}}, "en-US"),

    // Addım 4: Tarixi mətndən tarixə çevir: "28.04.2024" (gün.ay.il). Format açıq yazılır ki, 04.05 = 4 May oxunsun, 5 Aprel yox
    #"Tarixi çevir" = Table.TransformColumns(#"Tipləri təyin et", {{"Satış tarixi", each
        Date.FromText(_, [Format = "dd.MM.yyyy", Culture = "en-US"]), type date}}),

    // Addım 5: Mağaza kodunu Magazalar sorğusundakı qayda ilə standartlaşdır: "BE-" + 3 rəqəm
    #"Mağaza kodunu standartlaşdır" = Table.TransformColumns(#"Tarixi çevir", {{"Mağaza kodu", each
        "BE-" & Text.PadStart(Text.Select(_, {"0".."9"}), 3, "0"), type text}}),

    // Addım 6: Məhsul kodunun baş/son boşluqlarını sil (Mehsullar sorğusundakı qayda)
    #"Məhsul kodunda boşluqları sil" = Table.TransformColumns(#"Mağaza kodunu standartlaşdır", {{"Məhsul kodu", Text.Trim, type text}}),

    // Addım 7: Öndəki apostrofu sil: "'DL-C17" → "DL-C17"
    #"Öndəki apostrofu sil" = Table.TransformColumns(#"Məhsul kodunda boşluqları sil", {{"Məhsul kodu", each
        if _ <> null and Text.StartsWith(_, "'") then Text.Middle(_, 1) else _, type text}}),

    // Addım 8: Öndəki "Kod:" sözünü sil: "Kod: TZXLFD-A01" → "TZXLFD-A01"
    #"Öndəki Kod sözünü sil" = Table.TransformColumns(#"Öndəki apostrofu sil", {{"Məhsul kodu", each
        if _ <> null and Text.StartsWith(_, "Kod:") then Text.Trim(Text.Middle(_, 4)) else _, type text}}),

    // Addım 9: Ödəmə tipində boşluqları sil, boş xananı "Naməlum" et
    #"Ödəmə tipini təmizlə" = Table.TransformColumns(#"Öndəki Kod sözünü sil", {{"Ödəmə tipi", each
        if _ = null or Text.Trim(_) = "" then "Naməlum" else Text.Trim(_), type text}})
in
    #"Ödəmə tipini təmizlə"
