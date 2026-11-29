// Enable load: SÖNDÜR
// Sorğu: Filial_xeritesi  |  Köməkçi xəritə: filial adının hər yazılışı (boşluqları silinmiş) → filial kodu (F00–F05)
// İstifadə edən sorğu: Satislar (Addım 13). 21 yazılış → 6 filial
let
    // Yazılış → Filial kodu cədvəli
    Mənbə = #table(
        type table [Yazılış = text, #"Filial kodu" = text],
        {
            {"Gənclik Mall", "F01"}, {"GƏNCLİK MALL", "F01"}, {"Gənclik", "F01"}, {"Genclik Mall", "F01"},
            {"28 Mall", "F02"}, {"28 mall", "F02"}, {"28MALL", "F02"},
            {"Gəncə Mall", "F03"}, {"Gəncə", "F03"}, {"Gence Mall", "F03"},
            {"Lənkəran Mərkəz", "F04"}, {"Lənkəran", "F04"}, {"Lenkeran Merkez", "F04"},
            {"Sumqayıt Park", "F05"}, {"Sumqayıt", "F05"}, {"Sumqayit Park", "F05"},
            {"Onlayn", "F00"}, {"onlayn", "F00"}, {"Online", "F00"}, {"Website", "F00"}, {"Mobil tətbiq", "F00"}
        }
    )
in
    Mənbə
