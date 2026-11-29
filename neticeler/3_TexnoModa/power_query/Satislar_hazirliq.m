// Enable load: SÖNDÜR
// Sorğu: Satislar_hazirliq  |  Mənbə: Satislar_2024_2025.csv (vergüllə ayrılıb, UTF-8)  |  Köməkçi sorğu
// Lazım olan sorğular: DataQovluq, Filial_xeritesi, Odenis_xeritesi
// Satış cədvəlinin 1-ci hissəsi: faylı açır və Addım 1–22-ni edir. 2-ci hissə Satislar sorğusundadır.
// Niyə iki hissə: bir sorğu həm faylı açıb, həm də başqa fayl açan sorğuya (Mehsullar) istinad etsə,
// Power BI "Formula.Firewall" xətası verir. Bölmək bunun standart həllidir.
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 140 404 sətir (təkrarlar hələ var).
let
    // Addım 1: CSV faylını aç: ayırıcı vergül, kodlaşma UTF-8 (65001). Hər şey mətn kimi gəlir
    Mənbə = Csv.Document(File.Contents(DataQovluq & "Satislar_2024_2025.csv"), [Delimiter = ",", Columns = 11, Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(Mənbə, [PromoteAllScalars = true]),

    // Addım 2: Sətir nömrəsini tam ədədə çevir: "1" → 1
    #"Sətir nömrəsini rəqəmə çevir" = Table.TransformColumnTypes(#"Başlıqları təyin et", {{"Sətir", Int64.Type}}, "en-US"),

    // Addım 3: Tarixi tarixə çevir. "-" varsa ISO ("2024-01-01"), yoxsa Excel seriya nömrəsi ("45292" → 2024-01-01)
    #"Tarixi tarixə çevir" = Table.TransformColumns(#"Sətir nömrəsini rəqəmə çevir", {{"Tarix", each
        if Text.Contains(_, "-")
        then Date.FromText(_, [Format = "yyyy-MM-dd", Culture = "en-US"])
        else Date.From(Number.FromText(_, "en-US")), type date}}),

    // Addım 4: Miqdardan "ədəd" sözünü sil: "2 ədəd" → "2"
    #"Miqdardan ədəd sözünü sil" = Table.TransformColumns(#"Tarixi tarixə çevir", {{"Miqdar", each Text.Trim(Text.Replace(_, "ədəd", "")), type text}}),

    // Addım 5: Miqdarı tam ədədə çevir: "1.0" → 1
    #"Miqdarı rəqəmə çevir" = Table.TransformColumns(#"Miqdardan ədəd sözünü sil", {{"Miqdar", each Int64.From(Number.FromText(_, "en-US")), Int64.Type}}),

    // Addım 6: Mənfi miqdar bayrağı: mənfi olan sətrə "Bəli" yaz (sətir silinmir)
    #"Mənfi miqdar bayrağı" = Table.AddColumn(#"Miqdarı rəqəmə çevir", "Miqdar mənfi idi", each if [Miqdar] < 0 then "Bəli" else "Xeyr", type text),

    // Addım 7: Miqdarı mütləq qiymətə çevir: -1 → 1
    #"Miqdarı müsbət et" = Table.TransformColumns(#"Mənfi miqdar bayrağı", {{"Miqdar", Number.Abs, Int64.Type}}),

    // Addım 8: Vahid qiyməti onluq rəqəmə çevir: "189.99" → 189.99 (nöqtə onluq ayırıcıdır → en-US)
    #"Vahid qiyməti rəqəmə çevir" = Table.TransformColumns(#"Miqdarı müsbət et", {{"Vahid qiymət", each Number.FromText(_, "en-US"), type number}}),

    // Addım 9: Endirimi paya çevir: "10%" / "0.10" / "10" → 0.10; boş və "yoxdur" → 0
    //          Qayda: "%" varsa və ya rəqəm ≥ 1-dirsə, faizdir → 100-ə böl. Yoxsa artıq paydır
    #"Endirimi paya çevir" = Table.TransformColumns(#"Vahid qiyməti rəqəmə çevir", {{"Endirim", each
        let
            metn = Text.Trim(_),
            reqem = if metn = "" or metn = "yoxdur" then 0 else Number.FromText(Text.Replace(metn, "%", ""), "en-US")
        in
            if Text.Contains(metn, "%") or reqem >= 1 then reqem / 100 else reqem, type number}}),

    // Addım 10: Məhsul kodunu standartlaşdır: yalnız rəqəmləri saxla, "TM-" + 4 rəqəm. " tm-54 " → "TM-0054" (730 → 146)
    #"Məhsul kodunu standartlaşdır" = Table.TransformColumns(#"Endirimi paya çevir", {{"Məhsul kodu", each
        "TM-" & Text.PadStart(Text.Select(_, {"0".."9"}), 4, "0"), type text}}),

    // Addım 11: Filial adında baş/son boşluqları sil: "28 Mall " → "28 Mall" (22 → 21 yazılış)
    #"Filial boşluqlarını sil" = Table.TransformColumns(#"Məhsul kodunu standartlaşdır", {{"Filial", Text.Trim, type text}}),

    // Addım 12: Onlayn alt-kanal: yalnız "Website" və "Mobil tətbiq" yazılanda doldurulur, qalanında boş (null)
    #"Onlayn alt-kanal sütunu" = Table.AddColumn(#"Filial boşluqlarını sil", "Onlayn alt-kanal", each
        if [Filial] = "Website" or [Filial] = "Mobil tətbiq" then [Filial] else null, type text),

    // Addım 13: Filial yazılışını xəritə ilə koda çevir: "28MALL" → "F02", "Website" → "F00"
    #"Filial kodunu tap" = Table.TransformColumns(#"Onlayn alt-kanal sütunu", {{"Filial", each Filial_xeritesi{[Yazılış = _]}[Filial kodu], type text}}),

    // Addım 13: Sütunun adını "Filial kodu" et
    #"Filial sütununu adlandır" = Table.RenameColumns(#"Filial kodunu tap", {{"Filial", "Filial kodu"}}),

    // Addım 14: Ödənişi xəritə ilə 4 qrupa sal: "KART" / "Bank kartı" → "Kart", "Hissə-hissə 6 ay" → "Taksit 6 ay"
    #"Ödənişi düzəlt" = Table.TransformColumns(#"Filial sütununu adlandır", {{"Ödəniş", each Odenis_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 15: Boş çatdırılma → "Mağazada" (boşlar dəqiq fiziki filial sətirləridir)
    #"Boş çatdırılmanı Mağazada et" = Table.ReplaceValue(#"Ödənişi düzəlt", "", "Mağazada", Replacer.ReplaceValue, {"Çatdırılma"}),

    // Addım 16: Müştəri sütununu "|" ilə 3 sütuna böl: "Əhmədov Həsən | K | 61" → Ad, Cins, Yaş. "Qonaq"-da Cins və Yaş null olur
    #"Müştəri sütununu böl" = Table.SplitColumn(#"Boş çatdırılmanı Mağazada et", "Müştəri (Ad | Cins | Yaş)",
        Splitter.SplitTextByDelimiter("|", QuoteStyle.None), {"Müştəri adı", "Cins", "Yaş"}),

    // Addım 17: Hər 3 sütunda baş/son boşluqları sil: "  Zeynalova Fidan " → "Zeynalova Fidan"
    #"Müştəri boşluqlarını sil" = Table.TransformColumns(#"Müştəri sütununu böl", {
        {"Müştəri adı", Text.Trim, type text}, {"Cins", Text.Trim, type text}, {"Yaş", Text.Trim, type text}}),

    // Addım 18: Addakı gizli nöqtə simvolunu (U+0307) sil: "i̇smayılov" → "ismayılov"
    #"Gizli nöqtəni sil" = Table.TransformColumns(#"Müştəri boşluqlarını sil", {{"Müştəri adı", each Text.Replace(_, "#(0307)", ""), type text}}),

    // Addım 19: Adı Azərbaycan qaydası ilə "hər söz böyük hərflə" yaz: "QASIMOV SƏBUHİ" → "Qasımov Səbuhi"
    //           "az-Latn-AZ" mədəniyyəti I → ı, İ → i çevirir (adi Text.Proper bunu bilmir)
    #"Adı düzəlt" = Table.TransformColumns(#"Gizli nöqtəni sil", {{"Müştəri adı", each Text.Proper(Text.Lower(_, "az-Latn-AZ"), "az-Latn-AZ"), type text}}),

    // Addım 20: Cins: "K" → "Kişi", "Q" → "Qadın", boş (Qonaq) → "Naməlum"
    #"Cinsi tam yaz" = Table.TransformColumns(#"Adı düzəlt", {{"Cins", each
        if _ = "K" then "Kişi" else if _ = "Q" then "Qadın" else "Naməlum", type text}}),

    // Addım 21: Yaşı tam ədədə çevir; boş yaş boş (null) qalır, doldurulmur
    #"Yaşı rəqəmə çevir" = Table.TransformColumns(#"Cinsi tam yaz", {{"Yaş", each
        if _ = null or _ = "" then null else Int64.From(Number.FromText(_, "en-US")), Int64.Type}}),

    // Addım 22: Yaş qrupu: 17-24, 25-34, 35-44, 45-54, 55+; yaş boşdursa "Naməlum"
    #"Yaş qrupu sütunu" = Table.AddColumn(#"Yaşı rəqəmə çevir", "Yaş qrupu", each
        if [Yaş] = null then "Naməlum"
        else if [Yaş] < 25 then "17-24"
        else if [Yaş] < 35 then "25-34"
        else if [Yaş] < 45 then "35-44"
        else if [Yaş] < 55 then "45-54"
        else "55+", type text)
in
    #"Yaş qrupu sütunu"
