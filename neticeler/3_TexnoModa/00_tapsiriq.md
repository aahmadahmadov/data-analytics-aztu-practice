# Tapşırıq yoxlama siyahısı — 3_TexnoModa

Mənbə: `3_TexnoModa_Onlayn_Magaza/OXU_MENI.txt`
Ssenari: TexnoModa 5 fiziki filialı və onlayn mağazası olan pərakəndə şirkətdir. Elektronika, geyim və aksesuar satır. Dövr: 2024–2025.
Data təlim üçün uydurulub və "olduğu kimi" verilib. Yəni təmizləmək bizim işimizdir.

İşarələr: ☐ = hələ edilməyib, ☑ = edilib.

## Rəhbərliyin sualları (dashboard və təqdimat bunlara cavab verməlidir)

☐ Hansı kateqoriya daha gəlirlidir?
☐ Hansı filial daha gəlirlidir?
☐ Kampaniyalar (Black Friday, 11.11 və s.) nə qədər təsirli olub?
☐ Onlayn satış necə böyüyür?
☐ Hansı məhsullar çox qaytarılır və niyə?

## Fayllar (hamısı yüklənməlidir)

☐ `Satislar_2024_2025.csv` — satış sətirləri (~140 000 sətir)
☐ `Qaytarmalar.json` — qaytarılan məhsullar (CRM eksportu, JSON)
☐ `Mehsullar.xlsx` — məhsul kataloqu (**2 vərəq!**)
☐ `Filiallar.xlsx` — filiallar
☐ `Kampaniyalar.xlsx` — endirim kampaniyaları və tarixləri

## Tapşırığın bəndləri

### 1. Power Query
☐ CSV faylını yüklə
☐ JSON faylını yüklə (iç-içə sahələri aç)
☐ Excel fayllarını yüklə (Mehsullar-ın **hər iki vərəqini** birləşdir)
☐ Bütün mənbələri təmizlə

### 2. Model
☐ Ulduz sxemi (star schema) qur
☐ Tarix cədvəli yarat
☐ Kateqoriya iyerarxiyası qur

### 3. DAX
☐ Xalis satış (endirimdən sonra)
☐ Mənfəət
☐ Mənfəət marjası
☐ Qaytarma faizi
☐ Orta səbət dəyəri
☐ Onlayn payı
☐ YoY artım (ildən ilə artım)
☐ Top-N məhsullar
☐ "və s." — əlavə ölçülər (məs. kampaniya effekti üçün)

### 4. Hesabat
☐ Ən azı 3 səhifə
☐ Drill-down: kateqoriya → alt-kateqoriya → məhsul

### 5. Təqdimat
☐ Ən azı 5 nəticə
☐ Kampaniyaların effektivliyi barədə rəy

## Tapşırıqla real fayllar arasında uyğunsuzluqlar

- **Fayl adları tapşırıqdakı ilə eynidir.** Uyğunsuzluq yoxdur. Qovluqda 5 data faylı var.
- **"~140 000 sətir" düzdür**, amma təkrarlar da içindədir. Xam sətir 140 404-dür. Tam təkrarlar atılandan sonra 139 014 sətir qalır (1 390 artıq sətir).
- **"5 fiziki filial + onlayn"** düzdür. `Filiallar.xlsx`-də 6 sətir var: `F01`–`F05` fiziki, `F00` = "Onlayn mağaza". Amma `Sumqayıt Park` (`F05`) **2025-04-01-də açılıb**. 2024-də onun satışı yoxdur. Filial üzrə YoY artımında bunu nəzərə almaq lazımdır.
- **Kateqoriya iyerarxiyası bərabər deyil.** `Kateqoriya yolu`-nda 114 məhsulda 3 səviyyə var (`Elektronika > Telefonlar > Smartfon`), 32 məhsulda isə 2 səviyyə (`Aksesuar > Saat`). Tapşırıq "kateqoriya → alt-kateqoriya → məhsul" deyir. 3-cü səviyyənin (`Smartfon`) nə edəcəyimizi 2-ci mərhələdə qərar vermək lazımdır.
- **Kampaniyalar iki ildə eyni deyil.** 11 sətir, 6 ad var. `Yay endirimi` yalnız 2025-də olub. Qalan 5 kampaniya hər iki ildə var.
- **Qaytarmaların 94-ü 2026-cı ilə düşür** (2026-01-13-ə qədər). Bunlar 2025-in sonundakı satışların qaytarılmasıdır. Tarix cədvəli 2025-12-31-də bitsə, onlar itə bilər.
- **Müştəri ID-si yoxdur.** Müştəri yalnız `"Ad | Cins | Yaş"` mətni kimi verilib. Eyni ad fərqli yaşlarla gəlir. Ona görə etibarlı "müştəri sayı" hesablamaq olmur. Tapşırıq bunu tələb etmir.
- **"Mənfəət" üçün maya dəyəri lazımdır.** O, satışda yox, `Mehsullar.xlsx`-dəki `Maya dəyəri` sütunundadır. 42 məhsulda bu dəyər `AZN` sözü ilə mətn kimi yazılıb.

Ətraflı: `01_kesfiyyat.md`.
