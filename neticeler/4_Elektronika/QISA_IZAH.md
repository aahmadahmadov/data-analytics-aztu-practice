# Qısa izah hesabatı — Elektronika şəbəkəsi (Power BI)

Tələbə: ______________________ Qrup: __________ Tarix: __________

> Tapşırığın tələbi: 1–2 səhifə, təmizləmə addımları, model, 6 suala cavablar. Bu mətni Word-ə köçür, yuxarıdakı xətləri doldur və PDF et. Bütün rəqəmlər Python cavab açarındandır (`05_neticeler.md`); Power BI-da eyni rəqəmlər alınmalıdır.

## 1. Data və təmizləmə (Power Query)
Mənbə: 5 Excel faylı — `2024 Satışlar.xlsx`, `2025 Satışlar.xlsx`, `Magaza_map.xlsx`, `Mehsullar.xlsx`, `Odeme tipi map.xlsx`. Xam fayllar dəyişdirilməyib; bütün yollar `DataQovluq` parametrindən gəlir.

| Cədvəl | Əsas addımlar | Nəticə |
|---|---|---|
| Mağazalar | Kodu mətnə çevir → yalnız rəqəmləri saxla, `BE-` + 3 rəqəm (`be-143`, `BE - 203`, `305` → `BE-143`, `BE-203`, `BE-305`) → 35 sətirlik xəritə ilə Ad, Şəhər, Format → kod üzrə təkrarları sil. İki dəfə yazılmış 4 mağazadan Azərbaycan hərfli ad saxlanıb (`Xaçmaz ş. Mağazası`) | 39 → **35** mağaza |
| Məhsullar | Başlığa qədər sətirləri at → boş və yekun (`Cəmi:`) sətirləri sil → kodu **mətn** et → Trim, öndəki `'` və `Kod:` sil → brend: boşluq, BÖYÜK hərf, 8 brendsiz yazılış → `Brendsiz` → kateqoriya yolunu yalnız ilk iki `/`-də böl (`Porcelain/Ceramics` bütöv qalır) → BÖYÜK hərf, `&` → `AND` → kod üzrə təkrarları sil | 17 240 Excel sətri → **16 303** məhsul; kateqoriya 9 / 25 / 78; 340 brend + `Brendsiz` |
| Satış | İki ili birləşdir (Append) → tiplər (kodlar mətn) → tarixi `dd.MM.yyyy` ilə çevir → kodları ölçü cədvəlləri ilə eyni qayda ilə təmizlə → ödəmə xəritəsi ilə birləşdir → `Xalis satış` = brutto − 6 endirim → `Qaytarma?` bayrağı | **1 128 636** sətir (heç nə silinmir) |

Köməkçi sorğularda (`Magaza_xeritesi`, `Odeme_tipi_xeritesi`, `Satislar_hazirliq`) Enable load söndürülüb. Bütün addım adları Azərbaycancadır (`Kodları standartlaşdır`, `Təkrarları sil`).

**Qərarlar:** Ümumi satış = xalis satış (endirimdən sonra); qaytarmalar (33 563 sətir) silinmir, mənfi rəqəmlə qalır; bağlanmayan sətirlər silinmir, sayılır.

## 2. Model
Ulduz sxemi: mərkəzdə `Satislar` (fakt cədvəli), ətrafında `Magazalar` (Mağaza kodu), `Mehsullar` (Məhsul kodu), `Tarix` (Date → Satış tarixi). 3 əlaqə, hamısı 1:\* və Single. `Tarix` DAX ilə yaradılıb (731 gün, il, rüb, ay adı və nömrəsi, həftənin günü, həftəsonu), **Mark as Date Table** edilib, aylar Sort by Column ilə təqvim sırasındadır. İyerarxiya: Kateqoriya 1 → 2 → 3 → Brend. 31 ölçü ayrıca `_Ölçülər` cədvəlindədir, hesablanmış sütun yoxdur.

Əsas ölçülər (filtrsiz): Ümumi satış **371 141 404,62 AZN** · Satılan miqdar **1 079 516** · Əməliyyat sayı **1 128 636** · Orta çek **574,49 AZN** (unikal çekə; tapşırığın düsturu ilə sətrə 328,84 AZN) · YoY 2025 **+19,8%** · Top 10 brend payı **80,1%**.

## 3. Altı suala cavab

**1. Top 5 mağaza:** Nərimanov 20,2%, Azadlıq 17,8%, İnşaatçılar 11,3%, Onlayn 8,1%, Əhmədli 5,4% — birlikdə **62,8%**.

**2. Bakı və regionlar:** Bakı **68,4%**, 16 regional mağaza 22,0%, onlayn 8,1%, şəhəri bilinməyən 1 mağaza 1,6%. Orta Bakı mağazası orta regional mağazadan 2,9 dəfə çox satır. **Ekspress vs Standart (Bakı):** bir iş günündə ekspress **926 AZN**, standart **40 205 AZN** (43 dəfə); gündə 1,9 vs 71,3 çek. Ekspresslər 2024 iyulda açılıb, 2025 iyunda satış dayanıb.

**3. Kateqoriya:** gəlirdə də, miqdarda da **PHONES AND GADGETS** birincidir (35,6% gəlir, 22,0% miqdar). İkinci yerlər fərqlidir: gəlirdə HOME APPLIANCES (29,3%), miqdarda SMALL HOME APPLIANCES (19,5%).

**4. Mövsümilik:** var. Datası tam olan 2025 Fevral–Dekabrda gündə orta satış: ən güclü **Noyabr** (761 442 AZN), Dekabr, Mart; ən zəif **Aprel** (461 262 AZN), Avqust, Fevral. **Diqqət:** 2024 Aprel və İyulun aşağı rəqəmi natamam datadır — 29.03–26.04.2024 hər gün 22 mağazadan yalnız 2–4-ü satış yazıb (2024-də 1 713 / 8 490 mağaza-gün boş). Hər iki ildə tam olan 4 ayda satış **−0,8%** dəyişib, ona görə +19,8% YoY şişirdilmişdir. Səbəb datadan bilinmir.

**5. Top 10 brend:** ümumi satışın **80,1%**-i; SAMSUNG tək 33,0%. `Brendsiz` qrupu real brend olmadığı üçün çıxarılıb.

**6. Bağlanmayan sətirlər:** mağazaya **0**, məhsula **2 sətir, 69 AZN** (16.06.2025 və 17.08.2025; məhsul kodu boşdur). Xam halda bu rəqəmlər 56% və 26% idi.

## 4. Tövsiyələr və bonus
1. 2024 datasını yenidən eksport etmək; o vaxta qədər illik müqayisəni yalnız tam aylarla aparmaq.
2. Ekspress formatını bərpa etməmək, yeni mağazaları standart formatda açmaq (yeni 4 standart mağaza ilk ayda orta səviyyənin ~84%-nə çatıb).
3. 26–28 Noyabr və 7–8 Mart üçün stok, kassir və kredit hazırlığı (satışın 59%-i kreditlədir).

**Bonus:** ilin ən güclü 10 günündən 7-si 26–28 Noyabr və 8 Marta düşür; bu günlərdə satış adi gündən 2,1–2,3 dəfə çoxdur (ən güclü gün 27.11.2024 — 2,02 mln AZN). Səbəb (kampaniya, bayram) ehtimaldır.
