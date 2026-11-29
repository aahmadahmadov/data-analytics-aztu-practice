// Sorğu: Sifarisler  |  Mənbə: Sifarisler_aylar_uzre\ qovluğu (12 Excel faylı)  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Rayon_xeritesi, Odenis_xeritesi, Legv_xeritesi
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir.
// Gözlənilən nəticə: 123 500 sətir, 15 sütun.
let
    // Addım 1: Qovluqdakı bütün faylların siyahısı
    Mənbə = Folder.Files(DataQovluq & "Sifarisler_aylar_uzre"),

    // Addım 1: Yalnız .xlsx faylları saxla (Excel-in müvəqqəti "~$" faylları xaric)
    #"Yalnız xlsx faylları" = Table.SelectRows(Mənbə, each Text.Lower([Extension]) = ".xlsx" and not Text.StartsWith([Name], "~$")),

    // Addım 1: Hər faylın "Hesabat" vərəqini aç (Data sütununda hər faylın cədvəli olur)
    #"Vərəqləri aç" = Table.AddColumn(#"Yalnız xlsx faylları", "Data", each Excel.Workbook([Content], null, true){[Item = "Hesabat", Kind = "Sheet"]}[Data]),

    // Addım 1: Hər vərəqdə "Sifariş ID" başlığına qədər olan sətirləri at (hesabat adı, dövr, boş sətir)
    #"Başlığa qədər sətirləri at" = Table.TransformColumns(#"Vərəqləri aç", {{"Data", each Table.Skip(_, each [Column1] <> "Sifariş ID")}}),

    // Addım 1: İndi 1-ci sətir başlıqdır — onu sütun adı et
    #"Başlıqları təyin et" = Table.TransformColumns(#"Başlığa qədər sətirləri at", {{"Data", each Table.PromoteHeaders(_, [PromoteAllScalars = true])}}),

    // Addım 1: İyul faylında 2 sütunun adı fərqlidir — birləşdirmədən ƏVVƏL düzəlt (digər fayllarda bu adlar yoxdur, ona görə MissingField.Ignore)
    #"İyul sütun adlarını düzəlt" = Table.TransformColumns(#"Başlıqları təyin et", {{"Data", each Table.RenameColumns(_, {{"Mebleg", "Məbləğ"}, {"Catdirilma muddeti", "Çatdırılma müddəti"}}, MissingField.Ignore)}}),

    // Addım 1: 12 cədvəli alt-alta bir cədvəldə birləşdir (124 982 sətir, 13 sütun)
    #"Faylları birləşdir" = Table.Combine(#"İyul sütun adlarını düzəlt"[Data]),

    // Addım 2: Yalnız "FG-" ilə başlayan sifariş sətirlərini saxla (altdakı CƏMİ və boş sətirlər gedir)
    #"Yalnız sifariş sətirlərini saxla" = Table.SelectRows(#"Faylları birləşdir", each [#"Sifariş ID"] <> null and Text.StartsWith(Text.From([#"Sifariş ID"]), "FG-")),

    // Addım 3: Analiz üçün lazım olmayan "Qeyd" sütununu sil
    #"Qeyd sütununu sil" = Table.RemoveColumns(#"Yalnız sifariş sətirlərini saxla", {"Qeyd"}),

    // Addım 4: Təmizlənəcək sütunları mətn tipinə çevir (bəzisində rəqəm + mətn qarışıqdır: 5 və "5 ulduz")
    #"Mətn tipinə çevir" = Table.TransformColumnTypes(#"Qeyd sütununu sil", {
        {"Sifariş ID", type text}, {"Tarix və Saat", type text}, {"Müştəri ID", type text},
        {"Restoran ID", type text}, {"Kuryer ID", type text}, {"Məbləğ", type text},
        {"Çatdırılma haqqı", type text}, {"Çatdırılma müddəti", type text},
        {"Reytinq", type text}, {"Ləğv edilib?", type text}}, "en-US"),

    // Addım 5: Tarixdə Azərbaycanca ay qısaltmasını rəqəmlə əvəz et: "9 Dek 2025 18:58" → "9.12.2025 18:58"
    #"Ay adlarını rəqəmlə əvəz et" = Table.TransformColumns(#"Mətn tipinə çevir", {{"Tarix və Saat", each
        Text.Replace(Text.Replace(Text.Replace(Text.Replace(Text.Trim(_),
            " Sen ", ".09."), " Okt ", ".10."), " Noy ", ".11."), " Dek ", ".12."), type text}}),

    // Addım 6: Mətni tarix-saata çevir. "-" varsa "2025-06-13 20:32:00" formatıdır, yoxsa "01.01.2025 17:20"
    #"Mətni tarix-saata çevir" = Table.TransformColumns(#"Ay adlarını rəqəmlə əvəz et", {{"Tarix və Saat", each
        if Text.Contains(_, "-")
        then DateTime.FromText(_, [Format = "yyyy-MM-dd HH:mm:ss", Culture = "en-US"])
        else DateTime.FromText(_, [Format = "d.M.yyyy H:mm", Culture = "en-US"]), type datetime}}),

    // Addım 7: Yalnız gün olan "Tarix" sütunu əlavə et (Tarix cədvəli və Hava ilə əlaqə üçün)
    #"Tarix sütunu əlavə et" = Table.AddColumn(#"Mətni tarix-saata çevir", "Tarix", each DateTime.Date([#"Tarix və Saat"]), type date),

    // Addım 7: Saat sütunu əlavə et (0–23) — "nə vaxt sifariş çoxdur" sualı üçün
    #"Saat sütunu əlavə et" = Table.AddColumn(#"Tarix sütunu əlavə et", "Saat", each Time.Hour([#"Tarix və Saat"]), Int64.Type),

    // Addım 8: Restoran kodunu standartlaşdır: yalnız rəqəmləri saxla, "R-" + 3 rəqəm. " r-48 " → "R-048"
    #"Restoran kodunu standartlaşdır" = Table.TransformColumns(#"Saat sütunu əlavə et", {{"Restoran ID", each "R-" & Text.PadStart(Text.Select(_, {"0".."9"}), 3, "0"), type text}}),

    // Addım 9: Kuryer kodunu eyni qayda ilə standartlaşdır: "K-" + 3 rəqəm. "k-66" → "K-066"
    #"Kuryer kodunu standartlaşdır" = Table.TransformColumns(#"Restoran kodunu standartlaşdır", {{"Kuryer ID", each "K-" & Text.PadStart(Text.Select(_, {"0".."9"}), 3, "0"), type text}}),

    // Addım 10: Rayondan "Bakı -" hissəsini (ilk "-" işarəsinə qədər) və sondakı " r." sözünü sil: "Bakı - Nəsimi r." → "Nəsimi"
    #"Rayondan Bakı sözünü sil" = Table.TransformColumns(#"Kuryer kodunu standartlaşdır", {{"Şəhər/Rayon", each Text.Trim(Text.Replace(Text.AfterDelimiter(_, "-"), " r.", "")), type text}}),

    // Addım 11: Rayon yazılışını xəritə ilə düzgün ada çevir: "NƏSİMİ" / "Nesimi" → "Nəsimi" (xəritədə olmasa xana Error olur)
    #"Rayon adlarını düzəlt" = Table.TransformColumns(#"Rayondan Bakı sözünü sil", {{"Şəhər/Rayon", each Rayon_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 12: Ödəniş üsulunu xəritə ilə 3 dəyərə sal: "KART" / "Bank kartı" → "Kart", "Apple Pay" → "Onlayn"
    #"Ödəniş üsulunu düzəlt" = Table.TransformColumns(#"Rayon adlarını düzəlt", {{"Ödəniş üsulu", each Odenis_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 13: Məbləğdən "AZN", "₼" və boşluqları sil, vergülü nöqtə et: "6,93 AZN" → "6.93"
    #"Məbləğdən valyuta işarəsini sil" = Table.TransformColumns(#"Ödəniş üsulunu düzəlt", {{"Məbləğ", each
        Text.Replace(Text.Replace(Text.Replace(Text.Replace(_, "AZN", ""), "₼", ""), " ", ""), ",", "."), type text}}),

    // Addım 14: Məbləği onluq rəqəmə çevir ("en-US" = onluq ayırıcı nöqtədir)
    #"Məbləği rəqəmə çevir" = Table.TransformColumns(#"Məbləğdən valyuta işarəsini sil", {{"Məbləğ", each Number.FromText(_, "en-US"), type number}}),

    // Addım 15: Şübhəli məbləğ bayrağı: 9999, mənfi və ya sıfır → "Bəli"
    #"Şübhəli məbləğ bayrağı" = Table.AddColumn(#"Məbləği rəqəmə çevir", "Məbləğ şübhəli", each if [Məbləğ] = 9999 or [Məbləğ] <= 0 then "Bəli" else "Xeyr", type text),

    // Addım 16: Şübhəli məbləği boş (null) et — gəlirə və orta çekə düşməsin, amma sifariş sayında qalsın
    #"Şübhəli məbləği boş et" = Table.TransformColumns(#"Şübhəli məbləğ bayrağı", {{"Məbləğ", each if _ = 9999 or _ <= 0 then null else _, type number}}),

    // Addım 17: Çatdırılma haqqını rəqəmə çevir; "yoxdur", "-", "N/A", "null" → null
    #"Çatdırılma haqqını rəqəmə çevir" = Table.TransformColumns(#"Şübhəli məbləği boş et", {{"Çatdırılma haqqı", each
        if _ = "yoxdur" or _ = "-" or _ = "N/A" or _ = "null" then null else Number.FromText(_, "en-US"), type number}}),

    // Addım 18: Müddətdə "-", "yoxdur", "N/A", "null" → null (bunlar ləğv edilmiş sifarişlərdir)
    #"Müddətdə boş mətni null et" = Table.TransformColumns(#"Çatdırılma haqqını rəqəmə çevir", {{"Çatdırılma müddəti", each
        if _ = "-" or _ = "yoxdur" or _ = "N/A" or _ = "null" then null else _, type text}}),

    // Addım 19: Müddətdən "dəq" sözünü sil: "48 dəq" → "48"
    #"Müddətdən dəq sözünü sil" = Table.TransformColumns(#"Müddətdə boş mətni null et", {{"Çatdırılma müddəti", each Text.Trim(Text.Replace(_, "dəq", "")), type text}}),

    // Addım 20: Müddəti dəqiqəyə çevir: "0:41" → 0×60 + 41 = 41, "24" → 24
    #"Müddəti dəqiqəyə çevir" = Table.TransformColumns(#"Müddətdən dəq sözünü sil", {{"Çatdırılma müddəti", each
        if _ = null then null
        else if Text.Contains(_, ":")
        then Number.From(Text.BeforeDelimiter(_, ":")) * 60 + Number.From(Text.AfterDelimiter(_, ":"))
        else Number.From(_), Int64.Type}}),

    // Addım 21: Reytinqdə "-" və "N/A" → null, qalanlardan "ulduz" sözünü sil: "5 ulduz" → "5"
    #"Reytinqdən ulduz sözünü sil" = Table.TransformColumns(#"Müddəti dəqiqəyə çevir", {{"Reytinq", each
        if _ = "-" or _ = "N/A" then null else Text.Trim(Text.Replace(_, "ulduz", "")), type text}}),

    // Addım 22: Reytinqi rəqəmə çevir
    #"Reytinqi rəqəmə çevir" = Table.TransformColumns(#"Reytinqdən ulduz sözünü sil", {{"Reytinq", each Number.FromText(_, "en-US"), Int64.Type}}),

    // Addım 23: 1–5 şkalasından kənar reytinqi (0, 10, 55) null et
    #"Şkaladan kənar reytinqi null et" = Table.TransformColumns(#"Reytinqi rəqəmə çevir", {{"Reytinq", each
        if _ = null then null else if _ < 1 or _ > 5 then null else _, Int64.Type}}),

    // Addım 24: Boş "Ləğv edilib?" → "Xeyr" (bu sətirlərin hamısında çatdırılma müddəti var = çatdırılıb)
    #"Boş ləğvi Xeyr et" = Table.ReplaceValue(#"Şkaladan kənar reytinqi null et", null, "Xeyr", Replacer.ReplaceValue, {"Ləğv edilib?"}),

    // Addım 25: Ləğv cavablarını xəritə ilə 2 dəyərə sal: "BƏLİ" / "Yes" / "1" → "Bəli"
    #"Ləğv cavablarını düzəlt" = Table.TransformColumns(#"Boş ləğvi Xeyr et", {{"Ləğv edilib?", each Legv_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 26: Təkrar sifarişləri sil (Sifariş ID üzrə) — 124 976 → 123 500
    #"Təkrarları sil" = Table.Distinct(#"Ləğv cavablarını düzəlt", {"Sifariş ID"})
in
    #"Təkrarları sil"
