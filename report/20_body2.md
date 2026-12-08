
## 6. Fatigue performance {#s6}

### 6.1 Specimens and whole crankshafts

Specimens cut from the Toledo parts gave a fatigue strength at 10<sup>6</sup> cycles of 359 MPa for the steel and 263 MPa for the iron, 36 % higher for the steel. Because the S–N lines are shallow, this corresponds to about 30 times longer life for the steel in the long-life region [@fatemi2007]. The specimen data follow Basquin's relation, with σ′<sub>f</sub> = 1124 and 927 MPa and b = −0.079 and −0.087 for steel and iron [@williams2007]:

<div class="eq"><span class="ebody">S<sub>a</sub> = σ′<sub>f</sub> (2N<sub>f</sub>)<sup>b</sup></span><span class="enum"> <span class="ecite">[@williams2007]</span>(2)</span></div>

Whole crankshafts were tested in bending at a load ratio R = −0.2 and moment amplitudes of 630, 517, 431 and 350 N·m, with crack initiation as the failure criterion [@williams2007]. A 5 % change in displacement amplitude corresponded to a crack of 10 mm or longer, which an engine would not tolerate [@fatemi2007]. At 630 N·m the geometric mean life was 42,600 cycles for three forged and 8,100 cycles for three cast crankshafts, a ratio of 5.3 (our calculation from Table 3.1 of @williams2007); the authors summarise the gap as a factor of 6 at long lives [@fatemi2007]. At 431 N·m the forged crankshafts ran out beyond 2×10<sup>6</sup> and 4×10<sup>6</sup> cycles while the cast ones failed at 75,200–82,200 cycles. @williams2007 read a fatigue strength of 316 N·m at 10<sup>6</sup> cycles for the cast crankshaft and called the forged one 36 % stronger. That ratio is 431/316, the run-out moment of the steel over the strength of the iron, so it is a lower bound for the steel.

These cycle counts have to be read against service. @williams2007 estimate that a car crankshaft running 120,000 miles at 50 mph and 2,500 rpm needs 3.6×10<sup>8</sup> cycles, and conclude that it must be designed for infinite life. The closer indication of service behaviour is that the forged crankshafts ran out beyond 4×10<sup>6</sup> cycles at a moment that broke the cast ones within 10<sup>5</sup> cycles.

### 6.2 Life model and the notch-sensitivity problem

To predict component life, @williams2007 used the nominal stress amplitude at the critical fillet from FEA, the elastic stress concentration factor K<sub>t</sub> (3.94 forged, 3.09 cast), a fatigue notch factor applied at 10<sup>6</sup> cycles, and the modified Goodman correction for the mean stress at R = −0.2:

<div class="eq"><span class="ebody">K<sub>f</sub> = 1 + q (K<sub>t</sub> − 1)</span><span class="enum"> <span class="ecite">[@williams2007]</span>(3)</span></div>

<div class="eq"><span class="ebody">S<sub>a,eq</sub> = <span class="frac"><span>S<sub>a</sub></span><span class="den">1 − S<sub>m</sub>/S<sub>u</sub></span></span>, &nbsp; <span class="frac"><span>S<sub>m</sub></span><span class="den">S<sub>a</sub></span></span> = <span class="frac"><span>1 + R</span><span class="den">1 − R</span></span></span><span class="enum"> <span class="ecite">[@williams2007]</span>(4)</span></div>

For the steel, Peterson's notch sensitivity q = 0.95 gave K<sub>f</sub> = 3.78, and the predictions agreed with the tests. For the iron the choice of q decided the outcome. The handbook value q = 0.2 (K<sub>f</sub> = 1.42) predicted 149,321 cycles at 630 N·m, far longer than measured; Peterson's q = 0.92 (K<sub>f</sub> = 2.93) predicted 2,978 cycles, far shorter [@williams2007]. The Toledo team concluded that the accuracy of the predictions is "strongly influenced" by the notch sensitivity estimate [@fatemi2007]. A comparison of routes that rests on one of the two published K<sub>f</sub> values inherits this uncertainty.

### 6.3 Capacities from the component tests

