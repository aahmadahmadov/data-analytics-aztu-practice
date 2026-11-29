// Enable load: SÖNDÜR
// Sorğu: Neqliyyat_xeritesi  |  Köməkçi xəritə: nəqliyyatın hər yazılışı → 5 növ
// İstifadə edən sorğu: Kuryerler (Addım 5)
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Motosiklet", "Motosiklet"}, {"moto", "Motosiklet"},
            {"Avtomobil", "Avtomobil"}, {"avto", "Avtomobil"}, {"Maşın", "Avtomobil"},
            {"Velosiped", "Velosiped"}, {"Velo", "Velosiped"}, {"velosiped", "Velosiped"},
            {"Piyada", "Piyada"}, {"piyada", "Piyada"},
            {"Moped", "Moped"}
        }
    )
in
    Mənbə
