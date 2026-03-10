from .models import ResumeData, JDAnalysis, MatchReport, OptimizationResult


def to_markdown(resume: ResumeData) -> str:
    """Generate a clean Markdown resume."""
    lines = []

    # Header
    lines.append(f"# {resume.name}")
    contact = " | ".join(filter(None, [
        resume.email, resume.phone, resume.location,
        resume.linkedin, resume.github
    ]))
    if contact:
        lines.append(contact)
    lines.append("")

    # Summary
    if resume.summary:
        lines.append("## Summary")
        lines.append(resume.summary)
        lines.append("")

    # Skills
    if resume.skills:
        lines.append("## Skills")
        lines.append(", ".join(resume.skills))
        lines.append("")

    # Experience
    if resume.experience:
        lines.append("## Experience")
        for exp in resume.experience:
            loc = f", {exp.location}" if exp.location else ""
            lines.append(f"### {exp.role} — {exp.company}{loc}")
            lines.append(f"*{exp.duration}*")
            for bullet in exp.bullets:
                lines.append(f"- {bullet}")
            lines.append("")

    # Projects
    if resume.projects:
        lines.append("## Projects")
        for proj in resume.projects:
            tech = f" | *{', '.join(proj.technologies)}*" if proj.technologies else ""
            lines.append(f"### {proj.name}{tech}")
            if proj.description:
                lines.append(proj.description)
            for bullet in proj.bullets:
                lines.append(f"- {bullet}")
            lines.append("")

    # Education
    if resume.education:
        lines.append("## Education")
        for edu in resume.education:
            field = f" in {edu.field}" if edu.field else ""
            lines.append(f"### {edu.degree}{field} — {edu.institution}")
            lines.append(f"*{edu.duration}*")
            lines.append("")

    # Certifications
    if resume.certifications:
        lines.append("## Certifications")
        for cert in resume.certifications:
            lines.append(f"- {cert}")
        lines.append("")

    # Achievements
    if resume.achievements:
        lines.append("## Achievements")
        for ach in resume.achievements:
            lines.append(f"- {ach}")
        lines.append("")

    return "\n".join(lines)


