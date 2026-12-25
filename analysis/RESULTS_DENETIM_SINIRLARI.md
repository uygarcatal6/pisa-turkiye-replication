# RESULTS — Yenilikçi alan denetiminin sınırları (blok A–K)

23 Ara 2026, §12 25 Ara 2026 · betikler `71`, `71b`, `73`, `74`, `75`, `75b`, `76`, `77`, `78`, `79`, `80` (şekiller `72`) · planlar `analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md` (A–G) ve `analysis/ONBELIRLEME_BASVURU_KUMESI_2026-12-23.md` (H, I); J'nin ve K'nin planı yok · çıktı `data/derived/audit_limits/`

**Durum:** hepsi Türkiye sonuçları görüldükten sonra tasarlandı (sonradan). Her blok kendi koşusundan önce, bir önceki bloğun sonucu görüldükten sonra yazıldı. Bu dosyadaki sayılar (§9 dışında) `data/derived/audit_limits/` altındaki çıktılardandır.

## 1. Soru

Bir sistemin çekirdek ortalamasına Δ puan şişme eklenirse denetim (sıra/n ≤ 0,10) onu ne zaman işaretler? Δ50 ve Δ80, sistemlerin en az %50'sinin ve %80'inin işaretlendiği ilk Δ'dır (0–150). λ, eklenen puanın yenilikçi alana geçen payıdır.

## 2. Eşikler (A ve G1; bütün katılımcılar, doğrusal, λ = 0; yeniden örnekleme sayısı B = 10.000)

| Denetim | n | Δ50 | Δ80 [%95, tam yeniden örnekleme] | Blok A aralığı (başvuru sabit; kullanılmaz) | 24 puanda işaretlenen (%) | Δ80, λ = 0,25 |
| :--- | ---: | ---: | :--- | :--- | ---: | ---: |
| Düzey 2003 | 36 | 14 | 19 [15; 23] | [16; 22] | 94 | 24 |
| Düzey 2012 | 41 | 34 | 41 [27; 58] | [37; 48] | 41 | 56 |
| Düzey 2015 | 47 | 16 | 24 [19; 30] | [20; 29] | 83 | 32 |
| Düzey 2022 | 61 | 37 | 54 [31; 74] | [49; 58] | 21 | 73 |
| Düzey 2025 | 84 | 28 | 39 [28; 51] | [35; 43] | 36 | 51 |
| Koşulsuz değişim, RMSE birimi 2015→2025 | 47 | 30 | 48 [35; 60] | [43; 52] | 43 | 64 |
| Koşulsuz değişim, puan 2015→2025 | 47 | 22 | 34 [26; 40] | [31; 35] | 53 | 45 |
| Koşullu değişim, RMSE birimi 2015→2025 | 47 | 37 | 69 [43; >150] | [62; 86] | 36 | 121 |
| Koşullu değişim, puan 2015→2025 | 47 | 27 | 44 [30; 67] | [37; 55] | 45 | 70 |

Öteki örneklem ve biçimler: `al_thresholds.csv`, `al_threshold_boot.csv`. İşaret eşiği 0,05 ve 0,20 olunca düzey denetimlerinin Δ80'i: 2003: 21 / 16; 2012: 53 / 29; 2015: 27 / 22; 2022: 68 / 33; 2025: 50 / 27.

## 3. Uygulama biçimi (mode) 2012 (D, F5, G2; 31 sistem)

| Çekirdek | RMSE kâğıt → bilgisayar | R² | Δ80 | Δ80 farkı [%95] | Kalıntı varyansında azalma (%) [%95] |
| :--- | :--- | :--- | :--- | :--- | :--- |
| matematik + okuma | 15,6 → 6,3 | 0,85 → 0,98 | 46 → 17 | 29 [10; 47] | 83 [68; 91] |
| matematik | 15,9 → 9,0 | 0,85 → 0,95 | 50 → 20 | 30 [11; 47] | 68 [51; 81] |

