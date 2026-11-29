// Enable load: SÖNDÜR
// Sorğu: Magaza_xeritesi  |  Köməkçi xəritə: 35 mağaza kodu → düzgün ad, şəhər, format
// İstifadə edən sorğu: Magazalar (Addım 6). Python-dakı MAGAZA_XERITESI ilə eynidir.
// Ad: Azərbaycan hərfləri ilə rəsmi yazılış. Şəhər: addan çıxarılıb (Bakı rayonları ümumi bilikdəndir).
// BE-302 Çırağan: addan şəhər bilinmir → "Naməlum". Onlayn mağaza: Şəhər = "Onlayn".
let
    // Kod → Ad, Şəhər, Format cədvəli
    Mənbə = #table(
        type table [#"Mağaza kodu" = text, #"Mağaza adı" = text, #"Şəhər" = text, Format = text],
        {
            {"BE-101", "Azadlıq Mağazası", "Bakı", "Standart"},
            {"BE-102", "Əhmədli Mağazası", "Bakı", "Standart"},
            {"BE-103", "İnşaatçılar Mağazası", "Bakı", "Standart"},
            {"BE-104", "Nərimanov Mağazası", "Bakı", "Standart"},
            {"BE-105", "Bakıxanov Mağazası", "Bakı", "Standart"},
            {"BE-113", "Mingəçevir ş. Mağazası", "Mingəçevir", "Standart"},
            {"BE-114", "Şəmkir ş. Mağazası", "Şəmkir", "Standart"},
            {"BE-116", "Qara Qarayev Mağazası", "Bakı", "Standart"},
            {"BE-117", "Xırdalan ş. Mağazası", "Xırdalan", "Standart"},
            {"BE-118", "Gəncə Mağazası", "Gəncə", "Standart"},
            {"BE-119", "Lənkəran ş. Mağazası", "Lənkəran", "Standart"},
            {"BE-120", "Şəki ş. Mağazası", "Şəki", "Standart"},
            {"BE-121", "Mərdəkan Mağazası", "Bakı", "Standart"},
            {"BE-122", "Xaçmaz ş. Mağazası", "Xaçmaz", "Standart"},
            {"BE-123", "Zabrat Mağazası", "Bakı", "Standart"},
            {"BE-124", "Xırdalan ş. 2 saylı Mağaza", "Xırdalan", "Standart"},
            {"BE-127", "Bərdə ş. Mağazası", "Bərdə", "Standart"},
            {"BE-128", "Ə.Rəcəbli Mağazası", "Bakı", "Standart"},
            {"BE-129", "28 May Mağazası", "Bakı", "Standart"},
            {"BE-130", "Şəki ş. 2 saylı Mağaza", "Şəki", "Standart"},
            {"BE-141", "Gəncə ş. 2 saylı Mağaza", "Gəncə", "Standart"},
            {"BE-142", "Lənkəran ş. 2 saylı Mağaza", "Lənkəran", "Standart"},
            {"BE-143", "Sumqayıt ş. 3 saylı Mağaza", "Sumqayıt", "Standart"},
            {"BE-144", "Ukrayna dairəsi Mağazası", "Bakı", "Standart"},
            {"BE-201", "Online Satış Mağazası", "Onlayn", "Onlayn"},
            {"BE-203", "Ekspress Rahatmarket Qala", "Bakı", "Ekspress"},
            {"BE-204", "Ekspress Rahatmarket Y.Günəşli", "Bakı", "Ekspress"},
            {"BE-205", "Ekspress Bazarstore İnşaatçılar", "Bakı", "Ekspress"},
            {"BE-206", "Ekspress Bazarstore Qarayev", "Bakı", "Ekspress"},
            {"BE-207", "Ekspress Rahatmarket H.Aslanov", "Bakı", "Ekspress"},
            {"BE-208", "Ekspress Arazmarket Tbilisi", "Bakı", "Ekspress"},
            {"BE-302", "Çırağan Mağazası", "Naməlum", "Standart"},
            {"BE-305", "İsmayıllı Mağazası", "İsmayıllı", "Standart"},
            {"BE-306", "Quba Mağazası", "Quba", "Standart"},
            {"BE-308", "Sumqayıt ş. 2 saylı Mağaza", "Sumqayıt", "Standart"}
        }
    )
in
    Mənbə
