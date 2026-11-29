// Sorğu: Satislar  |  Mənbə: Satislar_hazirliq sorğusu  |  Enable load: AÇIQ
// Lazım olan sorğular: Satislar_hazirliq, Mehsullar, Kampaniyalar
// Satış cədvəlinin 2-ci hissəsi: Addım 23–29. Bu sorğu fayl açmır, yalnız başqa sorğulara istinad edir.
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir.
// Gözlənilən nəticə: 139 014 sətir, 19 sütun. Xalis satış cəmi: 40 788 701,53 AZN.
let
    // Addım 1–22-nin nəticəsini götür (Satislar_hazirliq sorğusu)
    Mənbə = Satislar_hazirliq,

    // Addım 23: Mehsullar sorğusu ilə birləşdir (Merge Queries, Left Outer): Məhsul kodu = Kod
    #"Məhsulla birləşdir" = Table.NestedJoin(Mənbə, {"Məhsul kodu"}, Mehsullar, {"Kod"}, "Məhsul", JoinKind.LeftOuter),

    // Addım 23: Yalnız 2 köməkçi sütunu aç: Siyahı qiyməti, Kateqoriya yolu
    #"Məhsul sütunlarını aç" = Table.ExpandTableColumn(#"Məhsulla birləşdir", "Məhsul", {"Siyahı qiyməti", "Kateqoriya yolu"}, {"Siyahı qiyməti", "Kateqoriya yolu"}),

    // Addım 24: Vahid qiyməti 0 olan sətirdə siyahı qiymətini yaz
    #"Sıfır qiyməti əvəz et" = Table.ReplaceValue(#"Məhsul sütunlarını aç",
        each [Vahid qiymət],
        each if [Vahid qiymət] = 0 then [Siyahı qiyməti] else [Vahid qiymət],
        Replacer.ReplaceValue, {"Vahid qiymət"}),

    // Addım 24: Əvəzləmədən sonra tipi yenidən rəqəm et
    #"Vahid qiymət tipini təyin et" = Table.TransformColumnTypes(#"Sıfır qiyməti əvəz et", {{"Vahid qiymət", type number}, {"Siyahı qiyməti", type number}}),

    // Addım 25 (hazırlıq): Kampaniyalar cədvəlini bir dəfə yaddaşa al ki, hər sətir üçün fayl yenidən oxunmasın
    #"Kampaniyaları yaddaşa al" = Table.Buffer(Kampaniyalar),

    // Addım 25: Kampaniya açarı: tarix kampaniya günlərinə düşürsə VƏ kateqoriya yolu "Əhatə" ilə başlayırsa
    //           (və ya Əhatə = "Hamısı"), həmin kampaniyanın açarı. Yoxsa null. Kampaniyalar üst-üstə düşmür
    #"Kampaniya açarını tap" = Table.AddColumn(#"Vahid qiymət tipini təyin et", "Kampaniya açarı", each
        let
            tarix = [Tarix],
            yol = [Kateqoriya yolu],
            uygun = Table.SelectRows(#"Kampaniyaları yaddaşa al", each
                [Başlama] <= tarix and tarix <= [Bitmə] and ([Əhatə] = "Hamısı" or Text.StartsWith(yol, [Əhatə])))
        in
            if Table.IsEmpty(uygun) then null else uygun{0}[Kampaniya açarı], type text),

    // Addım 26: Köməkçi sütunları sil (onlar Mehsullar cədvəlində var)
    #"Köməkçi sütunları sil" = Table.RemoveColumns(#"Kampaniya açarını tap", {"Siyahı qiyməti", "Kateqoriya yolu"}),

    // Addım 27: Xalis satış = Miqdar × Vahid qiymət × (1 − Endirim)
    #"Xalis satış sütunu" = Table.AddColumn(#"Köməkçi sütunları sil", "Xalis satış", each [Miqdar] * [Vahid qiymət] * (1 - [Endirim]), type number),

    // Addım 28: Sətir açarı = Sifariş No + "-" + Sətir: "TM-0000008-1" (Qaytarmalar bu sütunla bağlanır)
    #"Sətir açarı sütunu" = Table.AddColumn(#"Xalis satış sütunu", "Sətir açarı", each [Sifariş No] & "-" & Text.From([Sətir]), type text),

    // Addım 29: Təkrarları sil (Sifariş No + Sətir üzrə): 140 404 → 139 014
    #"Təkrarları sil" = Table.Distinct(#"Sətir açarı sütunu", {"Sifariş No", "Sətir"})
in
    #"Təkrarları sil"
