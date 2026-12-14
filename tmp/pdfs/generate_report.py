from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output" / "pdf" / "Learning_Material_in_an_LMS_Report.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#073763")
BLUE = colors.HexColor("#1769AA")
MID_BLUE = colors.HexColor("#4A90C2")
PALE = colors.HexColor("#EAF3FA")
PALE_BLUE = colors.HexColor("#F4F8FC")
INK = colors.HexColor("#263746")
MUTED = colors.HexColor("#607487")
LINE = colors.HexColor("#CBD8E3")
WHITE = colors.white
GREEN = colors.HexColor("#237A57")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=25, leading=30, textColor=WHITE, alignment=TA_LEFT, spaceAfter=7))
styles.add(ParagraphStyle(name="CoverSub", parent=styles["Normal"], fontName="Helvetica", fontSize=11, leading=16, textColor=colors.HexColor("#DDEEFF")))
styles.add(ParagraphStyle(name="Section", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=17, leading=21, textColor=NAVY, spaceBefore=3, spaceAfter=10, keepWithNext=True))
styles.add(ParagraphStyle(name="Subsection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=11.4, leading=14.4, textColor=BLUE, spaceBefore=8, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Body", parent=styles["BodyText"], fontName="Helvetica", fontSize=9.4, leading=13.6, textColor=INK, spaceAfter=6))
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.1, leading=11, textColor=INK, spaceAfter=2))
styles.add(ParagraphStyle(name="Tiny", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.4, leading=9.5, textColor=INK))
styles.add(ParagraphStyle(name="TableHead", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8.3, leading=10.5, textColor=WHITE))
styles.add(ParagraphStyle(name="TableCell", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.2, leading=10.8, textColor=INK))
styles.add(ParagraphStyle(name="Caption", parent=styles["BodyText"], fontName="Helvetica-Oblique", fontSize=8.2, leading=11.5, textColor=MUTED, alignment=TA_CENTER, spaceBefore=5))
styles.add(ParagraphStyle(name="Label", parent=styles["BodyText"], fontName="Helvetica-Bold", fontSize=8.2, leading=10, textColor=MUTED, spaceAfter=3))
styles.add(ParagraphStyle(name="Meta", parent=styles["BodyText"], fontName="Helvetica", fontSize=11, leading=17, textColor=INK))


def P(text, style="Body"):
    return Paragraph(text, styles[style])


def make_table(data, widths, header=True, padd=6):
    wrapped = []
    for row_index, row in enumerate(data):
        sty = "TableHead" if header and row_index == 0 else "TableCell"
        wrapped.append([cell if isinstance(cell, Flowable) else P(str(cell), sty) for cell in row])
    table = Table(wrapped, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    rules = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), padd),
        ("RIGHTPADDING", (0, 0), (-1, -1), padd),
        ("TOPPADDING", (0, 0), (-1, -1), padd),
        ("BOTTOMPADDING", (0, 0), (-1, -1), padd),
        ("GRID", (0, 0), (-1, -1), 0.45, LINE),
    ]
    if header:
        rules += [("BACKGROUND", (0, 0), (-1, 0), NAVY)]
        for r in range(1, len(data)):
            if r % 2 == 0:
                rules.append(("BACKGROUND", (0, r), (-1, r), PALE_BLUE))
    table.setStyle(TableStyle(rules))
    return table