We first applied the model of Eqs. 2–4 as published and checked that it reproduces the published predictions (49,695 cycles for steel and 2,978 for iron at 630 N·m) within 3 %. Fitted by least squares on log life to the failed tests, K<sub>f</sub> is 2.51 (95 % bootstrap interval 2.39–2.61) for the iron, inside the published bracket, and 3.92 for the steel. The steel fit, however, rests only on failures at 630 and 517 N·m, and it fails against the run-outs: it predicts failure after 464,000 cycles at 431 N·m, where two forged crankshafts survived 2.09×10<sup>6</sup> and 3.98×10<sup>6</sup> cycles, and after 1.69×10<sup>6</sup> cycles at 350 N·m, where one survived 3.24×10<sup>6</sup>. The model's single line from σ′<sub>f</sub> to the notched strength is too steep for this steel.

We therefore fitted a component S–N line directly to the tests of each route and treated run-outs as right-censored lives, known only to exceed the stopping point:

<div class="eq"><span class="ebody">log N = 6 + k (log M − log M<sub>6</sub>), &nbsp; L = Π<sub>failures</sub> φ(z<sub>i</sub>)/σ · Π<sub>run-outs</sub> [1 − Φ(z<sub>j</sub>)]</span><span class="enum">(5)</span></div>

Here z = (log N<sub>test</sub> − log N)/σ, M<sub>6</sub> is the moment amplitude at 10<sup>6</sup> cycles, k the slope and σ the scatter in log N. Maximising L gives all three, and the profile likelihood gives a 95 % interval for M<sub>6</sub>. For the iron, which has no run-outs, the fit equals ordinary least squares and gives M<sub>6</sub> = 308 N·m (284–328), 2.5 % below the 316 N·m of @williams2007. For the steel it gives 469 N·m (435–505), a ratio of 1.52; the run-outs alone bound the ratio from below at 431/308 = 1.40. Fitted with the same likelihood and K<sub>f</sub> free, the notched model fits worse than the free line, by ΔAIC = 5.5 for the steel, a clear difference, and by 2.0 for the iron, a weak one. The two models are not nested, so the Akaike criterion replaces a likelihood-ratio test. Table 5 collects the values.

<p class="tcap" id="t5"><strong>Table 5.</strong> Notch factors, test lives and moment capacities at 10<sup>6</sup> cycles.</p>

| Quantity | Forged steel | Ductile iron | Source |
| --- | --- | --- | --- |
| K<sub>t</sub> at critical fillet | 3.94 | 3.09 | @williams2007 |
| K<sub>f</sub>, Peterson q (handbook q = 0.2) | 3.78 (q = 0.95) | 2.93 (q = 0.92); 1.42 | @williams2007 |
| K<sub>f</sub> fitted to failures (95 % interval) | 3.92 | 2.51 (2.39–2.61) | own |
| Life at 630 N·m, geometric mean of three tests | 42,600 | 8,100 | own, from @williams2007 |
| Run-outs (cycles) | 431 N·m: >2.09×10<sup>6</sup>, >3.98×10<sup>6</sup>; 350 N·m: >3.24×10<sup>6</sup> | none | @williams2007 |
| Moment at 10<sup>6</sup> cycles, censored fit (95 % interval) | 469 N·m (435–505) | 308 N·m (284–328) | own, Eq. 5 |
| Moment at 10<sup>6</sup> cycles, Williams | ≥ 431 N·m (run-outs) | 316 N·m | @williams2007 |
| ΔAIC, notched model minus free line | 5.5 | 2.0 | own |

The tests remain the primary evidence, and Eq. 5 only summarises them: at 10<sup>6</sup> cycles the forged crankshaft carries 40–52 % more moment, and its line is flatter (k = −12.0 against −6.9), as the run-outs suggest. A notch sensitivity of 0.72 for the iron is consistent with the physical picture: graphite nodules act as internal notches already present in the smooth specimen, so part of the notch effect is already included in the specimen S–N curve [@williams2007; @deguchi2017].

The two crankshafts also differ in geometry: at 630 N·m the nominal stress at the critical fillet is 140.3 MPa in the forging and 185.6 MPa in the casting [@williams2007]. Converting the tested capacities to nominal stress and moving the iron from K<sub>t</sub> = 3.09 to the forged K<sub>t</sub> = 3.94 with q = 0.72 (K<sub>f</sub> = 3.12), the steel carries 1.43 times the stress amplitude of iron in the forged geometry at 10<sup>6</sup> cycles, or 1.32 times with the run-out bound. This ratio carries into the mass comparison of Section 7.

