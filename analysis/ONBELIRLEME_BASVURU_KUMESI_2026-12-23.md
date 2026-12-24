# Ön-belirleme eki: başvuru kümesi, eşik kuralı ve gerçek kazanç senaryoları

23 Ara 2026 · Claude Code (Opus 5.6 ana oturum) · betik `77_m1_reference_sets.py` yazılmadan ve koşulmadan önce. `ONBELIRLEME_DENETIM_SINIRLARI_2026-12-23.md` belgesinin devamı (H bloğu). A–G sonuçları görüldükten ve bir taslak gözden geçirildikten SONRA eklendi; keşifseldir. Bilinenler: 25 ortak sistemde RMSE 9,4 / 12,6 / 10,4 / 10,4 (`al_fit.csv`), 47 ortak sistemde 2025 RMSE'si 14,0 (`al_fixed_set.csv`). Bilinmeyenler: bu kümelerdeki eşikler.

Gerekçe: (1) bütün katılımcılarla bulunan eşiklerin döngüden döngüye farkı kısmen kimin katıldığından doğuyor; (2) değişim denetimi 47 sistemi karşılaştırıyor, ama 2025 hattı ve RMSE'si 84 sistemden geliyor; (3) eşiğin RMSE'nin katı olması ayrı bir sonuç olarak türetilip sınanmalı; (4) gerçek kazancın aktarımı tek bir tahminle değil, bir aralıkla gösterilmeli.

## H1. Düzey denetimi, sabit sistemler

- 2003, 2012, 2015 ve 2025'in dördünde de bulunan 25 sistem; hat her döngüde yalnız bu sistemlerle uydurulur; doğrusal; A bloğunun işaretleme kuralı (alttan sıra/n ≤ 0,10; n = 25'te en alttaki 2 sistem). λ ∈ {0; 0,25}.
- Ek olarak 2015 ve 2025'in 47 ortak sistemi.
- Rapor: Δ50, Δ80, 24 puanda işaretlenen pay, çekirdek puanı cinsinden RMSE.

## H2. Değişim denetimi, sabit sistemler

- 2015 ve 2025 hatlarının ikisi de aynı 47 sistemle (OECD: 35) uydurulur. Koşulsuz ve koşullu (PRESS), puan ve RMSE birimi, λ ∈ {0; 0,25}.

## H3. Aralıklar

- H1 ve H2'nin λ = 0 hücreleri için G bloğunun tam yeniden örneklemesi, B = 10.000, %95 yüzdelik aralık. Kapı: çekilişsiz koşu, betik 71'in enjeksiyon işlevinin aynı küme için verdiği bütün Δ paylarını birebir üretmelidir.

## H4. Eşik kuralı

- Türetme: denetlenen istatistiğin sistemler arası dağılımı normal ve SS'si σ, bir puan şişmenin istatistikte yarattığı düşüş s ise işaretlenme payı Φ(z₀,₁₀ + sΔ/σ) olur; Δ50 = 1,28 σ/s, Δ80 = 2,12 σ/s.
- s: düzey denetiminde ve puan birimli koşulsuz değişim denetiminde b − λ; puan birimli koşullu denetimde b − λ + γ (γ: artık değişiminin, başlangıç düzeyi de regresyondayken, çekirdek kazancı üzerindeki eğimi). σ: düzeyde artığın, koşulsuzda artık değişiminin, koşulluda PRESS hatasının SS'si (hepsi enjeksiyonsuz veride).
- Her hücrede gözlenen Δ80'in kuralın verdiği değere oranı raporlanır. RMSE birimli değişim denetimlerinde kural sınanmaz (enjeksiyon RMSE'nin kendisini de değiştirir).

## H5. Gerçek kazanç senaryoları

