import pandas as pd
from io import BytesIO
from datetime import datetime
from typing import List, Dict
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

class ExportService:
    
    @staticmethod
    def export_rfps_to_excel(rfps: List[Dict], filename: str = None) -> BytesIO:
        """Export RFPs to Excel"""
        data = []
        for rfp in rfps:
            data.append({
                'ID': rfp.get('id'),
                'Title': rfp.get('title'),
                'Client': rfp.get('client_name'),
                'Status': rfp.get('status'),
                'Uploaded Date': rfp.get('uploaded_at'),
                'Deadline': rfp.get('submission_deadline'),
                'Uploaded By': rfp.get('uploaded_by_user', {}).get('full_name', 'N/A')
            })
        
        df = pd.DataFrame(data)
        
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='RFPs', index=False)
            
            # Format worksheet
            worksheet = writer.sheets['RFPs']
            worksheet.column_dimensions['A'].width = 8
            worksheet.column_dimensions['B'].width = 30
            worksheet.column_dimensions['C'].width = 25
            worksheet.column_dimensions['D'].width = 15
            worksheet.column_dimensions['E'].width = 18
            worksheet.column_dimensions['F'].width = 18
            worksheet.column_dimensions['G'].width = 15
            
            # Add header formatting
            from openpyxl.styles import Font, PatternFill, Alignment
            header_fill = PatternFill(start_color='310E5F', end_color='310E5F', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=11)
            
            for cell in worksheet[1]:
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center', vertical='center')
        
        output.seek(0)
        return output

    @staticmethod
    def export_rfps_to_pdf(rfps: List[Dict], title: str = "RFP Report") -> BytesIO:
        """Export RFPs to PDF"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#310E5F'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        # Title
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 0.3 * inch))
        
        # Report metadata
        meta_data = f"Generated on {datetime.utcnow().strftime('%B %d, %Y at %I:%M %p UTC')} | Total RFPs: {len(rfps)}"
        elements.append(Paragraph(f"<i>{meta_data}</i>", styles['Normal']))
        elements.append(Spacer(1, 0.2 * inch))
        
        # Table data
        table_data = [['ID', 'Title', 'Client', 'Status', 'Uploaded Date', 'Deadline']]
        
        for rfp in rfps:
            table_data.append([
                str(rfp.get('id', '')),
                str(rfp.get('title', ''))[:40],
                str(rfp.get('client_name', ''))[:20],
                str(rfp.get('status', '')),
                str(rfp.get('uploaded_at', ''))[:10],
                str(rfp.get('submission_deadline', ''))[:10]
            ])
        
        # Create table
        table = Table(table_data, colWidths=[0.8*inch, 2.2*inch, 1.5*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#310E5F')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')])
        ]))
        
        elements.append(table)
        
        # Footer
        elements.append(Spacer(1, 0.3 * inch))
        elements.append(Paragraph(
            "<i>© 2025 Asian Paints RFP Management System. Confidential.</i>",
            styles['Normal']
        ))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer