
## 1. Introduction {#s1}

The crankshaft turns the reciprocating force of the pistons into torque. Combustion and inertia loads bend and twist every throw once per revolution, so a crankshaft is designed against fatigue, and the crankpin fillet, where web and pin meet, is where cracks start [@fatemi2007; @jiregna2020]. Dynamic analysis of a single-cylinder engine showed that the peak load acts at a crank angle of 355°, where only bending is present, and that adding torsion does not change the von Mises stress range at the critical fillet [@montazersadgh2007]. Bending fatigue at the crankpin fillet is therefore the governing mode for this study.

Two routes compete for this part. Closed-die hot forging of medium-carbon or microalloyed steel gives high strength, ductility and a grain flow that follows the contour of the throw. Casting of pearlitic ductile iron gives a near-net shape with lower tooling cost and better damping, but lower stiffness and toughness [@cevik2012]. @liu2015 state, without giving a source, that ductile iron is used for about 80 % of German petrol crankshafts up to 1.5 L, while @cevik2012 describes forging as the choice when loads require higher strength. Neither route is better in general, so the comparison has to be made criterion by criterion.

### 1.1 Reference parts and method

The comparison is anchored on the only open study that tested both routes on matched parts. The Toledo project for the Forging Industry Educational Research Foundation tested a forged steel crankshaft (AISI 1045 type) and a ductile iron crankshaft from similar single-cylinder, four-stroke engines of about 460 cm³ and 9.3 kW [@fatemi2007]. The program covered monotonic, cyclic and impact tests on specimens cut from the parts, load-controlled bending fatigue tests of whole crankshafts [@williams2007], and dynamic stress analysis with optimisation and cost study [@montazersadgh2007]. The weighed masses were 3.80 kg (forged) and 3.58 kg (cast). The parts are smaller than a four-cylinder automotive crankshaft; the authors note that automotive analysis also treats a single throw and that the failure location was the same as in automotive parts [@fatemi2007]. We treat the absolute numbers as specific to this pair and carry ratios to the automotive case.

<figure id="f1">
<img src="figures/drawing_views.svg" alt="Front and left views of the reference crankshaft">
<figcaption><strong>Figure 1.</strong> The reference forged crankshaft, 353 mm long, has a 36.96 mm hollow crankpin on a 36.98 mm crank radius. Front and left views of our technical drawing (ISO first-angle projection), drawn from our parametric CAD model; dimensions in mm follow the drawing in @montazersadgh2007, and the two dimensions marked * were scaled from that drawing. The full drawing with top view, notes and title block is in Appendix C.</figcaption>
</figure>

Our own contribution is a set of calculations whose inputs are listed with their sources in Appendix A. Each method was first checked against a published result or a case with a known answer (Appendix B); for example, the life model reproduces the published predictions before it is extended. A parametric CAD model of the forged crankshaft was rebuilt from the dimensioned drawing in @montazersadgh2007 (Figure 1). Its steel mass is 3.865 kg, 1.7 % above the weighed part, which we accept as a check on the geometry. On this model we compute solidification moduli (Section 4), the equal-strength mass of an iron version (Section 7), component capacities fitted to the tests with run-outs, a service safety factor (Section 6), process energies on one boundary (Section 8) and a decision analysis without fixed weights (Section 10).


## 2. Manufacturing routes {#s2}

Both routes end in the same machining and surface-finishing sequence. The upstream steps are compared in Figure 2 and Table 1.

<figure id="f2">
<img src="figures/fig_process.svg" alt="Process flow of forging and casting routes">
<figcaption><strong>Figure 2.</strong> The two routes differ only up to rough machining; fillet rolling, hardening and grinding are shared. Own diagram. Parameters from @kandrotaite2018 (heating), @skubisz2011 (controlled cooling), @cevik2012 (forging steps, shell moulding, journal hardening), @cekici2025 (Mg treatment and inoculation), @wang2022 and @futas2024 (pouring temperatures of the cited trials), @dalquist2004 (shakeout) and @liu2015 (normalising).</figcaption>
</figure>

