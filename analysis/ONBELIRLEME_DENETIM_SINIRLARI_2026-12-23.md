# Ön-belirleme: yenilikçi alan denetiminin sınırları

23 Ara 2026 · Claude Code (Opus 5.6 ana oturum) · betik `71_m1_audit_limits.py` yazılmadan ve koşulmadan önce. Bütün bu analizler ana sonuçlar görüldükten SONRA eklendi.

## A. Enjeksiyon testi (her sistem sırayla denetlenir)

Soru: herhangi bir sistemin çekirdek ortalamasına Δ puan şişme eklenirse denetim onu ne sıklıkla işaretler?

- Düzey denetimi, döngü t ∈ {2003, 2012, 2015, 2022, 2025}: sistem i için C_i ← C_i + Δ, I_i ← I_i + λΔ (0–60 ölçekli 2022 yaratıcı düşünme alanında λ·b̂·Δ); doğru yeniden uydurulur; i'nin artığının alttan sırası/n ≤ 0,10 ise işaretlenir.
- Değişim denetimi 2015→2025: aynı ekleme yalnız 2025 ortalamalarına; 2025 kesiti yeniden uydurulur; (i) koşulsuz: artık değişiminin sırası, puan ve RMSE birimi; (ii) koşullu: ΔC ve C0 üzerine regresyonda birini-dışarıda hata (PRESS) sırası ve dış-studentize sıra; ΔC_i de Δ kadar büyür.
- Izgara Δ = 0, 1, …, 150; λ ∈ {0; 0,25; 0,5}; örneklem {bütün, OECD} × biçim {doğrusal, karesel}. Ana satır: bütün katılımcılar, doğrusal, λ = 0.
- Rapor: işaretlenen sistemlerin payı (Δ = 0, 10, 20, 24, 30, 40, 50, 60, 80, 100) ve Δ50, Δ80 = payın ilk kez 0,50 / 0,80'e ulaştığı Δ. Aralık: denetlenen sistemler üzerinde bootstrap (B = 2.000, tohum 20261223; başvuru kümesi sabit).
- Kıyas çizgisi: 24 puan, PISA 2000 maddeleriyle yapılan yarı deneyde ölçülen en büyük koçluk etkisi (Brunner vd., 2007).

## B. Aktarım eğimi ve ölçme hatası

- Artık değişiminin (puan) çekirdek değişimi üzerindeki basit eğimi, 2015→2025 ve 2003→2025; HC3 %95 aralık; Türkiye'li ve Türkiye'siz; dört örneklem × biçim hücresi.
- 2015→2025 için ölçme hatası düzeltmesi (moment): (s_xy − ort. hata kovaryansı) / (s_xx − ort. hata varyansı). Hata kovaryansı: ρ_t·se_I·se_C − b_t·se_C², iki döngünün toplamı; SE ve ρ betik 43 mikroveri önbelleğinden. Aralık: sistem bootstrap'ı (B = 5.000).
- Yorum kuralı: düzeltilmiş eğimin aralığı sıfırı kapsıyorsa sonuç «ölçme hatasından ayırt edilemiyor» diye okunur.

## C. Artığın döngüler arası kararlılığı

- Beş döngünün bütün/doğrusal (ve OECD/doğrusal) artıkları arasında Pearson ve Spearman ilişkisi, sistem bootstrap'ı %95 aralığı (B = 5.000); her çiftin n'i.
- Artığın güvenirliği: 1 − ort.(bootstrap SE²)/varyans; 2003, 2012, 2015, 2025.
- RMSE: kendi örnekleminde ve dört döngünün (2003, 2012, 2015, 2025) hepsinde bulunan ortak sistemlerde yeniden uydurularak.

## D. Mode uyumsuzluğunun bedeli (2012)

- Hem kâğıtta hem bilgisayarda matematik ve okuma alan sistemlerde problem çözme, (i) kâğıt çekirdek, (ii) bilgisayar çekirdeği (matematik + okuma ortalaması) üzerine doğrusal uydurulur; RMSE, R², eğim ve A bloğundaki Δ50 / Δ80 karşılaştırılır. Aynısı yalnız matematikle.
- Kâğıt artığı ile mode farkı arasındaki ilişki.

## Kapılar

