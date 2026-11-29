# Nəticələr (insight) — 1_FoodGo

## Qısaca (3 cümlə)
Rəhbərliyin 5 sualına (harada, nə vaxt, niyə gecikir, hansı restoran, hansı kuryer) Python ilə rəqəmlə cavab verdik və 13 qrafik çəkdik. Ən güclü nəticə: gecikmələrin **71,1%-i** ilin cəmi **68 yağışlı/qarlı gününə** düşür, həmin günlərdə sifariş də **42%** çox olur. 8 nəticə, 2 gözlənilməyən nəticə və 3 tövsiyə hazırdır.

## Nə üçün lazımdır?
Dashboard "nə baş verir" göstərir, bu fayl isə "bu nə deməkdir və nə etməli" deyir. Həkim analiz cavabına baxıb diaqnoz qoyduğu kimi, biz də rəqəmlərə baxıb səbəb **ehtimalı** irəli sürürük.

> **Diqqət: rəqəmlərin birlikdə dəyişməsi (korrelyasiya) hələ səbəb demək deyil.** Məsələn, "yağışlı gündə gecikmə çoxdur" faktdır. "Yağış gecikməyə səbəb olur" isə ehtimaldır: bəlkə həmin gün sifariş çox olduğu üçün gecikir. Ona görə mətndə "ehtimal ki" yazırıq.

## Necə etdik (addım-addım)
1. `temiz_data/` içindəki 4 cədvəli bir cədvəldə birləşdirdik (Power BI-dakı model əlaqələri kimi): hər sifarişin yanına restoran, kuryer və həmin günün havası gəldi.
2. Ölçüləri **03-cü mərhələdəki DAX ölçüləri ilə eyni qayda ilə** hesabladıq. Skript əvvəlcə yoxlayır ki, ümumi rəqəmlər cavab açarı ilə eynidir (Gəlir 2 191 048,73 AZN, orta müddət 37,07 dəq, gecikmə 21,65%, reytinq 4,578).
3. Hər sual üçün ayrıca blokda cədvəl çap etdik və qrafik çəkdik.
4. Ədalətli müqayisə üçün **gündə orta sifariş** istifadə etdik. Səbəb: ildə 156 günəşli, amma 4 qarlı gün var. Ümumi sifariş sayını müqayisə etsək, günəşli günlər sadəcə "çox gün olduğu üçün" qalib gələrdi.

Skripti işə salmaq (repo kökündən, bir neçə saniyə):
```bash
.venv/bin/python neticeler/1_FoodGo/scripts/04_analiz.py
```
Bütün rəqəmlər bu skriptin çıxışındandır. Qrafiklər `qrafikler/` qovluğuna yazılır.

**Gecikmə nədir?** Datada "vəd edilən vaxt" yoxdur. Ona görə 03-cü mərhələdə qayda qoyduq: **çatdırılma 45 dəqiqədən çox çəkibsə, gecikib**. Bu bizim fərziyyəmizdir.

---

## Sual 1. Harada sifariş çoxdur?

**Cavab:** Mərkəzdə. Ən çox sifariş verən 3 rayon **Nəsimi (18 587), Yasamal (17 022), Xətai (15 745)**: birlikdə sifarişlərin **41,6%-i**. Ən az: Qaradağ (3 992) və Xəzər (5 303).
`Şəhər/Rayon` = **müştərinin** (çatdırılma ünvanının) rayonudur, restoranın yox. Orta çek rayonlar arasında demək olar eynidir (18,34–18,77 AZN). Yəni rayonların gəlir fərqi sifariş **sayından** gəlir.

Restoranlar: **Ulduz Suşi Bar** ən çox gəlir gətirir: **122 006,59 AZN**, ümumi gəlirin 5,6%-i. İlk 10 restoran (61-dən) gəlirin **36,2%-ni** verir.

![Rayon üzrə sifariş](qrafikler/01_rayon_sifaris.png)
![Top 10 restoran](qrafikler/02_restoran_gelir_top10.png)

**Power BI-da:** Clustered bar chart (sıralanmış): Y oxu `Sifarisler[Şəhər/Rayon]`, X oxu `[Sifariş sayı]`. Restoranlar üçün: Y `Restoranlar[Restoran adı]`, X `[Gəlir]`, Filters panelində Top N = 10.

## Sual 2. Nə vaxt sifariş çoxdur?

