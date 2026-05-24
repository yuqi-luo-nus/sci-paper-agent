# Reviewer Audit

- Paper type: narrative_review
- Workflow: narrative_review_workflow
- Study type: Narrative review
- Reporting guideline: Narrative review workflow
- Readiness: Level 4: near-submission narrative review after reference verification
- Score: 100/100

## Missing or Unverified Items
- 缺少已核验参考文献列表。
- Protocol detail missing: rabbit number.
- Protocol detail missing: rabbit strain.
- Protocol detail missing: randomization method.
- Protocol detail missing: anesthesia.
- Protocol detail missing: suture material.
- Protocol detail missing: loading speed.
- Protocol detail missing: microscope magnification.
- Protocol detail missing: statistical software.
- Protocol detail missing: statistical tests.

## Cleaner Actions
- Removed manuscript line containing banned phrase(s): verified literature

## Narrative Review Criteria
- Evaluate concept-centered synthesis rather than experimental Methods/Results completeness.
- Confirm the manuscript avoids original-article modules such as Animal Model, MRI Assessment, Biomechanical Testing, and Statistical Analysis.
- Check that figures support a continuous mechanism chain: tendon structure -> inflammation -> macrophage transition -> fibroblast interaction -> ECM remodeling -> biomaterial intervention -> translational strategy.
- Assess depth on temporal immunomodulation, M1-to-M2 transition, scaffold stiffness/topology, ECM remodeling, tenogenesis, controlled delivery, and clinical translation barriers.

## Literature review audit
- Reference validation and reference checking remain required.
- Broad claims should be supported by verified tendon biology, immunology, and biomaterials references.
- References require manual verification or PubMed integration.

## Reviewer-Facing Revision Priorities
- Strengthen cross-reference synthesis across mechanism sections rather than adding figure-by-figure summaries.
- Verify that Acta Biomaterialia-style biomaterials framing is maintained.
- Add or confirm a verified reference list before journal submission.

## Image Path Validation
- image detected: 5 markdown image tag(s)
- image mapped: Figure 1 -> figures/figure1.png
- image rendered: Figure 1 markdown tag retained
- image mapped: Figure 2 -> figures/figure2.png
- image rendered: Figure 2 markdown tag retained
- image mapped: Figure 3 -> figures/figure3.png
- image rendered: Figure 3 markdown tag retained
- image mapped: Figure 4 -> figures/figure4.png
- image rendered: Figure 4 markdown tag retained
- image mapped: Figure 5 -> figures/figure5.png
- image rendered: Figure 5 markdown tag retained

## Results uncertainty transferred from manuscript
- LLM provider: deepseek
- Execution mode: real_api
- Discussion guard: Removed unsupported mechanism involving `gene expression`.
- Citation grounding: No verified references were selected; citation grounding was skipped.

# Reference Validation Report

- Status: PASS
- Retrieved count: 424
- Accepted references: 12
- Rejected references: 96

## PubMed Query

((tendon[Title/Abstract]) AND (repair[Title/Abstract] OR healing[Title/Abstract]) AND (biomaterial[Title/Abstract] OR scaffold[Title/Abstract])) OR ((tendon[Title/Abstract]) AND (macrophage[Title/Abstract] OR immunomodulation[Title/Abstract]) AND (healing[Title/Abstract] OR regeneration[Title/Abstract])) OR ((tendon[Title/Abstract]) AND (scaffold[Title/Abstract]) AND (tenogenic[Title/Abstract] OR tenogenesis[Title/Abstract] OR collagen[Title/Abstract])) OR ((tendon[Title/Abstract]) AND ("growth factor"[Title/Abstract] OR PDGF[Title/Abstract] OR GDF-5[Title/Abstract]) AND repair[Title/Abstract]) OR ((tendon[Title/Abstract]) AND (nanoparticle[Title/Abstract] OR microparticle[Title/Abstract] OR delivery[Title/Abstract]) AND repair[Title/Abstract]) OR ((tendon[Title/Abstract]) AND ("mesenchymal stem cell"[Title/Abstract] OR tenocyte[Title/Abstract] OR fibroblast[Title/Abstract]) AND regeneration[Title/Abstract]) OR ((tendon[Title/Abstract]) AND ("extracellular matrix"[Title/Abstract] OR ECM[Title/Abstract]) AND scaffold[Title/Abstract]) OR ((tendon[Title/Abstract]) AND (inflammation[Title/Abstract]) AND (regeneration[Title/Abstract] OR healing[Title/Abstract])) OR ((tendon[Title/Abstract]) AND (mechanical[Title/Abstract] OR biomechanical[Title/Abstract]) AND scaffold[Title/Abstract]) OR ((tendon[Title/Abstract]) AND (biomaterial[Title/Abstract]) AND ("Acta biomaterialia"[Journal]))

