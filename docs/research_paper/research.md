# LungLab: An Auditable Radiomics Framework for Lung Cancer Subtyping and Recurrence Analysis

Vijey, Ranjjan, Medwin

Abstract - Radiomics projects need reproducible evaluation and clear links between a prediction, its inputs, and its supporting evidence. We present LungLab, a local research framework for lung cancer subtype classification and exploratory classification of source-recorded recurrence. A public NSCLC Radiogenomics feature cohort contains 139 patients, including 111 adenocarcinomas and 28 squamous cell carcinomas. A preserved split assigns 104 patients to development and 35 to testing. The development-selected radiomics logistic model achieves 88.6% test accuracy, 76.8% balanced accuracy, and an area under the receiver operating characteristic curve of 0.852. Its squamous-cell recall is 57.1%. The separately selected clinical recurrence classifier achieves 48.6% test accuracy and 80.0% recurrence recall, with 16 false positives among 25 recorded negatives. A clinical-plus-radiomics candidate reaches 65.7% accuracy but is not selected by the development criterion. The framework combines patient-level split controls, model hashes, input checks, exact linear explanations, and an interactive dashboard. Results remain exploratory because the small test cohort was inspected in previous experiments. Recurrence outputs have no fixed time horizon, and clinical utility is not established.

Index Terms - CT radiomics, lung cancer, subtype classification, recorded recurrence, reproducibility, explainable machine learning.

## I. INTRODUCTION

Quantitative imaging turns a segmented tumour into measurements of intensity, geometry, and texture. Radiomics has been studied as a way to connect imaging phenotypes with tumour characteristics [1]. A practical research system must also show how data were selected, how preprocessing was fitted, and how a displayed score relates to an evaluated endpoint.

LungLab addresses these engineering requirements for known lung tumours. The primary task distinguishes adenocarcinoma (AC) from squamous cell carcinoma (SCC). A second task estimates whether recurrence was recorded in a public clinical dataset. These tasks use different labels, feature requirements, and evaluation criteria.

The system is designed for reproducible experimentation and team review. It is not a screening tool for healthy people, an automatic tumour detector, or a treatment recommender. A subtype output concerns an already identified lesion. A recurrence output concerns a variable-follow-up source label and does not represent a validated one-year or two-year probability.

The contribution is an integrated and auditable research workflow rather than a new learning algorithm. It links frozen feature schemas and patient splits to model bundles, measured results, per-case explanations, and exportable reports. The interface distinguishes observed cohort labels from model predictions and keeps unverified clinical extensions separate from trained classifiers.

## II. RELATED WORK

Radiomics research has shown that quantitative tumour measurements can support imaging-based phenotyping [1]. PyRadiomics provides a reusable extraction system for image-derived features [2]. These tools motivate a modular design in which image preparation, feature extraction, learning, and evaluation remain inspectable.

Selvam et al. studied AC/SCC differentiation in 74 patients, with 46 AC and 28 SCC cases [3]. Their workflow extracted 101 radiomic features, used feature selection and class balancing, and reported 83% accuracy and 0.88 AUC for an MLP. LungLab uses a different public cohort and evaluation history. Its numerical results therefore do not establish superiority over that study.

The present work adds a separate recorded-recurrence experiment and an evidence-oriented interface. These additions broaden the implemented software workflow. They do not establish a new biological marker, a novel estimator, or an independently validated clinical benefit. The paper reports both successful and weak experiments so that these distinctions remain visible.

## III. DATA AND PREDICTION ENDPOINTS

### A. Public feature cohort and provenance

The main experiments use the public NSCLC Radiogenomics collection described by Bakr et al. [4]. The original collection contains 211 subjects. LungLab uses the subset with compatible third-party radiomic features and AC/SCC labels. This produces 139 usable patients; it does not imply that all original subjects have the same imaging, segmentation, or pathology availability.

Feature values come from a pinned release of the ECE475 radiomics project [5]. The release provides 1,682 radiomic measurements, including 101 original-image features and measurements from filtered images. Feature and clinical source hashes, transformation notes, and patient identifiers are retained in provenance files. Raw CT voxels and converted masks for this release were not independently re-audited.

A preserved patient-level split contains 104 development patients and 35 test patients. Table I shows both endpoint distributions. The same patient assignments support the recorded-recurrence experiment. Joining clinical fields does not move a patient between splits. No benign or normal control group is present.

