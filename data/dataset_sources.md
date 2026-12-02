# Medical Dataset Sources & Curation Report

## 1. Dataset Overview & Source Selection Rationale

This medical knowledge corpus comprises **15 verified public health and clinical education PDFs** totaling **432 pages** (19.38 MB).
All documents were collected from authoritative government and public health institutions:
- **NIH / NHLBI (National Heart, Lung, and Blood Institute):** Evidence-based manuals and clinical quick references on cardiovascular health, blood pressure (DASH), physical activity, asthma, and COPD.
- **NIH / NIDDK (National Institute of Diabetes and Digestive and Kidney Diseases):** Patient and clinical educational guides on diabetes management, A1C, nutrition, and chronic kidney disease.
- **CDC (Centers for Disease Control and Prevention):** Asthma intervention review and physiological pulse/blood-pressure measurement procedures manual.
- **FDA (U.S. Food and Drug Administration):** Consumer health booklets on hypertension control and living with type 2 diabetes.
- **Public Health & Safety First Aid Guides (Oregon Health Authority & University of Arizona Safety):** Practical first-aid procedures for choking, bleeding, burns, and medical emergencies.

All collected PDFs were inspected programmatically with `pypdf` to confirm extractable machine-readable text, zero patient-identifiable data, and open/public-domain educational usability.

## 2. Document Inventory Table