**Cavab:**
- **Saat:** iki zirvə var: nahar (12:00–14:59, sifarişlərin **24,6%-i**) və axşam (19:00–21:59, **30,4%**). Ən yüklü saat **20:00** (13 637 sifariş).
- **Həftənin günü:** Cümə–Bazar gündə orta **376** sifariş, B.e.–C.a. gündə orta **311**. Həftəsonu **20,9%** çoxdur.
- **Ay:** il boyu artım var. Yanvar gündə **299**, Dekabr gündə **392** sifariş (ilin ən yüklü ayı, 12 144 sifariş). İstisna: **Mart** (gündə 372). Bu sıçrayış 20–24 mart günlərindən gəlir (bax: nəticə 7).

![Ay üzrə gündə orta sifariş](qrafikler/03_ay_gundelik_sifaris.png)
![Saat üzrə sifariş](qrafikler/04_saat_sifaris.png)
![Həftənin günü](qrafikler/05_heftenin_gunu.png)

**Power BI-da:** Ay üçün Line chart (X `Tarix[Ay]`, Y `[Sifariş sayı]` və ya `[Gündə orta sifariş]`). Saat üçün Clustered column chart (X `Sifarisler[Saat]`, Y `[Sifariş sayı]`). Həftənin günü üçün Clustered column chart (X `Tarix[Həftənin günü]`, Y `[Gündə orta sifariş]`).

## Sual 3. Çatdırılma niyə gecikir?

**Cavab:** 4 əsas amil var. Ən güclüsündən başlayaq:

| Amil | Pis tərəf | Yaxşı tərəf | Fərq |
|---|---|---|---|
| **Hava** | Qarlı 62,7 dəq / gecikmə 86,5%; Yağışlı 50,2 dəq / 62,3% | Günəşli 32,0 dəq / 6,7% | +18 dəq (yağış) |
| **Çatdırılma rayonu** | Xəzər 54,2 dəq / 68,2%; Qaradağ 51,8 dəq / 59,7% | Nəsimi 30,5 dəq / 9,0% | +24 dəq |
| **Nəqliyyat** | Piyada 44,2 dəq / 37,1% | Avtomobil 35,8 dəq / 18,9% | +8 dəq |
| **Saat** | Pik 19:00–20:59: 41,8 dəq / 31,3% | Qalan saatlar: 35,8 dəq / 19,1% | +6 dəq |

Nəyin təsiri **yoxdur**: restoranın öz rayonu (36,9–37,2 dəq), restoranın özü (36,3–37,8 dəq), mətbəx, ödəniş üsulu. Yəni gecikmə mətbəxdə yox, **yolda** yaranır (ehtimal ki).

Gecikmənin nəticəsi: müştəri reytinqi kəskin düşür. 30 dəqiqəyə qədər çatan sifarişin orta reytinqi **4,78**, 60 dəqiqədən uzun çəkənin **3,02**-dir.

![Hava üzrə gecikmə](qrafikler/06_hava_gecikme.png)
![Rayon üzrə müddət](qrafikler/07_rayon_muddet.png)
![Nəqliyyat üzrə müddət](qrafikler/08_neqliyyat_muddet.png)
![Müddət və reytinq](qrafikler/09_muddet_reytinq.png)

**Power BI-da:** Clustered bar chart (Y `Hava[Hava vəziyyəti]`, X `[Gecikmə faizi]`), eynisi `Sifarisler[Şəhər/Rayon]` və `Kuryerler[Nəqliyyat]` üçün `[Orta çatdırılma müddəti]` ilə. Hava × nəqliyyat üçün **Matrix** (şərti formatlama ilə). "Müddət → reytinq" qrafiki (09) Power BI modelində yoxdur (müddət qrupları sütunu yaratmadıq), onu təqdimatda şəkil kimi göstər.

## Sual 4. Hansı restoranlar yaxşı/pis işləyir?

**Cavab:** Restoranlar bir-birindən **əsasən gəlirlə** fərqlənir. Reytinq (4,54–4,64), ləğv faizi (3,3%–5,3%) və çatdırılma müddəti (36,3–37,8 dəq) bütün 61 restoranda demək olar eynidir.

