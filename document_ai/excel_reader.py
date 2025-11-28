"""
Simple Excel Reader - Baby Step Version
"""
import pandas as pd

class ExcelReader:
    def __init__(self):
        print("📊 Excel Reader Ready")
    
    def read_excel(self, excel_path):
        """Read data from Excel file"""
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(excel_path)
            sheets_data = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_path, sheet_name=sheet_name)
                sheets_data[sheet_name] = df.to_dict('records')
            
            print(f"  ✅ Read {len(sheets_data)} sheets from Excel")
            return {
                'type': 'excel',
                'sheets': sheets_data,
                'sheet_count': len(sheets_data)
            }
            
        except Exception as e:
            print(f"  ❌ Error reading Excel: {e}")
            return {'type': 'excel', 'sheets': {}, 'error': str(e)}