### 2.1 Closed-die hot forging

Crankshaft forging starts from continuously cast bar, which is cut to billets and heated, preformed, forged in finishing dies, clipped (trimmed) and calibrated [@cevik2012]. The geometry is too complex for warm or cold forging, so the part is hot forged; the Toledo report gives a heating range of 900–1100 °C and lists preform, finish, trim, coin, shot cleaning, machining, heat treatment and shot blasting as the main steps [@montazersadgh2007]. In current lines the billet is heated by induction. A four-segment, 6 m inductor for 38MnVS6 crankshaft billets delivers one billet every 24–28 s at a target exit temperature of 1250–1290 °C [@kandrotaite2018]. Lowering the start temperature to 1050 °C was used for a microalloyed pump crankshaft, because a fast mechanical press (0.5–0.8 m/s) adds deformation heat, about +20 °C near the flash gutter in the simulation [@skubisz2011].

The blocker and finisher impressions fill the throws while the excess metal is pushed into the flash gutter. Flash is the main material loss of the route. In a Turkish plant forging a 7 kg passenger-car crankshaft, the conventional process needed a 10.8 kg billet, a flash ratio of 54 %; a flash-reduced process brought the billet to 7.4 kg [@ciupitu2015]. Flashless forging needs the billet volume to equal the part volume and a good preform, which was achieved in laboratory trials but not fully in the one industrial trial reported by @kumaran_nd. Finite element simulation of die filling and die wear is replacing slow and costly trial-and-error die design [@kumar2021], but it needs realistic friction data. In a production crankshaft die, contact pressure reached 200–500 MPa in the flash land against at most 300 MPa in the part cavity, the lubricant broke down there, and only a friction model that accounted for this predicted complete filling of the counterweights [@nakamura2026]. The forging line studied by @ciupitu2015 produced one crankshaft every 35 s, 200,000 parts per year.

Dies are made of hot-work tool steels tempered two or three times near 500 °C. About 70 % of forging tools are withdrawn because of abrasive wear or plastic deformation [@ficak2024]. The die surface reaches 200–400 °C in service and up to 600 °C locally; in one plant, 42CrMo4 dies with zone hardfacing produced about 10,000–11,000 forgings against about 3,400–3,600 for conventional 37CrMoV5-1 dies [@turek2025]. After trimming, microalloyed steels are cooled under control instead of being quenched and tempered. In the pump crankshaft line the forging was air-cooled for 40 s during trimming, then cooled by forced air to 600–700 °C and held for about 120 s so that V(C,N) could precipitate in a fine ferrite–pearlite matrix [@skubisz2011]. The customer specification quoted by @kandrotaite2018 excludes martensite and bainite in 38MnVS6 crankshafts.

### 2.2 Ductile iron casting

Iron crankshafts are made in green-sand or shell moulds. In shell moulding the pattern is heated to 230–280 °C, and production comprises melting, Mg treatment, moulding and finishing [@cevik2012]. Iron is melted in cupolas or electric induction furnaces, and the output of a foundry is often set by its moulding line rather than by melting: one ductile-iron foundry with a 32 t/h cupola melted only 24 t/h because its moulding line could not take more [@jones2007]. In the step-block trials of @cekici2025, the melt from a 4 t induction furnace received 1.3 % FeSiMg and 0.25 % inoculant; the inoculant nucleates graphite and prevents carbides. Recommended practice for thin sections is a carbon equivalent of 4.3–4.7 %, 0.04–0.06 % residual Mg and gate velocities of 0.5–1.0 m/s to limit entrainment [@futas2024]. Pouring temperatures in the cited trials were 1250–1382 °C [@wang2022; @futas2024].

