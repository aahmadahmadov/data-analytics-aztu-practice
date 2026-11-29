// Enable load: SÖNDÜR
// Sorğu: Odenis_xeritesi  |  Köməkçi xəritə: ödənişin hər yazılışı → 4 qrup (Kart, Nağd, Taksit 6 ay, Taksit 12 ay)
// İstifadə edən sorğu: Satislar (Addım 14). 14 yazılış → 4 qrup
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Kart", "Kart"}, {"kart", "Kart"}, {"KART", "Kart"}, {"Bank kartı", "Kart"},
            {"Nağd", "Nağd"}, {"nağd", "Nağd"}, {"Nagd", "Nağd"},
            {"taksit 6", "Taksit 6 ay"}, {"Taksit 6 ay", "Taksit 6 ay"}, {"Taksit-6", "Taksit 6 ay"}, {"Hissə-hissə 6 ay", "Taksit 6 ay"},
            {"Taksit-12", "Taksit 12 ay"}, {"Taksit 12 ay", "Taksit 12 ay"}, {"Hissə-hissə 12 ay", "Taksit 12 ay"}
        }
    )
in
    Mənbə