class Diagram(Flowable):
    def __init__(self, kind, width=762, height=454):
        super().__init__()
        self.kind = kind
        self.width = width
        self.height = height

    def wrap(self, availWidth, availHeight):
        self.width = min(self.width, availWidth)
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.saveState()
        c.scale(1, 0.9)
        if self.kind == "uml":
            self.draw_uml(c)
        elif self.kind == "deployment":
            self.draw_deployment(c)
        else:
            self.draw_er(c)
        c.restoreState()

    @staticmethod
    def panel(c, x, y, w, h, title):
        c.setFillColor(PALE_BLUE)
        c.setStrokeColor(LINE)
        c.roundRect(x, y, w, h, 9, fill=1, stroke=1)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(NAVY)
        c.drawString(x + 12, y + h - 18, title)

    @staticmethod
    def node(c, x, y, w, h, title, lines, fill=WHITE, title_color=NAVY, font=7.6):
        c.setFillColor(fill)
        c.setStrokeColor(MID_BLUE)
        c.setLineWidth(1)
        c.roundRect(x, y, w, h, 6, fill=1, stroke=1)
        c.setFillColor(title_color)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawCentredString(x + w / 2, y + h - 15, title)
        c.setStrokeColor(LINE)
        c.line(x + 5, y + h - 21, x + w - 5, y + h - 21)
        c.setFillColor(INK)
        c.setFont("Helvetica", font)
        yy = y + h - 32
        for line in lines:
            if yy < y + 5:
                break
            c.drawCentredString(x + w / 2, yy, line)
            yy -= 10

    @staticmethod
    def arrow(c, x1, y1, x2, y2, label=None, dashed=False, color=BLUE):
        c.saveState()
        c.setStrokeColor(color)
        c.setFillColor(color)
        c.setLineWidth(1.15)
        if dashed:
            c.setDash(3, 2)
        c.line(x1, y1, x2, y2)
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        size = 5
        left = (x2 - size * math.cos(angle - 0.45), y2 - size * math.sin(angle - 0.45))
        right = (x2 - size * math.cos(angle + 0.45), y2 - size * math.sin(angle + 0.45))
        path = c.beginPath()
        path.moveTo(x2, y2)
        path.lineTo(*left)
        path.lineTo(*right)
        path.close()
        c.drawPath(path, fill=1, stroke=0)
        if label:
            c.setFillColor(MUTED)
            c.setFont("Helvetica", 6.8)
            c.drawCentredString((x1 + x2) / 2, (y1 + y2) / 2 + 5, label)
        c.restoreState()

    def draw_uml(self, c):
        self.panel(c, 6, 204, 750, 240, "JAVA APPLICATION - OBJECT-ORIENTED DESIGN AND REPOSITORY PATTERN")
        self.panel(c, 6, 8, 750, 184, "WEB APPLICATION - NODE.JS MODULE RESPONSIBILITIES")
        self.node(c, 22, 342, 102, 68, "Main", ["CLI entry point", "application flow"])
        self.node(c, 148, 342, 136, 68, "RepositoryFactory", ["reads DB_TYPE", "creates implementation"])
        self.node(c, 322, 342, 142, 68, "LearningMaterialService", ["validation + business logic", "depends on interface"], fill=PALE)
        self.node(c, 30, 237, 168, 82, "LearningMaterial", ["id, courseId, title", "description, type", "resourceUrl"], fill=PALE)
        self.node(c, 262, 237, 204, 82, "LearningMaterialRepository", ["<<interface>>", "find / save / update / delete", "findByCourseId / close"], fill=colors.HexColor("#E5F0F8"))
        self.node(c, 508, 280, 216, 84, "PostgresLearningMaterialRepository", ["JDBC implementation", "maps SQL rows to entity"])
        self.node(c, 508, 218, 216, 54, "MongoLearningMaterialRepository", ["MongoDB Driver implementation"])
        self.arrow(c, 124, 376, 148, 376)
        self.arrow(c, 260, 342, 300, 319, "returns repository", dashed=True)
        self.arrow(c, 393, 342, 393, 319, "depends on")
        self.arrow(c, 466, 300, 508, 322, "implements", dashed=True)
        self.arrow(c, 466, 260, 508, 245, "implements", dashed=True)
        self.arrow(c, 198, 278, 262, 278, "domain model", dashed=True)
        self.node(c, 17, 77, 104, 72, "WebServer", ["serves files", "mounts router"], fill=PALE)
        self.node(c, 139, 77, 108, 72, "ItemsRoutes", ["HTTP routes", "/items CRUD"])
        self.node(c, 265, 77, 118, 72, "Controller", ["request / response", "handling"])
        self.node(c, 401, 77, 118, 72, "WebService", ["application", "operations"])
        self.node(c, 537, 77, 124, 72, "WebRepository", ["SQL access", "for materials"])
        self.node(c, 679, 77, 68, 72, "Pool", ["pg", "queries"], font=7)
        self.arrow(c, 121, 113, 139, 113)
        self.arrow(c, 247, 113, 265, 113)
        self.arrow(c, 383, 113, 401, 113)
        self.arrow(c, 519, 113, 537, 113)
        self.arrow(c, 661, 113, 679, 113)

    def draw_deployment(self, c):
        self.panel(c, 8, 20, 128, 414, "CLIENT")
        self.panel(c, 148, 20, 430, 414, "APPLICATION HOST / STUDENT LAPTOP")
        self.panel(c, 590, 20, 166, 414, "DATABASE SERVICES")
        self.node(c, 25, 320, 94, 76, "Web browser", ["HTML / CSS / JS", "HTTP + JSON"])
        self.node(c, 174, 332, 170, 70, "Node.js + Express", ["REST API: /items", "serves static frontend"], fill=PALE)
        self.node(c, 174, 225, 170, 66, "Static frontend", ["HTML + CSS + vanilla JS", "fetch() calls"])
        self.node(c, 174, 85, 170, 68, "Java CLI", ["LearningMaterialService", "RepositoryFactory"])
        self.node(c, 385, 238, 164, 72, "PostgreSQL repository", ["JDBC", "selected by DB_TYPE"])
        self.node(c, 385, 126, 164, 72, "MongoDB repository", ["MongoDB Java Driver", "selected by DB_TYPE"])
        self.node(c, 609, 300, 128, 83, "PostgreSQL", ["learning_materials", "table"], fill=colors.HexColor("#E5F0F8"))
        self.node(c, 609, 103, 128, 83, "MongoDB", ["learningMaterials", "collection"], fill=colors.HexColor("#E5F0F8"))
        self.arrow(c, 119, 370, 174, 370)
        self.arrow(c, 258, 332, 258, 291, "serves", dashed=True)
        self.arrow(c, 344, 365, 609, 346, "pg driver / SQL")
        self.arrow(c, 344, 118, 385, 162, dashed=True)
        self.arrow(c, 344, 132, 385, 273, dashed=True)
        self.arrow(c, 549, 274, 609, 346, "JDBC")
        self.arrow(c, 549, 162, 609, 144, "MongoDB protocol")
        c.setFillColor(MUTED)
        c.setFont("Helvetica-Oblique", 7.2)
        c.drawString(164, 37, "The web API uses PostgreSQL. Java selects one database at startup; the two databases are not synchronized.")

    def draw_er(self, c):
        self.panel(c, 28, 52, 706, 360, "LOGICAL DATA MODEL")
        # Course entity
        c.setFillColor(WHITE)
        c.setStrokeColor(MID_BLUE)
        c.roundRect(80, 218, 210, 132, 7, fill=1, stroke=1)
        c.setFillColor(NAVY)
        c.roundRect(80, 316, 210, 34, 7, fill=1, stroke=0)
        c.rect(80, 316, 210, 12, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(185, 328, "COURSE")
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 9)
        c.drawString(98, 291, "PK  id")
        c.setFont("Helvetica", 8.5)
        c.drawString(98, 274, "Managed by the external LMS")
        c.drawString(98, 257, "Not stored by this project")
        # Learning material entity
        c.setFillColor(WHITE)
        c.setStrokeColor(MID_BLUE)
        c.roundRect(452, 132, 240, 218, 7, fill=1, stroke=1)
        c.setFillColor(NAVY)
        c.roundRect(452, 316, 240, 34, 7, fill=1, stroke=0)
        c.rect(452, 316, 240, 12, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(572, 328, "LEARNING_MATERIAL")
        attrs = ["PK  id : VARCHAR(36) / UUID", "FK* course_id : VARCHAR(100)", "title : VARCHAR(200)", "description : TEXT", "type : PDF | VIDEO | ARTICLE |", "         PRESENTATION | LINK", "resource_url : TEXT"]
        yy = 291
        c.setFillColor(INK)
        for i, attr in enumerate(attrs):
            c.setFont("Helvetica-Bold" if i < 2 else "Helvetica", 8.2)
            c.drawString(470, yy, attr)
            yy -= 22 if i == 4 else 19
        # conceptual relation
        c.setStrokeColor(BLUE)
        c.setLineWidth(1.4)
        c.line(290, 282, 368, 282)
        c.line(368, 282, 452, 282)
        c.setFillColor(BLUE)
        c.circle(290, 282, 2.4, fill=1, stroke=0)
        c.circle(452, 282, 2.4, fill=1, stroke=0)
        c.setFillColor(NAVY)
        c.setFont("Helvetica-Bold", 8.5)
        c.drawString(300, 293, "1")
        c.drawString(432, 293, "0..*")
        c.setFillColor(MUTED)
        c.setFont("Helvetica", 7.5)
        c.drawCentredString(370, 265, "contains")
        c.setFillColor(PALE)
        c.setStrokeColor(LINE)
        c.roundRect(92, 92, 600, 28, 5, fill=1, stroke=1)
        c.setFillColor(INK)
        c.setFont("Helvetica", 8)
        c.drawCentredString(392, 102, "* Conceptual reference only; no local Course table or foreign-key constraint exists in this project.")
        c.setFillColor(MUTED)
        c.setFont("Helvetica-Oblique", 7.5)
        c.drawCentredString(380, 68, "PostgreSQL stores learning_materials; MongoDB stores learningMaterials and enforces a unique index on id.")


def draw_page(canvas, doc):
    canvas.saveState()
    width, height = doc.pagesize
    canvas.setFillColor(BLUE)
    canvas.rect(0, height - 8, width, 8, fill=1, stroke=0)
    if doc.page > 1:
        canvas.setFillColor(NAVY)
        canvas.setFont("Helvetica-Bold", 8)
        canvas.drawString(46 if width < 600 else 40, height - 27, "LEARNING MATERIAL IN AN LMS")
        canvas.setFillColor(MUTED)
        canvas.setFont("Helvetica", 8)
        canvas.drawRightString(width - (46 if width < 600 else 40), height - 27, "PROJECT REPORT")
    canvas.setStrokeColor(LINE)
    canvas.line(46 if width < 600 else 40, 32, width - (46 if width < 600 else 40), 32)
    canvas.setFillColor(MUTED)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(46 if width < 600 else 40, 20, "ICT | 14 December 2026")
    canvas.drawRightString(width - (46 if width < 600 else 40), 20, f"{doc.page}")
    canvas.restoreState()


class ReportDocTemplate(BaseDocTemplate):
    def __init__(self, filename):
        super().__init__(filename, pagesize=A4, leftMargin=46, rightMargin=46, topMargin=48, bottomMargin=43, title="Learning Material in an LMS", author="Shkyayev Kirill", subject="Project report")
        portrait_frame = Frame(46, 42, A4[0] - 92, A4[1] - 94, id="portrait", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        lp = landscape(A4)
        landscape_frame = Frame(40, 42, lp[0] - 80, lp[1] - 84, id="landscape", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="Portrait", pagesize=A4, frames=[portrait_frame], onPage=draw_page),
            PageTemplate(id="Landscape", pagesize=lp, frames=[landscape_frame], onPage=draw_page),
        ])