The casting stays in the mould for 5–30 min before shakeout. Sand use is about 5.5 t per tonne of castings, of which up to 90 % of green sand can be reused [@dalquist2004]. Gates and feeders are then removed. @liu2015 describes two practices from a six-cylinder crankshaft line: coated-sand or iron-shot shell moulds that cool faster and need a smaller machining allowance, and a coreless curved parting line that removed sand cores and chills. Pearlitic grades up to QT700 can be cast to grade, whereas QT800/QT900 are usually normalised near 800 °C [@liu2015]. Feeding of the casting is treated in Section 4.3.

### 2.3 Common finishing steps

Both forgings and castings are rough machined, drilled for oil passages and then surface treated. In the light-commercial crankshafts of @cevik2012, steel journals were induction hardened (austenitising 910 °C pin and 800 °C main, case depth 1.9 mm and 1.7 mm, at least 50 HRC) and the fillets were rolled with a roller at 55° to the crank axis. Final grinding can overheat the hardened layer; eddy-current testing detected tempered zones down to 50 µm depth on both forged and cast crankshafts [@zosch2016].

<p class="tcap" id="t1"><strong>Table 1.</strong> Process parameters of the two routes as reported in the cited studies.</p>

| Step | Closed-die hot forging (steel) | Casting (ductile iron) |
| --- | --- | --- |
| Starting stock | continuously cast bar, cut to billet [@cevik2012] | charge of scrap and pig iron; about 85 % scrap in ferrous foundries [@dalquist2004] |
| Thermal input | induction heating to 1250–1290 °C, 24–28 s per billet [@kandrotaite2018] | melting in cupola or induction furnace [@jones2007] |
| Shaping | preform, blocker and finisher impressions; 0.5–0.8 m/s press [@skubisz2011] | shell (pattern 230–280 °C) or green sand mould [@cevik2012] |
| Tooling | hot-work steel dies at about 200 °C, 200–500 MPa in the flash land [@nakamura2026]; 3,400–3,600 forgings per conventional die set [@turek2025] | patterns and core boxes; single-use sand, 5.5 t per t casting [@dalquist2004] |
| Production rate | 35 s per crankshaft, 200,000 per year on one line [@ciupitu2015] | melt rate 10.5–24 t/h, limited by the moulding line [@jones2007] |
| Material yield | 7 kg part from 10.8 kg billet, flash 54 % [@ciupitu2015] | part yield about 65 % for ductile iron [@jones2007] |
| Metallurgical control | controlled cooling, hold at 600–700 °C [@skubisz2011] | 1.3 % FeSiMg, 0.25 % inoculant [@cekici2025] |
| Post-forming | trim, coin, shot clean [@montazersadgh2007] | shakeout after 5–30 min, fettling [@dalquist2004] |
| Common finishing | machining, journal hardening (case 1.7–1.9 mm), fillet rolling, grinding [@cevik2012] | same |

## 3. Materials {#s3}

Table 2 lists the steels and irons that appear in the cited crankshaft studies. On the forged side three groups are used. Plain medium-carbon steels such as AISI 1045 are quenched and tempered or normalised; the Toledo forging had 0.45 % C [@williams2007]. Cr–Mo steels such as 42CrMo4 and 34CrNiMo6 serve heavily loaded diesel and power-plant crankshafts [@aliakbari2018; @castro2025]. Vanadium-microalloyed steels such as 38MnVS6 reach their strength through V(C,N) precipitation during controlled cooling and need no quench and temper [@kandrotaite2018; @kousadikar2014]. The Toledo report puts the saving from dropping the heat treatment at 5–10 % of the forging cost and quotes a 13 % reduction of final crankshaft cost when 35MV7 replaced AISI 4142 (Pichard et al., 1993, as cited in Montazersadgh & Fatemi, 2007). The price is a small fatigue penalty: deep-rolled microalloyed crankshaft steels reached 370–390 MPa in rotating bending against 410 MPa for a quenched-and-tempered alloy steel [@quraishi2012], and @skubisz2016 also rank the fatigue strength of directly cooled grades below quench-and-temper grades. Machining accounts for 50–60 % of the production cost of microalloyed forgings, so the better machinability of ferrite–pearlite structures matters [@siwiec2020].