Şanghay eklenince (32 sistem) Δ80 62 → 19; Şanghay'ın artığı −41,9 → −12,4.

## 4. Aktarım eğimi, 2015→2025 (B, F1, F2)

| Örneklem | Biçim | Türkiye | n | Eğim [%95, HC3] | Ölçme hatası düzeltilmiş [%95] |
| :--- | :--- | :--- | ---: | :--- | :--- |
| bütün | doğrusal | var | 47 | −0,28 [−0,47; −0,09] | −0,28 [−0,50; −0,06] |
| bütün | doğrusal | yok | 46 | −0,26 [−0,53; 0,00] | −0,27 [−0,53; −0,01] |
| bütün | karesel | var | 47 | −0,13 [−0,37; 0,11] | −0,13 [−0,31; 0,16] |
| bütün | karesel | yok | 46 | −0,05 [−0,31; 0,21] | −0,04 [−0,31; 0,21] |
| OECD | doğrusal | var | 35 | −0,27 [−0,47; −0,07] | −0,28 [−0,50; −0,01] |
| OECD | doğrusal | yok | 34 | −0,24 [−0,57; 0,10] | −0,24 [−0,58; 0,09] |
| OECD | karesel | var | 35 | −0,26 [−0,43; −0,08] | −0,26 [−0,49; −0,02] |
| OECD | karesel | yok | 34 | −0,25 [−0,56; 0,06] | −0,25 [−0,56; 0,06] |

Sabit örneklem (47 sistem, iki hat da bu sistemlerle): eğim −0,26 [−0,45; −0,07]. Öteki döngünün çekirdeği ikinci değişken olunca katsayısı 2025 alanında 0,22 [−0,08; 0,51], 2015 alanında 0,05 [−0,19; 0,29]. Planın yorum kuralı (F): eğim ana kestirime yakın ve iki katsayı da pozitif; ama iki aralık da sıfırı kapsıyor.

Eğimin iki terimi (betik 76; iki hat aynı 47 sistemle): 2025 artığının 2015 çekirdeğiyle ilişkisinden −0,22, 2015 artığının 2025 çekirdeğiyle ilişkisinden −0,04.

## 5. Kararlılık (C, E1, E2)

Artıkların döngüler arası Pearson ilişkisi, bütün katılımcılar: −0,26 ile 0,43 arası; 2015–2025 0,35 [0,11; 0,56]; 2022–2025 0,06. Artığın güvenirliği 0,974–0,997. 25 ortak sistemde RMSE: 2003 9,4, 2012 12,6, 2015 10,4, 2025 10,4.

Kalıcılık: 2003, 2015 ve 2025'in üçünde bulunan 32 sistemden artığı her döngünün TAM örnekleminde en alttaki beşte birde olan yalnız Türkiye. Hatlar yalnız bu 32 sistemle uydurulunca (betik 76) Türkiye'nin sırası 1, 7 ve 1; üç döngüde de en alttaki beşte birde olan sistem 0.

## 6. Gerçek kazançta yanlış işaret (E3; bütün, doğrusal)

| Denetim | Kazanç 0 (%) | Kazanç 50 puan (%) |
| :--- | ---: | ---: |
| Koşullu değişim, puan | 9 | 4 |
| Koşullu değişim, RMSE birimi | 9 | 4 |
| Düzey 2025 | 10 | 19 |
| Koşulsuz değişim, puan | 9 | 32 |
| Koşulsuz değişim, RMSE birimi | 9 | 21 |

## 7. Sayımlar ve veri denetimleri (F3, betik 74)

- 2015→2025 çekirdek değişimi: 47 sistemden 8'i yükseldi, 2'si 10 puandan çok; en büyükler Türkiye 51, BAE 15. Beş döngüde birleşim 86 sistem.
- Yayımlanan ortalamalarla karşılaştırma: 2003 problem çözme 34/36 (Yunanistan ve İtalya 0,5 puan altta), 2012 40/41 (Brezilya 425,0, yayımlanan 428; nedeni bulunamadı), 2015 50/50, 2025 en çok 0,003 fark (83 sistem).

