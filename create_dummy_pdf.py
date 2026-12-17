"""Create a selectable-text sample PDF for testing the Traditional RAG app."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

OUTPUT = Path(__file__).resolve().parent / "dummy_company_handbook.pdf"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="DocTitle", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=21, leading=26, alignment=TA_CENTER, textColor=colors.HexColor("#17365D"),
    spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="SubTitle", parent=styles["Normal"], fontSize=9, leading=13,
    alignment=TA_CENTER, textColor=colors.HexColor("#526477"), spaceAfter=18,
))
styles.add(ParagraphStyle(
    name="SectionHeading", parent=styles["Heading2"], fontSize=13, leading=17,
    textColor=colors.HexColor("#174A7E"), spaceBefore=12, spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="BodyCustom", parent=styles["BodyText"], fontSize=9.5, leading=14,
    spaceAfter=7,
))
styles.add(ParagraphStyle(
    name="SmallNote", parent=styles["BodyText"], fontSize=8, leading=11,
    textColor=colors.HexColor("#526477"),
))

story = [
    Paragraph("ACME TECHNOLOGIES", styles["DocTitle"]),
    Paragraph("SAMPLE COMPANY HANDBOOK & CUSTOMER POLICY GUIDE", styles["SubTitle"]),
    Paragraph("<b>Document type:</b> Internal training sample &nbsp;&nbsp; <b>Version:</b> 1.0 &nbsp;&nbsp; <b>Effective date:</b> 1 December 2026", styles["BodyCustom"]),
    Paragraph("About This Handbook", styles["SectionHeading"]),
    Paragraph("This fictional handbook describes the basic customer policies and employee procedures of Acme Technologies. It is provided as sample content for testing a local Retrieval-Augmented Generation (RAG) application. All company names, policies, and contact details in this document are fictional.", styles["BodyCustom"]),
    Paragraph("1. Customer Refund Policy", styles["SectionHeading"]),
    Paragraph("Customers may request a refund within <b>30 calendar days</b> from the original purchase date. Refund requests submitted after this period are normally not eligible, unless an exception is approved by the Customer Experience Manager.", styles["BodyCustom"]),
    Paragraph("To request a refund, the customer must provide a valid order ID or purchase invoice, the registered email address, and a short explanation of the issue. The support team reviews the request and may ask for additional information before making a decision.", styles["BodyCustom"]),
    Paragraph("Once a refund is approved, Acme Technologies sends the amount back to the original payment method. The company initiates the refund within <b>5 business days</b> after approval. The customer's bank or payment provider may need an additional <b>5 to 7 business days</b> to display the credit.", styles["BodyCustom"]),
    Paragraph("Digital services that have been fully consumed, fraudulent purchases, and purchases made using invalid payment details are not eligible for a standard refund. These cases are reviewed individually by the Customer Experience Manager.", styles["BodyCustom"]),
    Paragraph("2. Customer Support Policy", styles["SectionHeading"]),
    Paragraph("The Customer Support team operates Monday through Friday, from <b>9:00 AM to 6:00 PM India Standard Time (IST)</b>. The team is closed on weekends and officially observed public holidays.", styles["BodyCustom"]),
    Paragraph("Customers can submit support tickets at any time through the help portal. Tickets received outside business hours enter the queue and are reviewed on the next working day. Standard first response time is one business day.", styles["BodyCustom"]),
    Paragraph("For urgent account-security issues, customers should select the 'Security Concern' category in the help portal. The security response team prioritizes these reports.", styles["BodyCustom"]),
    Paragraph("3. Account Security Rules", styles["SectionHeading"]),
    Paragraph("All employees must enable multi-factor authentication (MFA) on company accounts. Passwords and one-time verification codes must never be shared with another person. Employees should use a unique password for company systems.", styles["BodyCustom"]),
    Paragraph("Any suspected account compromise, unexpected login notification, or accidental disclosure of confidential information must be reported to the IT Security team immediately. Employees must not investigate suspected malware by opening suspicious attachments.", styles["BodyCustom"]),
    PageBreak(),
    Paragraph("4. Product Delivery Policy", styles["SectionHeading"]),
    Paragraph("Standard domestic orders are normally delivered within <b>3 to 5 business days</b> after dispatch. Delivery estimates may vary based on the destination PIN code, courier availability, severe weather, and public holidays.", styles["BodyCustom"]),
    Paragraph("A tracking link is sent to the customer's registered email address after the order is dispatched. If tracking information has not changed for more than 48 hours, the customer may contact support with the order ID.", styles["BodyCustom"]),
    Paragraph("5. Employee Leave Policy", styles["SectionHeading"]),
    Paragraph("Full-time employees receive 18 days of paid annual leave and 8 days of casual leave per calendar year. Leave requests should be submitted through the HR portal and approved by the employee's reporting manager before the leave begins, except in emergencies.", styles["BodyCustom"]),
    Paragraph("Employees should normally submit planned annual leave requests at least 5 working days in advance. Unused leave is handled according to the applicable employment agreement and local law.", styles["BodyCustom"]),
    Paragraph("6. Working Hours and Holidays", styles["SectionHeading"]),
    Paragraph("The standard office schedule is Monday to Friday, 9:30 AM to 6:30 PM IST, with a one-hour lunch break. Individual teams may follow an approved flexible schedule. The HR team publishes the annual holiday calendar at the beginning of each year.", styles["BodyCustom"]),
    Paragraph("7. Frequently Asked Questions", styles["SectionHeading"]),
]

faq_rows = [
    ["Question", "Answer"],
    ["How long do I have to request a refund?", "You can request a refund within 30 calendar days of purchase."],
    ["How long does the company take to initiate an approved refund?", "The company initiates it within 5 business days after approval."],
    ["When will the refund appear in my bank account?", "The bank or payment provider may take another 5 to 7 business days."],
    ["What proof is required for a refund?", "A valid order ID or purchase invoice, registered email address, and reason for the request."],
    ["When is customer support available?", "Monday to Friday, 9:00 AM to 6:00 PM IST, excluding public holidays."],
    ["How long does standard domestic delivery take?", "Usually 3 to 5 business days after dispatch."],
    ["How many paid annual leave days are provided?", "18 days per calendar year for full-time employees."],
]
table_data = [
    [Paragraph(f"<b>{cell}</b>" if i == 0 else cell, styles["BodyCustom"]) for cell in row]
    for i, row in enumerate(faq_rows)
]
table = Table(table_data, colWidths=[65 * mm, 105 * mm], repeatRows=1, hAlign="LEFT")
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE8F3")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#17365D")),
    ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B8C7D6")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("LEFTPADDING", (0, 0), (-1, -1), 7),
    ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ("TOPPADDING", (0, 0), (-1, -1), 6),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
]))
story.extend([
    table,
    Spacer(1, 12),
    Paragraph("Document end. This is fictional sample data intended only for software testing and learning.", styles["SmallNote"]),
])

def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#718096"))
    canvas.drawString(20 * mm, 12 * mm, "Acme Technologies — Sample Handbook")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    rightMargin=20 * mm, leftMargin=20 * mm,
    topMargin=18 * mm, bottomMargin=20 * mm,
    title="Acme Technologies Sample Company Handbook",
    author="OpenAI - Sample Document Generator",
)
doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
print(f"Created: {OUTPUT}")
print(f"Size: {OUTPUT.stat().st_size} bytes")