<figure id="f4">
<img src="figures/fig_sn_component.svg" alt="Component S-N curves with test data">
<figcaption><strong>Figure 4.</strong> The censored fit follows the forged run-outs, which the notched model misses. Crack-initiation lives of the Toledo crankshafts (data from Table 3.1 of @williams2007; open symbols failures, arrows run-outs) with the component lines of Eq. 5 (solid) and the notched model of Eqs. 2–4 with K<sub>f</sub> fitted to the failures (dashed). Own figure and calculation.</figcaption>
</figure>

### 6.4 Margin in the engine

The 10<sup>6</sup>-cycle capacities are a test convention, so we compared them with the service load. @montazersadgh2007 computed the dynamic stresses of the same two crankshafts in their single-cylinder engine with a mesh converged at the fillets. The critical location is the crankpin fillet at the lowest operating speed, 2000 rpm, with a maximum von Mises stress of 186 MPa (forged) and 195 MPa (cast) at stress ratios of −0.12 and −0.13. Dividing the local amplitude by the local stress per unit moment of the test set-up, K<sub>t</sub> × 140.3/630 and K<sub>t</sub> × 185.6/630 MPa per N·m [@williams2007], gives an equivalent test moment of 119 N·m for the forging and 122 N·m for the casting; moving the small mean-stress difference to R = −0.2 with Eq. 4 changes these by less than 1 %. The safety factor, capacity from Eq. 5 over this moment, is 3.9 and 2.5 at 10<sup>6</sup> cycles and 3.2 and 1.8 at 10<sup>7</sup> cycles, the fatigue-limit life used by Chatterley and Murrell (1998, as cited in Williams & Fatemi, 2007). Taking the local stress per unit moment directly from the FEA tables of @williams2007 gives the same factors for the casting and about 3 % lower ones for the forging (3.8, 3.1 and 2.3), because the nominal stresses in those tables differ by that amount. Both crankshafts are adequate for their engine. The margin of the forging is consistent with the 18 % mass reduction that @montazersadgh2007 later obtained from it, although that redesign also added fillet rolling and a microalloyed steel. A car crankshaft needs about 3.6×10<sup>8</sup> cycles (Section 6.1). Extending Eq. 5 to that life ignores any fatigue limit and is therefore conservative; it leaves 2.4 for the forging and 1.07 for the casting, so an unrolled iron crankshaft of this design would keep almost no margin in car service.

### 6.5 Defects, scatter and size

Specimen and component tests do not capture the largest defect that a production crankshaft may contain. Re-analysing data for three ductile irons, @ronchei2023 estimated that the expected largest pore in a volume of 7.9 m³, which they took as typical of a crankshaft and which corresponds to a large engine, lowers the fatigue limit of EN-GJS-600-3 from 265 to 227 MPa, and of EN-GJS-700-2 from 280 to 203 MPa. Smooth specimens of one iron grade from different batches differed by up to 40 % in fatigue strength [@groza2018]. Micro-shrinkage pores are preferential crack sites; a review of earlier tests quoted by @benedetti2026 puts the loss at up to 40 % against pore-free material, and in heavy-section iron the measured fatigue limit was 30 % below the standard value [@benedetti2017]. These effects apply to the cast route only. They are covered statistically by the component tests above, but only for the defect population of one supplier.

### 6.6 Fillet rolling and other test programmes