story = []

# Cover page
story.append(Spacer(1, 82))
cover = Table([
    [P("Learning Material in an LMS", "CoverTitle")],
    [P("A CRUD Application Using Java, PostgreSQL, MongoDB, and Node.js", "CoverSub")],
], colWidths=[503])
cover.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
    ("BOX", (0, 0), (-1, -1), 0, NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 25),
    ("RIGHTPADDING", (0, 0), (-1, -1), 25),
    ("TOPPADDING", (0, 0), (-1, 0), 28),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 3),
    ("TOPPADDING", (0, 1), (-1, 1), 2),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 27),
]))
story.append(cover)
story.append(Spacer(1, 42))
story.append(P("PROJECT REPORT", "Label"))
meta = [
    [P("Student", "Label"), P("Shkyayev Kirill", "Meta")],
    [P("Student ID", "Label"), P("Not required", "Meta")],
    [P("Course", "Label"), P("ICT", "Meta")],
    [P("Submission date", "Label"), P("14 December 2026", "Meta")],
]
mt = Table(meta, colWidths=[135, 368], hAlign="LEFT")
mt.setStyle(TableStyle([
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LINEBELOW", (0, 0), (-1, -2), 0.5, LINE),
    ("LEFTPADDING", (0, 0), (-1, -1), 0),
    ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ("TOPPADDING", (0, 0), (-1, -1), 10),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
]))
story.append(mt)
story.append(Spacer(1, 44))
story.append(P("This report describes the design, implementation, and verification of a learning-material management application for an LMS course environment.", "Body"))

