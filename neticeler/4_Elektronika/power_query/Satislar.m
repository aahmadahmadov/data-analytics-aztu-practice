// Sorğu: Satislar  |  Mənbə: Satislar_hazirliq + Odeme_tipi_xeritesi sorğuları  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Satislar_hazirliq, Odeme_tipi_xeritesi
// Bu sorğu heç bir faylı özü açmır, yalnız iki sorğunu birləşdirir (Formula.Firewall xətası olmasın).
// "Addım N" nömrələri scripts/02_temizleme.py-dakı (SATIŞLAR bölməsi) addımlarla eynidir (Addım 10–15).
// Gözlənilən nəticə: 1 128 636 sətir, 14 sütun.
let
    // Təmizlənmiş satışı götür (Addım 1–9 Satislar_hazirliq sorğusundadır)
    Mənbə = Satislar_hazirliq,

    // Addım 10: Odeme_tipi_xeritesi ilə birləşdir (Merge Queries, Left Outer): "KREDIT" → "Kredit", "NAGD"/"POST_TERMINAL" → "Nağd"
    #"Ödəmə xəritəsi ilə birləşdir" = Table.NestedJoin(Mənbə, {"Ödəmə tipi"}, Odeme_tipi_xeritesi, {"Ödəmə tipi"}, "Ödəmə", JoinKind.LeftOuter),

    // Addım 10: Xəritədən "Ödəmə tip əsas" sütununu aç
    #"Ödəmə növünü aç" = Table.ExpandTableColumn(#"Ödəmə xəritəsi ilə birləşdir", "Ödəmə", {"Ödəmə tip əsas"}, {"Ödəmə tip əsas"}),

    // Addım 11: Xəritədə tapılmayan (boş ödəmə tipli) sətirlərə "Naməlum" yaz
    #"Tapılmayan ödəməni Naməlum et" = Table.ReplaceValue(#"Ödəmə növünü aç", null, "Naməlum", Replacer.ReplaceValue, {"Ödəmə tip əsas"}),

    // Addım 12: "Endirim" sütunu = 6 endirimin cəmi (Endirim4–6 hazırda hər yerdə 0-dır)
    #"Endirim cəmini hesabla" = Table.AddColumn(#"Tapılmayan ödəməni Naməlum et", "Endirim", each
        [Endirim1] + [Endirim2] + [Endirim3] + [Endirim4] + [Endirim5] + [Endirim6], type number),

    // Addım 13: "Xalis satış" = Brutto satış − Endirim ("Ümumi satış" ölçüsü bunun cəmidir)
    #"Xalis satışı hesabla" = Table.AddColumn(#"Endirim cəmini hesabla", "Xalis satış", each [#"Brutto satış"] - [Endirim], type number),

    // Addım 14: Qaytarma bayrağı: "Hereketin adı" = "Return" → "Bəli", "Sales" → "Xeyr" (sətirlər silinmir, mənfi qalır)
    #"Qaytarma bayrağı əlavə et" = Table.AddColumn(#"Xalis satışı hesabla", "Qaytarma?", each
        if [#"Hereketin adı"] = "Return" then "Bəli" else "Xeyr", type text),

    // Addım 15: Lazımsız sütunları sil (6 endirim artıq "Endirim"-dədir; bonus və hərəkət adı lazım deyil)
    #"Lazımsız sütunları sil" = Table.RemoveColumns(#"Qaytarma bayrağı əlavə et", {
        "Endirim1", "Endirim2", "Endirim3", "Endirim4", "Endirim5", "Endirim6", "Satıcı bonus", "Hereketin adı"})
in
    #"Lazımsız sütunları sil"