## 8. Sapmalar ve uyarılar

- Blok A'nın Δ aralıkları başvuru kümesini sabit tutuyordu ve belirsizliği eksik gösteriyordu; blok G bunların yerine geçti (kural koşudan önce yazıldı). Nokta kestirimleri değişmedi.
- Blok G önce B = 2.000 ile koştu; bağımsız yeniden hesap bir üst sınırın oynak olduğunu gösterince (§9) B artırıldı (planda G3, koşudan önce). İlk 2.000 örneklem aynıdır.
- Koşullu denetimin RMSE birimindeki Δ80'inde üst sınır 150'nin üstündedir: örneklemlerin %9'unda %80'e hiç ulaşılmıyor.
- Karesel biçimde büyük eklemeler eğriyi kendine çeker; işaretlenen sistem daha büyük Δ'da işaretini kaybedebilir.
- 2022 alanı 0–60 ölçeklidir; λ ve RMSE çekirdek puanına çevrilerek karşılaştırılır.

## 9. Doğrulama

Sayılar, betikler ve çıktılar görülmeden, ayrı yazılmış bir kodla (bu depoda değil) ham tablolardan yeniden hesaplandı (23 Ara 2026). 29 maddeden 27'si aynı çıktı. Koşullu denetimin puan cinsinden üst sınırı B = 2.000'de oynaktı (64; yeniden hesapta 66–68); B 10.000'e çıkarıldı, yeni değer 67. OECD örneklemlerinde Δ80 / RMSE oranı 2,26–2,84'tür. Kalıcılık ölçütü tam örneklem sıralarına göredir; hatlar yalnız 32 ortak sistemle uydurulunca hiçbir sistem ölçütü karşılamaz (betik 76). Ardından çıktılardan kurulan özet tablolar (eşikler, işaret kuralı, kararlılık, uyum, uygulama biçimi, aktarım eğimi, gerçek kazanç) aynı yolla karşılaştırıldı: 893 hücrenin 885'i aynı. Kalan sekizin üçü güvenirliktir (yeniden hesabın formülü yaklaşık; fark en çok 0,0011), beşi sıra korelasyonunun aralık sınırıdır (2.000 örneklemin oynaklığı, ±0,03).

## 10. Başvuru kümesi, eşik kuralı, gerçek kazanç ve tekrarlanan alan (H, I; betik 77, 78)

Bir taslak gözden geçirildikten sonra eklendi. B = 10.000; kapılar: 1 eğriler betik 71 = betik 75; 2 bütün katılımcı eşikleri al_thresholds.csv; 3 RMSE al_fixed_set.csv; 4 koşullu denetim = ΔI regresyonu: geçti. §2'deki değişim eşikleri (2025 hattı 84 sistemden) önceden belirlenen hâldir.