# Requirements page
story.append(PageBreak())
story.append(P("1. Objective", "Section"))
story.append(P("The project develops a CRUD application for learning materials in a Learning Management System (LMS). It demonstrates object-oriented design, the Repository Pattern, and database persistence through PostgreSQL and MongoDB. A separate web application provides a straightforward browser interface backed by a Node.js REST API and PostgreSQL.", "Body"))
story.append(P("2. Requirement Analysis", "Section"))
story.append(P("2.1 Functional requirements", "Subsection"))
for item in [
    "Create, list, retrieve, update, and delete learning materials in the Java application.",
    "Switch the Java storage implementation between PostgreSQL and MongoDB through configuration, without changing service logic.",
    "Expose the required REST CRUD endpoints for the web application.",
    "Provide a plain HTML, CSS, and JavaScript interface that displays results dynamically.",
]:
    story.append(P("&#8226;&nbsp; " + item, "Body"))
story.append(P("2.2 Entity and data fields", "Subsection"))
story.append(P("A learning material belongs conceptually to a course managed outside this project. The project stores the course identifier as a reference and does not manage a Course table or collection.", "Body"))
story.append(make_table([
    ["Attribute", "Meaning / constraint"],
    ["id", "Unique learning-material identifier; UUID string (PostgreSQL VARCHAR(36), MongoDB id with a unique index)."],
    ["courseId", "Identifier of the related LMS course; required, up to 100 characters."],
    ["title", "Material title; required, up to 200 characters."],
    ["description", "Short description; defaults to an empty string."],
    ["type", "One of PDF, VIDEO, ARTICLE, PRESENTATION, or LINK."],
    ["resourceUrl", "Required HTTP or HTTPS URL for the resource."],
], [100, 403]))
story.append(P("2.3 Non-functional requirements", "Subsection"))
story.append(P("The design separates business logic from persistence, uses prepared SQL statements, reads credentials from environment configuration, validates required fields, and keeps the frontend free of UI frameworks.", "Body"))

