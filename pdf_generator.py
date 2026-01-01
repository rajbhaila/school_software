from reportlab.lib.pagesizes import mm, inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
from database import db
import qrcode
from io import BytesIO
from reportlab.lib.units import mm
from reportlab.graphics.barcode import code128, code39
from reportlab.graphics.shapes import Drawing

# Register fonts for better compact display
try:
    pdfmetrics.registerFont(TTFont('Arial', 'arial.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Bold', 'arialbd.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Narrow', 'arialn.ttf'))
except:
    pass  # Use default fonts if Arial not available

def get_school_info():
    """Get school information from database"""
    info = {}
    settings = db.fetch_all("SELECT setting_key, setting_value FROM system_settings")
    for key, value in settings:
        info[key] = value
    return info

def generate_admission_receipt(student_data):
    """Generate COMPACT PDF admission receipt (Thermal style)"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"admission_receipt_{student_data['admission_no']}_{timestamp}.pdf"
    filepath = os.path.join("receipts", filename)
    
    # Create receipts directory if not exists
    os.makedirs("receipts", exist_ok=True)
    
    # Thermal receipt size: 80mm width (matches most thermal printers)
    page_width = 80 * mm
    # Height auto (content-based) - set large enough, SimpleDocTemplate will adjust
    page_height = 297 * mm  # A4 height, but content will determine actual height
    
    # Create PDF document with VERY SMALL margins
    doc = SimpleDocTemplate(
        filepath, 
        pagesize=(page_width, page_height),
        leftMargin=3 * mm,
        rightMargin=3 * mm,
        topMargin=3 * mm,
        bottomMargin=3 * mm
    )
    story = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # School info
    school_info = get_school_info()
    
    # COMPACT Title style - Very small, centered
    title_style = ParagraphStyle(
        'CompactTitle',
        parent=styles['Normal'],
        fontSize=10,
        alignment=1,  # Center
        textColor=colors.black,
        spaceAfter=2,
        leading=11  # Tight line spacing
    )
    
    # School name - USE SETTINGS FROM DATABASE
    school_name = school_info.get('school_name', 'MAHRISHI COLLEGE OF EDUCATION')
    story.append(Paragraph(school_name, title_style))
    
    # Compact address - smaller font
    address_style = ParagraphStyle(
        'CompactAddress',
        parent=styles['Normal'],
        fontSize=7,
        alignment=1,
        textColor=colors.black,
        spaceAfter=1,
        leading=8
    )
    school_address = school_info.get('school_address', 'BHARWARI KAUSHAMBI-212201')
    story.append(Paragraph(school_address, address_style))
    
    # Phone/Email - even smaller
    contact_style = ParagraphStyle(
        'CompactContact',
        parent=styles['Normal'],
        fontSize=6,
        alignment=1,
        textColor=colors.black,
        spaceAfter=3,
        leading=7
    )
    school_phone = school_info.get('school_phone', '7303858365')
    school_email = school_info.get('school_email', '')
    if school_email:
        contact_text = f"Ph: {school_phone} | Email: {school_email}"
    else:
        contact_text = f"For Complaints: {school_phone}"
    
    story.append(Paragraph(contact_text, contact_style))
    
    # Divider line
    story.append(Paragraph("<hr/>", ParagraphStyle('Divider', parent=styles['Normal'], fontSize=1)))
    story.append(Spacer(1, 2))
    
    # Receipt title - Compact
    receipt_title = ParagraphStyle(
        'CompactReceiptTitle',
        parent=styles['Normal'],
        fontSize=9,
        alignment=1,
        textColor=colors.black,
        spaceAfter=3,
        leading=10,
        fontName='Helvetica-Bold'
    )
    story.append(Paragraph("ADMISSION RECEIPT", receipt_title))
    
    # Receipt header with number and date - Very compact table
    header_data = [
        [f"<b>Receipt No:</b> {student_data['admission_no']}", f"<b>Date:</b> {datetime.now().strftime('%d-%m-%Y')}"]
    ]
    
    header_table = Table(header_data, colWidths=[35*mm, 35*mm])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ('TOPPADDING', (0, 0), (-1, -1), 1),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 3))
    
    # Student details in COMPACT table
    student_details = [
        ["<b>Admission No:</b>", student_data['admission_no']],
        ["<b>Student Name:</b>", student_data['student_name']],
        ["<b>Father's Name:</b>", student_data['father_name']],
        ["<b>Mother's Name:</b>", student_data['mother_name']],
        ["<b>Class:</b>", student_data['class']],
        ["<b>Session:</b>", student_data['session']],
        ["<b>Gender:</b>", student_data['gender']],
        ["<b>Mobile:</b>", student_data['mobile']],
        ["<b>Admission Date:</b>", student_data['admission_date']]
    ]
    
    student_table = Table(student_details, colWidths=[30*mm, 44*mm])
    student_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ('TOPPADDING', (0, 0), (-1, -1), 1),
        ('LEFTPADDING', (0, 0), (0, -1), 0),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
    ]))
    
    story.append(student_table)
    story.append(Spacer(1, 5))
    
    # Divider line
    story.append(Paragraph("<hr/>", ParagraphStyle('Divider', parent=styles['Normal'], fontSize=1)))
    story.append(Spacer(1, 3))
    
    # Declaration - Very compact
    declaration_style = ParagraphStyle(
        'CompactDeclaration',
        parent=styles['Normal'],
        fontSize=6,
        alignment=0,
        textColor=colors.black,
        spaceAfter=2,
        leading=7
    )
    
    story.append(Paragraph("<b>Declaration:</b>", declaration_style))
    story.append(Paragraph("I hereby declare that the information provided is true and correct to the best of my knowledge.", declaration_style))
    story.append(Spacer(1, 5))
    
    # Signature area - Compact
    sign_data = [
        ["", ""],
        ["Parent/Guardian Signature", "School Authority"],
        ["", ""],
        ["Date: __________", "Date: __________"]
    ]
    
    sign_table = Table(sign_data, colWidths=[35*mm, 35*mm])
    sign_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 6),
        ('FONTSIZE', (0, 1), (-1, 1), 7),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('LINEABOVE', (0, 1), (0, 1), 0.5, colors.black),
        ('LINEABOVE', (1, 1), (1, 1), 0.5, colors.black),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    story.append(sign_table)
    story.append(Spacer(1, 3))
    
    # Generate QR Code for admission number
    try:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=2,
            border=1,
        )
        qr.add_data(student_data['admission_no'])
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        img_bytes = BytesIO()
        qr_img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        qr_image = Image(img_bytes, width=20*mm, height=20*mm)
        story.append(qr_image)
    except:
        pass  # Skip QR if generation fails
    
    # Footer - Very small
    footer_style = ParagraphStyle(
        'CompactFooter',
        parent=styles['Normal'],
        fontSize=5,
        alignment=1,
        textColor=colors.grey,
        spaceAfter=0,
        leading=6
    )
    
    story.append(Spacer(1, 2))
    story.append(Paragraph(f"Generated on: {datetime.now().strftime('%d-%m-%Y %H:%M')}", footer_style))
    story.append(Paragraph("Computer generated receipt", footer_style))
    
    # Build PDF
    doc.build(story)
    return filepath

def generate_fee_receipt(payment_data):
    """Generate COMPACT PDF fee receipt (Thermal style)"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"fee_receipt_{payment_data['receipt_no']}_{timestamp}.pdf"
    filepath = os.path.join("receipts", filename)
    
    # Create receipts directory if not exists
    os.makedirs("receipts", exist_ok=True)
    
    # Thermal receipt size: 80mm width
    page_width = 80 * mm
    page_height = 297 * mm  # Will adjust to content
    
    # Create PDF document with minimal margins
    doc = SimpleDocTemplate(
        filepath, 
        pagesize=(page_width, page_height),
        leftMargin=3 * mm,
        rightMargin=3 * mm,
        topMargin=3 * mm,
        bottomMargin=3 * mm
    )
    story = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # School info
    school_info = get_school_info()
    
    # COMPACT Header - USE SETTINGS FROM DATABASE
    header_style = ParagraphStyle(
        'ThermalHeader',
        parent=styles['Normal'],
        fontSize=10,
        alignment=1,
        textColor=colors.black,
        spaceAfter=1,
        leading=11,
        fontName='Helvetica-Bold'
    )
    
    # Use school name from settings
    school_name = school_info.get('school_name', 'MAHRISHI COLLEGE OF EDUCATION')
    story.append(Paragraph(school_name, header_style))
    
    # Address - smaller
    address_style = ParagraphStyle(
        'ThermalAddress',
        parent=styles['Normal'],
        fontSize=7,
        alignment=1,
        textColor=colors.black,
        spaceAfter=1,
        leading=8
    )
    school_address = school_info.get('school_address', 'BHARWARI KAUSHAMBI-212201')
    story.append(Paragraph(school_address, address_style))
    
    # Contact - USE SETTINGS FROM DATABASE
    contact_style = ParagraphStyle(
        'ThermalContact',
        parent=styles['Normal'],
        fontSize=6,
        alignment=1,
        textColor=colors.black,
        spaceAfter=2,
        leading=7
    )
    
    school_phone = school_info.get('school_phone', '7303858365')
    school_email = school_info.get('school_email', '')
    if school_email:
        contact_text = f"Ph: {school_phone} | Email: {school_email}"
    else:
        contact_text = f"Ph: {school_phone} | Fees Session: 2024-25"
    
    story.append(Paragraph(contact_text, contact_style))
    
    # Divider
    story.append(Paragraph("<hr/>", ParagraphStyle('Divider', parent=styles['Normal'], fontSize=1)))
    story.append(Spacer(1, 2))
    
    # Receipt title
    receipt_style = ParagraphStyle(
        'ThermalReceipt',
        parent=styles['Normal'],
        fontSize=9,
        alignment=1,
        textColor=colors.black,
        spaceAfter=2,
        leading=10,
        fontName='Helvetica-Bold'
    )
    story.append(Paragraph("FEE PAYMENT RECEIPT", receipt_style))
    
    # Receipt header - very compact
    header_data = [
        [f"<b>Receipt No:</b> {payment_data['receipt_no']}", f"<b>Date:</b> {payment_data['payment_date']}"]
    ]
    
    header_table = Table(header_data, colWidths=[35*mm, 35*mm])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, 0), 'LEFT'),
        ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    story.append(header_table)
    story.append(Spacer(1, 3))
    
    # Student info - compact
    student_info = [
        ["<b>Admission No:</b>", payment_data['admission_no']],
        ["<b>Student Name:</b>", payment_data['student_name']],
        ["<b>Class:</b>", payment_data['class']],
        ["<b>Payment Mode:</b>", payment_data['payment_mode']]
    ]
    
    student_table = Table(student_info, colWidths=[25*mm, 49*mm])
    student_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
        ('TOPPADDING', (0, 0), (-1, -1), 1),
        ('LEFTPADDING', (0, 0), (0, -1), 0),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
    ]))
    
    story.append(student_table)
    story.append(Spacer(1, 3))
    
    # Divider
    story.append(Paragraph("<hr/>", ParagraphStyle('Divider', parent=styles['Normal'], fontSize=1)))
    
    # Fee details table - VERY COMPACT
    fee_header = [["<b>Description</b>", "<b>Amount (₹)</b>"]]
    
    # Calculate previously paid amount correctly
    previously_paid = payment_data['fee_paid'] - payment_data['amount_paid']
    
    fee_data = [
        ["Total Fee", f"{payment_data['total_fee']:,.2f}"],
        ["Previously Paid", f"{previously_paid:,.2f}"],
        ["Paid Now", f"{payment_data['amount_paid']:,.2f}"],
        ["", ""],  # Spacer row
        ["<b>Total Paid</b>", f"<b>{payment_data['fee_paid']:,.2f}</b>"],
        ["<b>Balance</b>", f"<b>{payment_data['fee_balance']:,.2f}</b>"]
    ]
    
    # Combine header and data
    table_data = fee_header + fee_data
    
    fee_table = Table(table_data, colWidths=[50*mm, 24*mm])
    fee_table.setStyle(TableStyle([
        # Header
        ('BACKGROUND', (0, 0), (-1, 0), colors.black),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 7),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 2),
        ('TOPPADDING', (0, 0), (-1, 0), 2),
        
        # Data
        ('ALIGN', (0, 1), (0, -1), 'LEFT'),
        ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
        ('FONTSIZE', (0, 1), (-1, -2), 7),
        ('FONTSIZE', (0, -2), (-1, -1), 8),
        ('FONTNAME', (0, -2), (-1, -1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 1),
        ('TOPPADDING', (0, 1), (-1, -1), 1),
        
        # Grid
        ('GRID', (0, 0), (-1, -1), 0.25, colors.grey),
        
        # Spacer row
        ('BACKGROUND', (0, 4), (-1, 4), colors.white),
        ('TEXTCOLOR', (0, 4), (-1, 4), colors.white),
        
        # Highlight totals
        ('BACKGROUND', (0, -2), (-1, -2), colors.HexColor('#F0F0F0')),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FFE6E6')),
    ]))
    
    story.append(fee_table)
    story.append(Spacer(1, 3))
    
    # Amount in words - compact
    from num2words import num2words
    amount_words = num2words(payment_data['amount_paid'])
    words_style = ParagraphStyle(
        'AmountWords',
        parent=styles['Normal'],
        fontSize=6,
        alignment=0,
        textColor=colors.black,
        spaceAfter=2,
        leading=7
    )
    story.append(Paragraph(f"<b>Amount in Words:</b> {amount_words.title()} Rupees Only", words_style))
    story.append(Spacer(1, 5))
    
    # Signature area - compact
    sign_data = [
        ["", ""],
        ["Parent/Guardian", "Cashier"],
        ["", ""],
        ["__________", "__________"]
    ]
    
    sign_table = Table(sign_data, colWidths=[35*mm, 35*mm])
    sign_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
    ]))
    
    story.append(sign_table)
    story.append(Spacer(1, 5))
    
    # Generate Barcode and QR Code
    try:
        # Create a drawing for barcode
        barcode_drawing = Drawing(70*mm, 15*mm)
        barcode = code128.Code128(payment_data['receipt_no'], barWidth=0.25*mm, barHeight=8*mm)
        barcode_drawing.add(barcode)
        
        # Generate QR Code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=2,
            border=1,
        )
        qr.add_data(payment_data['receipt_no'])
        qr.make(fit=True)
        
        qr_img = qr.make_image(fill_color="black", back_color="white")
        img_bytes = BytesIO()
        qr_img.save(img_bytes, format='PNG')
        img_bytes.seek(0)
        
        qr_image = Image(img_bytes, width=20*mm, height=20*mm)
        
        # Create table for barcode and QR code side by side
        code_table_data = [[barcode_drawing, qr_image]]
        code_table = Table(code_table_data, colWidths=[45*mm, 25*mm])
        code_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        story.append(code_table)
    except:
        # If barcode/QR generation fails, just show receipt number
        receipt_num_style = ParagraphStyle(
            'ReceiptNumber',
            parent=styles['Normal'],
            fontSize=8,
            alignment=1,
            textColor=colors.black,
            spaceAfter=2,
            leading=9
        )
        story.append(Paragraph(f"Receipt: {payment_data['receipt_no']}", receipt_num_style))
    
    story.append(Spacer(1, 3))
    
    # Footer - very small
    footer_style = ParagraphStyle(
        'ThermalFooter',
        parent=styles['Normal'],
        fontSize=5,
        alignment=1,
        textColor=colors.grey,
        spaceAfter=0,
        leading=6
    )
    
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}", footer_style))
    story.append(Paragraph("Thank you for your payment!", footer_style))
    story.append(Paragraph("** COMPUTER GENERATED RECEIPT - NO SIGNATURE REQUIRED **", footer_style))
    
    # Build PDF
    doc.build(story)
    return filepath