The fillet itself is the first design lever. A common rule asks for a fillet radius of at least 5 % of the journal diameter [@ghule2017], and in a finite element study of a small-engine crankshaft, raising the crankpin fillet radius from 0.5 to 2.0 mm cut the peak von Mises stress by 36 % [@pervan2026]. Residual stress is the second lever. Crankshaft fillets are often rolled to induce compressive residual stress, but the Toledo crankshafts were not, and residual stresses were not considered [@williams2007]. The unrolled comparison is incomplete. @cevik2012 tested both routes on the same five-cylinder crankshaft design, unrolled and rolled, using staircase tests at R = −1. Unrolled, the EN-GJS-800-2 iron crankshaft was 27 % stronger than the 38MnVS6 steel crankshaft (193.6 against 152.7 MPa local fillet stress), which the author attributes to the higher notch sensitivity of the steel at the machined undercut. Rolling at 15 kN raised the strengths to 806.7 and 793.4 MPa, factors of 4.16 for iron and 5.20 for steel. The steel gains more because it deforms more under the roller and develops a higher peak of compressive residual stress, 870 MPa at 0.32 mm depth against 742 MPa at 0.68 mm in the iron [@cevik2012]. Deep rolling raised the bending fatigue limit of two forged crankshafts by 108 % and 166 % [@quraishi2012].

<figure id="f5">
<img src="figures/fig_programmes.svg" alt="Forged to cast fatigue ratio across test programmes">
<figcaption><strong>Figure 5.</strong> In every programme with a comparable iron and treatment the forged crankshaft is 27–109 % stronger; only Çevik's stronger iron reaches parity. Ratio of crankshaft fatigue strengths: Williams and Fatemi (censored fit, Eq. 5, 10<sup>6</sup> cycles), Chatterley and Murrell (1998; 10<sup>7</sup> cycles) and Pichard et al. (1993), as reproduced in Tables 1.1–1.2 of @williams2007 (bending moment), and @cevik2012 (local fillet stress, R = −1). Own figure.</figcaption>
</figure>

Two older programmes reproduced by @williams2007 tested whole crankshafts of both routes after surface treatment (Figure 5). Chatterley and Murrell (1998, as cited in Williams & Fatemi, 2007) found fatigue limits at 10<sup>7</sup> cycles of 1050 N·m for a forged steel crankshaft and 800 N·m for a rolled 700/2 iron crankshaft, a ratio of 1.31; rolling raised an ADI crankshaft from 500 to 750 N·m. Pichard et al. (1993, as cited in Williams & Fatemi, 2007) measured ±1500 N·m for as-cast ductile iron and ±2935 N·m after fillet rolling, a factor of 1.96. With both routes rolled, a microalloyed 35MV7 forging carried 1.27–1.52 times the iron moment depending on the rolling force, and with both ion nitrided for 4 h a 1042 forging carried 1.56 times and a 35MV7 forging 2.09 times the moment of an alloyed iron; a 32CDV13 forging nitrided for 7 h is not comparable. Across the six comparable pairs, including the unrolled Toledo pair, the forged-to-cast ratio lies between 1.27 and 2.09, rolled, nitrided or untreated. Only Çevik's pair, whose iron was a stronger grade (878 against 658 MPa ultimate strength for the Toledo iron) and whose steel had a machined undercut, falls below 1. Rolling helps both routes a great deal, but in these programmes it did not close the gap.

## 7. Weight for the same design {#s7}

The weighed cast crankshaft is 3.58 kg against 3.80 kg for the forged one, 5.8 % lighter [@montazersadgh2007]. With densities of 7197 and 7833 kg/m³ [@montazersadgh2007], an iron copy of the forged geometry would weigh 3.49 kg, 8.1 % less, so the actual cast design is 2.5 % heavier than such a copy and gives back part of the density gain through its own geometry. The density argument for iron also compares parts of unequal strength: Section 6.3 showed that in the forged geometry the steel would carry 1.32–1.43 times the stress amplitude of the iron at 10<sup>6</sup> cycles. To compare equally strong parts, we grew only the critical section in the CAD model. The crankpin diameter D was increased, with the oil bore d kept, until the section modulus of the hollow pin rose by the stress ratio:

<div class="eq"><span class="ebody">Z = <span class="frac"><span>π (D<sup>4</sup> − d<sup>4</sup>)</span><span class="den">32 D</span></span>, &nbsp; <span class="frac"><span>Z(D)</span><span class="den">Z(D<sub>0</sub>)</span></span> = <span class="frac"><span>S<sub>a,steel</sub></span><span class="den">S<sub>a,iron</sub></span></span></span><span class="enum">(6)</span></div>

