"""Build an IEEE-style paper from the project's frozen experiments.

Run with the bundled Python runtime (ReportLab, Pillow, pypdf).
Run make_figures.py with the project environment first.
"""
from pathlib import Path
from html import escape
import json
import re

from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (Paragraph, Spacer, Table, TableStyle, Image, Frame,
                               BaseDocTemplate, PageTemplate, KeepTogether,
                               NextPageTemplate, PageBreak, FrameBreak)
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/pdf"
OUT.mkdir(parents=True, exist_ok=True)
FIG = ROOT / "tmp/pdfs/research_figures"
PDF = OUT / "research.pdf"
W, H = 612, 792
LEFT, BOTTOM, TOP, GAP, CW = 45, 72, 738, 18, 252
TITLE = "LungLab: An Auditable Radiomics Framework<br/>for Lung Cancer Subtyping and Recurrence Analysis"
AUTHORS = "Vijey, Ranjjan, Medwin"

# Embed the manuscript fonts for portable IEEE-style output.
font_dir = Path("/System/Library/Fonts/Supplemental")
for name, filename in [
    ("Times-Roman", "Times New Roman.ttf"),
    ("Times-Bold", "Times New Roman Bold.ttf"),
    ("Times-Italic", "Times New Roman Italic.ttf"),
    ("Times-BoldItalic", "Times New Roman Bold Italic.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(font_dir / filename)))
pdfmetrics.registerFontFamily("Times-Roman", normal="Times-Roman", bold="Times-Bold",
    italic="Times-Italic", boldItalic="Times-BoldItalic")
# ReportLab's drawing renderer initializes a sans-serif graphics font as well.
pdfmetrics.registerFont(TTFont("Helvetica", str(font_dir / "Arial.ttf")))

styles = {
    "body": ParagraphStyle("body", fontName="Times-Roman", fontSize=10, leading=11.2,
        alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=4.5, splitLongWords=True,
        allowWidows=0, allowOrphans=0),
    "abstract": ParagraphStyle("abstract", fontName="Times-Bold", fontSize=9, leading=10.4,
        alignment=TA_JUSTIFY, spaceAfter=7),
    "keywords": ParagraphStyle("keywords", fontName="Times-BoldItalic", fontSize=9,
        leading=10.4, alignment=TA_LEFT, spaceAfter=7),
    "section": ParagraphStyle("section", fontName="Times-Roman", fontSize=10, leading=12,
        alignment=TA_CENTER, spaceBefore=8, spaceAfter=6),
    "sub": ParagraphStyle("sub", fontName="Times-Italic", fontSize=10, leading=11.4,
        spaceBefore=4, spaceAfter=4),
    "caption": ParagraphStyle("caption", fontName="Times-Roman", fontSize=8,
        leading=9.2, alignment=TA_JUSTIFY, spaceBefore=3, spaceAfter=7),
    "tabletitle": ParagraphStyle("tabletitle", fontName="Times-Roman", fontSize=8,
        leading=9.5, alignment=TA_CENTER, spaceBefore=5, spaceAfter=5),
    "cell": ParagraphStyle("cell", fontName="Times-Roman", fontSize=8, leading=9.3),
    "ref": ParagraphStyle("ref", fontName="Times-Roman", fontSize=8, leading=9.0,
        leftIndent=16, firstLineIndent=-16, spaceAfter=4.2, splitLongWords=True),
    "equation": ParagraphStyle("equation", fontName="Times-Italic", fontSize=9.2,
        leading=13, alignment=TA_CENTER, spaceBefore=3, spaceAfter=6),
    "title": ParagraphStyle("title", fontName="Times-Roman", fontSize=24, leading=26.5,
        alignment=TA_CENTER),
}

# Complete manuscript content. Column boundaries make the final layout reproducible.
pages = []
def para(text): return ("p", text)
def sec(text): return ("section", text)
def sub(text): return ("sub", text)

pages.append(([
    ("abstract", "Abstract - Radiomics projects need reproducible evaluation and clear links between a prediction, its inputs, and its supporting evidence. We present LungLab, a local research framework for lung cancer subtype classification and exploratory classification of source-recorded recurrence. A public NSCLC Radiogenomics feature cohort contains 139 patients, including 111 adenocarcinomas and 28 squamous cell carcinomas. A preserved split assigns 104 patients to development and 35 to testing. The development-selected radiomics logistic model achieves 88.6% test accuracy, 76.8% balanced accuracy, and an area under the receiver operating characteristic curve of 0.852. Its squamous-cell recall is 57.1%. The separately selected clinical recurrence classifier achieves 48.6% test accuracy and 80.0% recurrence recall, with 16 false positives among 25 recorded negatives. A clinical-plus-radiomics candidate reaches 65.7% accuracy but is not selected by the development criterion. The framework combines patient-level split controls, model hashes, input checks, exact linear explanations, and an interactive dashboard. Results remain exploratory because the small test cohort was inspected in previous experiments. Recurrence outputs have no fixed time horizon, and clinical utility is not established."),
    ("keywords", "Index Terms - CT radiomics, lung cancer, subtype classification, recorded recurrence, reproducibility, explainable machine learning."),
    sec("I. INTRODUCTION"),
    para("Quantitative imaging turns a segmented tumour into measurements of intensity, geometry, and texture. Radiomics has been studied as a way to connect imaging phenotypes with tumour characteristics [1]. A practical research system must also show how data were selected, how preprocessing was fitted, and how a displayed score relates to an evaluated endpoint."),
    para("LungLab addresses these engineering requirements for known lung tumours. The primary task distinguishes adenocarcinoma (AC) from squamous cell carcinoma (SCC). A second task estimates whether recurrence was recorded in a public clinical dataset. These tasks use different labels, feature requirements, and evaluation criteria."),
], [
    para("The system is designed for reproducible experimentation and team review. It is not a screening tool for healthy people, an automatic tumour detector, or a treatment recommender. A subtype output concerns an already identified lesion. A recurrence output concerns a variable-follow-up source label and does not represent a validated one-year or two-year probability."),
    para("The contribution is an integrated and auditable research workflow rather than a new learning algorithm. It links frozen feature schemas and patient splits to model bundles, measured results, per-case explanations, and exportable reports. The interface distinguishes observed cohort labels from model predictions and keeps unverified clinical extensions separate from trained classifiers."),
    sec("II. RELATED WORK"),
    para("Radiomics research has shown that quantitative tumour measurements can support imaging-based phenotyping [1]. PyRadiomics provides a reusable extraction system for image-derived features [2]. These tools motivate a modular design in which image preparation, feature extraction, learning, and evaluation remain inspectable."),
    para("Selvam et al. studied AC/SCC differentiation in 74 patients, with 46 AC and 28 SCC cases [3]. Their workflow extracted 101 radiomic features, used feature selection and class balancing, and reported 83% accuracy and 0.88 AUC for an MLP. LungLab uses a different public cohort and evaluation history. Its numerical results therefore do not establish superiority over that study."),
    para("The present work adds a separate recorded-recurrence experiment and an evidence-oriented interface. These additions broaden the implemented software workflow. They do not establish a new biological marker, a novel estimator, or an independently validated clinical benefit. The paper reports both successful and weak experiments so that these distinctions remain visible."),
]))

pages.append(([
    sec("III. DATA AND PREDICTION ENDPOINTS"),
    sub("A. Public feature cohort and provenance"),
    para("The main experiments use the public NSCLC Radiogenomics collection described by Bakr et al. [4]. The original collection contains 211 subjects. LungLab uses the subset with compatible third-party radiomic features and AC/SCC labels. This produces 139 usable patients; it does not imply that all original subjects have the same imaging, segmentation, or pathology availability."),
    para("Feature values come from a pinned release of the ECE475 radiomics project [5]. The release provides 1,682 radiomic measurements, including 101 original-image features and measurements from filtered images. Feature and clinical source hashes, transformation notes, and patient identifiers are retained in provenance files. Raw CT voxels and converted masks for this release were not independently re-audited."),
    para("A preserved patient-level split contains 104 development patients and 35 test patients. Table I shows both endpoint distributions. The same patient assignments support the recorded-recurrence experiment. Joining clinical fields does not move a patient between splits. No benign or normal control group is present."),
    ("table", "I", "PATIENT COUNTS IN THE PRESERVED SPLIT", [
        ["Split", "n", "AC", "SCC", "Rec.+", "Rec.-"],
        ["Development", "104", "83", "21", "27", "77"],
        ["Test", "35", "28", "7", "10", "25"],
        ["Total", "139", "111", "28", "37", "102"],
    ], [78,26,30,30,44,44]),
    ("caption", "Rec.+ and Rec.- denote source-recorded recurrence yes and no. They do not denote an event or event-free status at a common time horizon."),
    sub("B. Histological subtype endpoint"),
    para("AC is encoded as class 0 and SCC as class 1. The default rich-feature model uses radiomics only. Age, sex, smoking indicators, pathological stage, treatment, and outcomes are excluded from this model's input view. Other saved clinical and fusion candidates have separate input schemas."),
], [
    sub("C. Source-recorded recurrence endpoint"),
    para("The recurrence target is the source clinical field recorded as yes or no. Labels are joined by unique patient identifiers, and unknown responses are excluded. All 139 patients in the matched analysis cohort have a known binary response, including 37 recorded recurrences. A negative record does not prove that recurrence never occurred or was assessed through a common follow-up date."),
    para("The clinical classifier uses 11 encoded inputs: age, sex, pack-years, three smoking-status indicators, pathological T and N categories, tumour grade, lymphovascular invasion, and pleural invasion. These inputs include surgical pathology information. The classifier must therefore be described as a postoperative-profile research model, rather than a purely preoperative CT predictor."),
    ("architecture",),
    ("caption", "Fig. 1. Evidence flow in LungLab. The patient split is fixed before development. Saved bundles connect inference to schemas, thresholds, hashes, and measured reports. Audit-gated endpoints remain separate from the trained classifiers."),
    sub("D. Endpoints that remain audit-gated"),
    para("A nodal-involvement workflow and a time-to-recurrence competing-risk workflow exist in the software. Their current source audits block fitting. The radiomic CT must be matched to the clinical scan and surgery interval, and recurrence-free surveillance requires independent verification. These workflows are not counted as trained predictive results in this paper."),
]))

pages.append(([
    sec("IV. LEARNING AND EVALUATION METHODS"),
    sub("A. Feature handling and extraction consistency"),
    para("The default subtype pipeline applies median imputation, correlation pruning, a normal-output quantile transform, univariate ANOVA selection, and L2-regularized logistic regression. The final fitted configuration retains 100 features, uses C = 0.1, and applies an SCC decision threshold of 0.55. The correlation-pruning cutoff is 0.95."),
    para("All fitted preprocessing steps belong to the training pipeline. Validation rows are transformed with parameters learned from the corresponding training fold. The default source release uses native image spacing, with extraction settings recorded in its log. A newly extracted CT feature vector is not assumed compatible merely because it has matching column names. Image processing and feature definitions require harmonization and verification, as emphasized by IBSI [6]."),
    sub("B. Development-only subtype selection"),
    para("The accuracy experiment uses five outer patient folds and three inner patient folds. Inner out-of-fold predictions select hyperparameters and, where enabled, a classification threshold. The threshold grid is 0.35, 0.45, 0.50, 0.55, 0.65, 0.75, and 0.85. Candidate selection prioritizes accuracy, with balanced accuracy and AUC used to resolve ties. The implementation uses scikit-learn pipelines [7]."),
    para("Candidate families include logistic regression, an RBF support vector machine, linear discriminant analysis, extra trees, CatBoost, and a paper-inspired MLP. The latter combines imputation, standardization, LASSO-based selection, training-fold resampling, and an MLP. It is an implementation benchmark on this cohort, not a reproduction of the original study's dataset or reported performance."),
    para("The selected rich logistic model is refitted on the development patients and saved before the current test scoring step. Test patients are excluded from fitting and current selection. However, the same test cohort was inspected in earlier project experiments. This procedural separation does not restore an untouched external validation set."),
], [
    sub("C. Recorded-recurrence training protocol"),
    para("Two prespecified L2 logistic pipelines are fitted with C = 0.1 and a maximum of 3,000 iterations. Both use median imputation and standard scaling. The clinical pipeline uses all 11 clinical inputs. The clinical-plus-CT pipeline starts with 112 inputs: 11 clinical encodings and 101 original radiomic features. It selects 10 features from that combined set within each fit."),
    para("Five stratified development folds generate out-of-fold probabilities. Each candidate threshold maximizes development balanced accuracy over 0.10 to 0.60 in steps of 0.01. The model-selection rule minimizes development Brier score, then prefers higher AUC and fewer inputs. The resulting clinical and clinical-plus-CT thresholds are 0.22 and 0.27, respectively."),
    para("Model selection is completed before the current test scoring. Threshold-dependent development metrics remain optimistic because the same out-of-fold predictions choose the threshold; there is no extra outer validation loop for recurrence threshold selection. Earlier age/smoking-only recurrence test results were also inspected. These qualifications are retained in the saved experiment protocol."),
    sub("D. Probability, discrimination, and error metrics"),
    para("For a transformed feature vector z, a logistic model computes a fitted score and its associated class probability:"),
    ("equation", "s = b + &Sigma;<sub>j</sub> w<sub>j</sub>z<sub>j</sub>, &nbsp; p = 1 / (1 + exp(-s)). &nbsp; (1)"),
    para("A positive prediction occurs when p meets the frozen threshold. Accuracy, balanced accuracy (BA), AUC, class recall, confusion counts, and Brier score (BS) describe different properties:"),
    ("equation", "BA = (TPR + TNR) / 2, &nbsp; BS = (1/n)&Sigma;<sub>i</sub>(p<sub>i</sub> - y<sub>i</sub>)<super>2</super>. &nbsp; (2)"),
    para("Lower BS indicates a smaller mean squared probability error; it alone does not establish calibration. Saved subtype intervals use 1,000 patient bootstrap samples and percentile limits. Resamples missing a class are omitted. Intervals remain descriptive because the cohort is small and previously inspected. Reporting emphasizes sample sizes, selection history, and limitations in the spirit of TRIPOD+AI [8], without claiming checklist compliance."),
]))

pages.append(([
    sec("V. EXPERIMENTAL RESULTS"),
    sub("A. Subtype classification"),
    para("The selected rich logistic model correctly classifies 31 of 35 test patients: accuracy 88.6%, BA 76.8%, and AUC 0.852. Table II compares representative frozen candidates. The majority-only AC baseline has 80.0% accuracy but 50.0% BA and zero SCC recall. Thus, overall accuracy requires class-specific interpretation."),
    ("table", "II", "SUBTYPE TEST RESULTS: 35 PATIENTS", [
        ["Model", "Acc. %", "BA %", "AUC"],
        ["Always AC", "80.0", "50.0", "0.500"],
        ["Paper-inspired MLP", "71.4", "50.0", "0.673"],
        ["Original logistic", "80.0", "55.4", "0.628"],
        ["Rich SVM", "88.6", "76.8", "0.745"],
        ["Rich logistic (default)", "88.6", "76.8", "0.852"],
    ], [114,46,46,46]),
    para("The default model identifies four of seven SCC patients, missing three. It correctly identifies 27 of 28 AC patients. SCC recall is 57.1%, specificity is 96.4%, precision is 80.0%, and F1 is 66.7%. Its Brier score is 0.1144. The saved bootstrap accuracy interval spans 77.1% to 97.1%; the AUC interval spans 0.667 to 1.000."),
    ("figure", "subtype_roc.png", 184),
    ("caption", "Fig. 2. ROC curves from saved probabilities for the same 35 test patients. SCC is the positive class. These exploratory curves do not provide independent validation or a comparison against the source paper's patients."),
    para("Development outer-fold accuracy is 80.8%, BA is 55.9%, and AUC is 0.705 for the default model. Development SCC recall is only 14.3%. This weaker development balance reinforces the need for larger, independent evaluation and a prospectively justified operating threshold."),
], [
    sub("B. Recorded-recurrence classification"),
    para("The clinical classifier is selected by development Brier score, although the clinical-plus-CT candidate performs better on the inspected test set. Table III keeps both models and the baseline visible. The default model detects eight of ten recorded recurrences but produces 16 false positives. Its 48.6% accuracy is lower than the 71.4% majority-negative reference."),
    ("table", "III", "RECORDED-RECURRENCE TEST RESULTS", [
        ["Model", "Acc. %", "BA %", "AUC", "BS"],
        ["Prevalence reference", "71.4", "50.0", "0.500", "0.2048"],
        ["Clinical (default)", "48.6", "58.0", "0.592", "0.1937"],
        ["Clinical + CT", "65.7", "61.0", "0.636", "0.1797"],
    ], [92,40,40,39,41]),
    ("caption", "The prevalence reference assigns the development recurrence fraction (27/104) to every test patient. At a 0.5 threshold it predicts no recorded recurrence for all cases. All models share the 35 test patients."),
    para("The clinical-plus-CT model detects five of ten recurrences and produces seven false positives. Clinical development BS is 0.1952, compared with 0.2209 for clinical plus CT and 0.1925 for the out-of-fold prevalence reference. The default learned model therefore does not outperform that development reference on its selection metric. No clinical utility claim follows from these results."),
    ("figure", "subtype_confusion.png", 174),
    ("caption", "Fig. 3. Default subtype confusion matrix, with actual counts rather than normalized percentages. Rows are recorded labels and columns are predictions. The three missed SCC patients remain visible despite high overall accuracy."),
    para("A bagged subtype candidate reaches 91.4% test accuracy but does not replace the default because its development ranking does not improve. This is an additional exploratory observation, not an independently confirmed gain. The source paper's 83% result remains a cross-cohort reference, not a paired baseline."),
]))

pages.append(([
    sec("VI. SYSTEM IMPLEMENTATION AND AUDIT DESIGN"),
    sub("A. Saved-model inference and report linkage"),
    para("The interactive dashboard runs saved model bundles locally. Users choose an experiment and candidate, queue example patients, upload compatible feature tables, or enter a postoperative clinical profile for recurrence. The interface displays actual completed inference calls and measured elapsed times. It does not retrain a model when the experiment picker changes."),
    para("A bundle records the task, feature names, labels, decision threshold, patient assignments, and data provenance. Recurrence bundles are checked against saved SHA-256 hashes before trusted loading. The shared registry supports the browser interface, command-line interface, and local API. These entry points use a common prediction path, reducing the chance that the presentation and batch results implement different rules."),
    sub("B. Input validation and explicit review flags"),
    para("Inference checks require unique feature names, a valid binary threshold, finite class probabilities, and the expected class order. Entirely missing rows are rejected. More than 20% missing required measurements also causes rejection. Clinical validation checks plausible numeric ranges, binary encodings, smoking-category consistency, and integer stage categories."),
    para("The system can flag probabilities near the decision threshold, low selected-class probabilities, missing inputs, and training-range deviations. Range limits derive from development data. These are software review indicators, not validated safety thresholds or uncertainty intervals. They help an engineer identify a case for inspection without changing the measured performance statistics."),
    sub("C. Per-case explanations"),
    para("For supported logistic pipelines, the explanation module applies frozen preprocessing, follows retained feature names, and calculates each transformed input's contribution to the fitted log-odds score. Adding all contributions to the intercept reconstructs (1). The displayed top contributions retain a separate residual sum so that truncated displays do not imply that omitted features have zero effect."),
    para("These quantities are exact for the fitted linear score after transformation. They are associations, not causal effects or SHAP values. Explanations for other estimators may use training-median replacement sensitivity, which is explicitly non-additive and can form unrealistic correlated-feature combinations."),
], [
    sec("VII. DISCUSSION"),
    sub("A. What the integrated system adds"),
    para("The main contribution is a reviewable path from public feature data to a saved inference result. Patient-level split manifests, provenance, frozen model parameters, and per-case exports allow engineers to inspect which experiment produced a displayed probability. Cohort charts show observed label distributions; prediction panels show fitted model outputs. Keeping these views distinct prevents a descriptive count from being mistaken for predictive performance."),
    para("The CT workspace adds image and mask inspection, physical geometry checks, and feature-extraction experiments. A synthetic starter volume demonstrates these controls without generating a cancer claim. Features from a user's CT require a compatible extraction protocol or a newly trained model. The workspace is not evidence that the saved public-feature model has been validated on newly uploaded images."),
    sub("B. Accuracy, imbalance, and model selection"),
    para("The subtype test majority is 28 of 35 patients. A classifier can reach 80% accuracy while never identifying SCC. The selected model improves the observed test balance, but its low development SCC recall remains a concern. Optimizing accuracy can favor the majority class. A future study should prespecify the relative costs of missed SCC and false SCC classifications, then evaluate the resulting threshold on independent patients."),
    para("A numerically stronger inspected test result cannot justify switching candidates after selection. For the same reason, the recurrence CT candidate is reported alongside the selected clinical model rather than silently promoted. The clinical recurrence threshold favors recall at a substantial false-positive cost. No treatment or follow-up decision rule was evaluated."),
    sub("C. Training-fit stress experiment"),
    para("A separate didactic experiment fits an unrestricted decision tree on 40 development patients, leaving 64 development patients unused and retaining the same 35 test patients. It reaches 100% training accuracy but only 68.6% test accuracy, with 63.0% BA and 50.0% recurrence recall. The 31.4-percentage-point training/test gap illustrates memorization rather than successful generalization."),
    para("This tree does not replace the live logistic default. Its training score must not be presented as test accuracy, recurrence-risk validation, or clinical evidence. Showing the paired scores provides a concrete example of why restricting the dataset to obtain an impressive fit is not a sound model-selection objective."),
]))

pages.append(([
    sec("VIII. LIMITATIONS AND FUTURE WORK"),
    sub("A. Statistical and source limitations"),
    para("The primary analysis has only 35 test patients and seven SCC cases. One additional SCC error would change SCC recall by 14.3 percentage points. The absence of an untouched external cohort limits inference about generalization. Repeated model exploration on the preserved test patients can introduce selection bias even when the latest fitting code excludes those patients."),
    para("The feature table has many more candidate measurements than development patients. Pipeline-contained preprocessing reduces direct leakage but cannot remove cohort selection, acquisition, segmentation, or feature-publisher effects. The third-party extraction protocol is not interchangeable with the project's optional standardized extraction settings. A shared schema alone does not prove measurement equivalence."),
    sub("B. Clinical endpoint limitations"),
    para("Binary recorded recurrence combines unequal follow-up lengths and does not model competing death. It cannot establish recurrence-free survival or a cumulative incidence at a fixed horizon. Pathological stage and invasion inputs are not generally available at the preoperative CT decision point. The model's intended use must remain consistent with the availability of those fields."),
    para("Nodal labels describe recorded pathological involvement. They do not by themselves identify which nodes are affected, establish distant metastasis, or prove occult spread beyond routine staging. The blocked nodal and time-to-event protocols require evidence about scan identity, surgical timing, and recurrence surveillance before fitting can be interpreted. This manuscript reports no successful prediction result for either blocked endpoint."),
    sub("C. Validation and reproducibility priorities"),
    para("The next study should obtain an independent cohort with a fixed extraction protocol and prospectively defined eligibility, endpoint, and follow-up rules. Threshold selection and probability calibration require separate validation. Recurrence work should distinguish event dates, verified event-free assessments, censoring, and competing death. Site-specific performance and class recall should accompany overall accuracy."),
    para("The source code, input checks, and test suite support reproducibility, but they do not substitute for clinical validation. Before submission, the author should complete affiliation and contact details, confirm dataset-use terms, and obtain institution-specific advice on ethics and governance requirements. No new patient recruitment, institutional approval, or consent process is asserted here."),
], [
    sec("IX. CONCLUSION"),
    para("LungLab integrates lung cancer radiomics experiments with patient-level split controls, saved-model inference, input checks, and interpretable reports. The default subtype model achieves 88.6% accuracy and 0.852 AUC on a previously inspected 35-patient test cohort. Its 57.1% SCC recall and weak development balance constrain that result. Recorded-recurrence classification is implemented but performs modestly and has no fixed time horizon. The work establishes an auditable research platform; independent data and verified outcome definitions are required before clinical claims."),
    sub("Data and code availability"),
    para("Code, prepared feature tables, saved models, reports, and the team guide are available in the public project repository [9]. Raw downloads and training caches are excluded. Data provenance identifies the public collection and third-party feature release. The software suite passed 108 tests on 22 October 2026; this verifies tested software behavior, not clinical effectiveness. This manuscript reflects the experiment artifacts inspected on 26 October 2026."),
    sec("REFERENCES"),
    ("ref", '[1] H. J. W. L. Aerts et al., "Decoding tumour phenotype by noninvasive imaging using a quantitative radiomics approach," <i>Nature Communications</i>, vol. 5, Art. no. 4006, 2014, doi: <link href="https://doi.org/10.1038/ncomms5006">10.1038/ncomms5006</link>.'),
    ("ref", '[2] J. J. M. van Griethuysen et al., "Computational radiomics system to decode the radiographic phenotype," <i>Cancer Research</i>, vol. 77, no. 21, pp. e104-e107, 2017, doi: <link href="https://doi.org/10.1158/0008-5472.CAN-17-0339">10.1158/0008-5472.CAN-17-0339</link>.'),
    ("ref", '[3] M. Selvam et al., "Radiomics for differentiating adenocarcinoma and squamous cell carcinoma in non-small cell lung cancer beyond nodule morphology in chest CT," <i>Scientific Reports</i>, vol. 14, Art. no. 32088, 2024, doi: <link href="https://doi.org/10.1038/s41598-024-83786-6">10.1038/s41598-024-83786-6</link>.'),
    ("ref", '[4] S. Bakr et al., "A radiogenomic dataset of non-small cell lung cancer," <i>Scientific Data</i>, vol. 5, Art. no. 180202, 2018, doi: <link href="https://doi.org/10.1038/sdata.2018.202">10.1038/sdata.2018.202</link>.'),
    ("ref", '[5] L. Chillrud, C. Duffee, and C. Apostolidis, "ECE475: NSCLC radiomics feature release," GitHub repository, commit 272c1de, 2022. [Online]. Available: <link href="https://github.com/lawrence-chillrud/ece475/tree/272c1de21a1e8831e3505733b9d673cfe1e14d29">github.com/lawrence-chillrud/ece475</link>. Accessed: Oct. 26, 2026.'),
    ("ref", '[6] A. Zwanenburg et al., "The image biomarker standardization initiative: Standardized quantitative radiomics for high-throughput image-based phenotyping," <i>Radiology</i>, vol. 295, no. 2, pp. 328-338, 2020, doi: <link href="https://doi.org/10.1148/radiol.2020191145">10.1148/radiol.2020191145</link>.'),
    ("ref", '[7] F. Pedregosa et al., "Scikit-learn: Machine learning in Python," <i>Journal of Machine Learning Research</i>, vol. 12, pp. 2825-2830, 2011. [Online]. Available: <link href="https://jmlr.org/papers/v12/pedregosa11a.html">jmlr.org/papers/v12/pedregosa11a.html</link>.'),
    ("ref", '[8] G. S. Collins et al., "TRIPOD+AI statement: Updated guidance for reporting clinical prediction models that use regression or machine learning methods," <i>BMJ</i>, vol. 385, e078378, 2024, doi: <link href="https://doi.org/10.1136/bmj-2023-078378">10.1136/bmj-2023-078378</link>.'),
    ("ref", '[9] Vijey, "LungLab: Lung CT radiomics research framework," GitHub, project snapshot dee59bf, 2026. [Online]. Available: <link href="https://github.com/V1jey04/lunglab">github.com/V1jey04/lunglab</link>. Accessed: Oct. 26, 2026.'),
]))

def architecture():
    d = Drawing(CW, 205)
    for y, text, detail in [
        (174, "PUBLIC FEATURES + CLINICAL LABELS", "Pinned sources, patient identifiers, provenance"),
        (128, "PRESERVED PATIENT SPLIT", "104 development / 35 test patients"),
        (82, "DEVELOPMENT FITTING + SELECTION", "Fold-contained preprocessing and thresholds"),
        (36, "FROZEN BUNDLE + MEASURED REPORT", "Schema, model hash, probability, explanation"),
    ]:
        d.add(Rect(2,y,248,31,fillColor=colors.HexColor("#f2f5f7"),
            strokeColor=colors.HexColor("#355168"),strokeWidth=.6))
        d.add(String(126,y+19,text,fontName="Times-Bold",fontSize=8,textAnchor="middle"))
        d.add(String(126,y+7,detail,fontName="Times-Roman",fontSize=7.5,textAnchor="middle"))
        if y>36:
            d.add(Line(126,y,126,y-11,strokeWidth=.7))
            d.add(Polygon([123,y-8,129,y-8,126,y-13],fillColor=colors.black,strokeColor=None))
    d.add(String(126,18,"INFERENCE  /  DASHBOARD  /  API  /  EXPORTS",fontName="Times-Bold",fontSize=8,textAnchor="middle"))
    d.add(String(126,4,"Unverified nodal and time-to-event protocols remain gated.",fontName="Times-Italic",fontSize=7.5,textAnchor="middle"))
    return d

def blocks(items):
    result=[]
    for item in items:
        kind=item[0]
        if kind=="p": result.append(Paragraph(item[1],styles["body"]))
        elif kind in styles: result.append(Paragraph(item[1],styles[kind]))
        elif kind=="architecture": result.append(architecture())
        elif kind=="figure":
            image=Image(str(FIG/item[1]),width=CW,height=item[2],kind="proportional")
            result.extend([Spacer(1,4),image])
        elif kind=="table":
            _,number,title,rows,widths=item
            result.append(Paragraph(f"TABLE {number}<br/>{title}",styles["tabletitle"]))
            cells=[[Paragraph(escape(value),styles["cell"]) for value in row] for row in rows]
            table=Table(cells,colWidths=widths,hAlign="CENTER")
            table.setStyle(TableStyle([
                ("LINEABOVE",(0,0),(-1,0),.6,colors.black),
                ("LINEBELOW",(0,0),(-1,0),.45,colors.black),
                ("LINEBELOW",(0,-1),(-1,-1),.6,colors.black),
                ("VALIGN",(0,0),(-1,-1),"TOP"),
                ("LEFTPADDING",(0,0),(-1,-1),3),
                ("RIGHTPADDING",(0,0),(-1,-1),3),
                ("TOPPADDING",(0,0),(-1,-1),4),
                ("BOTTOMPADDING",(0,0),(-1,-1),4),
            ]))
            result.extend([table,Spacer(1,6)])
        else: raise ValueError(kind)
    return result

styles["section"].keepWithNext = True
styles["sub"].keepWithNext = True

def continuous_story():
    # Keep the subtype figure and secondary subtype result with that endpoint.
    left, right = pages[3]
    moved = [item for item in right if
             (item[0] == "figure" and item[1] == "subtype_confusion.png")
             or (item[0] == "caption" and item[1].startswith("Fig. 3."))
             or (item[0] == "p" and item[1].startswith("A bagged subtype"))]
    arranged = []
    for page_number, columns in enumerate(pages):
        for column_number, items in enumerate(columns):
            arranged.extend(item for item in items
                if not (page_number == 3 and column_number == 1 and item in moved))
            if page_number == 3 and column_number == 0:
                arranged.extend(moved)
    story=[]
    i=0
    while i < len(arranged):
        item=arranged[i]
        if item[0] == "section" and item[1] == "IX. CONCLUSION":
            # Balance at a reference boundary, keeping each entry intact.
            last=arranged[i:]
            boundary=next(j for j,x in enumerate(last) if x[0]=="ref" and x[1].startswith("[2]"))
            story.extend([NextPageTemplate("later"), PageBreak()])
            story.extend(blocks(last[:boundary]))
            story.append(FrameBreak())
            story.extend(blocks(last[boundary:]))
            break
        if item[0] in {"figure","architecture"} and i+1<len(arranged) and arranged[i+1][0]=="caption":
            story.append(KeepTogether(blocks(arranged[i:i+2])))
            i+=2
        elif item[0]=="table":
            group=[item]
            if i+1<len(arranged) and arranged[i+1][0]=="caption":
                group.append(arranged[i+1])
            story.append(KeepTogether(blocks(group)))
            i+=len(group)
        else:
            story.extend(blocks([item]))
            i+=1
    return story

def validate_evidence():
    a=json.loads((ROOT/"artifacts/radiogenomics_accuracy/external_report.json").read_text())
    r=json.loads((ROOT/"artifacts/recurrence_recorded/report.json").read_text())
    assert a["selected_model_by_development"]=="rich_accuracy_logistic"
    assert a["test_metrics"]["rich_accuracy_logistic"]["confusion_matrix"]==[[27,1],[3,4]]
    assert r["test_metrics"]["clinical_logistic"]["confusion_matrix"]==[[9,16],[2,8]]
    assert len(r["frozen_models"]["clinical_radiomics_logistic"]["feature_names"])==112
    assert a["previously_inspected_holdout"] and not r["fixed_horizon_supported"]

def build():
    validate_evidence()
    title=Paragraph(TITLE,styles["title"])
    _,title_height=title.wrap(522,100)
    first_top=TOP-title_height-21-48
    def draw_page(c,doc):
        if doc.page==1:
            title.drawOn(c,LEFT,TOP-title_height)
            c.setFont("Times-Roman",11)
            c.drawCentredString(W/2,TOP-title_height-21,AUTHORS)
        c.setFont("Times-Roman",8)
        c.drawCentredString(W/2,36,str(doc.page))
    def frames(top):
        return [Frame(LEFT+i*(CW+GAP),BOTTOM,CW,top-BOTTOM,id=f"column{i}",
            leftPadding=0,bottomPadding=0,rightPadding=0,topPadding=0) for i in range(2)]
    doc=BaseDocTemplate(str(PDF),pagesize=(W,H),leftMargin=LEFT,rightMargin=LEFT,
        topMargin=54,bottomMargin=BOTTOM,pageCompression=1,
        title="LungLab: An Auditable Radiomics Framework for Lung Cancer Subtyping and Recurrence Analysis",
        author=AUTHORS,subject="IEEE-style project research manuscript; exploratory results; 26 October 2026")
    doc.addPageTemplates([
        PageTemplate(id="first",frames=frames(first_top),onPage=draw_page,autoNextPageTemplate="later"),
        PageTemplate(id="later",frames=frames(TOP),onPage=draw_page),
    ])
    def embedded_canvas(*args,**kwargs):
        kwargs["initialFontName"]="Times-Roman"
        return canvas.Canvas(*args,**kwargs)
    doc.build(continuous_story(),canvasmaker=embedded_canvas)
    # Keep an editable text version beside the generator, without changing code or experiment results.
    text=[]
    for columns in pages:
        for items in columns:
            for item in items:
                if item[0] in {"p","abstract","keywords","section","sub","caption","ref","equation"}:
                    prefix="## " if item[0]=="section" else "### " if item[0]=="sub" else ""
                    text.append(prefix+re.sub("<[^>]+>","",item[1]))
                elif item[0]=="table":
                    text.append("Table "+item[1]+". "+item[2]+"\n"+"\n".join(" | ".join(r) for r in item[3]))
    (Path(__file__).parent/"research.md").write_text("# "+TITLE.replace("<br/>"," ")+"\n\n"+AUTHORS+"\n\n"+"\n\n".join(text))
    print(f"Created {PDF} ({PDF.stat().st_size} bytes)")

if __name__=="__main__": build()