| Küme | Denetim | n | RMSE (çekirdek puanı) | Δ50 [%95] | Δ80 [%95] | 15 / 24 puanda (%) | Δ80, λ = 0,25 |
| :--- | :--- | ---: | ---: | :--- | :--- | :--- | ---: |
| 25 sistem (dört döngü) | Düzey 2003 | 25 | 7,8 | 13 [7; 18] | 19 [12; 23] | 64 / 92 | 24 |
| 25 sistem (dört döngü) | Düzey 2012 | 25 | 12,8 | 20 [11; 43] | 29 [19; 54] | 40 / 64 | 39 |
| 25 sistem (dört döngü) | Düzey 2015 | 25 | 10,0 | 12 [7; 21] | 20 [14; 31] | 60 / 84 | 26 |
| 25 sistem (dört döngü) | Düzey 2025 | 25 | 9,3 | 16 [6; 41] | 21 [11; 51] | 44 / 88 | 28 |
| 47 sistem (2015, 2025) | Düzey 2015 | 47 | 10,9 | 16 [9; 21] | 24 [19; 30] | 47 / 83 | 32 |
| 47 sistem (2015, 2025) | Düzey 2025 | 47 | 14,9 | 32 [11; 41] | 42 [20; 54] | 15 / 19 | 58 |
| 47 sistem (2015, 2025) | Koşulsuz değişim, RMSE birimi 2015→2025 | 47 | – | 20 [13; 38] | 37 [29; 56] | 45 / 57 | 51 |
| 47 sistem (2015, 2025) | Koşulsuz değişim, puan 2015→2025 | 47 | – | 22 [14; 31] | 34 [27; 43] | 40 / 60 | 47 |
| 47 sistem (2015, 2025) | Koşullu değişim, RMSE birimi 2015→2025 | 47 | – | 27 [15; 66] | 48 [33; >150] | 43 / 49 | 81 |
| 47 sistem (2015, 2025) | Koşullu değişim, puan 2015→2025 | 47 | – | 27 [16; 43] | 44 [30; 67] | 30 / 45 | 70 |
| 35 OECD üyesi | Koşulsuz değişim, RMSE birimi 2015→2025 | 35 | – | 24 [11; 40] | 37 [20; 58] | 37 / 51 | 56 |
| 35 OECD üyesi | Koşulsuz değişim, puan 2015→2025 | 35 | – | 24 [12; 39] | 35 [24; 50] | 37 / 51 | 53 |
| 35 OECD üyesi | Koşullu değişim, RMSE birimi 2015→2025 | 35 | – | 33 [13; 65] | 56 [23; >150] | 20 / 37 | 108 |
| 35 OECD üyesi | Koşullu değişim, puan 2015→2025 | 35 | – | 33 [14; 46] | 46 [27; 71] | 20 / 37 | 76 |

**Eşik kuralı (H4).** Δ80 ≈ 2,12 σ/s. 21 ayrı birleşimde enjeksiyonla bulunan Δ80, kuralın verdiğinin 0,96–1,36 katı (ortanca 1,13): kural biraz iyimser.

**25 sistemde 2012'nin farkı (I4).** Δ80(2012) − öteki üç döngünün ortalaması = 9 [−7; 35]; aralık sıfırı kapsıyor.

**Aktarım oranı τ (I3; koşullu denetimin arkasındaki regresyon).** 47 sistem 0,68 [0,47; 0,88]; Türkiye hariç 46 0,70 [0,42; 0,97]; 35 OECD üyesi 0,60 [0,37; 0,82]. 2025 hattının eğimi (47) 0,94.

**Gerçek kazanç, 50 puan (H5; 47 sistem, işaretlenen %).** Aktarım açığı 0 / 0,1 / 0,2 / 0,3 iken: koşulsuz değişim, puan 9 / 13 / 28 / 40; koşullu değişim, puan 2 / 2 / 4 / 9; koşulsuz değişim, RMSE birimi 9 / 23 / 38 / 47; koşullu değişim, RMSE birimi 2 / 4 / 4 / 11.

| Denetim alanı (I1; 47 sistem) | Artıkların 2015–2025 ilişkisi | Δ80 koşulsuz | Δ80 koşullu | Koşullu, 24 puanda (%) | Yenilikçi alanla fark, koşullu Δ80 [%95] |
| :--- | ---: | ---: | ---: | ---: | :--- |
| yenilikçi alan | 0,37 | 34 | 44 | 45 | – |
| matematik | 0,79 | 15 | 16 | 96 | 28 [12; 49] |
| okuma | 0,57 | 30 | 20 | 98 | 24 [11; 48] |
| fen | 0,64 | 15 | 15 | 96 | 29 [14; 51] |

Üç alanın ortalamasıyla fark 27 [13; 49]. Koşullu Δ80'in 24'e inmesi için yenilikçi alanın artıkları döngüler arasında 0,83 ilişkili olmalı (şimdi 0,37).

