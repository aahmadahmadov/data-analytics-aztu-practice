---
name: dashboard-design
description: Power BI dashboard-unu planlama və addım-addım qurma - səhifə başına bir sual, KPI kartları, trend, reytinq, xəritə, matris, slicer sinxronizasiyası, drill-through, tooltip səhifəsi, naviqasiya düymələri, rəng palitrası. Dashboard, hesabat səhifəsi, vizual, Power BI report deyiləndə istifadə et.
---

# Power BI dashboard — sadə plan

Vizual dizayn prinsipləri Stephen Few və Edward Tufte-dən götürülüb (data-goblin/power-bi-agentic-development `creating-good-dashboards` skillindəki xülasəyə əsasən, sadələşdirilib).

## 1. Hər səhifə bir suala cavab verir
Səhifə planı formatı:
```
### Səhifə 2 — Mağazalar
Sual: Hansı mağaza və şəhər yaxşı/pis işləyir?
| Vizual | Tip | Sahələr / ölçülər | Niyə |
|---|---|---|---|
| Mağaza reytinqi | Clustered bar (sıralanmış) | Mağazalar[Ad], [Ümumi satış] | Ən yaxşı/pis bir baxışda |
```

## 2. Yerləşmə (yuxarıdan aşağı)
1. Başlıq + yuxarıda KPI kartları (ən vacib rəqəm sol yuxarıda)
2. Trend (zamanla xətt qrafiki)
3. Bölgü (sıralanmış bar, matris)
4. Detal (cədvəl) — ehtiyac olsa
Slicer-lər səhifənin bir kənarında, hər səhifədə eyni yerdə.

## 3. Vizual seçimi
- Zamanla dəyişmə → **Line chart**
- Müqayisə / reytinq → **Bar chart, sıralanmış** (pie/donut əvəzinə)
- İki ölçü → **Matrix** (məs. kateqoriya × ay), şərti formatlama ilə
- Tək rəqəm → **Card** (vahid və dövr yazılsın)
- Yer → **Map / Filled map** (Şəhər sütununun Data category = City)
- Pay → 100% stacked bar; pie yalnız 2–3 hissə olanda

## 4. Stil
- 3D, kölgə, qradiyent yox. Grid xətləri zəif və ya yox.
- Boz fon + **bir** vurğu rəngi; qırmızı/yaşıl yalnız "pis/yaxşı" üçün.
- Başlıq nəyi göstərdiyini desin: "Aylıq satış, 2025 (AZN)", "Chart 1" yox.
- Bar oxu 0-dan başlasın. Rəqəmləri yuvarlaqlaşdır (2,3 mln AZN).
- Bütün səhifələrdə eyni tema: **View → Themes** (bir rəng palitrası seç, hamısına tətbiq olunur).

## 5. İnteraktivlik — addım-addım
- **Sinxron slicer**: View → Sync slicers → slicer-i seç → hansı səhifələrdə görünsün/işləsin işarələ.
- **Drill-down (iyerarxiya)**: vizuala iyerarxiyanı (Kateqoriya 1 → 2 → 3) at → vizualın üstündəki ↓ oxları ilə aşağı en.
- **Drill-through**: yeni səhifə (məs. "Mağaza detalı") → Drill-through sahəsinə `Mağazalar[Ad]` at → başqa səhifədə mağazaya sağ klik → Drill through. Səhifədə avtomatik "geri" düyməsi yaranır.
- **Tooltip səhifəsi**: yeni səhifə → Format → Page information → Allow use as tooltip = On, Canvas = Tooltip → kiçik vizuallar qoy → əsas vizualda Format → Tooltips → Type = Report page → bu səhifəni seç.
- **Naviqasiya düymələri**: Insert → Buttons → Navigator → Page navigator (bütün səhifələr üçün avtomatik düymələr).

## 6. Hər nəticəyə "nə etməli"
Rəhbərlik üçün dashboard-da (və ya təqdimatda) 2–3 tövsiyə: rəqəm + təsir. Məs. "Axşam 19–21 sifarişlərin 34%-i — bu saatlara əlavə kuryer".
