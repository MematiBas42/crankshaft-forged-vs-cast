
## 9. Reliability, failure and inspection {#s9}

### 9.1 How crankshafts fail

In the Toledo tests, circumferential cracks formed in the rear crankpin fillet of both forged and cast crankshafts, at the location FEA had marked as critical. Crack growth took a significant share of the total life, and it was slower in the forged crankshaft [@fatemi2007]. In the rolled light-commercial crankshafts tested by @cevik2012, cracks started at the pin fillet and ran at about 55° to the axis. They started at debonded graphite nodules in the iron and at MnS inclusions or surface irregularities in the steel, often at several sites at once. Fracture surfaces of steel showed striations, which could not be resolved on the iron.

Service failures follow the same pattern, as Table 7 shows. Most start at a crankpin fillet in bending. The root causes differ: a cracked bedplate in one case [@fonte2015], inclusions in the steel in two others [@aliakbari2018; @castro2025] and the fillet rolling process in the cast case [@farrahi2011]. In that case several four-cylinder diesel crankshafts in GGG 70 broke at the same first crankpin fillet with a brittle, cleavage-type fracture and no beach marks, although FEA put the fillet stress at about 15 % of yield. The failures stopped after the manufacturer optimised the fillet rolling [@farrahi2011]. At the production scale, controlling the eutectic composition reduced broken iron crankshafts from 450 to 120 ppm [@liu2015].

<p class="tcap" id="t7"><strong>Table 7.</strong> Documented crankshaft failures and the causes given by the authors.</p>

| Case | Material, route | Location and mode | Cause given by the authors | Source |
| --- | --- | --- | --- | --- |
| Wheel-loader diesel, 102 kg, 4800 h | 42CrMo4, forged | 5th crankpin fillet, rotating-bending fatigue | oxidised inclusions, surface hardness gradient (cause not proven) | @aliakbari2018 |
| Power-plant engine (one of at least 12 crankshaft failures in Brazilian plants, 2012–2017) | 34CrNiMo6, forged, Q&T | crankpin stress raisers, fatigue | inclusion density 550 per mm², ΔK<sub>th</sub> 6.6 MPa√m | @castro2025 |
| 2.0 L boxer diesel, 95,000 km | not reported | crankpin-web fillet, bending fatigue | cracked bedplate and bearing shells | @fonte2015 |
| 4-cylinder diesel, several parts | GGG 70 ductile iron, cast | 1st crankpin fillet, brittle | fillet rolling parameters | @farrahi2011 |
| 6-cylinder diesel production | QT ductile iron, cast | breakage rate 450 ppm | shrinkage, cut to 120 ppm by CE control | @liu2015 |

### 9.2 Defect tolerance and inspection

The two routes need different inspection. In ductile iron the harmful defect size can be expressed through the √area parameter. @deguchi2017 predict the fatigue limit of smooth iron as 0.25 σ<sub>B</sub> + 110 MPa and, with a defect, as σ<sub>w</sub> = F<sub>loc</sub> (0.34 σ<sub>B</sub> + 170) (√area)<sup>−1/6</sup> ((1 − R)/2)<sup>α</sup>, with F<sub>loc</sub> = 1.43 for surface defects, α = 0.557, σ in MPa and √area in µm. For the Toledo iron (σ<sub>B</sub> = 658 MPa) the first relation gives 274.5 MPa. Deguchi et al. define the limit at 10<sup>7</sup> cycles, and the value lies between the highest specimen amplitude without failure, 240.5 MPa (run-outs at 5×10<sup>6</sup> cycles), and the lowest with failure, 285.0 MPa [@williams2007], so we applied the model to it, although it was fitted to a ferritic-pearlitic grade. Defects below √area = 74 µm are then harmless at R = −1, close to the 80 µm found by @deguchi2017. At the service stress of the cast crankpin fillet (local amplitude 110 MPa, R = −0.13; Section 6.4) the tolerable surface defect is about √area = 2.6 mm by this relation, which lies beyond the 80–1500 µm range in which @deguchi2017 validated it. Their long-crack threshold of 13.3 MPa√m gives 2.7 mm by fracture mechanics, so the two routes agree and in its own engine the casting is not defect-limited. The tolerance falls with the sixth power of stress: a design that raised the fillet stress by 50 % would cut it to 0.23 mm. For comparison, a 1 mm surface defect reduced the fatigue strength by a factor of 2.5 in the tests of @groza2018, who also showed that the allowable defect size varies over the surface of a part, so inspection can concentrate on the highly stressed zones. For a crankshaft that zone is the crankpin fillet, which Section 4.3 found next to an isolated hot spot, while the larger hot spots at the collar–web junctions lie at fillets that carry lower stress [@montazersadgh2007].

