# Faza 1 — Layihənin qurulması

## Qısaca
Bu qovluqda 3 universitet layihəsi var (FoodGo, TexnoModa, Elektronika). Hər üçü Power BI tapşırığıdır.
Faza 1-də datanı hələ işləmədik. Datanı **mənim əvəzimə işləyəcək komandanı** qurduq: qaydalar faylı (`CLAUDE.md`), 5 agent, 5 skill, Python mühiti və git.

## Nə yaradıldı

```
data-analitika/
├── CLAUDE.md              ← Claude-un "iş qaydaları" (hər sessiyada avtomatik oxunur)
├── FAZA_1_QURULUM.md      ← bu fayl
├── requirements.txt       ← lazım olan Python paketləri
├── .gitignore             ← git-ə NƏ düşməməlidir
├── .venv/                 ← Python mühiti (pandas, openpyxl, matplotlib)
├── .claude/
│   ├── agents/            ← 5 agent (komanda üzvləri)
│   └── skills/            ← 5 skill (bilik kitabçaları)
├── neticeler/             ← bütün nəticələr bura yazılacaq (Faza 2-də yaranacaq)
└── 1_FoodGo..., 3_TexnoModa..., 4. Elektornika...  ← XAM DATA (toxunulmur) + .zip ehtiyat
```

## Terminlər
- **CLAUDE.md** — Claude-a "bu layihədə necə işləməli" deyən təlimat. Hər dəfə avtomatik oxunur.
- **Agent** — konkret işə görə ayrılmış köməkçi Claude. Komandada bir işçi kimidir: yalnız öz işini görür, nəticəni növbətiyə ötürür.
- **Skill** — agentlərin baxdığı bilik kitabçası (məs. "Power Query kodu necə yazılır"). Bir dəfə yazılır, hamı istifadə edir.
- **Git** — faylların tarixçəsini saxlayan sistem. Nəyisə korlasan, əvvəlki vəziyyətə qayıda bilərsən.
- **Python / pandas** — datanı kodla oxumaq və hesablamaq üçün alət. Burada "cavab açarı" rolundadır.

## Komanda necə işləyir

```
Tapşırıq faylı + xam data
        ↓
1. data-explorer    → datanı tanıyır, problemləri tapır        → 01_kesfiyyat.md
        ↓
2. data-cleaner     → təmizləyir (Python + Power Query M kodu) → 02_temizleme.md
        ↓
3. data-modeler     → ulduz sxemi, Tarix cədvəli, DAX ölçüləri → 03_model_ve_dax.md
        ↓
4. insight-analyst  → suallara cavab, qrafiklər, dashboard planı → 04_..., 05_neticeler.md
        ↓
5. report-writer    → hamısını sadə dildə izah, təqdimat planı → IZAH.md, TEQDIMAT_PLANI.md
```

Tapşırıq tamamilə Power BI-a görə qurulub, Power BI Desktop isə yalnız Windows-da işləyir. Bu kompüter Linux-dur. Ona görə iş belə bölünür:

| Claude edir (bu kompüterdə) | Sən edirsən (Windows-da, Power BI Desktop-da) |
|---|---|
| Datanı Python ilə araşdırır, problemləri tapır | — |
| Power Query **M kodunu** hazırlayır (`.m` faylları) | Kodu Advanced Editor-a yapışdırırsan |
| DAX ölçülərini yazır | Ölçüləri yaradırsan |
| Hər ölçünün **düzgün rəqəmini** Python ilə hesablayır | Power BI-da eyni rəqəmi görürsənmi, yoxlayırsan |
| Dashboard-un səhifə-səhifə planını verir | Vizualları qurursan, `.pbix` saxlayırsan |
| İzah və təqdimat mətnini yazır | Təqdim edirsən |

Python rəqəmləri **cavab açarıdır**. Power BI-da başqa rəqəm alsan, deməli bir addım səhvdir. Fərqi Claude-a yaz.

### Windows-u kim edəcək?
Bu kompüterə Windows qurulmayacaq (virtual maşın variantından imtina etdik). Bunun əvəzinə:
1. Bütün iş burada hazırlanır və GitHub-a push olunur: https://github.com/aahmadahmadov/data-analytics-aztu-practice
2. Windows-u olan biri (sən universitet laboratoriyasında və ya bir dostun) repo-nu endirir.
3. Hər layihədəki `POWERBI_QURMA.md` təlimatını addım-addım izləyib `.pbix` faylını yığır.
4. **Diqqət:** xam data GitHub-da yoxdur (çox böyükdür). Data zip-lərini ayrıca götür (flaş, Google Drive və s.).

