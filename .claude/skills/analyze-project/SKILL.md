---
name: analyze-project
description: Bir universitet data analitika layihəsini (1_FoodGo, 3_TexnoModa, 4_Elektronika) başdan sona işləyir - agent komandasını ardıcıl işə salır (kəşfiyyat → təmizləmə → model/DAX → analiz/dashboard → izah). "/analyze-project 1_FoodGo", "layihəni işlə", "FoodGo-nu analiz et", "2-ci mərhələni et" deyiləndə istifadə et.
argument-hint: <qısa ad> [mərhələ nömrəsi 1-5]
---

# Layihəni analiz et

Arqumentlər: `$ARGUMENTS` → birinci söz layihənin qısa adı, ikinci (istəyə bağlı) mərhələ nömrəsi.
Qısa ad → qovluq uyğunluğu `CLAUDE.md`-dədir. Ad tanınmırsa, istifadəçidən soruş.

## Mərhələlər

| # | Agent (`subagent_type`) | Başlamaq üçün lazım olan fayl |
|---|---|---|
| 1 | `data-explorer` | — |
| 2 | `data-cleaner` | `01_kesfiyyat.md` |
| 3 | `data-modeler` | `02_temizleme.md`, `temiz_data/` |
| 4 | `insight-analyst` | `03_model_ve_dax.md` |
| 5 | `report-writer` | `05_neticeler.md`, `04_dashboard_plani.md` |

## Necə işlət

1. `neticeler/<ad>/` qovluğunu yarat (yoxdursa).
2. Mərhələ nömrəsi verilibsə yalnız onu, verilməyibsə 1-dən 5-ə qədər **ardıcıl** işlət (hər biri əvvəlkinin faylını oxuyur, paralel olmaz).
3. Hər mərhələdən əvvəl lazım olan faylın varlığını yoxla. Yoxdursa, istifadəçiyə hansı mərhələnin əvvəl işləməli olduğunu de.
4. Agentə prompt: layihənin qısa adı, xam data qovluğunun tam yolu, nəticə qovluğu, və əvvəlki mərhələnin qısa xülasəsi.
5. Hər mərhələdən sonra commit et (`<ad>: mərhələ N — <qısa izah>`) və `git push origin main`.
6. Hər mərhələdən sonra istifadəçiyə 2–4 sətir yaz: nə edildi, hansı `.md` faylını oxumalı, nəyəsə diqqət (məs. bağlanmayan sətirlər). Agent səhv/şübhəli nəticə qaytarsa, növbəti mərhələyə keçmədən istifadəçiyə de.
7. Sonda: yaradılan faylların siyahısı və `POWERBI_QURMA.md`-yə keçid (Windows-da kim yığacaqsa, o faylı izləyir).

## Yoxlama (hər mərhələdən sonra özün bax)
- `.md` faylı yazılıbmı, rəqəmlər skript çıxışı ilə üst-üstə düşürmü?
- Xam data qovluğunda heç nə dəyişməyib: `git status` xam qovluqları göstərmir (gitignore-dadır), ona görə şübhə olsa `ls -la` ilə tarixə bax.