## Accepted References
- PMID 26850145: Increasing the strength and bioactivity of collagen scaffolds using customizable arrays of 3D-printed polymer fibers
- PMID 34082095: Biomaterials strategies to balance inflammation and tenogenesis for tendon repair
- PMID 40529900: Regulating inflammation microenvironment and tenogenic differentiation as sequential therapy promotes tendon healing in diabetic rats
- PMID 39185339: Structure, ingredient, and function-based biomimetic scaffolds for accelerated healing of tendon-bone interface
- PMID 35647785: Mesenchymal Stem Cell Delivery via Topographically Tenoinductive Collagen Biotextile Enhances Regeneration of Segmental Tendon Defects
- PMID 41295058: Implications of Tissue Engineering for Tendon Repair and Regeneration
- PMID 40316256: Pathophysiology and healing of insertional Achilles tendinopathy: Current concepts
- PMID 36758166: Wnt3a-Modified Nanofiber Scaffolds Facilitate Tendon Healing by Driving Macrophage Polarization during Repair
- PMID 32796603: Biocompatibility of a Marine Collagen-Based Scaffold In Vitro and In Vivo
- PMID 40755897: Injectable composite microspheres/hydrogel membranes for Achilles tendon regeneration
- PMID 39938707: Improved tendon repair with optimized chemically modified mRNAs: Combined delivery of Pdgf-BB and IL-1Ra using injectable nanoparticles
- PMID 37004269: The potential mechanism of hypoxia-induced tenogenic differentiation of mesenchymal stem cell for tendon regeneration