Table I. PATIENT COUNTS IN THE PRESERVED SPLIT
Split | n | AC | SCC | Rec.+ | Rec.-
Development | 104 | 83 | 21 | 27 | 77
Test | 35 | 28 | 7 | 10 | 25
Total | 139 | 111 | 28 | 37 | 102

Rec.+ and Rec.- denote source-recorded recurrence yes and no. They do not denote an event or event-free status at a common time horizon.

### B. Histological subtype endpoint

AC is encoded as class 0 and SCC as class 1. The default rich-feature model uses radiomics only. Age, sex, smoking indicators, pathological stage, treatment, and outcomes are excluded from this model's input view. Other saved clinical and fusion candidates have separate input schemas.

### C. Source-recorded recurrence endpoint

The recurrence target is the source clinical field recorded as yes or no. Labels are joined by unique patient identifiers, and unknown responses are excluded. All 139 patients in the matched analysis cohort have a known binary response, including 37 recorded recurrences. A negative record does not prove that recurrence never occurred or was assessed through a common follow-up date.

The clinical classifier uses 11 encoded inputs: age, sex, pack-years, three smoking-status indicators, pathological T and N categories, tumour grade, lymphovascular invasion, and pleural invasion. These inputs include surgical pathology information. The classifier must therefore be described as a postoperative-profile research model, rather than a purely preoperative CT predictor.

Fig. 1. Evidence flow in LungLab. The patient split is fixed before development. Saved bundles connect inference to schemas, thresholds, hashes, and measured reports. Audit-gated endpoints remain separate from the trained classifiers.

### D. Endpoints that remain audit-gated

A nodal-involvement workflow and a time-to-recurrence competing-risk workflow exist in the software. Their current source audits block fitting. The radiomic CT must be matched to the clinical scan and surgery interval, and recurrence-free surveillance requires independent verification. These workflows are not counted as trained predictive results in this paper.

## IV. LEARNING AND EVALUATION METHODS

### A. Feature handling and extraction consistency

The default subtype pipeline applies median imputation, correlation pruning, a normal-output quantile transform, univariate ANOVA selection, and L2-regularized logistic regression. The final fitted configuration retains 100 features, uses C = 0.1, and applies an SCC decision threshold of 0.55. The correlation-pruning cutoff is 0.95.

All fitted preprocessing steps belong to the training pipeline. Validation rows are transformed with parameters learned from the corresponding training fold. The default source release uses native image spacing, with extraction settings recorded in its log. A newly extracted CT feature vector is not assumed compatible merely because it has matching column names. Image processing and feature definitions require harmonization and verification, as emphasized by IBSI [6].

### B. Development-only subtype selection

The accuracy experiment uses five outer patient folds and three inner patient folds. Inner out-of-fold predictions select hyperparameters and, where enabled, a classification threshold. The threshold grid is 0.35, 0.45, 0.50, 0.55, 0.65, 0.75, and 0.85. Candidate selection prioritizes accuracy, with balanced accuracy and AUC used to resolve ties. The implementation uses scikit-learn pipelines [7].

Candidate families include logistic regression, an RBF support vector machine, linear discriminant analysis, extra trees, CatBoost, and a paper-inspired MLP. The latter combines imputation, standardization, LASSO-based selection, training-fold resampling, and an MLP. It is an implementation benchmark on this cohort, not a reproduction of the original study's dataset or reported performance.

The selected rich logistic model is refitted on the development patients and saved before the current test scoring step. Test patients are excluded from fitting and current selection. However, the same test cohort was inspected in earlier project experiments. This procedural separation does not restore an untouched external validation set.

### C. Recorded-recurrence training protocol

Two prespecified L2 logistic pipelines are fitted with C = 0.1 and a maximum of 3,000 iterations. Both use median imputation and standard scaling. The clinical pipeline uses all 11 clinical inputs. The clinical-plus-CT pipeline starts with 112 inputs: 11 clinical encodings and 101 original radiomic features. It selects 10 features from that combined set within each fit.

Five stratified development folds generate out-of-fold probabilities. Each candidate threshold maximizes development balanced accuracy over 0.10 to 0.60 in steps of 0.01. The model-selection rule minimizes development Brier score, then prefers higher AUC and fewer inputs. The resulting clinical and clinical-plus-CT thresholds are 0.22 and 0.27, respectively.