On the cast side crankshafts use pearlitic grades from EN-GJS-600-3 to EN-GJS-800-2, or QT600–QT900 in Chinese practice, with elongation above 2 % [@liu2015]. Copper (about 0.5–1 %) stabilises pearlite [@cekici2025; @cevik2012], and @liu2015 report that a Cu–Sn addition replaced Cu–Mo at lower cost. Austempered ductile iron (ADI) gives higher strength through an ausferritic matrix whose retained austenite transforms under strain [@inoue2020]. In the cost model discussed in Section 8 it was the most expensive of four options.

<p class="tcap" id="t2"><strong>Table 2.</strong> Representative crankshaft materials in the cited studies (wt%).</p>

| Material | Route | C | Si | Mn | Other | Application | Source |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AISI 1045 type | forged | 0.45 | 0.27 | – | – | single-cylinder engine | @williams2007 |
| 38MnVS6 | forged, controlled cooled | 0.38 | 0.56 | 1.42 | V 0.10 | 5-cylinder light-commercial diesel | @cevik2012 |
| 42CrMo4 | forged, Q&T | 0.41 | – | 0.74 | Cr 1.16 | wheel-loader diesel | @aliakbari2018 |
| Ductile iron | cast | 3.44 | 2.38 | – | – | single-cylinder engine | @williams2007 |
| EN-GJS-800-2 | shell cast, as-cast | 3.89 | 2.20 | 0.58 | Cu 0.96 | 5-cylinder light-commercial diesel | @cevik2012 |
| EN-GJS-700 (GGG 70) | cast | 3.4–3.6 | 2.2–2.4 | 0.2–0.5 | Cu 0.5–0.8 | 4-cylinder diesel | @farrahi2011 |

## 4. Microstructure, defects and solidification {#s4}

### 4.1 Forged steel: grain flow and inclusions

Hot working refines the dendritic structure and segregation of the stock and aligns the grain flow with the directions of maximum strength; castings have neither grain flow nor directional strength [@montazersadgh2007]. The effect is measurable. Rotating-bending specimens cut along the grain flow at the fillet of a 38MnVS6 crankshaft reached 420 MPa, against 380 MPa across the flow at the pin [@kousadikar2014], and @quraishi2012 found about 10 % higher fatigue strength where the flow runs parallel to the fillet surface. The Toledo forging showed the same anisotropy in impact: 58.3 J in the L-T and 38.3 J in the T-L orientation at 26 °C [@williams2007]. Controlled cooling gave a finer pearlite and ferrite than quench and temper in a microalloyed pump crankshaft, although hardness still varied by up to 18 HB across the part [@skubisz2011].

Forging defects are mostly inherited from the steel. Inclusions were blamed in two failed heavy-duty crankshafts: oxidised inclusions in a 42CrMo4 part [@aliakbari2018], and 550 particles per mm² in a 34CrNiMo6 part, roughly five times the count of comparison steels, with the lowest fatigue crack-growth threshold of the set, 6.6 MPa√m [@castro2025]. Heating also costs surface material: scale of 0.9–2 % of the charge mass and decarburisation up to 150–250 µm deep were measured for two industrial heaters [@hawryluk2022].

### 4.2 Ductile iron: graphite, matrix and section size

The properties of ductile iron follow from the nodule count, nodularity and the ferrite–pearlite ratio, and all three depend on cooling rate. In step blocks from 5 to 50 mm, the nodule count fell from about 418 to 142 per mm² and the pearlite fraction from 91 % to 74 %, with hardness falling from 268 to 249 HB [@cekici2025]. Faster cooling also gave more and smaller nodules in simulated and cast plates [@kubo2015]. Graphite nodules bond weakly to the matrix and act as small notches; strain concentrates next to them [@inoue2020], and fatigue cracks in iron crankshafts started where surface nodules debonded [@cevik2012].