**2012'nin ulusal okumaları (betik 78; 31 sistem, artık ve alttan sıra, çekirdek kâğıtta → bilgisayarda).** Polonya −37,5 (1.) → −4,2 (10.); İspanya −9,7 (8.) → 4,3 (22.); BAE −31,3 (2.) → −10,5 (3.); Macaristan −26,0 (3.) → −2,8 (11.); İsrail −24,7 (4.) → −1,5 (13.). Polonya'nın çekirdeği bilgisayarda 35 puan düşük; 31 sistemin ortalama farkı −0,6.

**Türkiye'nin sıraları, hatlar sabit kümeyle (H6).** 47 sistem (2015, 2025), koşulsuz değişim, puan: 3/47; 47 sistem (2015, 2025), koşulsuz değişim, RMSE birimi: 7/47; 47 sistem (2015, 2025), koşullu değişim, puan: 20/47; 47 sistem (2015, 2025), koşullu değişim, RMSE birimi: 26/47; 35 OECD üyesi, koşulsuz değişim, puan: 2/35; 35 OECD üyesi, koşulsuz değişim, RMSE birimi: 1/35; 35 OECD üyesi, koşullu değişim, puan: 13/35; 35 OECD üyesi, koşullu değişim, RMSE birimi: 9/35.

**Doğrulama.** Bu bölümün sayıları da, betikler ve çıktılar görülmeden, ayrı yazılmış bir kodla (bu depoda değil) ham tablolardan yeniden hesaplandı (23 Ara 2026). Çıktılardan kurulan özet tabloların 830 nokta değerinin hepsi aynı çıktı. 108 aralık sınırının (yeniden hesapta B = 1.000) 106'sı en çok 2,1 puan farklıydı; RMSE birimli koşullu denetimde Δ50'nin iki üst sınırı 5 ve 6 puan farklıydı.

## 11. İki kıyas, aynı sistemlerle (J; betik 79)

Önceden yazılmış plan yok; sonuçların açıklaması denetlenirken, öteki bütün sonuçlar görüldükten sonra eklendi. B = 10.000. Soru 1: 2022'nin yüksek eşiği katılanlardan mı, alandan mı? Soru 2: değişim denetimi, düzey denetimiyle aynı 25 sistemde de daha mı zayıf?

| Küme | Döngü | n | RMSE (çekirdek puanı) [%95] | R² | Δ50 [%95] | Δ80 [%95] | 15 / 24 puanda (%) |
| :--- | :--- | ---: | :--- | ---: | :--- | :--- | :--- |
| 19 sistem (beş döngü) | 2003 | 19 | 7,4 [4,6; 9,4] | 0,97 | 14 [7; 20] | 22 [13; 30] | 53 / 89 |
| 19 sistem (beş döngü) | 2012 | 19 | 14,3 [8,8; 17,8] | 0,88 | 37 [11; 56] | 52 [22; >150] | 5 / 16 |
| 19 sistem (beş döngü) | 2015 | 19 | 9,2 [4,8; 11,3] | 0,94 | 18 [7; 22] | 26 [12; 33] | 37 / 79 |
| 19 sistem (beş döngü) | 2022 | 19 | 29,2 [9,2; 109,8] | 0,56 | 69 [12; >150] | >150 [25; >150] | 11 / 11 |
| 19 sistem (beş döngü) | 2025 | 19 | 7,8 [4,4; 9,7] | 0,94 | 17 [8; 25] | 23 [12; 35] | 37 / 84 |
| 38 sistem (2015, 2022, 2025) | 2015 | 38 | 10,6 [8,5; 12,2] | 0,94 | 17 [8; 22] | 25 [19; 30] | 45 / 76 |
| 38 sistem (2015, 2022, 2025) | 2022 | 38 | 27,2 [17,0; 37,6] | 0,72 | 57 [24; 75] | 78 [39; 108] | 13 / 16 |
| 38 sistem (2015, 2022, 2025) | 2025 | 38 | 14,3 [10,0; 17,7] | 0,89 | 33 [12; 39] | 41 [20; 54] | 13 / 18 |

