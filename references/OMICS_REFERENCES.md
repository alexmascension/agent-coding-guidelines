# Omics guidelines: references

> Companion to the omics guidelines (`RNASEQ_BULK_GUIDELINES.md`, `SCRNASEQ_GUIDELINES.md`, `SPATIAL_GUIDELINES.md`,
> `META_ANALYSIS_GUIDELINES.md`, `SEX_INFERENCE_GUIDELINES.md`, `SAMPLE_IDENTITY_GUIDELINES.md`,
> `DECONVOLUTION_GUIDELINES.md`, `HPC_GUIDELINES.md`,
> `MICROBIAL_PROFILING_GUIDELINES.md`, `RNASEQ_LONGREAD_GUIDELINES.md`) in <https://github.com/alexmascension/agent-coding-guidelines>.
> Compiled 2026-10-14. DOIs and bibliographic data verified against Crossref; notes derived from the abstracts
> (Europe PMC) or, where no abstract was available, from the article. BibTeX in `OMICS_REFERENCES.bib`. Software DOIs
> (Zenodo) are checked against DataCite. Years are those of first publication, online or in print (Crossref's
> *issued* date), and can precede the year of the printed issue.
> Statistical references (pseudoreplication, batch, FDR, enrichment) are in `STATISTICS_REFERENCES.md`.

Bracketed keys in the guides, e.g. `[Heumos 2023]`, refer to the bold key at the start of each entry.

## Shared across guides

### Pipelines and QC aggregation