- **Yaxşı:** Ulduz Suşi Bar (122 006,59 AZN), Şirin Masala (93 881,50), Dadlı Suşi Bar (86 115,06). İlk 10-un 5-i suşi barıdır.
- **Zəif (gəlirə görə):** ən az gəlir gətirən 5 restoranın **hamısı kofe evidir**: Qala Kofe 4 700,37 AZN, Sahil Kofe 5 720,05, Narın Kofe 8 401,21, Dadlı Kofe 8 605,75, Xan Kofe 9 651,32. Səbəb sifarişin azlığı yox, **ucuz çekdir** (Kofe orta çek 8,83 AZN, Suşi 30,91 AZN).
- **Ləğv faizi ən yüksək:** Şirin Trattoria 5,3%, Karvan Kebab Evi 5,2%, Nar Xinkali 5,1% (orta 4,3%). Fərq kiçikdir, ehtimal ki təsadüfdür.
- **Yeni ulduz:** Lavaş & Co 2025-ci ilin iyununda açılıb. Aylıq sifariş İyunda 63, Dekabrda **639**-dur (10 dəfə artım).

![Mətbəx üzrə gəlir](qrafikler/10_metbex_gelir.png)

**Power BI-da:** Clustered bar chart, Y oxunda iyerarxiya `Restoranlar[Mətbəx]` → `Restoranlar[Restoran adı]` (drill-down ilə), X `[Gəlir]`. Yanında **Table**: `Restoran adı`, `[Gəlir]`, `[Gəlir payı %]`, `[Orta çek]`, `[Ləğv faizi]`, `[Orta reytinq]`.

## Sual 5. Hansı kuryerlər yaxşı/pis işləyir?

**Cavab:** İş yükü bərabər bölünüb (hər kuryerə 1 457–1 637 sifariş), ona görə müqayisə ədalətlidir.
- **Ən sürətli:** K-019 Vəliyev Emin (34,96 dəq), K-023 Babayev Tural (35,38), K-037 Orucov Fuad (35,40). İlk 5-in hamısı **avtomobillidir**.
- **Ən yavaş:** ən yavaş 5 kuryerin **hamısı piyadadır** (43,8–44,6 dəq, gecikmə 35–38%). Ən yavaşı K-070 Hüseynov Anar (44,64 dəq).
- **Reytinqi ən aşağı:** **K-017 İsmayılova Səma — 3,96**. Qalan bütün kuryerlər 4,39–4,66 arasındadır. Onun müddəti isə normaldır (37,0 dəq). Bu, ilin ən gözlənilməyən nəticəsidir (bax: bonus).

![Kuryer: müddət və reytinq](qrafikler/11_kuryer_muddet_reytinq.png)
![K-017 aylar üzrə](qrafikler/12_K017_reytinq_aylar.png)

**Power BI-da:** **Scatter chart**: Values `Kuryerler[Kuryer kodu]`, X `[Orta çatdırılma müddəti]`, Y `[Orta reytinq]`, Legend `Kuryerler[Nəqliyyat]`. Kuryer adlarında təkrar var (4 ad iki dəfə), ona görə həmişə `Kuryer kodu` istifadə et.

---

## Təqdimat üçün nəticələr

Hər nəticə = rəqəm + müqayisə + səbəb ehtimalı.

**1. Yağış ikiqat zərbədir.** Yağışlı/qarlı günlər ilin cəmi 68 günüdür (18,6%), amma 25 580 gecikən sifarişin **71,1%-i** bu günlərə düşür. Yağışlı gündə gecikmə **62,3%**, günəşli gündə **6,7%** (orta müddət 50,2 vs 32,0 dəq). Üstəlik yağışlı gündə **42,1% çox** sifariş gəlir (gündə 448 vs 315). Ehtimal ki, yağışda insanlar evdən çıxmır və çox sifariş verir, eyni zamanda yollar yavaşlayır.

**2. Uzaq rayonlar ən pis xidməti alır.** Xəzərdə orta çatdırılma **54,2 dəq**, gecikmə **68,2%**, reytinq **3,96**. Nəsimidə 30,5 dəq, 9,0%, 4,71. Maraqlıdır ki, restoranın **öz** rayonu müddətə təsir etmir (36,9–37,2 dəq), yalnız müştərinin rayonu təsir edir. Ehtimal ki, səbəb şəhər mərkəzindən məsafədir.

**3. Axşam 19:00–21:00 pikdir və hər şəraitdə +6 dəqiqə gətirir.** Bu iki saat sifarişlərin **21,1%-dir**. Orta müddət 41,8 dəq (qalan saatlarda 35,8), gecikmə 31,3% (19,1%). Bu +6 dəq fərq hər havada təkrarlanır (5,9–7,0 dəq). Ehtimal ki, axşam tıxacı və ya bu saatlarda kuryer çatışmır.

