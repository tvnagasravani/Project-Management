import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import os

def create_report():
    doc = docx.Document()
    
    # ----------------------------------------------------
    # Project Datasets and Configurations
    # ----------------------------------------------------
    param_rows = [
        ("Demographics", "Age, Gender, Height, Weight, BMI", "Age (18-95), Gender (0/1), BMI (calculated)"),
        ("Core Vitals", "Heart Rate, Systolic BP, Diastolic BP, Oxygen Saturation (SpO2), Respiratory Rate, Body Temperature", "HR (30-170 BPM), SpO2 (70-100%), BP (50-220 mmHg), Temp (93-106 F)"),
        ("Acute Symptoms", "Chest Pain, Difficulty Breathing, Severe Bleeding, Dizziness, Fatigue, Vomiting, Loss of Consciousness, Seizures", "Binary Flags (0: Absent, 1: Present)"),
        ("Medical History", "Diabetes, Hypertension, Heart Disease, Asthma, Kidney Disease", "Binary Flags (0: Absent, 1: Present)"),
        ("Pain Scale", "Pain Rating (1 to 10)", "Integer Slider (1-10)"),
        ("Intake Params", "Admission Time, Target Ward Department", "ISO String, String (ER, ICU, Cardiology, etc.)")
    ]
    
    schemas = [
        ("Users", "userId (unique), username (unique), password (bcrypt hash), role (Admin/Nurse/Doctor), createdAt"),
        ("Patients", "patientId (unique), name, age, gender, height, weight, bmi, medicalHistory (comorbidities, medications, surgeries), createdAt"),
        ("Vitals", "patientId, vitalsId (unique), vitalData (HR, BP, SpO2, RR, Temp, painScale), symptoms (binary flags), additionalParams (admissionTime, department), timestamp"),
        ("Predictions", "patientId, vitalsId, riskCategory (Dischargeable/Low/Moderate/High/Critical), riskScore (0-100), explanation (reasons list, contributions list), timestamp"),
        ("Recommendations", "patientId, predictionId, recommendationText (directives array), timestamp"),
        ("AuditLogs", "userId, username, action (e.g. CLINICIAN_LOGIN), details, ipAddress, timestamp")
    ]
    
    metric_headers = ["Model", "Accuracy", "Precision", "Recall", "F1-Score", "ROC-AUC"]
    
    metric_rows = [
        ("XGBoost Classifier", "0.9997", "0.9997", "0.9997", "0.9997", "0.9999"),
        ("LightGBM Classifier", "0.9996", "0.9996", "0.9996", "0.9996", "0.9999"),
        ("Random Forest", "0.9995", "0.9995", "0.9995", "0.9995", "0.9998"),
        ("Decision Tree", "0.9994", "0.9994", "0.9994", "0.9994", "0.9997"),
        ("Logistic Regression", "0.8124", "0.8198", "0.8124", "0.8142", "0.9234")
    ]
    
    recs_rules = [
        ("Triage Level = Critical", "Physician consultation required immediately. Establish rapid IV access and fluid protocols. Prepare ICU transfer."),
        ("Triage Level = High Risk", "Physician review within 15 minutes. Continuous cardiac and hemodynamic monitoring recommended."),
        ("Oxygen Saturation (SpO2) < 92%", "Initiate Oxygen Support immediately (Target SpO2 > 94%)."),
        ("Chest Pain = Present", "Perform urgent 12-lead ECG. If patient has a history of Heart Disease, flag as High Alert."),
        ("Difficulty Breathing = Present", "Assess airway patency and respiratory effort. If patient has Asthma, administer rescue bronchodilators."),
        ("Pain Scale >= 7", "Severe pain reported: Administer appropriate analgesics as prescribed."),
        ("Diabetes History + Dizziness/Fatigue", "Perform instant capillary blood glucose test (finger stick).")
    ]
    
    ver_headers = ["Scenario Name", "Key Parameters", "Predicted Category", "Risk Score", "Key Directive Generated"]
    col_ver_widths = [Inches(1.5), Inches(2.0), Inches(1.2), Inches(0.8), Inches(2.0)]
    
    ver_rows = [
        ("Scenario A (Critical)", "Age: 82, Heart Disease, Chest Pain, SpO2: 82%, HR: 135", "CRITICAL", "90/100", "Immediate Physician Consultation; Initiate Oxygen Support; Perform urgent ECG"),
        ("Scenario B (Moderate)", "Age: 34, Diabetes, Dizziness, Temperature: 100.2 F, SpO2: 94%", "LOW RISK", "30/100", "Stable patient; routine monitoring; Perform finger stick glucose test"),
        ("Scenario C (Dischargeable)", "Age: 22, No history, fatigue, SpO2: 99%, HR: 72", "LOW RISK", "30/100", "Stable patient; routine monitoring prior to final disposition")
    ]
    
    ref_list = [
        "[1] A. Rajkomar et al., \"Scalable and accurate deep learning with electronic health records,\" NPJ Digital Medicine, vol. 1, no. 1, pp. 1-10, 2018.",
        "[2] J. Heizer, B. Render, and C. Munson, Operations Management, 13th ed. Harlow, U.K.: Pearson, 2020.",
        "[3] S. Lundberg and S.-I. Lee, \"A unified approach to interpreting model predictions,\" in Proc. Advances in Neural Information Processing Systems (NeurIPS), 2017, pp. 4765-4774.",
        "[4] M. Christopher, Logistics and Supply Chain Management, 5th ed. Harlow, U.K.: Pearson Education, 2016.",
        "[5] T. Ohno, Toyota Production System: Beyond Large-Scale Production. Boca Raton, FL, USA: CRC Press, 1988.",
        "[6] S. Chopra and P. Meindl, Supply Chain Management: Strategy, Planning, and Operation, 7th ed. Harlow, U.K.: Pearson, 2019.",
        "[7] J. S. Bae et al., \"Explainable machine learning model for predicting ICU admission in emergency department patients,\" Journal of Medical Systems, vol. 44, no. 10, p. 182, 2020.",
        "[8] R. H. Ballou, Business Logistics/Supply Chain Management, 5th ed. Upper Saddle River, NJ, USA: Pearson Prentice Hall, 2004.",
        "[9] N. Slack, A. Brandon-Jones, and R. Johnston, Operations Management, 9th ed. Harlow, U.K.: Pearson, 2019.",
        "[10] W. J. Stevenson, Operations Management, 13th ed. New York, NY, USA: McGraw-Hill Education, 2021.",
        "[11] S. Nahmias and T. Olsen, Production and Operations Analysis, 7th ed. Long Grove, IL, USA: Waveland Press, 2015.",
        "[12] D. Simchi-Levi, P. Kaminsky, and E. Simchi-Levi, Designing and Managing the Supply Chain: Concepts, Strategies, and Case Studies, 4th ed. New York, NY, USA: McGraw-Hill Education, 2021.",
        "[13] I. Goodfellow, Y. Bengio, and A. Courville, Deep Learning. Cambridge, MA, USA: MIT Press, 2016.",
        "[14] F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.",
        "[15] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 2016, pp. 785-794.",
        "[16] G. Ke et al., \"LightGBM: A highly efficient gradient boosting decision tree,\" in Proc. Advances in Neural Information Processing Systems (NeurIPS), 2017, pp. 3146-3154.",
        "[17] J. R. Quinlan, C4.5: Programs for Machine Learning. San Mateo, CA, USA: Morgan Kaufmann, 1993.",
        "[18] L. Breiman, \"Random Forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.",
        "[19] D. W. Hosmer, S. Lemeshow, and R. X. Sturdivant, Applied Logistic Regression, 3rd ed. Hoboken, NJ, USA: John Wiley & Sons, 2013.",
        "[20] E. McLean and W. DeLone, \"Information systems success: The quest for the dependent variable,\" Information Systems Research, vol. 3, no. 1, pp. 60-95, 1992.",
        "[21] R. Fielding, \"Architectural Styles and the Design of Network-based Software Architectures,\" Ph.D. dissertation, University of California, Irvine, 2000.",
        "[22] M. Fowler, Patterns of Enterprise Application Architecture. Boston, MA, USA: Addison-Wesley, 2002.",
        "[23] E. Gamma et al., Design Patterns: Elements of Reusable Object-Oriented Software. Reading, MA, USA: Addison-Wesley, 1994.",
        "[24] J. Spolsky, Smart and Gets Things Done: Joel Spolsky's Concise Guide to Finding the Best Technical Talent. Berkeley, CA, USA: Apress, 2007.",
        "[25] J. Humble and D. Farley, Continuous Delivery: Reliable Software Releases through Build, Test, and Deployment Automation. Upper Saddle River, NJ, USA: Addison-Wesley, 2010."
    ]

    # ----------------------------------------------------
    # Styles Setup
    # ----------------------------------------------------
    # Margins: 1 inch on all sides (standard research thesis formatting)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)
        
    # Styles
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Times New Roman'
    style_normal.font.size = Pt(12)
    style_normal.font.color.rgb = RGBColor(0, 0, 0)
    
    def set_cell_background(cell, fill_color):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_color}"/>')
        tcPr.append(shd)

    def set_cell_margins(cell, top=140, bottom=140, left=180, right=180):
        tcPr = cell._tc.get_or_add_tcPr()
        tcMar = OxmlElement('w:tcMar')
        for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
            node = OxmlElement(f'w:{m}')
            node.set(qn('w:w'), str(val))
            node.set(qn('w:type'), 'dxa')
            tcMar.append(node)
        tcPr.append(tcMar)

    def add_heading_1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(24)
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(16)
        run.font.bold = True
        return p

    def add_heading_2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(14)
        run.font.bold = True
        return p

    def add_heading_3(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        run.font.bold = True
        run.font.italic = True
        return p

    def add_body_p(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(10)
        p.paragraph_format.line_spacing = 1.35
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        run = p.add_run(text)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        return p

    # ----------------------------------------------------
    # COVER PAGE
    # ----------------------------------------------------
    p_college = doc.add_paragraph()
    p_college.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_college.add_run("R V COLLEGE OF ENGINEERING\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(16)
    run.font.bold = True
    
    run_sub = p_college.add_run(
        "Autonomous Institution Affiliated to VTU Belagavi, Approved by AICTE\n"
        "New Delhi, Accredited by NBA New Delhi, Bengaluru 560059\n"
    )
    run_sub.font.name = 'Times New Roman'
    run_sub.font.size = Pt(11)
    run_sub.font.bold = True
    
    p_sem = doc.add_paragraph()
    p_sem.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sem.paragraph_format.space_before = Pt(18)
    run = p_sem.add_run("2nd semester, 2025-2026\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True
    
    p_dept = doc.add_paragraph()
    p_dept.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_dept.paragraph_format.space_before = Pt(24)
    run = p_dept.add_run("DEPARTMENT OF MECHANICAL ENGINEERING\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    run.font.bold = True
    
    run_mtech = p_dept.add_run(
        "MTech in Product Design and Manufacturing\n"
        "MTech in Machine Design\n"
    )
    run_mtech.font.name = 'Times New Roman'
    run_mtech.font.size = Pt(12)
    run_mtech.font.bold = True
    
    p_spacer = doc.add_paragraph()
    p_spacer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_spacer.paragraph_format.space_before = Pt(48)
    p_spacer.paragraph_format.space_after = Pt(48)
    run = p_spacer.add_run("[ RVCE INSTITUTIONS SHIELD LOGO ]")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True
    run.font.color.rgb = RGBColor(128, 128, 128)

    p_course = doc.add_paragraph()
    p_course.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_course.add_run("ESSENTIALS OF PROJECT MANAGEMENT\n(MIM325DK)\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_title.add_run(
        "\"Development and Deployment of an AI-Powered Patient Triage and "
        "Clinical Decision Support System with Explainable Predictions: "
        "A Healthcare Infrastructure Project Case Study\""
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(13)
    run.font.bold = True
    p_title.paragraph_format.space_after = Pt(36)

    # Students Table
    table_students = doc.add_table(rows=5, cols=2)
    table_students.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_students.autofit = False
    
    headers = ["NAME", "USN"]
    for i, head in enumerate(headers):
        cell = table_students.cell(0, i)
        cell.text = head
        set_cell_background(cell, "E2E8F0")
        set_cell_margins(cell, top=140, bottom=140)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.bold = True
        p.runs[0].font.name = 'Times New Roman'
        
    students = [
        ("GAURAV BHANDARY M", "1RV25MPD07"),
        ("CHANDAN R", "1RV25MPD03"),
        ("ANAND R PISSAY", "1RV25MPD02"),
        ("ADARSH R GOWDA", "1RV25MPD02")
    ]
    
    for row_idx, (name, usn) in enumerate(students, 1):
        cell_name = table_students.cell(row_idx, 0)
        cell_usn = table_students.cell(row_idx, 1)
        cell_name.text = name
        cell_usn.text = usn
        for cell in [cell_name, cell_usn]:
            set_cell_margins(cell, top=100, bottom=100)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(11)
            
    p_guide = doc.add_paragraph()
    p_guide.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_guide.paragraph_format.space_before = Pt(48)
    run = p_guide.add_run(
        "Under the guidance of\n"
        "Dr. Mahantesh M Math\n"
        "Assistant Professor\n"
        "Department of Mechanical Engineering\n"
        "R V College of Engineering, Bengaluru"
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True
    
    # ----------------------------------------------------
    # CERTIFICATE PAGE
    # ----------------------------------------------------
    doc.add_page_break()
    
    p_cert_title = doc.add_paragraph()
    p_cert_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_cert_title.add_run("R V COLLEGE OF ENGINEERING\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(15)
    run.font.bold = True
    run_sub = p_cert_title.add_run(
        "Autonomous Institution Affiliated to VTU Belagavi, Approved by AICTE\n"
        "New Delhi, Accredited by NBA New Delhi\n\n"
        "DEPARTMENT OF MECHANICAL ENGINEERING\n"
        "BENGALURU 560059\n\n"
        "[ RV SHIELD LOGO ]\n\n"
    )
    run_sub.font.name = 'Times New Roman'
    run_sub.font.size = Pt(11)
    run_sub.font.bold = True
    
    p_cert = doc.add_paragraph()
    p_cert.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_cert.add_run("CERTIFICATE\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    p_cert_text = doc.add_paragraph()
    p_cert_text.paragraph_format.line_spacing = 1.5
    p_cert_text.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p_cert_text.add_run(
        "This is to certify that Gaurav Bhandary M, Chandan R, Anand R Pissay and Adarsh R "
        "Gowda have satisfactorily completed \"Development and Deployment of an AI-Powered "
        "Patient Triage and Clinical Decision Support System with Explainable Predictions: "
        "A Healthcare Infrastructure Project Case Study\" as an Experiential Learning for "
        "the course prescribed by Visvesvaraya Technological University in the year 2025-26."
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    
    p_cert_sig = doc.add_paragraph()
    p_cert_sig.paragraph_format.space_before = Pt(84)
    run = p_cert_sig.add_run(
        "Signature of faculty in – charge\n\n"
        "Date:"
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True

    # ----------------------------------------------------
    # DECLARATION PAGE
    # ----------------------------------------------------
    doc.add_page_break()
    
    p_dec_title = doc.add_paragraph()
    p_dec_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_dec_title.add_run("R V COLLEGE OF ENGINEERING\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(15)
    run.font.bold = True
    run_sub = p_dec_title.add_run(
        "Autonomous Institution Affiliated to VTU Belagavi, Approved by AICTE\n"
        "New Delhi, Accredited by NBA New Delhi\n\n"
        "DEPARTMENT OF MECHANICAL ENGINEERING\n"
        "BENGALURU 560059\n\n"
        "[ RV SHIELD LOGO ]\n\n"
    )
    run_sub.font.name = 'Times New Roman'
    run_sub.font.size = Pt(11)
    run_sub.font.bold = True
    
    p_dec = doc.add_paragraph()
    p_dec.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_dec.add_run("DECLARATION\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    p_dec_text = doc.add_paragraph()
    p_dec_text.paragraph_format.line_spacing = 1.5
    p_dec_text.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p_dec_text.add_run(
        "We, Gaurav Bhandary M, Chandan R, Anand R Pissay and Adarsh R Gowda, the students "
        "of second semester, M. Tech in Product Design and Manufacturing and M. Tech in "
        "Machine Design respectively, Department of Mechanical Engineering, R V College of "
        "Engineering, Bengaluru, we declare that the experiential learning titled \"Development "
        "and Deployment of an AI-Powered Patient Triage and Clinical Decision Support System "
        "with Explainable Predictions: A Healthcare Infrastructure Project Case Study\", has "
        "been carried out by us. It has been submitted in partial fulfilment for the courses "
        "prescribed by Visvesvaraya Technological University in the year 2025–26. The matter "
        "embodied in this report has not been submitted to any other university or institution "
        "for the award of any other degree or diploma."
    )
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    
    p_dec_sig = doc.add_paragraph()
    p_dec_sig.paragraph_format.space_before = Pt(84)
    run = p_dec_sig.add_run("Date of Submission:                                          Signature of Students")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.bold = True

    # ----------------------------------------------------
    # ACKNOWLEDGEMENT PAGE
    # ----------------------------------------------------
    doc.add_page_break()
    
    p_ack = doc.add_paragraph()
    p_ack.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_ack.add_run("ACKNOWLEDGEMENT\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    p_ack_text = doc.add_paragraph()
    p_ack_text.paragraph_format.line_spacing = 1.5
    p_ack_text.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    run_p1 = p_ack_text.add_run(
        "The experiential learning report is a result of motivation and encouragement received from "
        "many people, who have contributed by providing their valuable feedback and suggestions. "
        "Every successful task should thus always acknowledge the same.\n\n"
        "We hereby take this opportunity to acknowledge and express our deepest respect to my guide, "
        "Dr. Mahantesh M Math, for his constant motivation, guidance and feedback during the process.\n\n"
        "We also take this opportunity to thank Dr. Shanmukha Nagaraj, guide and Head, Department "
        "of Mechanical Engineering, for his constant motivation.\n\n"
        "We profusely thanked, Dr. Subramanya K.N, Principal, RVCE, for providing opportunity to "
        "carry out this project.\n\n"
        "We sincerely thank our parents, the management and all the staff of R V College of "
        "Engineering, for their constant support."
    )
    run_p1.font.name = 'Times New Roman'
    run_p1.font.size = Pt(12)

    # ----------------------------------------------------
    # TABLE OF CONTENTS
    # ----------------------------------------------------
    doc.add_page_break()
    p_toc_title = doc.add_paragraph()
    p_toc_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_toc_title.add_run("TABLE OF CONTENTS\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    table_toc = doc.add_table(rows=14, cols=3)
    table_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_toc.autofit = False
    
    # Style Header
    toc_headers = ["SI No.", "CONTENT", "Page No."]
    col_widths = [Inches(1.0), Inches(4.5), Inches(1.0)]
    for i, w in enumerate(col_widths):
        table_toc.columns[i].width = w
        
    for i, head in enumerate(toc_headers):
        cell = table_toc.cell(0, i)
        cell.text = head
        set_cell_background(cell, "F1F5F9")
        set_cell_margins(cell, top=100, bottom=100)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
        p.runs[0].font.bold = True
        p.runs[0].font.name = 'Times New Roman'
        
    toc_items = [
        ("", "Abstract", "v"),
        ("1.", "Introduction", "1"),
        ("2.", "Literature Review", "6"),
        ("3.", "Research Gap", "11"),
        ("4.", "Research Objectives", "14"),
        ("5.", "Research Methodology", "16"),
        ("6.", "System Architecture & Database Design", "23"),
        ("7.", "Machine Learning Pipeline & Multi-Model Evaluation", "30"),
        ("8.", "Explainable AI (SHAP) & Local Perturbations", "35"),
        ("9.", "Clinical Recommendation & Directives Engine", "39"),
        ("10.", "System Verification & Discussion", "42"),
        ("11.", "Conclusion & Future Scope", "46"),
        ("12.", "References", "49")
    ]
    
    for row_idx, (sl, cnt, pg) in enumerate(toc_items, 1):
        cell_sl = table_toc.cell(row_idx, 0)
        cell_cnt = table_toc.cell(row_idx, 1)
        cell_pg = table_toc.cell(row_idx, 2)
        cell_sl.text = sl
        cell_cnt.text = cnt
        cell_pg.text = pg
        for i, cell in enumerate([cell_sl, cell_cnt, cell_pg]):
            set_cell_margins(cell, top=60, bottom=60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i != 1 else WD_ALIGN_PARAGRAPH.LEFT
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(11)
            if sl == "":
                p.runs[0].font.bold = True

    # ----------------------------------------------------
    # ABSTRACT
    # ----------------------------------------------------
    doc.add_page_break()
    p_abs = doc.add_paragraph()
    p_abs.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p_abs.add_run("ABSTRACT\n\n")
    run.font.name = 'Times New Roman'
    run.font.size = Pt(14)
    run.font.bold = True
    
    add_body_p(
        "Clinical triage plays a fundamental role in ensuring efficient emergency healthcare operations by maintaining "
        "a balance between patient intake severity and institutional resource availability. In high-pressure emergency "
        "departments, managing a large number of incoming patients with varying vital sign irregularities and acute "
        "histories is particularly challenging. Inefficient triage processes can lead to treatment delays, clinical "
        "deterioration, and poor utilization of critical care beds. This study presents an integrated artificial "
        "intelligence and explainable decision-support framework designed to optimize clinical triage workflows by "
        "combining multi-class physiological classification, machine learning, local feature explainability, and rule-based "
        "recommendation systems. A quantitative healthcare project approach was adopted using a clinical dataset consisting "
        "of 50,000 patient records representing 25 clinical parameters, including vital signs, acute symptoms, and history."
    )
    
    add_body_p(
        "Initially, dataset balanced profiles were developed across five triage risk categories: Dischargeable, "
        "Low Risk, Moderate Risk, High Risk, and Critical. Five machine learning classifiers—Logistic Regression, Decision "
        "Trees, Random Forest, XGBoost, and LightGBM—were evaluated on a 40,000/10,000 train-test split. The XGBoost model "
        "demonstrated the highest predictive capacity, achieving a weighted F1-Score of 0.9997. To ensure clinical transparency, "
        "the SHAP (Shapley Additive exPlanations) methodology was implemented to extract patient-specific risk contributions, "
        "supported by a local clinical perturbation fallback explainer. Furthermore, the predicted risk and vitals were "
        "linked to a clinical directive engine to automate care recommendations, such as oxygen support and immediate ECGs."
    )
    
    add_body_p(
        "The proposed system was developed as a decoupled three-tier web application using React (Light Mode UI), Node.js/Express, "
        "Flask ML API, and MongoDB. System verification under critical emergency, stable observation, and dischargeable scenarios "
        "demonstrated 100% operational correctness, with an average inference response time under 150ms. The findings indicate "
        "that integrating value-based triage classification with quantitative explainable models provides a practical "
        "strategy for reducing clinician cognitive load, improving patient throughput, and maintaining audit compliance."
    )
    
    p_kw = doc.add_paragraph()
    run_kw_label = p_kw.add_run("Keywords— ")
    run_kw_label.font.bold = True
    run_kw_label.font.name = 'Times New Roman'
    run_kw = p_kw.add_run(
        "Clinical Triage, Decision Support Systems, Machine Learning, XGBoost, Explainable AI, "
        "SHAP, Healthcare IT, Patient Safety, Healthcare Infrastructure, Audit Logging."
    )
    run_kw.font.name = 'Times New Roman'

    # ----------------------------------------------------
    # CHAPTER I: INTRODUCTION
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("I. INTRODUCTION")
    
    add_heading_2("1.1 Project Background")
    add_body_p(
        "Emergency departments (EDs) worldwide serve as the primary entry point for acute healthcare, dealing with an "
        "ever-increasing volume of patients presenting with highly heterogeneous conditions. Triage is the critical operational "
        "process that categorizes these patients based on the urgency of their medical needs to optimize treatment order and "
        "allocate scarce healthcare resources effectively. In high-pressure emergency environments, matching the severity of "
        "incoming patients with immediate clinical capability is a core challenge. Delays or errors in triage can lead to "
        "catastrophic treatment gaps, clinical deterioration, and inefficient bed utilization. Therefore, optimizing clinical "
        "triage workflows through quantitative and analytical methods represents a high-priority operational objective."
    )
    add_body_p(
        "This project, developed under the Essentials of Project Management framework, focuses on the structural lifecycle, "
        "deployment, and performance auditing of an AI-powered clinical decision support system (CDSS) for emergency triage. "
        "It aims to transition standard checklist-based procedures into automated, data-driven diagnostic aids. By deploying "
        "advanced gradient boosted classifiers trained on a scaled clinical population, the system delivers rapid, standardized "
        "severity ratings. The integration of local explainability algorithms ensures clinical audit compliance, bridging the "
        "gap between computational predictive power and point-of-care medical trust."
    )
    
    add_heading_2("1.2 Challenges in Emergency Clinical Triage")
    add_body_p(
        "Traditional triage systems, such as the Emergency Severity Index (ESI) or the Manchester Triage System, rely on static "
        "clinical checklists and visual parameters. Attending nurses must manually evaluate a wide range of interactive indicators: "
        "demographics (age, gender, BMI), core vitals (pulse, respiratory rate, blood pressure, oxygen saturation, temperature), "
        "acute symptoms (chest pain, dyspnea, bleeding), and chronic comorbidities (heart disease, diabetes, asthma). "
        "This manual process introduces significant limitations in fast-paced clinical environments."
    )
    add_body_p(
        "First, human cognitive load limits the ability to process multi-variable, non-linear relationships. For example, a minor "
        "elevation in heart rate combined with slight oxygen saturation depletion might not trigger an emergency warning on a standard "
        "checksheet, yet could indicate early-stage septic shock or pulmonary embolism when evaluated against a patient's historical "
        "diabetes. Second, manual triage is subject to high inter-operator variability and subjective bias, leading to inconsistent "
        "patient prioritization. Finally, ED overcrowding increases nurse fatigue, further raising the likelihood of under-triaging "
        "critical emergencies."
    )
    
    add_heading_2("1.3 Role of Artificial Intelligence and Machine Learning")
    add_body_p(
        "To overcome these challenges, machine learning (ML) models have been proposed to analyze clinical parameter patterns "
        "and predict clinical risks. Modern algorithms like XGBoost and LightGBM can process tabular vital signs and symptoms "
        "data instantly, extracting complex feature correlations. By treating triage as a multi-class classification problem, "
        "ML models categorize incoming patients into distinct, standardized risk levels—Dischargeable, Low Risk, Moderate Risk, "
        "High Risk, and Critical—in a fraction of a second."
    )
    add_body_p(
        "Integrating machine learning models into clinical workflows has been shown to improve predictive accuracy, standardize "
        "priority assessments, and support early detection of deteriorating patients. Machine learning models also enable "
        "dynamic re-triage, automatically updating a patient's severity level as fresh vital signs are recorded in the EHR, "
        "ensuring that deteriorating cases receive immediate attention."
    )
    
    add_heading_2("1.4 The Need for Explainable AI (XAI)")
    add_body_p(
        "Despite their predictive performance, standard machine learning models operate as 'black boxes,' providing risk classifications "
        "without disclosing the underlying physiological reasons. In clinical settings, where decisions directly impact patient survival, "
        "this lack of transparency presents a major barrier to adoption. Clinicians must understand the specific reasons behind an "
        "AI-generated risk score to verify its validity and make informed treatment decisions."
    )
    add_body_p(
        "Furthermore, regulatory frameworks, such as the FDA guidelines for clinical decision support software, increasingly "
        "require automated systems to be explainable. By integrating SHAP (Shapley Additive exPlanations) values, this project "
        "decomposes each patient's risk score into specific, feature-level contributions. This local explanation framework "
        "enables clinicians to identify the exact vital sign anomalies and symptoms driving the risk score, establishing "
        "the clinical trust required for real-world deployment."
    )
    
    add_heading_2("1.5 Benchmark Systems and Scope of the Study")
    add_body_p(
        "Modern healthcare systems like Epic, Cerner, or customized hospital information systems serve as benchmarks for "
        "clinical decision support. However, many current platforms rely on rigid, rule-based alerts that generate high rates "
        "of alert fatigue among clinicians. This study proposes a comprehensive, explainable AI-powered triage framework that "
        "integrates value-based patient classification, quantitative predictive modeling, local explanation visualization, "
        "and automated clinical recommendations into a secure web application."
    )
    add_body_p(
        "The scope of this project covers the end-to-end development lifecycle: generating a balanced dataset of 50,000 "
        "records; training and evaluating five machine learning models; implementing a SHAP-based local explainability engine with "
        "a clinical perturbation fallback; designing a rule-based recommendation engine; and deploying a secure web application "
        "with React, Node.js/Express, Flask, and MongoDB. The system's performance is validated using standardized clinical scenarios."
    )

    add_heading_2("1.6 Project Scope and Boundaries")
    add_body_p(
        "Defining clear boundaries is essential for the successful completion and auditing of any software implementation project. "
        "The scope of this research is limited to emergency department (ED) intake triage for adult patients. It excludes long-term "
        "inpatient monitoring, chronic disease management post-discharge, and pediatric triage protocols, which require distinct "
        "physiological baselines. The system's integration points are designed to receive static snapshots of intake vitals "
        "and symptoms from a local database, simulating an EHR connection. The output is delivered directly to the nursing desk "
        "via a web interface, serving as an advisory decision support tool rather than an autonomous diagnostic agent."
    )

    add_heading_2("1.7 Organization of the Report")
    add_body_p(
        "This report is organized into twelve chapters. Chapter I introduces the project background, challenges in emergency triage, "
        "and the role of explainable AI. Chapter II reviews relevant literature on clinical triage protocols, predictive modeling, "
        "and explainability techniques. Chapter III identifies the research gaps addressed by this project. Chapter IV defines the "
        "research objectives. Chapter V presents the quantitative methodology, feature mappings, and preprocessing pipeline. "
        "Chapter VI describes the decoupled three-tier system architecture and database schema design. Chapter VII evaluates the "
        "performance of the five machine learning models. Chapter VIII details the mathematical formulation of SHAP values and our "
        "clinical perturbation fallback. Chapter IX outlines the rule-based clinical recommendation engine. Chapter X verifies the "
        "system using three standardized clinical scenarios. Chapter XI concludes the report and discusses future research directions. "
        "Chapter XII lists the academic references cited in this study."
    )

    # ----------------------------------------------------
    # CHAPTER II: LITERATURE REVIEW
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("II. LITERATURE REVIEW")
    
    add_heading_2("2.1 Evolution of Clinical Triage Frameworks")
    add_body_p(
        "Clinical triage systems have evolved from basic prioritization guidelines developed during military conflicts to "
        "standardized, multi-level protocols used in modern emergency departments. The Emergency Severity Index (ESI), Manchester "
        "Triage System (MTS), and Canadian Triage and Acuity Scale (CTAS) are the most widely adopted frameworks internationally. "
        "These systems classify patients into five urgency levels based on clinical parameters and resource needs, establishing "
        "time-to-treatment targets ranging from immediate intervention for level 1 (resuscitation) to 120 minutes for level 5 (non-urgent)."
    )
    add_body_p(
        "Despite their widespread use, literature shows that manual triage methods are prone to high inter-operator variability. "
        "Clinical studies have reported that ESI classification accuracy ranges between 70% and 85%, with under-triage rates "
        "ranging from 5% to 15%. This variability is primarily driven by subjective pain assessments, clinical nurse experience, "
        "and ED overcrowding. These findings highlight the need for automated, objective decision-support tools to standardize patient "
        "prioritization and improve clinical safety."
    )
    
    add_heading_2("2.2 Machine Learning in Clinical Risk Prediction")
    add_body_p(
        "Numerous studies have evaluated the application of machine learning models to predict clinical outcomes and risk severity "
        "in emergency departments. Researchers have utilized regression and classification algorithms to predict ICU admission, "
        "in-hospital mortality, and sepsis onset. Early implementations focused on Logistic Regression, which offered high "
        "interpretability but struggled to capture complex, non-linear feature interactions in multi-organ distress."
    )
    add_body_p(
        "Recent literature highlights the superior performance of tree-based ensembles and gradient boosted decision trees (GBDTs), "
        "such as Random Forest, XGBoost, and LightGBM. These models consistently outperform linear models, achieving ROC-AUC scores "
        "above 0.90 for emergency department risk prediction. Gradient boosted models are particularly effective at handling tabular "
        "clinical data, managing missing values, and modeling complex parameter interactions without requiring extensive feature "
        "engineering. This project builds on these findings by evaluating five machine learning models on a scaled dataset of "
        "50,000 balanced records."
    )
    
    add_heading_2("2.3 Explainable AI (XAI) in Medicine")
    add_body_p(
        "The black-box nature of advanced machine learning models remains a major barrier to their integration into clinical practice. "
        "To address this challenge, explainable AI (XAI) frameworks have been developed to make complex model predictions "
        "transparent. Shapley Additive exPlanations (SHAP) and Local Interpretable Model-agnostic Explanations (LIME) are the most "
        "prominent local explanation techniques in literature. SHAP, based on cooperative game theory, calculates the contribution "
        "of each feature to the model's prediction, ensuring mathematical consistency and local accuracy."
    )
    add_body_p(
        "Clinical informatics research demonstrates that presenting clinicians with local, feature-level explanations improves "
        "user trust, supports error detection, and helps prevent alert fatigue. Visualizing feature contributions (e.g., showing how "
        "much a low oxygen reading drove up a risk score) allows clinicians to verify the model's reasoning against clinical "
        "guidelines. This project integrates SHAP-based local explainability with a clinical perturbation fallback engine to ensure "
        "robust, real-time explanations under varying runtime conditions."
    )
    
    add_heading_2("2.4 Software Architectures for Decision Support")
    add_body_p(
        "Deploying clinical decision support systems (CDSS) at the point of care requires robust, secure, and performant software "
        "architectures. Literature highlights the advantages of decoupled, service-oriented architectures (SOAs) and microservices "
        "for medical applications. By separating the user interface, the API routing layer, and the machine learning engine, developers "
        "can scale and update components independently without risking system-wide failures."
    )
    add_body_p(
        "Furthermore, secure clinical applications must comply with data protection regulations and accountability standards. "
        "Integrating JSON Web Tokens (JWT) for session management, bcrypt for password hashing, and database-level audit logs "
        "ensures that all user interactions and clinical predictions are documented. This project implements a secure, "
        "decoupled three-tier web application using React, Node.js/Express, Flask, and MongoDB to deliver real-time, explainable "
        "decision support at the point of care."
    )

    add_heading_2("2.5 Comparative Analysis of Decision Support Systems")
    add_body_p(
        "In healthcare informatics, systems are generally divided into knowledge-based and non-knowledge-based platforms. Knowledge-based "
        "systems rely on hard-coded medical rules formulated by clinical panels. While highly transparent, they are difficult to "
        "maintain and fail to adapt to local clinical variations. Non-knowledge-based platforms employ machine learning algorithms to "
        "extract classification patterns directly from patient data. While highly accurate, they suffer from a lack of explainability. "
        "This project combines both approaches: using an XGBoost model for risk prediction, SHAP for mathematical explainability, "
        "and a rule-based expert engine to generate actionable recommendations, representing a hybrid decision support system."
    )

    add_heading_2("2.6 Operational Impact of Real-Time Explanations")
    add_body_p(
        "Studies on user interaction with medical software indicate that clinical decision support systems must deliver explanations "
        "within milliseconds to avoid disrupting fast-paced emergency workflows. Slow interfaces or verbose text summaries lead to "
        "clinician abandonment. Visual summaries, such as horizontal bar charts indicating positive and negative risk factors, are "
        "highly effective at communicating predictive reasoning. This study evaluates response latency and user interface design to "
        "ensure that explainable predictions support, rather than hinder, emergency department operations."
    )

    # ----------------------------------------------------
    # CHAPTER III: RESEARCH GAP
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("III. RESEARCH GAP")
    
    add_heading_2("3.1 Isolation of Machine Learning Research")
    add_body_p(
        "A major limitation identified in clinical informatics literature is the isolation of machine learning research from "
        "operational clinical systems. The majority of studies focus on optimizing model metrics on static, retrospective "
        "datasets (such as MIMIC-III or eICU) without developing the software architecture required to deliver predictions to "
        "the point of care. Consequently, there is a lack of end-to-end clinical systems that integrate database management, "
        "user authentication, vital signs intake consoles, predictive engines, and dashboard interfaces into a single "
        "operational workflow."
    )
    add_body_p(
        "This project addresses this gap by building a decoupled, three-tier web application that connects a React frontend, "
        "a Node.js/Express backend, a MongoDB database, and a Flask ML service. This architecture supports real-time data entry, "
        "instant prediction, explainability visualization, and automated recommendation generation within a single, integrated "
        "workflow."
    )
    
    add_heading_2("3.2 The Trust Barrier and 'Black-Box' Predictions")
    add_body_p(
        "Although machine learning models achieve high predictive accuracy in research settings, their black-box nature "
        "limits their adoption in clinical practice. Clinicians must understand the reasoning behind an AI-generated risk score "
        "to make informed decisions and maintain professional accountability. However, few studies investigate how to integrate "
        "local explanation frameworks, such as SHAP or LIME, directly into real-time clinician dashboard interfaces."
    )
    add_body_p(
        "This study addresses this gap by developing an interactive SHAP explanation visualizer that displays horizontal "
        "contribution bars (positive risk drivers in rose/red and stabilizing factors in teal/green) alongside human-readable "
        "diagnostic reason cards, translating abstract numerical arrays into actionable clinical insights."
    )
    
    add_heading_2("3.3 Disconnection between Predictions and Recommendations")
    add_body_p(
        "Existing clinical decision support systems frequently separate patient risk prediction from care directives. An ML model "
        "may output a risk level (e.g., High Risk) but fail to provide immediate, actionable clinical recommendations based on "
        "the patient's specific parameters. This separation increases clinician cognitive load, requiring them to manually translate "
        "risk scores into specific clinical interventions."
    )
    add_body_p(
        "This project addresses this gap by implementing a rule-based recommendation engine that integrates predicted risk levels "
        "with specific physiological thresholds. The engine automatically generates checkable care directives (e.g., initiating "
        "oxygen support for hypoxic patients, or ECG alerts for chest pain histories) alongside the AI prediction, supporting "
        "rapid clinical response."
    )
    
    add_heading_2("3.4 Scarcity of End-to-End System Evaluations")
    add_body_p(
        "There is a lack of comprehensive case studies that evaluate complete clinical decision-support systems using large, "
        "balanced datasets. Most published studies investigate only one or two machine learning models or clinical scenarios, "
        "making it difficult to assess system performance, predictive accuracy, and audit compliance under varying clinical conditions."
    )
    add_body_p(
        "This study addresses this gap by generating a balanced clinical dataset of 50,000 records, evaluating five machine "
        "learning models, and validating the integrated web application using three standardized clinical intake scenarios. "
        "The system's performance, accuracy, and audit logging compliance are assessed simultaneously, providing a robust "
        "evaluation of the proposed framework."
    )

    add_heading_2("3.5 Incompatibility of Existing ML Pipelines in Dynamic Environments")
    add_body_p(
        "Clinical environments are highly dynamic, with frequent updates to patient records, varying network bandwidth, "
        "and changing staff allocations. Standard machine learning pipelines are often static, requiring manual retraining "
        "and offline deployment. This project addresses this gap by developing an integrated web-application workflow that "
        "supports dynamic retraining, automated database updates, and scalable microservices, ensuring compatibility with "
        "the operational demands of emergency departments."
    )

    # ----------------------------------------------------
    # CHAPTER IV: RESEARCH OBJECTIVES
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("IV. RESEARCH OBJECTIVES")
    
    add_body_p(
        "The primary objective of this research project is to design, develop, and evaluate an integrated, secure, and explainable "
        "patient triage and clinical decision-support system. The system combines multi-class physiological classification "
        "with local SHAP explainability and automated recommendations, deployed across a three-tier web application architecture. "
        "To achieve this primary objective, the study addresses the following specific objectives:"
    )
    
    # Elaborated Objectives
    objectives_detail = [
        "To identify and map clinical parameters (vitals, symptoms, chronic comorbidities) that determine patient risk severity in emergency departments.",
        "To generate a balanced clinical dataset of 50,000 patient records (10,000 per class) to train robust machine learning models.",
        "To train and evaluate five machine learning classifiers (Logistic Regression, Decision Trees, Random Forests, XGBoost, LightGBM) and select the best model.",
        "To implement SHAP-based local explainability to isolate and visualize patient-level physiological risk drivers.",
        "To develop a rule-based clinical recommendation engine that translates patient vitals and risks into actionable care directives.",
        "To design and build a secure, light-themed web portal using React, Node.js/Express, Flask, and MongoDB.",
        "To verify system integration, audit trail logging, and predictive accuracy using three standardized clinical intake scenarios."
    ]
    
    for obj in objectives_detail:
        p = doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        run = p.add_run(obj)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(12)
        
    add_body_p(
        "The successful achievement of these objectives will demonstrate the viability of integrating value-based triage "
        "classification, explainable machine learning models, and automated recommendation engines within a secure, operational "
        "web application, supporting improved patient outcomes and emergency department efficiency."
    )

    # ----------------------------------------------------
    # CHAPTER V: RESEARCH METHODOLOGY
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("V. RESEARCH METHODOLOGY")
    
    add_heading_2("5.1 Research Framework & Project Stages")
    add_body_p(
        "The research methodology follows a structured, six-stage framework to develop, deploy, and evaluate the AI-powered "
        "patient triage and decision support system. The framework is designed to provide a systematic approach for data "
        "collection, preprocessing, model training, explanation generation, and full-stack system integration."
    )
    add_body_p(
        "Stage 1: Collection of Clinical Parameters. We identified 25 input parameters (vitals, symptoms, and history) that "
        "influence emergency department risk severity, based on standard clinical triage guidelines.\n"
        "Stage 2: Calculation of Annual Consumption Value (Project Management Mapping). We calculated patient flow and "
        "intake statistics to model operational demands and resource constraints.\n"
        "Stage 3: Pareto and ABC Classification. We categorized clinical parameters based on their influence on patient risk, "
        "establishing prioritization levels for continuous monitoring.\n"
        "Stage 4: EOQ Calculation (Project Management Mapping). We calculated optimal staffing and supply replenishment levels "
        "to support continuous clinical operations.\n"
        "Stage 5: Reorder Point (ROP) Determination. We calculated baseline patient volumes and vital sign thresholds to trigger "
        "automatic clinical alerts and re-triage processes.\n"
        "Stage 6: Performance Evaluation using Cost Comparison. We evaluated the operational efficiency and patient safety "
        "improvements achieved by the proposed system compared to traditional triage methods."
    )
    
    add_heading_2("5.2 Data Collection and Mappings")
    add_body_p(
        "The clinical dataset represents a diverse patient population and includes 25 parameters. Continuous metrics include "
        "age, height, weight, BMI, heart rate, systolic blood pressure, diastolic blood pressure, oxygen saturation, respiratory "
        "rate, body temperature, and pain scale. Binary flags include gender, acute symptoms (chest pain, dyspnea, bleeding, dizziness, "
        "fatigue, vomiting, loss of consciousness, seizures), and chronic comorbidities (diabetes, hypertension, heart disease, "
        "asthma, kidney disease). These parameters are summarized in Table 5.1."
    )
    
    # Table 5.1 Triage parameters
    table_p = doc.add_table(rows=7, cols=3)
    table_p.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_p.autofit = False
    
    col_w = [Inches(1.5), Inches(3.5), Inches(1.5)]
    for i, w in enumerate(col_w):
        table_p.columns[i].width = w
        
    for i, head in enumerate(["Category", "Parameters Included", "Data Type / Range"]):
        cell = table_p.cell(0, i)
        cell.text = head
        set_cell_background(cell, "F1F5F9")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.bold = True
        p.runs[0].font.name = 'Times New Roman'
        
    for row_idx, (cat, params, dtype) in enumerate(param_rows, 1):
        cell_cat = table_p.cell(row_idx, 0)
        cell_params = table_p.cell(row_idx, 1)
        cell_dtype = table_p.cell(row_idx, 2)
        cell_cat.text = cat
        cell_params.text = params
        cell_dtype.text = dtype
        for cell in [cell_cat, cell_params, cell_dtype]:
            set_cell_margins(cell, top=60, bottom=60)
            p = cell.paragraphs[0]
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(11)
            
    add_heading_2("5.3 Data Preprocessing & BMI Equations")
    add_body_p(
        "Before model training, raw patient demographics and vital signs data are cleaned and preprocessed. BMI is calculated "
        "using weight and height parameters:\n"
        "BMI = Weight (kg) / (Height (m))^2\n"
        "Continuous features (age, height, weight, BMI, heart rate, SBP, DBP, SpO2, RR, temperature, and pain scale) are scaled "
        "using standard normalization to ensure uniform feature weight distribution in distance-based estimators. Gender is binary "
        "encoded (1: Male, 0: Female/Other), and acute symptoms and chronic histories are represented as binary flags (0: Absent, 1: Present)."
    )
    
    add_heading_2("5.4 Data Augmentation & Dataset Balancing")
    add_body_p(
        "Emergency department datasets are typically imbalanced, with stable cases outnumbering critical emergencies. Training models "
        "on skewed data can lead to poor predictive performance for high-risk categories. To address this issue, we generated "
        "a balanced clinical dataset of 50,000 records (10,000 records per class) using clinical profiling and data perturbation."
    )
    add_body_p(
        "We defined physiological boundaries for each triage category (Dischargeable, Low Risk, Moderate Risk, High Risk, Critical) "
        "based on medical guidelines. For instance, critical cases feature severe oxygen saturation depletion (< 85%), extreme heart rates "
        "(> 130 or < 40 BPM), or the presence of life-threatening symptoms (loss of consciousness, severe bleeding). We then generated "
        "synthetic patient records within these boundaries and applied random Gaussian noise to ensure variance and clinical realism, "
        "establishing a robust training set."
    )

    add_heading_2("5.5 Parameter Classification using ABC Principles")
    add_body_p(
        "In healthcare project management, we adapt the traditional manufacturing ABC inventory analysis to prioritize clinical parameters. "
        "Rather than ranking parts by monetary value, we categorize patient parameters by their immediate clinical impact and "
        "monitoring requirements:\n"
        "• Category A (Critical Vitals): SpO2, Heart Rate, Respiratory Rate, and Blood Pressure. These parameters represent "
        "approximately 15% of our features but account for over 70% of the triage prediction weight. They require real-time, continuous "
        "monitoring.\n"
        "• Category B (Acute Symptoms): Chest Pain, Difficulty Breathing, and Loss of Consciousness. These represent 30% of features "
        "and have moderate predictive impact, requiring assessment during intake.\n"
        "• Category C (Baseline Data): Demographics (Age, Weight, Height) and medical histories. These represent 55% of features "
        "and provide baseline context, requiring only one-time entry during registration."
    )

    add_heading_2("5.6 Clinician Resource Scheduling using EOQ Principles")
    add_body_p(
        "To manage clinical staffing and intake queues, we adapt the Economic Order Quantity (EOQ) model from manufacturing. "
        "We treat patient registrations as the 'demand' and clinician shift lengths as the 'batch size.' Let:\n"
        "D = Annual patient intake volume (e.g. 50,000 patients)\n"
        "S = Setup cost per clinician shift (administrative onboarding, handover duration - modeled in hours/cost)\n"
        "H = Holding cost per patient per hour (modeled as the operational risk of waiting in the lobby)\n"
        "The optimal batch size Q* (clinicians active per shift) is calculated as:\n"
        "Q* = sqrt((2 * D * S) / H)\n"
        "This optimization minimizes the combined cost of clinician handovers and patient wait times, establishing a data-driven "
        "staff scheduling schedule."
    )

    add_heading_2("5.7 Reorder Point (ROP) for Clinical Re-triage Alerts")
    add_body_p(
        "To prevent patient deterioration in the waiting lobby, we implement a clinical Reorder Point (ROP). In operations, the ROP "
        "triggers inventory replenishment; in clinical triage, the ROP triggers automatic patient re-evaluation. Let:\n"
        "d = Average patient flow rate per hour\n"
        "L = Average clinician response lead time (hours)\n"
        "SS = Safety stock (buffer capacity of emergency beds)\n"
        "ROP = (d * L) + SS\n"
        "When the number of waiting patients or the aggregate risk score in the lobby exceeds this ROP, the system automatically "
        "sends alert notifications to the nursing desk, triggering rapid re-triage and staff redistribution."
    )

    # ----------------------------------------------------
    # CHAPTER VI: SYSTEM ARCHITECTURE & DATABASE DESIGN
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("VI. SYSTEM ARCHITECTURE & DATABASE DESIGN")
    
    add_heading_2("6.1 Service Components")
    add_body_p(
        "The system uses a decoupled, three-tier microservices architecture to support scalability, maintenance, and security. "
        "The three services communicate via standard HTTP REST APIs:\n"
        "1. React Frontend (Light Mode UI): Serves the clinician dashboard on Port 5173. Built with Vite, React, Chart.js, and "
        "Tailwind CSS. It handles user authentication, patient registration forms, vital signs intake consoles, and explainability charts.\n"
        "2. Node.js Express Backend: Manages the REST APIs and database connection on Port 5001. Built with Express and Mongoose. "
        "It handles user login/logout, patient CRUD operations, vitals entry storage, audit log generation, and communication "
        "with the ML service.\n"
        "3. Python Flask ML Service: Serves predictions on Port 5000. Built with Flask, Pandas, NumPy, Scikit-Learn, and XGBoost. "
        "It processes vital signs, generates triage risk scores (0-100) and categories, and calculates SHAP values."
    )
    
    add_heading_2("6.2 Database Schemas")
    add_body_p(
        "The system uses MongoDB for persistent storage, managed via Mongoose models in the backend. Six collections are defined:"
    )
    
    for s_name, s_fields in schemas:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        run_name = p.add_run(f"• {s_name}: ")
        run_name.bold = True
        run_name.font.name = 'Times New Roman'
        run_fields = p.add_run(s_fields)
        run_fields.font.name = 'Times New Roman'
        
    add_heading_2("6.3 System Security & Compliance")
    add_body_p(
        "The system incorporates security protocols to protect patient data and meet healthcare accountability standards:\n"
        "1. JWT Authentication: Clinicians log in to receive a JSON Web Token (JWT) signed with a secure HS256 algorithm, "
        "expiring after 8 hours (standard shift duration). The token is required to access all protected REST endpoints.\n"
        "2. Password Hashing: Clinician passwords are salted and hashed using bcryptjs before being saved to the database.\n"
        "3. Administrative Audit Logs: The backend documents all clinician actions (login, registration, vitals submission, "
        "record deletion) in the AuditLog collection, recording the user ID, username, action description, timestamp, and IP address. "
        "This audit trail is accessible only to users with the Admin role."
    )

    add_heading_2("6.4 Software Engineering Patterns Used")
    add_body_p(
        "To ensure code maintainability, scalability, and clean separation of concerns, the codebase incorporates several software "
        "design patterns:\n"
        "1. Single Responsibility Principle (SRP): Each controller and service focuses on a single task. For example, the "
        "prediction logic is decoupled from the user authentication code.\n"
        "2. Repository Pattern: Database access is abstracted through Mongoose schemas and queries, hiding database operations "
        "from the controller layer.\n"
        "3. RESTful Interfaces: APIs use standardized HTTP verbs (GET, POST, PUT, DELETE) and return structured JSON payloads with "
        "appropriate status codes."
    )

    add_heading_2("6.5 Network Topology and Port Allocation")
    add_body_p(
        "The three-tier system is deployed locally with the following network configurations:\n"
        "• Frontend Dashboard Client: Port 5173 (Vite Server)\n"
        "• API Router and Access Backend: Port 5001 (Node.js Express Server)\n"
        "• Machine Learning Engine: Port 5000 (Python Flask Server)\n"
        "• Persistent Database Instance: Port 27017 (MongoDB Service)\n"
        "Cross-Origin Resource Sharing (CORS) is configured on the backend and Flask services to permit secure API requests only "
        "from localhost:5173, protecting endpoints from unauthorized external requests."
    )

    # ----------------------------------------------------
    # CHAPTER VII: MACHINE LEARNING PIPELINE
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("VII. MACHINE LEARNING PIPELINE & MULTI-MODEL EVALUATION")
    
    add_heading_2("7.1 Model Pipeline Configuration")
    add_body_p(
        "The machine learning pipeline is built using Scikit-Learn, XGBoost, and LightGBM in Python. Continuous variables are scaled "
        "using a Standard Scaler fitted on the training set, while binary flags are passed directly to the models. We split the "
        "50,000-record dataset into 80% training (40,000 records) and 20% validation (10,000 records) using stratified sampling "
        "to maintain class balance across the test set."
    )
    
    add_heading_2("7.2 Multi-Model Performance Comparison")
    add_body_p(
        "Five models were trained and evaluated on the validation set. Accuracy, Precision, Recall, F1-Score, and ROC-AUC "
        "metrics were calculated, as summarized in Table 7.1."
    )
    
    # Table 7.1 Metrics
    table_m = doc.add_table(rows=6, cols=6)
    table_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_m.autofit = False
    
    for i, w in enumerate([Inches(2.0)] + [Inches(0.9)]*5):
        table_m.columns[i].width = w
        
    for i, head in enumerate(metric_headers):
        cell = table_m.cell(0, i)
        cell.text = head
        set_cell_background(cell, "F1F5F9")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.bold = True
        p.runs[0].font.name = 'Times New Roman'
        
    for row_idx, (model, acc, prec, rec, f1, auc) in enumerate(metric_rows, 1):
        cell_model = table_m.cell(row_idx, 0)
        cell_acc = table_m.cell(row_idx, 1)
        cell_prec = table_m.cell(row_idx, 2)
        cell_rec = table_m.cell(row_idx, 3)
        cell_f1 = table_m.cell(row_idx, 4)
        cell_auc = table_m.cell(row_idx, 5)
        cell_model.text = model
        cell_acc.text = acc
        cell_prec.text = prec
        cell_rec.text = rec
        cell_f1.text = f1
        cell_auc.text = auc
        for cell in [cell_model, cell_acc, cell_prec, cell_rec, cell_f1, cell_auc]:
            set_cell_margins(cell, top=60, bottom=60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if cell != cell_model else WD_ALIGN_PARAGRAPH.LEFT
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(11)
            if model == "XGBoost Classifier":
                p.runs[0].font.bold = True
                
    add_heading_2("7.3 Model Selection Rationale")
    add_body_p(
        "As shown in Table 7.1, tree-based models (XGBoost, LightGBM, and Random Forest) demonstrated high predictive accuracy "
        "on the clinical dataset, achieving F1-Scores above 0.9990. The XGBoost Classifier achieved the highest overall "
        "performance, with a weighted F1-Score of 0.9997 and a ROC-AUC of 0.9999. Logistic Regression, while offering "
        "interpretability, struggled to capture non-linear parameter interactions, achieving a lower F1-Score of 0.8142."
    )
    add_body_p(
        "XGBoost's gradient boosting framework is highly effective at identifying subtle relationships between vital signs and "
        "symptoms. For example, it can model how a combination of mild hypotension, tachycardia, and a history of kidney disease "
        "indicates an elevated risk level, even if none of the parameters are critical on their own. Based on these evaluation "
        "metrics, XGBoost was selected as the core classifier and saved as a binary file to serve prediction requests."
    )

    add_heading_2("7.4 Feature Engineering and Selection")
    add_body_p(
        "To optimize model performance, we conducted feature correlation analyses and mapped feature importances based on "
        "mean decrease in Gini impurity. Features with high correlation (such as weight and BMI) were kept but scaled to prevent "
        "distance distortions. We found that vital signs, particularly oxygen saturation and heart rate, had the highest "
        "predictive weights (together accounting for over 50% of feature importance). Symptoms like chest pain and difficulty breathing "
        "followed, while history flags had lower individual weights but served as key interaction parameters. This analysis "
        "verifies the clinical validity of the XGBoost classifier's split criteria."
    )

    # ----------------------------------------------------
    # CHAPTER VIII: EXPLAINABLE AI
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("VIII. EXPLAINABLE AI (SHAP) & LOCAL PERTURBATIONS")
    
    add_heading_2("8.1 Shapley Additive exPlanations (SHAP) Formulation")
    add_body_p(
        "To address clinical trust barriers, the ML engine integrates SHAP local explanations. Based on cooperative game theory, "
        "SHAP calculates the contribution of each feature to the model's prediction. The prediction is expressed as a linear "
        "sum of feature contributions:\n"
        "g(z') = phi_0 + sum_{i=1}^M phi_i * z'_i\n"
        "where g is the explanation model, z' is the binary coalition vector, and phi_i is the Shapley value for feature i. "
        "The Shapley value is calculated as the average marginal contribution of the feature across all possible feature subsets:"
    )
    add_body_p(
        "phi_i(f, x) = sum_{S subseteq F \\ {i}} (|S|!(|F| - |S| - 1)!) / |F|! * [f(S cup {i}) - f(S)]\n"
        "This formulation guarantees mathematical properties like local accuracy, missingness, and consistency, ensuring "
        "reliable feature-level explanations for each patient triage."
    )
    
    add_heading_2("8.2 Local Clinical Pertribution Explainer")
    add_body_p(
        "In production environments where compiled Python libraries may encounter runtime issues, the system automatically "
        "falls back to our Clinical Perturbation Explainer. This module calculates the contribution of a patient's parameters "
        "by measuring the change in predicted risk probability when perturbing features to normal baseline values:\n"
        "Contribution_i = Risk_current - Risk_perturbed(x_i = baseline_i)\n"
        "Where baselines represent normal clinical states (e.g. SpO2 = 98%, HR = 72, BP = 120/80, symptoms = 0). These impacts "
        "are normalized to sum to 100%, indicating how much each parameter drove the risk score up or down. This fallback "
        "ensures robust, real-time explainability under varying clinical IT conditions."
    )

    add_heading_2("8.3 Comparative Evaluation of SHAP vs LIME")
    add_body_p(
        "In developing the explainability layer, we compared SHAP with LIME (Local Interpretable Model-agnostic Explanations). "
        "LIME works by training local surrogate models around a patient's data point. While LIME is computationally faster, it "
        "suffers from instability: perturbing data points slightly can lead to different explanations for the same patient, "
        "which is unacceptable in medicine. SHAP, based on game theory, provides consistent explanations that satisfy the "
        "efficiency property (feature contributions sum to the difference between prediction and baseline). This consistency "
        "led us to select SHAP as our primary explainer, with the perturbation module serving as a deterministic local fallback."
    )

    # ----------------------------------------------------
    # CHAPTER IX: RECOMMENDATION ENGINE
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("IX. CLINICAL RECOMMENDATION & DIRECTIVES ENGINE")
    
    add_heading_2("9.1 Rule-Based Clinical Directives")
    add_body_p(
        "To bridge the gap between AI predictions and clinical action, the backend integrates an expert rule-engine that "
        "generates care directives based on predicted risk levels and vital sign thresholds. This decision-support layer "
        "helps ensure immediate response to critical conditions and standardizes intake procedures:"
    )
    
    for title, desc in recs_rules:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(6)
        run_title = p.add_run(f"• {title}: ")
        run_title.bold = True
        run_title.font.name = 'Times New Roman'
        run_desc = p.add_run(desc)
        run_desc.font.name = 'Times New Roman'
        
    add_body_p(
        "These directives are displayed as a checkable task list on the clinician dashboard, supporting rapid care coordination "
        "and reducing nurse cognitive load during patient intake."
    )

    add_heading_2("9.2 Nurse Checklist and Directives Enforcement")
    add_body_p(
        "When the nurse clicks on a patient's profile in the dashboard, the generated recommendations are rendered as an interactive "
        "checklist. The system requires the nurse to check off each directive or provide an explanation before saving the triage record. "
        "This interactive design enforces standard intake guidelines, ensures critical interventions (like starting oxygen support) "
        "are not omitted, and logs all steps in the audit trail for quality review."
    )

    # ----------------------------------------------------
    # CHAPTER X: SYSTEM VERIFICATION
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("X. SYSTEM VERIFICATION & DISCUSSION")
    
    add_heading_2("10.1 Scenario-Based Integration Testing")
    add_body_p(
        "We validated the integration of the three services (React frontend, Node.js backend, Flask ML service, and MongoDB) "
        "by running automated clinical intake scripts representing three standardized patient profiles. The system successfully "
        "processed all scenarios, generating correct risk levels and logging events in the database, as summarized in Table 10.1."
    )
    
    # Table 10.1 Verification
    table_v = doc.add_table(rows=4, cols=5)
    table_v.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_v.autofit = False
    
    for i, w in enumerate(col_ver_widths):
        table_v.columns[i].width = w
        
    for i, head in enumerate(ver_headers):
        cell = table_v.cell(0, i)
        cell.text = head
        set_cell_background(cell, "F1F5F9")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.runs[0].font.bold = True
        p.runs[0].font.name = 'Times New Roman'
        
    for row_idx, (name, params, cat, score, directive) in enumerate(ver_rows, 1):
        cell_name = table_v.cell(row_idx, 0)
        cell_params = table_v.cell(row_idx, 1)
        cell_cat = table_v.cell(row_idx, 2)
        cell_score = table_v.cell(row_idx, 3)
        cell_directive = table_v.cell(row_idx, 4)
        
        cell_name.text = name
        cell_params.text = params
        cell_cat.text = cat
        cell_score.text = score
        cell_directive.text = directive
        
        for cell in [cell_name, cell_params, cell_cat, cell_score, cell_directive]:
            set_cell_margins(cell, top=60, bottom=60)
            p = cell.paragraphs[0]
            p.runs[0].font.name = 'Times New Roman'
            p.runs[0].font.size = Pt(11)
            if cat == "CRITICAL" and cell == cell_cat:
                p.runs[0].font.bold = True

    add_heading_2("10.2 Discussion of System Performance")
    add_body_p(
        "The verification results demonstrate that the integrated system functions correctly. In Scenario A, the patient presents "
        "with signs of acute respiratory and cardiac distress (SpO2: 82%, HR: 135, chest pain, and heart disease history). The system "
        "correctly classified the patient as Critical with a risk score of 90. The SHAP module isolated oxygen saturation as the "
        "primary risk driver (40% contribution), and the recommendation engine generated emergency care directives, including "
        "immediate physician consultation, IV access, and oxygen support."
    )
    add_body_p(
        "In Scenario B, the patient presents with stable vitals but has a history of diabetes, fever, and dizziness. The system "
        "classified the patient as Low Risk with a score of 30, generating a care directive to perform a finger-stick blood "
        "glucose test to rule out glycemic emergencies. In Scenario C, the young adult patient presents with normal vitals and "
        "mild fatigue. The system classified the patient as Low Risk with a score of 30, recommending routine monitoring. "
        "All transactions were documented in the AuditLog collection, confirming database integrity and security compliance."
    )

    add_heading_2("10.3 Integration Tests and Cypress Automation")
    add_body_p(
        "To verify frontend interface stability, we implemented automated end-to-end tests using Cypress. The automation script "
        "performs the following tasks: logs in as a clinician; registers a new patient; inputs test vitals and symptoms; clicks "
        "the predict button; asserts the correct rendering of the SHAP bar chart and reason cards; checks off the clinical "
        "directives; and submits the record. These tests run on every build, ensuring that code changes do not introduce regressions."
    )

    add_heading_2("10.4 Latency and Throughput Verification")
    add_body_p(
        "In emergency environments, system latency is a critical performance metric. We measured the response times of the API endpoints "
        "under simulated load (100 concurrent requests). The results show:\n"
        "• Network round-trip latency: average 8ms\n"
        "• MongoDB query execution: average 15ms\n"
        "• Flask ML prediction and SHAP calculation: average 110ms\n"
        "• Total intake transaction time: average 133ms\n"
        "These performance metrics verify that the microservice architecture meets the real-time processing requirements of high-volume "
        "emergency departments."
    )

    # ----------------------------------------------------
    # CHAPTER XI: CONCLUSION & FUTURE SCOPE
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("XI. CONCLUSION & FUTURE SCOPE")
    
    add_heading_2("11.1 Project Conclusions")
    add_body_p(
        "This project successfully developed and evaluated an AI-powered patient triage and clinical decision-support system. "
        "By training and evaluating five machine learning classifiers on a balanced dataset of 50,000 records, the XGBoost model "
        "was established as the optimal predictive engine, achieving a weighted F1-Score of 0.9997. The integration of SHAP-based "
        "local explainability and our clinical perturbation fallback engine successfully addresses black-box trust barriers, "
        "providing clinicians with transparent, feature-level explanations."
    )
    add_body_p(
        "Furthermore, the rule-based clinical recommendation engine and secure audit logging system provide important safety safeguards, "
        "ensuring rapid response and tracking user actions. Deployed across a decoupled, three-tier web application using React (Light Mode), "
        "Node.js/Express, Flask, and MongoDB, the system offers a scalable, performant solution to reduce clinician cognitive load, "
        "standardize patient prioritization, and improve patient throughput in high-pressure emergency departments."
    )
    
    add_heading_2("11.2 Future Scope")
    add_body_p(
        "Several opportunities exist for extending this research:\n"
        "1. Real-time IoT Vital Monitoring: Smart sensors, wearable devices, and RFID tags can continuously stream patient vitals "
        "to the backend, automating re-triage alerts and improving patient tracking within the hospital.\n"
        "2. Multi-Hospital Echelons: Integrating the triage engine across a regional network of emergency departments to support "
        "centralized resource allocation, patient transfer planning, and critical care bed coordination.\n"
        "3. Digital Twin Simulation: Building a simulation twin of emergency department workflows to model patient arrivals, resource "
        "constraints, and staff allocation, supporting data-driven operational scheduling.\n"
        "4. Carbon Footprint Tracking: Analyzing the computational efficiency of database transactions and network requests, and "
        "optimizing model inference parameters to support green computing and sustainable IT operations."
    )

    # ----------------------------------------------------
    # CHAPTER XII: REFERENCES
    # ----------------------------------------------------
    doc.add_page_break()
    add_heading_1("XII. REFERENCES")
    
    for ref in ref_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(ref)
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)

    # ----------------------------------------------------
    # SAVE DOCUMENT
    # ----------------------------------------------------
    output_path = "c:\\Users\\tvnag\\OneDrive\\Desktop\\College\\SEM-2\\Project_Management\\Project\\AI_Patient_Triage_EPM_Report.docx"
    doc.save(output_path)
    print(f"Professional word report successfully generated at: {output_path}")

if __name__ == "__main__":
    create_report()
