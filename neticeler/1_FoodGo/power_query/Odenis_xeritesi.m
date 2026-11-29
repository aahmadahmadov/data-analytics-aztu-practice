// Enable load: SÖNDÜR
// Sorğu: Odenis_xeritesi  |  Köməkçi xəritə: ödəniş üsulunun hər yazılışı → 3 dəyər (Kart, Nağd, Onlayn)
// İstifadə edən sorğu: Sifarisler (Addım 12). Qərar: Apple Pay → Onlayn (səbəb 02_temizleme.md-də)
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Kart", "Kart"}, {"kart", "Kart"}, {"KART", "Kart"}, {"Bank kartı", "Kart"},
            {"Nağd", "Nağd"}, {"nağd", "Nağd"}, {"NAĞD", "Nağd"}, {"Nagd", "Nağd"},
            {"Onlayn", "Onlayn"}, {"onlayn", "Onlayn"}, {"Online", "Onlayn"}, {"Apple Pay", "Onlayn"}
        }
    )
in
    Mənbə
