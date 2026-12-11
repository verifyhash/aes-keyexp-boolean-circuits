# AES-128, AES-192 & AES-256 KeyExpansion Boolean Circuits (0 NOT Gates): GD 111/89/144, 1,120/896/1,456 ANDs, and 5,400/4,768/7,020 Gates

Thirty-three verified straight-line Boolean circuits strictly over the 2-input basis `{AND, XOR, XNOR}` (**zero `NOT` gates, zero dead gates**) implementing **FIPS PUB 197 AES-128, AES-192, and AES-256 KeyExpansion** (matching the exact input/output interface and MSB-first bit ordering of NIST `usnistgov/Circuits/data/slp/aes/aes-keyexp/`).

> **Component Attribution & Algebraic Contributions:** Every S-box subcircuit is taken directly from the **NIST Circuit Complexity Project** (`usnistgov/Circuits/data/slp/aes/aes-sbox/`, including M. Nasr's 28-AND S-boxes, 103/105/107/115/121-gate Boyar–Peralta/Maximov–Ekdahl/NIST S-boxes, 35-AND AD-3 S-boxes, and the GD-11 / GD-10 S-boxes). The published `usnistgov/Circuits/data/slp/aes/aes-keyexp/` tables (18 flat circuits across AES-128/192/256) do not use these S-boxes and evaluate each $N_k$-word key-schedule XOR chain sequentially, incurring `+4` (AES-128/256) or `+6` (AES-192) serial gate-depth levels per S-box step. This release contributes three exact algebraic techniques verified symbolically in `prove_keyexp_recurrence.py`:
> 1. **Theorem 1 — Telescoping $N_k$-Word Prefix Recurrence:** Because $W[m] \oplus W[m+1] = W[m+1-N_k]$ on every non-S-box transition, the cumulative $L$-word XOR prefix feeding the next S-box telescopes to a sparse sum of prior-round words: $W[4r]\oplus W[4r+1] = W[4r-3]$ (0 XORs) and $\bigoplus_{j=0}^3 W[4r+j] = W[4r-3]\oplus W[4r-1]$ (1 word-XOR) for AES-128; $\bigoplus_{j=0}^5 W[6r+j] = W[6r-5]\oplus W[6r-3]\oplus W[6r-1]$ (2 word-XORs) for AES-192; and $\bigoplus_{j=0}^3 W[4h-8+j] = W[4h-15]\oplus W[4h-13]$ (1 word-XOR, $h\ge 4$) for AES-256. This cuts serial key-schedule depth overhead from `+40 / +46 / +52` down to `+10 / +8 / +13` (`-30 / -38 / -39` GD) at only `+416 / +608 / +576` XOR gates.
> 2. **Theorem 2 — Dual-Rail Boundary Complement Folding (0 `NOT` at GD 10/step):** NIST's `aes-sbox-a59-ad4-g159-gd10-xxn100-30-3` uses 3 `NOT` gates, all strictly at depth 1 on raw inputs `(U0, U5, U6)`. In every step $s \ge 1$ of KeyExpansion, each S-box input bit is the output of an XOR/XNOR gate $W[\text{last}]_b = T_b \oplus P_b \oplus \text{rcon}_b$, so emitting its dual-rail complement directly via `XNOR`/`XOR` at the same depth eliminates all 3 `NOT` gates with **0 `NOT` gates, 0 extra gates, and 0 extra depth**. Paired with `aes-sbox-a48-ad4-g141-gd11` on step 0, this reaches **`GD = 111 / 89 / 144`** (`-49 / -53 / -64` GD vs NIST `160 / 142 / 208`).
> 3. **Theorem 3 — Output-Slack Absorption (`+0 GD/step` at `A <= 34/S-box`):** For `aes-sbox-a34-ad4-g121-gd13`, all 8 output bits admit an edge of slack in their output XOR cone. Absorbing the early telescoped prefix word $P_{s,\text{last}}$ directly into the S-box output linear cone eliminates the remaining `+1 GD` per step entirely, hitting the exact S-box composition depth **`S * 13 = 130 / 104 / 169`** at `A = 1,360 / 1,088 / 1,768` (`-60 / -62 / -78` GD vs NIST `A<=34` min-GD and `-30 / -38 / -39` GD even below NIST's unconstrained `A>34` min-GD).
> 4. **Deferred-Polarity Zero-Gate `Rcon` Folding:** Every nonzero FIPS 197 `Rcon` bit is folded into `XOR <-> XNOR` polarity flips at 0 extra gates and 0 `NOT` gates.

All circuit metrics below are computed programmatically from `circuits/index.json` and independently checked by `verify_aes_keyexp.py`. Depth formulas (`S * GD_S`, `S * (GD_S + 1)`, etc.) are exact floors for the given S-box composition; no claim of general Boolean-circuit lower-bound optimality is made. Note that this release targets the standalone KeyExpansion interface (`aes-keyexp`); full encryption/decryption interfaces (`aes-encipher`, `aes-decipher`, `aes-cipher`, `aes-invcipher`) have distinct I/O specifications and are not directly comparable.

## Headline Comparison vs. NIST `usnistgov/Circuits/data/slp/aes/aes-keyexp/`

### 1. `AES-128 KeyExpansion` (128 inputs (`k1..k128`) → 1,280 outputs (`y1..y1280` = `W[4..43]`); 10 steps, 40 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Comparison vs. All 6 Published NIST `aes-keyexp/` Circuits |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NIST `aes128-keyexp-a1160` (TM1, A<=34) | 6,840 | 1,160 | 4,864 | 816 | 0 | 381 | 50 | Prior min-AND (`A29/AD5/G139/GD35`) |
| NIST `aes128-keyexp-a1280` (TM4, A<=34) | 5,680 | 1,280 | 4,264 | 136 | 0 | 270 | 50 | Prior min-gate (`A32/AD5/G110/GD23`) |
| NIST `aes128-keyexp-a1360` (TM2/3, A<=34) | 6,400 | 1,360 | 4,864 | 176 | 0 | 190 | 40 | Prior `A<=34` min-GD (`A34/AD4/G128/GD15`) |
| NIST `aes128-keyexp-a1440` (TM1/4, A>34) | 6,800 | 1,440 | 4,464 | 896 | 0 | 180 | 40 | Prior `A>34` min-G (`A36/AD4/G138/GD14`) |
| NIST `aes128-keyexp-a1800` (TM3, A>34) | 7,320 | 1,800 | 4,464 | 1,056 | 0 | 160 | 40 | Prior min-GD (`A45/AD4/G151/GD12`) |
| NIST `aes128-keyexp-a1880` (TM2, A>34) | 10,280 | 1,880 | 8,224 | 176 | 0 | 190 | 30 | Prior min-AD (`A47/AD3/G225/GD15`) |
| **`a28_ad5_minand`** *(this release)* | **6,240** | **1,120** | 4,064 | 1,056 | **0** | **301** | **50** | Min-AND: `-40A`, `-600g`, `-80 GD` vs NIST min-AND (equal AD=50) |
| **`a28_ad4_bal`** *(this release)* | **6,560** | **1,120** | 3,824 | 1,616 | **0** | **260** | **40** | Strictly dominates NIST TM1 on all 4 metrics: `-40A`, `-10 AD`, `-280g`, `-121 GD` |
| **`a32_ad7_mingate`** *(this release)* | **5,400** | **1,280** | 3,704 | 416 | **0** | **360** | **70** | Min-gate: `-280g` vs NIST min-G at equal 1,280A (trades `+20 AD`, `+90 GD`) |
| **`a32_ad5_dom`** *(this release)* | **5,560** | **1,280** | 4,104 | 176 | **0** | **260** | **50** | Strictly dominates NIST TM4 on all 4 metrics: equal 1,280A & AD=50, `-120g`, `-10 GD` |
| **`a33_ad4_lowg`** *(this release)* | **5,480** | **1,320** | 3,904 | 256 | **0** | **290** | **40** | `-200g` & `-10 AD` vs NIST TM4 (trades `+40A`, `+20 GD`) |
| **`a33_ad4_dom`** *(this release)* | **6,296** | **1,320** | 4,644 | 332 | **0** | **160** | **40** | Strictly dominates BOTH NIST AD4 rows (`1360A` & `1440A`) on all 4 metrics: `-40A`, `-104g`, `-30 GD` |
| **`a34_ad4_abs_gd13`** *(this release)* | **7,232** | **1,360** | 4,772 | 1,100 | **0** | **130** | **40** | Theorem 3 (+0 GD/step, `A<=34`): `-60 GD` vs NIST `A<=34` min-GD (`190`) and `-30 GD` below NIST unconstrained min-GD (`160`) at equal 1,360A & AD=40 |
| **`a35_ad3_minad`** *(this release)* | **6,840** | **1,400** | 3,904 | 1,536 | **0** | **301** | **30** | Compact min-AD=30: `-480A`, `-3,440g` vs NIST TM2 (trades `+111 GD`) |
| **`a35_ad3_fast`** *(this release)* | **9,016** | **1,400** | 6,404 | 1,212 | **0** | **140** | **30** | Strictly dominates NIST TM2 (min-AD=30) on all 4 metrics: `-480A`, `-1,264g`, `-50 GD` |
| **`a48_ad4_gd11`** *(this release)* | **7,336** | **1,920** | 4,564 | 852 | **0** | **120** | **40** | Theorem 1 (`GD=11` S-box): `-40 GD` vs NIST TM3 (`160`) at equal AD=40 |
| **`a59_ad4_mingd`** *(this release)* | **7,984** | **2,316** | 4,352 | 1,316 | **0** | **111** | **40** | Min-GD (`0 NOT`, Theorems 1+2): `-49 GD` (-30.6%) vs NIST TM3 (`160`) at equal AD=40 |

### 2. `AES-192 KeyExpansion` (192 inputs (`k1..k192`) → 1,472 outputs (`y1..y1472` = `W[6..51]`); 8 steps, 32 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Comparison vs. All 6 Published NIST `aes-keyexp/` Circuits |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NIST `aes192-keyexp-a928` (TM1, A<=34) | 5,920 | 928 | 4,344 | 648 | 0 | 319 | 40 | Prior min-AND (`A29/AD5/G139/GD35`) |
| NIST `aes192-keyexp-a1024` (TM4, A<=34) | 4,992 | 1,024 | 3,864 | 104 | 0 | 230 | 40 | Prior min-gate (`A32/AD5/G110/GD23`) |
| NIST `aes192-keyexp-a1088` (TM2/3, A<=34) | 5,568 | 1,088 | 4,344 | 136 | 0 | 166 | 32 | Prior `A<=34` min-GD (`A34/AD4/G128/GD15`) |
| NIST `aes192-keyexp-a1152` (TM1/4, A>34) | 5,888 | 1,152 | 4,024 | 712 | 0 | 158 | 32 | Prior `A>34` min-G (`A36/AD4/G138/GD14`) |
| NIST `aes192-keyexp-a1440` (TM3, A>34) | 6,304 | 1,440 | 4,024 | 840 | 0 | 142 | 32 | Prior min-GD (`A45/AD4/G151/GD12`) |
| NIST `aes192-keyexp-a1504` (TM2, A>34) | 8,672 | 1,504 | 7,032 | 136 | 0 | 166 | 24 | Prior min-AD (`A47/AD3/G225/GD15`) |
| **`a28_ad5_minand`** *(this release)* | **5,440** | **896** | 3,704 | 840 | **0** | **255** | **40** | Min-AND: `-32A`, `-480g`, `-64 GD` vs NIST min-AND (equal AD=40) |
| **`a28_ad4_bal`** *(this release)* | **5,696** | **896** | 3,512 | 1,288 | **0** | **222** | **32** | Strictly dominates NIST TM1 on all 4 metrics: `-32A`, `-8 AD`, `-224g`, `-97 GD` |
| **`a32_ad7_mingate`** *(this release)* | **4,768** | **1,024** | 3,416 | 328 | **0** | **302** | **56** | Min-gate: `-224g` vs NIST min-G at equal 1,024A (trades `+16 AD`, `+72 GD`) |
| **`a32_ad5_dom`** *(this release)* | **4,896** | **1,024** | 3,736 | 136 | **0** | **222** | **40** | Strictly dominates NIST TM4 on all 4 metrics: equal 1,024A & AD=40, `-96g`, `-8 GD` |
| **`a33_ad4_lowg`** *(this release)* | **4,832** | **1,056** | 3,576 | 200 | **0** | **246** | **32** | `-160g` & `-8 AD` vs NIST TM4 (trades `+32A`, `+16 GD`) |
| **`a33_ad4_dom`** *(this release)* | **5,760** | **1,056** | 4,448 | 256 | **0** | **128** | **32** | Strictly dominates NIST `1152A` AD4 row on all 4 metrics (`-96A`, `-128g`, `-30 GD`); vs `1088A`: `-32A`, `-38 GD` (trades `+192g`) |
| **`a34_ad4_abs_gd13`** *(this release)* | **6,536** | **1,088** | 4,566 | 882 | **0** | **104** | **32** | Theorem 3 (+0 GD/step, `A<=34`): `-62 GD` vs NIST `A<=34` min-GD (`166`) and `-38 GD` below NIST unconstrained min-GD (`142`) at equal 1,088A & AD=32 |
| **`a35_ad3_minad`** *(this release)* | **5,920** | **1,120** | 3,576 | 1,224 | **0** | **255** | **24** | Compact min-AD=24: `-384A`, `-2,752g` vs NIST TM2 (trades `+89 GD`) |
| **`a35_ad3_fast`** *(this release)* | **7,936** | **1,120** | 5,856 | 960 | **0** | **112** | **24** | Strictly dominates NIST TM2 (min-AD=24) on all 4 metrics: `-384A`, `-736g`, `-54 GD` |
| **`a48_ad4_gd11`** *(this release)* | **6,592** | **1,536** | 4,384 | 672 | **0** | **96** | **32** | Theorem 1 (`GD=11` S-box): `-46 GD` vs NIST TM3 (`142`) at equal AD=32 |
| **`a59_ad4_mingd`** *(this release)* | **7,096** | **1,844** | 4,218 | 1,034 | **0** | **89** | **32** | Min-GD (`0 NOT`, Theorems 1+2): `-53 GD` (-37.3%) vs NIST TM3 (`142`) at equal AD=32 |

### 3. `AES-256 KeyExpansion` (256 inputs (`k1..k256`) → 1,664 outputs (`y1..y1664` = `W[8..59]`); 13 steps, 52 S-boxes)

| Circuit / Source | Total Gates | AND | XOR | XNOR | NOT | Gate Depth | AND-Depth | Comparison vs. All 6 Published NIST `aes-keyexp/` Circuits |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| NIST `aes256-keyexp-a1508` (TM1, A<=34) | 8,892 | 1,508 | 6,337 | 1,047 | 0 | 495 | 65 | Prior min-AND (`A29/AD5/G139/GD35`) |
| NIST `aes256-keyexp-a1664` (TM4, A<=34) | 7,384 | 1,664 | 5,557 | 163 | 0 | 351 | 65 | Prior min-gate (`A32/AD5/G110/GD23`) |
| NIST `aes256-keyexp-a1768` (TM2/3, A<=34) | 8,320 | 1,768 | 6,337 | 215 | 0 | 247 | 52 | Prior `A<=34` min-GD (`A34/AD4/G128/GD15`) |
| NIST `aes256-keyexp-a1872` (TM1/4, A>34) | 8,840 | 1,872 | 5,817 | 1,151 | 0 | 234 | 52 | Prior `A>34` min-G (`A36/AD4/G138/GD14`) |
| NIST `aes256-keyexp-a2340` (TM3, A>34) | 9,516 | 2,340 | 5,817 | 1,359 | 0 | 208 | 52 | Prior min-GD (`A45/AD4/G151/GD12`) |
| NIST `aes256-keyexp-a2444` (TM2, A>34) | 13,364 | 2,444 | 10,705 | 215 | 0 | 247 | 39 | Prior min-AD (`A47/AD3/G225/GD15`) |
| **`a28_ad5_minand`** *(this release)* | **8,112** | **1,456** | 5,297 | 1,359 | **0** | **391** | **65** | Min-AND: `-52A`, `-780g`, `-104 GD` vs NIST min-AND (equal AD=65) |
| **`a28_ad4_bal`** *(this release)* | **8,528** | **1,456** | 4,985 | 2,087 | **0** | **338** | **52** | Strictly dominates NIST TM1 on all 4 metrics: `-52A`, `-13 AD`, `-364g`, `-157 GD` |
| **`a32_ad7_mingate`** *(this release)* | **7,020** | **1,664** | 4,829 | 527 | **0** | **468** | **91** | Min-gate: `-364g` vs NIST min-G at equal 1,664A (trades `+26 AD`, `+117 GD`) |
| **`a32_ad5_dom`** *(this release)* | **7,228** | **1,664** | 5,349 | 215 | **0** | **338** | **65** | Strictly dominates NIST TM4 on all 4 metrics: equal 1,664A & AD=65, `-156g`, `-13 GD` |
| **`a33_ad4_lowg`** *(this release)* | **7,124** | **1,716** | 5,089 | 319 | **0** | **377** | **52** | `-260g` & `-13 AD` vs NIST TM4 (trades `+52A`, `+26 GD`) |
| **`a33_ad4_dom`** *(this release)* | **8,220** | **1,716** | 6,118 | 386 | **0** | **208** | **52** | Strictly dominates BOTH NIST AD4 rows (`1768A` & `1872A`) on all 4 metrics: `-52A`, `-100g`, `-39 GD` |
| **`a34_ad4_abs_gd13`** *(this release)* | **9,396** | **1,768** | 6,242 | 1,386 | **0** | **169** | **52** | Theorem 3 (+0 GD/step, `A<=34`): `-78 GD` vs NIST `A<=34` min-GD (`247`) and `-39 GD` below NIST unconstrained min-GD (`208`) at equal 1,768A & AD=52 |
| **`a35_ad3_minad`** *(this release)* | **8,892** | **1,820** | 5,089 | 1,983 | **0** | **391** | **39** | Compact min-AD=39: `-624A`, `-4,472g` vs NIST TM2 (trades `+144 GD`) |
| **`a35_ad3_fast`** *(this release)* | **11,756** | **1,820** | 8,406 | 1,530 | **0** | **182** | **39** | Strictly dominates NIST TM2 (min-AD=39) on all 4 metrics: `-624A`, `-1,608g`, `-65 GD` |
| **`a48_ad4_gd11`** *(this release)* | **9,572** | **2,496** | 6,014 | 1,062 | **0** | **156** | **52** | Theorem 1 (`GD=11` S-box): `-52 GD` vs NIST TM3 (`208`) at equal AD=52 |
| **`a59_ad4_mingd`** *(this release)* | **10,436** | **3,024** | 5,728 | 1,684 | **0** | **144** | **52** | Min-GD (`0 NOT`, Theorems 1+2): `-64 GD` (-30.8%) vs NIST TM3 (`208`) at equal AD=52 |

## Bit-Ordering & I/O Convention

- **Bit order:** MSB-first within each byte (identical to FIPS PUB 197 Appendix A hex notation and NIST `usnistgov/Circuits` `aes-keyexp/`).
  - Byte $b$ occupies wire indices `8*b + 1` (MSB, bit 7) through `8*b + 8` (LSB, bit 0).
- **Inputs:** `k1..k128` (AES-128), `k1..k192` (AES-192), `k1..k256` (AES-256).
- **Outputs:** All expanded key words excluding the input key words `W[0..Nk-1]`:
  - AES-128: `y1..y1280` = `W[4..43]` (`ekey[1..10][0:127]`, 10 round keys).
  - AES-192: `y1..y1472` = `W[6..51]` (`ekey[1][64:127]`, `ekey[2..12][0:127]`).
  - AES-256: `y1..y1664` = `W[8..59]` (`ekey[2..14][0:127]`).

## Independent Verification & Symbolic Proof

```bash
# 1. Verify SHA-256 integrity of every file
sha256sum -c SHA256SUMS

# 2. Verify symbolic GF(2) Telescoping Nk-Word Prefix Recurrence proof (Theorem 1)
python3 prove_keyexp_recurrence.py

# 3. Verify all 33 circuits (0 NOT, 0 dead gates, exact counts/depths, FIPS 197 Appendix A.1/A.2/A.3 KATs, 259 vectors/circuit + last-gate mutation control)
python3 verify_aes_keyexp.py
```

## References

- NIST, *FIPS PUB 197-upd1: Advanced Encryption Standard (AES)*, Appendix A.1–A.3 (Key Expansion Examples).
- NIST Circuit Complexity Project, `usnistgov/Circuits` (`data/slp/aes/aes-sbox/` and `data/slp/aes/aes-keyexp/`), https://github.com/usnistgov/Circuits.
- J. Boyar and R. Peralta, *A New Combinational Logic Minimization Technique with Applications to Cryptology*, SEA 2010 / *A Small Depth-16 Circuit for the AES S-Box*, SEC 2012.
- A. Maximov and P. Ekdahl, *New Circuit Minimization Techniques for Smaller and Faster AES SBoxes*, IACR TCHES 2019(4).
- M. Nasr, *28-AND circuits for the AES S-box*, contributed to NIST `usnistgov/Circuits/data/slp/aes/aes-sbox/` (2026).

## License

MIT License — see `LICENSE`.