def to_latex(resume: ResumeData) -> str:
    """Generate XeLaTeX resume using Jake's template structure."""

    def esc(text: str) -> str:
        if not text:
            return ""
        for char, repl in [("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                           ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"),
                           ("^", r"\^{}"), ("\\", r"\textbackslash{}")]:
            text = text.replace(char, repl)
        return text

    lines = [
        r"\documentclass[letterpaper,11pt]{article}",
        r"\usepackage{fontspec}",
        r"\usepackage{latexsym}",
        r"\usepackage[empty]{fullpage}",
        r"\usepackage{titlesec}",
        r"\usepackage{marvosym}",
        r"\usepackage[usenames,dvipsnames]{color}",
        r"\usepackage{verbatim}",
        r"\usepackage{enumitem}",
        r"\usepackage[hidelinks]{hyperref}",
        r"\usepackage{fancyhdr}",
        r"\usepackage[english]{babel}",
        r"\usepackage{tabularx}",
        r"",
        r"\pagestyle{fancy}",
        r"\fancyhf{}",
        r"\fancyfoot{}",
        r"\renewcommand{\headrulewidth}{0pt}",
        r"\renewcommand{\footrulewidth}{0pt}",
        r"\addtolength{\oddsidemargin}{-0.5in}",
        r"\addtolength{\evensidemargin}{-0.5in}",
        r"\addtolength{\textwidth}{1in}",
        r"\addtolength{\topmargin}{-.5in}",
        r"\addtolength{\textheight}{1.0in}",
        r"\urlstyle{same}",
        r"\raggedbottom",
        r"\raggedright",
        r"\setlength{\tabcolsep}{0in}",
        r"",
        r"\titleformat{\section}{\vspace{-4pt}\scshape\raggedright\large}{}{0em}{}[\color{black}\titlerule \vspace{-5pt}]",
        r"",
        r"\newcommand{\resumeItem}[1]{\item\small{{#1 \vspace{-2pt}}}}",
        r"\newcommand{\resumeSubheading}[4]{\vspace{-2pt}\item\begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}\textbf{#1} & #2 \\\textit{\small#3} & \textit{\small #4} \\\end{tabular*}\vspace{-7pt}}",
        r"\newcommand{\resumeProjectHeading}[2]{\item\begin{tabular*}{0.97\textwidth}{l@{\extracolsep{\fill}}r}\small#1 & #2 \\\end{tabular*}\vspace{-7pt}}",
        r"\newcommand{\resumeSubItem}[1]{\resumeItem{#1}\vspace{-4pt}}",
        r"\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}",
        r"\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}",
        r"\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}",
        r"\newcommand{\resumeItemListStart}{\begin{itemize}}",
        r"\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}",
        r"",
        r"\begin{document}",
        r"",
    ]

    # Heading
    contact_parts = []
    if resume.email:
        contact_parts.append(r"\href{mailto:" + resume.email + r"}{\underline{" + esc(resume.email) + r"}}")
    if resume.phone:
        contact_parts.append(esc(resume.phone))
    if resume.linkedin:
        contact_parts.append(r"\href{https://" + resume.linkedin.lstrip("https://").lstrip("http://") + r"}{\underline{" + esc(resume.linkedin) + r"}}")
    if resume.github:
        contact_parts.append(r"\href{https://" + resume.github.lstrip("https://").lstrip("http://") + r"}{\underline{" + esc(resume.github) + r"}}")

    lines += [
        r"\begin{center}",
        r"    \textbf{\Huge \scshape " + esc(resume.name) + r"} \\ \vspace{1pt}",
        r"    \small " + r" $|$ ".join(contact_parts),
        r"\end{center}",
        r"",
    ]

    # Summary
    if resume.summary:
        lines += [
            r"\section{Summary}",
            r"\small{" + esc(resume.summary) + r"}",
            r"",
        ]

    # Education
    if resume.education:
        lines += [r"\section{Education}", r"  \resumeSubHeadingListStart"]
        for edu in resume.education:
            field = f"{edu.degree}" + (f" in {edu.field}" if edu.field else "")
            lines.append(f"    \\resumeSubheading{{{esc(edu.institution)}}}{{}}{{{esc(field)}}}{{{esc(edu.duration)}}}")
        lines += [r"  \resumeSubHeadingListEnd", r""]

    # Experience
    if resume.experience:
        lines += [r"\section{Experience}", r"  \resumeSubHeadingListStart"]
        for exp in resume.experience:
            loc = esc(exp.location) if exp.location else ""
            lines.append(f"    \\resumeSubheading{{{esc(exp.company)}}}{{{loc}}}{{{esc(exp.role)}}}{{{esc(exp.duration)}}}")
            if exp.bullets:
                lines.append(r"      \resumeItemListStart")
                for bullet in exp.bullets:
                    lines.append(f"        \\resumeItem{{{esc(bullet)}}}")
                lines.append(r"      \resumeItemListEnd")
        lines += [r"  \resumeSubHeadingListEnd", r""]

    # Projects
    if resume.projects:
        lines += [r"\section{Projects}", r"    \resumeSubHeadingListStart"]
        for proj in resume.projects:
            tech = r" $|$ \emph{" + esc(", ".join(proj.technologies)) + r"}" if proj.technologies else ""
            lines.append(f"      \\resumeProjectHeading{{\\textbf{{{esc(proj.name)}}}{tech}}}{{}}")
            if proj.bullets:
                lines.append(r"          \resumeItemListStart")
                for bullet in proj.bullets:
                    lines.append(f"            \\resumeItem{{{esc(bullet)}}}")
                lines.append(r"          \resumeItemListEnd")
        lines += [r"    \resumeSubHeadingListEnd", r""]

    # Technical Skills
    if resume.skills:
        lines += [
            r"\section{Technical Skills}",
            r" \begin{itemize}[leftmargin=0.15in, label={}]",
            r"    \small{\item{",
            r"     \textbf{Skills}{: " + esc(", ".join(resume.skills)) + r"} \\",
            r"    }}",
            r" \end{itemize}",
            r"",
        ]

    # Certifications
    if resume.certifications:
        lines += [r"\section{Certifications}", r"  \resumeSubHeadingListStart"]
        for cert in resume.certifications:
            lines.append(f"    \\resumeItem{{{esc(cert)}}}")
        lines += [r"  \resumeSubHeadingListEnd", r""]

    lines += [r"\end{document}"]
    return "\n".join(lines)