1. Her döngünün yeniden uydurma artığı kayıtlı artıkla 1e-6 içinde (2022'de 1e-4).
2. Δ = 0'da Türkiye'nin sıraları kayıtlı sıralarla aynı (düzey: 1/36, 13/41, 5/47, 5/84; koşullu d_sd bütün/doğrusal 36/47, OECD 9/35).
3. Δ = 0'da işaretlenen pay ⌊0,10·n⌋/n.

## E. SONRADAN EK (23 Ara 2026, betik 71'in ilk koşusundan SONRA, betik `71b_m1_audit_limits_ek.py`)

Bu blok A–D sonuçları görüldükten sonra eklendi. (Bu bölüm eklenmeden önceki dosyanın sha256'sı `data/derived/audit_limits/al_summary.json` içindedir.)

- E1. Sabit başvuru kümesi: dört döngünün (2003, 2012, 2015, 2025) hepsinde bulunan 25 sistemle yeniden uydurulan artıklar; Türkiye'nin artığı ve sırası. Aynısı 2015 ve 2025 için 47 ortak sistemle.
- E2. Kalıcılık: mode eşleşen üç döngüde (2003, 2015, 2025) bulunan sistemlerin döngü içi yüzdelik sıraları; üçünde de en alttaki beşte birde kalanlar; ortalama yüzdelikte Türkiye'nin yeri.
- E3. Gerçek kazançta yanlış işaret: çekirdeği Δ puan GERÇEKTEN yükselen ve bunun ortalama oranda (τ = b + B bloğundaki basit eğim) yenilikçi alana geçtiği bir sistem, koşulsuz değişim denetiminde ve 2025 düzey denetiminde ne sıklıkla işaretlenir (λ = τ ile A bloğunun aynısı).

## F. SONRADAN EK 2 (23 Ara 2026, A–E görüldükten SONRA, betik `73_m1_transfer_kontrol.py` yazılmadan ve koşulmadan önce)

Soru: B bloğundaki negatif eğim artığın tanımından mı doğuyor?

- F1. Sabit örneklem: iki döngü de yalnız ortak sistemlerle (47; OECD 35) yeniden uydurulur. Bu durumda her artık kendi döngüsünün çekirdeğine TAM diktir; artık değişiminin çekirdek değişimi üzerindeki eğimi (HC3 %95) Türkiye'li ve Türkiye'siz verilir.
- F2. Öteki döngünün çekirdeği: I_2025 ~ C_2025 + C_2015 ve I_2015 ~ C_2015 + C_2025; öteki döngünün çekirdek katsayısı, HC3 %95; Türkiye'li ve Türkiye'siz; bütün ve OECD.
- F3. Betimleyici sayımlar: 2015→2025 çekirdek değişiminin dağılımı (en büyük, ikinci, ortanca; artan sistem sayısı); beş döngüdeki sistemlerin birleşim sayısı.
- Yorum kuralı: F1 eğimi B'dekine yakınsa ve F2'de öteki döngünün katsayısı pozitifse sonuç «eğim tanımdan doğmuyor; yenilikçi alan öteki döngünün çekirdeği hakkında bilgi taşıyor» diye okunur; F2 aralığı sıfırı kapsarsa bu açıkça yazılır.
- F4 (F1–F3 görüldükten sonra, koşmadan önce eklendi). İşaretleme eşiğine duyarlılık: A bloğunun ana hücreleri (bütün katılımcılar, doğrusal, λ = 0) eşik 0,05 ve 0,20 (Braun vd., 2025'in «üst beşte bir» eşiği) ile yeniden; Δ50 ve Δ80.
- F5 (aynı anda eklendi). Şanghay: eğilim panelinde olmadığı için D bloğunun dışında. Yayımlanmış problem çözme ortalaması (536; OECD, 2014, s. 54) ve mikroveriden kâğıt/bilgisayar matematik-okuma ortalamalarıyla D bloğu 32 sistemle yeniden; RMSE, R², Δ80.

## G. SONRADAN EK 3 (23 Ara 2026, A–F görüldükten SONRA, betik `75_m1_threshold_bootstrap.py` yazılmadan ve koşulmadan önce)

Gerekçe: A bloğunun aralığı yalnız denetlenen sistemleri örnekliyor, başvuru kümesini (regresyon hattını ve artıkların yayılımını) sabit tutuyor. Eşik asıl olarak yayılımdan (RMSE) doğduğu için bu aralık belirsizliği eksik gösterir.

- G1. Tam yeniden örnekleme: her örneklemde sistemler yerine koyarak çekilir, bütün regresyonlar yeniden uydurulur, her birime sırayla Δ = 0–150 eklenir ve Δ50 / Δ80 bulunur (λ = 0). B = 2.000; %95 yüzdelik aralık. Değişim denetimlerinde çekiliş iki katmanda yapılır (iki döngüde de bulunan sistemler; yalnız 2025'te bulunanlar).
- Kapı: çekilişsiz koşu betik 71'in bütün Δ paylarını birebir üretmelidir.
- Kural: raporda bu aralıklar kullanılır (dar da çıksa geniş de çıksa); A bloğunun aralıkları `al_thresholds.csv`'de kalır ve sapma yazılır.
- G2 (G1 görüldükten sonra, betik `75b_m1_mode_bootstrap.py` koşulmadan önce eklendi). Aynı yöntem D bloğunun eşleri için: 31 sistem yerine koyarak çekilir, çekiliş kâğıt ve bilgisayar çekirdeği için ORTAKTIR; her örneklemde iki hat yeniden uydurulur. Raporlanan aralıklar: iki Δ80, farkları (kâğıt − bilgisayar) ve kalıntı varyansında azalma payı (1 − RMSE²_bilgisayar / RMSE²_kâğıt); matematik + okuma ve yalnız matematik. B = 2.000, λ = 0, %95 yüzdelik aralık. Kapı: çekilişsiz Δ80'ler `al_mode2012.csv` ile aynı olmalı.
- G3 (bağımsız yeniden hesaptan sonra, koşudan önce eklendi). Ayrı yazılmış bir kodla (bu depoda değil) aynı yöntem yeniden koşuldu; koşullu/puan hücresinin üst sınırını 66–68 buldu (betik 75, B = 2.000: 64), öteki sınırlar ±3 puan içinde aynı. Üst uçtaki Monte Carlo oynaklığını küçültmek için G1 ve G2'nin bütün hücrelerinde B 2.000'den 10.000'e çıkarılır (ilk 2.000 örneklem aynı tohumlarla aynıdır). Yöntem, hücreler ve raporlama kuralı değişmez.
