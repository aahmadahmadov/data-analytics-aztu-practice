// Sorğu: Kuryerler  |  Mənbə: Kuryerler.csv (ayırıcı ";", UTF-8)  |  Enable load: AÇIQ
// Lazım olan sorğular: DataQovluq, Neqliyyat_xeritesi
// "Addım N" nömrələri scripts/02_temizleme.py-dakı addımlarla eynidir. Gözlənilən nəticə: 80 sətir.
let
    // Addım 1: CSV-ni aç: ayırıcı ";", kodlaşma 65001 = UTF-8 (yoxsa ə, ş, ğ pozulur)
    Mənbə = Csv.Document(File.Contents(DataQovluq & "Kuryerler.csv"), [Delimiter = ";", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),

    // Addım 1: 1-ci sətri başlıq et
    #"Başlıqları təyin et" = Table.PromoteHeaders(Mənbə, [PromoteAllScalars = true]),

    // Addım 2: "Telefon" sütununu sil (şəxsi məlumatdır, analizə lazım deyil)
    #"Telefonu sil" = Table.RemoveColumns(#"Başlıqları təyin et", {"Telefon"}),

    // Addım 3: Adları "hər söz böyük hərflə" yaz: "KƏRİMOV RUSLAN" → "Kərimov Ruslan"
    #"Adları hər söz böyük hərflə yaz" = Table.TransformColumns(#"Telefonu sil", {{"Soyad Ad", Text.Proper, type text}}),

    // Addım 4: Böyük "İ" kiçiləndə yarana bilən gizli nöqtəni (simvol 775) sil: "Səbuhi̇" → "Səbuhi"
    #"Pozulmuş i hərfini düzəlt" = Table.TransformColumns(#"Adları hər söz böyük hərflə yaz", {{"Soyad Ad", each Text.Replace(_, "i" & Character.FromNumber(775), "i"), type text}}),

    // Addım 5: Nəqliyyatı xəritə ilə 5 növə sal: "moto" → "Motosiklet", "Maşın" → "Avtomobil"
    #"Nəqliyyatı düzəlt" = Table.TransformColumns(#"Pozulmuş i hərfini düzəlt", {{"Nəqliyyat", each Neqliyyat_xeritesi{[Yazılış = _]}[Düzgün], type text}}),

    // Addım 6: İşə başlama tarixini tarixə çevir: "14.05.2021" (gün.ay.il)
    #"İşə başlama tarixini çevir" = Table.TransformColumns(#"Nəqliyyatı düzəlt", {{"İşə başlama", each Date.FromText(_, [Format = "dd.MM.yyyy", Culture = "en-US"]), type date}}),

    // Addım 6: Kuryer kodunun tipini mətn et
    #"Kod tipini mətn et" = Table.TransformColumnTypes(#"İşə başlama tarixini çevir", {{"Kuryer kodu", type text}})
in
    #"Kod tipini mətn et"
