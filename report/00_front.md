---
course: ME361 Manufacturing Processes
citation_style: APA 7
---
<div class="cover">
<div class="cover-unit">Department of Mechanical Engineering</div>
<div class="cover-course">ME361 Manufacturing Processes · Term Assignment</div>
<div class="cover-title">Comparative Evaluation of Forged and Cast Automotive Crankshafts in Terms of Mechanical Performance, Fatigue Life, and Manufacturing Economics</div>
<img class="cover-img" src="figures/cover_render.png" alt="Reference crankshaft model">
<div class="cover-meta">
<p><strong>Prepared by</strong><br>{{MEMBERS}}</p>
<p>November 2026</p>
</div>
</div>

<span class="runhead">Forged vs cast crankshafts</span>

<div class="abstract" markdown="1">

**Abstract.** Crankshafts for passenger-car and light-duty engines are made by closed-die hot forging of steel or by casting ductile iron. This report compares the two routes, using published component tests as the anchor and adding our own calculations on a CAD model of the reference part. With run-outs treated as censored lives, the forged crankshaft carried 469 N·m and the cast one 308 N·m at 10<sup>6</sup> cycles (ratio 1.52); five pairs from two other programmes, rolled or nitrided, gave 1.27–2.09, and the steel was twelve times tougher. In their engine both parts are adequate, with safety factors of 3.2 and 1.8 at 10<sup>7</sup> cycles, but the iron keeps almost no margin at car-like lives. Made equally strong by enlarging the crankpin in a CAD model, the iron part loses its mass advantage (3.73–3.81 against 3.80 kg). It costs 15 % less and, from scrap to rough part, needs 56–104 MJ against 107–136 MJ, because the forged route also melts and rolls its steel. A three-dimensional hot-spot analysis isolates the crankpin next to the critical fillet. With toughness as a screen, the choice turns at a fatigue weight of about 0.35: forged steel for impact, overload or high output, fillet-rolled ductile iron for cost-driven engines with moderate loads.

**Keywords:** crankshaft; closed-die forging; ductile iron casting; component fatigue; censored data; fillet rolling; process energy

</div>

<div class="nomen" markdown="1">

## Nomenclature {.unnumbered}

| Symbol | Meaning | Symbol | Meaning |
| --- | --- | --- | --- |
| S<sub>a</sub>, S<sub>m</sub> | stress amplitude, mean stress (MPa) | M | casting modulus V/A (mm) |
| R | stress ratio S<sub>min</sub>/S<sub>max</sub> | t<sub>s</sub> | solidification time |
| σ′<sub>f</sub>, b | Basquin coefficient and exponent | Z | section modulus (mm³) |
| S<sub>u</sub> | ultimate tensile strength (MPa) | N<sub>f</sub> | cycles to crack initiation |
| K<sub>t</sub>, K<sub>f</sub> | elastic and fatigue notch factor | CVN | Charpy V-notch energy (J) |
| q | notch sensitivity | MJ | primary energy unless stated |
| Q&T | quench and temper | ADI | austempered ductile iron |
| M<sub>6</sub> | moment amplitude at 10<sup>6</sup> cycles (N·m) | r | inscribed sphere radius (mm) |
| √area | defect size parameter (µm) | toe | tonne of oil equivalent (41.868 GJ) |

</div>

<div class="toc" markdown="1">

## Contents {.unnumbered}

<ul class="toc-list">
<li><a href="#s1">1. Introduction</a></li>
<li><a href="#s2">2. Manufacturing routes</a></li>
<li><a href="#s3">3. Materials</a></li>
<li><a href="#s4">4. Microstructure, defects and solidification</a></li>
<li><a href="#s5">5. Mechanical properties</a></li>
<li><a href="#s6">6. Fatigue performance</a></li>
<li><a href="#s7">7. Weight for the same design</a></li>
<li><a href="#s8">8. Manufacturing economics and energy</a></li>
<li><a href="#s9">9. Reliability, failure and inspection</a></li>
<li><a href="#s10">10. Engineering evaluation</a></li>
<li><a href="#s11">11. Conclusions</a></li>
<li><a href="#sref">References</a></li>
<li><a href="#sappa">Appendix A. Input data</a></li>
<li><a href="#sappb">Appendix B. CAD model and calculation steps</a></li>
<li><a href="#sappc">Appendix C. Technical drawing</a></li>
</ul>

<p class="toc-sub"><strong>Figures</strong></p>
<ul class="toc-list toc-small">
<li><a href="#f1">Figure 1. Reference crankshaft, front and left views from the CAD model</a></li>
<li><a href="#f2">Figure 2. Process routes from bar or melt to finished crankshaft</a></li>
<li><a href="#f3">Figure 3. Hot spots of the as-cast envelope</a></li>
<li><a href="#f4">Figure 4. Component S–N data with censored fits</a></li>
<li><a href="#f5">Figure 5. Forged-to-cast fatigue ratio across test programmes</a></li>
<li><a href="#f6">Figure 6. Mass of the reference crankshaft under five design assumptions</a></li>
<li><a href="#f7">Figure 7. Technical cost model breakdown</a></li>
<li><a href="#f8">Figure 8. Process energy per part on one boundary</a></li>
<li><a href="#f9">Figure 9. Decision analysis without fixed weights</a></li>
</ul>

<p class="toc-sub"><strong>Tables</strong></p>
<ul class="toc-list toc-small">
<li><a href="#t1">Table 1. Process parameters of the two routes</a></li>
<li><a href="#t2">Table 2. Representative crankshaft materials</a></li>
<li><a href="#t3">Table 3. Microstructural features and defects</a></li>
<li><a href="#t4">Table 4. Monotonic properties</a></li>
<li><a href="#t5">Table 5. Notch factors, test lives and capacities</a></li>
<li><a href="#t6">Table 6. Cost and energy summary</a></li>
<li><a href="#t7">Table 7. Documented crankshaft failures</a></li>
<li><a href="#t8">Table 8. Decision criteria and route selection</a></li>
</ul>

</div>