The pin-end web was widened by the same amount to keep the wall around the pin, and the counterweight width was solved again so that the first moment of mass about the axis matched the original, keeping the balance. The fillet radius was assumed to scale with D, so K<sub>t</sub> stays the same. This is a beam-theory estimate, not an FEA result; for the critical section it holds, because the pin of the CAD model gives 135.2 MPa at 630 N·m against the analytical 134.7 MPa and the FEA value of 140.3 MPa of @williams2007.

<figure id="f6">
<img src="figures/fig_mass.svg" alt="Mass scenarios">
<figcaption><strong>Figure 6.</strong> Making the iron crankshaft as fatigue-strong as the steel one consumes its density advantage. Weighed masses from @montazersadgh2007; the other bars are our CAD calculations with Eq. 6 (crankpin grown, counterweight re-balanced) for the tested capacities of Eq. 5 and for the run-out bound. The dashed line marks the forged part.</figcaption>
</figure>

With the tested capacities the required stress ratio is 1.43. The crankpin grows from 36.96 to 41.35 mm, the counterweight widens from 65.5 to 78.0 mm, and the mass rises by 9.3 % to 3.81 kg (Figure 6). With the run-out bound the ratio is 1.32, the pin grows to 40.26 mm and the mass to 3.73 kg (+6.9 %). Made equally strong, the iron crankshaft thus weighs between 1.8 % less and 0.4 % more than the forging, and the 8.1 % density advantage is used up. Forged steel can also turn its margin into lower mass: @montazersadgh2007 reduced the mass of the forged crankshaft by 18 % through web geometry changes that did not affect the engine block, relying on fillet rolling to cover a 7 % increase in stress range.

## 8. Manufacturing economics and energy {#s8}

### 8.1 Unit cost

No recent open cost model compares the two routes, so the analysis uses the technical cost model of Nallicheri et al. (1991, as cited in Montazersadgh & Fatemi, 2007) for a 14.8 kg automotive crankshaft. Its fully machined unit costs are 38.83 USD (cast), 45.48 USD (forged), 41.15 USD (microalloyed forging) and 49.13 USD (ADI), in 1991 dollars. Because the dollar values are dated, we use them only as an index with forging = 100: cast 85.4, microalloyed forging 90.5 and ADI 108.0.


Figure 7 shows where the difference comes from. Material is more expensive for the cast part (17.44 against 13.99 USD), but labour is about half (6.69 against 12.54 USD), and capital (7.33 against 10.34 USD) and tooling (2.76 against 3.54 USD) are also lower. Machining is the largest single block for every route: 40.1 % of the cast and 47.8 % of the forged unit cost. Near-net casting removes less metal. The forging assumptions were a die life of 15,000 parts for alloy steel and 20,000 for microalloyed steel. The model found microalloyed forging the most cost-effective high-performance option above 200,000 parts per year, and ADI competitive only below 180,000 [@montazersadgh2007]. In the volume curves of the same model the cast crankshaft is the cheapest route at every volume from 100,000 to 1.7 million parts per year, the forged–cast gap is widest at the low end, and the tabulated costs above correspond to the flat part of the curves near one million parts per year [@montazersadgh2007]. Tool cost is generally 14–16 % of forging production cost, rising to 31 % in small series and 42 % when replacement downtime is counted [@turek2025]. A shorter die life can raise production cost by up to 40 % [@ficak2024]. Forging economics depend on volume more strongly than casting economics.

<figure id="f7">
<img src="figures/fig_cost_breakdown.svg" alt="Cost breakdown">
<figcaption><strong>Figure 7.</strong> The cast crankshaft is cheaper because of labour, capital and machining, not material. Unit cost by factor for four routes, 1991 USD, from the technical cost model of Nallicheri et al. (1991) as reproduced in Table 5.9 of @montazersadgh2007; own figure. The forged factor rows in the source sum to 45.57 USD against a printed total of 45.48 USD; printed totals are used.</figcaption>
</figure>

### 8.2 Process energy on one boundary

Compiled energy values for the two routes cannot be compared directly. A widely used compilation lists 11.6–15.4 MJ/kg for sand casting, 19–29 MJ/kg for iron casting and 16.3 MJ/kg for forging [@ciceri2010], but the first range is a United States average over all foundry metals [@dalquist2004], and the basis of the forging value is not stated. A foundry also melts its own metal from scrap and pig iron, whereas a forge buys steel bar that has already been melted, cast and rolled. We therefore drew one boundary for both routes, from scrap or charge to the rough part, in primary energy with electricity at f<sub>grid</sub> = 11.08 MJ/kWh [@jones2007], with yield losses included and machining excluded:

