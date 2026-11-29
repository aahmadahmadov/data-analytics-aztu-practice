// Enable load: SÖNDÜR
// Sorğu: Metbex_xeritesi  |  Köməkçi xəritə: mətbəxin hər yazılışı → düzgün ad
// İstifadə edən sorğu: Restoranlar (Addım 3). Qərar: Desert → Şirniyyat (səbəb 02_temizleme.md-də)
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Azərbaycan", "Azərbaycan"}, {"Gürcü", "Gürcü"}, {"Hind", "Hind"}, {"İtalyan", "İtalyan"},
            {"Kofe", "Kofe"}, {"Pizza", "Pizza"}, {"Türk", "Türk"},
            {"Fast-food", "Fast-food"}, {"FastFood", "Fast-food"}, {"Fast food", "Fast-food"},
            {"Suşi", "Suşi"}, {"Sushi", "Suşi"}, {"suşi", "Suşi"},
            {"Şirniyyat", "Şirniyyat"}, {"Sirniyyat", "Şirniyyat"}, {"Desert", "Şirniyyat"}
        }
    )
in
    Mənbə
