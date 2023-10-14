# Example rankings (train)

Top 3 titles per method, ✓ = annotated evidence.

## BM25 finds it, TAS-B doesn't (RR 1 vs < 0.1)

BM25:

**Activation of PPM1D enhances p53 function.** (claim 69, gold: [4414547, 5956380])

1. [5956380] Exome sequencing identifies somatic gain-of-function PPM1D mutations in brainstem gliomas ✓
2. [4414547] Mosaic PPM1D mutations are associated with predisposition to breast and ovarian cancer ✓
3. [21307488] HER-2/neu induces p53 ubiquitination via Akt-mediated MDM2 phosphorylation

TAS-B:

**Activation of PPM1D enhances p53 function.** (claim 69, gold: [4414547, 5956380])

1. [11903247] Regulation of autophagy by cytoplasmic p53
2. [25901598] An acetylation switch in p53 mediates holo-TFIID recruitment.
3. [14460402] p63 Regulates adult neural precursor and newly born neuron survival to control hippocampal-dependent Behavior.

BM25:

**BCL-2 activation antagonizes the apoptotic effects of c-Myc.** (claim 155, gold: [37549932])

1. [37549932] Antiapoptotic BCL-2 is required for maintenance of a model leukemia. ✓
2. [34439544] Examining BCL-2 family function with large unilamellar vesicles.
3. [39424916] Wedelolactone exhibits anti-fibrotic effects on human hepatic stellate cell line LX-2.

TAS-B:

**BCL-2 activation antagonizes the apoptotic effects of c-Myc.** (claim 155, gold: [37549932])

1. [34439544] Examining BCL-2 family function with large unilamellar vesicles.
2. [9197092] Molecular mechanisms of (-)-epicatechin and chlorogenic acid on the regulation of the apoptotic and survival/p
3. [34436231] Role for c-myc in activation-induced apoptotic cell death in T cell hybridomas.

BM25:

**Deltex interacts with eIF3. There is no known interaction between Deltex and elF3** (claim 331, gold: [9505448])

1. [9505448] The Translation Initiation Factor 3f (eIF3f) Exhibits a Deubiquitinase Activity Regulating Notch Activation ✓
2. [4452659] Autophagy mediates degradation of nuclear lamina
3. [35231675] CLIP-170 interacts with dynactin complex and the APC-binding protein EB1 by different mechanisms.

TAS-B:

**Deltex interacts with eIF3. There is no known interaction between Deltex and elF3** (claim 331, gold: [9505448])

1. [17768946] XRCC4's interaction with XLF is required for coding (but not signal) end joining
2. [26118532] The different biological effects of telomestatin and TMPyP4 can be attributed to their selectivity for interac
3. [20659283] Human CYP3A4 and murine Cyp3A11 are regulated by equol and genistein via the pregnane X receptor in a species-

## TAS-B finds it, BM25 doesn't (RR 1 vs < 0.1)

BM25:

**Antimicrobial agents are less effective due to the pressure of antimicrobial usage.** (claim 121, gold: [31460499])

1. [24157077] Cationic host defense (antimicrobial) peptides.
2. [43165768] In vitro antimicrobial activity of mangrove plant Sonneratia alba.
3. [36497180] Drug-resistant Salmonella in the United States: an epidemiologic perspective.

TAS-B:

**Antimicrobial agents are less effective due to the pressure of antimicrobial usage.** (claim 121, gold: [31460499])

1. [31460499] Resistance to antimicrobials in humans and animals. ✓
2. [12801438] Plant products as antimicrobial agents.
3. [4695107] The challenges of overcoming antibiotic resistance: Plant extracts as potential sources of antimicrobial and r

BM25:

**Cellular clocks are associated with mitosis timing in NIH 3T3 cells.** (claim 241, gold: [2212067])

1. [11557602] Control of cellular cholesterol efflux by the nuclear oxysterol receptor LXR alpha.
2. [14471161] Cancer inhibition through circadian reprogramming of tumor transcriptome with meal timing.
3. [4385779] Circadian Clocks in Human Red Blood Cells

TAS-B:

**Cellular clocks are associated with mitosis timing in NIH 3T3 cells.** (claim 241, gold: [2212067])

1. [2212067] Robust synchronization of coupled circadian and cell cycle oscillators in single mammalian cells ✓
2. [6472746] Increased CDK1 activity determines the timing of kinetochore-microtubule attachments in meiosis I
3. [4899981] Human cancer cells utilize mitotic DNA synthesis to resist replication stress at telomeres regardless of their

BM25:

**Cellular clocks are not predictive of mitosis timing in NIH 3T3 cells.** (claim 242, gold: [2212067])

1. [11557602] Control of cellular cholesterol efflux by the nuclear oxysterol receptor LXR alpha.
2. [14471161] Cancer inhibition through circadian reprogramming of tumor transcriptome with meal timing.
3. [4385779] Circadian Clocks in Human Red Blood Cells

TAS-B:

**Cellular clocks are not predictive of mitosis timing in NIH 3T3 cells.** (claim 242, gold: [2212067])

1. [2212067] Robust synchronization of coupled circadian and cell cycle oscillators in single mammalian cells ✓
2. [4899981] Human cancer cells utilize mitotic DNA synthesis to resist replication stress at telomeres regardless of their
3. [6472746] Increased CDK1 activity determines the timing of kinetochore-microtubule attachments in meiosis I

## Both miss (RR < 0.1 for every method)

BM25:

**Female carriers of the Apolipoprotein E4 (APOE4) allele have increased risk for Alzheimer's disease.** (claim 414, gold: [6309659])

1. [4709641] Gain of toxic Apolipoprotein E4 effects in Human iPSC-Derived Neurons Is Ameliorated by a Small-Molecule Struc
2. [12443371] Apolipoprotein E genotype and concussion in college athletes.
3. [20937018] Apolipoprotein E: high-avidity binding to beta-amyloid and increased frequency of type 4 allele in late-onset 

TAS-B:

**Female carriers of the Apolipoprotein E4 (APOE4) allele have increased risk for Alzheimer's disease.** (claim 414, gold: [6309659])

1. [20937018] Apolipoprotein E: high-avidity binding to beta-amyloid and increased frequency of type 4 allele in late-onset 
2. [24530130] Genome-wide association study identifies variants at CLU and CR1 associated with Alzheimer's disease
3. [51386222] Effects of Age, Sex, and Ethnicity on the Association Between Apolipoprotein E Genotype and Alzheimer Disease:

BM25:

**FoxO3a activation in neuronal death is inhibited by reactive oxygen species (ROS).** (claim 430, gold: [28937856])

1. [36838958] Sestrin2 inhibits uncoupling protein 1 expression through suppressing reactive oxygen species.
2. [19922508] Monitoring starvation-induced reactive oxygen species formation.
3. [14092737] Alpha-Synuclein Induces Lysosomal Rupture and Cathepsin Dependent Reactive Oxygen Species Following Endocytosi

TAS-B:

**FoxO3a activation in neuronal death is inhibited by reactive oxygen species (ROS).** (claim 430, gold: [28937856])

1. [29429111] Transcriptional regulation of neuronal genes and its effect on neural functions: expression and function of fo
2. [19922508] Monitoring starvation-induced reactive oxygen species formation.
3. [4399311] A role for mitochondria in NLRP3 inflammasome activation

BM25:

**Immune responses in immune cells are geographically segregated.** (claim 559, gold: [3475317])

1. [25738896] Aire deficiency promotes TRP-1-specific immune rejection of melanoma.
2. [4928282] A Tunable Diffusion‐Consumption Mechanism of Cytokine Propagation Enables Plasticity in Cell‐to‐Cell Communica
3. [17997584] Integrin αvβ8-Mediated TGF-β Activation by Effector Regulatory T Cells Is Essential for Suppression of T-Cell-

TAS-B:

**Immune responses in immune cells are geographically segregated.** (claim 559, gold: [3475317])

1. [22852120] Type 2 cytokines: mechanisms and therapeutic strategies
2. [4380287] Response to self antigen imprints regulatory memory in tissues
3. [3672261] Natural variation in the parameters of innate immune cells is preferentially driven by genetic factors

## Claims with no evidence

BM25 ranks the abstract a no-evidence claim was written from (cited_doc_ids) first for 74 of 304 such claims. Retrieval found the right topic, but the annotators found no sentence in it that supports or refutes the claim. Three of them:

**90% of patients with melanoma and an objective response to PD-1 blockade will experience a progression in their melanoma.** (claim 24, cited (not evidence): [3471191])

1. [3471191] Association of Pembrolizumab With Tumor Response and Survival Among Patients With Advanced Melanoma. ✓
2. [4468861] Radiation and Dual Checkpoint Blockade Activates Non-Redundant Immune Mechanisms in Cancer
3. [1900152] Beyond melanoma: inhibiting the PD-1/PD-L1 pathway in solid tumors.

**A mutation in HNF4A leads to an increased risk of diabetes by the age of 14 years.** (claim 45, cited (not evidence): [56893404])

1. [56893404] Macrosomia and Hyperinsulinaemic Hypoglycaemia in Patients with Heterozygous Mutations in the HNF4A Gene ✓
2. [24704139] The Diabetes Prevention Program: baseline characteristics of the randomized cohort. The Diabetes Prevention Pr
3. [31889025] The progression from hypertension to congestive heart failure.

**Algerian physicians constitue the largest component of sub-Saharan Africa-trained physicians in the United States.** (claim 96, cited (not evidence): [14500725])

1. [14500725] Physician Emigration from Sub-Saharan Africa to the United States: Analysis of the 2011 AMA Physician Masterfi ✓
2. [3662510] The financial cost of doctors emigrating from sub-Saharan Africa: human capital analysis
3. [12009265] Vitamins E and C in the prevention of prostate and total cancer in men: the Physicians' Health Study II random