<div class="eq"><span class="ebody">E<sub>forged</sub> = e<sub>bar</sub> m<sub>billet</sub> + e<sub>forge</sub> m<sub>part</sub>, &nbsp; E<sub>cast</sub> = e<sub>foundry</sub> m<sub>part</sub></span><span class="enum">(7)</span></div>

For e<sub>bar</sub> we chained the current typical onsite intensities of U.S. electric arc furnace steelmaking, continuous casting and section rolling and converted their electricity to primary energy [@doe2015], which gives 9.5 MJ per kg of bar. For e<sub>forge</sub> we used the specific energy of induction-heated forging units derived from energy audits for 1.9 million tonnes of annual output, 0.165 toe per tonne of forgings or 6.9 MJ/kg with electricity counted at its heat value [@bee2021]. Heating takes 47–64 % of that energy [@bee2021], so the primary value lies between 13.7 MJ/kg (only heating electric) and 21.3 MJ/kg (all electric). The induction heater of the Turkish crankshaft line, 0.440 kWh per kg heated [@ciupitu2015], lies inside the audited range of 375–580 kWh/t [@bee2021]. The billet is 5.86 kg for the 3.80 kg part (10.8 kg per 7 kg forging [@ciupitu2015]). For casting, @jones2007 gives foundry-level primary energies per kg shipped of 15.61 (cupola), 19.56 (batch induction) and 29.03 MJ/kg (heel induction) from plant data. Both routes lose about a third of the metal: 7/10.8 = 0.65 for the forging and an assumed part yield of 0.65 for ductile iron castings [@jones2007].

<figure id="f8">
<img src="figures/fig_energy.svg" alt="Process energy per part">
<figcaption><strong>Figure 8.</strong> On one boundary, scrap to rough part, the cast crankshaft needs less process energy, mainly because the forged route melts, casts and rolls its steel before forging it. Primary energy per part with Eq. 7: bar from @doe2015 on the billet mass, forging plant from @bee2021 (solid: only heating electric; hatched: up to all electric), foundry from @jones2007 (ticks: cupola, batch and heel induction melting). Own calculation.</figcaption>
</figure>

On this boundary the forged crankshaft needs 107–136 MJ and the cast one 56–104 MJ (Figure 8). The ranges do not overlap: even the heel-induction foundry stays below the most favourable forging case, and the ratio lies between 1.03 and 2.44. About half of the forged total, 55.6 MJ, is spent before the forge, in making the bar. As a check, the life-cycle inventory of electric arc furnace engineering steel reproduced by @ciupitu2015 gives 13.5 MJ/kg including upstream supply, above our 9.5 MJ/kg process value, as expected. Machining removes more metal from the forging (47.8 % against 40.1 % of unit cost) and lies outside the boundary, so it would widen the gap. Specific energy also depends on throughput, because idle and support power dominates at low rates [@gutowski2009], and energy makes up about 15–20 % of production cost in forging units [@bee2021].

<p class="tcap" id="t6"><strong>Table 6.</strong> Cost and energy summary per crankshaft.</p>

| Item | Forged steel | Ductile iron | Basis and source |
| --- | --- | --- | --- |
| Unit cost index (forged = 100) | 100 | 85.4 | 1991 cost model, as cited in @montazersadgh2007 |
| Machining share of unit cost | 47.8 % | 40.1 % | same |
| Labour, capital, tooling (USD 1991) | 12.54, 10.34, 3.54 | 6.69, 7.33, 2.76 | same |
| Material (USD 1991) | 13.99 | 17.44 | same |
| Die life (parts) | 15,000 (20,000 microalloyed) | – | same |
| Material yield | 0.65 (7 of 10.8 kg) | 0.65 (assumed part yield) | @ciupitu2015; @jones2007 |
| Primary energy per part, scrap to rough part | 107–136 MJ | 56–104 MJ | own, Eq. 7 |
