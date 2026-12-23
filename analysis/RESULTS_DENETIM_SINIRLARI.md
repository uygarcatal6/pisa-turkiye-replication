# RESULTS — Yenilikçi alan denetiminin sınırları (blok A–G)

23 Ara 2026 · betikler `71`, `71b`, `73`, `74`, `75`, `75b`, `76` (şekiller `72`) · plan `analysis/ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md` · çıktı `data/derived/audit_limits/`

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