def to_plain_text(resume: ResumeData) -> str:
    """Generate plain text resume."""
    lines = [resume.name.upper()]
    contact = " | ".join(filter(None, [resume.email, resume.phone, resume.location, resume.linkedin, resume.github]))
    if contact:
        lines.append(contact)
    lines.append("")

    if resume.summary:
        lines += ["SUMMARY", "-" * 40, resume.summary, ""]

    if resume.skills:
        lines += ["SKILLS", "-" * 40, ", ".join(resume.skills), ""]

    if resume.experience:
        lines.append("EXPERIENCE")
        lines.append("-" * 40)
        for exp in resume.experience:
            loc = f", {exp.location}" if exp.location else ""
            lines.append(f"{exp.role} | {exp.company}{loc} | {exp.duration}")
            for b in exp.bullets:
                lines.append(f"  • {b}")
            lines.append("")

    if resume.projects:
        lines.append("PROJECTS")
        lines.append("-" * 40)
        for proj in resume.projects:
            tech = f" [{', '.join(proj.technologies)}]" if proj.technologies else ""
            lines.append(f"{proj.name}{tech}")
            for b in proj.bullets:
                lines.append(f"  • {b}")
            lines.append("")

    if resume.education:
        lines.append("EDUCATION")
        lines.append("-" * 40)
        for edu in resume.education:
            field = f" in {edu.field}" if edu.field else ""
            lines.append(f"{edu.degree}{field} | {edu.institution} | {edu.duration}")
        lines.append("")

    return "\n".join(lines)


def generate_report(result: OptimizationResult) -> str:
    """Generate a human-readable optimization report."""
    r = result.match_report
    jd = result.jd_analysis
    lines = [
        "=" * 60,
        "RESUME OPTIMIZATION REPORT",
        "=" * 60,
        "",
        f"Target Role: {jd.job_title}",
        f"Industry: {jd.industry}",
        "",
        "--- SKILL MATCH SUMMARY ---",
        f"Overall Score:      {r.overall_score:.2f} / 1.00",
        f"Coverage:           {r.coverage_percentage}% of JD skills found",
        f"Strong Matches:     {len(r.strong_matches)}",
        f"Weak Matches:       {len(r.weak_matches)}",
        f"Missing Skills:     {len(r.missing_skills)}",
        "",
    ]

    if r.strong_matches:
        lines.append("STRONG MATCHES:")
        for m in r.strong_matches:
            lines.append(f"  ✓ {m.skill} (score: {m.score})")
        lines.append("")

    if r.weak_matches:
        lines.append("WEAK MATCHES (partially covered):")
        for m in r.weak_matches:
            lines.append(f"  ~ {m.skill} (score: {m.score})")
        lines.append("")

    if r.missing_skills:
        lines.append("MISSING SKILLS (not found in resume):")
        for s in r.missing_skills:
            lines.append(f"  ✗ {s}")
        lines.append("")

    if result.changes_summary:
        lines.append("--- CHANGES MADE ---")
        for change in result.changes_summary:
            lines.append(f"  • {change}")
        lines.append("")

    lines.append("=" * 60)
    return "\n".join(lines)