Model selection is completed before the current test scoring. Threshold-dependent development metrics remain optimistic because the same out-of-fold predictions choose the threshold; there is no extra outer validation loop for recurrence threshold selection. Earlier age/smoking-only recurrence test results were also inspected. These qualifications are retained in the saved experiment protocol.

### D. Probability, discrimination, and error metrics

For a transformed feature vector z, a logistic model computes a fitted score and its associated class probability:

s = b + &Sigma;j wjzj, &nbsp; p = 1 / (1 + exp(-s)). &nbsp; (1)

A positive prediction occurs when p meets the frozen threshold. Accuracy, balanced accuracy (BA), AUC, class recall, confusion counts, and Brier score (BS) describe different properties:

BA = (TPR + TNR) / 2, &nbsp; BS = (1/n)&Sigma;i(pi - yi)2. &nbsp; (2)

Lower BS indicates a smaller mean squared probability error; it alone does not establish calibration. Saved subtype intervals use 1,000 patient bootstrap samples and percentile limits. Resamples missing a class are omitted. Intervals remain descriptive because the cohort is small and previously inspected. Reporting emphasizes sample sizes, selection history, and limitations in the spirit of TRIPOD+AI [8], without claiming checklist compliance.

## V. EXPERIMENTAL RESULTS

### A. Subtype classification

The selected rich logistic model correctly classifies 31 of 35 test patients: accuracy 88.6%, BA 76.8%, and AUC 0.852. Table II compares representative frozen candidates. The majority-only AC baseline has 80.0% accuracy but 50.0% BA and zero SCC recall. Thus, overall accuracy requires class-specific interpretation.

Table II. SUBTYPE TEST RESULTS: 35 PATIENTS
Model | Acc. % | BA % | AUC
Always AC | 80.0 | 50.0 | 0.500
Paper-inspired MLP | 71.4 | 50.0 | 0.673
Original logistic | 80.0 | 55.4 | 0.628
Rich SVM | 88.6 | 76.8 | 0.745
Rich logistic (default) | 88.6 | 76.8 | 0.852

The default model identifies four of seven SCC patients, missing three. It correctly identifies 27 of 28 AC patients. SCC recall is 57.1%, specificity is 96.4%, precision is 80.0%, and F1 is 66.7%. Its Brier score is 0.1144. The saved bootstrap accuracy interval spans 77.1% to 97.1%; the AUC interval spans 0.667 to 1.000.

Fig. 2. ROC curves from saved probabilities for the same 35 test patients. SCC is the positive class. These exploratory curves do not provide independent validation or a comparison against the source paper's patients.

Development outer-fold accuracy is 80.8%, BA is 55.9%, and AUC is 0.705 for the default model. Development SCC recall is only 14.3%. This weaker development balance reinforces the need for larger, independent evaluation and a prospectively justified operating threshold.

### B. Recorded-recurrence classification

The clinical classifier is selected by development Brier score, although the clinical-plus-CT candidate performs better on the inspected test set. Table III keeps both models and the baseline visible. The default model detects eight of ten recorded recurrences but produces 16 false positives. Its 48.6% accuracy is lower than the 71.4% majority-negative reference.

Table III. RECORDED-RECURRENCE TEST RESULTS
Model | Acc. % | BA % | AUC | BS
Prevalence reference | 71.4 | 50.0 | 0.500 | 0.2048
Clinical (default) | 48.6 | 58.0 | 0.592 | 0.1937
Clinical + CT | 65.7 | 61.0 | 0.636 | 0.1797

The prevalence reference assigns the development recurrence fraction (27/104) to every test patient. At a 0.5 threshold it predicts no recorded recurrence for all cases. All models share the 35 test patients.

The clinical-plus-CT model detects five of ten recurrences and produces seven false positives. Clinical development BS is 0.1952, compared with 0.2209 for clinical plus CT and 0.1925 for the out-of-fold prevalence reference. The default learned model therefore does not outperform that development reference on its selection metric. No clinical utility claim follows from these results.

Fig. 3. Default subtype confusion matrix, with actual counts rather than normalized percentages. Rows are recorded labels and columns are predictions. The three missed SCC patients remain visible despite high overall accuracy.

A bagged subtype candidate reaches 91.4% test accuracy but does not replace the default because its development ranking does not improve. This is an additional exploratory observation, not an independently confirmed gain. The source paper's 83% result remains a cross-cohort reference, not a paired baseline.