- τ = b + g, g ∈ {0; −0,1; −0,2; −0,3}: 15 ve 50 puanlık gerçek kazanç enjekte edildiğinde koşulsuz ve koşullu denetimlerin işaretlediği pay; hem 84 sistemlik hem 47 sistemlik hatla. Tahmin edilen eğim (−0,28; aralık −0,47 ile −0,09) bu ızgaranın içinde bir nokta olarak yorumlanır.

## H6. Türkiye'nin sabit kümedeki sıraları

- 47 (35) sistemlik hatlarla koşulsuz ve koşullu sıralar, puan ve RMSE birimi. Yalnız betimleyici.

## Raporlama kuralları

- İki başvuru kümesi yan yana verilir: bütün katılımcılar ve sabit sistemler. Hangisinin eşiği düşük çıkarsa çıksın ikisi de yazılır; özet tek kümeye dayanmaz.
- Ölçüt (24 puan) ile kıyas: Δ80'in %95 aralığı 24'ün tamamen üstündeyse «üstünde», tamamen altındaysa «altında», 24'ü kapsıyorsa «yakınında» ya da «ayırt edilemiyor» denir.
- A bloğunun değişim eşikleri (2025 hattı 84 sistemden) raporda kalır; önceden belirlenmiş olan odur.

## I. Tekrarlanan alan kıyası (H'nin B = 200'lük deneme koşusu görüldükten SONRA, bu bloğun koşusundan ÖNCE eklendi)

Soru: denetim alanı her döngüde değişmeseydi (aynı çerçeve, ortak maddeler) değişim denetiminin eşiği nereye inerdi?

- I1. Her çekirdek alan d ∈ {matematik, okuma, fen} sırayla denetim alanı yapılır; çekirdek, öteki iki alanın ortalamasıdır. Aynı 47 sistem, 2015 ve 2025, iki hat da bu 47 sistemle; doğrusal. Veri: `data/derived/pisa_scores_wide.csv` (OECD'nin yayımladığı eğilim ortalamaları).
- Rapor: artıkların döngüler arası korelasyonu, artık değişiminin SS'si, Δ50 ve Δ80 (2025 düzeyi; koşulsuz ve koşullu değişim, puan; λ = 0) ve H3'teki aralıklar.
- I2. Yenilikçi alanın aynı 47 sistemdeki korelasyonu yanına yazılır. H4'teki kuralla şu hesap verilir: σ₂₀₁₅ ve σ₂₀₂₅ aynı kalırken koşullu Δ80'in 24'e inmesi için gereken döngüler arası korelasyon.
- Yorum sınırı: çekirdek alanlar bağımsız bir denetim değildir (üçü de aynı biçimde şişebilir). Kıyas yalnız kararlılığın eşiği ne kadar indirebileceğini gösterir ve bir alt sınırdır; yeni bir alan tekrarlanınca bu kadar kararlı olmayabilir.
- I3 (I1'in B = 100'lük deneme koşusu görüldükten sonra, son koşudan önce eklendi). Yeniden ifade: puan birimli koşullu denetim cebirsel olarak ΔI = α + τΔC + δC₂₀₁₅ + e regresyonunun birini-dışarıda hatasıdır (I yenilikçi alan, C çekirdek ortalaması); hatlar hangi sistemlerle uydurulursa uydurulsun sonuç aynıdır, çünkü iki hat arasındaki fark ΔC ve C₂₀₁₅'in doğrusal birleşimidir. Betik bunu kapı olarak sınar. τ̂ ve HC3 %95 aralığı verilir (47 sistem; Türkiye'siz 46; OECD 35).
- I4 (aynı anda eklendi). Eşlemeli farklar: aynı sistem kümesini kullanan hücreler aynı çekilişleri paylaşır. (a) 25 sistemde Δ80(2012) − Δ80(2003, 2015, 2025 ortalaması); (b) 47 sistemde koşullu denetim, puan: Δ80(yenilikçi alan) − Δ80(tekrarlanan alan), üç alanın her biri ve ortalaması. %95 yüzdelik aralık, B = 10.000.
