"""Run from repository root with the guide-only environment."""

from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
import pymupdf
import re

root = Path(__file__).resolve().parents[2]
src = Path(__file__).parent
chapters = [
    s.split("|") for s in (src / "chapters.txt").read_text(encoding="utf8").splitlines()
]
questions = (src / "questions.txt").read_text(encoding="utf8").splitlines()
assert len(chapters) == 22 and len(set(questions)) == 200
navy, teal, grey = "#102942", "#006C66", "#425971"
bold, regular, mono = "Helvetica-Bold", "Helvetica", "Courier"
W, H = 520, 724


def label(x, y, s, n=11, font=regular, color=navy):
    assert 18 <= y <= H - 10 and x + stringWidth(s, font, n) <= W - 12, (s, y)
    c.setFillColor(color)
    c.setFont(font, n)
    c.drawString(x, y, s)


def page(title):
    global y
    c.showPage()
    label(
        38,
        688,
        "CIVICSENSE    /    FIELD NOTES                                      02 JAN 2027",
        9,
        bold,
        teal,
    )
    label(38, 26, "KOLKATA     /     INDEPENDENT STUDENT PROJECT", 8, bold, grey)
    label(450, 26, str(c.getPageNumber()).zfill(3), 10, bold, teal)
    label(38, 648, title, 18, bold)
    y = 618


def space(h):
    if y - h < 44:
        page(section + "   /   continued")


def lines(s, n, font):
    out = []
    line = ""
    for w in s.split():
        if stringWidth(line + " " + w, font, n) > 440:
            out.append(line)
            line = ""
        while stringWidth(w, font, n) > 440:
            out.append(w[:64])
            w = w[64:]
        line = (line + " " + w).strip()
    return out + [line]


def para(s, n=11, font=regular, color=navy):
    global y
    rows = lines(s, n, font)
    space(len(rows) * (n + 5) + 9)
    for t in rows:
        label(38, y, t, n, font, color)
        y -= n + 5
    y -= 9


def code(s):
    global y
    for row in s.splitlines():
        while row:
            space(15)
            label(38, y, row[:83], 8.7, mono, teal)
            row = row[83:]
            y -= 14
    y -= 8


def diagram(title, rows):
    global y
    space(45 + len(rows) * 30)
    para(title, 11, bold, teal)
    for row in rows:
        for i, t in enumerate(row):
            x = 38 + i * 160
            c.setFillColor("#E4F4F2")
            c.roundRect(x, y - 6, 122, 21, 4, fill=1, stroke=0)
            label(x + 6, y, t, 9, bold)
            if i != len(row) - 1:
                label(x + 128, y, "---->", 10, bold, teal)
        y -= 30


def capture(name, x, width, height):
    image = ImageReader(str(root / "docs/preview" / name))
    a, b = image.getSize()
    scale = min(width / a, height / b)
    c.drawImage(image, x, y - b * scale, a * scale, b * scale)


def qa(i):
    q, a = questions[i - 1].split("?", 1)
    space(48 + 16 * len(lines(a, 11, regular)) + 16 * len(lines(q, 11, bold)))
    para(f"Q{i:03}   {q}?", 11, bold, teal)
    para(a)