**4. Piyada kuryerlər hər rayonda 8 dəqiqə gec çatdırır.** Piyada 44,2 dəq, avtomobil 35,8 dəq. Bu fərq hər 11 rayonda var (7,7–8,8 dəq). Piyadalar uzaq rayonlara daha çox göndərilmir (Xəzər+Qaradağ payı: piyadada 8,0%, ümumi 7,5%). Deməli, səbəb ünvan yox, ehtimal ki nəqliyyatın özüdür. Ən yavaş 5 kuryerin hamısı piyadadır.

**5. Müştəri restorana yox, sürətə qiymət verir.** 30 dəqiqəyə qədər çatan sifarişin reytinqi **4,78**, 60 dəqiqədən uzun çəkənin **3,02**. Restoranlar arasında isə reytinq fərqi çox kiçikdir: 4,54–4,64. Ehtimal ki, reytinq əsasən çatdırılma sürətini ölçür.

**6. Suşi gəlirin lokomotividir, kofe isə ən zəif.** Suşi sifarişlərin **13,6%-i**, amma gəlirin **22,5%-i**dir (orta çek 30,91 AZN). Ən az gəlir gətirən 5 restoranın hamısı kofe evidir (orta çek 8,83 AZN). Gəlir fərqi sifariş sayından çox, çekin ölçüsündən gəlir.

**7. Həftəsonu və ilin sonu daha yüklüdür, Mart isə sürprizdir.** Cümə–Bazar gündə 376, iş günlərində 311 sifariş (+20,9%). Dekabr gündə 392 (ən yüksək), Yanvar 299 (ən aşağı). İlin ən yüklü 4 günü **20–24 Mart**dır (757, 688, 617, 583 sifariş), dördü də yağışlı. Ehtimal ki, Novruz bayramı və yağış üst-üstə düşüb (datada bayram sütunu yoxdur, bu yoxlanmayıb). Mart həm də ən çox yağışlı günü olan aydır (11 gün), ona görə gecikmə Martda ən yüksəkdir (33,4%).

**8. Yeni restoran sürətlə böyüyür.** Lavaş & Co 2025-ci ilin iyununda açılıb: İyunda 63, Dekabrda 639 sifariş (10 dəfə artım). 7 ayda 29 610,11 AZN gəlir gətirib.

### Bonus 1 (gözlənilməyən). Bir kuryerin reytinqi Avqustda birdən çökür
**K-017 İsmayılova Səma**nın reytinqi Yanvar–İyulda **4,59** idi (qalanlar kimi), Avqust–Dekabrda isə **3,16**-ya düşdü. Bu vaxt onun çatdırılma müddəti dəyişməyib: Avqust–Dekabrda 36,6 dəq, digər motosikletçilər 36,7 dəq (reytinqləri 4,60). Yəni səbəb **sürət deyil**. Ehtimal ki: davranış, yeməyin vəziyyəti, qablaşdırma və ya hesabdan başqasının istifadəsi. Datada şikayət sütunu yoxdur, səbəb yoxlanmayıb. Bu tapıntı Python-da tapıldı, Power BI-da isə drill-through səhifəsi ilə göstəriləcək.

### Bonus 2 (gözlənilməyən). Külək yalnız iki təkərliləri yavaşladır
Küləkli gündə motosiklet, moped və velosiped günəşli günə nisbətən **+5,9–6,2 dəq** gec çatdırır. Avtomobil isə **+0,1 dəq** (fərq yoxdur), piyada −0,6 dəq. Ehtimal ki, küləkdə iki təkərli nəqliyyatla sürmək çətin və təhlükəlidir.

![Külək və nəqliyyat](qrafikler/13_kulek_neqliyyat.png)

---

## Tövsiyələr (rəhbərlik üçün)

**1. Hava proqnozuna görə növbə planı.** Gecikmələrin 71,1%-i yağışlı/qarlı 68 günə düşür, həmin günlərdə sifariş 42% çox olur. Yağış proqnozu olan günlərdə və hər gün 19:00–21:00 (+6 dəq) əlavə **avtomobilli** kuryer çıxarmaq. Avtomobil küləkdən də təsirlənmir (+0,1 dəq).

**2. Piyada kuryerləri yalnız yaxın ünvanlara və ya velosipedə.** Piyadalar 9 305 sifariş daşıyıb və hər rayonda 7,7–8,8 dəq gec çatdırıb (gecikmə 37,1% vs avtomobil 18,9%). Velosipedə keçsələr, müddət ehtimal ki 36,8 dəq-ə (velosipedçilərin ortası) yaxınlaşar. Xəzər və Qaradağ (gecikmə 68,2% və 59,7%) üçün isə müştəriyə realist vaxt (məs. 55 dəq) göstərmək: reytinq 3,96 və 4,12-dir, səbəb gözlənti ilə reallıq arasındakı fərq ola bilər.