# UML diagram page
story.append(NextPageTemplate("Landscape"))
story.append(PageBreak())
story.append(P("3. UML Class Diagram", "Section"))
story.append(P("The Java service depends on a repository interface. Both database implementations follow the same contract. The web modules below show the Node.js route, controller, service, and persistence responsibilities.", "Body"))
story.append(Diagram("uml", height=414))
story.append(P("Figure 1. Java classes and web application modules. Editable Mermaid source: docs/diagrams/uml-class.md.", "Caption"))

# Deployment diagram page
story.append(PageBreak())
story.append(P("4. Deployment Diagram", "Section"))
story.append(P("The browser communicates with the Node.js server over HTTP and JSON. The web API connects to PostgreSQL. Separately, the Java application reads DB_TYPE and uses either the PostgreSQL or MongoDB repository.", "Body"))
story.append(Diagram("deployment", height=414))
story.append(P("Figure 2. Local deployment topology and database connections. Editable Mermaid source: docs/diagrams/deployment.md.", "Caption"))

# ER diagram page
story.append(PageBreak())
story.append(P("5. Entity-Relationship Diagram", "Section"))
story.append(P("The ER model shows the conceptual relationship between an LMS course and its learning materials. Course is managed externally and is not persisted by this project.", "Body"))
story.append(Diagram("er", height=414))
story.append(P("Figure 3. Logical data model. The relationship to Course is conceptual; there is no local foreign key. Editable Mermaid source: docs/diagrams/er-diagram.md.", "Caption"))