On forged crankshafts, ultrasonic testing with a double-oblique 2.5 MHz probe reached defects under the fillet, and metal magnetic memory testing graded 50 crankshafts of forged 45 steel into three damage classes by a stress-concentration coefficient [@shi2020]. Grinding burn in hardened journals is detected by nital etching in current practice, and eddy-current probes found tempered zones of 50 µm on forged and cast parts alike [@zosch2016].

## 10. Engineering evaluation {#s10}

Table 8 collects the criteria for the reference pair. Fixed weights would mostly reflect the analyst's choice, so we report two quantities that do not depend on a single weight set: the fatigue weight at which the ranking would flip, and the share of random weight sets in which each route ranks first. Each criterion x is first normalised to a score between 0 and 1:

<div class="eq"><span class="ebody">s = x / x<sub>max</sub> (benefit), &nbsp; s = x<sub>min</sub> / x (cost)</span><span class="enum">(8)</span></div>

Toughness cannot be traded against cost or mass in a weighted sum, because a 12-fold gap swamps the other criteria. We treat it as a screen instead. Where impact or overload governs the design, as the Toledo authors point out for a sudden engine stop [@fatemi2007], forged steel is chosen and no weighting is needed. Charpy energy is 11.9 times higher in the L-T and 7.8 times higher in the T-L direction. Process energy enters the base case with values drawn from the ranges of Section 8.2, which no longer overlap. The cost index belongs to the 14.8 kg crankshaft of the 1991 model, while the other criteria come from the 3.8 kg Toledo pair, so its use here assumes that the cost structure carries over to the smaller part.

<p class="tcap" id="t8"><strong>Table 8.</strong> Decision criteria for the reference pair and their normalised scores (Eq. 8).</p>

| Criterion | Forged steel | Ductile iron | Score forged / cast | Basis |
| --- | --- | --- | --- | --- |
| Moment capacity at 10<sup>6</sup> cycles (N·m) | 469 | 308 | 1.00 / 0.66 | own, Eq. 5 (Section 6.3) |
| Charpy V, 26 °C (J) | 58.3 | 4.9 | screen | @williams2007 |
| Mass (kg) | 3.80 | 3.58 | 0.94 / 1.00 | @montazersadgh2007 |
| Unit cost index | 100 | 85.4 | 0.85 / 1.00 | 1991 cost model, 14.8 kg part (Section 8.1) |
| Process energy (MJ) | 107–136 | 56–104 | 0.66 / 1.00 at midpoints | own, Eq. 7 (Section 8.2) |
| Equal-weight total of the four criteria | | | 0.86 / 0.91 | own |

With the four criteria weighted equally the cast crankshaft scores higher (0.91 against 0.86). Forged steel ranks first once fatigue receives more than 35 % of the weight, the rest shared equally; with Williams' conservative ratio of 1.36 the threshold is 41 %. Over 20,000 random weight sets drawn uniformly over all combinations (Dirichlet, α = 1), with energy drawn for each set from its range, cast iron ranked first in 69 % (Figure 9). Without energy the result turns to 60 % for forging, and if toughness is kept as an ordinary weighted criterion, forging ranks first in 76 % of the sets. Once toughness is screened out, the choice is a trade-off between fatigue capacity on one side and cost, mass and energy on the other, and it turns at a fatigue weight of about 0.35–0.4.

These results describe the reference pair, an unrolled single-throw crankshaft from a small engine. Carried over to automotive selection, the evidence points to forged steel wherever impact, overload or high specific output governs the design, as in diesel engines with high cylinder pressure or engines exposed to sudden stops and torsional shocks: the toughness screen decides there, and the forged crankshafts stayed 27–109 % stronger in every programme with a comparable iron, rolled or nitrided (Sections 5 and 6.6). Where cost and volume govern and loads are moderate, as in high-volume petrol engines, fillet-rolled pearlitic ductile iron costs 15 % less and needs less process energy, provided feeding and inspection at the crankpin are controlled (Sections 4.3, 8 and 9.2); rolling matters more for the iron, because unrolled it keeps almost no margin at car-like lives (Section 6.4); @liu2015 state that ductile iron is used for about 80 % of German petrol crankshafts up to 1.5 L. Casting gains further at volumes too small to pay for forging dies, where tool cost can reach 31 % of production cost [@turek2025]. Mass is a weak argument for either route. The 8.1 % advantage of iron at equal geometry is used up once the iron is made equally strong (3.73–3.81 kg against 3.80 kg; Section 7), and forged steel can turn its strength margin into lower mass by redesigning the webs [@montazersadgh2007].

