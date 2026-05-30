"""
generate_resumes.py
One-off helper script to create DOCX and PDF resume files in the resumes/ directory.
Run once from the scripts/ directory:
    python3 generate_resumes.py
"""
from pathlib import Path

# ---------------------------------------------------------------------------
# DOCX resumes
# ---------------------------------------------------------------------------
try:
    from docx import Document
    from docx.shared import Pt

    RESUMES_DIR = Path(__file__).parent / "resumes"
    RESUMES_DIR.mkdir(exist_ok=True)

    def make_docx(filename: str, sections: list[tuple[str, str]]) -> None:
        doc = Document()
        for heading_level, text in sections:
            if heading_level == 0:
                doc.add_heading(text, level=0)
            elif heading_level == 1:
                doc.add_heading(text, level=1)
            else:
                doc.add_paragraph(text)
        doc.save(RESUMES_DIR / filename)
        print(f"Created {filename}")

    # --- Bob Smith — Java + Spring Boot ---
    make_docx(
        "resume_bob_smith.docx",
        [
            (0, "Bob Smith"),
            (-1, "Email: bob.smith@example.com | Phone: +1-555-201-0001 | GitHub: github.com/bobsmith"),
            (1, "Summary"),
            (-1, "Senior Java Developer with 8 years of experience designing enterprise-grade "
                 "microservices using Spring Boot, Kafka, and Docker. Strong SQL and REST API skills."),
            (1, "Skills"),
            (-1, "Java, Spring Boot, Spring MVC, Kafka, Microservices, Docker, Kubernetes, "
                 "SQL, PostgreSQL, Hibernate, REST APIs, JUnit, Maven, Git, AWS"),
            (1, "Work Experience"),
            (-1, "Principal Java Engineer at EnterpriseCore Ltd. | 2020 – Present\n"
                 "- Designed 15+ Spring Boot microservices deployed on Kubernetes.\n"
                 "- Built event-driven architectures using Apache Kafka for real-time order processing.\n"
                 "- Optimised SQL queries on PostgreSQL, reducing query time by 60%."),
            (-1, "Java Developer at LogicSoft Solutions | 2016 – 2020\n"
                 "- Developed RESTful APIs using Spring MVC and Hibernate ORM.\n"
                 "- Wrote comprehensive JUnit test suites achieving 90% code coverage.\n"
                 "- Collaborated with DevOps to deploy services on AWS EC2."),
            (1, "Education"),
            (-1, "B.Sc. Computer Science, Georgia Tech, 2016"),
            (1, "Certifications"),
            (-1, "Oracle Certified Professional: Java SE 17, 2023\nAWS Certified Solutions Architect – Associate, 2022"),
        ],
    )

    # --- Eva Brown — Python + Django + React ---
    make_docx(
        "resume_eva_brown.docx",
        [
            (0, "Eva Brown"),
            (-1, "Email: eva.brown@example.com | Phone: +1-555-202-0002 | GitHub: github.com/evabrown"),
            (1, "Summary"),
            (-1, "Versatile Full-Stack Developer specialising in Python (Django/DRF) backends and "
                 "React frontends. Passionate about clean APIs, TDD, and scalable architecture."),
            (1, "Skills"),
            (-1, "Python, Django, Django REST Framework, React, TypeScript, PostgreSQL, Redis, "
                 "Celery, Docker, CI/CD (GitHub Actions), Jest, pytest, Git, AWS S3"),
            (1, "Work Experience"),
            (-1, "Full-Stack Engineer at GreenTech Platforms | 2022 – Present\n"
                 "- Built a SaaS platform using Django REST Framework and React, serving 50K users.\n"
                 "- Implemented async task queues with Celery and Redis for email and report generation.\n"
                 "- Wrote pytest test suites; maintained >85% code coverage on all Django apps."),
            (-1, "Backend Developer at CodeBridge Ltd. | 2019 – 2022\n"
                 "- Developed RESTful APIs in Python/Django consumed by mobile and web clients.\n"
                 "- Managed PostgreSQL schema migrations and query optimisation.\n"
                 "- Set up GitHub Actions CI/CD pipelines for automated testing and deployment."),
            (1, "Education"),
            (-1, "B.Sc. Software Engineering, University of Edinburgh, 2019"),
        ],
    )

    # --- Henry Wilson — Java + Microservices + SQL ---
    make_docx(
        "resume_henry_wilson.docx",
        [
            (0, "Henry Wilson"),
            (-1, "Email: henry.wilson@example.com | Phone: +1-555-203-0003 | GitHub: github.com/henrywilson"),
            (1, "Summary"),
            (-1, "Backend Engineer with 7 years of Java and SQL expertise, specialising in "
                 "distributed microservices, database performance tuning, and cloud deployments."),
            (1, "Skills"),
            (-1, "Java, Spring Boot, Microservices, SQL, Oracle DB, PostgreSQL, "
                 "Docker, Kubernetes, RabbitMQ, Maven, Gradle, JUnit, Git, Azure DevOps"),
            (1, "Work Experience"),
            (-1, "Senior Backend Engineer at FinEdge Systems | 2021 – Present\n"
                 "- Designed and maintained Java microservices handling 500K daily financial transactions.\n"
                 "- Optimised Oracle SQL queries, cutting report generation time from 45s to 4s.\n"
                 "- Migrated legacy monolith to microservices architecture on Azure Kubernetes Service."),
            (-1, "Java Developer at DataBridge Corp. | 2017 – 2021\n"
                 "- Developed Spring Boot services integrating with RabbitMQ message brokers.\n"
                 "- Wrote Gradle build scripts and maintained CI pipelines in Azure DevOps.\n"
                 "- Mentored 3 junior developers on Java best practices and code review processes."),
            (1, "Education"),
            (-1, "B.Sc. Computer Engineering, Purdue University, 2017"),
            (1, "Certifications"),
            (-1, "Microsoft Certified: Azure Developer Associate, 2023"),
        ],
    )

    print("All DOCX resumes created.")