## Agentlər (`.claude/agents/`)
| Fayl | Rolu |
|---|---|
| `data-explorer.md` | Kəşfiyyatçı: fayllar, sütunlar, boş dəyərlər, təkrarlar, kod uyğunsuzluqları |
| `data-cleaner.md` | Təmizləyici: eyni addımları Python və Power Query M-də yazır |
| `data-modeler.md` | Modelçi: fakt/ölçü cədvəlləri, əlaqələr, Tarix cədvəli, DAX |
| `insight-analyst.md` | Analitik: suallara rəqəmlə cavab, nəticələr, tövsiyələr, dashboard planı |
| `report-writer.md` | Müəllim-yazıçı: sadə izah, lüğət, "müəllim nə soruşa bilər", slayd planı |

## Skilllər (`.claude/skills/`)
| Skill | Nə üçün |
|---|---|
| `analyze-project` | Bütün komandanı ardıcıl işə salır (əsas əmr) |
| `power-query-m` | M kodu: Azərbaycanca addım adları, fayl yolu parametri, CSV/JSON/qovluq yükləmə, tələlər |
| `dax-measures` | Tarix cədvəli (Azərbaycanca ay adları), ölçü şablonları, hər funksiyanın 1 cümləlik izahı |
| `dashboard-design` | Səhifə planı, vizual seçimi, slicer sinxronu, drill-through, tooltip, naviqasiya |
| `beginner-explainer` | Hər `.md` faylının quruluşu və sadə dil qaydaları |

**Hazır repolar haqqında:** populyar repolara baxıldı:
- [data-goblin/power-bi-agentic-development](https://github.com/data-goblin/power-bi-agentic-development): Microsoft Fabric/PBIP/Tabular Editor üçündür, yeni başlayan üçün çox mürəkkəbdir.
- [VoltAgent/awesome-claude-code-subagents](https://github.com/VoltAgent/awesome-claude-code-subagents) `data-analyst`: çox ümumidir, SQL/BI şirkəti üçündür.

Ona görə öz sadə versiyalarımızı yazdıq. `dashboard-design` skillindəki vizual prinsiplər data-goblin-in dashboard skillindən sadələşdirilib.

## Qoruma
- **Xam data toxunulmur**: `CLAUDE.md`-də 1-ci qayda. Nəticələr yalnız `neticeler/`-ə yazılır.
- **Ehtiyat**: hər data qovluğunun `.zip` nüsxəsi var. Qovluq korlanarsa: qovluğu sil → zip-i aç.
- **Git**: xam data və zip-lər git-ə **düşmür** (çox böyükdür, 100+ MB). Git yalnız qaydaları, kodları və nəticələri saxlayır.

## Necə istifadə etmək (Faza 2)
Claude Code-u bu qovluqda aç və yaz:
```
/analyze-project 1_FoodGo          ← bütün 5 mərhələ
/analyze-project 1_FoodGo 1        ← yalnız kəşfiyyat
/analyze-project 4_Elektronika 3   ← yalnız model və DAX
```
Hər mərhələdən sonra `neticeler/<layihə>/` içindəki `.md` faylını oxu. Sual olsa, Claude-a birbaşa soruş: "02_temizleme.md-dəki 4-cü addımı başa düşmədim".

## Təqdimatda belə deyə bilərsən
> Mən işi mərhələlərə böldüm: əvvəl datanı tanıdım, sonra təmizlədim, model qurdum, ölçüləri yazdım, axırda nəticələri çıxardım.
> Hər rəqəmi iki yolla yoxladım: Power BI-da və Python-da. Rəqəmlər üst-üstə düşəndə nəticəyə əmin oldum.

## Yoxlanmayanlar / qeydlər
- Agentlər və skilllər yazılıb, amma hələ real datada işə salınmayıb (bu, Faza 2-dir).
- `.claude/settings.json` ilə xam data qovluqlarına yazmağı texniki olaraq bloklamaq istədim, amma Claude-un öz icazə faylını dəyişməsinə icazə verilmədi. İstəsən, `/permissions` ilə özün əlavə edə bilərsən. Hazırda qorunma `CLAUDE.md` qaydası və `.zip` ehtiyatı ilədir.
- 4-cü layihənin tapşırığında fayl adları (`Magaza_map_kirli.xlsx`, `Mehsullar_kirli.xlsx`) qovluqdakı adlardan (`Magaza_map.xlsx`, `Mehsullar.xlsx`) fərqlidir. Qovluqda əlavə olaraq `Odeme tipi map.xlsx` var, satış isə iki faylda verilib (`2024 Satışlar.xlsx`, `2025 Satışlar.xlsx`). Kəşfiyyat agenti bunu yoxlayacaq.
