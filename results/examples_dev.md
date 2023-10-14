# Example rankings (dev)

Top 3 titles per method, ✓ = annotated evidence.

## BM25 finds it, TAS-B doesn't (RR 1 vs < 0.1)

BM25:

**1,000 genomes project enables mapping of genetic sequence variation consisting of rare variants with larger penetrance effects than common variants.** (claim 3, gold: [14717500])

1. [14717500] Rare Variants Create Synthetic Genome-Wide Associations ✓
2. [4414547] Mosaic PPM1D mutations are associated with predisposition to breast and ovarian cancer
3. [3672261] Natural variation in the parameters of innate immune cells is preferentially driven by genetic factors

TAS-B:

**1,000 genomes project enables mapping of genetic sequence variation consisting of rare variants with larger penetrance effects than common variants.** (claim 3, gold: [14717500])

1. [2359152] Landscape of genetic lesions in 944 patients with myelodysplastic syndromes
2. [8712839] The transcriptional landscape of the mammalian genome.
3. [4457160] Whole genomes redefine the mutational landscape of pancreatic cancer

BM25:

**Activation of PPM1D suppresses p53 function.** (claim 70, gold: [4414547, 5956380])

1. [5956380] Exome sequencing identifies somatic gain-of-function PPM1D mutations in brainstem gliomas ✓
2. [4414547] Mosaic PPM1D mutations are associated with predisposition to breast and ovarian cancer ✓
3. [7465900] Acetylation of apurinic/apyrimidinic endonuclease-1 regulates Helicobacter pylori-mediated gastric epithelial 

TAS-B:

**Activation of PPM1D suppresses p53 function.** (claim 70, gold: [4414547, 5956380])

1. [11903247] Regulation of autophagy by cytoplasmic p53
2. [21557055] Transcriptional regulation by p53 through intrinsic DNA/chromatin binding and site-directed cofactor recruitme
3. [14460402] p63 Regulates adult neural precursor and newly born neuron survival to control hippocampal-dependent Behavior.

BM25:

**Recurrent mutations occur frequently within CTCF anchor sites adjacent to oncogenes.** (claim 1024, gold: [5373138])

1. [5373138] 3D Chromosome Regulatory Landscape of Human Pluripotent Cells. ✓
2. [24995939] Specific sites in the C terminus of CTCF interact with the SA2 subunit of the cohesin complex and are required
3. [8494570] Characterization of constitutive CTCF/cohesin loci: a possible role in establishing topological domains in mam

TAS-B:

**Recurrent mutations occur frequently within CTCF anchor sites adjacent to oncogenes.** (claim 1024, gold: [5373138])

1. [39462488] Replisome stalling and stabilization at CGG repeats, which are responsible for chromosomal fragility
2. [36082224] Expansion and deletion of CTG repeats from human disease genes are determined by the direction of replication 
3. [33387953] Mutations in G protein beta subunits promote transformation and kinase inhibitor resistance

## TAS-B finds it, BM25 doesn't (RR 1 vs < 0.1)

BM25:

**AMP-activated protein kinase (AMPK) activation increases inflammation-related fibrosis in the lungs.** (claim 54, gold: [49556906])

1. [3973445] Phosphorylation of Janus kinase 1 (JAK1) by AMP-activated protein kinase (AMPK) links energy sensing to anti-i
2. [32408470] Activation of AMPKα2 in adipocytes is essential for nicotine-induced insulin resistance in vivo
3. [9752604] Activated AMPK boosts the Nrf2/HO-1 signaling axis—A role for the unfolded protein response

TAS-B:

**AMP-activated protein kinase (AMPK) activation increases inflammation-related fibrosis in the lungs.** (claim 54, gold: [49556906])

1. [49556906] Metformin reverses established lung fibrosis in a bleomycin model ✓
2. [3973445] Phosphorylation of Janus kinase 1 (JAK1) by AMP-activated protein kinase (AMPK) links energy sensing to anti-i
3. [9752604] Activated AMPK boosts the Nrf2/HO-1 signaling axis—A role for the unfolded protein response

BM25:

**The genomic aberrations found in matasteses are very similar to those found in the primary tumor.** (claim 1221, gold: [19736671])

1. [21479575] High prevalence of evolutionarily conserved and species-specific genomic aberrations in mouse pluripotent stem
2. [1836154] Comprehensive genomic characterization defines human glioblastoma genes and core pathways
3. [2679511] The BLM helicase contributes to telomere maintenance through processing of late-replicating intermediate struc

TAS-B:

**The genomic aberrations found in matasteses are very similar to those found in the primary tumor.** (claim 1221, gold: [19736671])

1. [19736671] Evolution of metastasis revealed by mutational landscapes of chemically induced skin cancers ✓
2. [29190724] Gene methylation in gastric cancer.
3. [25504006] Molecular analysis of circulating tumour cells—biology and biomarkers

BM25:

**The myocardial lineage develops from cardiac progenitors of mesodermal origin.** (claim 1241, gold: [4427392])