<figure id="f9">
<img src="figures/fig_decision.svg" alt="Decision analysis">
<figcaption><strong>Figure 9.</strong> With toughness screened out, forging ranks first once fatigue carries more than about 35 % of the weight; energy, mass and cost favour casting. Left: weighted score against the weight on fatigue capacity, the rest shared equally by the other criteria (solid: process energy at the range midpoints; dash-dot: energy excluded; the two cast lines coincide). Right: share of 20,000 random weight sets in which each route ranks first. Own calculation with Eq. 8 and the inputs of Table 8.</figcaption>
</figure>

## 11. Conclusions {#s11}

1. Forging and casting differ only up to rough machining. Forging puts its cost into dies, presses and induction heating (1250–1290 °C) and loses about one third of the billet as flash. Casting puts it into melting, Mg treatment and moulds and loses a similar share in gates and risers.
2. The forged steel of the reference pair is stronger and far tougher: yield strength is 52 % higher and Charpy energy 11.9 times higher. Its cyclic yield strength is almost the same as the iron's, and a modern EN-GJS-800-2 is harder than 38MnVS6 and only 7 % lower in ultimate strength.
3. The component tests rank the routes clearly. With run-outs treated as censored lives, the forged crankshaft carries 469 N·m and the cast one 308 N·m at 10<sup>6</sup> cycles, a ratio of 1.52 and at least 1.40. The published notch-factor model cannot reproduce the forged run-outs and understates the steel. Five pairs from two other programmes with comparable irons, rolled or nitrided, give ratios of 1.27–2.09.
4. In their own engine both crankshafts are adequate, with safety factors of 3.2 (forged) and 1.8 (cast) at 10<sup>7</sup> cycles. Extended to a car life of 3.6×10<sup>8</sup> cycles they fall to 2.4 and 1.07. At the service stress of the cast fillet, surface defects up to about √area = 2.6 mm are tolerable, but the tolerance falls with the sixth power of any stress increase.
5. Made equally strong by growing the crankpin, the iron crankshaft weighs 3.73–3.81 kg against 3.80 kg for the forging, so its density advantage is used up. It costs 15 % less in the technical cost model and, on one boundary from scrap to rough part, needs 56–104 MJ against 107–136 MJ, because the forged route also melts, casts and rolls its steel.
6. The largest inscribed spheres of the as-cast envelope lie at the collar–web junctions (r = 21.7–21.8 mm), while the crankpin (r = 18.1 mm) is an isolated hot spot behind an 11.8 mm web neck, next to the fatigue-critical fillet. Feeding control and inspection of the cast route belong there.

**Limitations.** The test anchor is one pair of small single-throw crankshafts from one supplier each; the other programmes are known only from a secondary reproduction and differ in treatment and iron grade. The censored fit rests on nine forged and eleven cast tests with forged failures at two load levels, and lives beyond 4×10<sup>6</sup> cycles are extrapolations without a fatigue limit. The service stresses come from the FEA of the source, not from measurement. The cost data date from 1991, refer to a heavier part and are used as an index. The energy boundary excludes the production of charge materials, alloys and electrodes, and the forging-plant value is an Indian audit average applied to a U.S. part. The equal-strength masses and the hot-spot map are beam-theory and geometric estimates on the forged geometry, not FEA or casting simulation. Further work would test rolled pairs of equal base strength to 10<sup>7</sup> cycles, run a casting simulation of the real cast design, and build a current cost model.

## Author contributions {.unnumbered}

{{CONTRIBUTIONS}}

## Use of AI tools {.unnumbered}

The outline of the report and the structure of the comparison were set by the author. Generative AI tools supported three stages of the work. In the research stage they helped to search the literature and to read data tables that are printed as images in older reports; this is how the test programmes of Chatterley and Murrell and of Pichard et al. entered the comparison (Section 6.6). In the design stage they helped to set up the parametric CAD model and the calculations. In the checking stage they were used to re-derive key numbers independently and to compare every value with the full text of its source, which, for example, located a 3 % difference between two tables of @williams2007 (Section 6.4). The author checked all results and takes responsibility for the content.

## References {#sref .unnumbered}

{{REFERENCES}}
