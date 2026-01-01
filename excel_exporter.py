import pandas as pd
from datetime import datetime
import os

def export_admissions_to_excel(admissions_data):
    """Export admissions data to Excel"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"admissions_export_{timestamp}.xlsx"
    filepath = os.path.join("exports", filename)
    
    # Create exports directory if not exists
    os.makedirs("exports", exist_ok=True)
    
    # Prepare data for DataFrame
    data = []
    for adm in admissions_data:
        data.append({
            'Admission No': adm[0],
            'Student Name': adm[1],
            "Father's Name": adm[2],
            "Mother's Name": adm[3],
            'Gender': adm[4],
            'Date of Birth': adm[5],
            'Mobile Number': adm[6],
            'Address': adm[7],
            'Class': adm[8],
            'Session': adm[9],
            'Admission Date': adm[10],
            'Total Fee': adm[11],
            'Fee Paid': adm[12],
            'Fee Balance': adm[13],
            'Remarks': adm[14]
        })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Create Excel writer
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        # Write main data
        df.to_excel(writer, sheet_name='Admissions', index=False)
        
        # Get the worksheet
        worksheet = writer.sheets['Admissions']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Add summary
        summary_data = {
            'Metric': ['Total Students', 'Total Fee Assigned', 'Total Fee Paid', 'Total Fee Balance'],
            'Value': [
                len(data),
                df['Total Fee'].sum(),
                df['Fee Paid'].sum(),
                df['Fee Balance'].sum()
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Format summary sheet
        summary_ws = writer.sheets['Summary']
        for column in summary_ws.columns:
            column_letter = column[0].column_letter
            summary_ws.column_dimensions[column_letter].width = 25
    
    return filepath

def export_payments_to_excel(payments_data):
    """Export fee payments data to Excel"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"payments_export_{timestamp}.xlsx"
    filepath = os.path.join("exports", filename)
    
    # Create exports directory if not exists
    os.makedirs("exports", exist_ok=True)
    
    # Prepare data for DataFrame
    data = []
    for pmt in payments_data:
        data.append({
            'Receipt No': pmt[0],
            'Admission No': pmt[1],
            'Student Name': pmt[2],
            'Class': pmt[3],
            'Amount Paid': pmt[4],
            'Payment Date': pmt[5],
            'Payment Mode': pmt[6],
            'Remarks': pmt[7]
        })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Create Excel writer
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        # Write main data
        df.to_excel(writer, sheet_name='Payments', index=False)
        
        # Get the worksheet
        worksheet = writer.sheets['Payments']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Add summary
        summary_data = {
            'Metric': ['Total Collections', 'Total Amount Collected', 'Average Payment'],
            'Value': [
                len(data),
                df['Amount Paid'].sum(),
                df['Amount Paid'].mean() if len(data) > 0 else 0
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Add payment mode breakdown
        if len(data) > 0:
            mode_breakdown = df.groupby('Payment Mode')['Amount Paid'].agg(['count', 'sum']).reset_index()
            mode_breakdown.columns = ['Payment Mode', 'Count', 'Total Amount']
            mode_breakdown.to_excel(writer, sheet_name='Payment Modes', index=False)
            
            # Format payment modes sheet
            modes_ws = writer.sheets['Payment Modes']
            for column in modes_ws.columns:
                column_letter = column[0].column_letter
                modes_ws.column_dimensions[column_letter].width = 20
        
        # Format summary sheet
        summary_ws = writer.sheets['Summary']
        for column in summary_ws.columns:
            column_letter = column[0].column_letter
            summary_ws.column_dimensions[column_letter].width = 25
    
    return filepath

def export_pending_fees_to_excel(pending_data):
    """Export pending fees data to Excel"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"pending_fees_export_{timestamp}.xlsx"
    filepath = os.path.join("exports", filename)
    
    # Create exports directory if not exists
    os.makedirs("exports", exist_ok=True)
    
    # Prepare data for DataFrame
    data = []
    for pending in pending_data:
        data.append({
            'Admission No': pending[0],
            'Student Name': pending[1],
            "Father's Name": pending[2],
            'Class': pending[3],
            'Session': pending[4],
            'Total Fee': pending[5],
            'Fee Paid': pending[6],
            'Fee Balance': pending[7],
            'Mobile Number': pending[8]
        })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Create Excel writer
    with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
        # Write main data
        df.to_excel(writer, sheet_name='Pending Fees', index=False)
        
        # Get the worksheet
        worksheet = writer.sheets['Pending Fees']
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Add summary
        summary_data = {
            'Metric': ['Total Students', 'Total Fee Assigned', 'Total Fee Paid', 'Total Fee Balance'],
            'Value': [
                len(data),
                df['Total Fee'].sum(),
                df['Fee Paid'].sum(),
                df['Fee Balance'].sum()
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Add class-wise breakdown
        if len(data) > 0:
            class_breakdown = df.groupby('Class').agg({
                'Admission No': 'count',
                'Fee Balance': 'sum'
            }).reset_index()
            class_breakdown.columns = ['Class', 'Student Count', 'Total Pending']
            class_breakdown = class_breakdown.sort_values('Total Pending', ascending=False)
            class_breakdown.to_excel(writer, sheet_name='Class Breakdown', index=False)
            
            # Format class breakdown sheet
            class_ws = writer.sheets['Class Breakdown']
            for column in class_ws.columns:
                column_letter = column[0].column_letter
                class_ws.column_dimensions[column_letter].width = 20
        
        # Format summary sheet
        summary_ws = writer.sheets['Summary']
        for column in summary_ws.columns:
            column_letter = column[0].column_letter
            summary_ws.column_dimensions[column_letter].width = 25
    
    return filepath