def chapter(k):
    global section, y
    title, a, b = chapters[k - 1]
    section = f"{k:02}   {title}"
    page(section)
    toc[k] = c.getPageNumber()
    c.bookmarkPage(str(k))
    c.addOutlineEntry(section, str(k))
    para(f"{k}.1    Core idea", 11, bold, teal)
    para(a)
    para(f"{k}.2    Implementation and limits", 11, bold, teal)
    para(b)
    if k == 1:
        space(245)
        capture("login-light-390.png", 40, 170, 237)
        capture("login-dark-390.png", 260, 170, 237)
        y -= 250
        para(
            "Figure 1. Existing synthetic login previews in the two themes. Source: docs/preview.",
            9,
        )
    if k == 2:
        code(
            "2f30cea foundation    8b92f1f acquisition   98b3174 Kolkata\nedafba9 analysis      1a76f2a road audit    fcd6783 annotation\ne175fa4 mobile        438cffc API           37846e0 browser login\nb4e70ed retry fix     b5ef615 guidance      3344727 dependency update"
        )
    if k == 3:
        code("counts = Counter(['road', 'road', 'drain'])\ncounts['road']  # 2")
        para(
            "Counter builds one entry per distinct string. The second lookup reads the frequency. The production retrieval module counts character windows instead of whole words."
        )
    if k == 4:
        diagram(
            "4.3    Component and data flow",
            [
                ["Citizen PWA", "FastAPI service", "PostgreSQL"],
                ["Private reviewer", "SQLite events", "Readiness check"],
                ["Approved labels", "Offline experiment", "Evaluation gate"],
            ],
        )
        diagram(
            "4.4    Submission sequence / time runs down",
            [
                ["1 Browser", "POST /reports", "Session checks"],
                ["2 API", "Validate photo", "Commit case"],
                ["3 API", "Case reference", "Private desk"],
            ],
        )
    if k == 5:
        space(215)
        capture("report-light-1440.jpg", 38, 440, 198)
        y -= 210
        para(
            "Figure 2. Public report entry, desktop preview. Check the live form for current wording.",
            9,
        )
    if k == 6:
        code(
            '@router.post("/auth/register", status_code=202)\n@router.get("/complaints/{case_id}/history", response_model=list[Event])'
        )
        para(
            "These decorators belong to different handlers. The first selects the creation verb and response status. The second binds the identifier in braces and constrains the response to a list of events."
        )
    if k == 7:
        diagram(
            "7.3    ER / each arrow points from child to parent",
            [
                ["sessions.user_id", "accounts.id"],
                ["complaints.owner_id", "accounts.id"],
                ["status_history", "complaints", "accounts"],
                ["photos / observations", "complaints.id"],
                ["review_links", "source and target", "complaints.id"],
            ],
        )
        para(
            "Audit events optionally reference account and complaint. History actors and link reviewers reference accounts directly. Challenges track verification separately.",
            10,
        )
        code("SELECT category, count(*) FROM complaints GROUP BY category;")
        page("07   Schema and cardinalities")
        para("UML association view / backend/models.py", 13, bold, teal)
        code("""Account  1 ------- 0..* Session       user_id
Account  1 ------- 0..* Complaint     owner_id
Account  1 ------- 0..* Change        actor_id
Account  1 ------- 0..* ReviewLink    reviewer
Case     1 ------- 0..* Change        complaint_id
Case     1 ------- 0..1 Photo         complaint_id
Case     1 ------- 0..* Observation   complaint_id
Case     1 ------- 0..1 ReviewLink    source
Case     1 ------- 0..* ReviewLink    target
Account 0..1 ----- 0..* Audit         actor_id
Case    0..1 ----- 0..* Audit         complaint_id""")
        para(
            "Case denotes Complaint. Account denotes User. Read each row left to right. One case may have many observations but at most one initial photo because the photo key is also the case reference. Stars mean many. A zero makes the association optional."
        )
        para("SQL exercise / include cases without follow-ups", 11, bold, teal)
        code("""SELECT c.id, COUNT(o.complaint_id)
FROM complaints AS c
LEFT JOIN observations AS o ON o.complaint_id = c.id
GROUP BY c.id;""")
        para(
            "Work on synthetic data. COUNT of the nullable joined field yields zero when no observation matches. COUNT(*) would count the placeholder row. User-facing queries also need explicit access restrictions."
        )
    if k == 8:
        para(
            "Worked example. A forecast made at submission can use the creation weekday. The eventual close date would reveal the answer indirectly. Split chronologically and fit encoders on earlier records only."
        )
    if k == 9:
        space(184)
        para("9.3    Training review queue / 2 January snapshot", 11, bold, teal)
        for name, count in [
            ("Pending", 304),
            ("No visible pothole", 47),
            ("Uncertain", 12),
            ("Poor quality", 8),
            ("Needs correction", 7),
            ("Pothole present", 12),
        ]:
            label(38, y, name, 10)
            c.setFillColor(teal)
            c.rect(160, y, 260 * count / 390, 8, fill=1, stroke=0)
            label(435, y, str(count), 10, bold)
            y -= 19
        para(
            "At the 86-image checkpoint of 489 development images, 59 were usable including 12 positives (20.3%). All 99 validation items were pending. Source: ml.readiness and docs/vision/summary.json.",
            10,
        )
        para("Paired mode binds one session to one reviewer queue. Use the two assigned phone addresses and a trusted HTTPS certificate. In ml/review.py, BEGIN IMMEDIATE serializes competing writes before the ownership and revision checks. Confirm Save and continue. Pending work is balanced again on restart. Never treat an unfinished choice as a label.",10)
    if k == 10:
        diagram(
            "10.3    Custom CNN / proposed fit",
            [
                ["RGB tensor", "Conv + ReLU", "Max pool"],
                ["Final feature maps", "Spatial mean", "Binary logit"],
            ],
        )
        code(
            "loss = torch.nn.BCEWithLogitsLoss()\noptimizer.zero_grad()\n# forward pass and backward pass\noptimizer.step()"
        )
    if k == 11:
        code("weight = (1 + log(n)) * (1 + log((1 + N) / (1 + df)))")
        para(
            "For two candidate documents a term appearing once in each has weight 1 in each. A term occurring once in only one document has weight 1 + log(3/2), about 1.405. Normalize before scoring."
        )
        para("Offline classification / ml/text_experiment.py", 11, bold, teal)
        para(
            "Scikit-learn joins a TF-IDF vectorizer to logistic regression. The classifier learns a weight per feature and class. A weighted sum ranks class evidence. Balanced class weights increase the cost of errors on rare categories. Fit only on training groups. Review language-specific support and confusion matrices before interpreting overall F1. The script exists but has no approved training corpus."
        )
    if k == 12:
        code(
            "Actual / predicted     present    absent\npresent                   TP        FN\nabsent                    FP        TN\n\nProtocol                 fit       validation\nMajority / CNN / Mobile   blocked   no usable validation labels\nWaste detection          pending   no accepted task dataset\nClosure regression       pending   no verified Indian outcomes"
        )
    if k == 13:
        code("python -m scripts.check_tracking\npython -m ml.readiness")
        para(
            "Use the tracking environment for the first command and project environment for the second. Readiness is an eligibility report. A hash alone cannot authorize a fit."
        )
        para("Run python -m ml.preflight before fitting. The script verifies development hashes and reports missing pins. A changed approval digest stops the experiment. After approval, --export writes a private candidate and a report last, so an interrupted directory without a report is never treated as complete. A candidate is ineligible for deployment until independently reviewed.",10)
    if k == 14:
        para(
            "Review case. The compatibility route had inconsistent controls. The corrected browser pathway restricts writes and compares evidence before accepting retries. A different image must conflict. Do not publish request payloads from security investigations."
        )
        para("The sliding window in backend/limits.py measures the last 60 seconds. A lock protects simultaneous updates. Expired keys leave in order of last accepted use. When full, it rejects new keys without evicting a live budget. Production replicas still require shared enforcement.",10)
    if k == 15:
        code(
            "tests/test_browser_auth.py     role and submission cases\ntests/test_calibration.py      synthetic calibration and artifacts\ntests/test_backup_reviews.py   isolated journal restore\nscripts/test_postgres.py       disposable integration checks"
        )
        para("Update: 130 tests per database including paired review. Scripts/test_postgres.py with CIVIC_SCALE=1 synchronizes clients with a barrier. Local readiness p95 rose from 94.6 ms at 10 to 930 ms at 100. Combined client/server memory reached 104.7 MiB at the last sample. This does not measure sustained user capacity. Scheduled CI requires the workflow on the default branch.",10)
    if k == 16:
        code(
            "git status -sb\ngit config --local user.email\ngh api user --jq .login\ngh pr view 3 --json headRefOid,reviewDecision,mergeable"
        )
        para("Ajay approved the Pillow correction and the synchronized citizen branch after independent review. Ananya merged #4 at f90535e and #2 at 59bb807. The remaining ML branch needs review on its current commit. On Windows, scripts/daily.py records local job results. Check both the timestamp and state to distinguish stale success from a fresh run.",10)
    if k == 17:
        for path, term, explanation in [
            (
                "backend/retrieval.py",
                "def features",
                "Normalize before counting so equivalent Unicode input shares features. The padded windows capture word edges.",
            ),
            (
                "backend/grid.py",
                "def groups",
                "Convert cells to integer indices before looking up orthogonal neighbors. No individual location enters this function.",
            ),
            (
                "ml/review.py",
                "CREATE TABLE IF NOT EXISTS events",
                "SQLite assigns revision order. Retain previous decisions for provenance and compare only the latest vote per reviewer.",
            ),
            (
                "scripts/backup_reviews.py",
                "def snapshot",
                "A read transaction fixes the source snapshot. The backup API includes committed WAL data. Reopen independently to check the restored events.",
            ),
        ]:
            rows = (root / path).read_text(encoding="utf8").splitlines()
            j = next(i for i, r in enumerate(rows) if term in r)
            space(210)
            para(path, 11, bold, teal)
            code("\n".join(rows[j : j + 8]))
            para(explanation)
    if k == 18:
        for start, end, level in [
            (1, 60, "Beginner"),
            (61, 130, "Intermediate"),
            (131, 200, "Advanced"),
        ]:
            section = "18   " + level
            space(160)
            para(level, 14, bold, teal)
            for i in range(start, end + 1):
                qa(i)
    if k == 19:
        para(
            "Live sequence. Open the public guide, switch language, sign in with a synthetic account and submit a text case. Refresh the private desk. Add safe follow-up evidence. Open a separate administrator session, show search and explain small-cell suppression. End by signing out. If the network fails, show a labeled saved preview and explain the missing server confirmation."
        )
    if k == 20:
        para(
            "Team rehearsal. Each person should name a change, the evidence they personally checked and who reviewed it. If you cannot trace ownership to a commit or review, describe it as a team decision and verify before putting it on an individual CV."
        )
    if k == 21:
        block = False
        for row in (root / "docs/HANDOFF.md").read_text(encoding="utf8").splitlines():
            if row.startswith("```"):
                block = not block
            elif block:
                code(row)
            elif row.startswith("## "):
                para(row[3:], 12, bold, teal)
            elif row and not row.startswith("#"):
                para(row, 10)
    if k == 22:
        para("Sources and revision trail", 12, bold, teal)
        for s in [
            "Ananya Roy, CivicSense AI repository. Review PRs 1 to 4 and docs/security/risk-register.md. https://github.com/ananya331/CivicSense-AI",
            "Arya et al. RDD2022 v1. https://doi.org/10.6084/m9.figshare.21431547.v1 See docs/vision/README.md before reuse.",
            "Geography and complaint benchmarks: DataMeet Kolkata and NYC Open Data 311. See docs/datasets for original attribution and acquisition limits.",
            "Engineering sources: docs/architecture.md, docs/backend.md, docs/vision/experiment.md, docs/local-platform.md, tests and frontend/tests.",
            "Dependency review: https://github.com/advisories/GHSA-rr9w-vmjp-9cg9",
        ]:
            para(s, 10)