**3. K-017 ilə söhbət və müştəri rəylərinin yoxlanması.** Avqustdan bəri onun reytinqi 3,16-dır, qalan 79 kuryerin illik reytinqi isə 4,39–4,66 arasındadır. K-017 ildə 1 545 sifariş daşıyır, yəni hər gün müştərilərə təsir edir. Problem sürətdə deyil, ona görə səbəbi müştəri şikayətlərindən öyrənmək lazımdır.

---

## Rəqəmlərlə nəticə
| Göstərici | Dəyər |
|---|---|
| Ən çox sifariş verən rayon | Nəsimi, 18 587 (15,1%) |
| Ən yüklü saat | 20:00, 13 637 sifariş |
| Həftəsonu / iş günü (gündə) | 376 / 311 (+20,9%) |
| Ən yüklü ay | Dekabr, gündə 392 |
| Yağışlı vs günəşli gecikmə | 62,3% vs 6,7% |
| Gecikmələrin yağışlı/qarlı günlərə düşən payı | 71,1% |
| Xəzər vs Nəsimi orta müddət | 54,2 vs 30,5 dəq |
| Piyada vs avtomobil orta müddət | 44,2 vs 35,8 dəq |
| ≤30 dəq vs >60 dəq reytinq | 4,78 vs 3,02 |
| Ən çox gəlir gətirən restoran | Ulduz Suşi Bar, 122 006,59 AZN |
| K-017 reytinqi (Yan–İyl → Avq–Dek) | 4,59 → 3,16 |

## Yeni terminlər
- **Insight (nəticə)** — datadan çıxan, hərəkətə keçməyə dəyən tapıntı: rəqəm + müqayisə + səbəb ehtimalı.
- **Korrelyasiya** — iki şeyin birlikdə dəyişməsi. Səbəb-nəticə demək deyil.
- **Pik saat** — sifarişin ən çox olduğu saatlar (burada 19:00–20:59).
- **Gündə orta sifariş** — sifariş sayı ÷ gün sayı. Fərqli sayda günü olan qrupları (havalar, aylar) ədalətli müqayisə edir.
- **Gecikmə faizi** — çatdırılan sifarişlərin neçə faizi 45 dəqiqədən uzun çəkib.

## Təqdimatda belə deyə bilərsən
> Mən gecikmənin səbəbini axtaranda gördüm ki, ən böyük amil havadır: yağışlı günlər ilin beşdə biri qədərdir, amma gecikmələrin dörddə üçünə yaxını o günlərə düşür. Həm də yağışda sifariş 42% artır, yəni şirkət ən çətin gündə ən çox iş alır.
> İkinci amil ünvandır: Xəzərə sifariş Nəsimiyə nisbətən orta hesabla 24 dəqiqə gec çatır və müştərilər bunu reytinqlə cəzalandırır.
> Ən maraqlı tapıntım bir kuryerdir: onun reytinqi Avqustda birdən 4,6-dan 3,2-yə düşüb, amma sürəti dəyişməyib. Bu, rəhbərliyin yoxlamalı olduğu konkret problemdir.

## Power BI-da sən nə etməlisən
☐ Dashboard-u `04_dashboard_plani.md` ilə qur.
☐ Hər səhifədə vizualın rəqəmini bu faylla müqayisə et (məs. Hava vizualında Yağışlı = 62,3%).
☐ Qrafik 09 (müddət → reytinq) və 12 (K-017 aylar) şəkillərini təqdimatda istifadə et. K-017 qrafikini Power BI-da drill-through səhifəsində də görmək olar.

## Yoxlanmayanlar
- **Səbəblər yoxlanmayıb.** Bütün "ehtimal ki" cümlələri fərziyyədir. Datada tıxac, məsafə, bayram, şikayət sütunları yoxdur.
- **45 dəqiqəlik gecikmə həddi** bizim seçimimizdir. Başqa hədd seçilsə, faizlər dəyişər (sıralama ehtimal ki dəyişməz, bu yoxlanmayıb).
- **Novruz** (20–24 mart) datada yoxdur, ümumi bilgiyə əsaslanır.
- Restoranlar arasındakı kiçik ləğv fərqləri (3,3%–5,3%) təsadüf ola bilər. Bunu yoxlamaq üçün statistik test etmədik.
- Qrafiklər Python-da çəkilib. Power BI-da eyni vizual bir az fərqli görünəcək, amma rəqəmlər eyni olmalıdır.
