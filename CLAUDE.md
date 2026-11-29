# Data Analitika — universitet tapşırıqları

Bu repo 3 universitet layihəsidir. Hər layihədə xam data və tapşırıq faylı var.
Tapşırıqlar **Power BI** üçündür (Power Query → Model → DAX → Dashboard → Təqdimat).
İstifadəçi data analitikanı **yeni öyrənir**: hər şey sadə, addım-addım və izahlı olmalıdır.

## Layihələr

| Qısa ad | Xam data qovluğu | Tapşırıq faylı | Nəticə qovluğu |
|---|---|---|---|
| 1_FoodGo | `1_FoodGo_Yemek_Catdirilmasi/` | `OXU_MENI.txt` | `neticeler/1_FoodGo/` |
| 3_TexnoModa | `3_TexnoModa_Onlayn_Magaza/` | `OXU_MENI.txt` | `neticeler/3_TexnoModa/` |
| 4_Elektronika | `4. Elektornika şəbəkəsi/Elektornika şəbəkəsi/` | `Semestr_layihesi_Elektronika_Power_BI.docx` | `neticeler/4_Elektronika/` |

`.docx` faylını oxumaq üçün: `.venv/bin/python -c "import zipfile,re;x=zipfile.ZipFile('YOL').read('word/document.xml').decode();print(re.sub('<[^>]+>','',x.replace('</w:p>','\n')))"`

## Qızıl qaydalar

1. **Xam dataya toxunma.** Xam data qovluqlarında heç bir faylı dəyişmə, silmə, üzərinə yazma. Hər şey `neticeler/<qısa ad>/` içinə yazılır. (Zədələnsə, `.zip` fayllarından bərpa olunur.)
2. **Sadə yaz.** Kod və mətn yeni başlayan tələbə səviyyəsindədir:
   - Python: düz pandas, yuxarıdan aşağı oxunan skript; class yox, mürəkkəb zəncir (`.pipe`, `lambda` yığını) yox. Hər addımın üstündə Azərbaycan dilində 1 sətir şərh.
   - Hər texniki termin ilk dəfə işlənəndə bir cümlə ilə izah olunur (məs. "fakt cədvəli = hər satışın bir sətir olduğu əsas cədvəl").
3. **Hər mərhələnin sonunda bir `.md` faylı.** Nə edildi, niyə, necə işləyir, təqdimatda nə deyilə bilər.
4. **Rəqəm uydurma.** Hər rəqəm Python skriptinin real çıxışından gəlməlidir. Yoxlanmayan şey "yoxlanmayıb" deyə yazılır.
5. **Power BI Windows-dadır, bu kompüter Linux-dur və Windows qurulmayacaq.** Ona görə:
   - Python (pandas) = datanı araşdırmaq və **cavab açarı** (Power BI-da alınan rəqəmləri yoxlamaq üçün düzgün rəqəmlər).
   - Power Query M kodu və DAX ölçüləri **mətn kimi** hazırlanır. M/DAX burada işə salınmır — bunu `.md`-də açıq yaz.
   - Python məntiqi M məntiqi ilə **eyni addımları** izləməlidir ki, rəqəmlər üst-üstə düşsün.
   - `.pbix`-i **Windows-u olan başqa biri** (və ya istifadəçi universitet laboratoriyasında) GitHub-dan repo-nu götürüb `POWERBI_QURMA.md` təlimatı ilə yığır. Bu təlimat Power BI-ı ilk dəfə açan adamın belə sual vermədən izləyə biləcəyi qədər dəqiq olmalıdır.
6. **Git**: hər mərhələ bitəndə commit et və `origin main`-ə push et (`https://github.com/aahmadahmadov/data-analytics-aztu-practice`). Xam data git-ə yalnız `.zip` kimi düşür (açılmış qovluqlar yox). `temiz_data/` həm açıq, həm də `neticeler/<qısa ad>/<qısa ad>_temiz_data.zip` kimi git-dədir; təmizləmə skripti yenidən işləsə, zip-i də yenilə. İstisna: `4_Elektronika/temiz_data/Satislar.csv` (115 MB > GitHub-un 100 MB limiti) yalnız zip-in içindədir.
7. Dil: bütün `.md`, şərhlər və Power Query addım adları **Azərbaycan dilində**.

## Python

```bash
.venv/bin/python neticeler/1_FoodGo/scripts/01_kesfiyyat.py   # skripti işə sal
uv pip install -p .venv <paket>                                # paket lazımdırsa (əvvəlcə soruş)
```
Quraşdırılıb: `pandas`, `openpyxl`, `matplotlib`. Skriptlər repo kökündən işə salınır, yollar nisbi yazılır.

## Agent komandası

Ardıcıllıq (hər biri əvvəlkinin nəticəsini oxuyur):

| # | Agent | Nə edir | Nəticə |
|---|---|---|---|
| 1 | `data-explorer` | Tapşırığı və faylları oxuyur, datanı tanıyır, "çirkli" yerləri tapır | `01_kesfiyyat.md` |
| 2 | `data-cleaner` | Təmizləmə: Python skripti + Power Query M kodu | `02_temizleme.md`, `power_query/*.m` |
| 3 | `data-modeler` | Ulduz sxemi, Tarix cədvəli, DAX ölçüləri | `03_model_ve_dax.md` |
| 4 | `insight-analyst` | Suallara rəqəmlə cavab, qrafiklər, dashboard planı | `04_dashboard_plani.md`, `05_neticeler.md` |
| 5 | `report-writer` | Hamısını sadə dildə yığır, təqdimat planı, Windows-da yığma təlimatı | `IZAH.md`, `TEQDIMAT_PLANI.md`, `POWERBI_QURMA.md` |

Hamısını bir dəfəyə işə salmaq: `/analyze-project <qısa ad>` (məs. `/analyze-project 1_FoodGo`).
Tək mərhələ: `/analyze-project 1_FoodGo 2` (yalnız 2-ci mərhələ).

## Skilllər (`.claude/skills/`)

- `analyze-project` — bütün komandanı idarə edən əsas skill
- `power-query-m` — M kodu yazma qaydaları (addım adları, parametr, birləşdirmə)
- `dax-measures` — Tarix cədvəli və ölçü nümunələri, format qaydaları
- `dashboard-design` — Power BI səhifə planı, slicer, drill-through, tooltip
- `beginner-explainer` — `.md` izah faylının quruluşu və dili

## Nəticə qovluğunun quruluşu

```
neticeler/<qısa ad>/
├── 00_tapsiriq.md          tapşırıq yoxlama siyahısı (☐/☑)
├── 01_kesfiyyat.md
├── 02_temizleme.md
├── 03_model_ve_dax.md
├── 04_dashboard_plani.md
├── 05_neticeler.md
├── IZAH.md                 təqdimat üçün ümumi izah
├── TEQDIMAT_PLANI.md       slayd-slayd plan
├── POWERBI_QURMA.md        Windows-da .pbix-i yığmaq üçün addım-addım təlimat
├── scripts/                01_kesfiyyat.py, 02_temizleme.py, 04_analiz.py
├── power_query/            hər sorğu üçün bir .m faylı
├── qrafikler/              .png qrafiklər
├── temiz_data/             təmizlənmiş .csv
└── <qısa ad>_temiz_data.zip  temiz_data-nın zip nüsxəsi (paylaşmaq üçün)
```