except ImportError as e:
    print(f"python-docx not installed, skipping DOCX: {e}")

# ---------------------------------------------------------------------------
# PDF resumes
# ---------------------------------------------------------------------------
try:
    from fpdf import FPDF

    RESUMES_DIR = Path(__file__).parent / "resumes"

    def make_pdf(filename: str, lines: list[str]) -> None:
        from fpdf.enums import XPos, YPos
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", size=11)
        page_w = pdf.w - pdf.l_margin - pdf.r_margin
        for line in lines:
            if line.startswith("##"):
                pdf.set_font("Helvetica", "B", 13)
                pdf.ln(4)
                pdf.multi_cell(page_w, 8, line.lstrip("# ").strip(),
                               new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.set_font("Helvetica", size=11)
            elif line.startswith("#"):
                pdf.set_font("Helvetica", "B", 15)
                pdf.multi_cell(page_w, 10, line.lstrip("# ").strip(),
                               new_x=XPos.LMARGIN, new_y=YPos.NEXT)
                pdf.set_font("Helvetica", size=11)
            else:
                pdf.multi_cell(page_w, 7, line,
                               new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.output(str(RESUMES_DIR / filename))
        print(f"Created {filename}")

    # --- Carol White — SQL + Data Analyst ---
    make_pdf(
        "resume_carol_white.pdf",
        [
            "# Carol White",
            "Email: carol.white@example.com | Phone: +1-555-301-0001",
            "",
            "## Summary",
            "Senior Data Analyst with 6 years of experience in SQL, Excel, Tableau, "
            "and business intelligence. Expert at turning raw data into actionable insights "
            "for executive decision-making.",
            "",
            "## Skills",
            "SQL, PostgreSQL, MySQL, Tableau, Power BI, Excel (advanced), "
            "Python (pandas, NumPy), Data Warehousing, ETL, Looker, BigQuery, Git",
            "",
            "## Work Experience",
            "Senior Data Analyst at InsightCorp | 2021 - Present",
            "- Wrote complex SQL queries in PostgreSQL to power executive dashboards.",
            "- Built Tableau dashboards tracking $50M+ in quarterly revenue KPIs.",
            "- Led ETL pipeline redesign using Python (pandas), cutting daily load time by 35%.",
            "",
            "Data Analyst at RetailEdge Ltd. | 2018 - 2021",
            "- Managed MySQL databases; wrote stored procedures and optimised slow queries.",
            "- Created Power BI reports for the sales and marketing departments.",
            "- Trained 5 junior analysts on SQL best practices.",
            "",
            "## Education",
            "B.Sc. Statistics, University of Chicago, 2018",
            "",
            "## Certifications",
            "Tableau Desktop Certified Professional, 2022",
            "Google Data Analytics Professional Certificate, 2021",
        ],
    )

    # --- Frank Miller — DevOps + Kubernetes + AWS ---
    make_pdf(
        "resume_frank_miller.pdf",
        [
            "# Frank Miller",
            "Email: frank.miller@example.com | Phone: +1-555-302-0002",
            "",
            "## Summary",
            "DevOps Engineer with 7 years of experience in cloud infrastructure, CI/CD automation, "
            "and container orchestration. Specialises in AWS, Kubernetes, Terraform, and GitOps workflows.",
            "",
            "## Skills",
            "AWS (EC2, EKS, S3, RDS, Lambda, IAM), Kubernetes, Docker, Terraform, Ansible, "
            "CI/CD (Jenkins, GitHub Actions, ArgoCD), Linux, Bash, Python, Prometheus, Grafana, Git",
            "",
            "## Work Experience",
            "Senior DevOps Engineer at CloudNative Inc. | 2021 - Present",
            "- Managed 50-node AWS EKS clusters running 200+ microservices in production.",
            "- Wrote Terraform modules to provision AWS infrastructure; reduced provisioning time by 70%.",
            "- Built GitOps pipelines using ArgoCD for zero-downtime Kubernetes deployments.",
            "- Set up Prometheus + Grafana monitoring with custom alerting for SLA compliance.",
            "",
            "DevOps Engineer at ScaleOps Ltd. | 2017 - 2021",
            "- Automated CI/CD pipelines in Jenkins for 30+ microservices.",
            "- Containerised legacy applications with Docker; migrated to Kubernetes on AWS EKS.",
            "- Managed Linux servers and wrote Ansible playbooks for configuration management.",
            "",
            "## Education",
            "B.Sc. Computer Networks, Arizona State University, 2017",
            "",
            "## Certifications",
            "AWS Certified DevOps Engineer - Professional, 2023",
            "Certified Kubernetes Administrator (CKA), 2022",
        ],
    )

    print("All PDF resumes created.")

except ImportError as e:
    print(f"fpdf2 not installed, skipping PDF: {e}")

print("\nDone! Check resumes/ directory for all generated files.")