The typical casting defects are micro-shrinkage porosity, inclusions and, in heavy sections, chunky graphite. Micro-shrinkage cannot be fully removed by process optimisation, and commercial simulation predicts macro- but not micro-porosity [@ronchei2023; @benedetti2026]. Heavy sections that solidify for about 12 h formed chunky graphite and lost 30 % of their fatigue limit [@benedetti2017]; such sections are far thicker than a crankshaft, but they show the direction of the effect. Table 3 summarises how each feature acts on fatigue.

<p class="tcap" id="t3"><strong>Table 3.</strong> Microstructural features and defects, and their effect on crankshaft fatigue.</p>

| Route | Feature | Effect reported | Source |
| --- | --- | --- | --- |
| Forged | grain flow parallel to fillet | about 10 % higher fatigue strength than transverse flow | @kousadikar2014; @quraishi2012 |
| Forged | inclusions (oxides, MnS) | crack origins; low ΔK<sub>th</sub> with high inclusion count | @aliakbari2018; @castro2025 |
| Forged | scale, decarburisation | 0.9–2 % mass loss; 150–250 µm decarburised layer | @hawryluk2022 |
| Cast | nodule count, pearlite fraction | fall with section size; hardness and strength fall | @cekici2025 |
| Cast | graphite nodules at surface | debonding starts fatigue cracks | @cevik2012; @deguchi2017 |
| Cast | micro-shrinkage pores | preferential initiation; up to 40 % lower fatigue strength | @benedetti2026; @ronchei2023 |
| Cast | chunky graphite (heavy sections) | 30 % lower fatigue limit at 12 h solidification | @benedetti2017 |

### 4.3 Feeding and the hot spot of a cast crankshaft

Ductile iron expands while graphite precipitates, so part of the solidification shrinkage is fed from within the casting. How much is available depends on the pouring temperature, the mould rigidity and the feeding design. Cubic test castings with a modulus of 15 mm were sound without a riser when poured at 1250 °C into rigid coated sand, but developed porosity or surface sinks at 1300–1350 °C [@wang2022]. In 70 mm plates the theoretical volume balance was positive and shrinkage cavities still formed at the last region to solidify [@miyamoto2018]. In a brake-disc casting, increasing the feeders from three to six lowered the simulated shrinkage probability in the ribs from over 90 % to below 1 % [@futas2024], and control of the eutectic composition cut the shrinkage rate of crankshaft castings from 1.44 % to 0.19 % [@liu2015].

To locate the last region to solidify in a crankshaft, we applied Chvorinov's rule to our CAD model:

<div class="eq"><span class="ebody">t<sub>s</sub> = C<sub>m</sub> M<sup>2</sup>, &nbsp; M = V/A &nbsp; ⇒ &nbsp; t<sub>s,i</sub>/t<sub>s,j</sub> = (M<sub>i</sub>/M<sub>j</sub>)<sup>2</sup></span><span class="enum"> <span class="ecite">[@weber2023]</span>(1)</span></div>

The mould constant C<sub>m</sub> depends on alloy, mould and pouring temperature [@weber2023], but it cancels when two regions of the same casting are compared, so only time ratios are reported. The as-cast envelope (oil bore and centre hole filled) was cut into eight axial regions. For each region, V is the region volume and A the surface that loses heat to the mould. Cut faces between regions are excluded, and a section step face is assigned to the larger section. As a check, a cube of side a gives M = a/6 and an interior slice of the pin gives M = d/4.