| Document | Source | Medical Category | Pub. Date | Download Date | Pages | Size (MB) | Extraction Status | License / Usage |
|---|---|---|---|---|---:|---:|---|---|
| [Your Guide to Lowering Your Blood Pressure With DASH](https://www.nhlbi.nih.gov/files/docs/public/heart/new_dash.pdf) (`nhlbi_dash_blood_pressure.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Cardiovascular Health & Nutrition | 2006 (NIH Publication No. 06-4082) | 2026-12-02 | 64 | 0.77 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Your Heart, Your Life: Heart Health Topics and Practice Handouts](https://www.nhlbi.nih.gov/sites/default/files/media/docs/YHYL_HrtManual_Eng-Appendix1_Handout_Topics_For_Practice.pdf) (`nhlbi_heart_health_handouts.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Cardiovascular Health, Human Anatomy/Heart Function, Diabetes & Nutrition | 2019 | 2026-12-02 | 1 | 0.14 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Move More: Making Physical Activity Routine](https://www.nhlbi.nih.gov/sites/default/files/publications/HM-2022-MoveMoreFactSheet_508.pdf) (`nhlbi_move_more_physical_activity.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Prevention & Healthy Lifestyle | 2022 | 2026-12-02 | 2 | 0.53 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [A Quick Guide on Chronic Obstructive Pulmonary Disease (COPD)](https://www.nhlbi.nih.gov/sites/default/files/publications/A-QuickGuide-on-COPD-2022_0.pdf) (`nhlbi_copd_quick_guide.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Respiratory Diseases & Symptoms | 2022 | 2026-12-02 | 6 | 1.88 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Asthma Care Quick Reference: Diagnosing and Managing Asthma](https://www.nhlbi.nih.gov/files/docs/guidelines/asthma_qrg.pdf) (`nhlbi_asthma_quick_reference.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Respiratory Diseases & Symptoms | 2012 (NIH Publication No. 12-5075) | 2026-12-02 | 12 | 0.84 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Asthma: School-Based Self-Management Interventions for Children and Adolescents](https://stacks.cdc.gov/view/cdc/168668/cdc_168668_DS1.pdf) (`cdc_asthma_self_management.pdf`) | CDC / Community Preventive Services Task Force (CDC Stacks) | Respiratory Diseases & Prevention | 2024 | 2026-12-02 | 38 | 1.65 | Success (extractable text) | U.S. Government / CDC Public Domain |
| [4 Steps to Manage Your Diabetes for Life](https://www.niddk.nih.gov/-/media/Files/Health-Information/Health-Professionals/Diabetes/health-care-professionals/4StepsToManageDiabetes-English_508.pdf) (`niddk_4steps_manage_diabetes.pdf`) | NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK) | Diabetes | 2021 | 2026-12-02 | 20 | 4.28 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [What I Need to Know About Eating and Diabetes](https://www.niddk.nih.gov/-/media/Files/Diabetes/Eating_Diabetes_508.pdf) (`niddk_eating_and_diabetes.pdf`) | NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK) | Diabetes & Nutrition | 2018 | 2026-12-02 | 52 | 0.94 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Protein: Tips for People with Chronic Kidney Disease (CKD)](https://www.niddk.nih.gov/-/media/Files/Health-Information/Health-Professionals/Kidney-Disease/ProteinTipsforPeopleCKD_EN.pdf) (`niddk_ckd_protein_tips.pdf`) | NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK) | Common Diseases & Nutrition | 2020 | 2026-12-02 | 2 | 1.15 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Pulse and Blood Pressure Procedures Manual (Cardiovascular Physiology & Measurement)](https://wwwn.cdc.gov/nchs/data/nhanes3/manuals/pressure.pdf) (`cdc_pulse_blood_pressure_manual.pdf`) | CDC / National Center for Health Statistics (NCHS) | Human Anatomy & Physiology / Cardiovascular Health | 1996 (NHANES III Reference Manual) | 2026-12-02 | 50 | 0.51 | Partial text (33/50 pages) | U.S. Government / CDC Public Domain |
| [Your Guide to a Healthy Heart](https://www.nhlbi.nih.gov/files/docs/public/heart/healthyheart.pdf) (`nhlbi_healthy_heart.pdf`) | NIH / National Heart, Lung, and Blood Institute (NHLBI) | Cardiovascular Health, Prevention & Healthy Lifestyle | 2005 (NIH Publication No. 06-5269) | 2026-12-02 | 95 | 2.19 | Success (extractable text) | U.S. Government / NIH Public Domain |
| [Inside the Cell (Human Cellular Anatomy & Physiology)](https://www.wiredhealthresources.net/presentations/701-2/story_content/external_files/Booklet-Inside-the-Cell.pdf) (`nigms_inside_the_cell.pdf`) | NIH / National Institute of General Medical Sciences (NIGMS) | Human Anatomy & Physiology | 2005 (NIH Publication No. 05-1051) | 2026-12-02 | 84 | 2.34 | Success (extractable text) | U.S. Government / NIH Public Domain Educational Booklet |
| [Living With Type 2 Diabetes](https://www.fda.gov/media/169123/download) (`fda_living_with_type2_diabetes.pdf`) | U.S. Food and Drug Administration (FDA) | Diabetes & General Medical Information | 2023 | 2026-12-02 | 1 | 0.99 | Success (extractable text) | U.S. Government / FDA Public Domain |
| [Choking First Aid Guide (Back Blows & Abdominal Thrusts)](https://www.oregon.gov/oha/PH/HEALTHYENVIRONMENTS/FOODSAFETY/Documents/choking.pdf) (`oregon_choking_first_aid.pdf`) | Oregon Health Authority (Public Health Division) | First Aid & General Health Education | 2018 | 2026-12-02 | 3 | 0.73 | Success (extractable text) | State Public Health Educational Resource |
| [Emergency Procedures: Medical and First Aid Response Guide](https://astro.arizona.edu/sites/default/files/Safety/Emergency%20Response_Action%20Plan_Emergency%20Procedures_Medical%20and%20First%20Aid.pdf) (`arizona_medical_first_aid_procedures.pdf`) | University of Arizona Department of Astronomy / Safety Resources | First Aid & Emergency Health Education | 2020 | 2026-12-02 | 2 | 0.44 | Success (extractable text) | Public Educational Safety Document |

## 3. Detailed Document Metadata

### Your Guide to Lowering Your Blood Pressure With DASH
- **Document Name:** `nhlbi_dash_blood_pressure.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/files/docs/public/heart/new_dash.pdf
- **Publication Date:** 2006 (NIH Publication No. 06-4082)
- **Download Date:** 2026-12-02
- **Medical Category:** Cardiovascular Health & Nutrition
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 64
- **Pages with Extractable Text:** 60
- **Extraction Status:** Success (extractable text)

### Your Heart, Your Life: Heart Health Topics and Practice Handouts
- **Document Name:** `nhlbi_heart_health_handouts.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/sites/default/files/media/docs/YHYL_HrtManual_Eng-Appendix1_Handout_Topics_For_Practice.pdf
- **Publication Date:** 2019
- **Download Date:** 2026-12-02
- **Medical Category:** Cardiovascular Health, Human Anatomy/Heart Function, Diabetes & Nutrition
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 1
- **Pages with Extractable Text:** 1
- **Extraction Status:** Success (extractable text)

### Move More: Making Physical Activity Routine
- **Document Name:** `nhlbi_move_more_physical_activity.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/sites/default/files/publications/HM-2022-MoveMoreFactSheet_508.pdf
- **Publication Date:** 2022
- **Download Date:** 2026-12-02
- **Medical Category:** Prevention & Healthy Lifestyle
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 2
- **Pages with Extractable Text:** 2
- **Extraction Status:** Success (extractable text)

### A Quick Guide on Chronic Obstructive Pulmonary Disease (COPD)
- **Document Name:** `nhlbi_copd_quick_guide.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/sites/default/files/publications/A-QuickGuide-on-COPD-2022_0.pdf
- **Publication Date:** 2022
- **Download Date:** 2026-12-02
- **Medical Category:** Respiratory Diseases & Symptoms
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 6
- **Pages with Extractable Text:** 6
- **Extraction Status:** Success (extractable text)

### Asthma Care Quick Reference: Diagnosing and Managing Asthma
- **Document Name:** `nhlbi_asthma_quick_reference.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/files/docs/guidelines/asthma_qrg.pdf
- **Publication Date:** 2012 (NIH Publication No. 12-5075)
- **Download Date:** 2026-12-02
- **Medical Category:** Respiratory Diseases & Symptoms
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 12
- **Pages with Extractable Text:** 12
- **Extraction Status:** Success (extractable text)

### Asthma: School-Based Self-Management Interventions for Children and Adolescents
- **Document Name:** `cdc_asthma_self_management.pdf`
- **Original Source:** CDC / Community Preventive Services Task Force (CDC Stacks)
- **Source URL:** https://stacks.cdc.gov/view/cdc/168668/cdc_168668_DS1.pdf
- **Publication Date:** 2024
- **Download Date:** 2026-12-02
- **Medical Category:** Respiratory Diseases & Prevention
- **License / Usage Information:** U.S. Government / CDC Public Domain
- **Page Count:** 38
- **Pages with Extractable Text:** 38
- **Extraction Status:** Success (extractable text)

### 4 Steps to Manage Your Diabetes for Life
- **Document Name:** `niddk_4steps_manage_diabetes.pdf`
- **Original Source:** NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK)
- **Source URL:** https://www.niddk.nih.gov/-/media/Files/Health-Information/Health-Professionals/Diabetes/health-care-professionals/4StepsToManageDiabetes-English_508.pdf
- **Publication Date:** 2021
- **Download Date:** 2026-12-02
- **Medical Category:** Diabetes
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 20
- **Pages with Extractable Text:** 19
- **Extraction Status:** Success (extractable text)

### What I Need to Know About Eating and Diabetes
- **Document Name:** `niddk_eating_and_diabetes.pdf`
- **Original Source:** NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK)
- **Source URL:** https://www.niddk.nih.gov/-/media/Files/Diabetes/Eating_Diabetes_508.pdf
- **Publication Date:** 2018
- **Download Date:** 2026-12-02
- **Medical Category:** Diabetes & Nutrition
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 52
- **Pages with Extractable Text:** 49
- **Extraction Status:** Success (extractable text)

### Protein: Tips for People with Chronic Kidney Disease (CKD)
- **Document Name:** `niddk_ckd_protein_tips.pdf`
- **Original Source:** NIH / National Institute of Diabetes and Digestive and Kidney Diseases (NIDDK)
- **Source URL:** https://www.niddk.nih.gov/-/media/Files/Health-Information/Health-Professionals/Kidney-Disease/ProteinTipsforPeopleCKD_EN.pdf
- **Publication Date:** 2020
- **Download Date:** 2026-12-02
- **Medical Category:** Common Diseases & Nutrition
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 2
- **Pages with Extractable Text:** 2
- **Extraction Status:** Success (extractable text)

### Pulse and Blood Pressure Procedures Manual (Cardiovascular Physiology & Measurement)
- **Document Name:** `cdc_pulse_blood_pressure_manual.pdf`
- **Original Source:** CDC / National Center for Health Statistics (NCHS)
- **Source URL:** https://wwwn.cdc.gov/nchs/data/nhanes3/manuals/pressure.pdf
- **Publication Date:** 1996 (NHANES III Reference Manual)
- **Download Date:** 2026-12-02
- **Medical Category:** Human Anatomy & Physiology / Cardiovascular Health
- **License / Usage Information:** U.S. Government / CDC Public Domain
- **Page Count:** 50
- **Pages with Extractable Text:** 33
- **Extraction Status:** Partial text (33/50 pages)

### Your Guide to a Healthy Heart
- **Document Name:** `nhlbi_healthy_heart.pdf`
- **Original Source:** NIH / National Heart, Lung, and Blood Institute (NHLBI)
- **Source URL:** https://www.nhlbi.nih.gov/files/docs/public/heart/healthyheart.pdf
- **Publication Date:** 2005 (NIH Publication No. 06-5269)
- **Download Date:** 2026-12-02
- **Medical Category:** Cardiovascular Health, Prevention & Healthy Lifestyle
- **License / Usage Information:** U.S. Government / NIH Public Domain
- **Page Count:** 95
- **Pages with Extractable Text:** 95
- **Extraction Status:** Success (extractable text)

### Inside the Cell (Human Cellular Anatomy & Physiology)
- **Document Name:** `nigms_inside_the_cell.pdf`
- **Original Source:** NIH / National Institute of General Medical Sciences (NIGMS)
- **Source URL:** https://www.wiredhealthresources.net/presentations/701-2/story_content/external_files/Booklet-Inside-the-Cell.pdf
- **Publication Date:** 2005 (NIH Publication No. 05-1051)
- **Download Date:** 2026-12-02
- **Medical Category:** Human Anatomy & Physiology
- **License / Usage Information:** U.S. Government / NIH Public Domain Educational Booklet
- **Page Count:** 84
- **Pages with Extractable Text:** 84
- **Extraction Status:** Success (extractable text)

### Living With Type 2 Diabetes
- **Document Name:** `fda_living_with_type2_diabetes.pdf`
- **Original Source:** U.S. Food and Drug Administration (FDA)
- **Source URL:** https://www.fda.gov/media/169123/download
- **Publication Date:** 2023
- **Download Date:** 2026-12-02
- **Medical Category:** Diabetes & General Medical Information
- **License / Usage Information:** U.S. Government / FDA Public Domain
- **Page Count:** 1
- **Pages with Extractable Text:** 1
- **Extraction Status:** Success (extractable text)

### Choking First Aid Guide (Back Blows & Abdominal Thrusts)
- **Document Name:** `oregon_choking_first_aid.pdf`
- **Original Source:** Oregon Health Authority (Public Health Division)
- **Source URL:** https://www.oregon.gov/oha/PH/HEALTHYENVIRONMENTS/FOODSAFETY/Documents/choking.pdf
- **Publication Date:** 2018
- **Download Date:** 2026-12-02
- **Medical Category:** First Aid & General Health Education
- **License / Usage Information:** State Public Health Educational Resource
- **Page Count:** 3
- **Pages with Extractable Text:** 3
- **Extraction Status:** Success (extractable text)

### Emergency Procedures: Medical and First Aid Response Guide
- **Document Name:** `arizona_medical_first_aid_procedures.pdf`
- **Original Source:** University of Arizona Department of Astronomy / Safety Resources
- **Source URL:** https://astro.arizona.edu/sites/default/files/Safety/Emergency%20Response_Action%20Plan_Emergency%20Procedures_Medical%20and%20First%20Aid.pdf
- **Publication Date:** 2020
- **Download Date:** 2026-12-02
- **Medical Category:** First Aid & Emergency Health Education
- **License / Usage Information:** Public Educational Safety Document
- **Page Count:** 2
- **Pages with Extractable Text:** 2
- **Extraction Status:** Success (extractable text)