# Implementation page
story.append(NextPageTemplate("Portrait"))
story.append(PageBreak())
story.append(P("6. Design and Implementation Notes", "Section"))
story.append(P("6.1 Java application and Repository Pattern", "Subsection"))
story.append(P("LearningMaterial is the domain entity. LearningMaterialService validates and normalizes input, then calls the LearningMaterialRepository interface. PostgresLearningMaterialRepository uses JDBC; MongoLearningMaterialRepository uses the MongoDB Java Driver. RepositoryFactory reads DB_TYPE and returns the selected repository. The service receives the repository through its constructor, so changing the database does not require a change to business logic.", "Body"))
story.append(make_table([
    ["Component", "Responsibility"],
    ["LearningMaterial", "Domain data: id, courseId, title, description, type, and resourceUrl."],
    ["LearningMaterialRepository", "Persistence contract shared by both implementations."],
    ["LearningMaterialService", "Validation, normalization, and application operations."],
    ["RepositoryFactory", "Reads DB_TYPE and constructs the configured repository."],
    ["Postgres / Mongo repositories", "Persist the same logical entity using JDBC or the MongoDB Driver."],
], [154, 349]))
story.append(P("6.2 Database design and configuration", "Subsection"))
story.append(P("PostgreSQL uses the learning_materials table defined in src/main/resources/schema.sql. MongoDB stores documents in the learningMaterials collection; the repository creates a unique index on id. Connection settings are read from the root .env file, with system environment variables taking precedence.", "Body"))
story.append(make_table([
    ["Setting", "Purpose"],
    ["DB_TYPE", "Java repository selection: postgres or mongo."],
    ["PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD", "PostgreSQL connection settings for the Java and web applications."],
    ["MONGODB_URI, MONGODB_DATABASE", "MongoDB server URI and database name for Java."],
], [220, 283]))
story.append(P("6.3 Input validation", "Subsection"))
story.append(P("The Java service requires a course ID, title, supported type, and valid HTTP/HTTPS resource URL. It generates a UUID when a new material has no ID, trims string values, and treats a missing description as empty text.", "Body"))

# Web application page
story.append(PageBreak())
story.append(P("7. Web Application", "Section"))
story.append(P("The web interface is a static HTML page styled with CSS and enhanced with plain JavaScript. It uses fetch() to call the Node.js API, display the materials list, and submit create, edit, and delete actions. The web backend connects to PostgreSQL through the pg package and uses the PostgreSQL environment settings regardless of the Java DB_TYPE value.", "Body"))
story.append(P("7.1 REST API endpoints", "Subsection"))
story.append(make_table([
    ["Method", "Path", "Operation"],
    ["GET", "/items", "List learning materials."],
    ["GET", "/items/:id", "Retrieve one material by ID."],
    ["POST", "/items", "Create a material."],
    ["PUT", "/items/:id", "Replace/update a material."],
    ["DELETE", "/items/:id", "Delete a material."],
], [70, 140, 293]))
story.append(P("7.2 Frontend behavior", "Subsection"))
story.append(P("The single-page interface includes a form for course ID, material type, title, description, and resource URL, plus a table for the current records. It updates the displayed list after API operations and supports canceling an edit.", "Body"))
story.append(P("7.3 Database separation", "Subsection"))
story.append(P("The Java CLI can be configured for PostgreSQL or MongoDB. The web application uses PostgreSQL only. The two databases are independent and are not automatically synchronized.", "Body"))
story.append(P("8. Verification Notes", "Section"))
story.append(P("The student confirmed that all required CRUD workflows were checked for the Java application with PostgreSQL and MongoDB, and for the Node.js web application with PostgreSQL. The checked actions included creating, listing, retrieving, updating, and deleting learning materials. The report records the confirmation; detailed test logs and environment version numbers were not supplied.", "Body"))
story.append(P("9. Conclusion", "Section"))
story.append(P("The project combines a Java CRUD application, interchangeable PostgreSQL and MongoDB repositories, and a browser-based CRUD application backed by a Node.js REST API. The Repository Pattern isolates Java business logic from database access, while environment configuration selects the persistence implementation. The student reports that the required CRUD scenarios were verified across both Java database options and the PostgreSQL-backed web application.", "Body"))
story.append(P("10. Source Code and Submission", "Section"))
story.append(P('Git repository: <link href="https://github.com/K1rito1337/ccFinalExam" color="#1769AA">https://github.com/K1rito1337/ccFinalExam</link>', "Body"))
story.append(P("The PDF report is prepared for submission before the oral examination. The defense requires a presentation, a five-minute speech, and a live demonstration of the application running locally. Submission email: cceken@ku.edu.kz.", "Body"))


doc = ReportDocTemplate(str(OUT))
doc.build(story)
print(OUT)
