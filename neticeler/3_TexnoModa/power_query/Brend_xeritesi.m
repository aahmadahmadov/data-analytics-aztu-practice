// Enable load: SÖNDÜR
// Sorğu: Brend_xeritesi  |  Köməkçi xəritə: brendin hər yazılışı (boşluqları silinmiş) → düzgün ad
// İstifadə edən sorğu: Mehsullar (Addım 5). 24 yazılış → 16 brend
// Niyə Text.Proper yox: "MODA LİNE"-dəki "İ" kiçildiləndə "i̇" (gizli nöqtəli) olur. Açıq siyahı daha etibarlıdır
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Arcline", "Arcline"}, {"Balaca", "Balaca"}, {"Bassly", "Bassly"}, {"Brevio", "Brevio"}, {"Denimo", "Denimo"},
            {"Klikx", "Klikx"}, {"Lilia", "Lilia"}, {"Tempo", "Tempo"}, {"Vortexa", "Vortexa"}, {"Zentra", "Zentra"},
            {"Homly", "Homly"}, {"homly", "Homly"}, {"HOMLY", "Homly"},
            {"Moda Line", "Moda Line"}, {"MODA LİNE", "Moda Line"},
            {"Novex", "Novex"}, {"NOVEX", "Novex"}, {"novex", "Novex"},
            {"Orbix", "Orbix"}, {"orbix", "Orbix"},
            {"Sonik", "Sonik"}, {"sonik", "Sonik"},
            {"Urbano", "Urbano"}, {"URBANO", "Urbano"}
        }
    )
in
    Mənbə