Axial slicing gives the crankpin the largest modulus, M = 9.24 mm, against 7.6–7.9 mm for the webs and 8.0–8.4 mm for the main journal and collars (Figure 3, bottom). Slices cannot see junctions, so we extended the inscribed-circle idea of riser design to three dimensions. The as-cast envelope was divided into 0.5 mm cubic cells, and for every interior cell we found the radius r of the largest sphere that fits there. For a sphere M = r/3, so r ranks regions as the modulus does. On a cube the method returns r = a/2, and on a cylinder its radius to within one cell. The largest spheres, r = 21.7–21.8 mm, sit where the collars meet the webs on the shaft axis, not in the crankpin (r = 18.1 mm) (Figure 3, top). The crankpin is still a separate hot spot. The best path from it to either junction crosses the web with a neck of r = 11.8 mm, which freezes at about 0.43 of the crankpin time. Under these assumptions the cast crankshaft has three hot spots: two collar–web junctions that a feeder on a collar could reach, and the crankpin, isolated next to the fillet that carries the highest stress (Section 6), which has to rely on graphite expansion, a chill or a feeder of its own. The pin modulus is 62 % of the cube that @wang2022 cast sound without a riser at 1250 °C, so a low pouring temperature in a rigid mould may keep the pin sound, but this was shown only for a cube. Local modulus also matters for strength: in thick castings, a change in casting modulus changed the fatigue strength of the same iron by 11.7–16.7 % [@weber2023]. The model has no fillets, gating or cores and uses the forged geometry, so it locates problem regions rather than predicting defects.

<figure id="f3">
<img src="figures/fig_modulus_map.svg" alt="Hot spots of the as-cast envelope">
<figcaption><strong>Figure 3.</strong> The largest inscribed spheres lie at the collar–web junctions; the crankpin is a separate hot spot behind a thinner web. Top: radius of the largest inscribed sphere in the mid-plane section of the as-cast envelope (CAD model of Figure 1, 0.5 mm cells); circles mark the three largest local maxima. Bottom: slab modulus V/A of eight axial regions (Eq. 1) and the largest sphere modulus r/3 in each region. Own calculation.</figcaption>
</figure>

## 5. Mechanical properties {#s5}

Table 4 compares the monotonic and impact properties. In the Toledo pair the forged steel is ahead on every monotonic property: yield strength is 52 % higher, ultimate strength 26 % higher, and reduction in area 58 % against 6 % [@fatemi2007]. The largest gap is in impact: at 26 °C the steel absorbed 58.3 J (L-T) and the iron 4.9 J [@williams2007], a ratio of 11.9. The Toledo authors stress this because a sudden engine stop can impose an impact load [@fatemi2007]. The cyclic yield strengths are almost equal, 505 MPa and 519 MPa [@williams2007], so under cyclic loading the yield advantage of the steel largely disappears.

The gap depends on the grades compared. The EN-GJS-800-2 crankshafts tested by @cevik2012 were harder than the 38MnVS6 steel crankshafts (294.5 HB against 270.9 HB) and only 7 % lower in ultimate strength (878 MPa against 943 MPa), but their elongation was 3.2 % against 12.0 %. Ductile iron is also less stiff: its elastic modulus is 178 GPa against 221 GPa for steel [@williams2007]. Lower stiffness means more crankshaft deflection and vibration, while the graphite damps vibration [@cevik2012; @liu2015].

<p class="tcap" id="t4"><strong>Table 4.</strong> Monotonic and impact properties of the reference crankshafts and a modern grade pair.</p>

| Property | Forged steel [@williams2007] | Ductile iron [@williams2007] | Ratio iron/steel | 38MnVS6 [@cevik2012] | EN-GJS-800-2 [@cevik2012] |
| --- | --- | --- | --- | --- | --- |
| Ultimate strength (MPa) | 827 | 658 | 0.80 | 943 | 878 |
| Yield strength, 0.2 % (MPa) | 625 | 412 | 0.66 | 642 | 557 |
| Elongation (%) | 54 | 10 | 0.19 | 11.96 | 3.18 |
| Reduction in area (%) | 58 | 6 | 0.10 | – | – |
| Hardness | 23 HRC | 18 HRC | 0.78 | 270.9 HB | 294.5 HB |
| Elastic modulus (GPa) | 221 | 178 | 0.81 | – | – |
| Cyclic yield strength (MPa) | 505 | 519 | 1.03 | – | – |
| Charpy V, 26 °C (J) | 58.3 (L-T), 38.3 (T-L) | 4.9 | 0.08 | – | – |

<p class="tnote"><em>Note.</em> The elongation of the Toledo forged steel is given as printed in the source table.</p>