def generate_admission_report_pdf(admissions_data):
    """Generate PDF admission report (keeps original A4 format for reports)"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"admission_report_{timestamp}.pdf"
    filepath = os.path.join("reports", filename)
    
    # Create reports directory if not exists
    os.makedirs("reports", exist_ok=True)
    
    # Create PDF document (A4 for reports)
    from reportlab.lib.pagesizes import A4
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    story = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # School info
    school_info = get_school_info()
    
    # Title - USE SETTINGS FROM DATABASE
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=1,
        spaceAfter=30
    )
    
    school_name = school_info.get('school_name', 'SCHOOL NAME')
    story.append(Paragraph(school_name, title_style))
    story.append(Paragraph("ADMISSION REPORT", styles['Heading2']))
    
    # School contact info in subtitle
    school_address = school_info.get('school_address', '')
    school_phone = school_info.get('school_phone', '')
    school_email = school_info.get('school_email', '')
    
    subtitle_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    if school_address or school_phone:
        subtitle_text += f" | {school_address}"
        if school_phone:
            subtitle_text += f" | Ph: {school_phone}"
        if school_email:
            subtitle_text += f" | Email: {school_email}"
    
    story.append(Paragraph(subtitle_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Summary
    total_students = len(admissions_data)
    total_fee = sum(adm[6] for adm in admissions_data if adm[6])
    
    summary_data = [
        ["Total Students:", str(total_students)],
        ["Total Fee Assigned:", f"₹{total_fee:,.2f}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[6*cm, 6*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Admissions table
    if admissions_data:
        # Prepare table data
        table_data = [["Admission No", "Student Name", "Class", "Session", "Admission Date", "Total Fee"]]
        
        for adm in admissions_data:
            table_data.append([
                adm[0],
                adm[1],
                adm[3],
                adm[4],
                adm[5],
                f"₹{adm[6]:,.2f}" if adm[6] else "₹0.00"
            ])
        
        # Create table
        table = Table(table_data, colWidths=[3*cm, 4*cm, 3*cm, 3*cm, 3*cm, 3*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2E7D32')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('ALIGN', (4, 1), (5, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        
        story.append(table)
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        alignment=1,
        textColor=colors.grey
    )
    
    story.append(Spacer(1, 20))
    story.append(Paragraph("End of Report", footer_style))
    
    # Build PDF
    doc.build(story)
    return filepath

def generate_fee_report_pdf(payments_data):
    """Generate PDF fee collection report (keeps original A4 format for reports)"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"fee_collection_report_{timestamp}.pdf"
    filepath = os.path.join("reports", filename)
    
    # Create reports directory if not exists
    os.makedirs("reports", exist_ok=True)
    
    # Create PDF document (A4 for reports)
    from reportlab.lib.pagesizes import A4
    doc = SimpleDocTemplate(filepath, pagesize=A4)
    story = []
    
    # Get styles
    styles = getSampleStyleSheet()
    
    # School info
    school_info = get_school_info()
    
    # Title - USE SETTINGS FROM DATABASE
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=1,
        spaceAfter=30
    )
    
    school_name = school_info.get('school_name', 'SCHOOL NAME')
    story.append(Paragraph(school_name, title_style))
    story.append(Paragraph("FEE COLLECTION REPORT", styles['Heading2']))
    
    # School contact info in subtitle
    school_address = school_info.get('school_address', '')
    school_phone = school_info.get('school_phone', '')
    school_email = school_info.get('school_email', '')
    
    subtitle_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    if school_address or school_phone:
        subtitle_text += f" | {school_address}"
        if school_phone:
            subtitle_text += f" | Ph: {school_phone}"
        if school_email:
            subtitle_text += f" | Email: {school_email}"
    
    story.append(Paragraph(subtitle_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Summary
    total_collections = len(payments_data)
    total_amount = sum(pmt[4] for pmt in payments_data if pmt[4])
    
    summary_data = [
        ["Total Collections:", str(total_collections)],
        ["Total Amount:", f"₹{total_amount:,.2f}"]
    ]
    
    summary_table = Table(summary_data, colWidths=[6*cm, 6*cm])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F5F5F5')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # Payments table
    if payments_data:
        # Prepare table data
        table_data = [["Receipt No", "Admission No", "Student Name", "Class", "Amount", "Date", "Mode"]]
        
        for pmt in payments_data:
            table_data.append([
                pmt[0],
                pmt[1],
                pmt[2],
                pmt[3],
                f"₹{pmt[4]:,.2f}",
                pmt[5],
                pmt[6]
            ])
        
        # Create table
        table = Table(table_data, colWidths=[2.5*cm, 2.5*cm, 4*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1565C0')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
            ('ALIGN', (4, 1), (6, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F5F5F5')]),
        ]))
        
        story.append(table)
    
    # Footer
    footer_style = ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=8,
        alignment=1,
        textColor=colors.grey
    )
    
    story.append(Spacer(1, 20))
    story.append(Paragraph("End of Report", footer_style))
    
    # Build PDF
    doc.build(story)
    return filepath

def num2words(num):
    """Convert number to words (simplified version)"""
    units = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine"]
    teens = ["Ten", "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", 
             "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]
    
    def convert_hundreds(n):
        if n == 0:
            return ""
        elif n < 10:
            return units[n]
        elif n < 20:
            return teens[n - 10]
        elif n < 100:
            return tens[n // 10] + (" " + units[n % 10] if n % 10 > 0 else "")
        else:
            return units[n // 100] + " Hundred" + (" " + convert_hundreds(n % 100) if n % 100 > 0 else "")
    
    # Handle decimal part
    whole = int(num)
    decimal = int(round((num - whole) * 100))
    
    result = ""
    if whole == 0:
        result = "Zero"
    else:
        # Convert whole part
        result = convert_hundreds(whole)
    
    # Add decimal part if exists
    if decimal > 0:
        result += " and " + convert_hundreds(decimal) + " Paise"
    
    return result