## Rejected References and Reasons
- PMID 33540895: off-topic keyword: film, films (Silk Fibroin as a Functional Biomaterial for Tissue Engineering)
- PMID 39120049: off-topic keyword: extracellular vesicle (Circadian Rhythm-Regulated ADSC-Derived sEVs and a Triphasic Microneedle Delivery System to Enhance Tendon-to-Bone Healing)
- PMID 41370401: off-topic keyword: hedgehog (A bioinspired mineralized collagen scaffold promotes enthesis healing and activates Gli1 expression in preclinical models)
- PMID 40343165: off-topic keyword: exosome (CBD-conjugated BMP-inhibiting exosomes on collagen scaffold dual-target Achilles tendon repair: Synergistic regeneration and heterotopic ossification prevention)
- PMID 41859647: insufficient tendon biomaterial/immunomodulation relevance (Grafts in tendon repair)
- PMID 41410245: off-topic keyword: exosome (Exosome-Infused DTM-MPs Hydrogel Scaffold: A Smart Platform for Tendon Repair with Sustained Bioactivity and Anti-Inflammatory Benefits)
- PMID 37972886: off-topic keyword: exosome (Engineered exosomes: a promising strategy for tendon-bone healing)
- PMID 40091692: off-topic keyword: hormone, parathyroid (Biomimetic Microstructured Scaffold with Release of Re-Modified Teriparatide for Osteoporotic Tendon-to-Bone Regeneration via Balancing Bone Homeostasis)
- PMID 35694228: off-topic keyword: extracellular vesicle, fatty infiltration (Advances in Stem Cell Therapies for Rotator Cuff Injuries)
- PMID 40809349: off-topic keyword: exosome (SHED-derived exosome-mimetics promotes rotator cuff tendon-bone healing via macrophage immunomodulation through NF-κB suppression and autophagy activation)
- PMID 38459643: off-topic keyword: exosome (Healthy Tendon Stem Cell-Derived Exosomes Promote Tendon-To-Bone Healing of Aged Chronic Rotator Cuff Tears by Breaking the Positive-Feedback Cross-Talk between Senescent Tendon Stem Cells and Macrophages through the Modulation of Macrophage Polarization)
- PMID 34816470: off-topic keyword: film, films (Self-Healing Hydrogel Embodied with Macrophage-Regulation and Responsive-Gene-Silencing Properties for Synergistic Prevention of Peritendinous Adhesion)
- PMID 39906648: off-topic keyword: exosome (Restoring tendon microenvironment in tendinopathy: Macrophage modulation and tendon regeneration with injectable tendon hydrogel and tendon-derived stem cells exosomes)
- PMID 39558915: off-topic keyword: exosome (Dendritic Cell-Derived Exosomes Promote Tendon Healing and Regulate Macrophage Polarization in Preventing Tendinopathy)
- PMID 35841008: off-topic keyword: exosome (BMSC-derived exosomes promote tendon-bone healing after anterior cruciate ligament reconstruction by regulating M1/M2 macrophage polarization in rats)
- PMID 41226837: off-topic keyword: exosome, extracellular vesicle (Platelet-Rich Plasma (PRP): Molecular Mechanisms, Actions and Clinical Applications in Human Body)
- PMID 39040569: off-topic keyword: exosome (Exosomes derived from tendon stem/progenitor cells enhance tendon-bone interface healing after rotator cuff repair in a rat model)
- PMID 31809738: insufficient tendon biomaterial/immunomodulation relevance (Hic1 Defines Quiescent Mesenchymal Progenitor Subpopulations with Distinct Functions and Fates in Skeletal Muscle Regeneration)
- PMID 37936229: off-topic keyword: exosome, fatty infiltration (Polarized macrophages regulate fibro/adipogenic progenitor (FAP) adipogenesis through exosomes)
- PMID 39982019: off-topic keyword: fatty infiltration (Leptin Enhances M1 Macrophage Polarization and Impairs Tendon-Bone Healing in Rotator Cuff Repair: A Rat Model)
- PMID 29534011: insufficient tendon biomaterial/immunomodulation relevance (Immunology Guides Skeletal Muscle Regeneration)
- PMID 37204068: off-topic keyword: extracellular vesicle (NLRP3-Dependent Crosstalk between Pyroptotic Macrophage and Senescent Cell Orchestrates Trauma-Induced Heterotopic Ossification During Aberrant Wound Healing)
- PMID 39761039: off-topic keyword: exosome (Primary Human Macrophage and Tenocyte Tendon Healing Phenotypes Changed by Exosomes Per Cell Origin)
- PMID 38457502: off-topic keyword: silicate (Immunomodulatory multicellular scaffolds for tendon-to-bone regeneration)
- PMID 39326562: off-topic keyword: exosome (M2 Macrophage-Derived Exosomes Promote Tendon-to-Bone Healing by Alleviating Cellular Senescence in Aged Rats)
- PMID 41111094: off-topic keyword: extracellular vesicle (Pak4-mediated crosstalk between necroptotic macrophages and tendon stem/progenitor cells contributes to traumatic heterotopic ossification formation)
- PMID 42108374: off-topic keyword: extracellular vesicle (Priming of Mesenchymal Stem Cells for Tendon Regeneration: Mechanisms and Clinical Translation)
- PMID 37367263: off-topic keyword: exosome (Therapeutic Potential of Exosomes in Tendon and Tendon-Bone Healing: A Systematic Review of Preclinical Studies)
- PMID 36641814: off-topic keyword: extracellular vesicle (Bioactive glass-elicited stem cell-derived extracellular vesicles regulate M2 macrophage polarization and angiogenesis to improve tendon regeneration and functional recovery)
- PMID 36753437: insufficient tendon biomaterial/immunomodulation relevance (Collagen Nanoyarns: Hierarchical Three-Dimensional Biomaterial Constructs)
- PMID 38015033: insufficient tendon biomaterial/immunomodulation relevance (Regulation of Tendon Stem Cell Behavior by Designed Nanoporous Topography of Microfibers)
- PMID 30979136: insufficient tendon biomaterial/immunomodulation relevance (Application of Collagen Scaffold in Tissue Engineering: Recent Advances and New Perspectives)
- PMID 40896985: insufficient tendon biomaterial/immunomodulation relevance (Collagen scaffold anisotropy and static tension maintain human tendon cell phenotype in culture)
- PMID 38641016: off-topic keyword: fatty infiltration (Editorial Commentary: Collagen Bridging of Massive Rotator Cuff Tears Using Fascia Lata Autograft Could Provide a Lasting Solution)
- PMID 37457943: insufficient tendon biomaterial/immunomodulation relevance (Multimaterial and multiscale scaffold for engineering enthesis organ)
- PMID 25372082: insufficient tendon biomaterial/immunomodulation relevance (Protein-based materials in load-bearing tissue-engineering applications)
- PMID 38664570: insufficient tendon biomaterial/immunomodulation relevance (Characterization of TGFβ1-induced tendon-like structure in the scaffold-free three-dimensional tendon cell culture system)
- PMID 37021102: insufficient tendon biomaterial/immunomodulation relevance (Fabrication and compatibility evaluation of polycaprolactone/hydroxyapatite/collagen-based fiber scaffold for anterior cruciate ligament injury)
- PMID 35596907: insufficient tendon biomaterial/immunomodulation relevance (Assessing the biocompatibility of bovine tendon scaffold, a step forward in tendon tissue engineering)
- PMID 18295915: insufficient tendon biomaterial/immunomodulation relevance (Tendon tissue engineering using scaffold enhancing strategies)
- PMID 39479042: insufficient tendon biomaterial/immunomodulation relevance (Endoscopic Application of a Collagen Scaffold for Treatment of Achilles Tendinopathy)
- PMID 30520436: missing metadata: doi (Knitted silk mesh-like scaffold incorporated with sponge-like regenerated silk fibroin/collagen I and seeded with mesenchymal stem cells for repairing Achilles tendon in rabbits)
- PMID 36304447: off-topic keyword: hedgehog (Impact of the host response and osteoblast lineage cells on periodontal disease)
- PMID 38767289: off-topic keyword: chiral, silicate, film, films (Hierarchical Chiral Calcium Silicate Hydrate Films Promote Vascularization for Tendon-to-Bone Healing)
- PMID 34288082: missing metadata: authors (Retraction)
- PMID 29090349: off-topic keyword: hedgehog (Bone Disease in Axial Spondyloarthritis)
- PMID 34807418: off-topic keyword: hormone (Growth Factor Roles in Soft Tissue Physiology and Pathophysiology)
- PMID 35188803: off-topic keyword: hormone, parathyroid (Novel Growth Factor Combination for Improving Rotator Cuff Repair: A Rat In Vivo Study)
- PMID 38219093: off-topic keyword: fatty infiltration, hormone, parathyroid (Editorial Commentary: Biocomposite Implant Combined With Local Human Recombinant Parathyroid Hormone Enhances the Histological Quality and Biomechanical Strength of Rotator Cuff Repairs)
- PMID 36642728: off-topic keyword: exosome, extracellular vesicle (Therapeutic potential and mechanisms of mesenchymal stem cell-derived exosomes as bioactive materials in tendon-bone healing)
- PMID 36779444: off-topic keyword: exosome (Young Exosome Bio-Nanoparticles Restore Aging-Impaired Tendon Stem/Progenitor Cell Function and Reparative Capacity)
- PMID 39351162: off-topic keyword: exosome, extracellular vesicle (Exosome-loaded biomaterials for tendon/ligament repair)
- PMID 40741088: off-topic keyword: film, films (A Novel Bi-Directional and Bi-Temporal Delivery System for Enhancing Intrasynovial Tendon Repair)
- PMID 39720215: off-topic keyword: exosome (Adipose Mesenchymal Stem Cell-Derived Exosomes as Nanocarriers for Treating Musculoskeletal Disorders)
- PMID 38543220: off-topic keyword: extracellular vesicle (Research Progress of Extracellular Vesicles-Loaded Microneedle Technology)
- PMID 39800717: off-topic keyword: exosome (Regenerative properties of bone marrow mesenchymal stem cell derived exosomes in rotator cuff tears)
- PMID 39189009: off-topic keyword: exosome, fatty infiltration (Exosomes derived from bone marrow mesenchymal stem cell preconditioned by low-intensity pulsed ultrasound stimulation promote bone-tendon interface fibrocartilage regeneration and ameliorate rotator cuff fatty infiltration)
- PMID 42121916: off-topic keyword: extracellular vesicle (Mesenchymal Stem Cell Secretome in Tendon Regeneration: Therapeutic Potential, Mechanisms of Action, and Future Perspectives)
- PMID 39170747: off-topic keyword: extracellular vesicle (Mesenchymal stem cell-derived extracellular vesicles in joint diseases: Therapeutic effects and underlying mechanisms)
- PMID 34685532: off-topic keyword: extracellular vesicle (Mesenchymal Stem Cell-Derived Extracellular Vesicles in Tendon and Ligament Repair-A Systematic Review of In Vivo Studies)
- PMID 41484803: off-topic keyword: extracellular vesicle (Mesenchymal stem cell-derived extracellular vesicles in musculoskeletal regeneration: mechanisms, applications, and future prospects)
- PMID 37387410: off-topic keyword: exosome (Mesenchymal stem cells: An efficient cell therapy for tendon repair (Review))
- PMID 41025103: off-topic keyword: exosome (Bone marrow mesenchymal stem cell-derived exosomal lactate dehydrogenase A promotes tendon-bone healing via histone lactylation-mediated cartilage regeneration)
- PMID 41932412: off-topic keyword: exosome (Bone marrow mesenchymal stem cell-derived exosomes enhance tendon regeneration and promote TDSC migration and differentiation)
- PMID 23671814: missing metadata: doi (Mesenchymal stem cell and regenerative medicine: regeneration versus immunomodulatory challenges)
- PMID 12708651: missing metadata: doi (Mesenchymal stem cell therapy in joint disease)
- PMID 27612948: off-topic keyword: exosome, extracellular vesicle (Secreted trophic factors of mesenchymal stem cells support neurovascular and musculoskeletal therapies)
- PMID 32027991: off-topic keyword: exosome (Bone marrow mesenchymal stem cell-derived exosomes promote tendon regeneration by facilitating the proliferation and migration of endogenous tendon stem/progenitor cells)
- PMID 37967180: off-topic keyword: hedgehog (Single-cell analysis reveals distinct fibroblast plasticity during tenocyte regeneration in zebrafish)
- PMID 34074136: off-topic keyword: exosome, extracellular vesicle ("Smart Exosomes": A Smart Approach for Tendon Regeneration)
- PMID 35178155: off-topic keyword: extracellular vesicle (Eugenol-Preconditioned Mesenchymal Stem Cell-Derived Extracellular Vesicles Promote Antioxidant Capacity of Tendon Stem Cells In Vitro and In Vivo)
- PMID 40722604: off-topic keyword: extracellular vesicle (Plantar Fasciitis Pathophysiology and the Potential Role of Mesenchymal Stem Cell-Derived Extracellular Vesicles as Therapy)
- PMID 40412508: off-topic keyword: film, films (Exoskeletal cuticle proteins enable Drosophila locomotion)
- PMID 38537375: insufficient tendon biomaterial/immunomodulation relevance (Magnetic biocomposite scaffold based on decellularized tendon ECM and MNP-deposited halloysite nanotubes: physicochemical, thermal, rheological, mechanical andin vitrobiological evaluations)
- PMID 40837830: off-topic keyword: silicate (In-vitro evaluation of multicomponent scaffold with kappa carrageenan, tendon extracellular matrix and calcium-magnesium silicate for periodontal bone regeneration)
- PMID 39451395: off-topic keyword: extracellular vesicle (Diseased Tendon Models Demonstrate Influence of Extracellular Matrix Alterations on Extracellular Vesicle Profile)
- PMID 37406920: insufficient tendon biomaterial/immunomodulation relevance (Evolution of biomimetic ECM scaffolds from decellularized tissue matrix for tissue engineering: A comprehensive review)
- PMID 24417915: insufficient tendon biomaterial/immunomodulation relevance (Decellularized tissue and cell-derived extracellular matrices as scaffolds for orthopaedic tissue engineering)
- PMID 38260745: insufficient tendon biomaterial/immunomodulation relevance (Biocompatibility of hydrogel derived from equine tendon extracellular matrix in horses subcutaneous tissue)
- PMID 35386329: off-topic keyword: fatty infiltration (Crimped nanofiber scaffold mimicking tendon-to-bone interface for fatty-infiltrated massive rotator cuff repair)
- PMID 23184771: off-topic keyword: film, films (Silk fibroin in tissue engineering)
- PMID 28380688: insufficient tendon biomaterial/immunomodulation relevance (Fabrication and characterization of a decellularized bovine tendon sheet for tendon reconstruction)
- PMID 16849830: missing metadata: doi (Biology of tendon injury: healing, modeling and remodeling)
- PMID 33239091: off-topic keyword: exosome (Bone marrow mesenchymal stem cell-derived exosomes promote rotator cuff tendon-bone healing by promoting angiogenesis and regulating M1 macrophages in rats)
- PMID 26958533: insufficient tendon biomaterial/immunomodulation relevance (Hyaluronic acid and tendon lesions)
- PMID 37671630: insufficient tendon biomaterial/immunomodulation relevance (From fetal tendon regeneration to adult therapeutic modalities: TGF-β3 in scarless healing)
- PMID 32943109: off-topic keyword: exosome (Tendon stem cell-derived exosomes regulate inflammation and promote the high-quality healing of injured tendon)
- PMID 31361101: missing metadata: doi (Management of Chronic Tendon Injuries)
- PMID 26445979: off-topic keyword: film, films (Silk scaffolds for musculoskeletal tissue engineering)
- PMID 33537704: insufficient tendon biomaterial/immunomodulation relevance (Mechanobiology in Tendon, Ligament, and Skeletal Muscle Tissue Engineering)
- PMID 27109607: insufficient tendon biomaterial/immunomodulation relevance (Novel fiber-based pure chitosan scaffold for tendon augmentation: biomechanical and cell biological evaluation)
- PMID 26661573: insufficient tendon biomaterial/immunomodulation relevance (Mechanical Actuation Systems for the Phenotype Commitment of Stem Cell-Based Tendon and Ligament Tissue Substitutes)
- PMID 36669548: insufficient tendon biomaterial/immunomodulation relevance (Mechanochemistry of collagen)
- PMID 41101613: insufficient tendon biomaterial/immunomodulation relevance (Designing biomaterials with oriented organic nanocrystals for tissue engineering applications)
- PMID 28132919: off-topic keyword: film, films (TGF-β1 activation in human hamstring cells through growth factor binding peptides on polycaprolactone surfaces)
- PMID 28159718: insufficient tendon biomaterial/immunomodulation relevance (Mechanical function near defects in an aligned nanofiber composite is preserved by inclusion of disorganized layers: Insight into meniscus structure and function)

## Figure Module Audit

- Extracted figures: 4
- Results-ready quantitative figure sentences: 4
- Missing scale bars: None detected
- Missing legends: None detected
- Missing figure files: None detected
- Inconsistent P value style: None detected
- Unresolved abbreviations: None detected
- Quantitative claims not written into manuscript:
  - Figure 5: descriptive figure; no quantitative Results sentence generated.
