// Sorğu: Mehsullar  |  Mənbə: Mehsullar.xlsx (2 vərəq: Elektronika, Geyim və Aksesuar)  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Brend_xeritesi
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 146 sətir, 10 sütun.
let
    // Addım 1: Faylı aç
    Mənbə = Excel.Workbook(File.Contents(DataQovluq & "Mehsullar.xlsx"), null, true),

    // Addım 1: "Elektronika" vərəqini seç və 1-ci sətri başlıq et (64 sətir)
    #"Elektronika vərəqi" = Table.PromoteHeaders(Mənbə{[Item = "Elektronika", Kind = "Sheet"]}[Data], [PromoteAllScalars = true]),

    // Addım 1: "Geyim və Aksesuar" vərəqini seç və 1-ci sətri başlıq et (82 sətir)
    #"Geyim və Aksesuar vərəqi" = Table.PromoteHeaders(Mənbə{[Item = "Geyim və Aksesuar", Kind = "Sheet"]}[Data], [PromoteAllScalars = true]),

    // Addım 1: İki vərəqi alt-alta birləşdir (Append Queries). Sütun adları eynidir: 64 + 82 = 146
    #"Vərəqləri birləşdir" = Table.Combine({#"Elektronika vərəqi", #"Geyim və Aksesuar vərəqi"}),

    // Addım 2: Kodu boş olan sətirləri sil (Excel-də boş qalmış sətirlər olsa). Gözlənilən: 146 → 146
    #"Boş sətirləri sil" = Table.SelectRows(#"Vərəqləri birləşdir", each [Kod] <> null and [Kod] <> ""),

    // Addım 2: Mətn və rəqəm sütunlarının tipini təyin et (Maya dəyəri ayrıca, növbəti addımda)
    #"Tipləri təyin et" = Table.TransformColumnTypes(#"Boş sətirləri sil", {
        {"Kod", type text}, {"Məhsul adı", type text}, {"Kateqoriya yolu", type text},
        {"Brend", type text}, {"Siyahı qiyməti", type number}}, "en-US"),

    // Addım 3: Maya dəyərini rəqəmə çevir: "19.13 AZN" (mətn) → 19.13. Rəqəm olan xanalar olduğu kimi qalır
    #"Maya dəyərini rəqəmə çevir" = Table.TransformColumns(#"Tipləri təyin et", {{"Maya dəyəri", each
        if _ is number then _ else Number.FromText(Text.Trim(Text.Replace(_, "AZN", "")), "en-US"), type number}}),

    // Addım 4: Brenddə baş/son boşluqları sil: "  Orbix" → "Orbix" (27 → 24 yazılış)
    #"Brend boşluqlarını sil" = Table.TransformColumns(#"Maya dəyərini rəqəmə çevir", {{"Brend", Text.Trim, type text}}),

    // Addım 5: Brendi xəritə ilə düzgün yazılışa sal: "NOVEX" → "Novex", "MODA LİNE" → "Moda Line" (24 → 16)
    #"Brendi düzəlt" = Table.TransformColumns(#"Brend boşluqlarını sil", {{"Brend", each Brend_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 6: Kateqoriya = yolun 1-ci hissəsi: "Elektronika > Telefonlar > Smartfon" → "Elektronika"
    #"Kateqoriya sütunu" = Table.AddColumn(#"Brendi düzəlt", "Kateqoriya", each Text.Split([Kateqoriya yolu], " > "){0}, type text),

    // Addım 6: Alt-kateqoriya = yolun 2-ci hissəsi: → "Telefonlar"
    #"Alt-kateqoriya sütunu" = Table.AddColumn(#"Kateqoriya sütunu", "Alt-kateqoriya", each Text.Split([Kateqoriya yolu], " > "){1}, type text),

    // Addım 6: Növ = yolun SONUNCU hissəsi: → "Smartfon". 2 səviyyəli yolda ("Aksesuar > Saat") Növ = Alt-kateqoriya = "Saat"
    #"Növ sütunu" = Table.AddColumn(#"Alt-kateqoriya sütunu", "Növ", each List.Last(Text.Split([Kateqoriya yolu], " > ")), type text),

    // Addım 7: Vizual üçün unikal ad: "Denimo Cins şalvar Air (TM-0079)" — eyni adlı məhsullar birləşməsin
    #"Unikal ad sütunu" = Table.AddColumn(#"Növ sütunu", "Məhsul (kod)", each [Məhsul adı] & " (" & [Kod] & ")", type text),

    // Addım 8: Təkrar kodları sil (yoxlama: 146 → 146)
    #"Təkrarları sil" = Table.Distinct(#"Unikal ad sütunu", {"Kod"})
in
    #"Təkrarları sil"