## VI. SYSTEM IMPLEMENTATION AND AUDIT DESIGN

### A. Saved-model inference and report linkage

The interactive dashboard runs saved model bundles locally. Users choose an experiment and candidate, queue example patients, upload compatible feature tables, or enter a postoperative clinical profile for recurrence. The interface displays actual completed inference calls and measured elapsed times. It does not retrain a model when the experiment picker changes.

A bundle records the task, feature names, labels, decision threshold, patient assignments, and data provenance. Recurrence bundles are checked against saved SHA-256 hashes before trusted loading. The shared registry supports the browser interface, command-line interface, and local API. These entry points use a common prediction path, reducing the chance that the presentation and batch results implement different rules.

### B. Input validation and explicit review flags

Inference checks require unique feature names, a valid binary threshold, finite class probabilities, and the expected class order. Entirely missing rows are rejected. More than 20% missing required measurements also causes rejection. Clinical validation checks plausible numeric ranges, binary encodings, smoking-category consistency, and integer stage categories.

The system can flag probabilities near the decision threshold, low selected-class probabilities, missing inputs, and training-range deviations. Range limits derive from development data. These are software review indicators, not validated safety thresholds or uncertainty intervals. They help an engineer identify a case for inspection without changing the measured performance statistics.

### C. Per-case explanations

For supported logistic pipelines, the explanation module applies frozen preprocessing, follows retained feature names, and calculates each transformed input's contribution to the fitted log-odds score. Adding all contributions to the intercept reconstructs (1). The displayed top contributions retain a separate residual sum so that truncated displays do not imply that omitted features have zero effect.

These quantities are exact for the fitted linear score after transformation. They are associations, not causal effects or SHAP values. Explanations for other estimators may use training-median replacement sensitivity, which is explicitly non-additive and can form unrealistic correlated-feature combinations.

## VII. DISCUSSION

### A. What the integrated system adds

The main contribution is a reviewable path from public feature data to a saved inference result. Patient-level split manifests, provenance, frozen model parameters, and per-case exports allow engineers to inspect which experiment produced a displayed probability. Cohort charts show observed label distributions; prediction panels show fitted model outputs. Keeping these views distinct prevents a descriptive count from being mistaken for predictive performance.

The CT workspace adds image and mask inspection, physical geometry checks, and feature-extraction experiments. A synthetic starter volume demonstrates these controls without generating a cancer claim. Features from a user's CT require a compatible extraction protocol or a newly trained model. The workspace is not evidence that the saved public-feature model has been validated on newly uploaded images.

### B. Accuracy, imbalance, and model selection

The subtype test majority is 28 of 35 patients. A classifier can reach 80% accuracy while never identifying SCC. The selected model improves the observed test balance, but its low development SCC recall remains a concern. Optimizing accuracy can favor the majority class. A future study should prespecify the relative costs of missed SCC and false SCC classifications, then evaluate the resulting threshold on independent patients.

A numerically stronger inspected test result cannot justify switching candidates after selection. For the same reason, the recurrence CT candidate is reported alongside the selected clinical model rather than silently promoted. The clinical recurrence threshold favors recall at a substantial false-positive cost. No treatment or follow-up decision rule was evaluated.

### C. Training-fit stress experiment

A separate didactic experiment fits an unrestricted decision tree on 40 development patients, leaving 64 development patients unused and retaining the same 35 test patients. It reaches 100% training accuracy but only 68.6% test accuracy, with 63.0% BA and 50.0% recurrence recall. The 31.4-percentage-point training/test gap illustrates memorization rather than successful generalization.

This tree does not replace the live logistic default. Its training score must not be presented as test accuracy, recurrence-risk validation, or clinical evidence. Showing the paired scores provides a concrete example of why restricting the dataset to obtain an impressive fit is not a sound model-selection objective.

## VIII. LIMITATIONS AND FUTURE WORK

### A. Statistical and source limitations

The primary analysis has only 35 test patients and seven SCC cases. One additional SCC error would change SCC recall by 14.3 percentage points. The absence of an untouched external cohort limits inference about generalization. Repeated model exploration on the preserved test patients can introduce selection bias even when the latest fitting code excludes those patients.

The feature table has many more candidate measurements than development patients. Pipeline-contained preprocessing reduces direct leakage but cannot remove cohort selection, acquisition, segmentation, or feature-publisher effects. The third-party extraction protocol is not interchangeable with the project's optional standardized extraction settings. A shared schema alone does not prove measurement equivalence.

