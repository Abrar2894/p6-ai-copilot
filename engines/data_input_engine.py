class DataInputEngine:
    def __init__(self):
        pass
    
    def process(self, data):
        """Process input data with enhanced file type detection"""
        if data.endswith('.txt'):
            return self.process_text_file(data)
        elif data.endswith('.csv'):
            return self.process_csv_file(data)
        elif data.endswith('.xlsx') or data.endswith('.xls'):
            return self.process_excel_file(data)
        else:
            return f"Processed: {data}"
    
    def process_text_file(self, file_path):
        """Actually read and process text files"""
        try:
            with open(file_path, 'r') as file:
                content = file.read()
                return f"Processed text file: {file_path}\nContent: {content[:100]}..."  # Show first 100 chars
        except FileNotFoundError:
            return f"File not found: {file_path}"
        except Exception as e:
            return f"Error processing {file_path}: {str(e)}"
    
    def process_csv_file(self, file_path):
        """Process CSV files"""
        try:
            # Simulate reading a CSV file
            return f"Processed CSV file: {file_path} (simulated data)"
        except Exception as e:
            return f"Error processing CSV file {file_path}: {str(e)}"
    
    def process_excel_file(self, file_path):
        """Process Excel files"""
        try:
            # Simulate reading an Excel file
            return f"Processed Excel file: {file_path} (simulated sheets)"
        except Exception as e:
            return f"Error processing Excel file {file_path}: {str(e)}"
    
    def validate_input(self, input_data):
        """Validate input data"""
        if not input_data:
            return False, "Input data is empty"
        return True, "Input data is valid"
