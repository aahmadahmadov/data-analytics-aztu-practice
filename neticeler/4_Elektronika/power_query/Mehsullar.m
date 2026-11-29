// Sorğu: Mehsullar  |  Mənbə: Mehsullar.xlsx  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq
// "Addım N" nömrələri scripts/02_temizleme.py-dakı (MƏHSULLAR bölməsi) addımlarla eynidir. Gözlənilən nəticə: 16 303 sətir.
let
    // Addım 1: Faylı aç (başlıq istifadə etmirik — əsl başlıq 3-cü sətirdədir)
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Mehsullar.xlsx"), null, true),

    // Addım 1: "Mehsullar" vərəqini seç
    #"Vərəqi seç" = Mənbə{[Item = "Mehsullar", Kind = "Sheet"]}[Data],

    // Addım 2: "Brand" yazılan sətrə qədər hər şeyi at ("Məhsul kataloqu" başlığı və boş sətir)
    #"Başlığa qədər sətirləri at" = Table.Skip(#"Vərəqi seç", each [Column1] <> "Brand"),

    // Addım 3: İndi 1-ci sətir başlıqdır — onu sütun adı et
    #"Başlıqları təyin et" = Table.PromoteHeaders(#"Başlığa qədər sətirləri at", [PromoteAllScalars = true]),

    // Addım 4: Sütun adlarını sadələşdir
    #"Sütun adlarını dəyiş" = Table.RenameColumns(#"Başlıqları təyin et", {
        {"Brand", "Brend"}, {"Kateqoriya (ad1 / ad2 / ad3)", "Kateqoriya yolu"}, {"Mehsulı kodu", "Məhsul kodu"}}),

    // Addım 5: Kodu boş olan sətirləri sil: 63 boş sətir, sonda "Cəmi: 17173 məhsul", kodsuz "naməlum" sətri
    #"Boş və yekun sətirləri sil" = Table.SelectRows(#"Sütun adlarını dəyiş", each [#"Məhsul kodu"] <> null and Text.Trim(Text.From([#"Məhsul kodu"])) <> ""),

    // Addım 6: Bütün sütunları mətn tipinə çevir. Kod rəqəm də ola bilər: 8027785070464 → "8027785070464"
    // (rəqəm qalsa öndəki 0 itər və satışdakı mətn kodla tutmaz)
    #"Mətn tipinə çevir" = Table.TransformColumnTypes(#"Boş və yekun sətirləri sil", {
        {"Brend", type text}, {"Kateqoriya yolu", type text}, {"Məhsul kodu", type text}}, "en-US"),

    // Addım 6: Boş brend/kateqoriya xanasını (null) boş mətnə ("") çevir — sonrakı mətn funksiyaları xəta verməsin
    #"Boş xanaları boş mətn et" = Table.ReplaceValue(#"Mətn tipinə çevir", null, "", Replacer.ReplaceValue, {"Brend", "Kateqoriya yolu"}),

    // Addım 7: Kodun baş/son boşluqlarını sil: " FC8038/01" → "FC8038/01"
    #"Kodda boşluqları sil" = Table.TransformColumns(#"Boş xanaları boş mətn et", {{"Məhsul kodu", Text.Trim, type text}}),

    // Addım 8: Öndəki apostrofu sil: "'DL-C17" → "DL-C17"
    #"Öndəki apostrofu sil" = Table.TransformColumns(#"Kodda boşluqları sil", {{"Məhsul kodu", each
        if _ <> null and Text.StartsWith(_, "'") then Text.Middle(_, 1) else _, type text}}),

    // Addım 9: Öndəki "Kod:" sözünü sil və boşluğu təmizlə: "Kod: TZXLFD-A01" → "TZXLFD-A01"
    #"Öndəki Kod sözünü sil" = Table.TransformColumns(#"Öndəki apostrofu sil", {{"Məhsul kodu", each
        if _ <> null and Text.StartsWith(_, "Kod:") then Text.Trim(Text.Middle(_, 4)) else _, type text}}),

    // Addım 10: Brenddə baş/son və artıq boşluqları sil: " Samsung  " → "Samsung"
    // (mətni boşluqdan bölür, boş hissələri atır, bir boşluqla yenidən yapışdırır)
    #"Brenddə boşluqları təmizlə" = Table.TransformColumns(#"Öndəki Kod sözünü sil", {{"Brend", each
        Text.Combine(List.Select(Text.Split(_, " "), (hissə) => hissə <> ""), " "), type text}}),

    // Addım 11: Brendi BÖYÜK hərflə yaz: "Acer" / "acer" → "ACER". "en-US" vacibdir: Azərbaycan dilində "i" → "İ" olardı
    #"Brendi böyük hərflə yaz" = Table.TransformColumns(#"Brenddə boşluqları təmizlə", {{"Brend", each Text.Upper(_, "en-US"), type text}}),

    // Addım 12: Pozulmuş İ hərfini düzəlt: "Vi̇lla" (i + gizli nöqtə, simvol 775) böyüyəndə "I + nöqtə" olur → "İ"
    #"Pozulmuş İ hərfini düzəlt" = Table.TransformColumns(#"Brendi böyük hərflə yaz", {{"Brend", each
        Text.Replace(_, "I" & Character.FromNumber(775), "İ"), type text}}),

    // Addım 13: Brendsiz məhsulları bir qrupa yığ: "NOBRAND", "-", "N/A", boş ... → "Brendsiz"
    #"Brendsizləri bir qrupa yığ" = Table.TransformColumns(#"Pozulmuş İ hərfini düzəlt", {{"Brend", each
        if List.Contains({"NOBRAND", "BRENDSIZ", "-", "NO BRAND", "NO BRAND NAME", "", "N/A", "NAMƏLUM"}, _) then "Brendsiz" else _, type text}}),

    // Addım 14: Kateqoriya yolunu "/" ilə 3 səviyyəyə böl. Yalnız ilk iki "/" işarəsində bölünür,
    // ona görə "Porcelain/Ceramics" 3-cü səviyyədə bütöv qalır (UI-da: Split Column → By Delimiter → Left-most, iki dəfə)
    #"Kateqoriya yolunu böl" = Table.SplitColumn(#"Brendsizləri bir qrupa yığ", "Kateqoriya yolu",
        Splitter.SplitTextByEachDelimiter({"/", "/"}, QuoteStyle.None, false), {"Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"}),

    // Addım 15: 3-cü səviyyə yoxdursa (null), 2-ci səviyyənin adını yaz — drill-down boş qalmasın (1 məhsul: RDW1570)
    #"Boş 3-cü səviyyəni doldur" = Table.ReplaceValue(#"Kateqoriya yolunu böl",
        each [#"Kateqoriya 3"], each if [#"Kateqoriya 3"] = null then [#"Kateqoriya 2"] else [#"Kateqoriya 3"],
        Replacer.ReplaceValue, {"Kateqoriya 3"}),

    // Addım 16: Hər səviyyədə baş/son və artıq boşluqları sil: "Small Home  Appliances " → "Small Home Appliances"
    #"Kateqoriyada boşluqları təmizlə" = Table.TransformColumns(#"Boş 3-cü səviyyəni doldur", {
        {"Kateqoriya 1", each Text.Combine(List.Select(Text.Split(_, " "), (hissə) => hissə <> ""), " "), type text},
        {"Kateqoriya 2", each Text.Combine(List.Select(Text.Split(_, " "), (hissə) => hissə <> ""), " "), type text},
        {"Kateqoriya 3", each Text.Combine(List.Select(Text.Split(_, " "), (hissə) => hissə <> ""), " "), type text}}),

    // Addım 17: Kateqoriyaları BÖYÜK hərflə yaz: "Home Category" / "home category" → "HOME CATEGORY"
    #"Kateqoriyanı böyük hərflə yaz" = Table.TransformColumns(#"Kateqoriyada boşluqları təmizlə", {
        {"Kateqoriya 1", each Text.Upper(_, "en-US"), type text},
        {"Kateqoriya 2", each Text.Upper(_, "en-US"), type text},
        {"Kateqoriya 3", each Text.Upper(_, "en-US"), type text}}),

    // Addım 18: " & " işarəsini " AND " sözü ilə əvəz et: "TV & AV" → "TV AND AV" (boşluqsuz "H&C" toxunulmur)
    #"& işarəsini AND et" = Table.ReplaceValue(#"Kateqoriyanı böyük hərflə yaz", " & ", " AND ", Replacer.ReplaceText,
        {"Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"}),

    // Addım 19: Yazı səhvini düzəlt: "ENTARTAINMENT" → "ENTERTAINMENT"
    #"Entertainment yazılışını düzəlt" = Table.ReplaceValue(#"& işarəsini AND et", "ENTARTAINMENT", "ENTERTAINMENT", Replacer.ReplaceText,
        {"Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"}),

    // Addım 20: Təkrar məhsul kodlarını sil — 17 172 → 16 303. Təkrarlar bu nöqtədə tam eynidir
    #"Təkrarları sil" = Table.Distinct(#"Entertainment yazılışını düzəlt", {"Məhsul kodu"}),

    // Addım 20: Sütunları rahat sıraya qoy
    #"Sütunları sırala" = Table.ReorderColumns(#"Təkrarları sil", {"Məhsul kodu", "Brend", "Kateqoriya 1", "Kateqoriya 2", "Kateqoriya 3"})
in
    #"Sütunları sırala"