### B. Clinical endpoint limitations

Binary recorded recurrence combines unequal follow-up lengths and does not model competing death. It cannot establish recurrence-free survival or a cumulative incidence at a fixed horizon. Pathological stage and invasion inputs are not generally available at the preoperative CT decision point. The model's intended use must remain consistent with the availability of those fields.

Nodal labels describe recorded pathological involvement. They do not by themselves identify which nodes are affected, establish distant metastasis, or prove occult spread beyond routine staging. The blocked nodal and time-to-event protocols require evidence about scan identity, surgical timing, and recurrence surveillance before fitting can be interpreted. This manuscript reports no successful prediction result for either blocked endpoint.

### C. Validation and reproducibility priorities

The next study should obtain an independent cohort with a fixed extraction protocol and prospectively defined eligibility, endpoint, and follow-up rules. Threshold selection and probability calibration require separate validation. Recurrence work should distinguish event dates, verified event-free assessments, censoring, and competing death. Site-specific performance and class recall should accompany overall accuracy.

The source code, input checks, and test suite support reproducibility, but they do not substitute for clinical validation. Before submission, the author should complete affiliation and contact details, confirm dataset-use terms, and obtain institution-specific advice on ethics and governance requirements. No new patient recruitment, institutional approval, or consent process is asserted here.

## IX. CONCLUSION

LungLab integrates lung cancer radiomics experiments with patient-level split controls, saved-model inference, input checks, and interpretable reports. The default subtype model achieves 88.6% accuracy and 0.852 AUC on a previously inspected 35-patient test cohort. Its 57.1% SCC recall and weak development balance constrain that result. Recorded-recurrence classification is implemented but performs modestly and has no fixed time horizon. The work establishes an auditable research platform; independent data and verified outcome definitions are required before clinical claims.

### Data and code availability

Code, prepared feature tables, saved models, reports, and the team guide are available in the public project repository [9]. Raw downloads and training caches are excluded. Data provenance identifies the public collection and third-party feature release. The software suite passed 108 tests on 22 October 2026; this verifies tested software behavior, not clinical effectiveness. This manuscript reflects the experiment artifacts inspected on 26 October 2026.

## REFERENCES

[1] H. J. W. L. Aerts et al., "Decoding tumour phenotype by noninvasive imaging using a quantitative radiomics approach," Nature Communications, vol. 5, Art. no. 4006, 2014, doi: 10.1038/ncomms5006.

[2] J. J. M. van Griethuysen et al., "Computational radiomics system to decode the radiographic phenotype," Cancer Research, vol. 77, no. 21, pp. e104-e107, 2017, doi: 10.1158/0008-5472.CAN-17-0339.

[3] M. Selvam et al., "Radiomics for differentiating adenocarcinoma and squamous cell carcinoma in non-small cell lung cancer beyond nodule morphology in chest CT," Scientific Reports, vol. 14, Art. no. 32088, 2024, doi: 10.1038/s41598-024-83786-6.

[4] S. Bakr et al., "A radiogenomic dataset of non-small cell lung cancer," Scientific Data, vol. 5, Art. no. 180202, 2018, doi: 10.1038/sdata.2018.202.

[5] L. Chillrud, C. Duffee, and C. Apostolidis, "ECE475: NSCLC radiomics feature release," GitHub repository, commit 272c1de, 2022. [Online]. Available: github.com/lawrence-chillrud/ece475. Accessed: Oct. 26, 2026.

[6] A. Zwanenburg et al., "The image biomarker standardization initiative: Standardized quantitative radiomics for high-throughput image-based phenotyping," Radiology, vol. 295, no. 2, pp. 328-338, 2020, doi: 10.1148/radiol.2020191145.

[7] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011. [Online]. Available: jmlr.org/papers/v12/pedregosa11a.html.

[8] G. S. Collins et al., "TRIPOD+AI statement: Updated guidance for reporting clinical prediction models that use regression or machine learning methods," BMJ, vol. 385, e078378, 2024, doi: 10.1136/bmj-2023-078378.

[9] Vijey, "LungLab: Lung CT radiomics research framework," GitHub, project snapshot dee59bf, 2026. [Online]. Available: github.com/V1jey04/lunglab. Accessed: Oct. 26, 2026.