1. [6148876] Islet1 derivatives in the heart are of both neural crest and second heart field origin.
2. [14296612] Dorsomorphin, a Selective Small Molecule Inhibitor of BMP Signaling, Promotes Cardiomyogenesis in Embryonic St
3. [32797183] Smooth muscle lineage diversity in the chick embryo. Two types of aortic smooth muscle cell differ in growth a

TAS-B:

**The myocardial lineage develops from cardiac progenitors of mesodermal origin.** (claim 1241, gold: [4427392])

1. [4427392] Human cardiovascular progenitor cells develop from a KDR+ embryonic-stem-cell-derived population ✓
2. [12411274] Skeletal Myogenic Progenitors Originating from Embryonic Dorsal Aorta Coexpress Endothelial and Myogenic Marke
3. [22973574] A lineage of myeloid cells independent of Myb and hematopoietic stem cells.

## Both miss (RR < 0.1 for every method)

BM25:

**Cellular aging closely links to an older appearance.** (claim 239, gold: [14079881])

1. [7042304] The threshold for polyglutamine-expansion protein aggregation and cellular toxicity is dynamic and influenced 
2. [615047] Fission yeast and other yeasts as emergent models to unravel cellular aging in eukaryotes.
3. [3952288] RANK signals from CD4+3− inducer cells regulate development of Aire-expressing epithelial cells in the thymic 

TAS-B:

**Cellular aging closely links to an older appearance.** (claim 239, gold: [14079881])

1. [3230557] The Hallmarks of Aging
2. [4326318] Rejuvenation of aged progenitor cells by exposure to a young systemic environment
3. [22264117] The Aging Epigenome.

BM25:

**FoxO3a activation in neuronal death is mediated by reactive oxygen species (ROS).** (claim 431, gold: [28937856])

1. [36838958] Sestrin2 inhibits uncoupling protein 1 expression through suppressing reactive oxygen species.
2. [19922508] Monitoring starvation-induced reactive oxygen species formation.
3. [14092737] Alpha-Synuclein Induces Lysosomal Rupture and Cathepsin Dependent Reactive Oxygen Species Following Endocytosi

TAS-B:

**FoxO3a activation in neuronal death is mediated by reactive oxygen species (ROS).** (claim 431, gold: [28937856])

1. [29429111] Transcriptional regulation of neuronal genes and its effect on neural functions: expression and function of fo
2. [19922508] Monitoring starvation-induced reactive oxygen species formation.
3. [4399311] A role for mitochondria in NLRP3 inflammasome activation

BM25:

**Suboptimal nutrition is not predictive of chronic disease** (claim 1110, gold: [13770184])

1. [756887] A comparison of cancer screening practices in cancer survivors and in the general population: the Korean natio
2. [22236223] Renal Disease and Pregnancy
3. [23983289] Accuracy of ICD-9-CM codes for identifying cardiovascular and stroke risk factors.

TAS-B:

**Suboptimal nutrition is not predictive of chronic disease** (claim 1110, gold: [13770184])

1. [27466734] Development and validation of QRISK3 risk prediction algorithms to estimate future risk of cardiovascular dise
2. [5106691] Adipocyte inflammation is essential for healthy adipose tissue expansion and remodeling.
3. [16252863] Preventing coronary heart disease: B vitamins and homocysteine.

## Claims with no evidence

BM25 ranks the abstract a no-evidence claim was written from (cited_doc_ids) first for 26 of 112 such claims. Retrieval found the right topic, but the annotators found no sentence in it that supports or refutes the claim. Three of them:

**Albendazole is used to treat lymphatic filariasis.** (claim 94, cited (not evidence): [1215116])

1. [1215116] “Rapid-Impact Interventions”: How a Policy of Integrated Control for Africa's Neglected Tropical Diseases Coul ✓
2. [17327939] Exploiting lymphatic transport and complement activation in nanoparticle vaccines
3. [13070316] Role of tumor associated macrophages in tumor angiogenesis and lymphangiogenesis

**Alizarin forms hydrogen bonds with residues involved in PGAM1 substrate binding.** (claim 99, cited (not evidence): [18810195])

1. [18810195] Tyr26 phosphorylation of PGAM1 provides a metabolic advantage to tumours by stabilizing the active conformatio ✓
2. [12225214] Ubiquitination on nonlysine residues by a viral E3 ubiquitin ligase.
3. [25942757] PSGL-1 function in immunity and steady state homeostasis.

**Cells lacking clpC have a defect in sporulation efficiency in Bacillus subtilis.** (claim 237, cited (not evidence): [4942718])

1. [4942718] High-Throughput Genetic Screens Identify a Large and Diverse Collection of New Sporulation Genes in Bacillus s ✓
2. [34386619] The first gene of the Bacillus subtilis clpC operon, ctsR, encodes a negative regulator of its own operon and 
3. [12881593] Fine-tuning in regulation of Clp protein content in Bacillus subtilis.