for short in (False, True):
    name = (
        "Quick_Interview_Revision" if short else "Complete_Project_and_Interview_Guide"
    )
    dest = root / ("CivicSense_AI_" + name + ".pdf")
    toc = {}
    for iteration in range(2):
        c = Canvas(str(dest), pagesize=(W, H))
        c.setTitle("CivicSense AI | " + name.replace("_", " "))
        c.setAuthor("CivicSense AI project")
        c.setFillColor(navy)
        c.rect(0, 0, W, H, fill=1, stroke=0)
        label(
            40,
            645,
            "KOLKATA    /    ENGINEERING SERIES     •     02 JAN 2027",
            10,
            bold,
            "#76E1CE",
        )
        label(40, 445, "CivicSense AI", 41, bold, "#FFFFFF")
        label(40, 401, name.replace("_", " "), 17, bold, "#76E1CE")
        label(40, 175, "Ananya Roy   /   Ajay Bhakat", 17, bold, "#FFFFFF")
        label(
            40,
            135,
            "Student edition    •    Local prototype    •    Model training pending",
            10,
            regular,
            "#FFFFFF",
        )
        if short:
            section = "Revision"
            page("01   The project in one minute")
            for k in [19, 20]:
                for s in chapters[k - 1][1:]:
                    para(s)
            page("02   Evidence and commands")
            para(chapters[14][2])
            para("Latest: 130 tests per database. Paired review isolates queues and uses transaction locks. Private Wi-Fi requires trusted HTTPS and both phone addresses. A burst of 100 readiness calls passed at p95 930 ms. It does not measure uploads.",10)
            para(
                "At the 86-image checkpoint, 59 usable training labels and no usable validation labels. Run python -m ml.preflight. No trained model or production release. Ajay approved #4 and #2, merged through Ananya. Daily backup and security tasks run at 06:00 and 07:00 local when prerequisites are available."
            )
            para(chapters[11][1])
            code(
                "python scripts/test_windows.py\npython scripts/test_postgres.py\npython -m ml.readiness\nnpm.cmd run build --prefix frontend\ngit status -sb"
            )
            page("03   Questions to rehearse")
            for i in [3, 6, 29, 42, 54, 69, 87, 92, 110, 125, 143, 160, 177, 193]:
                qa(i)
        else:
            page("Contents")
            for k, (title, _, _) in enumerate(chapters, 1):
                label(38, y, str(k).zfill(2), 11, bold, teal)
                label(72, y, title, 11)
                label(446, y, str(toc.get(k, "")), 11, bold, teal)
                y -= 24
            for k in range(1, 23):
                chapter(k)
        c.save()
    with pymupdf.open(dest) as doc:
        text = ""
        for pg in doc:
            text += pg.get_text()
            assert len(pg.get_text()) > 70
            pg.get_pixmap(matrix=pymupdf.Matrix(0.45, 0.45))
            for box in pg.get_text("blocks"):
                assert box[0] >= 0 and box[2] <= W and box[1] >= 0 and box[3] <= H
        if not short:
            assert (
                len(doc.get_toc()) == 22
                and len(set(re.findall(r"Q\d{3}", text))) == 200
            )
        print(dest, len(doc), "pages", len(text), "characters")
