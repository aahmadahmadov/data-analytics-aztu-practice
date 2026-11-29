// Enable load: SÖNDÜR
// Sorğu: Legv_xeritesi  |  Köməkçi xəritə: "Ləğv edilib?" cavablarının hər yazılışı → Bəli / Xeyr
// İstifadə edən sorğu: Sifarisler (Addım 25). Boş xanalar əvvəlcə "Xeyr" edilir (Addım 24).
let
    // Yazılış → Düzgün ad cədvəli
    Mənbə = #table(
        type table [Yazılış = text, Düzgün = text],
        {
            {"Bəli", "Bəli"}, {"BƏLİ", "Bəli"}, {"bəli", "Bəli"}, {"Yes", "Bəli"}, {"1", "Bəli"},
            {"Xeyr", "Xeyr"}, {"xeyr", "Xeyr"}, {"No", "Xeyr"}, {"0", "Xeyr"}
        }
    )
in
    Mənbə
