"""
Generate HITMS Proposal PowerPoint presentation.
Run: python scripts/generate_proposal_pptx.py
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

# Brand colors
PRIMARY = RGBColor(0x1E, 0x40, 0xAF)      # Blue-800
SECONDARY = RGBColor(0x08, 0x91, 0xB2)    # Cyan-600
DARK = RGBColor(0x1E, 0x29, 0x3B)         # Slate-800
GRAY = RGBColor(0x64, 0x74, 0x8B)         # Slate-500
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_BG = RGBColor(0xF1, 0xF5, 0xF9)

OUTPUT = Path(__file__).resolve().parent.parent / "docs" / "HITMS_Proposal_Presentation.pptx"


def set_slide_bg(slide, color: RGBColor):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_bar(slide, title: str, subtitle: str = ""):
    bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(10), Inches(1.1))
    bar.fill.solid()
    bar.fill.fore_color.rgb = PRIMARY
    bar.line.fill.background()
    tf = bar.text_frame
    tf.text = title
    p = tf.paragraphs[0]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle:
        sub = slide.shapes.add_textbox(Inches(0.5), Inches(1.25), Inches(9), Inches(0.5))
        stf = sub.text_frame
        stf.text = subtitle
        stf.paragraphs[0].font.size = Pt(14)
        stf.paragraphs[0].font.color.rgb = GRAY


def add_bullets(slide, items: list[str], left=0.6, top=1.8, width=8.8, height=5.0, font_size=18):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(font_size)
        p.font.color.rgb = DARK
        p.space_after = Pt(10)


def add_two_column(slide, left_title, left_items, right_title, right_items):
    # Left column
    lt = slide.shapes.add_textbox(Inches(0.5), Inches(1.6), Inches(4.3), Inches(0.4))
    lt.text_frame.text = left_title
    lt.text_frame.paragraphs[0].font.bold = True
    lt.text_frame.paragraphs[0].font.size = Pt(16)
    lt.text_frame.paragraphs[0].font.color.rgb = PRIMARY
    add_bullets(slide, left_items, left=0.5, top=2.0, width=4.3, font_size=15)

    # Right column
    rt = slide.shapes.add_textbox(Inches(5.2), Inches(1.6), Inches(4.3), Inches(0.4))
    rt.text_frame.text = right_title
    rt.text_frame.paragraphs[0].font.bold = True
    rt.text_frame.paragraphs[0].font.size = Pt(16)
    rt.text_frame.paragraphs[0].font.color.rgb = PRIMARY
    add_bullets(slide, right_items, left=5.2, top=2.0, width=4.3, font_size=15)


def slide_title(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, PRIMARY)
    # Accent strip
    strip = slide.shapes.add_shape(1, Inches(0), Inches(5.0), Inches(10), Inches(1.625))
    strip.fill.solid()
    strip.fill.fore_color.rgb = SECONDARY
    strip.line.fill.background()

    title = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(8.6), Inches(1.5))
    tf = title.text_frame
    tf.text = "HITMS"
    p = tf.paragraphs[0]
    p.font.size = Pt(54)
    p.font.bold = True
    p.font.color.rgb = WHITE

    sub = slide.shapes.add_textbox(Inches(0.7), Inches(2.9), Inches(8.6), Inches(1.2))
    stf = sub.text_frame
    stf.text = "Hospital IT Monitoring and Management System"
    stf.paragraphs[0].font.size = Pt(24)
    stf.paragraphs[0].font.color.rgb = RGBColor(0xDB, 0xEA, 0xFE)

    tag = slide.shapes.add_textbox(Inches(0.7), Inches(5.3), Inches(8.6), Inches(0.8))
    ttf = tag.text_frame
    ttf.text = "Proposal Presentation  |  IT Infrastructure Monitoring Platform"
    ttf.paragraphs[0].font.size = Pt(16)
    ttf.paragraphs[0].font.color.rgb = WHITE

    date_box = slide.shapes.add_textbox(Inches(0.7), Inches(6.0), Inches(8.6), Inches(0.5))
    dtf = date_box.text_frame
    dtf.text = "August 2026"
    dtf.paragraphs[0].font.size = Pt(14)
    dtf.paragraphs[0].font.color.rgb = RGBColor(0xE0, 0xF2, 0xFE)


def slide_executive_summary(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Executive Summary")
    add_bullets(slide, [
        "Hospitals depend on reliable IT infrastructure — PCs, servers, printers, and network devices.",
        "Manual tracking and reactive support lead to downtime, lost productivity, and security gaps.",
        "HITMS is a centralized, on-premises platform for monitoring, managing, and maintaining hospital IT assets.",
        "Monitors IT infrastructure only — does NOT collect or store patient medical information.",
        "Runs entirely on the hospital local network — no internet dependency required.",
        "Built for IT administrators, technicians, department officers, and auditors.",
    ])


def slide_problem(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "The Challenge", "Pain points in hospital IT operations")
    add_two_column(
        slide,
        "Current Problems",
        [
            "• No single view of all IT assets",
            "• Devices fail without early warning",
            "• Manual spreadsheets for asset tracking",
            "• Slow maintenance response times",
            "• No audit trail for IT actions",
            "• Network devices hard to discover",
        ],
        "Business Impact",
        [
            "• Clinical staff workflow disruption",
            "• Increased IT support workload",
            "• Compliance and audit risks",
            "• Poor resource planning",
            "• Extended downtime costs",
            "• Security vulnerabilities undetected",
        ],
    )


def slide_solution(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "The Solution — HITMS")
    add_bullets(slide, [
        "Single web-based platform accessible from any device on the hospital network",
        "Real-time monitoring via lightweight Windows agents installed on hospital PCs",
        "Automated alerts when CPU, RAM, disk, or connectivity thresholds are exceeded",
        "Full asset lifecycle management with QR codes and department tracking",
        "Integrated maintenance ticketing with assignment and status workflows",
        "Network discovery to find and register new devices on authorized ranges",
        "Analytics with anomaly detection and predictive maintenance insights",
        "Role-based access control ensuring users see only what they need",
    ])


def slide_features(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Core Features")
    add_two_column(
        slide,
        "Operations",
        [
            "• Device & asset registration",
            "• Auto-generated asset IDs (HITMS-PC-0001)",
            "• Department & location tracking",
            "• QR code generation & scanning",
            "• Network discovery (ICMP scan)",
            "• SNMP device monitoring",
        ],
        "Intelligence",
        [
            "• Real-time dashboard",
            "• CPU / RAM / disk metrics",
            "• Alert rules & escalation",
            "• Anomaly detection (z-score)",
            "• Predictive maintenance",
            "• CSV, Excel & PDF reports",
        ],
    )


def slide_monitoring(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Monitoring & Alerting")
    add_bullets(slide, [
        "HITMS Agent — lightweight Python agent for Windows hospital workstations",
        "Enrollment workflow: token → pending approval → active monitoring",
        "Heartbeat every 60 seconds with CPU, RAM, disk, and uptime metrics",
        "Automatic offline detection when agents stop responding",
        "Configurable alert rules: CPU high, RAM high, disk high, device offline",
        "Alert lifecycle: Triggered → Acknowledged → Investigating → Resolved",
        "SNMP polling for routers, switches, and network infrastructure",
        "Background Celery tasks run monitoring cycles every minute",
    ])


def slide_maintenance(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Maintenance & Asset Management")
    add_bullets(slide, [
        "Full maintenance ticket lifecycle with priority and category",
        "Assign tickets to technicians with status history and audit trail",
        "Preventive maintenance schedules (daily, weekly, monthly)",
        "In-app notification center for ticket and alert updates",
        "Device registration wizard with duplicate detection",
        "Asset information: warranty, lifecycle, criticality, condition",
        "Soft delete and retire workflows for decommissioned equipment",
        "Immutable audit logs for all privileged actions",
    ])


def slide_security(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Security & Access Control")
    add_two_column(
        slide,
        "5 User Roles",
        [
            "• Super Administrator",
            "• IT Administrator",
            "• IT Technician",
            "• Department Officer",
            "• Auditor (read-only)",
        ],
        "Security Features",
        [
            "• 24 granular permissions (RBAC)",
            "• Token-based API authentication",
            "• Argon2 password hashing",
            "• Forced password change on first login",
            "• Login attempt tracking",
            "• SNMP credentials encrypted (Fernet)",
            "• Complete audit trail",
        ],
    )


def slide_architecture(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "System Architecture")
    # Architecture diagram as text box
    diagram = slide.shapes.add_textbox(Inches(0.5), Inches(1.7), Inches(9), Inches(4.8))
    tf = diagram.text_frame
    tf.word_wrap = True
    lines = [
        "  Hospital LAN Devices          HITMS Server (On-Premises)",
        "  ───────────────────          ──────────────────────────",
        "",
        "  [Windows PCs]  ──Agent──►    [React Web UI  :80/:443]",
        "  [Servers]      ──SNMP──►     [Django API    :8000]",
        "  [Network Gear] ──ICMP──►     [PostgreSQL    Database]",
        "  [Staff Browser]──HTTP──►     [Redis + Celery Background]",
        "",
        "  All communication stays within the hospital network.",
        "  No patient data. No cloud dependency. No internet required.",
    ]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = "Consolas"
        p.font.size = Pt(14)
        p.font.color.rgb = DARK


def slide_tech_stack(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Technology Stack")
    add_two_column(
        slide,
        "Backend & Infrastructure",
        [
            "• Python 3.12 + Django 5",
            "• Django REST Framework",
            "• PostgreSQL 16",
            "• Redis + Celery (tasks)",
            "• Django Channels (WebSocket)",
            "• Docker + nginx (production)",
        ],
        "Frontend & Agent",
        [
            "• React 18 + TypeScript",
            "• Vite + Tailwind CSS",
            "• Recharts (dashboards)",
            "• Python Windows Agent",
            "• SNMP (pysnmp)",
            "• Scikit-learn (analytics)",
        ],
    )


def slide_deployment(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Hospital Network Deployment")
    add_bullets(slide, [
        "Deploy on a dedicated server/VM on the hospital LAN (e.g. 192.168.10.50)",
        "DNS entry: hitms.hospital.local → server IP",
        "Staff access from any hospital device: http://hitms.hospital.local",
        "One-command production deploy: docker compose -f docker-compose.prod.yml up -d",
        "Firewall: allow hospital subnet only — block external internet access",
        "Recommended specs: 8 CPU cores, 16 GB RAM, 250 GB SSD",
        "HTTPS supported via hospital internal CA certificate",
        "Daily automated PostgreSQL backups included",
    ])


def slide_benefits(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Benefits & Value")
    add_two_column(
        slide,
        "For Hospital IT",
        [
            "• Proactive issue detection",
            "• Reduced mean time to repair",
            "• Centralized asset inventory",
            "• Automated compliance reporting",
            "• Less manual monitoring work",
            "• Scalable to 500+ devices",
        ],
        "For Hospital Management",
        [
            "• Improved clinical uptime",
            "• Lower IT operational costs",
            "• Audit-ready documentation",
            "• Data stays on-premises",
            "• No recurring cloud fees",
            "• Full customization control",
        ],
    )


def slide_roadmap(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Implementation Status", "All 6 phases complete — production ready")
    phases = [
        ("Phase 1", "Auth, RBAC, devices, departments, locations"),
        ("Phase 2", "Monitoring agent, alerts, metrics, offline detection"),
        ("Phase 3", "Maintenance tickets, notifications, audit logs"),
        ("Phase 4", "Discovery, reports, QR codes, analytics"),
        ("Phase 5", "Settings, theme, dashboard customization"),
        ("Phase 6", "Anomaly detection, SNMP, demo mode, predictions"),
    ]
    top = 1.7
    for i, (phase, desc) in enumerate(phases):
        y = top + i * 0.75
        badge = slide.shapes.add_shape(1, Inches(0.5), Inches(y), Inches(1.3), Inches(0.55))
        badge.fill.solid()
        badge.fill.fore_color.rgb = PRIMARY if i < 6 else GRAY
        badge.line.fill.background()
        btf = badge.text_frame
        btf.text = phase
        btf.paragraphs[0].font.size = Pt(12)
        btf.paragraphs[0].font.bold = True
        btf.paragraphs[0].font.color.rgb = WHITE
        btf.paragraphs[0].alignment = PP_ALIGN.CENTER
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE

        desc_box = slide.shapes.add_textbox(Inches(2.0), Inches(y), Inches(7.5), Inches(0.55))
        dtf = desc_box.text_frame
        dtf.text = f"✓  {desc}"
        dtf.paragraphs[0].font.size = Pt(15)
        dtf.paragraphs[0].font.color.rgb = DARK
        dtf.vertical_anchor = MSO_ANCHOR.MIDDLE

    note = slide.shapes.add_textbox(Inches(0.5), Inches(6.3), Inches(9), Inches(0.5))
    ntf = note.text_frame
    ntf.text = "43 automated tests passing  |  Full documentation included"
    ntf.paragraphs[0].font.size = Pt(13)
    ntf.paragraphs[0].font.color.rgb = GRAY


def slide_demo(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Live Demo Overview")
    add_bullets(slide, [
        "Dashboard — real-time device status, alerts, and open tickets",
        "Devices — register, search, view metrics charts, download QR codes",
        "Agents — enroll tokens, approve pending agents, monitor heartbeats",
        "Alerts — acknowledge and resolve threshold-based alerts",
        "Maintenance — create tickets, assign technicians, track history",
        "Discovery — scan hospital network ranges, register found devices",
        "Analytics — anomaly detection, predictions, demo data generation",
        "Settings — theme branding, feature flags, dashboard layout",
    ])


def slide_next_steps(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title_bar(slide, "Recommended Next Steps")
    add_bullets(slide, [
        "1.  Approve pilot deployment on hospital LAN (IT department first)",
        "2.  Provision server VM with static IP and DNS entry",
        "3.  Deploy HITMS using production Docker Compose stack",
        "4.  Register initial device inventory (departments, locations, assets)",
        "5.  Deploy monitoring agents on priority workstations and servers",
        "6.  Configure alert rules and maintenance schedules",
        "7.  Train IT staff (2-hour session) and department officers",
        "8.  Go-live with full audit and backup procedures in place",
    ])


def slide_closing(prs: Presentation):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, PRIMARY)
    title = slide.shapes.add_textbox(Inches(0.7), Inches(2.0), Inches(8.6), Inches(1.2))
    tf = title.text_frame
    tf.text = "Thank You"
    tf.paragraphs[0].font.size = Pt(44)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = WHITE

    sub = slide.shapes.add_textbox(Inches(0.7), Inches(3.2), Inches(8.6), Inches(1.5))
    stf = sub.text_frame
    stf.text = (
        "HITMS — Hospital IT Monitoring and Management System\n"
        "Questions & Discussion"
    )
    for p in stf.paragraphs:
        p.font.size = Pt(20)
        p.font.color.rgb = RGBColor(0xDB, 0xEA, 0xFE)

    contact = slide.shapes.add_textbox(Inches(0.7), Inches(5.5), Inches(8.6), Inches(1.0))
    ctf = contact.text_frame
    ctf.text = "http://hitms.hospital.local  |  IT Infrastructure Team  |  August 2026"
    ctf.paragraphs[0].font.size = Pt(14)
    ctf.paragraphs[0].font.color.rgb = RGBColor(0xBF, 0xDB, 0xFE)


def build_presentation() -> Path:
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    slide_title(prs)
    slide_executive_summary(prs)
    slide_problem(prs)
    slide_solution(prs)
    slide_features(prs)
    slide_monitoring(prs)
    slide_maintenance(prs)
    slide_security(prs)
    slide_architecture(prs)
    slide_tech_stack(prs)
    slide_deployment(prs)
    slide_benefits(prs)
    slide_roadmap(prs)
    slide_demo(prs)
    slide_next_steps(prs)
    slide_closing(prs)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUTPUT))
    return OUTPUT


if __name__ == "__main__":
    path = build_presentation()
    print(f"Presentation saved to: {path}")
    print(f"Slides: 16")
