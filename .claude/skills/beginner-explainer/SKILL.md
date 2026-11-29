---
name: beginner-explainer
description: Data analitika işini yeni başlayan tələbənin başa düşüb təqdim edə biləcəyi .md izah faylı kimi yazmaq qaydaları - quruluş, sadə dil, lüğət, nümunələr, "təqdimatda nə deyim" bölməsi. Hər mərhələnin .md faylını yazanda istifadə et.
---

# Yeni başlayan üçün izah yazmaq

Oxucu: data analitikanı yeni öyrənən universitet tələbəsi. Bu faylı oxuyub **öz sözləri ilə** təqdim etməlidir.

## Hər `.md` faylının quruluşu
```markdown
# <Mərhələ adı> — <Layihə>

## Qısaca (3 cümlə)
Nə etdik, niyə, nəticə nə oldu.

## Nə üçün lazımdır?
Bu mərhələ olmasa nə problem olardı — gündəlik həyatdan bənzətmə ilə.

## Necə etdik (addım-addım)
1. ... — **əvvəl:** `be101 ` → **sonra:** `BE-101`
2. ...

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |

## Yeni terminlər
- **Termin** — bir cümləlik izah.

## Təqdimatda belə deyə bilərsən
> 2–4 sadə cümlə, birinci şəxsdə: "Mən əvvəlcə ... gördüm, ona görə ..."

## Power BI-da sən nə etməlisən
☐ konkret düymə/menyu adları ilə addımlar

## Yoxlanmayanlar
Burada test oluna bilməyən şeylər (M/DAX Power BI-da işə salınmayıb və s.)
```

## Dil qaydaları
- Qısa cümlələr. Bir abzas = bir fikir.
- Hər termin ilk dəfə işlənəndə izah olunur. İngiliscə termini saxla (Power BI menyusunda o adla görünür), yanında Azərbaycanca izah: "slicer (filtr düyməsi)".
- Mücərrəd yox, konkret: real sütun adı, real rəqəm, real nümunə sətir.
- Bənzətmələr kömək edir: "ulduz sxemi = ortada çek kitabçası, ətrafında mağaza, məhsul, tarix kataloqları".
- Rəqəmlər yalnız skript çıxışından; yuvarlaqlaşdır və vahid yaz (AZN, ədəd, %, dəq).
- Kod parçası göstərəndə altında "bu sətir nə edir" izahı ver.
- Diaqram lazımdırsa sadə `mermaid` və ya mətn oxları (`Xam data → Təmizləmə → Model`).