2022'nin hatası aynı 19 sistemde 2003, 2015 ve 2025 ortalamasının 3,6 katı [1,2; 16,4], 38 sistemde 2015 ve 2025 ortalamasının 2,2 katı [1,3; 3,4]. Yüksek eşik demek ki yalnız kimin katıldığından gelmiyor. 19 sistemde en çok bir sistem işaretlenebilir (%5): eşikler öteki kümelerle kıyaslanmaz, hatalar kıyaslanır. 19 sistemlik kümede 2022'nin eğimi çekilişlerin %0,7'sinde sıfır ya da altında; bu çekilişlerde hata sonsuz sayıldı.

Kümeyi sabitlemek tek başına yetmiyor: 47 sistemde Δ80 2015'te 24, 2025'te 42 puan (§10); 25 sistemde 20 ve 21.

**Aynı 25 sistemde düzey ve değişim.** Düzey 2025: Δ80 21 [11; 51], 24 puanda %88. 2015→2025: koşulsuz değişim, puan 35 [21; 52], 24 puanda %44; koşulsuz değişim, RMSE birimi 52 [18; >150], 24 puanda %40; koşullu değişim, puan 42 [24; 74], 24 puanda %44; koşullu değişim, RMSE birimi 78 [22; >150], 24 puanda %44.

**Değişim eksi düzey (2025), Δ80 farkı, eşlemeli çekilişler.** 25 sistem (dört döngü): koşulsuz puan 14 [−7; 27], koşullu puan 21 [−13; 54]; 47 sistem (2015, 2025): koşulsuz puan −8 [−18; 13], koşullu puan 2 [−12; 32]. Dört aralık da sıfırı kapsıyor: aynı sistemlerde değişim denetiminin düzey denetiminden daha çok puan istediği gösterilmiş değil.

**Doğrulama.** Bu bölümün sayıları da, betikler ve çıktılar görülmeden, ayrı yazılmış bir kodla (bu depoda değil) ham tablolardan yeniden hesaplandı (23 Ara 2026). 112 nokta değerinin hepsi aynı çıktı. Eşiklerin ve farkların 64 aralık sınırı (yeniden hesapta B = 2.000) en çok 3 puan, 2022 oranının sınırları en çok %14 farklıydı.

## 12. 47 sistemde eşik neden yükseliyor (K; betik 80)

Önceden yazılmış plan yok; 25 Ara 2026'da, öteki bütün sonuçlar görüldükten sonra eklendi. Betimsel: aralık ya da sınama yok. Hatlar 47 sistemle; düzey denetiminin Δ80'i 24 puandan 42'ye çıkıyor (§10).

| Sistemler | n | Artıkların kareort. kökü, 2015 | 2025 | En alttaki artık, 2015 | 2025 |
| :--- | ---: | ---: | ---: | :--- | :--- |
| 25 sistem (dört döngü) | 25 | 10,3 | 11,1 | ITA −16,4 | TUR −33,2 |
| Öteki 22 sistem | 22 | 10,7 | 16,1 | LTU −17,4 | MNE −32,0 |
| 47 sistem | 47 | 10,5 | 13,7 | LTU −17,4 | TUR −33,2 |

Hata en çok 22 sistemde büyüyor. 2025'te 5 sistem hattın 25 puandan fazla altında (TUR −33,2, MNE −32,0, HRV −28,9, BRA −27,4, ISR −25,9); 2015'te böyle bir sistem yok (en alttaki LTU −17,4). En alttaki %10 dört sistemdir; bu yüzden bir başka sistemin işaretlenmesi için 2025'te çok daha fazla düşmesi gerekir.

**Doğrulama.** Bu bölümün sayıları da, betik ve çıktısı görülmeden, ayrı yazılmış bir kodla (bu depoda değil) yeniden hesaplandı (25 Ara 2026). Altı kare ortalama kökü, 2025'te hattın 25 puandan fazla altında kalan beş sistem ve 2015'in en alttaki artığı aynı çıktı; 94 artığın farkı 10⁻¹²'nin altında.