- **[Ewels 2016]** Ewels et al. (2016). MultiQC: summarize analysis results for multiple tools and samples in a single report. *Bioinformatics*. [doi:10.1093/bioinformatics/btw354](https://doi.org/10.1093/bioinformatics/btw354)  
  MultiQC aggregates quality-control metrics from multiple bioinformatics tools across many samples into a single report, enabling rapid detection of batch effects and outlier samples.
- **[Ewels 2020]** Ewels et al. (2020). The nf-core framework for community-curated bioinformatics pipelines. *Nature Biotechnology*. [doi:10.1038/s41587-020-0439-x](https://doi.org/10.1038/s41587-020-0439-x)  
  nf-core: community-curated Nextflow pipelines with shared standards, continuous testing and versioned releases; run a pinned release, not the development branch.

### File formats

- **[Bonfield 2022]** Bonfield (2022). CRAM 3.1: advances in the CRAM file format. *Bioinformatics*. [doi:10.1093/bioinformatics/btac010](https://doi.org/10.1093/bioinformatics/btac010)  
  CRAM 3.1 adds codecs (rANS Nx16, adaptive arithmetic coder, fqzcomp quality model, name tokeniser) to CRAM 3.0 and is 7–16 % smaller at an equivalent profile, with similar speed except decoding of the `small` and `archive` profiles; the `archive` profile trades CPU and memory for size.

## Bulk RNA-seq (`RNASEQ_BULK_GUIDELINES.md`)

### Reviews, workflows and ecosystems

- **[Chen 2016]** Chen et al. (2016). From reads to genes to pathways: differential expression analysis of RNA-Seq experiments using Rsubread and the edgeR quasi-likelihood pipeline. *F1000Research*. [doi:10.12688/f1000research.8987.2](https://doi.org/10.12688/f1000research.8987.2)  
  This workflow combines the Rsubread aligner/quantifier with edgeR's quasi-likelihood pipeline to guide RNA-seq analysis from raw reads through differential expression to pathway analysis.
- **[Conesa 2016]** Conesa et al. (2016). A survey of best practices for RNA-seq data analysis. *Genome Biology*. [doi:10.1186/s13059-016-0881-8](https://doi.org/10.1186/s13059-016-0881-8)  
  No single RNA-seq pipeline fits all applications; researchers should select and combine methods for alignment, quantification, differential expression, splicing, fusion detection, and eQTL mapping based on specific experimental goals and challenges.
- **[Love 2016a]** Love et al. (2016). RNA-Seq workflow: gene-level exploratory analysis and differential expression. *F1000Research*. [doi:10.12688/f1000research.7035.2](https://doi.org/10.12688/f1000research.7035.2)  
  This workflow demonstrates an end-to-end Bioconductor pipeline—from FASTQ alignment through count matrices—for gene-level RNA-Seq exploratory analysis, quality assessment, and differential expression visualization.
- **[Love 2018]** Love et al. (2018). Swimming downstream: statistical analysis of differential transcript usage following Salmon quantification. *F1000Research*. [doi:10.12688/f1000research.15398.2](https://doi.org/10.12688/f1000research.15398.2)  
  Workflow for differential transcript usage after Salmon quantification (tximport, DRIMSeq/DEXSeq, stage-wise testing with stageR).

### Alignment and quantification

- **[Dobin 2012]** Dobin et al. (2012). STAR: ultrafast universal RNA-seq aligner. *Bioinformatics*. [doi:10.1093/bioinformatics/bts635](https://doi.org/10.1093/bioinformatics/bts635)  
  STAR aligns RNA-seq reads using sequential maximum mappable seed search in suffix arrays, achieving >50-fold faster mapping speed than other aligners while improving splice-junction detection sensitivity and precision.
- **[Zhao 2015]** Zhao & Zhang (2015). A comprehensive evaluation of ensembl, RefSeq, and UCSC annotations in the context of RNA-seq read mapping and gene quantification. *BMC Genomics*. [doi:10.1186/s12864-015-1308-8](https://doi.org/10.1186/s12864-015-1308-8)  
  Gene model choice strongly affects RNA-seq quantification: comparing RefGene and Ensembl, only 16.3% of genes had identical counts, 28.1% differed by ≥5%, and 9.3% (~2038 genes) differed by ≥50%. Junction reads are most sensitive—only 53% map identically across annotations, versus 95% for non-junction reads, with 30% unalignable without gene-model guidance.
- **[Bray 2016]** Bray et al. (2016). Near-optimal probabilistic RNA-seq quantification. *Nature Biotechnology*. [doi:10.1038/nbt.3519](https://doi.org/10.1038/nbt.3519)  
  Kallisto pseudoaligns RNA-seq reads to a reference transcriptome for quantification, achieving accuracy similar to standard methods while running two orders of magnitude faster.
- **[Love 2016b]** Love et al. (2016). Modeling of RNA-seq fragment sequence bias reduces systematic errors in transcript abundance estimation. *Nature Biotechnology*. [doi:10.1038/nbt.3682](https://doi.org/10.1038/nbt.3682)  
  Alpine, which models fragment GC-content and sequence bias, reduces false-positive transcript-abundance calls fourfold compared with Cufflinks while maintaining true-positive detection, showing that unmodeled fragment sequence bias is a major source of systematic errors and isoform misidentification in RNA-seq quantification.
- **[Soneson 2016a]** Soneson et al. (2016). Differential analyses for RNA-seq: transcript-level estimates improve gene-level inferences. *F1000Research*. [doi:10.12688/f1000research.7563.2](https://doi.org/10.12688/f1000research.7563.2)  
  Using transcript-level abundance estimates with offsets (via the tximport R package) to generate gene-level counts improves differential gene expression inference and prevents inflated false discovery rates from isoform usage changes.
- **[Teng 2016]** Teng et al. (2016). A benchmark for RNA-seq quantification pipelines. *Genome Biology*. [doi:10.1186/s13059-016-0940-1](https://doi.org/10.1186/s13059-016-0940-1)  
  Using the rnaseqcomp R/Bioconductor package, seven RNA-seq quantification pipelines were benchmarked on two independent datasets; overall performance was generally poor, two methods clearly underperformed, and RSEM slightly outperformed the others.
- **[Patro 2017]** Patro et al. (2017). Salmon provides fast and bias-aware quantification of transcript expression. *Nature Methods*. [doi:10.1038/nmeth.4197](https://doi.org/10.1038/nmeth.4197)  
  Salmon is a lightweight RNA-seq transcript quantification tool that uniquely corrects for fragment GC-content bias, improving abundance estimate accuracy and differential expression sensitivity.
- **[Zhang 2017]** Zhang et al. (2017). Evaluation and comparison of computational tools for RNA-seq isoform quantification. *BMC Genomics*. [doi:10.1186/s12864-017-4002-1](https://doi.org/10.1186/s12864-017-4002-1)  
  Recently developed alignment-free tools (e.g., kallisto/Salmon-type methods) were both fast and accurate for transcript-level quantification; accuracy declined with complex gene structures and short transcripts, and TP53 simulations showed sequencing depth and relative isoform abundance jointly affect quantification accuracy.
- **[Zhu 2019]** Zhu et al. (2019). Nonparametric expression analysis using inferential replicate counts. *Nucleic Acids Research*. [doi:10.1093/nar/gkz622](https://doi.org/10.1093/nar/gkz622)  
  Swish, a nonparametric extension of SAMseq incorporating inferential replicate counts, controls false discovery rate better than existing methods, especially for transcripts with high inferential uncertainty, where methods ignoring such uncertainty show inflated FDR; Swish also outperformed the Wilcoxon test in single-cell differential expression comparisons.
- **[Srivastava 2020]** Srivastava et al. (2020). Alignment and mapping methodology influence transcript abundance estimation. *Genome Biology*. [doi:10.1186/s13059-020-02151-8](https://doi.org/10.1186/s13059-020-02151-8)  
  Selective alignment improves transcript quantification and downstream differential expression accuracy over lightweight mapping methods, without traditional alignment's computational cost, by better addressing spurious mapping artifacts.
- **[Baldoni 2023]** Baldoni et al. (2023). Dividing out quantification uncertainty allows efficient assessment of differential transcript expression with edgeR. *Nucleic Acids Research*. [doi:10.1093/nar/gkad1167](https://doi.org/10.1093/nar/gkad1167)  
  Fitting a quasi-Poisson model to kallisto/Salmon bootstrap counts estimates read-to-transcript ambiguity overdispersion per transcript, which can be divided out to produce scaled counts; edgeR analysis of these scaled counts outperforms existing differential transcript expression pipelines in power and efficiency while correctly controlling false discovery rate.
- **[Baldoni 2025]** Baldoni et al. (2025). Dividing out quantification uncertainty enables assessment of differential transcript usage with limma and edgeR. *Nucleic Acids Research*. [doi:10.1093/nar/gkaf1305](https://doi.org/10.1093/nar/gkaf1305)  
  Dividing isoform counts by estimated quantification uncertainty (RTA overdispersion) before applying limma or edgeR's diffSplice improves DTU detection: this approach yields greater statistical power, better computational efficiency, and improved false discovery rate control than existing specialized DTU methods, especially in small-sample-size studies.

### Normalization, features and visualization

- **[Anders 2010]** Anders & Huber (2010). Differential expression analysis for sequence count data. *Genome Biology*. [doi:10.1186/gb-2010-11-10-r106](https://doi.org/10.1186/gb-2010-11-10-r106)  
  DESeq models RNA-Seq (or similar count) data using a negative binomial distribution with variance and mean linked via local regression, enabling robust differential expression testing across the dynamic range.
- **[Robinson 2010]** Robinson & Oshlack (2010). A scaling normalization method for differential expression analysis of RNA-seq data. *Genome Biology*. [doi:10.1186/gb-2010-11-3-r25](https://doi.org/10.1186/gb-2010-11-3-r25)  
  This paper introduces the TMM (trimmed mean of M-values) scaling normalization method for RNA-seq data, which markedly improves differential expression inference accuracy compared to unnormalized analyses.
- **[Evans 2017]** Evans et al. (2017). Selecting between-sample RNA-Seq normalization methods from the perspective of their assumptions. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbx008](https://doi.org/10.1093/bib/bbx008)  
  Researchers should select RNA-Seq normalization methods based on whether their underlying assumptions hold for the given dataset, since violated assumptions degrade performance and bias downstream differential expression results.
- **[Zhao 2020]** Zhao et al. (2020). Misuse of RPKM or TPM normalization when comparing across samples and sequencing protocols. *RNA*. [doi:10.1261/rna.074922.120](https://doi.org/10.1261/rna.074922.120)  
  RPKM and TPM values reflect within-sample relative abundance and are not directly comparable across samples or sequencing protocols when RNA composition differs, so such comparisons should be avoided.

### Design, hidden factors and differential expression

- **[Leek 2007]** Leek & Storey (2007). Capturing Heterogeneity in Gene Expression Studies by Surrogate Variable Analysis. *PLoS Genetics*. [doi:10.1371/journal.pgen.0030161](https://doi.org/10.1371/journal.pgen.0030161)  
  Surrogate variable analysis (SVA) identifies and adjusts for unmeasured heterogeneity in gene expression data, improving power, reducing spurious signal, and increasing biological accuracy and reproducibility of analyses.
- **[Anders 2012]** Anders et al. (2012). Detecting differential usage of exons from RNA-seq data. *Genome Research*. [doi:10.1101/gr.133744.111](https://doi.org/10.1101/gr.133744.111)  
  DEXSeq is an R/Bioconductor package that tests for differential exon usage in RNA-seq data using generalized linear models, controlling false discoveries by accounting for biological variation.
- **[Ching 2014]** Ching et al. (2014). Power analysis and sample size estimation for RNA-Seq differential expression. *RNA*. [doi:10.1261/rna.046011.114](https://doi.org/10.1261/rna.046011.114)  
  When designing RNA-Seq experiments, prioritize increasing biological sample size over sequencing depth to maximize statistical power for differential expression detection, especially beyond 20 million reads per sample.
- **[Risso 2014]** Risso et al. (2014). Normalization of RNA-seq data using factor analysis of control genes or samples. *Nature Biotechnology*. [doi:10.1038/nbt.2931](https://doi.org/10.1038/nbt.2931)  
  RUV normalizes RNA-seq data by performing factor analysis on control genes (e.g., ERCC spike-ins) or control samples, improving fold-change estimation and differential expression testing over standard methods.
- **[Soneson 2016b]** Soneson et al. (2016). Isoform prefiltering improves performance of count-based methods for analysis of differential transcript usage. *Genome Biology*. [doi:10.1186/s13059-015-0862-3](https://doi.org/10.1186/s13059-015-0862-3)  
  Prefiltering the isoform annotation catalog before count-based differential transcript usage analysis (e.g., with DEXSeq) improves false discovery rate control, especially for genes with few isoforms.
- **[Muzellec 2023]** Muzellec et al. (2023). PyDESeq2: a python package for bulk RNA-seq differential expression analysis. *Bioinformatics*. [doi:10.1093/bioinformatics/btad547](https://doi.org/10.1093/bioinformatics/btad547)  
  PyDESeq2 is an open-source Python re-implementation of the DESeq2 workflow for bulk RNA-seq differential expression analysis, achieving higher model likelihood and faster performance on large datasets like TCGA.

### Known and hidden factors

- **[Gagnon-Bartsch 2011]** Gagnon-Bartsch & Speed (2011). Using control genes to correct for unwanted variation in microarray data. *Biostatistics*. [doi:10.1093/biostatistics/kxr034](https://doi.org/10.1093/biostatistics/kxr034)  
  RUV-2, which restricts factor analysis to negative control genes to estimate unwanted variation, performs as well as or better than ComBat and SVA in gender-based differential expression studies of brain tissue, though extending it beyond differential expression analysis faces substantial unresolved challenges.
- **[Stegle 2012]** Stegle et al. (2012). Using probabilistic estimation of expression residuals (PEER) to obtain increased power and interpretability of gene expression analyses. *Nature Protocols*. [doi:10.1038/nprot.2011.457](https://doi.org/10.1038/nprot.2011.457)  
  PEER recommends inferring hidden factors from expression data (via factor analysis extending surrogate variable models) to use as additional covariates in eQTL mapping, increasing detection power, and separately analyzing these factors as phenotypes to interpret global expression variability causes; implementable within hours on a desktop computer.
- **[Gallego Romero 2014]** Gallego Romero et al. (2014). RNA-seq: impact of RNA degradation on transcript quantification. *BMC Biology*. [doi:10.1186/1741-7007-12-42](https://doi.org/10.1186/1741-7007-12-42)  
  RNA degradation affects transcript quantification non-uniformly across genes, so standard normalization alone fails to correct it; instead, including RNA Integrity Number (RIN) as a covariate in a linear model framework corrects most degradation-driven bias, recovering meaningful signal—provided RIN is not confounded with the biological effect of interest.
- **[Leek 2014]** Leek (2014). svaseq: removing batch effects and other unwanted noise from sequencing data. *Nucleic Acids Research*. [doi:10.1093/nar/gku864](https://doi.org/10.1093/nar/gku864)  
  The abstract contains no specific thresholds or numeric performance metrics; it only reports that svaseq (count/FPKM-adapted sva) and supervised ssva (using control probes) were compared against other batch-effect methods on simulated, count-based, and FPKM-based data, with implementation available in the sva Bioconductor package.
- **[Jaffe 2015]** Jaffe et al. (2015). Practical impacts of genomic data “cleaning” on biological discovery using surrogate variable analysis. *BMC Bioinformatics*. [doi:10.1186/s12859-015-0808-5](https://doi.org/10.1186/s12859-015-0808-5)  
  SVA-based batch correction sharpens treatment-related differential expression (e.g., in stem cell differentiation) and preserves non-linear age effects in brain tissue, but can simultaneously erase biologically meaningful signal—sex, copy-number variation, and cell line/sample-specific effects—so guidelines should mandate careful a priori specification of biological variables of interest before applying SVA.
- **[Jaffe 2017]** Jaffe et al. (2017). qSVA framework for RNA quality correction in differential expression analysis. *Proceedings of the National Academy of Sciences*. [doi:10.1073/pnas.1617384114](https://doi.org/10.1073/pnas.1617384114)  
  Existing RNA quality metrics fail to remove degradation-driven confounding when quality correlates with the outcome; qSVA—using degradation-associated expression regions as surrogate variables—should instead be applied, improving replication rates by more than 3× across independent postmortem brain RNA-seq studies of schizophrenia.
- **[Molania 2022]** Molania et al. (2022). Removing unwanted variation from large-scale RNA sequencing data with PRPS. *Nature Biotechnology*. [doi:10.1038/s41587-022-01440-w](https://doi.org/10.1038/s41587-022-01440-w)  
  RUV-III with PRPS outperforms standard TCGA normalization for removing library size, tumor purity, and batch effects from RNA-seq data, improving cancer subtype identification, gene-survival association, and co-expression analyses; the method is also recommended for integrating/normalizing multi-lab or multi-platform transcriptomic datasets.
- **[Zhou 2022]** Zhou et al. (2022). PCA outperforms popular hidden variable inference methods for molecular QTL mapping. *Genome Biology*. [doi:10.1186/s13059-022-02761-4](https://doi.org/10.1186/s13059-022-02761-4)  
  PCA matched or outperformed SVA, PEER, and HCP for hidden-variable inference in molecular QTL mapping across 362 synthetic and 110 real datasets, while running orders of magnitude faster and being easier to interpret; guidelines should recommend PCA-based covariate adjustment (via the PCAForQTL package) over SVA/PEER/HCP for QTL analysis.

### Enrichment and activity inference

- **[Subramanian 2005]** Subramanian et al. (2005). Gene set enrichment analysis: A knowledge-based approach for interpreting genome-wide expression profiles. *Proceedings of the National Academy of Sciences*. [doi:10.1073/pnas.0506580102](https://doi.org/10.1073/pnas.0506580102)  
  Gene Set Enrichment Analysis (GSEA) identifies enriched biological pathways from genome-wide expression data by analyzing predefined gene sets rather than individual genes, revealing shared pathways missed by single-gene analysis across independent studies.
- **[Young 2010]** Young et al. (2010). Gene ontology analysis for RNA-seq: accounting for selection bias. *Genome Biology*. [doi:10.1186/gb-2010-11-2-r14](https://doi.org/10.1186/gb-2010-11-2-r14)  
  GOseq performs Gene Ontology analysis on RNA-seq data while correcting for length/expression-based selection bias in differential expression detection, yielding results more consistent with known biology than standard GO methods.
- **[Wu 2012]** Wu & Smyth (2012). Camera: a competitive gene set test accounting for inter-gene correlation. *Nucleic Acids Research*. [doi:10.1093/nar/gks461](https://doi.org/10.1093/nar/gks461)  
  CAMERA tests gene set enrichment while estimating and adjusting for inter-gene correlation, correctly controlling type I error where permutation-based competitive tests become severely inflated by such correlation.
- **[Tarca 2013]** Tarca et al. (2013). A Comparison of Gene Set Analysis Methods in Terms of Sensitivity, Prioritization and Specificity. *PLoS ONE*. [doi:10.1371/journal.pone.0079217](https://doi.org/10.1371/journal.pone.0079217)  
  Across 42 real datasets and 16 gene set analysis methods, PLAGE, GLOBALTEST, and PADOG performed best overall with acceptably low false positive rates under phenotype permutation; MRGSE performed best among methods with higher-than-expected false positives; four methods showed large false positive rates, and prioritization performance diverged from sensitivity performance.
- **[Korotkevich 2016]** Korotkevich et al. (2016). Fast gene set enrichment analysis. *(preprint)* [doi:10.1101/060012](https://doi.org/10.1101/060012)  
  FGSEA rapidly and accurately estimates arbitrarily small GSEA P-values (down to 10⁻¹⁰⁰), enabling more sensitive pathway enrichment detection after multiple-hypothesis correction than standard implementations.
- **[Schubert 2018]** Schubert et al. (2018). Perturbation-response genes reveal signaling footprints in cancer gene expression. *Nature Communications*. [doi:10.1038/s41467-017-02391-6](https://doi.org/10.1038/s41467-017-02391-6)  
  PROGENy, built from a compendium of perturbation experiments, outperforms standard pathway-mapping approaches by recovering known driver mutation effects, providing stronger drug-indication markers, and correctly distinguishing oncogenic from tumor-suppressor pathways for patient survival—limitations gene-expression-to-pathway mapping fails to address due to ignored post-translational modifications.
- **[Garcia-Alonso 2019]** Garcia-Alonso et al. (2019). Benchmark and integration of resources for the estimation of human transcription factor activities. *Genome Research*. [doi:10.1101/gr.240663.118](https://doi.org/10.1101/gr.240663.118)  
  Literature-curated TF–target interactions performed best for predicting TF activity, followed by ChIP-seq-derived regulons, while overlap between regulon strategies (manually curated, ChIP-seq, motif-based, and co-expression-derived) was low across 1541 human TFs—supporting use of the integrated, confidence-scored resource over any single source.
- **[Mandelboum 2019]** Mandelboum et al. (2019). Recurrent functional misinterpretation of RNA-seq data caused by sample-specific gene length bias. *PLOS Biology*. [doi:10.1371/journal.pbio.3000481](https://doi.org/10.1371/journal.pbio.3000481)  
  Sample-specific gene length bias inflates GSEA false positives for short-gene (e.g., ribosomal protein) and long-gene (e.g., extracellular matrix) sets; RPKM, TMM, RLE, and quantile/upper-quartile normalization fail to correct it, whereas cqn and EDASeq (using gene length as a sample-specific covariate) effectively remove it, and correlation-aware gene-set tests reduce false positives at some cost to power.
- **[Reimand 2019]** Reimand et al. (2019). Pathway enrichment analysis and visualization of omics data using g:Profiler, GSEA, Cytoscape and EnrichmentMap. *Nature Protocols*. [doi:10.1038/s41596-018-0103-9](https://doi.org/10.1038/s41596-018-0103-9)  
  This protocol combines g:Profiler, GSEA, Cytoscape and EnrichmentMap into a step-by-step, ~4.5-hour workflow for deriving, statistically testing, and visualizing enriched pathways from omics-derived gene lists without prior bioinformatics training.
- **[Geistlinger 2020]** Geistlinger et al. (2020). Toward a gold standard for benchmarking gene set enrichment analysis. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbz158](https://doi.org/10.1093/bib/bbz158)  
  Benchmarking of 10 enrichment methods across 75 datasets (42 diseases) revealed significant differences in runtime, RNA-seq applicability, and recovery of relevance-ranked GO/KEGG terms; guidelines should cite practical recommendations for adapting microarray-designed methods to RNA-seq and selecting methods by gene-set-test type for optimal phenotype-relevant prioritization.
- **[Holland 2020]** Holland et al. (2020). Robustness and applicability of transcription factor and pathway analysis tools on single-cell RNA-seq data. *Genome Biology*. [doi:10.1186/s13059-020-1949-z](https://doi.org/10.1186/s13059-020-1949-z)  
  Bulk-based footprint tools (PROGENy, DoRothEA, GO enrichment) applied to scRNA-seq perform comparably to bulk data and partially outperform dedicated single-cell methods (SCENIC/AUCell, metaVIPER); tool performance depends more on the curated gene sets used than on the statistical method, and cell-type-specific variability is preserved across protocols.
- **[Badia-i-Mompel 2022]** Badia-i-Mompel et al. (2022). decoupleR: ensemble of computational methods to infer biological activities from omics data. *Bioinformatics Advances*. [doi:10.1093/bioadv/vbac016](https://doi.org/10.1093/bioadv/vbac016)  
  decoupleR integrates multiple methods and OmniPath prior knowledge to infer biological activities from omics data, finding that simple linear models and a consensus score across top methods best predict perturbed regulators.
- **[Fang 2022]** Fang et al. (2022). GSEApy: a comprehensive package for performing gene set enrichment analysis in Python. *Bioinformatics*. [doi:10.1093/bioinformatics/btac757](https://doi.org/10.1093/bioinformatics/btac757)  
  GSEApy is a Python package that performs gene set enrichment analysis using a Rust-accelerated implementation, offering 3-fold faster speed and over 4-fold lower memory than its NumPy predecessor for large datasets.
- **[Müller-Dott 2023]** Müller-Dott et al. (2023). Expanding the coverage of regulons from high-confidence prior knowledge for accurate estimation of transcription factor activities. *Nucleic Acids Research*. [doi:10.1093/nar/gkad841](https://doi.org/10.1093/nar/gkad841)  
  CollecTRI-derived signed regulons covering 1,186 TFs outperform other public TF-target resource collections (e.g., DoRothEA, TRRUST) for inferring TF activity changes from perturbation transcriptomics data, recommending CollecTRI as the preferred prior-knowledge resource for regulon-based TF activity estimation, including single-cell applications.

## Single-cell and single-nucleus RNA-seq (`SCRNASEQ_GUIDELINES.md`)

### Reviews, workflows and ecosystems

- **[Curion 2024a]** Curion et al. (2024). Panpipes: a pipeline for multiomic single-cell and spatial transcriptomic data analysis. *Genome Biology*. [doi:10.1186/s13059-024-03322-7](https://doi.org/10.1186/s13059-024-03322-7)  
  Panpipes: cgat-core workflows for QC, preprocessing, integration, clustering, reference mapping and spatial deconvolution of multimodal single-cell and spatial data, built on scverse tools.
- **[Wolf 2018]** Wolf et al. (2018). SCANPY: large-scale single-cell gene expression data analysis. *Genome Biology*. [doi:10.1186/s13059-017-1382-0](https://doi.org/10.1186/s13059-017-1382-0)  
  SCANPY is a scalable Python toolkit—supporting preprocessing, visualization, clustering, pseudotime/trajectory inference, differential expression, and gene regulatory network simulation—that efficiently analyzes single-cell gene expression datasets exceeding one million cells, using the accompanying AnnData data structure.
- **[Amezquita 2019]** Amezquita et al. (2019). Orchestrating single-cell analysis with Bioconductor. *Nature Methods*. [doi:10.1038/s41592-019-0654-x](https://doi.org/10.1038/s41592-019-0654-x)  
  Bioconductor provides a standardized, community-developed ecosystem of R packages—with state-of-the-art methods, data infrastructure, and visualization tools—for analyzing single-cell genomic data, documented in the online book OSCA.
- **[Luecken 2019]** Luecken & Theis (2019). Current best practices in single‐cell RNA‐seq analysis: a tutorial. *Molecular Systems Biology*. [doi:10.15252/msb.20188746](https://doi.org/10.15252/msb.20188746)  
  This tutorial provides consensus best-practice recommendations—derived from independent comparison studies—for each step of single-cell RNA-seq preprocessing and downstream analysis, integrated into a reproducible workflow.
- **[Füllgrabe 2020]** Füllgrabe et al. (2020). Guidelines for reporting single-cell RNA-seq experiments. *Nature Biotechnology*. [doi:10.1038/s41587-020-00744-z](https://doi.org/10.1038/s41587-020-00744-z)  
  minSCe: minimum information to report for single-cell RNA-seq experiments (samples, protocols, sequencing, processing).
- **[Gayoso 2022]** Gayoso et al. (2022). A Python library for probabilistic analysis of single-cell omics data. *Nature Biotechnology*. [doi:10.1038/s41587-021-01206-w](https://doi.org/10.1038/s41587-021-01206-w)  
  scvi-tools: library of probabilistic models (scVI, scANVI, totalVI, …) for single-cell omics with a common API.
- **[Hao 2023]** Hao et al. (2023). Dictionary learning for integrative, multimodal and scalable single-cell analysis. *Nature Biotechnology*. [doi:10.1038/s41587-023-01767-y](https://doi.org/10.1038/s41587-023-01767-y)  
  Seurat v5's bridge integration uses a multiomic dataset as a molecular dictionary to map single-cell data across modalities (RNA, ATAC, histone marks, methylation, protein) into a shared reference space.
- **[Heumos 2023]** Heumos et al. (2023). Best practices for single-cell analysis across modalities. *Nature Reviews Genetics*. [doi:10.1038/s41576-023-00586-w](https://doi.org/10.1038/s41576-023-00586-w)  
  This review synthesizes independent benchmarking studies across single-cell modalities (transcriptomics, chromatin accessibility, proteomics, immune repertoire, spatial) to recommend best-practice workflows for common unimodal and multimodal analysis steps.
- **[Virshup 2023]** Virshup et al. (2023). The scverse project provides a computational ecosystem for single-cell omics data analysis. *Nature Biotechnology*. [doi:10.1038/s41587-023-01733-8](https://doi.org/10.1038/s41587-023-01733-8)  
  scverse: community ecosystem of interoperable Python packages built on AnnData/MuData (Scanpy, scvi-tools, Squidpy, …).

### Alignment and quantification

- **[Arzalluz-Luque 2018]** Arzalluz-Luque & Conesa (2018). Single-cell RNAseq for the study of isoforms—how is that possible?. *Genome Biology*. [doi:10.1186/s13059-018-1496-z](https://doi.org/10.1186/s13059-018-1496-z)  
  The paper establishes four necessary conditions for valid single-cell isoform-level analysis but provides no specific thresholds or winning method from the abstract alone; it concludes that whether isoform expression analysis is truly feasible at single-cell resolution remains an open question requiring these criteria be assessed.
- **[Ntranos 2019]** Ntranos et al. (2019). A discriminative learning approach to differential expression analysis for single-cell RNA-seq. *Nature Methods*. [doi:10.1038/s41592-018-0303-9](https://doi.org/10.1038/s41592-018-0303-9)  
  Using transcript compatibility counts from pseudoalignment enables quantification-free differential expression analysis of 3' single-cell RNA-seq, detecting both transcript dynamics and gene abundance changes, and identifying marker genes previously undetectable through standard quantification-based approaches.
- **[Lebrigand 2020]** Lebrigand et al. (2020). High throughput error corrected Nanopore single cell transcriptome sequencing. *Nature Communications*. [doi:10.1038/s41467-020-17800-6](https://doi.org/10.1038/s41467-020-17800-6)  
  ScNaUmi-seq combines Nanopore long-read sequencing with accurate 10x Genomics cell barcode/UMI assignment and UMI-guided error correction, enabling high-depth, full-length transcript sequencing at single-cell resolution—recommended for resolving splicing isoforms and SNVs (e.g., RNA editing) that short-read 3'/5'-end methods and prior low-depth long-read approaches miss.
- **[Wu 2020]** Wu et al. (2020). scAPAtrap: identification and quantification of alternative polyadenylation sites from single-cell RNA-seq data. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbaa273](https://doi.org/10.1093/bib/bbaa273)  
  From the abstract: identifies poly(A) sites genome-wide in individual cells from 3′ tag-based scRNA-seq (e.g. CEL-seq, 10x Genomics) by peak identification and poly(A) read anchoring, including sites with low read coverage and sites outside annotated genes, without relying on genome annotation; more accurate and sensitive than scAPA and Sierra in the authors' comparison, and usable to explore APA dynamics between cell types.
- **[Kaminow 2021]** Kaminow et al. (2021). STARsolo: accurate, fast and versatile mapping/quantification of single-cell and single-nucleus RNA-seq data. *(preprint)* [doi:10.1101/2021.05.05.442755](https://doi.org/10.1101/2021.05.05.442755)  
  STARsolo matches CellRanger's quantification results while running significantly faster, and outperforms pseudoalignment-to-transcriptome tools in accuracy on realistic simulated scRNA-seq data; guidelines should prefer STARsolo over pseudoalignment methods and note its ability to properly handle multi-gene reads for detecting certain biologically important gene classes.
- **[Melsted 2021]** Melsted et al. (2021). Modular, efficient and constant-memory single-cell RNA-seq preprocessing. *Nature Biotechnology*. [doi:10.1038/s41587-021-00870-2](https://doi.org/10.1038/s41587-021-00870-2)  
  The kallisto|bustools workflow offers near-optimal speed with constant memory usage, enabling scalable scRNA-seq preprocessing regardless of dataset size, and its modular design supports flexible downstream applications including RNA velocity analysis.
- **[Soneson 2021]** Soneson et al. (2021). Preprocessing choices affect RNA velocity results for droplet scRNA-seq data. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1008585](https://doi.org/10.1371/journal.pcbi.1008585)  
  Thirteen quantification approaches across five tools (five datasets) showed substantial discrepancies in spliced/unspliced RNA abundance estimates, which propagated downstream to alter inferred RNA velocities and biological interpretation—indicating genomic feature definition and quantification algorithm choice both require careful, deliberate consideration in velocity workflows.
- **[Brüning 2022]** Brüning et al. (2022). Comparative analysis of common alignment tools for single-cell RNA sequencing. *GigaScience*. [doi:10.1093/gigascience/giac001](https://doi.org/10.1093/gigascience/giac001)  
  Kallisto reported the most cells but inflated low-content, unknown-cell-type populations and spuriously detected Vmn/Olfr gene-family "mapping artefacts"; Alevin rarely produced such low-quality cells. STARsolo, Cell Ranger 6, Alevin-fry, and Alevin yielded similar, more reliable gene sets, and mitochondrial content varied with prefiltered versus full annotation sets.
- **[He 2022]** He et al. (2022). Alevin-fry unlocks rapid, accurate and memory-frugal quantification of single-cell RNA-seq data. *Nature Methods*. [doi:10.1038/s41592-022-01408-3](https://doi.org/10.1038/s41592-022-01408-3)  
  Alevin-fry outperforms other accurate quantification tools in speed and memory efficiency, while resolving the memory-scalability and false-positive expression issues seen in lightweight alternatives. It also enables extraction of spliced/unspliced counts for RNA velocity directly from standard preprocessing output, without separate pipelines.
- **[Sullivan 2024]** Sullivan et al. (2024). Accurate quantification of nascent and mature RNAs from single-cell and single-nucleus RNA-seq. *Nucleic Acids Research*. [doi:10.1093/nar/gkae1137](https://doi.org/10.1093/nar/gkae1137)  
  Expanding the mapping reference to include both nascent and mature mRNA sequences, combined with identifying distinguishing flanking k-mers (DFKs) as a background filter, reduces mismapping of intronic/pre-mRNA reads into mature transcript counts and improves accurate assignment of ambiguous reads in single-cell/single-nucleus RNA-seq quantification.
- **[Bi 2026]** Bi et al. (2026). Benchmarking computational methods for identifying and quantifying polyadenylation sites from 3′ tag-based single-cell RNA-seq data. *Nucleic Acids Research*. [doi:10.1093/nar/gkag490](https://doi.org/10.1093/nar/gkag490)  
  From the abstract: ten methods for identifying and quantifying poly(A) sites from 3′ tag-based scRNA-seq, benchmarked on 9 simulated and 25 real datasets (four protocols; animal and plant species) for sensitivity and accuracy of site identification, quantification (correlation, cell-type clustering, differential APA) and computing cost; its selection guidance depends on the availability of prior site annotation, the protocol and the species. The abstract names no single best method.

### Quality control: cells, droplets, ambient RNA, doublets, artefacts

- **[Germain 2020]** Germain et al. (2020). pipeComp, a general framework for the evaluation of computational pipelines, reveals performant single cell RNA-seq preprocessing tools. *Genome Biology*. [doi:10.1186/s13059-020-02136-7](https://doi.org/10.1186/s13059-020-02136-7)  
  pipeComp: evaluates each step of scRNA-seq pipelines on benchmark data; MAD-based cell filters combined with a mitochondrial cut-off performed well, and stringent filtering removed whole subpopulations.
- **[Lun 2019]** Lun et al. (2019). EmptyDrops: distinguishing cells from empty droplets in droplet-based single-cell RNA sequencing data. *Genome Biology*. [doi:10.1186/s13059-019-1662-y](https://doi.org/10.1186/s13059-019-1662-y)  
  EmptyDrops identifies real cells in droplet-based scRNA-seq by testing for significant deviations from the ambient RNA profile, retaining distinct cell types that conventional knee-point methods discard.
- **[Wolock 2019]** Wolock et al. (2019). Scrublet: Computational Identification of Cell Doublets in Single-Cell Transcriptomic Data. *Cell Systems*. [doi:10.1016/j.cels.2018.11.005](https://doi.org/10.1016/j.cels.2018.11.005)  
  Scrublet identifies cell doublets in single-cell RNA-seq data by simulating synthetic multiplets from the dataset and building a nearest-neighbor classifier, without requiring expert knowledge or cell clustering.
- **[Bernstein 2020]** Bernstein et al. (2020). Solo: Doublet Identification in Single-Cell RNA-Seq via Semi-Supervised Deep Learning. *Cell Systems*. [doi:10.1016/j.cels.2020.05.010](https://doi.org/10.1016/j.cels.2020.05.010)  
  Solo, a semi-supervised VAE-based classifier trained on simulated doublets, outperforms existing computational doublet-detection methods in accuracy; it is recommended as a complementary step after experimental doublet-removal techniques to further purify scRNA-seq datasets of residual doublets before downstream analysis.
- **[Osorio 2020]** Osorio & Cai (2020). Systematic determination of the mitochondrial proportion in human and mice tissues for single-cell RNA-sequencing data quality control. *Bioinformatics*. [doi:10.1093/bioinformatics/btaa751](https://doi.org/10.1093/bioinformatics/btaa751)  
  The default 5% mitochondrial threshold is often unsuitable for human scRNA-seq data, so tissue-specific mtDNA% reference values (121 mouse, 44 human tissues) should guide quality control instead.
- **[Yang 2020]** Yang et al. (2020). Decontamination of ambient RNA in single-cell RNA-seq with DecontX. *Genome Biology*. [doi:10.1186/s13059-020-1950-6](https://doi.org/10.1186/s13059-020-1950-6)  
  DecontX models the counts of each cell as a mixture of its native expression and contamination from the other cell populations, estimates the contamination with a Bayesian model and removes it.
- **[Young 2020]** Young & Behjati (2020). SoupX removes ambient RNA contamination from droplet-based single-cell RNA sequencing data. *GigaScience*. [doi:10.1093/gigascience/giaa151](https://doi.org/10.1093/gigascience/giaa151)  
  SoupX estimates and removes ambient cell-free RNA contamination ("soup") from droplet-based single-cell RNA-seq data, yielding background-corrected expression profiles compatible with standard downstream analysis tools.
- **[Germain 2021]** Germain et al. (2021). Doublet identification in single-cell sequencing data using scDblFinder. *F1000Research*. [doi:10.12688/f1000research.73600.1](https://doi.org/10.12688/f1000research.73600.1)  
  scDblFinder: fast doublet detection combining simulated doublets and a classifier; detects most heterotypic doublets and ranked first in an independent benchmark.
- **[Heiser 2021]** Heiser et al. (2021). Automated quality control and cell identification of droplet-based single-cell data using dropkick. *Genome Research*. [doi:10.1101/gr.271908.120](https://doi.org/10.1101/gr.271908.120)  
  Dropkick, a weakly supervised model trained on automatically generated heuristic labels, outperformed conventional fixed-count thresholding and EmptyDrops for scRNA-seq quality control, recovering more rare cell types while better excluding ambient/empty droplets, with improved robustness to dataset-specific variation in both low- and high-ambient-background datasets.
- **[Hippen 2021]** Hippen et al. (2021). miQC: An adaptive probabilistic framework for quality control of single-cell RNA-sequencing data. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1009290](https://doi.org/10.1371/journal.pcbi.1009290)  
  miQC jointly models mitochondrial read proportion and detected gene count using mixture models to adaptively identify low-quality scRNA-seq cells, avoiding arbitrary uniform thresholds across diverse tissue types.
- **[Muskovic 2021]** Muskovic & Powell (2021). DropletQC: improved identification of empty droplets and damaged cells in single-cell RNA-seq data. *Genome Biology*. [doi:10.1186/s13059-021-02547-0](https://doi.org/10.1186/s13059-021-02547-0)  
  DropletQC identifies empty droplets and damaged cells in droplet-based scRNA-seq data using nuclear fraction, the proportion of unspliced pre-mRNA, and integrates with methods like EmptyDrops for improved quality control.
- **[Xi 2021]** Xi & Li (2021). Benchmarking Computational Doublet-Detection Methods for Single-Cell RNA Sequencing Data. *Cell Systems*. [doi:10.1016/j.cels.2020.11.008](https://doi.org/10.1016/j.cels.2020.11.008)  
  For doublet detection in scRNA-seq data, DoubletFinder offers the best detection accuracy while cxds provides the highest computational efficiency, per benchmarking across 16 real and 112 synthetic datasets.
- **[Marsh 2022]** Marsh et al. (2022). Dissection of artifactual and confounding glial signatures by single-cell sequencing of mouse and human brain. *Nature Neuroscience*. [doi:10.1038/s41593-022-01022-8](https://doi.org/10.1038/s41593-022-01022-8)  
  Use a validated dissociation protocol minimizing enzymatic processing time/temperature for brain tissue, since standard enzymatic dissociation induces artifactual ex vivo microglial gene expression signatures confounding single-cell/nucleus RNA-seq analyses.
- **[Xiong 2022]** Xiong et al. (2022). Chord: an ensemble machine learning algorithm to identify doublets in single-cell RNA sequencing data. *Communications Biology*. [doi:10.1038/s42003-022-03476-9](https://doi.org/10.1038/s42003-022-03476-9)  
  Chord, an ensemble method integrating multiple doublet-detection tools via machine learning, outperformed individual single-method approaches (e.g., higher accuracy/stability) across real and synthetic scRNA-seq datasets, addressing the instability of standalone methods; its modular design also allows incorporation of new detection tools.
- **[Fleming 2023]** Fleming et al. (2023). Unsupervised removal of systematic background noise from droplet-based single-cell experiments using CellBender. *Nature Methods*. [doi:10.1038/s41592-023-01943-7](https://doi.org/10.1038/s41592-023-01943-7)  
  CellBender is a deep generative model that removes systematic background noise from droplet-based scRNA-seq/snRNA-seq/CITE-seq data by distinguishing cell-containing from cell-free droplets and providing end-to-end noise-free quantification.
- **[Pool 2023]** Pool et al. (2023). Recovery of missing single-cell RNA-sequencing data with optimized transcriptomic references. *Nature Methods*. [doi:10.1038/s41592-023-02003-w](https://doi.org/10.1038/s41592-023-02003-w)  
  Optimizing transcriptomic references—by recovering false intergenic reads, using hybrid pre-mRNA mapping, and resolving gene overlaps—recovers missing scRNA-seq gene expression, improving cellular resolution and warranting reanalysis of existing datasets.
- **[Montserrat-Ayuso 2024]** Montserrat-Ayuso & Esteve-Codina (2024). High content of nuclei-free low-quality cells in reference single-cell atlases: a call for more stringent quality control using nuclear fraction. *BMC Genomics*. [doi:10.1186/s12864-024-11015-5](https://doi.org/10.1186/s12864-024-11015-5)  
  Single-cell RNA-seq quality control should incorporate cell intronic fraction (or MALAT1 expression as a proxy) to detect and filter nuclei-free, low-quality cells overlooked by current permissive standards.
- **[Meier 2026]** Meier et al. (2026). Order Matters: Ambient RNA correction confounds doublet detection in single-cell RNA sequencing. *(preprint)* [doi:10.64898/2026.10.13.758369](https://doi.org/10.64898/2026.10.13.758369)  
  On 10x Flex data with engineered doublets and on three multiplexed datasets (cells and nuclei), six doublet detectors found as many or more true doublets on uncorrected counts as after SoupX or decontX correction; Scrublet nearly failed after decontX. Both tools removed more counts from the doublets they hid, while CellBender, which models doublets, mostly matched uncorrected counts. Recommends doublet detection before SoupX or decontX, and after CellBender.
- **[Nie 2026]** Nie et al. (2026). Systematic benchmarking of ambient RNA decontamination tools to advance precision in single-cell transcriptomic analysis. *Nature Communications*. [doi:10.1038/s41467-026-77458-4](https://doi.org/10.1038/s41467-026-77458-4)  
  Seven tools (CellBender, CellClear, DecontX, FastCAR, scAR, scCDC, SoupX) on simulated and experimental data, with mitochondrial-DNA variants as ground truth and mouse olfactory epithelium libraries that vary contamination, cell number and depth: no tool led on every criterion, and the authors advise choosing by goal and data. DecontX had the top composite accuracy score; scAR was the most robust across conditions but overestimated contamination; CellClear resolved closely related subtypes best; CellBender and scAR had high decontamination efficacy, robust to cell number and depth. Even CellClear and CellBender reduced contaminated olfactory sensory neurons by only about 25%. CellBender, CellClear, FastCAR and SoupX need raw matrices. From the abstract, the results text and the discussion; figures not inspected.
- **[Gayoso 2025]** Gayoso & Shor (2025). DoubletDetection (software, version 4.3.0.post1). *Zenodo*. [doi:10.5281/zenodo.14827937](https://doi.org/10.5281/zenodo.14827937)  
  Doublet classifier that repeatedly simulates doublets, clusters observed and synthetic cells together, and scores cells by hypergeometric enrichment of synthetic doublets in their cluster across iterations. Software record; metadata from its DataCite record (not in Crossref). The recipes use the defaults of version 4.x.
- **[Macnair 2023]** Macnair & Robinson (2023). SampleQC: robust multivariate, multi-cell type, multi-sample quality control for single-cell data. *Genome Biology*. [doi:10.1186/s13059-023-02859-3](https://doi.org/10.1186/s13059-023-02859-3)  
  From the abstract: QC that implicitly assumes one cell type can exclude rare types; SampleQC robustly fits a Gaussian mixture model across samples, with higher sensitivity and less bias than current approaches in simulations, shown on 867k cells from 172 samples; implemented in R.
- **[Subramanian 2022]** Subramanian et al. (2022). Biology-inspired data-driven quality control for scientific discovery in single-cell transcriptomics. *Genome Biology*. [doi:10.1186/s13059-022-02820-w](https://doi.org/10.1186/s13059-022-02820-w)  
  From the abstract: QC metrics vary with tissue and cell type across technologies, conditions and species; ddqc applies MAD-based adaptive thresholds per cell type on four metrics (genes, UMIs, mitochondrial and ribosomal fractions), retained over a third more cells than fixed thresholds, and kept types such as metabolically active parenchymal cells and neutrophils.

### Normalization, features and visualization

- **[Chung 2014]** Chung & Storey (2014). Statistical significance of variables driving systematic variation in high-dimensional data. *Bioinformatics*. [doi:10.1093/bioinformatics/btu674](https://doi.org/10.1093/bioinformatics/btu674)  
  The jackstraw method accurately estimates statistical significance of gene associations with PCA-derived latent variables, avoiding inflated significance from over-fitting inherent in conventional methods. Applied to yeast cell-cycle data, it identified cell-cycle-regulated genes; on post-trauma expression data, it showed greater enrichment for inflammatory gene sets than clinically defined phenotypes.
- **[Gavish 2014]** Gavish & Donoho (2014). The Optimal Hard Threshold for Singular Values is \(4/\sqrt {3}\). *IEEE Transactions on Information Theory*. [doi:10.1109/tit.2014.2323359](https://doi.org/10.1109/tit.2014.2323359)  
  Optimal hard threshold for singular values of a noisy low-rank matrix: an objective criterion for the number of components when noise is homogeneous.
- **[Lun 2016]** Lun et al. (2016). Pooling across cells to normalize single-cell RNA sequencing data with many zero counts. *Genome Biology*. [doi:10.1186/s13059-016-0947-7](https://doi.org/10.1186/s13059-016-0947-7)  
  Pool-based deconvolution of size factors across groups of cells outperforms existing methods for normalizing single-cell RNA-seq data dominated by zero counts, improving downstream analysis accuracy.
- **[Fortmann 2023]** Fortmann (2023). scranPY: a Python implementation of r-scran::computeSumFactors, normalization by deconvolution for single-cell RNA-sequencing (software; commit 62292a0, after release v1.1; package version 0.1). *Zenodo*. [doi:10.5281/zenodo.10072109](https://doi.org/10.5281/zenodo.10072109)  
  Python port of the pooling-and-deconvolution size factors of scran (Lun 2016); requires a dense count matrix. Software record; metadata from its DataCite record and the repository (not in Crossref). The DOI is the concept DOI of all releases; the recipes pin commit 62292a0, five commits after release v1.1.
- **[Vallejos 2017]** Vallejos et al. (2017). Normalizing single-cell RNA sequencing data: challenges and opportunities. *Nature Methods*. [doi:10.1038/nmeth.4292](https://doi.org/10.1038/nmeth.4292)  
  Commonly used bulk RNA-seq/microarray normalization methods can produce misleading results when applied to single-cell RNA-seq data; the paper recommends alternative normalization approaches specifically suited to single-cell transcriptomics rather than defaulting to standard bulk methods.
- **[Hafemeister 2019]** Hafemeister & Satija (2019). Normalization and variance stabilization of single-cell RNA-seq data using regularized negative binomial regression. *Genome Biology*. [doi:10.1186/s13059-019-1874-1](https://doi.org/10.1186/s13059-019-1874-1)  
  sctransform uses regularized negative binomial regression on UMI counts, with sequencing depth as a covariate and parameter pooling across similar-abundance genes, to normalize scRNA-seq data without pseudocounts or log-transformation.
- **[Kobak 2019]** Kobak & Berens (2019). The art of using t-SNE for single-cell transcriptomics. *Nature Communications*. [doi:10.1038/s41467-019-13056-x](https://doi.org/10.1038/s41467-019-13056-x)  
  Using PCA initialisation, a high learning rate, and multi-scale similarity kernels (plus exaggeration and downsampling for large datasets) yields more faithful t-SNE visualisations of single-cell transcriptomic data.
- **[Townes 2019]** Townes et al. (2019). Feature selection and dimension reduction for single-cell RNA-Seq based on a multinomial model. *Genome Biology*. [doi:10.1186/s13059-019-1861-6](https://doi.org/10.1186/s13059-019-1861-6)  
  For scRNA-Seq with UMI counts, use multinomial-based methods—GLM-PCA for dimension reduction and deviance-based feature selection—instead of log-CPM normalization and highly variable gene selection, which introduce false variability.
- **[Lause 2021]** Lause et al. (2021). Analytic Pearson residuals for normalization of single-cell RNA-seq UMI data. *Genome Biology*. [doi:10.1186/s13059-021-02451-7](https://doi.org/10.1186/s13059-021-02451-7)  
  Analytic Pearson residuals (a parsimonious, closed-form reformulation of Hafemeister/Satija's model, equivalent to rank-one Poisson GLM-PCA) outperform negative-binomial regression residuals, variance-stabilizing transformations, and GLM-PCA for selecting biologically variable genes and for dimensionality reduction; UMI technical noise is close to Poisson, with overdispersion independent of gene expression rather than gene-specific.
- **[Zappia 2025]** Zappia et al. (2025). Feature selection methods affect the performance of scRNA-seq data integration and querying. *Nature Methods*. [doi:10.1038/s41592-025-02624-3](https://doi.org/10.1038/s41592-025-02624-3)  
  For scRNA-seq integration and reference mapping, select highly variable features (common practice is effective), and consider batch-aware or lineage-specific selection depending on integration method and biological question.

### Integration and batch correction

- **[Lopez 2018]** Lopez et al. (2018). Deep generative modeling for single-cell transcriptomics. *Nature Methods*. [doi:10.1038/s41592-018-0229-2](https://doi.org/10.1038/s41592-018-0229-2)  
  scVI uses deep neural networks and stochastic optimization to probabilistically model single-cell gene expression, accounting for batch effects and limited sensitivity, enabling accurate batch correction, visualization, clustering, and differential expression.
- **[Korsunsky 2019]** Korsunsky et al. (2019). Fast, sensitive and accurate integration of single-cell data with Harmony. *Nature Methods*. [doi:10.1038/s41592-019-0619-0](https://doi.org/10.1038/s41592-019-0619-0)  
  Harmony is an algorithm that integrates single-cell RNA-seq data across datasets/technologies into a shared embedding by cell type, outperforming prior methods while using fewer computational resources.
- **[Tran 2020]** Tran et al. (2020). A benchmark of batch-effect correction methods for single-cell RNA sequencing data. *Genome Biology*. [doi:10.1186/s13059-019-1850-9](https://doi.org/10.1186/s13059-019-1850-9)  
  Harmony, LIGER, and Seurat 3 are the best-performing batch-effect correction methods for scRNA-seq integration, with Harmony recommended first due to its substantially shorter runtime.
- **[Lotfollahi 2021]** Lotfollahi et al. (2021). Mapping single-cell data to reference atlases by transfer learning. *Nature Biotechnology*. [doi:10.1038/s41587-021-01001-7](https://doi.org/10.1038/s41587-021-01001-7)  
  scArches maps new single-cell query datasets onto existing reference atlases via transfer learning, removing batch effects and preserving biological and disease state information while using far fewer parameters than de novo integration.
- **[Luecken 2021]** Luecken et al. (2021). Benchmarking atlas-level data integration in single-cell genomics. *Nature Methods*. [doi:10.1038/s41592-021-01336-8](https://doi.org/10.1038/s41592-021-01336-8)  
  For atlas-level single-cell integration, scANVI, Scanorama, scVI and scGen perform best overall, especially on complex tasks, while highly variable gene selection—not scaling—improves integration performance.
- **[Antonsson 2025]** Antonsson & Melsted (2025). Batch correction methods used in single-cell RNA sequencing analyses are often poorly calibrated. *Genome Research*. [doi:10.1101/gr.279886.124](https://doi.org/10.1101/gr.279886.124)  
  Among eight widely used scRNA-seq batch correction methods tested, Harmony consistently avoided introducing detectable artifacts and is the only method recommended for batch correction of single-cell RNA sequencing data.

### Clustering and annotation

- **[Hennig 2007]** Hennig (2007). Cluster-wise assessment of cluster stability. *Computational Statistics & Data Analysis*. [doi:10.1016/j.csda.2006.11.025](https://doi.org/10.1016/j.csda.2006.11.025)  
  
- **[Zappia 2018]** Zappia & Oshlack (2018). Clustering trees: a visualization for evaluating clusterings at multiple resolutions. *GigaScience*. [doi:10.1093/gigascience/giy083](https://doi.org/10.1093/gigascience/giy083)  
  The clustree R package visualizes clustering results across multiple resolutions as a tree, showing how samples move between clusters to help researchers choose an appropriate resolution.
- **[Abdelaal 2019]** Abdelaal et al. (2019). A comparison of automatic cell identification methods for single-cell RNA sequencing data. *Genome Biology*. [doi:10.1186/s13059-019-1795-z](https://doi.org/10.1186/s13059-019-1795-z)  
  Benchmarking 22 automatic cell identification methods across 27 scRNA-seq datasets shows the general-purpose support vector machine classifier performs best overall, recommending it for automated cell type annotation.
- **[Kiselev 2019]** Kiselev et al. (2019). Challenges in unsupervised clustering of single-cell RNA-seq data. *Nature Reviews Genetics*. [doi:10.1038/s41576-018-0088-9](https://doi.org/10.1038/s41576-018-0088-9)  
  Because scRNA-seq clustering faces computational and biological interpretation challenges, analysts should critically evaluate clustering results and cluster annotations rather than treating them as straightforward or definitive.
- **[Pliner 2019]** Pliner et al. (2019). Supervised classification enables rapid annotation of cell atlases. *Nature Methods*. [doi:10.1038/s41592-019-0535-3](https://doi.org/10.1038/s41592-019-0535-3)  
  Garnett, a hierarchical marker-gene-based classifier, accurately annotates cell types from single-cell RNA-seq and single-cell chromatin accessibility data across diverse tissues, whole organisms, and species, offering a faster alternative to manual annotation; however, the abstract provides no specific accuracy thresholds, benchmark comparisons, or failure-mode details.
- **[Traag 2019]** Traag et al. (2019). From Louvain to Leiden: guaranteeing well-connected communities. *Scientific Reports*. [doi:10.1038/s41598-019-41695-z](https://doi.org/10.1038/s41598-019-41695-z)  
  The Leiden algorithm should be used over Louvain for community detection, as it guarantees connected communities, runs faster, and produces better-quality partitions.
- **[Zhang 2019]** Zhang et al. (2019). Probabilistic cell-type assignment of single-cell RNA-seq for tumor microenvironment profiling. *Nature Methods*. [doi:10.1038/s41592-019-0529-1](https://doi.org/10.1038/s41592-019-0529-1)  
  CellAssign, a probabilistic model using prior marker-gene knowledge, outperforms unsupervised clustering-plus-manual-annotation and reference-mapping approaches for scRNA-seq cell-type assignment, scaling to large datasets while controlling batch/sample effects—validated via simulations and tumor microenvironment profiling in high-grade serous ovarian cancer and follicular lymphoma.
- **[Tang 2020a]** Tang et al. (2020). Evaluating single-cell cluster stability using the Jaccard similarity index. *Bioinformatics*. [doi:10.1093/bioinformatics/btaa956](https://doi.org/10.1093/bioinformatics/btaa956)  
  The scclusteval R package and Snakemake workflow evaluate scRNA-seq cluster stability via subsampling and Jaccard similarity, guiding parameter selection for clustering algorithms sensitive to such choices.
- **[Clarke 2021]** Clarke et al. (2021). Tutorial: guidelines for annotating single-cell transcriptomic maps using automated and manual methods. *Nature Protocols*. [doi:10.1038/s41596-021-00534-0](https://doi.org/10.1038/s41596-021-00534-0)  
  Annotating single-cell transcriptomic maps should follow a three-step workflow—automatic annotation where possible, manual annotation, and verification—supported by an accompanying R notebook implementing the recommended pipeline.
- **[Pasquini 2021]** Pasquini et al. (2021). Automated methods for cell type annotation on scRNA-seq data. *Computational and Structural Biotechnology Journal*. [doi:10.1016/j.csbj.2021.01.015](https://doi.org/10.1016/j.csbj.2021.01.015)  
  This is a review (not a benchmark), so no specific thresholds or best-performer rankings are given; it only categorizes automated annotation tools into three strategies—marker-gene database matching, reference correlation, and supervised label transfer—as a framework for comparison.
- **[Patterson-Cross 2021]** Patterson-Cross et al. (2021). Selecting single cell clustering parameter values using subsampling-based robustness metrics. *BMC Bioinformatics*. [doi:10.1186/s12859-021-03957-4](https://doi.org/10.1186/s12859-021-03957-4)  
  chooseR uses bootstrapped, subsampling-based iterative clustering across parameter ranges to guide single-cell clustering parameter selection while providing a robustness score for each resulting cluster.
- **[Domínguez Conde 2022]** Domínguez Conde et al. (2022). Cross-tissue immune cell analysis reveals tissue-specific features in humans. *Science*. [doi:10.1126/science.abl5197](https://doi.org/10.1126/science.abl5197)  
  CellTypist is a machine learning tool that enables rapid, precise cross-tissue immune cell type annotation from single-cell RNA sequencing data, leveraging a common reference dataset.
- **[Ianevski 2022]** Ianevski et al. (2022). Fully-automated and ultra-fast cell-type identification using specific marker combinations from single-cell transcriptomic data. *Nature Communications*. [doi:10.1038/s41467-022-28803-w](https://doi.org/10.1038/s41467-022-28803-w)  
  ScType provides fully-automated, ultra-fast cell-type annotation from scRNA-seq data by enforcing specificity of positive and negative marker genes across clusters, validated on six human/mouse tissue datasets, and can further distinguish malignant from healthy cells via single-cell SNV calling.
- **[Yu 2022]** Yu et al. (2022). Benchmarking clustering algorithms on estimating the number of cell types from single-cell RNA-sequencing data. *Genome Biology*. [doi:10.1186/s13059-022-02622-0](https://doi.org/10.1186/s13059-022-02622-0)  
  The abstract reports no specific numeric thresholds, but recommends the stability-based scCCESS approach (R package) for estimating cell-type numbers, based on benchmarking deviation from true count, estimation variability, clustering concordance, runtime, and peak memory across varied cell-type numbers, sizes, and proportions in Tabula Muris/Sapiens datasets.
- **[Grabski 2023]** Grabski et al. (2023). Significance analysis for clustering with single-cell RNA-sequencing data. *Nature Methods*. [doi:10.1038/s41592-023-01933-9](https://doi.org/10.1038/s41592-023-01933-9)  
  Without formal significance testing, standard scRNA-seq clustering workflows show overconfidence and over-clustering, falsely inflating novel cell-type discovery. A model-based hypothesis-testing extension of significance-of-hierarchical-clustering, adaptable to any algorithm's output and batch structure, outperformed popular clustering workflows when benchmarked on Human Lung Cell Atlas and mouse cerebellar cortex data.

### Marker genes

- **[Pullin 2024]** Pullin & McCarthy (2024). A comparison of marker gene selection methods for single-cell RNA sequencing data. *Genome Biology*. [doi:10.1186/s13059-024-03183-0](https://doi.org/10.1186/s13059-024-03183-0)  
  Benchmarking of 59 marker-gene selection methods across 14 real and 170+ simulated scRNA-seq datasets shows simple approaches—the Wilcoxon rank-sum test, Student's t-test, and logistic regression—perform best and are recommended.
- **[Kryuchkova-Mostacci 2017]** Kryuchkova-Mostacci & Robinson-Rechavi (2017). A benchmark of gene expression tissue-specificity metrics. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbw008](https://doi.org/10.1093/bib/bbw008)  
  Benchmark of nine tissue-specificity metrics on RNA-seq and microarray data: tau is the most robust; Gini and simple counts also work well.
- **[Finak 2015]** Finak et al. (2015). MAST: a flexible statistical framework for assessing transcriptional changes and characterizing heterogeneity in single-cell RNA sequencing data. *Genome Biology*. [doi:10.1186/s13059-015-0844-5](https://doi.org/10.1186/s13059-015-0844-5)  
  From the abstract: a two-part generalized linear model for bimodal single-cell expression (a gene is either clearly non-zero or not detected) that parameterizes both parts, detection and level, and adjusts for the cellular detection rate (fraction of genes detected per cell) as nuisance variation; includes gene-set enrichment tailored to single-cell data.

### Differential abundance

- **[Büttner 2021]** Büttner et al. (2021). scCODA is a Bayesian model for compositional single-cell data analysis. *Nature Communications*. [doi:10.1038/s41467-021-27150-6](https://doi.org/10.1038/s41467-021-27150-6)  
  scCODA is a Bayesian model for compositional single-cell data analysis that reliably detects cell type composition changes while controlling false discoveries, outperforming conventional methods on low sample sizes.
- **[Dann 2021]** Dann et al. (2021). Differential abundance testing on single-cell data using k-nearest neighbor graphs. *Nature Biotechnology*. [doi:10.1038/s41587-021-01033-z](https://doi.org/10.1038/s41587-021-01033-z)  
  Milo performs differential abundance testing on k-nearest neighbor graph neighborhoods rather than discrete clusters, enabling detection of perturbations and continuous trajectory changes that cluster-based methods obscure.
- **[Zhao 2021b]** Zhao et al. (2021). Detection of differentially abundant cell subpopulations in scRNA-seq data. *Proceedings of the National Academy of Sciences*. [doi:10.1073/pnas.2100293118](https://doi.org/10.1073/pnas.2100293118)  
  DA-seq, a multiscale k-nearest-neighbor method, detects differentially abundant cell subpopulations without relying on predefined clustering, outperforming cluster-based approaches that miss DA populations misaligned with cluster boundaries. It recovered previously identified DA cell types in COVID-19 severity, melanoma immunotherapy response, embryonic development, and brain aging datasets while revealing additional, previously undescribed DA subpopulations.
- **[Phipson 2022]** Phipson et al. (2022). propeller: testing for differences in cell type proportions in single cell data. *Bioinformatics*. [doi:10.1093/bioinformatics/btac582](https://doi.org/10.1093/bioinformatics/btac582)  
  Propeller, implemented in the speckle R package, robustly tests for statistically significant differences in cell type proportions between experimental conditions using scRNA-seq data with biological replication.
- **[Mangiola 2023]** Mangiola et al. (2023). sccomp: Robust differential composition and variability analysis for single-cell data. *Proceedings of the National Academy of Sciences*. [doi:10.1073/pnas.2203828120](https://doi.org/10.1073/pnas.2203828120)  
  sccomp outperforms existing differential composition methods by jointly modeling count distribution, compositionality, group-specific variability, and proportion mean-variability association while accounting for outliers; guidelines should note that Dirichlet-multinomial models are inadequate since mean-variability association is ubiquitous across single-cell technologies.
- **[Yi 2024]** Yi et al. (2024). Benchmarking differential abundance methods for finding condition-specific prototypical cells in multi-sample single-cell datasets. *Genome Biology*. [doi:10.1186/s13059-023-03143-0](https://doi.org/10.1186/s13059-023-03143-0)  
  Benchmark of six differential abundance methods: no method best overall; Meld most accurate without batch effects, Milo best with them; including batch in the model improves all; all fail under strong cell-type imbalance.

### Cell-cell communication

- **[Armingol 2020]** Armingol et al. (2020). Deciphering cell–cell interactions and communication from gene expression. *Nature Reviews Genetics*. [doi:10.1038/s41576-020-00292-x](https://doi.org/10.1038/s41576-020-00292-x)  
  This Review synthesizes ligand-receptor inference methods from bulk and single-cell RNA-seq, highlighting that tools leveraging curated protein-protein/ligand-receptor interaction databases combined with coordinated gene expression enable intercellular communication discovery, without specifying particular performance thresholds or a single best-performing method from the abstract alone.
- **[Dimitrov 2022]** Dimitrov et al. (2022). Comparison of methods and resources for cell-cell communication inference from single-cell RNA-Seq data. *Nature Communications*. [doi:10.1038/s41467-022-30755-0](https://doi.org/10.1038/s41467-022-30755-0)  
  Both the choice of ligand-receptor resource and inference method substantially affect predicted cell-cell communication events, so LIANA offers a unified framework integrating 16 resources and 7 methods for robust analysis.
- **[Liu 2022]** Liu et al. (2022). Evaluation of cell-cell interaction methods by integrating single-cell RNA sequencing data with spatial information. *Genome Biology*. [doi:10.1186/s13059-022-02783-y](https://doi.org/10.1186/s13059-022-02783-y)  
  CellChat, CellPhoneDB, NicheNet, and ICELLNET outperformed other tools (statistical-based methods beat network-based and ST-based methods) when benchmarked across 16 tools on 15 simulated and 5 real datasets using a distance enrichment score; predictions were highly tool-dependent, so results from at least two methods should be combined to ensure accuracy.
- **[Dimitrov 2024]** Dimitrov et al. (2024). LIANA+ provides an all-in-one framework for cell–cell communication inference. *Nature Cell Biology*. [doi:10.1038/s41556-024-01469-w](https://doi.org/10.1038/s41556-024-01469-w)  
  The abstract provides no specific thresholds, performance comparisons, or failure modes—only that LIANA+ unifies existing methods into a scalable framework for inferring cell-cell communication across single-cell and spatial, single- and multi-condition, and multi-omics datasets.

### Trajectories, fate mapping and RNA velocity

- **[Haghverdi 2016]** Haghverdi et al. (2016). Diffusion pseudotime robustly reconstructs lineage branching. *Nature Methods*. [doi:10.1038/nmeth.3971](https://doi.org/10.1038/nmeth.3971)  
  Diffusion pseudotime (DPT) uses diffusion-like random walks on single-cell expression data to robustly order cells along differentiation trajectories, enabling identification of transient/metastable states, branch points, and differentiation endpoints without requiring prior assumptions about trajectory structure.
- **[La Manno 2018]** La Manno et al. (2018). RNA velocity of single cells. *Nature*. [doi:10.1038/s41586-018-0414-6](https://doi.org/10.1038/s41586-018-0414-6)  
  RNA velocity, estimated from the ratio of unspliced to spliced mRNA reads in standard scRNA-seq data, predicts individual cells' future expression states on a timescale of hours, validated in neural crest lineage data and applied to reveal branching lineage trees in developing mouse hippocampus and human embryonic brain.
- **[Street 2018]** Street et al. (2018). Slingshot: cell lineage and pseudotime inference for single-cell transcriptomics. *BMC Genomics*. [doi:10.1186/s12864-018-4772-0](https://doi.org/10.1186/s12864-018-4772-0)  
  Slingshot outperformed competing lineage-inference methods in simulation studies, producing more accurate pseudotime estimates, and correctly recovered biological signal across datasets with one to three branching trajectories, demonstrating robustness to noise in single-cell transcriptomic data.
- **[Saelens 2019]** Saelens et al. (2019). A comparison of single-cell trajectory inference methods. *Nature Biotechnology*. [doi:10.1038/s41587-019-0071-9](https://doi.org/10.1038/s41587-019-0071-9)  
  Method choice for single-cell trajectory inference should be guided primarily by dataset dimensions and expected trajectory topology, per benchmarking of 45 methods across 110 real and 229 synthetic datasets.
- **[Setty 2019]** Setty et al. (2019). Characterization of cell fate probabilities in single-cell data with Palantir. *Nature Biotechnology*. [doi:10.1038/s41587-019-0068-4](https://doi.org/10.1038/s41587-019-0068-4)  
  Palantir outperforms existing trajectory-detection algorithms in identifying cell lineages and recapitulating gene expression trends during differentiation, using entropy-based pseudo-time ordering and per-cell terminal-state fate probabilities, validated on human bone marrow hematopoietic differentiation and generalizable across diverse tissue types.
- **[Wolf 2019]** Wolf et al. (2019). PAGA: graph abstraction reconciles clustering with trajectory inference through a topology preserving map of single cells. *Genome Biology*. [doi:10.1186/s13059-019-1663-x](https://doi.org/10.1186/s13059-019-1663-x)  
  PAGA preserves global topology of single-cell data across resolutions and reconciles clustering with trajectory inference; validated on four hematopoietic datasets, adult planaria, and zebrafish embryo, with benchmarked computational efficiency scaling to one million neurons.
- **[Bergen 2020]** Bergen et al. (2020). Generalizing RNA velocity to transient cell states through dynamical modeling. *Nature Biotechnology*. [doi:10.1038/s41587-020-0591-3](https://doi.org/10.1038/s41587-020-0591-3)  
  scVelo solves full transcriptional splicing dynamics via a likelihood-based model, generalizing RNA velocity to transient cell states beyond steady-state assumptions, enabling kinetic rate inference and driver gene detection.
- **[Van den Berge 2020]** Van den Berge et al. (2020). Trajectory-based differential expression analysis for single-cell sequencing data. *Nature Communications*. [doi:10.1038/s41467-020-14766-3](https://doi.org/10.1038/s41467-020-14766-3)  
  tradeSeq uses negative binomial generalized additive models with observation-level weights to flexibly detect within-lineage and between-lineage differential expression along single-cell trajectories, while accommodating zero inflation.
- **[Bergen 2021]** Bergen et al. (2021). RNA velocity—current challenges and future perspectives. *Molecular Systems Biology*. [doi:10.15252/msb.202110282](https://doi.org/10.15252/msb.202110282)  
  This review identifies limitations and pitfalls of current RNA velocity modeling approaches (no single "best" method specified) and recommends practices for addressing these failure modes, while outlining extensions to broader biological systems and additional omics modalities.
- **[Gorin 2022]** Gorin et al. (2022). RNA velocity unraveled. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1010492](https://doi.org/10.1371/journal.pcbi.1010492)  
  RNA velocity analyses should move beyond standard steady-state/dynamical assumptions and adopt a rigorous Markovian framework to improve robustness and mitigate known sensitivity to parameter choices and biological violations.
- **[Lange 2022]** Lange et al. (2022). CellRank for directed single-cell fate mapping. *Nature Methods*. [doi:10.1038/s41592-021-01346-6](https://doi.org/10.1038/s41592-021-01346-6)  
  CellRank integrates trajectory inference with RNA velocity directionality to identify initial, intermediate, and terminal cell states and compute fate probabilities without requiring known process direction; it correctly recovers lineage-traced reprogramming outcomes and identifies a novel, experimentally confirmed dedifferentiation trajectory with intermediate states during lung regeneration.
- **[Gayoso 2023]** Gayoso et al. (2023). Deep generative modeling of transcriptional dynamics for RNA velocity analysis in single cells. *Nature Methods*. [doi:10.1038/s41592-023-01994-w](https://doi.org/10.1038/s41592-023-01994-w)  
  veloVI outperformed existing RNA velocity methods (e.g., scVelo) on goodness of fit, cross-cell consistency, and stability across preprocessing pipelines, while providing transcriptome-wide posterior uncertainty estimates that can flag datasets where velocity analysis is inappropriate, and supports extension to time-dependent transcription rate models.
- **[Hou 2023]** Hou et al. (2023). A statistical framework for differential pseudotime analysis with multiple single-cell RNA-seq samples. *Nature Communications*. [doi:10.1038/s41467-023-42841-y](https://doi.org/10.1038/s41467-023-42841-y)  
  Lamian is a statistical framework for multi-sample pseudotime analysis that accounts for cross-sample variability, reducing sample-specific false discoveries when comparing trajectories, gene expression, and cell density across conditions.
- **[Zheng 2023]** Zheng et al. (2023). Pumping the brakes on RNA velocity by understanding and interpreting RNA velocity estimates. *Genome Biology*. [doi:10.1186/s13059-023-03065-x](https://doi.org/10.1186/s13059-023-03065-x)  
  RNA velocity accuracy depends heavily on k-NN graph quality; when the k-NN graph misrepresents true data structure, both direction and speed estimates show substantial errors. Speed estimation is unreliable except under very low noise; the authors introduce a quality measure to flag when velocity should not be trusted, and warn against using velocity to validate embeddings (circular reasoning).
- **[Kang 2024]** Kang et al. (2024). Mapping single-cell developmental potential in health and disease with interpretable deep learning. *(preprint)* [doi:10.1101/2024.03.19.585637](https://doi.org/10.1101/2024.03.19.585637)  
  CytoTRACE 2, an interpretable deep learning framework, outperformed existing methods for recovering experimentally determined potency levels and differentiation states across 31 human/mouse scRNA-seq datasets (28 tissue types), accurately reconstructing mouse embryogenesis's temporal hierarchy across 62 timepoints and identifying potency-linked expression programs relevant to cancer prognosis and immunotherapy resistance.
- **[Weiler 2024]** Weiler et al. (2024). CellRank 2: unified fate mapping in multiview single-cell data. *Nature Methods*. [doi:10.1038/s41592-024-02303-9](https://doi.org/10.1038/s41592-024-02303-9)  
  CellRank 2 unifies trajectory inference across data modalities (expression similarity, RNA velocity, time-series, metabolic labeling) at million-cell scale, consistently recovering terminal states and fate probabilities in human hematopoiesis and endoderm development, and identifying genes driving medullary thymic epithelial cell formation during pharyngeal endoderm development.

## Spatial transcriptomics (`SPATIAL_GUIDELINES.md`)

### Reviews, workflows and ecosystems

- **[Rao 2021]** Rao et al. (2021). Exploring tissue architecture using spatial transcriptomics. *Nature*. [doi:10.1038/s41586-021-03634-9](https://doi.org/10.1038/s41586-021-03634-9)  
  Spatial transcriptomics data should be used not only for exploratory, hypothesis-generating atlas analyses but also for hypothesis-testing comparative designs and integration with other data modalities.
- **[Moffitt 2022]** Moffitt et al. (2022). The emerging landscape of spatial profiling technologies. *Nature Reviews Genetics*. [doi:10.1038/s41576-022-00515-3](https://doi.org/10.1038/s41576-022-00515-3)  
  Spatial genome, transcriptome, and proteome profiling technologies spanning nano- to microscale resolution should be adopted for cellular atlas building, as they enable charting cellular heterogeneity, tissue architecture, and dynamic developmental or disease changes.
- **[Moses 2022]** Moses & Pachter (2022). Museum of spatial transcriptomics. *Nature Methods*. [doi:10.1038/s41592-022-01409-2](https://doi.org/10.1038/s41592-022-01409-2)  
  A curated historical review (1987–present) of spatial transcriptomics technologies and computational methods reveals field-wide trends in techniques, species, and tissues, guiding informed selection of experimental and analytical approaches.
- **[Palla 2022a]** Palla et al. (2022). Spatial components of molecular tissue biology. *Nature Biotechnology*. [doi:10.1038/s41587-021-01182-1](https://doi.org/10.1038/s41587-021-01182-1)  
  Spatial tissue analysis methods should be organized by classifying biological questions and computational algorithms according to length scale, addressing shared challenges in feature selection, morphology integration, and cross-sample comparison.

### Data structures and tools

- **[Palla 2022b]** Palla et al. (2022). Squidpy: a scalable framework for spatial omics analysis. *Nature Methods*. [doi:10.1038/s41592-021-01358-2](https://doi.org/10.1038/s41592-021-01358-2)  
  Squidpy is a Python framework that integrates omics and image analysis tools to efficiently store, manipulate, and interactively visualize spatial omics data at scale, while remaining extensible with existing libraries.
- **[Righelli 2022]** Righelli et al. (2022). SpatialExperiment: infrastructure for spatially-resolved transcriptomics data in R using Bioconductor. *Bioinformatics*. [doi:10.1093/bioinformatics/btac299](https://doi.org/10.1093/bioinformatics/btac299)  
  SpatialExperiment provides a Bioconductor-based data infrastructure for storing and accessing spatially-resolved transcriptomics data, offering modularity, interoperability, and standardized operations across platforms like 10x Visium and seqFISH.
- **[Marconato 2024]** Marconato et al. (2024). SpatialData: an open and universal data framework for spatial omics. *Nature Methods*. [doi:10.1038/s41592-024-02212-x](https://doi.org/10.1038/s41592-024-02212-x)  
  SpatialData provides a unified, extensible file format and lazy data structure for multimodal spatial omics, enabling cross-platform alignment, annotation, and integrative analysis across larger-than-memory datasets.

### Imaging platforms: benchmarks, QC and contamination

- **[Marco Salas 2025]** Marco Salas et al. (2025). Optimizing Xenium In Situ data utility by quality assessment and best-practice analysis workflows. *Nature Methods*. [doi:10.1038/s41592-025-02617-2](https://doi.org/10.1038/s41592-025-02617-2)  
  Benchmarking 25 Xenium datasets against eight other spatial transcriptomics technologies and multiple open-source computational tools establishes practical best-practice recommendations for preprocessing, cell segmentation, spatially variable feature selection, and domain identification in Xenium data analysis.
- **[Ozirmak Lermi 2025]** Ozirmak Lermi et al. (2025). Comparison of imaging based single-cell resolution spatial transcriptomics profiling platforms using formalin-fixed paraffin-embedded tumor samples. *Nature Communications*. [doi:10.1038/s41467-025-63414-1](https://doi.org/10.1038/s41467-025-63414-1)  
  Probe design and platform choice substantially affect data quality in imaging-based spatial transcriptomics, so cross-validation against bulk RNA-seq, mIF, and GeoMx is recommended before selecting a workflow.
- **[Wang 2025]** Wang et al. (2025). Systematic benchmarking of imaging spatial transcriptomics platforms in FFPE tissues. *Nature Communications*. [doi:10.1038/s41467-025-64990-y](https://doi.org/10.1038/s41467-025-64990-y)  
  Among 10X Xenium, Vizgen MERSCOPE, and Nanostring CosMx on FFPE tissue microarrays, Xenium yields higher per-gene transcript counts without losing specificity, aiding platform selection for spatial transcriptomics studies.
- **[Bilous 2026]** Bilous et al. (2026). Resolving sensitivity, specificity and signal contamination in Xenium spatial transcriptomics. *Nature Methods*. [doi:10.1038/s41592-026-03089-8](https://doi.org/10.1038/s41592-026-03089-8)  
  SPLIT uses single-nucleus RNA-seq-informed modeling to correct transcript spillover contamination in Xenium spatial transcriptomics data, improving background correction and cell-type resolution beyond standard segmentation-based approaches.

### Cell segmentation

- **[Blampey 2024]** Blampey et al. (2024). Sopa: a technology-invariant pipeline for analyses of image-based spatial omics. *Nature Communications*. [doi:10.1038/s41467-024-48981-z](https://doi.org/10.1038/s41467-024-48981-z)  
  Sopa: segmentation (Cellpose, Baysor and others), aggregation and visualization of image-based spatial omics on SpatialData, run as a Nextflow pipeline (nf-core/sopa) or a Python API.
- **[Stringer 2020]** Stringer et al. (2020). Cellpose: a generalist algorithm for cellular segmentation. *Nature Methods*. [doi:10.1038/s41592-020-01018-x](https://doi.org/10.1038/s41592-020-01018-x)  
  Cellpose is a generalist deep-learning algorithm that accurately segments cells, membranes, and nuclei across diverse microscopy image types without requiring retraining or parameter adjustment, including a 3D extension.
- **[Greenwald 2021]** Greenwald et al. (2021). Whole-cell segmentation of tissue images with human-level performance using large-scale data annotation and deep learning. *Nature Biotechnology*. [doi:10.1038/s41587-021-01094-0](https://doi.org/10.1038/s41587-021-01094-0)  
  Mesmer, a deep-learning model trained on the large TissueNet dataset, achieves human-level, generalizable whole-cell segmentation across diverse tissue types and imaging platforms for multiplexed tissue imaging analysis.
- **[Petukhov 2021]** Petukhov et al. (2021). Cell segmentation in imaging-based spatial transcriptomics. *Nature Biotechnology*. [doi:10.1038/s41587-021-01044-w](https://doi.org/10.1038/s41587-021-01044-w)  
  Baysor segments individual cells in imaging-based spatial transcriptomics by jointly modeling transcript composition and cell morphology, improving cell detection and reducing artifacts across diverse protocols, even without co-stains.
- **[Jones 2025]** Jones et al. (2025). Cell simulation as cell segmentation. *Nature Methods*. [doi:10.1038/s41592-025-02697-0](https://doi.org/10.1038/s41592-025-02697-0)  
  Proseg, a probabilistic ab initio cell simulation method, infers more accurate, computationally efficient cell boundaries in spatial transcriptomics, improving detection of tumor-infiltrating immune cells like neutrophils and T cells.

### Deconvolution

- **[Cable 2021]** Cable et al. (2021). Robust decomposition of cell type mixtures in spatial transcriptomics. *Nature Biotechnology*. [doi:10.1038/s41587-021-00830-w](https://doi.org/10.1038/s41587-021-00830-w)  
  RCTD decomposes mixed-cell-type spatial transcriptomics spots using single-cell RNA-seq references while correcting for cross-platform sequencing differences, enabling accurate cell-type and subtype localization in Slide-seq and Visium brain datasets.
- **[Kleshchevnikov 2022]** Kleshchevnikov et al. (2022). Cell2location maps fine-grained cell types in spatial transcriptomics. *Nature Biotechnology*. [doi:10.1038/s41587-021-01139-4](https://doi.org/10.1038/s41587-021-01139-4)  
  Cell2location is a Bayesian model that integrates single-cell and spatial transcriptomics data, using technical variation correction and statistical strength-sharing across locations to resolve fine-grained cell types with higher sensitivity and resolution.
- **[Li 2022b]** Li et al. (2022). Benchmarking spatial and single-cell transcriptomics integration methods for transcript distribution prediction and cell type deconvolution. *Nature Methods*. [doi:10.1038/s41592-022-01480-9](https://doi.org/10.1038/s41592-022-01480-9)  
  For spatial transcriptomics-scRNA-seq integration, use Tangram, gimVI, or SpaGE for predicting undetected transcript spatial distribution, and Cell2location, SpatialDWLS, or RCTD for cell type deconvolution.
- **[Sang-aram 2024]** Sang-aram et al. (2024). Spotless, a reproducible pipeline for benchmarking cell type deconvolution in spatial transcriptomics. *eLife*. [doi:10.7554/elife.88431.3](https://doi.org/10.7554/elife.88431.3)  
  Spotless benchmark of 11 deconvolution methods: cell2location and RCTD perform best; a simple regression baseline outperforms almost half of the dedicated methods.

### Spatially variable genes and domains

- **[Svensson 2018]** Svensson et al. (2018). SpatialDE: identification of spatially variable genes. *Nature Methods*. [doi:10.1038/nmeth.4636](https://doi.org/10.1038/nmeth.4636)  
  SpatialDE is a statistical test that identifies spatially variable genes in spatially resolved gene expression data and performs automatic expression histology, a spatial gene-clustering method enabling expression-based tissue histology.
- **[Sun 2020]** Sun et al. (2020). Statistical analysis of spatial expression patterns for spatially resolved transcriptomic studies. *Nature Methods*. [doi:10.1038/s41592-019-0701-7](https://doi.org/10.1038/s41592-019-0701-7)  
  SPARK, a generalized linear spatial model-based method using penalized quasi-likelihood, identifies spatially expressed genes in transcriptomic data with up to ten-fold greater statistical power than existing approaches.
- **[Hu 2021]** Hu et al. (2021). SpaGCN: Integrating gene expression, spatial location and histology to identify spatial domains and spatially variable genes by graph convolutional network. *Nature Methods*. [doi:10.1038/s41592-021-01255-8](https://doi.org/10.1038/s41592-021-01255-8)  
  SpaGCN integrates gene expression, spatial location, and histology via graph convolutional networks to identify spatial domains and detect spatially variable genes more enriched than competing methods.
- **[Zhao 2021a]** Zhao et al. (2021). Spatial transcriptomics at subspot resolution with BayesSpace. *Nature Biotechnology*. [doi:10.1038/s41587-021-00935-2](https://doi.org/10.1038/s41587-021-00935-2)  
  BayesSpace, a fully Bayesian method leveraging spatial neighborhood information, enhances spatial transcriptomic resolution and clustering accuracy, revealing tissue structure and transcriptional heterogeneity undetectable at original resolution or by histology alone.
- **[Dong 2022]** Dong & Zhang (2022). Deciphering spatial domains from spatially resolved transcriptomics with an adaptive graph attention auto-encoder. *Nature Communications*. [doi:10.1038/s41467-022-29439-6](https://doi.org/10.1038/s41467-022-29439-6)  
  STAGATE identifies spatial domains in spatially resolved transcriptomics by using a graph attention auto-encoder that adaptively learns neighbor similarity, improving domain accuracy and enabling 3D multi-section integration with batch-effect reduction.
- **[Weber 2023]** Weber et al. (2023). nnSVG for the scalable identification of spatially variable genes using nearest-neighbor Gaussian processes. *Nature Communications*. [doi:10.1038/s41467-023-39748-z](https://doi.org/10.1038/s41467-023-39748-z)  
  nnSVG identifies spatially variable genes in spatially-resolved transcriptomics data using nearest-neighbor Gaussian processes with gene-specific length scales, scaling linearly with the number of spatial locations.
- **[Yuan 2024]** Yuan et al. (2024). Benchmarking spatial clustering methods with spatially resolved transcriptomics data. *Nature Methods*. [doi:10.1038/s41592-024-02215-8](https://doi.org/10.1038/s41592-024-02215-8)  
  No single spatial clustering method excels universally; method choice should be guided by scenario-specific factors like spatial continuity needs, marker gene detection, scalability, and robustness requirements.

### Statistical pitfalls

- **[Bhuva 2024]** Bhuva et al. (2024). Library size confounds biology in spatial transcriptomics data. *Genome Biology*. [doi:10.1186/s13059-024-03241-7](https://doi.org/10.1186/s13059-024-03241-7)  
  Library size in spatial transcriptomics correlates with tissue structure, so applying standard scRNA-seq normalization methods to correct for it can impair spatial domain identification and should be avoided.

## Sex inference (`SEX_INFERENCE_GUIDELINES.md`)

### Markers, references, loss of Y and genotype-based sex

- **[Wijchers 2010]** Wijchers et al. (2010). Sexual Dimorphism in Mammalian Autosomal Gene Regulation Is Determined Not Only by Sry but by Sex Chromosome Complement As Well. *Developmental Cell*. [doi:10.1016/j.devcel.2010.08.005](https://doi.org/10.1016/j.devcel.2010.08.005)  
  Using heterochromatin-sensitive reporter silencing and genome-wide transcription profiling in sex-reversal mouse models, the study found X chromosome complement—not gonadal sex—drives differential gene silencing, with hundreds of autosomal genes sensitive to sex chromosome complement, and Sry modulating autosomal expression in a sex-chromosome-complement-specific manner.
- **[Staedtler 2013]** Staedtler et al. (2013). Robust and tissue-independent gender-specific transcript biomarkers. *Biomarkers*. [doi:10.3109/1354750x.2013.811538](https://doi.org/10.3109/1354750x.2013.811538)  
  A five-gene panel (RPS4Y1, EIF1AY, DDX3Y, KDM5D, XIST), identified from microarray expression in 123 blood samples (58F/65M), accurately predicted donor gender across 13 healthy and 11 cancerous tissue collections and external datasets, with concordant results by RT-PCR, supporting its use as a robust, tissue- and platform-independent gender determination method.
- **[Buckberry 2014]** Buckberry et al. (2014). massiR : a method for predicting the sex of samples in gene expression microarray datasets. *Bioinformatics*. [doi:10.1093/bioinformatics/btu161](https://doi.org/10.1093/bioinformatics/btu161)  
  massiR predicts sample sex in microarray datasets lacking metadata by applying unsupervised clustering (e.g., k-means/hierarchical) to Y-chromosome probe expression values, classifying samples into male/female groups—useful for confirming sex annotations or enabling sex-stratified meta-analyses in mammalian expression datasets. No specific accuracy thresholds are given in the abstract.
- **[Forsberg 2014]** Forsberg et al. (2014). Mosaic loss of chromosome Y in peripheral blood is associated with shorter survival and higher risk of cancer. *Nature Genetics*. [doi:10.1038/ng.2966](https://doi.org/10.1038/ng.2966)  
  Mosaic loss of chromosome Y (LOY) in peripheral blood, detected in ≥8.2–20.5% of elderly men across two cohorts, was associated with increased all-cause mortality (HR=1.91–3.66) and non-hematological cancer mortality (HR=3.62), with LOY carriers showing 5.5 years shorter median survival, supporting LOY as a candidate predictive biomarker for male carcinogenesis.
- **[Toker 2016]** Toker et al. (2016). Whose sample is it anyway? Widespread misannotation of samples in transcriptomics studies. *F1000Research*. [doi:10.12688/f1000research.9471.1](https://doi.org/10.12688/f1000research.9471.1)  
  Comparing reported sex with sex-specific gene expression, 46% of public human transcriptomics datasets contained apparently mislabelled samples (99% lower bound 33%).
- **[Pedersen 2017]** Pedersen & Quinlan (2017). Who’s Who? Detecting and Resolving Sample Anomalies in Human DNA Sequencing Studies with Peddy. *The American Journal of Human Genetics*. [doi:10.1016/j.ajhg.2017.01.017](https://doi.org/10.1016/j.ajhg.2017.01.017)  
  Peddy recommends flagging samples when predicted sex, relatedness, or 1000 Genomes-based ancestry inference disagrees with stated metadata, treating such discordance as evidence of sample swaps, mislabeling, contamination, or unintended individuals that should trigger remediation before downstream genetic discovery analyses proceed.
- **[Tukiainen 2017]** Tukiainen et al. (2017). Landscape of X chromosome inactivation across human tissues. *Nature*. [doi:10.1038/nature24265](https://doi.org/10.1038/nature24265)  
  Analysis of 5,500+ GTEx transcriptomes (449 individuals, 29 tissues) plus 940 single-cell transcriptomes shows XCI at 683 X-linked genes is largely tissue-uniform; incomplete XCI affects ≥23% of these genes, with seven genes showing strong multi-evidence support for escape and sex-biased expression.
- **[Thompson 2019]** Thompson et al. (2019). Genetic predisposition to mosaic Y chromosome loss in blood. *Nature*. [doi:10.1038/s41586-019-1765-3](https://doi.org/10.1038/s41586-019-1765-3)  
  Using a computational approach on UK Biobank data (n=205,011), the study found ~20% of men have detectable mosaic Y chromosome loss (LOY) and identified 156 autosomal genetic loci associated with LOY, replicated across 757,114 European and Japanese men.
- **[Webster 2019]** Webster et al. (2019). Identifying, understanding, and correcting technical artifacts on the sex chromosomes in next-generation sequencing data. *GigaScience*. [doi:10.1093/gigascience/giz074](https://doi.org/10.1093/gigascience/giz074)  
  Sequence homology between X and Y chromosomes causes read mismapping that degrades variant calling accuracy; XYalign corrects this mismapping, improving variant calls, and its output metrics (mapping quality, depth, allele balance) can reliably infer sex chromosome complement (XX vs. XY) across low-/high-coverage WGS and exome data.
- **[Godfrey 2020]** Godfrey et al. (2020). Quantitative analysis of Y-Chromosome gene expression across 36 human tissues. *Genome Research*. [doi:10.1101/gr.261248.120](https://doi.org/10.1101/gr.261248.120)  
  Loss of a Y-linked microRNA target site drove EIF1AY (but not EIF1AX) up-regulation specifically in heart tissue, yielding EIF1AY protein levels nearly twice as high in male versus female heart—demonstrating X/Y regulatory-sequence divergence can produce tissue-specific, Y-linked sex biases in dosage-sensitive gene expression.
- **[Oliva 2020]** Oliva et al. (2020). The impact of sex on gene expression across human tissues. *Science*. [doi:10.1126/science.aba3066](https://doi.org/10.1126/science.aba3066)  
  Across 44 GTEx v8 tissues, 37% of genes show sex-biased expression in at least one tissue; integrating sex-differentiated cis-eQTLs with GWAS data identified 58 gene-trait associations driven by single-sex genetic regulation of expression.
- **[Olney 2020]** Olney et al. (2020). Reference genome and transcriptome informed by the sex chromosome complement of the sample increase ability to detect sex differences in gene expression from RNA-Seq data. *Biology of Sex Differences*. [doi:10.1186/s13293-020-00312-9](https://doi.org/10.1186/s13293-020-00312-9)  
  Using sex-chromosome-complement-informed reference genomes/transcriptomes (Y-masked for XX samples; PAR-masked on Y for XY samples) increases pseudoautosomal-region expression estimates and detects more sex-differentially-expressed genes than default GRCh38 alignment, regardless of aligner (HISAT/STAR); Salmon pseudo-alignment with informed references eliminates spurious Y-linked expression calls in XX samples.
- **[Pedersen 2020]** Pedersen et al. (2020). Somalier: rapid relatedness estimation for cancer and germline studies using efficient genome sketches. *Genome Medicine*. [doi:10.1186/s13073-020-00761-2](https://doi.org/10.1186/s13073-020-00761-2)  
  Somalier extracts small genome sketches from alignments to enable sub-second pairwise relatedness comparisons across hundreds of samples, without requiring joint germline variant calling. It successfully detects sample swaps and relatedness in glioma (normal/tumor/cfDNA), 1000 Genomes, and GTEx (WGS vs RNA-seq) datasets, across diverse sequencing types and genome builds.
- **[Dumanski 2021]** Dumanski et al. (2021). Immune cells lacking Y chromosome show dysregulation of autosomal gene expression. *Cellular and Molecular Life Sciences*. [doi:10.1007/s00018-021-03822-w](https://doi.org/10.1007/s00018-021-03822-w)  
  Loss of chromosome Y (LOY) in leukocytes dysregulates ~500 autosomal genes (LATE), with cell-type-specific patterns largely non-overlapping across leukocyte subsets; disease associations differ by cell type—Alzheimer's linked to LOY in NK cells, prostate cancer to LOY in CD4+ T cells and granulocytes—supporting LOY scoring from bulk/single-cell RNA-seq.
- **[Sano 2022]** Sano et al. (2022). Hematopoietic loss of Y chromosome leads to cardiac fibrosis and heart failure mortality. *Science*. [doi:10.1126/science.abn3100](https://doi.org/10.1126/science.abn3100)  
  Hematopoietic mosaic loss of Y chromosome (mLOY) causally drives cardiac fibrosis, reduced cardiac function, and increased mortality in mice, via macrophage polarization toward a fibrotic phenotype reversible by TGFβ1-neutralizing antibody treatment; in a prospective human study, blood mLOY predicted elevated cardiovascular disease and heart failure-associated mortality risk.
- **[Vermeulen 2022]** Vermeulen et al. (2022). Mosaic loss of Chromosome Y in aged human microglia. *Genome Research*. [doi:10.1101/gr.276409.121](https://doi.org/10.1101/gr.276409.121)  
  Across 851,674 brain cells, LOY was enriched specifically in microglia (rare in neurons, astrocytes, oligodendrocytes) and significantly more frequent in Alzheimer's disease subjects; microglial LOY was associated with differential expression of 172 autosomal, 3 X-linked, and 10 pseudoautosomal genes.

## Sample identity and duplicates (`SAMPLE_IDENTITY_GUIDELINES.md`)

### Fingerprinting, mix-ups, contamination and demultiplexing

- **[Curion 2024b]** Curion et al. (2024). hadge: a comprehensive pipeline for donor deconvolution in single-cell studies. *Genome Biology*. [doi:10.1186/s13059-024-03249-z](https://doi.org/10.1186/s13059-024-03249-z)  
  hadge: Nextflow pipeline (nf-core/hadge) running hashing- and genotype-based demultiplexing methods together, with donor matching.
- **[Westra 2011]** Westra et al. (2011). MixupMapper: correcting sample mix-ups in genome-wide datasets increases power to detect small genetic effects. *Bioinformatics*. [doi:10.1093/bioinformatics/btr323](https://doi.org/10.1093/bioinformatics/btr323)  
  MixupMapper detected sample mix-ups averaging 3% of samples across five datasets (up to 23% in one), and correcting them increased significant cis-eQTL detection by an average of 15% (up to 3-fold in one dataset); uncorrected mix-ups can also underestimate heritability estimates in GWAS data.
- **[Jun 2012]** Jun et al. (2012). Detecting and Estimating Contamination of Human DNA Samples in Sequencing and Array-Based Genotype Data. *The American Journal of Human Genetics*. [doi:10.1016/j.ajhg.2012.09.004](https://doi.org/10.1016/j.ajhg.2012.09.004)  
  Methods combining sequencing reads with array genotypes, sequencing reads alone, or array genotypes alone can reliably detect and estimate within-species DNA contamination as low as 1%; guidelines should recommend pre-sequencing array-based screening and sequence-read-based checks prior to variant calling to prevent genotype misclassification and false-positive associations.
- **[Broman 2015]** Broman et al. (2015). Identification and Correction of Sample Mix-Ups in Expression Genetic Data: A Case Study. *G3 Genes|Genomes|Genetics*. [doi:10.1534/g3.115.019778](https://doi.org/10.1534/g3.115.019778)  
  Found 18% genotype sample mix-ups in a 500+ mouse intercross using local eQTL-based genotype prediction from expression data across six tissues; errors traced largely to off-by-one/off-by-two plate pipetting mistakes, with methods implemented in the R package R/lineup for detection and correction.
- **[Bergmann 2016]** Bergmann et al. (2016). Conpair: concordance and contamination estimator for matched tumor–normal pairs. *Bioinformatics*. [doi:10.1093/bioinformatics/btw389](https://doi.org/10.1093/bioinformatics/btw389)  
  Conpair reliably detects cross-sample contamination as low as 0.1% in tumor-normal sequencing data, even with copy number alterations present, and contamination levels correlate strongly with tumor-normal concordance and the number of germline variants misclassified as somatic by common somatic callers.
- **[Wang 2016]** Wang et al. (2016). BAM-matcher: a tool for rapid NGS sample matching. *Bioinformatics*. [doi:10.1093/bioinformatics/btw239](https://doi.org/10.1093/bioinformatics/btw239)  
  BAM-matcher determines whether two BAM files originate from the same biological source by comparing genotype calls directly from sequence data, eliminating the need for independent high-density SNP genotyping to detect sample mislabelling—particularly useful for verifying matched tumor/normal pairs early in sequencing pipelines.
- **[Kang 2017]** Kang et al. (2017). Multiplexed droplet single-cell RNA-sequencing using natural genetic variation. *Nature Biotechnology*. [doi:10.1038/nbt.4042](https://doi.org/10.1038/nbt.4042)  
  Demuxlet requires only 50 SNPs per cell to correctly assign 97% of singlets and detect 92% of doublets across pools of up to 64 individuals; with real genotyping data on 8 pooled samples it achieves >99% singlet assignment accuracy and consistent doublet detection rates.
- **[Lee 2017]** Lee et al. (2017). NGSCheckMate: software for validating sample identity in next-generation sequencing studies within and across data types. *Nucleic Acids Research*. [doi:10.1093/nar/gkx193](https://doi.org/10.1093/nar/gkx193)  
  NGSCheckMate reliably matches same-subject samples across data types (exome, WGS, RNA-seq, ChIP-seq, targeted, single-cell WGS) using model-based SNP allele-fraction comparison, working at depths as low as >0.5X; recommend running it as a routine QC step, with an alignment-free FASTQ module available for rapid initial checks.
- **[Huang 2019]** Huang et al. (2019). Vireo: Bayesian demultiplexing of pooled single-cell RNA-seq data without genotype reference. *Genome Biology*. [doi:10.1186/s13059-019-1865-2](https://doi.org/10.1186/s13059-019-1865-2)  
  Vireo robustly demultiplexes pooled scRNA-seq using genetic variants even with partial or no genotype reference, performing comparably to full-genotype methods on synthetic mixtures and real data—recommending its use when complete genotype data for pooled samples is unavailable.
- **[Heaton 2020]** Heaton et al. (2020). Souporcell: robust clustering of single-cell RNA-seq data by genotype without reference genotypes. *Nature Methods*. [doi:10.1038/s41592-020-0820-1](https://doi.org/10.1038/s41592-020-0820-1)  
  Souporcell clusters scRNA-seq reads by genetic variants to assign cells to donor of origin without reference genotypes, detecting cross-genotype doublets invisible to transcriptional methods and estimating ambient RNA contamination levels; it demonstrates high accuracy across challenging multiplexed donor-mixing scenarios for clustering, doublet detection, and ambient RNA estimation.
- **[Javed 2020]** Javed et al. (2020). Detecting sample swaps in diverse NGS data types using linkage disequilibrium. *Nature Communications*. [doi:10.1038/s41467-020-17453-5](https://doi.org/10.1038/s41467-020-17453-5)  
  Crosscheck (using linkage-disequilibrium-based fingerprinting) outperforms comparable sample-matching methods and remains effective on sparse or cross-assay data; applied to 8851 ENCODE ChIP-, RNA-, and DNase-seq datasets, it identified and corrected dozens of mislabeled samples/metadata errors, representing ~1% of datasets.
- **[Wang 2022]** Wang et al. (2022). Doppelgänger spotting in biomedical gene expression data. *iScience*. [doi:10.1016/j.isci.2022.104788](https://doi.org/10.1016/j.isci.2022.104788)  
  Doppelgänger effects—chance cross-set sample similarities inflating ML performance estimates—are pervasive across diverse gene expression datasets/diseases; residual batch effects from batch imbalances reduce detection sensitivity, so analysts should run doppelgängerIdentifier-based verification before training to establish realistic performance baselines and judge whether feature selection/ML results are meaningful.
- **[Cardiello 2023]** Cardiello et al. (2023). Evaluation of genetic demultiplexing of single-cell sequencing data from model species. *Life Science Alliance*. [doi:10.26508/lsa.202301979](https://doi.org/10.26508/lsa.202301979)  
  Genotype-based demultiplexing (e.g., using de novo transcriptomes without reference genomes) performs reliably across non-isogenic model organisms from zebrafish to non-human primates, but has species-specific failure modes; guidelines should recommend it for pooled sc-seq study designs to cut costs and improve replicate reproducibility while noting its limitations. In silico pools of C57BL/6 or of DBA/1J mice (inbred) left 99.7% of cells unassigned; the authors report, citing other work, that pooling different strains allows SNP-based demultiplexing (from the full text).
- **[Neavin 2024]** Neavin et al. (2024). Demuxafy: improvement in droplet assignment by integrating multiple single-cell demultiplexing and doublet detection methods. *Genome Biology*. [doi:10.1186/s13059-024-03224-8](https://doi.org/10.1186/s13059-024-03224-8)  
  Demuxafy improves droplet assignment accuracy by combining results from multiple demultiplexing and doublet-detection tools via consensus intersection, outperforming any single method in correctly separating singlets from doublets and assigning cells to the correct donor—though the abstract provides no specific performance thresholds or numeric benchmarks.

## Deconvolution (`DECONVOLUTION_GUIDELINES.md`)

### Benchmarks, methods and interpretation

- **[Newman 2015]** Newman et al. (2015). Robust enumeration of cell subsets from tissue expression profiles. *Nature Methods*. [doi:10.1038/nmeth.3337](https://doi.org/10.1038/nmeth.3337)  
  CIBERSORT, a support vector regression-based deconvolution method, outperformed existing approaches for estimating immune cell subsets from bulk tissue expression data—including fresh, frozen, and fixed samples and solid tumors—showing greater robustness to noise, unknown mixture content, and closely related cell types.
- **[Racle 2017]** Racle et al. (2017). Simultaneous enumeration of cancer and immune cell types from bulk tumor gene expression data. *eLife*. [doi:10.7554/elife.26476](https://doi.org/10.7554/elife.26476)  
  EPIC, validated against flow cytometry, immunohistochemistry, and single-cell RNA-Seq in melanoma and colorectal tumors, improves accuracy over existing methods by incorporating cell-type-specific mRNA content renormalization and accounting for uncharacterized/variable cell populations, enabling absolute (not just relative) cancer and immune cell fraction estimates from bulk tumor expression data.
- **[Monaco 2019]** Monaco et al. (2019). RNA-Seq Signatures Normalized by mRNA Abundance Allow Absolute Deconvolution of Human Immune Cell Types. *Cell Reports*. [doi:10.1016/j.celrep.2019.01.041](https://doi.org/10.1016/j.celrep.2019.01.041)  
  The study profiled 29 PBMC immune cell types by RNA-seq and flow cytometry, derived cell-type-specific/housekeeping gene signatures normalized by mRNA abundance, and benchmarked deconvolution/normalization methods to enable absolute (not just relative) immune cell proportion estimation from bulk transcriptomics, implemented in the ABIS Shiny app.
- **[Newman 2019]** Newman et al. (2019). Determining cell type abundance and expression from bulk tissues with digital cytometry. *Nature Biotechnology*. [doi:10.1038/s41587-019-0114-2](https://doi.org/10.1038/s41587-019-0114-2)  
  CIBERSORTx infers cell-type-specific gene expression from bulk tissue without physical cell isolation by correcting platform-specific technical variation, enabling single-cell RNA-seq references to deconvolve bulk tumor transcriptomes (e.g., melanoma), linking cell-type-specific phenotypic states to driver mutations and immune checkpoint blockade response.
- **[Sturm 2019]** Sturm et al. (2019). Comprehensive evaluation of transcriptome-based cell-type quantification methods for immuno-oncology. *Bioinformatics*. [doi:10.1093/bioinformatics/btz363](https://doi.org/10.1093/bioinformatics/btz363)  
  Computational deconvolution achieves high accuracy for well-defined immune/stromal cell-type signatures but fails for cell types with "fuzzy" signatures; across seven methods benchmarked on nine cell types (~1800 samples), the authors recommend refining cell-population definitions and improving signature specificity rather than endorsing a single universally best tool.
- **[Tsoucas 2019]** Tsoucas et al. (2019). Accurate estimation of cell-type composition from gene expression data. *Nature Communications*. [doi:10.1038/s41467-019-10802-z](https://doi.org/10.1038/s41467-019-10802-z)  
  A novel single-cell RNA-seq-signature-based deconvolution algorithm outperforms existing methods in estimating bulk RNA-seq cell-type composition, particularly for rare cell types, and can detect composition shifts from drug treatments or condition changes—recommended for cost-effective cell-type-specific analysis of perturbation studies.
- **[Wang 2019]** Wang et al. (2019). Bulk tissue cell type deconvolution with multi-subject single-cell expression reference. *Nature Communications*. [doi:10.1038/s41467-018-08023-x](https://doi.org/10.1038/s41467-018-08023-x)  
  MuSiC, which weights genes by cross-subject and cross-cell-type consistency to transfer cell-type-specific expression from scRNA-seq to bulk RNA-seq deconvolution, outperformed existing methods on pancreatic islet and whole kidney data (human, mouse, rat), with particular advantage when distinguishing closely related cell types.
- **[Avila Cobos 2020]** Avila Cobos et al. (2020). Benchmarking of cell type deconvolution pipelines for transcriptomics data. *Nature Communications*. [doi:10.1038/s41467-020-19015-1](https://doi.org/10.1038/s41467-020-19015-1)  
  For cell type deconvolution of bulk transcriptomics data, use linear-scale (non-log) expression and ensure the reference includes all cell types present in the mixture to avoid substantially worse accuracy.
- **[Dong 2020]** Dong et al. (2020). SCDC: bulk gene expression deconvolution by multiple single-cell RNA sequencing references. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbz166](https://doi.org/10.1093/bib/bbz166)  
  SCDC outperforms existing bulk RNA-seq deconvolution methods on both pseudo-bulk and experimentally mixed cell-line benchmarks; its ENSEMBLE approach, combining multiple scRNA-seq references, mitigates cross-study batch effects and yields cell-type proportion estimates more consistent with known experimental designs in pancreatic islet and mammary gland tissue applications.
- **[Jew 2020]** Jew et al. (2020). Accurate estimation of cell composition in bulk expression through robust integration of single-cell information. *Nature Communications*. [doi:10.1038/s41467-020-15816-6](https://doi.org/10.1038/s41467-020-15816-6)  
  Bisque's regression-based, gene-specific transformations outperform existing decomposition methods when technical variation exists between reference (scRNA-seq/snRNA-seq) and bulk RNA-seq data, is computationally efficient for large datasets, and accurately recovers cell-proportion associations even for rare cell types; it also supports a marker-gene-only mode requiring no full reference profile.
- **[Menden 2020]** Menden et al. (2020). Deep learning–based cell composition analysis from tissue expression profiles. *Science Advances*. [doi:10.1126/sciadv.aba2619](https://doi.org/10.1126/sciadv.aba2619)  
  Scaden, a deep neural network trained on single-cell RNA-seq data, outperforms existing deconvolution algorithms in precision and robustness, generalizing across bulk RNA-seq, microarray, human, and mouse tissue data using a single trained network without requiring dataset-specific preprocessing or feature selection.
- **[Patrick 2020]** Patrick et al. (2020). Deconvolving the contributions of cell-type heterogeneity on cortical gene expression. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1008120](https://doi.org/10.1371/journal.pcbi.1008120)  
  Deconvolution algorithms applied to bulk cortical expression, using marker sets from brain single-cell/sorted RNA-seq, produce IHC-validated cell-type proportion estimates (including neuronal subtypes); guidelines should include these estimates as confounders to reduce false Alzheimer's-expression associations and use accurate marker sets to boost cell-type-specific eQTL detection power.
- **[Jin 2021]** Jin & Liu (2021). A benchmark for RNA-seq deconvolution analysis under dynamic testing environments. *Genome Biology*. [doi:10.1186/s13059-021-02290-6](https://doi.org/10.1186/s13059-021-02290-6)  
  The abstract reports a benchmark of 11 deconvolution methods across 1766 conditions, testing sensitivity to simulation model, quantification unit, component number, weight matrix, and unknown content—but does not specify which method performed best or any numeric thresholds, so no concrete method recommendation or failure-mode threshold can be cited from it.
- **[Sosina 2021]** Sosina et al. (2021). Strategies for cellular deconvolution in human brain RNA sequencing data. *F1000Research*. [doi:10.12688/f1000research.50858.1](https://doi.org/10.12688/f1000research.50858.1)  
  Against neuronal fractions estimated from DNA methylation of the same brain region, Houseman, MuSiC, and NNLS gave concordant but biased neuronal fraction estimates (R²=0.51–0.56, RMSE>0.35) with mismatched scRNA-seq references, while CIBERSORT was less biased (RMSE=0.09) but more discordant (R²=0.25); even matched snRNA-seq references did not eliminate bias (MuSiC RMSE=0.17). The authors conclude that many RNA deconvolution algorithms estimate the RNA composition of homogenate tissue (the amount of RNA attributable to each cell type), not its cellular composition (the underlying fraction of cells). (from the abstract)
- **[Chen 2022]** Chen et al. (2022). Deep autoencoder for interpretable tissue-adaptive deconvolution and cell-type-specific gene analysis. *Nature Communications*. [doi:10.1038/s41467-022-34550-9](https://doi.org/10.1038/s41467-022-34550-9)  
  TAPE, a deep autoencoder connecting scRNA-seq and bulk RNA-seq, outperforms existing deconvolution methods overall, achieves comparable cell-type-level accuracy, and is more robust across cell types, faster, and better able to recover biologically meaningful cell-type-specific gene expression from clinical bulk data.
- **[Chu 2022]** Chu et al. (2022). Cell type and gene expression deconvolution with BayesPrism enables Bayesian integrative analysis across bulk and single-cell RNA sequencing in oncology. *Nature Cancer*. [doi:10.1038/s43018-022-00356-3](https://doi.org/10.1038/s43018-022-00356-3)  
  BayesPrism, using patient-derived scRNA-seq priors, outperforms existing deconvolution approaches for inferring cell-type composition and cell-type-specific gene expression from bulk RNA-seq in glioblastoma, head and neck squamous cell carcinoma, and melanoma, enabling refined tumor subtyping after excluding confounding nonmalignant cell contributions and identification of malignant-cell genes correlating with immune/stromal infiltration.
- **[Fan 2022]** Fan et al. (2022). MuSiC2: cell-type deconvolution for multi-condition bulk RNA-seq data. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbac430](https://doi.org/10.1093/bib/bbac430)  
  MuSiC2 (iterative extension of MuSiC) outperforms standard MuSiC deconvolution when bulk RNA-seq samples span multiple clinical conditions not matched to the scRNA-seq reference, yielding more accurate cell-type proportion estimates; validated on human pancreatic islet and retina bulk RNA-seq datasets, recommending its use whenever reference and target disease conditions differ.
- **[Sutton 2022]** Sutton et al. (2022). Comprehensive evaluation of deconvolution methods for human brain gene expression. *Nature Communications*. [doi:10.1038/s41467-022-28655-4](https://doi.org/10.1038/s41467-022-28655-4)  
  Based on the abstract alone, specific thresholds or a single best-performing method/signature are not stated; the paper's citable findings are that deconvolution accuracy for brain tissue depends strongly on biological factors—particularly brain region specificity and in vitro cell culturing effects on cell-type signatures—rather than being tissue-generic, unlike pancreas or heart.
- **[Avila Cobos 2023]** Avila Cobos et al. (2023). Effective methods for bulk RNA-seq deconvolution using scnRNA-seq transcriptomes. *Genome Biology*. [doi:10.1186/s13059-023-03016-6](https://doi.org/10.1186/s13059-023-03016-6)  
  SQUID (combining RNA-seq transformation with dampened weighted least-squares deconvolution) consistently outperformed other methods for estimating cell-type composition from bulk RNA-seq using scRNA-seq/snRNA-seq references; concurrent RNA-seq and scnRNA-seq profiling improves preprocessing and deconvolution accuracy, which proved necessary for detecting outcome-predictive cancer subclones in pediatric AML and neuroblastoma.
- **[Hu 2024]** Hu & Chikina (2024). InstaPrism: an R package for fast implementation of BayesPrism. *Bioinformatics*. [doi:10.1093/bioinformatics/btae440](https://doi.org/10.1093/bioinformatics/btae440)  
  InstaPrism reproduces BayesPrism's cell-type deconvolution results with effectively equivalent accuracy by replacing Gibbs sampling with a derandomized fixed-point algorithm, while offering substantial speed and memory savings, and provides precompiled curated reference sets tailored to multiple cancer types for streamlined deconvolution.
- **[Huuki-Myers 2025]** Huuki-Myers et al. (2025). Benchmark of cellular deconvolution methods using a multi-assay dataset from postmortem human prefrontal cortex. *Genome Biology*. [doi:10.1186/s13059-025-03552-3](https://doi.org/10.1186/s13059-025-03552-3)  
  Bisque and hspe were the most accurate deconvolution methods for estimating cell type proportions from bulk RNA-seq using snRNA-seq reference data, validated against RNAScope/immunofluorescence in human prefrontal cortex; the Mean Ratio marker-gene selection method and benchmark dataset are available via the DeconvoBuddies R/Bioconductor package.
- **[Singh 2026]** Singh et al. (2026). Benchmarking cell-type deconvolution in cross-platform transcriptomic data. *Genome Biology*. [doi:10.1186/s13059-026-04222-8](https://doi.org/10.1186/s13059-026-04222-8)  
  SpatialDecon and cell2location showed the most reliable, consistent deconvolution accuracy across both simulated and real cross-platform transcriptomic datasets, outperforming other tools under varying platform-specific technical biases; method choice should be guided by experimental design (platform type, technological characteristics) rather than applied uniformly across datasets.
- **[Ivich 2025]** Ivich et al. (2025). Missing cell types in single-cell references impact deconvolution of bulk data but are detectable. *Genome Biology*. [doi:10.1186/s13059-025-03506-9](https://doi.org/10.1186/s13059-025-03506-9)  
  Using paired single-cell and single-nucleus RNA-seq references, missing cell types degrade bulk deconvolution performance in proportion to their number and transcriptomic similarity to reference types, yet leave detectable expression footprints in deconvolution residuals that can be recovered with non-negative matrix factorization.
- **[Huang 2025]** Huang et al. (2025). BLEND: probabilistic cellular deconvolution with individualized single-cell reference integration. *Genome Biology*. [doi:10.1186/s13059-025-03765-6](https://doi.org/10.1186/s13059-025-03765-6)  
  BLEND is a hierarchical Bayesian deconvolution method that integrates multiple single-cell references by learning sample-specific mixtures in their convex hull without marker selection or normalization; it outperforms single-reference methods in human brain cortex benchmarks and tracks Alzheimer's disease progression.
- **[Dietrich 2026]** Dietrich et al. (2026). omnideconv: a unifying framework for using and benchmarking single-cell-informed deconvolution of bulk RNA-seq data. *Genome Biology*. [doi:10.1186/s13059-026-03955-w](https://doi.org/10.1186/s13059-026-03955-w)  
  omnideconv provides a unified interface and multi-dataset benchmark for second-generation single-cell-informed deconvolution tools, showing that accuracy, scalability and robustness vary substantially with cell-type similarity, reference composition and dataset origin.
- **[Ba 2026]** Ba et al. (2026). When Less Is Not More: DICEPro Mitigates the Impact of Incomplete Reference Matrices on Cellular Frequency Deconvolution. *bioRxiv*. [doi:10.64898/2026.06.17.732876](https://doi.org/10.64898/2026.06.17.732876)  
  Deconvolution accuracy declines sharply as reference matrices omit abundant cell populations; DICEPro (R package `dicepro`) pairs a supervised deconvolution backend with unsupervised NMF and automated Pareto-frontier hyperparameter selection to jointly estimate known and missing cell populations.
- **[Eder 2026]** Eder et al. (2026). Rectangle: robust and scalable multiscale deconvolution informed by single-cell RNA sequencing data. *bioRxiv*. [doi:10.64898/2026.07.07.736950](https://doi.org/10.64898/2026.07.07.736950)  
  Rectangle is an `scverse` Python framework (`rectanglepy`) combining multiscale coarse-to-fine deconvolution, cell-type mRNA bias correction, and explicit modeling of `Unknown` cellular content not represented in the single-cell reference, achieving high accuracy, resolution, low spillover and scalability across benchmarks.
- **[Fan 2026]** Fan et al. (2026). Discovering reference-missing cell types in bulk transcriptomics. *Bioinformatics*. [doi:10.1093/bioinformatics/btag412](https://doi.org/10.1093/bioinformatics/btag412)  
  DeconX transforms residual-based detection of missing cell types into an automated iterative autoencoder distillation framework that generates pseudo-cells from deconvolution residuals to infer the number, proportions and biologically interpretable expression signatures of cell types absent from matched single-cell references.
- **[Jiang 2026]** Jiang et al. (2026). Incomplete references leave bulk deconvolution targets non-identifiable, but identification has a computable precision price. *bioRxiv*. [doi:10.64898/2026.09.10.750775](https://doi.org/10.64898/2026.09.10.750775)  
  Shows that incomplete-reference bulk deconvolution is an identification problem—not merely an estimation problem—in which observationally equivalent completions and operator histories can flip association signs despite narrow point-estimator uncertainty; provides `fitdrop` for scoring shrinkage, coverage and certification and computing precision frontiers.
- **[Mensching-Buhr 2026]** Mensching-Buhr et al. (2026). Deconomix: an end-to-end framework for cell-type deconvolution of bulk transcriptomics data. *BMC Bioinformatics*. [doi:10.1186/s12859-026-06777-6](https://doi.org/10.1186/s12859-026-06777-6)  
  Deconomix is an open-source Python toolbox and GUI built on Adaptive Digital Tissue Deconvolution that optimizes gene weights, explicitly estimates hidden background contributions (fraction and consensus profile) not accounted for by reference cell types, and infers population-level cell-type-specific expression changes.

## Meta-analysis (`META_ANALYSIS_GUIDELINES.md`)

### General methodology

- **[DerSimonian 1986]** DerSimonian & Laird (1986). Meta-analysis in clinical trials. *Controlled Clinical Trials*. [doi:10.1016/0197-2456(86)90046-2](https://doi.org/10.1016/0197-2456(86)90046-2)  
  Meta-analyses should use a random effects model incorporating between-study heterogeneity, with a simple noniterative procedure for estimating the distribution of treatment effects before pooling trial results.
- **[Egger 1997]** Egger et al. (1997). Bias in meta-analysis detected by a simple, graphical test. *BMJ*. [doi:10.1136/bmj.315.7109.629](https://doi.org/10.1136/bmj.315.7109.629)  
  A simple linear regression test of funnel plot asymmetry (standard normal deviates vs. precision) can detect likely bias in meta-analyses, but results require cautious interpretation when based on few small trials.
- **[Higgins 2002]** Higgins & Thompson (2002). Quantifying heterogeneity in a meta‐analysis. *Statistics in Medicine*. [doi:10.1002/sim.1186](https://doi.org/10.1002/sim.1186)  
  Meta-analyses should report the heterogeneity statistics H and/or I², which quantify the impact of heterogeneity independent of study number and effect metric, rather than relying solely on the heterogeneity test.
- **[Higgins 2003]** Higgins et al. (2003). Measuring inconsistency in meta-analyses. *BMJ*. [doi:10.1136/bmj.327.7414.557](https://doi.org/10.1136/bmj.327.7414.557)  
  Introduces $I^2$: percentage of total variation across studies due to heterogeneity rather than chance.
- **[Viechtbauer 2010]** Viechtbauer (2010). Conducting Meta-Analyses in R with the metafor Package. *Journal of Statistical Software*. [doi:10.18637/jss.v036.i03](https://doi.org/10.18637/jss.v036.i03)  
  metafor: R reference implementation for fixed-, random- and mixed-effects meta-analysis and meta-regression, with REML and Knapp-Hartung options.
- **[Riley 2011]** Riley et al. (2011). Interpretation of random effects meta-analyses. *BMJ*. [doi:10.1136/bmj.d549](https://doi.org/10.1136/bmj.d549)  
  Random-effects results must be interpreted as an average effect; report a prediction interval for the effect in a new setting.
- **[Sterne 2011]** Sterne et al. (2011). Recommendations for examining and interpreting funnel plot asymmetry in meta-analyses of randomised controlled trials. *BMJ*. [doi:10.1136/bmj.d4002](https://doi.org/10.1136/bmj.d4002)  
  Funnel-plot asymmetry tests need at least 10 studies; asymmetry has causes other than publication bias (heterogeneity, chance, small-study effects).
- **[IntHout 2014]** IntHout et al. (2014). The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. *BMC Medical Research Methodology*. [doi:10.1186/1471-2288-14-25](https://doi.org/10.1186/1471-2288-14-25)  
  Meta-analyses using random effects models should apply the Hartung-Knapp-Sidik-Jonkman method rather than DerSimonian-Laird, as it yields more adequate error rates, particularly with few or unequally sized studies.
- **[Röver 2015]** Röver et al. (2015). Hartung-Knapp-Sidik-Jonkman approach and its modification for random-effects meta-analysis with few studies. *BMC Medical Research Methodology*. [doi:10.1186/s12874-015-0091-1](https://doi.org/10.1186/s12874-015-0091-1)  
  When few studies with varying standard errors are meta-analyzed, use the modified Knapp-Hartung (mKH) correction rather than standard HKSJ, as it yields more conservative, nominal-level-accurate confidence intervals.
- **[Veroniki 2015]** Veroniki et al. (2015). Methods to estimate the between‐study variance and its uncertainty in meta‐analysis. *Research Synthesis Methods*. [doi:10.1002/jrsm.1164](https://doi.org/10.1002/jrsm.1164)  
  For estimating between-study variance in meta-analysis, use the Paule-Mandel (or REML for continuous data) estimator with Q-profile or generalised Cochran confidence intervals rather than DerSimonian-Laird.
- **[Langan 2018]** Langan et al. (2018). A comparison of heterogeneity variance estimators in simulated random‐effects meta‐analyses. *Research Synthesis Methods*. [doi:10.1002/jrsm.1316](https://doi.org/10.1002/jrsm.1316)  
  For random-effects meta-analyses, especially with few or unequal-sized studies, use REML for heterogeneity variance estimation and the Hartung-Knapp-Sidik-Jonkman method for robust confidence intervals.
- **[Balduzzi 2019]** Balduzzi et al. (2019). How to perform a meta-analysis with R: a practical tutorial. *Evidence Based Mental Health*. [doi:10.1136/ebmental-2019-300117](https://doi.org/10.1136/ebmental-2019-300117)  
  The R packages meta and metasens enable researchers to perform fixed/random effects meta-analysis, subgroup analysis, forest/funnel plots, and adjust for funnel plot asymmetry and missing-data bias.
- **[Sterne 2019]** Sterne et al. (2019). RoB 2: a revised tool for assessing risk of bias in randomised trials. *BMJ*. [doi:10.1136/bmj.l4898](https://doi.org/10.1136/bmj.l4898)  
  RoB 2: structured tool to assess risk of bias in randomised trials across five domains.
- **[Mathur 2020]** Mathur & VanderWeele (2020). Sensitivity Analysis for Publication Bias in Meta-Analyses. *Journal of the Royal Statistical Society Series C: Applied Statistics*. [doi:10.1111/rssc.12440](https://doi.org/10.1111/rssc.12440)  
  The PublicationBias R package performs sensitivity analyses quantifying how many-fold more likely "significant" results must be published to explain away a meta-analysis's findings, including a worst-case estimate using only non-significant studies.
- **[Nakagawa 2021]** Nakagawa et al. (2021). Methods for testing publication bias in ecological and evolutionary meta‐analyses. *Methods in Ecology and Evolution*. [doi:10.1111/2041-210x.13724](https://doi.org/10.1111/2041-210x.13724)  
  Most publication-bias tests ignore heterogeneity and non-independence among effect sizes; proposes multilevel meta-regression to test small-study and time-lag effects.
- **[Page 2021]** Page et al. (2021). The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. *BMJ*. [doi:10.1136/bmj.n71](https://doi.org/10.1136/bmj.n71)  
  PRISMA 2020: 27-item checklist and flow diagram for reporting systematic reviews and meta-analyses.
- **[Bartoš 2022]** Bartoš et al. (2022). Robust Bayesian meta‐analysis: Model‐averaging across complementary publication bias adjustment methods. *Research Synthesis Methods*. [doi:10.1002/jrsm.1594](https://doi.org/10.1002/jrsm.1594)  
  Robust Bayesian model-averaging across selection models and small-study-effect models for meta-analysis adjusts for publication bias without forcing an all-or-none choice between conflicting correction methods.
- **[Afonso 2023]** Afonso et al. (2023). The Perils of Misinterpreting and Misusing “Publication Bias” in Meta-analyses: An Education Review on Funnel Plot-Based Methods. *Sports Medicine*. [doi:10.1007/s40279-023-01927-9](https://doi.org/10.1007/s40279-023-01927-9)  
  Because funnel-plot methods for detecting publication bias are often underpowered and confounded by heterogeneity, reviews should report "risk of publication bias" and prioritize preventive strategies like pre-registration.
- **[Borenstein 2023]** Borenstein (2023). Avoiding common mistakes in meta‐analysis: Understanding the distinct roles of Q , I ‐squared, tau‐squared, and the prediction interval in reporting heterogeneity. *Research Synthesis Methods*. [doi:10.1002/jrsm.1678](https://doi.org/10.1002/jrsm.1678)  
  Meta-analyses should report the prediction interval—not just Q, p-values, or I²—because only it quantifies the actual range of true effect sizes across populations, revealing whether effects are consistently moderate or highly variable.

### Omics and single-cell meta-analysis

- **[Hong 2006]** Hong et al. (2006). RankProd: a bioconductor package for detecting differentially expressed genes in meta-analysis. *Bioinformatics*. [doi:10.1093/bioinformatics/btl476](https://doi.org/10.1093/bioinformatics/btl476)  
  RankProd is a Bioconductor package that detects differentially expressed genes across multiple microarray studies by extending the rank product method, providing permutation-based P-values and FDR estimates.
- **[Ramasamy 2008]** Ramasamy et al. (2008). Key Issues in Conducting a Meta-Analysis of Gene Expression Microarray Datasets. *PLoS Medicine*. [doi:10.1371/journal.pmed.0050184](https://doi.org/10.1371/journal.pmed.0050184)  
  Practical step-by-step guide for meta-analysis of gene expression datasets: dataset identification, extraction, preprocessing and annotation, method choice, interpretation.
- **[Tseng 2012]** Tseng et al. (2012). Comprehensive literature review and statistical considerations for microarray meta-analysis. *Nucleic Acids Research*. [doi:10.1093/nar/gkr1265](https://doi.org/10.1093/nar/gkr1265)  
  Based on a systematic review of 333 microarray meta-analysis papers, researchers should carefully scrutinize statistical procedures, databases, and software choices, guided by purpose-specific considerations illustrated through a case study.
- **[Rau 2014]** Rau et al. (2014). Differential meta-analysis of RNA-seq data from multiple studies. *BMC Bioinformatics*. [doi:10.1186/1471-2105-15-91](https://doi.org/10.1186/1471-2105-15-91)  
  metaRNASeq implements p-value combination methods for RNA-seq meta-analysis across studies, outperforming a fixed-effect negative binomial GLM when inter-study variability or study numbers are moderate to large.
- **[Sweeney 2016]** Sweeney et al. (2016). Methods to increase reproducibility in differential gene expression via meta-analysis. *Nucleic Acids Research*. [doi:10.1093/nar/gkw797](https://doi.org/10.1093/nar/gkw797)  
  Gene expression meta-analysis reproducibility improves by using more datasets (not just larger sample size), stringent effect-size thresholds with relaxed significance cutoffs, and avoiding unnecessary heterogeneity constraints.
- **[Crow 2018]** Crow et al. (2018). Characterizing the replicability of cell types defined by single cell RNA-sequencing data using MetaNeighbor. *Nature Communications*. [doi:10.1038/s41467-018-03282-0](https://doi.org/10.1038/s41467-018-03282-0)  
  MetaNeighbor quantifies cell-type replicability across scRNA-seq datasets using variably expressed gene sets, enabling identification of robust, high-accuracy replicable cell types and candidate marker genes despite technical and naming inconsistencies.
- **[Wilson 2019]** Wilson (2019). The harmonic mean p -value for combining dependent tests. *Proceedings of the National Academy of Sciences*. [doi:10.1073/pnas.1814092116](https://doi.org/10.1073/pnas.1814092116)  
  The harmonic mean p-value combines dependent tests to control the familywise error rate while improving statistical power, enabling detection of significant hypothesis groups otherwise missed by individual testing.
- **[Toro-Domínguez 2020]** Toro-Domínguez et al. (2020). A survey of gene expression meta-analysis: methods and applications. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbaa019](https://doi.org/10.1093/bib/bbaa019)  
  This survey outlines the key steps, statistical methods, and software tools for gene expression meta-analysis, providing a practical guide for selecting the most appropriate method per application.
- **[Nguyen 2023]** Nguyen et al. (2023). Benchmarking integration of single-cell differential expression. *Nature Communications*. [doi:10.1038/s41467-023-37126-3](https://doi.org/10.1038/s41467-023-37126-3)  
  For single-cell differential expression across batches, use uncorrected data with limmatrend, Wilcoxon test, or fixed effects models, especially for sparse or low-depth data.
- **[Nakatsuka 2025]** Nakatsuka et al. (2025). Improving reproducibility of differentially expressed genes in single-cell transcriptomic studies of neurodegenerative diseases through meta-analysis. *Nature Communications*. [doi:10.1038/s41467-025-62579-z](https://doi.org/10.1038/s41467-025-62579-z)  
  SumRank, a non-parametric meta-analysis method ranking reproducibility of relative differential expression across scRNA-seq datasets, identifies DEGs with higher specificity and sensitivity than dataset-merging or p-value aggregation approaches.

### Public data resources

- **[Lachmann 2018]** Lachmann et al. (2018). Massive mining of publicly available RNA-seq data from human and mouse. *Nature Communications*. [doi:10.1038/s41467-018-03751-6](https://doi.org/10.1038/s41467-018-03751-6)  
  ARCHS4 is a web resource that uniformly aligns and provides public human and mouse RNA-seq data from GEO at gene/transcript levels, with co-expression and functional annotation tools.
- **[Wilks 2021]** Wilks et al. (2021). recount3: summaries and queries for large-scale RNA-seq expression and splicing. *Genome Biology*. [doi:10.1186/s13059-021-02533-6](https://doi.org/10.1186/s13059-021-02533-6)  
  recount3 provides uniformly processed expression and splicing summaries for over 750,000 human and mouse RNA-seq samples, with R/Bioconductor tools enabling direct comparison to locally processed private data via the Monorail pipeline.
- **[CZI 2024]** CZI Cell Science Program (2024). CZ CELLxGENE Discover: a single-cell data platform for scalable exploration, analysis and modeling of aggregated data. *Nucleic Acids Research*. [doi:10.1093/nar/gkae1142](https://doi.org/10.1093/nar/gkae1142)  
  CZ CELLxGENE Discover is a free online platform providing curated, standardized, interoperable single-cell transcriptomic data (93+ million cells) with tools for cross-corpus and meta-analysis at single-cell resolution.

## Practitioner sources

- Tommy Tang, *Chatomics* blog (<https://divingintogeneticsandgenomics.com/>) and repositories
  [RNA-seq-analysis](https://github.com/crazyhottommy/RNA-seq-analysis),
  [scRNAseq-analysis-notes](https://github.com/crazyhottommy/scRNAseq-analysis-notes) and
  [awesome_spatial_omics](https://github.com/crazyhottommy/awesome_spatial_omics). Positions used: batch as a model
  covariate, pseudobulk for multi-sample comparisons, explicit zero counts for abundance, manual checks of log fold
  change and normalization implementations (see `STATISTICS_REFERENCES.md`, Practitioner sources).

## Books and online resources (not verified in this compilation)

- *Single-cell best practices* (scverse community, online book): <https://www.sc-best-practices.org>.
- *Orchestrating Single-Cell Analysis with Bioconductor* (OSCA, online book).
- *Orchestrating Spatially Resolved Transcriptomics Analysis with Bioconductor* (OSTA, online book).
- Higgins J. P. T. et al. (eds.) *Cochrane Handbook for Systematic Reviews of Interventions*, current version (online).
- Borenstein M., Hedges L. V., Higgins J. P. T. & Rothstein H. R. *Introduction to Meta-Analysis*, 2nd ed. (Wiley, 2021).
- Harrer M. et al. *Doing Meta-Analysis with R: A Hands-On Guide* (CRC Press, 2021; free online).

## Microbial profiling of host RNA-seq leftovers (`MICROBIAL_PROFILING_GUIDELINES.md`)

Compiled 2026-12-02. DOIs and bibliographic data checked against Crossref; notes derived from the abstracts (OpenAlex)
or, where no abstract was available, from the title and the citing context. Each note starts with the kind of
evidence: method, benchmark, study, reanalysis, review, commentary, guideline, protocol or retraction. Local
experience cited by the guide (the ALS reprocessing and the notebooks reviewed for it) is described in the guide, not
here.

### Host RNA-seq leftovers, exRNA and tools

- **[Altmäe 2020]** Altmäe et al. (2020). Omission of non-poly(A) viral transcripts from the tissue level atlas of the healthy human virome. *BMC Biology*. [doi:10.1186/s12915-020-00907-z](https://doi.org/10.1186/s12915-020-00907-z)  
  Commentary. The GTEx virome atlas relies on poly(A)-enriched data and therefore misses non-poly(A) viral transcripts.
- **[Ascensión 2025]** Ascensión et al. (2025). A proposed workflow to robustly analyze bacterial transcripts in RNAseq data from extracellular vesicles. *Frontiers in Microbiology*. [doi:10.3389/fmicb.2025.1486661](https://doi.org/10.3389/fmicb.2025.1486661)  
  Method (workflow). Bacterial transcripts in total EV RNA-seq: three-fold host removal, several profilers under several parameter modes, taxpasta, a flag score for genera, in silico and cultured EV controls. Code in NanoNeuro/EV_taxprofiling; Table S4 has parameter errors listed in `MICROBIAL_PROFILING_GUIDELINES.md` §6.
- **[Colajanni 2026]** Colajanni et al. (2026). Benchmarking methods for extracting microbial signal from host-dominated metatranscriptomes. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbag454](https://doi.org/10.1093/bib/bbag454)  
  Benchmark. Microbial signal in host-dominated RNA-seq: assembly-based classification is accurate but needs depth, assembly-free is more robust at low depth with lower precision; a hybrid performs best on simulated data.
- **[Costello 2018]** Costello et al. (2018). Characterization and remediation of sample index swaps by non-redundant dual indexing on massively parallel sequencing platforms. *BMC Genomics*. [doi:10.1186/s12864-018-4703-0](https://doi.org/10.1186/s12864-018-4703-0)  
  Method. Measures sample index swapping on patterned flow cells and shows that non-redundant (unique) dual indexes remove its effect.
- **[Everaert 2019]** Everaert et al. (2019). Performance assessment of total RNA sequencing of human biofluids and extracellular vesicles. *Scientific Reports*. [doi:10.1038/s41598-019-53892-x](https://doi.org/10.1038/s41598-019-53892-x)  
  Study. Total RNA sequencing (SMARTer) of biofluids and their extracellular vesicles from low input volumes recovers many RNA classes.
- **[Freedman 2016]** Freedman et al. (2016). Diverse human extracellular RNAs are widely detected in human plasma. *Nature Communications*. [doi:10.1038/ncomms11106](https://doi.org/10.1038/ncomms11106)  
  Study. Plasma small RNA sequencing of 40 individuals, with targeted validation in 2,763, detects many classes of human extracellular RNA.
- **[Jurado-Rueda 2023]** Jurado-Rueda et al. (2023). Benchmarking of microbiome detection tools on RNA-seq synthetic databases according to diverse conditions. *Bioinformatics Advances*. [doi:10.1093/bioadv/vbad014](https://doi.org/10.1093/bioadv/vbad014)  
  Benchmark. Microbiome detection tools on simulated RNA-seq data; supports Kraken2 for routine profiling, complemented with MetaPhlAn.
- **[Kostic 2011]** Kostic et al. (2011). PathSeq: software to identify or discover microbes by deep sequencing of human tissue. *Nature Biotechnology*. [doi:10.1038/nbt.1868](https://doi.org/10.1038/nbt.1868)  
  Method. PathSeq subtracts host reads and identifies microbes in deep sequencing of human samples.
- **[Kumata 2020]** Kumata et al. (2020). A tissue level atlas of the healthy human virome. *BMC Biology*. [doi:10.1186/s12915-020-00785-5](https://doi.org/10.1186/s12915-020-00785-5)  
  Study. Tissue-level atlas of viruses in GTEx RNA-seq from the unmapped reads of non-diseased tissues.
- **[Laurence 2014]** Laurence et al. (2014). Common Contaminants in Next-Generation Sequencing That Hinder Discovery of Low-Abundance Microbes. *PLoS ONE*. [doi:10.1371/journal.pone.0097876](https://doi.org/10.1371/journal.pone.0097876)  
  Study. Contaminant reads are present in all of 57 sequencing runs of the 1000 Genomes Project; Bradyrhizobium is the most common contaminant genus, also found in genome assemblies.
- **[Liebhoff 2023]** Liebhoff et al. (2023). Pathogen detection in RNA-seq data with Pathonoia. *BMC Bioinformatics*. [doi:10.1186/s12859-023-05144-z](https://doi.org/10.1186/s12859-023-05144-z)  
  Method. Pathonoia detects viruses and bacteria in RNA-seq by aggregating k-mer evidence over all reads of a sample, to reduce false positives.
- **[Lusk 2014]** Lusk (2014). Diverse and Widespread Contamination Evident in the Unmapped Depths of High Throughput Sequencing Data. *PLoS ONE*. [doi:10.1371/journal.pone.0110808](https://doi.org/10.1371/journal.pone.0110808)  
  Survey. Unmapped reads of public high-throughput sequencing data carry diverse and widespread contaminant sequences, a risk for any study of non-host reads.
- **[Mangul 2018]** Mangul et al. (2018). ROP: dumpster diving in RNA-sequencing to find the source of 1 trillion reads across diverse adult human tissues. *Genome Biology*. [doi:10.1186/s13059-018-1403-7](https://doi.org/10.1186/s13059-018-1403-7)  
  Method and survey. ROP accounts for 99.9% of one trillion RNA-seq reads from 2,630 individuals and 54 tissues, assigning unmapped reads to sources that include microbes.
- **[Nieuwenhuis 2020]** Nieuwenhuis et al. (2020). Consistent RNA sequencing contamination in GTEx and other data sets. *Nature Communications*. [doi:10.1038/s41467-020-15821-9](https://doi.org/10.1038/s41467-020-15821-9)  
  Study. Highly expressed, tissue-enriched genes contaminate about 40% of GTEx samples at low level, creating spurious eQTL assignments.
- **[Olarerin-George 2015]** Olarerin-George et al. (2015). Assessing the prevalence of mycoplasma contamination in cell culture via a survey of NCBI's RNA-seq archive. *Nucleic Acids Research*. [doi:10.1093/nar/gkv136](https://doi.org/10.1093/nar/gkv136)  
  Survey. Screening public RNA-seq data for mycoplasma reads shows frequent contamination of cell-culture experiments.
- **[Rozowsky 2019]** Rozowsky et al. (2019). exceRpt: A Comprehensive Analytic Platform for Extracellular RNA Profiling. *Cell Systems*. [doi:10.1016/j.cels.2019.03.004](https://doi.org/10.1016/j.cels.2019.03.004)  
  Method. exceRpt, the exRNA Consortium pipeline for small RNA-seq of extracellular RNA, with a module for exogenous sequences.
- **[Sangiovanni 2019]** Sangiovanni et al. (2019). From trash to treasure: detecting unexpected contamination in unmapped NGS data. *BMC Bioinformatics*. [doi:10.1186/s12859-019-2684-x](https://doi.org/10.1186/s12859-019-2684-x)  
  Method. Pipeline (DecontaMiner) that screens unmapped reads of human sequencing data for bacterial, fungal and viral contamination.
- **[Strong 2014]** Strong et al. (2014). Microbial Contamination in Next Generation Sequencing: Implications for Sequence-Based Analysis of Clinical Samples. *PLoS Pathogens*. [doi:10.1371/journal.ppat.1004437](https://doi.org/10.1371/journal.ppat.1004437)  
  Study. Microbial contaminants are common in next-generation sequencing data and affect sequence-based analysis of clinical samples.
- **[Walker 2018]** Walker et al. (2018). GATK PathSeq: a customizable computational tool for the discovery and identification of microbial sequences in libraries from eukaryotic hosts. *Bioinformatics*. [doi:10.1093/bioinformatics/bty501](https://doi.org/10.1093/bioinformatics/bty501)  
  Method. GATK PathSeq: host subtraction and microbial classification within GATK.
- **[Wang 2012]** Wang et al. (2012). The Complex Exogenous RNA Spectra in Human Plasma: An Interface with Human Gut Biota?. *PLoS ONE*. [doi:10.1371/journal.pone.0051009](https://doi.org/10.1371/journal.pone.0051009)  
  Study. A fraction of circulating plasma RNA comes from exogenous species, including bacteria and fungi, after controls for sequencing error.

### Brain, blood and postmortem tissue

- **[Allnutt 2020]** Allnutt et al. (2020). Human Herpesvirus 6 Detection in Alzheimer’s Disease Cases and Controls across Multiple Cohorts. *Neuron*. [doi:10.1016/j.neuron.2019.12.031](https://doi.org/10.1016/j.neuron.2019.12.031)  
  Study. Re-examination of human herpesvirus 6 in Alzheimer's disease cases and controls across several cohorts.
- **[Alonso 2019]** Alonso et al. (2019). Searching for Bacteria in Neural Tissue From Amyotrophic Lateral Sclerosis. *Frontiers in Neuroscience*. [doi:10.3389/fnins.2019.00171](https://doi.org/10.3389/fnins.2019.00171)  
  Study. Reports bacterial DNA in CNS regions of patients with amyotrophic lateral sclerosis by PCR and sequencing, with immunohistochemistry.
- **[Bedarf 2021]** Bedarf et al. (2021). Much ado about nothing? Off-target amplification can lead to false-positive bacterial brain microbiome detection in healthy and Parkinson’s disease individuals. *Microbiome*. [doi:10.1186/s40168-021-01012-1](https://doi.org/10.1186/s40168-021-01012-1)  
  Study. Off-target amplification of host DNA produced false positive bacterial brain signals; with close scrutiny, no evidence of a brain microbiome in Parkinson's disease.
- **[Branton 2013]** Branton et al. (2013). Brain Microbial Populations in HIV/AIDS: α-Proteobacteria Predominate Independent of Host Immune Status. *PLoS ONE*. [doi:10.1371/journal.pone.0054673](https://doi.org/10.1371/journal.pone.0054673)  
  Study. Deep sequencing of brain white matter RNA from people with HIV/AIDS, other disease controls and surgical resections found bacterial 16S sequences, mostly alpha-proteobacteria, in all specimens.
- **[Javan 2016]** Javan et al. (2016). The Thanatomicrobiome: A Missing Piece of the Microbial Puzzle of Death. *Frontiers in Microbiology*. [doi:10.3389/fmicb.2016.00225](https://doi.org/10.3389/fmicb.2016.00225)  
  Review. The thanatomicrobiome: microbes in internal organs after death.
- **[Link 2021]** Link (2021). Is There a Brain Microbiome?. *Neuroscience Insights*. [doi:10.1177/26331055211018709](https://doi.org/10.1177/26331055211018709)  
  Review. Whether a brain microbiome exists; summarizes conflicting evidence.
- **[Mollerup 2016]** Mollerup et al. (2016). Propionibacterium acnes: Disease-Causing Agent or Common Contaminant? Detection in Diverse Patient Samples by Next-Generation Sequencing. *Journal of Clinical Microbiology*. [doi:10.1128/jcm.02723-15](https://doi.org/10.1128/jcm.02723-15)  
  Study. Propionibacterium acnes (now Cutibacterium acnes) is detected in nearly all sample types by sequencing; contamination must be considered before any clinical association.
- **[Pechal 2018]** Pechal et al. (2018). A large-scale survey of the postmortem human microbiome, and its potential to provide insight into the living health condition. *Scientific Reports*. [doi:10.1038/s41598-018-23989-w](https://doi.org/10.1038/s41598-018-23989-w)  
  Study. Postmortem microbiomes of 188 death cases differ by anatomical site and reflect antemortem health conditions within 24 to 48 hours of death.
- **[Tan 2023]** Tan et al. (2023). No evidence for a common blood microbiome based on a population study of 9,770 healthy humans. *Nature Microbiology*. [doi:10.1038/s41564-023-01350-w](https://doi.org/10.1038/s41564-023-01350-w)  
  Study. In 9,770 healthy individuals, 84% had no microbial species detected in blood and the rest a median of one; no shared core blood microbiome.

### Tumour microbiome debate

- **[Dohlman 2021]** Dohlman et al. (2021). The cancer microbiome atlas: a pan-cancer comparative analysis to distinguish tissue-resident microbiota from contaminants. *Cell Host & Microbe*. [doi:10.1016/j.chom.2020.12.001](https://doi.org/10.1016/j.chom.2020.12.001)  
  Study. The cancer microbiome atlas: pan-cancer analysis distinguishing tissue-resident microbes from contaminants.
- **[Ge 2025]** Ge et al. (2025). Comprehensive analysis of microbial content in whole-genome sequencing samples from The Cancer Genome Atlas project. *Science Translational Medicine*. [doi:10.1126/scitranslmed.ads6335](https://doi.org/10.1126/scitranslmed.ads6335)  
  Reanalysis. All 5,734 TCGA whole-genome datasets: microbial content is far smaller than previously reported; public read-count table released.
- **[Gihawi 2023]** Gihawi et al. (2023). Major data analysis errors invalidate cancer microbiome findings. *mBio*. [doi:10.1128/mbio.01607-23](https://doi.org/10.1128/mbio.01607-23)  
  Reanalysis. Human reads misassigned to microbes and a normalization that created signal invalidate the TCGA cancer-microbiome signatures.
- **[Li 2025]** Li et al. (2025). The new microbiome on the block: challenges and opportunities of using human tumor sequencing data to study microbes. *Nature Methods*. [doi:10.1038/s41592-025-02807-y](https://doi.org/10.1038/s41592-025-02807-y)  
  Review. Challenges and opportunities of studying the tumour microbiome with sequencing data.
- **[Nejman 2020]** Nejman et al. (2020). The human tumor microbiome is composed of tumor type–specific intracellular bacteria. *Science*. [doi:10.1126/science.aay9189](https://doi.org/10.1126/science.aay9189)  
  Study. Tumour microbiome of 1,526 tumours and adjacent tissue across seven cancer types; mostly intracellular bacteria, with 16S sequencing and imaging.
- **[Poore 2020]** Poore et al. (2020). RETRACTED ARTICLE: Microbiome analyses of blood and tissues suggest cancer diagnostic approach. *Nature*. [doi:10.1038/s41586-020-2095-1](https://doi.org/10.1038/s41586-020-2095-1)  
  RETRACTED (see [Poore 2024]). Reported microbial signatures in TCGA blood and tissue sequencing as a cancer diagnostic.
- **[Poore 2024]** Poore et al. (2024). Retraction Note: Microbiome analyses of blood and tissues suggest cancer diagnostic approach. *Nature*. [doi:10.1038/s41586-024-07656-x](https://doi.org/10.1038/s41586-024-07656-x)  
  Retraction note of [Poore 2020].
- **[Sepich-Poore 2024]** Sepich-Poore et al. (2024). Robustness of cancer microbiome signals over a broad range of methodological variation. *Oncogene*. [doi:10.1038/s41388-024-02974-w](https://doi.org/10.1038/s41388-024-02974-w)  
  Reanalysis by the original authors. With extensive host depletion and database cleaning, they report that cancer-type-specific microbial signals persist.

### Low biomass and contaminants

- **[Austin 2023]** Austin et al. (2023). Contamination source modeling with SCRuB improves cancer phenotype prediction from microbiome data. *Nature Biotechnology*. [doi:10.1038/s41587-023-01696-w](https://doi.org/10.1038/s41587-023-01696-w)  
  Method. SCRuB models contamination sources from controls and improves phenotype prediction from microbiome data.
- **[Cao 2021]** Cao et al. (2021). Effects of Rare Microbiome Taxa Filtering on Statistical Analysis. *Frontiers in Microbiology*. [doi:10.3389/fmicb.2020.607325](https://doi.org/10.3389/fmicb.2020.607325)  
  Study. Filtering rare taxa preserves significant taxa and classification ability and complements contaminant removal.
- **[Davis 2018]** Davis et al. (2018). Simple statistical identification and removal of contaminant sequences in marker-gene and metagenomics data. *Microbiome*. [doi:10.1186/s40168-018-0605-2](https://doi.org/10.1186/s40168-018-0605-2)  
  Method. decontam identifies contaminants as taxa more frequent in low-concentration samples or more prevalent in negative controls.
- **[Eisenhofer 2019]** Eisenhofer et al. (2019). Contamination in Low Microbial Biomass Microbiome Studies: Issues and Recommendations. *Trends in Microbiology*. [doi:10.1016/j.tim.2018.11.003](https://doi.org/10.1016/j.tim.2018.11.003)  
  Review. Issues and recommendations for contamination in low microbial biomass studies.
- **[Fierer 2025]** Fierer et al. (2025). Guidelines for preventing and reporting contamination in low-biomass microbiome studies. *Nature Microbiology*. [doi:10.1038/s41564-025-02035-2](https://doi.org/10.1038/s41564-025-02035-2)  
  Guideline. Preventing and reporting contamination in low-biomass microbiome studies.
- **[Karstens 2019]** Karstens et al. (2019). Controlling for Contaminants in Low-Biomass 16S rRNA Gene Sequencing Experiments. *mSystems*. [doi:10.1128/msystems.00290-19](https://doi.org/10.1128/msystems.00290-19)  
  Benchmark. Mock-community dilution series in 16S sequencing; compares contaminant removal by negative-control filtering, abundance filtering, decontam and SourceTracker.
- **[Kennedy 2023]** Kennedy et al. (2023). Questioning the fetal microbiome illustrates pitfalls of low-biomass microbial studies. *Nature*. [doi:10.1038/s41586-022-05546-8](https://doi.org/10.1038/s41586-022-05546-8)  
  Review. Questioning the fetal microbiome illustrates pitfalls of low-biomass studies.
- **[Liu 2022b]** Liu et al. (2022). De novo identification of microbial contaminants in low microbial biomass microbiomes with Squeegee. *Nature Communications*. [doi:10.1038/s41467-022-34409-z](https://doi.org/10.1038/s41467-022-34409-z)  
  Method. Squeegee detects contaminants without negative controls, from taxa shared across distinct sample types processed in the same laboratory.
- **[Martí 2019]** Martí (2019). Recentrifuge: Robust comparative analysis and contamination removal for metagenomics. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1006967](https://doi.org/10.1371/journal.pcbi.1006967)  
  Method. Recentrifuge: comparative analysis and contamination removal using negative controls.
- **[McKnight 2019]** McKnight et al. (2019). microDecon: A highly accurate read‐subtraction tool for the post‐sequencing removal of contamination in metabarcoding studies. *Environmental DNA*. [doi:10.1002/edn3.11](https://doi.org/10.1002/edn3.11)  
  Method. microDecon subtracts contaminant reads using blank samples.
- **[Minich 2019]** Minich et al. (2019). Quantifying and Understanding Well-to-Well Contamination in Microbiome Research. *mSystems*. [doi:10.1128/msystems.00186-19](https://doi.org/10.1128/msystems.00186-19)  
  Study. Well-to-well contamination in microbiome sequencing; plate layout matters.
- **[Mukherjee 2015]** Mukherjee et al. (2015). Large-scale contamination of microbial isolate genomes by Illumina PhiX control. *Standards in Genomic Sciences*. [doi:10.1186/1944-3277-10-18](https://doi.org/10.1186/1944-3277-10-18)  
  Study. Illumina PhiX control sequences contaminate many microbial isolate genome assemblies.
- **[Salter 2014]** Salter et al. (2014). Reagent and laboratory contamination can critically impact sequence-based microbiome analyses. *BMC Biology*. [doi:10.1186/s12915-014-0087-z](https://doi.org/10.1186/s12915-014-0087-z)  
  Study. Reagent and laboratory contamination dominates sequence-based microbiome analyses of low-biomass samples; lists contaminant genera.
- **[Weiss 2014]** Weiss et al. (2014). Tracking down the sources of experimental contamination in microbiome studies. *Genome Biology*. [doi:10.1186/s13059-014-0564-2](https://doi.org/10.1186/s13059-014-0564-2)  
  Commentary on [Salter 2014]: extraction kits and laboratory reagents are major contamination sources for low-biomass microbiome samples.

### Reference databases and host removal

- **[Breitwieser 2019]** Breitwieser et al. (2019). Human contamination in bacterial genomes has created thousands of spurious proteins. *Genome Research*. [doi:10.1101/gr.245373.118](https://doi.org/10.1101/gr.245373.118)  
  Study. Human sequence in bacterial genome assemblies created thousands of spurious proteins in nr and TrEMBL; contaminants are mostly in small contigs of draft genomes.
- **[Constantinides 2023]** Constantinides et al. (2023). Hostile: accurate decontamination of microbial host sequences. *Bioinformatics*. [doi:10.1093/bioinformatics/btad728](https://doi.org/10.1093/bioinformatics/btad728)  
  Method. Hostile removes host reads from short and long reads, removing at least 99.6% of real human reads while retaining at least 99.989% of simulated bacterial reads.
- **[Gao 2025]** Gao et al. (2025). Benchmarking short-read metagenomics tools for removing host contamination. *GigaScience*. [doi:10.1093/gigascience/giaf004](https://doi.org/10.1093/gigascience/giaf004)  
  Benchmark. Host-removal tools for short-read metagenomics; an accurate host reference genome matters for every tool.
- **[Lu 2018]** Lu et al. (2018). Removing contaminants from databases of draft genomes. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1006277](https://doi.org/10.1371/journal.pcbi.1006277)  
  Method. Removing contaminants from databases of draft genomes.
- **[Marcelino 2020]** Marcelino et al. (2020). The use of taxon-specific reference databases compromises metagenomic classification. *BMC Genomics*. [doi:10.1186/s12864-020-6592-2](https://doi.org/10.1186/s12864-020-6592-2)  
  Study. Taxon-specific reference databases compromise classification; databases with all domains of life are recommended.
- **[Nasko 2018]** Nasko et al. (2018). RefSeq database growth influences the accuracy of k-mer-based lowest common ancestor species identification. *Genome Biology*. [doi:10.1186/s13059-018-1554-6](https://doi.org/10.1186/s13059-018-1554-6)  
  Study. RefSeq growth: newer databases classify more reads but fewer at species level with k-mer LCA classifiers.
- **[Steinegger 2020]** Steinegger et al. (2020). Terminating contamination: large-scale search identifies more than 2,000,000 contaminated entries in GenBank. *Genome Biology*. [doi:10.1186/s13059-020-02023-1](https://doi.org/10.1186/s13059-020-02023-1)  
  Study. Conterminator finds more than 2,000,000 contaminated entries in public sequence databases.

### Profilers, benchmarks and parameters

- **[Beber 2023]** Beber et al. (2023). TAXPASTA: TAXonomic Profile Aggregation and STAndardisation. *Journal of Open Source Software*. [doi:10.21105/joss.05627](https://doi.org/10.21105/joss.05627)  
  Method. taxpasta standardizes and aggregates taxonomic profiles of different profilers.
- **[Blanco-Míguez 2023]** Blanco-Míguez et al. (2023). Extending and improving metagenomic taxonomic profiling with uncharacterized species using MetaPhlAn 4. *Nature Biotechnology*. [doi:10.1038/s41587-023-01688-w](https://doi.org/10.1038/s41587-023-01688-w)  
  Method. MetaPhlAn 4: marker-gene profiling including uncharacterized species.
- **[Bradford 2024]** Bradford et al. (2024). Managing false positives during detection of pathogen sequences in shotgun metagenomics datasets. *BMC Bioinformatics*. [doi:10.1186/s12859-024-05952-x](https://doi.org/10.1186/s12859-024-05952-x)  
  Study. With defaults Kraken2 was sensitive but prone to false positives; confirming the taxonomic origin of reads restored specificity.
- **[Breitwieser 2018]** Breitwieser et al. (2018). KrakenUniq: confident and fast metagenomics classification using unique k-mer counts. *Genome Biology*. [doi:10.1186/s13059-018-1568-0](https://doi.org/10.1186/s13059-018-1568-0)  
  Method. KrakenUniq counts unique k-mers per taxon to separate true from spurious assignments.
- **[Buchfink 2021]** Buchfink et al. (2021). Sensitive protein alignments at tree-of-life scale using DIAMOND. *Nature Methods*. [doi:10.1038/s41592-021-01101-x](https://doi.org/10.1038/s41592-021-01101-x)  
  Method. DIAMOND: sensitive protein alignment at tree-of-life scale.
- **[Garrido-Sanz 2022]** Garrido-Sanz et al. (2022). Drastic reduction of false positive species in samples of insects by intersecting the default output of two popular metagenomic classifiers. *PLOS ONE*. [doi:10.1371/journal.pone.0275790](https://doi.org/10.1371/journal.pone.0275790)  
  Study. Intersecting the outputs of several classifiers removed most false positive species; a detection limit of 0.001 reduced them further.
- **[Kim 2016]** Kim et al. (2016). Centrifuge: rapid and sensitive classification of metagenomic sequences. *Genome Research*. [doi:10.1101/gr.210641.116](https://doi.org/10.1101/gr.210641.116)  
  Method. Centrifuge: FM-index classification with compressed genomes.
- **[Liu 2024]** Liu et al. (2024). Impact of database choice and confidence score on the performance of taxonomic classification using Kraken2. *aBIOTECH*. [doi:10.1007/s42994-024-00178-0](https://doi.org/10.1007/s42994-024-00178-0)  
  Benchmark. Database choice and Kraken2 confidence score: a comprehensive database with a moderate score (0.2 or 0.4) improved accuracy.
- **[Lu 2017]** Lu et al. (2017). Bracken: estimating species abundance in metagenomics data. *PeerJ Computer Science*. [doi:10.7717/peerj-cs.104](https://doi.org/10.7717/peerj-cs.104)  
  Method. Bracken re-estimates abundance from Kraken assignments; the database is built for a read length.
- **[Lu 2022]** Lu et al. (2022). Metagenome analysis using the Kraken software suite. *Nature Protocols*. [doi:10.1038/s41596-022-00738-y](https://doi.org/10.1038/s41596-022-00738-y)  
  Protocol. Metagenome analysis with the Kraken software suite.
- **[McIntyre 2017]** McIntyre et al. (2017). Comprehensive benchmarking and ensemble approaches for metagenomic classifiers. *Genome Biology*. [doi:10.1186/s13059-017-1299-7](https://doi.org/10.1186/s13059-017-1299-7)  
  Benchmark. Comprehensive comparison of classifiers with ensembles; pairing tools of different strategies (k-mer, alignment, marker) combines their advantages, and parameters and design reduce false positives.
- **[Menzel 2016]** Menzel et al. (2016). Fast and sensitive taxonomic classification for metagenomics with Kaiju. *Nature Communications*. [doi:10.1038/ncomms11257](https://doi.org/10.1038/ncomms11257)  
  Method. Kaiju: protein-level classification by maximum exact or greedy matches.
- **[Meyer 2022]** Meyer et al. (2022). Critical Assessment of Metagenome Interpretation: the second round of challenges. *Nature Methods*. [doi:10.1038/s41592-022-01431-4](https://doi.org/10.1038/s41592-022-01431-4)  
  Benchmark. CAMI II: second round of metagenome interpretation challenges.
- **[Piro 2020]** Piro et al. (2020). ganon: precise metagenomics classification against large and up-to-date sets of reference sequences. *Bioinformatics*. [doi:10.1093/bioinformatics/btaa458](https://doi.org/10.1093/bioinformatics/btaa458)  
  Method. ganon: classification against large, updatable references with interleaved Bloom filters.
- **[Sczyrba 2017]** Sczyrba et al. (2017). Critical Assessment of Metagenome Interpretation—a benchmark of metagenomics software. *Nature Methods*. [doi:10.1038/nmeth.4458](https://doi.org/10.1038/nmeth.4458)  
  Benchmark. CAMI: first critical assessment of metagenome interpretation software.
- **[Shen 2022]** Shen et al. (2022). KMCP: accurate metagenomic profiling of both prokaryotic and viral populations by pseudo-mapping. *Bioinformatics*. [doi:10.1093/bioinformatics/btac845](https://doi.org/10.1093/bioinformatics/btac845)  
  Method. KMCP: profiling of prokaryotes and viruses with pseudo-mapping.
- **[Stamouli 2023]** Stamouli et al. (2023). nf-core/taxprofiler: highly parallelised and flexible pipeline for metagenomic taxonomic classification and profiling. *bioRxiv*. [doi:10.1101/2023.10.20.563221](https://doi.org/10.1101/2023.10.20.563221)  
  Method (preprint). nf-core/taxprofiler runs several profilers in parallel with standardized outputs.
- **[Wood 2019]** Wood et al. (2019). Improved metagenomic analysis with Kraken 2. *Genome Biology*. [doi:10.1186/s13059-019-1891-0](https://doi.org/10.1186/s13059-019-1891-0)  
  Method. Kraken 2: k-mer classification with minimizers and a confidence score.
- **[Wright 2023]** Wright et al. (2023). From defaults to databases: parameter and database choice dramatically impact the performance of metagenomic taxonomic classification tools. *Microbial Genomics*. [doi:10.1099/mgen.0.000949](https://doi.org/10.1099/mgen.0.000949)  
  Benchmark. Parameter and database choice change classifier performance; defaults should not be used.
- **[Ye 2019]** Ye et al. (2019). Benchmarking Metagenomics Tools for Taxonomic Classification. *Cell*. [doi:10.1016/j.cell.2019.07.010](https://doi.org/10.1016/j.cell.2019.07.010)  
  Benchmark. Metagenomic classification tools compared on accuracy and resources.

### Read simulation and thresholds

- **[Frazee 2015]** Frazee et al. (2015). Polyester : simulating RNA-seq datasets with differential transcript expression. *Bioinformatics*. [doi:10.1093/bioinformatics/btv272](https://doi.org/10.1093/bioinformatics/btv272)  
  Method. Polyester simulates RNA-seq reads from transcripts at chosen abundances.
- **[Fritz 2019]** Fritz et al. (2019). CAMISIM: simulating metagenomes and microbial communities. *Microbiome*. [doi:10.1186/s40168-019-0633-6](https://doi.org/10.1186/s40168-019-0633-6)  
  Method. CAMISIM simulates metagenomes and microbial communities with truth tables.
- **[Gourlé 2018]** Gourlé et al. (2018). Simulating Illumina metagenomic data with InSilicoSeq. *Bioinformatics*. [doi:10.1093/bioinformatics/bty630](https://doi.org/10.1093/bioinformatics/bty630)  
  Method. InSilicoSeq simulates Illumina (meta)genomic reads and can build an error model from real data.
- **[Huang 2011]** Huang et al. (2011). ART: a next-generation sequencing read simulator. *Bioinformatics*. [doi:10.1093/bioinformatics/btr708](https://doi.org/10.1093/bioinformatics/btr708)  
  Method. ART simulates reads with empirical, platform-specific error models; custom profiles are supported.
- **[Milhaven 2022]** Milhaven et al. (2022). Performance evaluation of six popular short-read simulators. *Heredity*. [doi:10.1038/s41437-022-00577-3](https://doi.org/10.1038/s41437-022-00577-3)  
  Benchmark. Six short-read simulators compared on how well they emulate empirical data.
- **[Satopää 2011]** Satopää et al. (2011). Finding a "Kneedle" in a Haystack: Detecting Knee Points in System Behavior. *2011 31st International Conference on Distributed Computing Systems Workshops*. [doi:10.1109/icdcsw.2011.20](https://doi.org/10.1109/icdcsw.2011.20)  
  Method. Kneedle detects knee points of curves from curvature.

### Compositional statistics, differential abundance and machine learning

- **[Anderson 2001]** Anderson (2001). A new method for non‐parametric multivariate analysis of variance. *Austral Ecology*. [doi:10.1111/j.1442-9993.2001.01070.pp.x](https://doi.org/10.1111/j.1442-9993.2001.01070.pp.x)  
  Method. Permutational multivariate analysis of variance (PERMANOVA) on any distance.
- **[Anderson 2005]** Anderson (2005). Distance‐Based Tests for Homogeneity of Multivariate Dispersions. *Biometrics*. [doi:10.1111/j.1541-0420.2005.00440.x](https://doi.org/10.1111/j.1541-0420.2005.00440.x)  
  Method. Distance-based tests for homogeneity of multivariate dispersions (PERMDISP).
- **[Calgaro 2020]** Calgaro et al. (2020). Assessment of statistical methods from single cell, bulk RNA-seq, and metagenomics applied to microbiome data. *Genome Biology*. [doi:10.1186/s13059-020-02104-1](https://doi.org/10.1186/s13059-020-02104-1)  
  Benchmark. Statistical methods from single-cell, bulk RNA-seq and metagenomics applied to microbiome data; no single best method.
- **[Fernandes 2014]** Fernandes et al. (2014). Unifying the analysis of high-throughput sequencing datasets: characterizing RNA-seq, 16S rRNA gene sequencing and selective growth experiments by compositional data analysis. *Microbiome*. [doi:10.1186/2049-2618-2-15](https://doi.org/10.1186/2049-2618-2-15)  
  Method. ALDEx2: compositional analysis with Dirichlet Monte Carlo instances.
- **[Gardner-Lubbe 2021]** Gardner-Lubbe et al. (2021). Comparison of zero replacement strategies for compositional data with large numbers of zeros. *Chemometrics and Intelligent Laboratory Systems*. [doi:10.1016/j.chemolab.2021.104248](https://doi.org/10.1016/j.chemolab.2021.104248)  
  Benchmark. Zero replacement strategies for compositional data with many zeros.
- **[Hawinkel 2017]** Hawinkel et al. (2017). A broken promise: microbiome differential abundance methods do not control the false discovery rate. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbx104](https://doi.org/10.1093/bib/bbx104)  
  Benchmark. Many differential abundance methods show an excess of false discoveries.
- **[Lin 2020]** Lin et al. (2020). Analysis of compositions of microbiomes with bias correction. *Nature Communications*. [doi:10.1038/s41467-020-17041-7](https://doi.org/10.1038/s41467-020-17041-7)  
  Method. ANCOM-BC: differential abundance with bias correction.
- **[Lin 2023]** Lin et al. (2023). Multigroup analysis of compositions of microbiomes with covariate adjustments and repeated measures. *Nature Methods*. [doi:10.1038/s41592-023-02092-7](https://doi.org/10.1038/s41592-023-02092-7)  
  Method. ANCOM-BC2: multigroup analysis with covariates and repeated measures, with sensitivity analysis for pseudocounts.
- **[Ling 2022]** Ling et al. (2022). Batch effects removal for microbiome data via conditional quantile regression. *Nature Communications*. [doi:10.1038/s41467-022-33071-9](https://doi.org/10.1038/s41467-022-33071-9)  
  Method. ConQuR removes batch effects with conditional quantile regression.
- **[Ma 2022]** Ma et al. (2022). Population structure discovery in meta-analyzed microbial communities and inflammatory bowel disease using MMUPHin. *Genome Biology*. [doi:10.1186/s13059-022-02753-4](https://doi.org/10.1186/s13059-022-02753-4)  
  Method. MMUPHin: meta-analysis and batch correction of microbial community profiles.
- **[Mallick 2021]** Mallick et al. (2021). Multivariable association discovery in population-scale meta-omics studies. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1009442](https://doi.org/10.1371/journal.pcbi.1009442)  
  Method. MaAsLin2: multivariable association discovery in meta-omics.
- **[Morton 2019]** Morton et al. (2019). Establishing microbial composition measurement standards with reference frames. *Nature Communications*. [doi:10.1038/s41467-019-10656-5](https://doi.org/10.1038/s41467-019-10656-5)  
  Method. Reference frames: log-ratios between taxa reveal changes without total load.
- **[Nearing 2022]** Nearing et al. (2022). Microbiome differential abundance methods produce different results across 38 datasets. *Nature Communications*. [doi:10.1038/s41467-022-28034-z](https://doi.org/10.1038/s41467-022-28034-z)  
  Benchmark. Differential abundance methods give different results across 38 datasets; ALDEx2 and ANCOM-II are the most consistent; use a consensus.
- **[Pasolli 2016]** Pasolli et al. (2016). Machine Learning Meta-analysis of Large Metagenomic Datasets: Tools and Biological Insights. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1004977](https://doi.org/10.1371/journal.pcbi.1004977)  
  Study. Machine-learning meta-analysis of metagenomic datasets.
- **[Topçuoğlu 2020]** Topçuoğlu et al. (2020). A Framework for Effective Application of Machine Learning to Microbiome-Based Classification Problems. *mBio*. [doi:10.1128/mbio.00434-20](https://doi.org/10.1128/mbio.00434-20)  
  Study. Framework for machine learning on microbiome data; model choice should match the study's goal.
- **[Wang 2019b]** Wang et al. (2019). Managing batch effects in microbiome data. *Briefings in Bioinformatics*. [doi:10.1093/bib/bbz105](https://doi.org/10.1093/bib/bbz105)  
  Review. Managing batch effects in microbiome data.
- **[Weiss 2017]** Weiss et al. (2017). Normalization and microbial differential abundance strategies depend upon data characteristics. *Microbiome*. [doi:10.1186/s40168-017-0237-y](https://doi.org/10.1186/s40168-017-0237-y)  
  Benchmark. Normalization and differential abundance strategies depend on data characteristics.
- **[Zhou 2022b]** Zhou et al. (2022). LinDA: linear models for differential abundance analysis of microbiome compositional data. *Genome Biology*. [doi:10.1186/s13059-022-02655-5](https://doi.org/10.1186/s13059-022-02655-5)  
  Method. LinDA: linear models (including mixed models) for differential abundance of compositional data.

### Clinical metagenomics and reporting

- **[Bharucha 2020]** Bharucha et al. (2020). STROBE-metagenomics: a STROBE extension statement to guide the reporting of metagenomics studies. *The Lancet Infectious Diseases*. [doi:10.1016/s1473-3099(20)30199-7](https://doi.org/10.1016/s1473-3099(20)30199-7)  
  Guideline. STROBE-metagenomics: reporting of metagenomic studies.
- **[Wilson 2019b]** Wilson et al. (2019). Clinical Metagenomic Sequencing for Diagnosis of Meningitis and Encephalitis. *New England Journal of Medicine*. [doi:10.1056/nejmoa1803396](https://doi.org/10.1056/nejmoa1803396)  
  Study. Clinical metagenomic sequencing for meningitis and encephalitis; diagnostic use outside this guide's scope.

## Long-read RNA-seq (`RNASEQ_LONGREAD_GUIDELINES.md`)

Compiled 2026-12-15. DOIs and bibliographic data checked against PubMed; four items not indexed there (Botta 2026,
Evans 2024, Lio 2025, You 2025) against the publisher or Sciety pages. Notes derived from the PubMed abstracts or, for
the commentary without abstract and the four items above, from the title and the citing context. Each note starts with
the kind of evidence: benchmark, review, perspective, commentary, method, tool, pipeline, resource, study or case
report; preprints are marked.

### Benchmarks, reviews and commentary

- **[Botta 2026]** Botta et al. (2026). Benchmarking long-read RNA-seq across modalities, methods, and sequencing depth in iNeurons. *bioRxiv*. [doi:10.64898/2026.04.01.715783](https://doi.org/10.64898/2026.04.01.715783)  
  Benchmark (preprint). Matched bulk and single-cell Illumina, ONT and PacBio Kinnex data from iPSC-derived neurons: PacBio under-detects transcripts below 1.25 kb and ONT those above 5 kb; Isosceles, Miniquant and oarfish balance accuracy and efficiency.
- **[Calvo-Roitberg 2024]** Calvo-Roitberg et al. (2024). Challenges in identifying mRNA transcript starts and ends from long-read sequencing data. *Genome Research*. [doi:10.1101/gr.279559.124](https://doi.org/10.1101/gr.279559.124)  
  Study. Identifying transcript starts and ends from long reads: 5′ truncation and other artefacts make end calls unreliable without orthogonal support.
- **[Chang 2025]** Chang et al. (2025). Using synthetic RNA to benchmark poly(A) length inference from direct RNA sequencing. *GigaScience*. [doi:10.1093/gigascience/giaf098](https://doi.org/10.1093/gigascience/giaf098)  
  Benchmark. Synthetic RNAs with known tails to evaluate poly(A) length inference from ONT direct RNA; tool and Dorado version matter, and short-tail peaks need degradation ruled out.
- **[Chen 2025]** Chen et al. (2025). A systematic benchmark of Nanopore long-read RNA sequencing for transcript-level analysis in human cell lines. *Nature Methods*. [doi:10.1038/s41592-025-02623-4](https://doi.org/10.1038/s41592-025-02623-4)  
  Benchmark (SG-NEx). Seven human cell lines with short-read, ONT direct RNA, direct cDNA, PCR-cDNA and PacBio protocols plus spike-ins; protocol-specific biases in transcript-level quantification, including PCR effects on highly expressed genes.
- **[Dong 2023]** Dong et al. (2023). Benchmarking long-read RNA-sequencing analysis tools using in silico mixtures. *Nature Methods*. [doi:10.1038/s41592-023-02026-3](https://doi.org/10.1038/s41592-023-02026-3)  
  Benchmark. Two lung adenocarcinoma cell lines in triplicate with sequins and in silico mixtures, sequenced deeply on Illumina, ONT and PacBio; compares isoform detection, DTE and DTU workflows against built-in truth.
- **[Ghohabi Esfahani 2026]** Ghohabi Esfahani et al. (2026). Assessment of nanopore RNA modification calling in human cell lines and synthetic systems. *Genome Biology*. [doi:10.1186/s13059-026-04096-w](https://doi.org/10.1186/s13059-026-04096-w)  
  Benchmark. RNA002 against RNA004 direct RNA and Dorado modification calling in human cell lines and synthetic controls; in vitro transcribed controls and coverage and occupancy filters set the false-positive rate.
- **[Hamraoui 2026]** Hamraoui et al. (2026). A systematic benchmark of bioinformatics methods for single-cell and spatial RNA-seq nanopore long reads data. *NAR Genomics and Bioinformatics*. [doi:10.1093/nargab/lqag070](https://doi.org/10.1093/nargab/lqag070)  
  Benchmark. Methods for single-cell and spatial nanopore long reads, scored separately on barcode and UMI detection, demultiplexing, gene quantification and isoform reconstruction.
- **[Jetzinger 2026]** Jetzinger et al. (2026). Handling biological replicates in long-read RNA sequencing data by joining or not joining. *Nature Communications*. [doi:10.1038/s41467-026-77367-6](https://doi.org/10.1038/s41467-026-77367-6)  
  Benchmark. Join & Call (reads pooled before reconstruction) against Call & Join (per-sample models merged) for replicated long-read data; the better strategy depends on the tool and the goal.
- **[Lane 2026]** Lane et al. (2026). Distinct 5' and 3' coverage biases shape transcriptome interpretation in Nanopore direct RNA versus PCR-cDNA sequencing. *BMC Genomics*. [doi:10.1186/s12864-026-13184-x](https://doi.org/10.1186/s12864-026-13184-x)  
  Benchmark. ONT PCR-cDNA against direct RNA with ERCC spike-ins in myeloma cells: distinct 5′ and 3′ coverage biases that change isoform and differential conclusions.
- **[Lio 2025]** Lio et al. (2025). Comprehensive benchmark of differential transcript usage analysis for bulk and single-cell RNA sequencing. *NAR Genomics and Bioinformatics*. [doi:10.1093/nargab/lqaf117](https://doi.org/10.1093/nargab/lqaf117)  
  Benchmark. Differential transcript usage methods for bulk and single-cell data in static and time-course designs, including replicate number and unbalanced cell types.
- **[Liu 2026]** Liu et al. (2026). TUSCO: benchmarking transcriptome reconstruction with endogenous single-isoform controls. *Nature Communications*. [doi:10.1038/s41467-026-72089-1](https://doi.org/10.1038/s41467-026-72089-1)  
  Benchmark resource (TUSCO). Endogenous single-isoform genes as controls for transcriptome reconstruction from long reads, complementing synthetic spike-ins.
- **[Monzó 2025a]** Monzó et al. (2025). Notable challenges posed by long-read sequencing for the study of transcriptional diversity and genome annotation. *Genome Research*. [doi:10.1101/gr.279865.124](https://doi.org/10.1101/gr.279865.124)  
  Perspective. Separating real transcript diversity from technical noise in long reads; replication as the most effective strategy, with detection across replicates largely all-or-nothing.
- **[Monzó 2025b]** Monzó et al. (2025). Transcriptomics in the era of long-read sequencing. *Nature Reviews Genetics*. [doi:10.1038/s41576-025-00828-z](https://doi.org/10.1038/s41576-025-00828-z)  
  Review. Long-read transcriptomics: protocols, controls, depth, tools for discovery, quantification, differential analysis, poly(A), modifications, fusions and single cell, and open challenges.
- **[Paniagua 2026]** Paniagua et al. (2026). Systematic evaluation of transcript normalization methods and quantification pipelines across long-read sequencing platforms. *bioRxiv*. [doi:10.64898/2026.10.10.757893](https://doi.org/10.64898/2026.10.10.757893)  
  Benchmark (preprint). Normalization strategies and quantification pipelines across long-read platforms; length bias depends on the platform, so a short-read normalization does not transfer by default.
- **[Pardo-Palacios 2024a]** Pardo-Palacios et al. (2024). Systematic assessment of long-read RNA-seq methods for transcript identification and quantification. *Nature Methods*. [doi:10.1038/s41592-024-02298-3](https://doi.org/10.1038/s41592-024-02298-3)  
  Benchmark (LRGASP). Longer, more accurate reads gave more accurate transcript models than more depth, depth improved quantification, and reference-based tools did best in well-annotated genomes; replicates and orthogonal data are advised for rare and novel transcripts.
- **[Prawer 2023]** Prawer et al. (2023). Pervasive effects of RNA degradation on Nanopore direct RNA sequencing. *NAR Genomics and Bioinformatics*. [doi:10.1093/nargab/lqad060](https://doi.org/10.1093/nargab/lqad060)  
  Study. RNA degradation affects ONT direct RNA quantification pervasively, biasing towards short and 3′-truncated reads; moderate degradation can be corrected.
- **[Su 2024]** Su et al. (2024). Comprehensive assessment of mRNA isoform detection methods for long-read sequencing data. *Nature Communications*. [doi:10.1038/s41467-024-48117-3](https://doi.org/10.1038/s41467-024-48117-3)  
  Benchmark. Isoform detection methods for long reads on simulated and real data; precision depends on the tool and on the completeness of the annotation, and depth raises sensitivity more than precision.
- **[Wissel 2026]** Wissel et al. (2026). A systematic benchmark of high-accuracy PacBio long-read RNA sequencing for transcript-level quantification. *Genome Biology*. [doi:10.1186/s13059-026-03988-1](https://doi.org/10.1186/s13059-026-03988-1)  
  Benchmark. PacBio Kinnex against Illumina for transcript quantification; concordant once short reads are corrected for inferential variability, with oarfish the most efficient long-read quantifier on these data.
- **[You 2025]** You et al. (2025). Benchmarking long-read RNA-sequencing technologies with LongBench: a cross-platform reference dataset profiling cancer cell lines with bulk and single-cell approaches. *bioRxiv*. [doi:10.1101/2025.09.11.675724](https://doi.org/10.1101/2025.09.11.675724)  
  Benchmark (preprint, LongBench). Eight lung cancer cell lines with spike-ins, bulk, single-cell and single-nucleus data from ONT PCR-cDNA, ONT direct RNA, PacBio Kinnex and Illumina; gene-level results agree across protocols, transcript-level ones much less.
- **[Zhang 2026]** Zhang et al. (2026). A Real-Data-Driven Framework for Evaluating Differential Transcript Usage Methods Across Long-Read Bulk, Single-Cell, and Spatial Transcriptomics. *Advanced Science*. [doi:10.1002/advs.77756](https://doi.org/10.1002/advs.77756)  
  Benchmark. A real-data framework to evaluate DTU methods across long-read bulk, single-cell and spatial data, scoring ranking separately from false discovery control.
- **[Zheng 2026c]** Zheng et al. (2026). The novel transcripts we keep rediscovering. *Nature Biotechnology*. [doi:10.1038/s41587-026-03321-y](https://doi.org/10.1038/s41587-026-03321-y)  
  Commentary. Novelty in long-read studies reflects the reference and its definitions more than the transcript; proposes prioritizing candidates by technical credibility, context-specific prevalence, reproducibility, molecular consequence and phenotype.

### Tools and pipelines

- **[Aguzzoli Heberle 2025]** Aguzzoli Heberle et al. (2025). RNApysoforms: fast rendering interactive visualization of RNA isoform structure and expression in Python. *Bioinformatics Advances*. [doi:10.1093/bioadv/vbaf057](https://doi.org/10.1093/bioadv/vbaf057)  
  Tool (RNApysoforms). Interactive plots of isoform structure and expression in Python.
- **[Chen 2023]** Chen et al. (2023). Context-aware transcript quantification from long-read RNA-seq data with Bambu. *Nature Methods*. [doi:10.1038/s41592-023-01908-w](https://doi.org/10.1038/s41592-023-01908-w)  
  Method (bambu). Machine-learning transcript discovery controlled by a novel discovery rate, for context-specific quantification from long reads.
- **[De Coster 2023]** De Coster & Rademakers (2023). NanoPack2: population-scale evaluation of long-read sequencing data. *Bioinformatics*. [doi:10.1093/bioinformatics/btad311](https://doi.org/10.1093/bioinformatics/btad311)  
  Tool (NanoPack2). Cramino, chopper, kyber and updated NanoPlot and NanoComp for population-scale QC and filtering of long reads.
- **[Gao 2023]** Gao et al. (2023). ESPRESSO: Robust discovery and quantification of transcript isoforms from error-prone long-read RNA-seq data. *Science Advances*. [doi:10.1126/sciadv.abq5072](https://doi.org/10.1126/sciadv.abq5072)  
  Method (ESPRESSO). Discovery and quantification of isoforms from error-prone long reads by correcting splice junctions jointly across reads.
- **[García-Ruiz 2026]** García-Ruiz et al. (2026). ORFannotate: reproducible coding sequence annotation of transcriptome assemblies. *Bioinformatics*. [doi:10.1093/bioinformatics/btag082](https://doi.org/10.1093/bioinformatics/btag082)  
  Tool (ORFannotate). ORF, CDS, UTR, uORF and NMD prediction written back into GTF transcript models.
- **[Gleeson 2022]** Gleeson et al. (2022). Accurate expression quantification from nanopore direct RNA sequencing with NanoCount. *Nucleic Acids Research*. [doi:10.1093/nar/gkab1129](https://doi.org/10.1093/nar/gkab1129)  
  Method (NanoCount). Expectation–maximization quantification for ONT direct RNA, with filters on 3′ end distance, strand and alignment score.
- **[Gustavsson 2022]** Gustavsson et al. (2022). ggtranscript: an R package for the visualization and interpretation of transcript isoforms using ggplot2. *Bioinformatics*. [doi:10.1093/bioinformatics/btac409](https://doi.org/10.1093/bioinformatics/btac409)  
  Tool (ggtranscript). ggplot2 extension to plot transcript structures and their differences.
- **[Kabza 2024]** Kabza et al. (2024). Accurate long-read transcript discovery and quantification at single-cell, pseudo-bulk and bulk resolution with Isosceles. *Nature Communications*. [doi:10.1038/s41467-024-51584-3](https://doi.org/10.1038/s41467-024-51584-3)  
  Method (Isosceles). Isoform detection and quantification from nanopore reads at single-cell, pseudobulk and bulk resolution.
- **[Keil 2025]** Keil et al. (2025). Quality assessment of long read data in multisample lrRNA-seq experiments using SQANTI-reads. *Genome Research*. [doi:10.1101/gr.280021.124](https://doi.org/10.1101/gr.280021.124)  
  Tool (SQANTI-reads). Read-level QC for replicated long-read experiments from SQANTI3 categories and unique junction chains across samples.
- **[Kouam 2026]** Kouam et al. (2026). SALRR: Scalable Analysis of Long-Read RNA-Seq Enables Comprehensive Transcriptome Profiling in Human Brain. *bioRxiv*. [doi:10.64898/2026.08.27.747499](https://doi.org/10.64898/2026.08.27.747499)  
  Pipeline (preprint, SALRR). Automated ONT cDNA library preparation and a Snakemake pipeline from signal to isoform quantification with SIRV calibration and multi-stage QC; 31,607 high-confidence isoforms in 10 postmortem frontal cortices.
- **[Li 2018]** Li (2018). Minimap2: pairwise alignment for nucleotide sequences. *Bioinformatics*. [doi:10.1093/bioinformatics/bty191](https://doi.org/10.1093/bioinformatics/bty191)  
  Method (minimap2). General-purpose aligner for long reads, including spliced alignment of cDNA and direct RNA.
- **[Loving 2025]** Loving et al. (2025). Long-read sequencing transcriptome quantification with lr-kallisto. *PLOS Computational Biology*. [doi:10.1371/journal.pcbi.1013692](https://doi.org/10.1371/journal.pcbi.1013692)  
  Method (lr-kallisto). Pseudoalignment-based quantification of long reads, accurate when read error is low.
- **[Montgomery 2026]** Montgomery et al. (2026). RAPID: a targeted long-read RNA workflow for functional resolution of splicing variants in rare disease. *Genome Medicine*. [doi:10.1186/s13073-026-01754-3](https://doi.org/10.1186/s13073-026-01754-3)  
  Method (RAPID). Targeted long-read RNA workflow from blood to resolve splice variants of uncertain significance in rare disease, with pooled controls and detectability curves.
- **[Pardo-Palacios 2024b]** Pardo-Palacios et al. (2024). SQANTI3: curation of long-read transcriptomes for accurate identification of known and novel isoforms. *Nature Methods*. [doi:10.1038/s41592-024-02229-2](https://doi.org/10.1038/s41592-024-02229-2)  
  Tool (SQANTI3). Quality descriptors, rules and machine-learning filters, and rescue for long-read transcript models, with orthogonal end and junction evidence.
- **[Perdomo 2025]** Perdomo et al. (2025). LongReadSum: A fast and flexible quality control and signal summarization tool for long-read sequencing data. *Computational and Structural Biotechnology Journal*. [doi:10.1016/j.csbj.2025.01.019](https://doi.org/10.1016/j.csbj.2025.01.019)  
  Tool (LongReadSum). QC and signal summaries for POD5, FAST5, basecall summaries, unaligned and aligned BAM and FASTQ.
- **[Prjibelski 2023]** Prjibelski et al. (2023). Accurate isoform discovery with IsoQuant using long reads. *Nature Biotechnology*. [doi:10.1038/s41587-022-01565-y](https://doi.org/10.1038/s41587-022-01565-y)  
  Method (IsoQuant). Intron-graph transcript reconstruction with or without annotation, with fewer false-positive novel transcripts than other tools.
- **[Sethi 2025]** Sethi et al. (2025). PSQAN: a pipeline to prioritize novel and biologically relevant transcripts from long-read RNA sequencing. *Bioinformatics Advances*. [doi:10.1093/bioadv/vbaf293](https://doi.org/10.1093/bioadv/vbaf293)  
  Tool (PSQAN). Prioritization of novel transcripts from long reads with normalized full-length reads, detectability curves and coding categories.
- **[Shinder 2026]** Shinder et al. (2026). StringTie3 improves total RNA-seq assembly by resolving nascent and mature transcripts. *Nature Methods*. [doi:10.1038/s41592-026-03080-3](https://doi.org/10.1038/s41592-026-03080-3)  
  Method (StringTie3). Assembly of total RNA-seq separating nascent and mature transcripts, with long-read poly(A) handling and hybrid long- and short-read assembly.
- **[Tang 2020b]** Tang et al. (2020). Full-length transcript characterization of SF3B1 mutation in chronic lymphocytic leukemia reveals downregulation of retained introns. *Nature Communications*. [doi:10.1038/s41467-020-15171-6](https://doi.org/10.1038/s41467-020-15171-6)  
  Method (FLAIR). Full-length isoform analysis of nanopore cDNA, applied to chronic lymphocytic leukaemia with and without SF3B1 mutation.
- **[You 2023]** You et al. (2023). Identification of cell barcodes from long-read single-cell RNA-seq with BLAZE. *Genome Biology*. [doi:10.1186/s13059-023-02907-y](https://doi.org/10.1186/s13059-023-02907-y)  
  Method (BLAZE). Identification of 10x cell barcodes from nanopore single-cell reads without matched short reads.
- **[Zare Jousheghani 2025]** Zare Jousheghani et al. (2025). Oarfish: enhanced probabilistic modeling leads to improved accuracy in long read transcriptome quantification. *Bioinformatics*. [doi:10.1093/bioinformatics/btaf240](https://doi.org/10.1093/bioinformatics/btaf240)  
  Method (oarfish). Probabilistic long-read transcript quantification that models read coverage, with bootstrap replicates.
- **[Zheng 2026a]** Zheng et al. (2026). IsoMatch enables population-scale transcript integration and reveals reference-dependent isoform novelty. *bioRxiv*. [doi:10.64898/2026.10.09.758114](https://doi.org/10.64898/2026.10.09.758114)  
  Method (preprint, IsoMatch). Merging and reference-based classification of transcript models with explicit structural tolerances and provenance; novelty depends on the reference and the tolerances.
- **[Zheng 2026b]** Zheng et al. (2026). Population-scale interpretation of RNA isoform diversity enabled by Isopedia. *bioRxiv*. [doi:10.64898/2026.03.23.713667](https://doi.org/10.64898/2026.03.23.713667)  
  Resource (preprint, Isopedia). Population index of 1,007 long-read data sets for reference-agnostic isoform annotation; population context reduces apparent novelty.
- **[Zheng 2026d]** Zheng & Sedlazeck (2026). IsoAtlas: visual interpretation of known and novel transcript isoforms using population-scale long-read evidence. *Nucleic Acids Research*. [doi:10.1093/nar/gkag1228](https://doi.org/10.1093/nar/gkag1228)  
  Resource (IsoAtlas). Interactive database of 1,035 human and 414 mouse long-read samples with support tiers, prevalence and human–mouse transcript links.

### Studies and clinical applications

- **[Aguzzoli Heberle 2024]** Aguzzoli Heberle et al. (2024). Mapping medically relevant RNA isoform diversity in the aged human frontal cortex with deep long-read RNA-seq. *Nature Biotechnology*. [doi:10.1038/s41587-024-02245-9](https://doi.org/10.1038/s41587-024-02245-9)  
  Study. Deep ONT PCR-cDNA of 12 aged postmortem frontal cortices, one PromethION flow cell each, with bambu: multi-isoform medically relevant genes, new isoforms, spliced mitochondrial isoforms and isoforms differential in Alzheimer disease.
- **[Evans 2024]** Evans et al. (2024). The diversity of SNCA transcripts in neurons, and its impact on antisense oligonucleotide therapeutics. *bioRxiv*. [doi:10.1101/2024.05.30.596437](https://doi.org/10.1101/2024.05.30.596437)  
  Study (preprint). Targeted long-read RNA of SNCA in iPSC-derived dopaminergic neurons: most expression comes from unannotated transcripts with alternative untranslated regions, which informs antisense oligonucleotide design.
- **[García-Ruiz 2025]** García-Ruiz et al. (2025). Splicing accuracy varies across human introns, tissues, age and disease. *Nature Communications*. [doi:10.1038/s41467-024-55607-x](https://doi.org/10.1038/s41467-024-55607-x)  
  Study. Splicing accuracy in more than 14,000 GTEx samples: mis-splicing varies across introns and tissues and rises with age and in Alzheimer disease.
- **[Glinos 2022]** Glinos et al. (2022). Transcriptome variation in human tissues revealed by long-read sequencing. *Nature*. [doi:10.1038/s41586-022-05035-y](https://doi.org/10.1038/s41586-022-05035-y)  
  Study. ONT long-read RNA-seq of 88 GTEx samples across tissues, describing transcript structure variation and its genetic regulation.
- **[Gustavsson 2024]** Gustavsson et al. (2024). The annotation of GBA1 has been concealed by its protein-coding pseudogene GBAP1. *Science Advances*. [doi:10.1126/sciadv.adk1296](https://doi.org/10.1126/sciadv.adk1296)  
  Study. More than half of the short reads from GBA1 also map to its pseudogene GBAP1; targeted long reads in brain quantified both and found unannotated translated transcripts.
- **[Wade 2026]** Wade et al. (2026). From Uncertainty to Pathogenicity: Resolving a CSF1R Variant of Uncertain Significance Using Long-Read Transcriptomics. *Movement Disorders*. [doi:10.1002/mds.70366](https://doi.org/10.1002/mds.70366)  
  Case report. Targeted long-read RNA of blood showed exon skipping that reclassified a CSF1R splice-region variant from uncertain significance to likely pathogenic.
- **[Xu 2025]** Xu et al. (2025). Long-read RNA-sequencing reveals transcript-specific regulation in human-derived cortical neurons. *Open Biology*. [doi:10.1098/rsob.250200](https://doi.org/10.1098/rsob.250200)  
  Study. Nanopore long reads of fibroblasts, iPSCs and iPSC-derived cortical neurons: transcript diversity and transcript-specific regulation hidden at gene level.
- **[Zhang 2024]** Zhang et al. (2024). CLN3 transcript complexity revealed by long-read RNA sequencing analysis. *BMC Medical Genomics*. [doi:10.1186/s12920-024-02017-z](https://doi.org/10.1186/s12920-024-02017-z)  
  Study. CLN3 transcript complexity in public long-read data, including readthrough transcripts and isoforms predicted to undergo NMD that are translated.
