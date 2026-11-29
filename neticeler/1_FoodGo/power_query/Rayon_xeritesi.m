// Enable load: SÖNDÜR
// Sorğu: Rayon_xeritesi  |  Köməkçi xəritə: rayonun hər yazılışı → düzgün ad
// İstifadə edən sorğular: Sifarisler (Addım 11), Restoranlar (Addım 4)
// "Bakı -" və " r." əvvəlcədən silinir, ona görə burada yalnız rayon adının yazılışları var.
// Hərf ölçüsü fərqlidirsə (NƏSİMİ / Nəsimi) ayrıca sətir lazımdır — Power Query böyük/kiçik hərfi fərqli sayır.
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Binəqədi", "Binəqədi"}, {"BİNƏQƏDİ", "Binəqədi"}, {"Bineqedi", "Binəqədi"},
            {"Nərimanov", "Nərimanov"}, {"NƏRİMANOV", "Nərimanov"}, {"Nerimanov", "Nərimanov"},
            {"Nəsimi", "Nəsimi"}, {"NƏSİMİ", "Nəsimi"}, {"Nesimi", "Nəsimi"},
            {"Nizami", "Nizami"}, {"NİZAMİ", "Nizami"},
            {"Qaradağ", "Qaradağ"}, {"QARADAĞ", "Qaradağ"}, {"Qaradag", "Qaradağ"},
            {"Sabunçu", "Sabunçu"}, {"SABUNÇU", "Sabunçu"}, {"Sabuncu", "Sabunçu"},
            {"Suraxanı", "Suraxanı"}, {"SURAXANI", "Suraxanı"}, {"Suraxani", "Suraxanı"},
            {"Səbail", "Səbail"}, {"SƏBAİL", "Səbail"}, {"Sebail", "Səbail"},
            {"Xətai", "Xətai"}, {"XƏTAİ", "Xətai"}, {"Xetai", "Xətai"}, {"xətai", "Xətai"},
            {"Xəzər", "Xəzər"}, {"XƏZƏR", "Xəzər"}, {"Xezer", "Xəzər"},
            {"Yasamal", "Yasamal"}, {"YASAMAL", "Yasamal"}
        }
    )
in
    Mənbə
