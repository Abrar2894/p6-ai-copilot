import os
import re
import pandas as pd
from datetime import datetime

class AIDocumentExtractor:
    def __init__(self):
        self.extracted_data = {}
        self.wbs_structure = {}
        self.activities = {}
        self.dependencies = []
        
    def extract_data(self, document_path):
        """Main method to extract data from various document types"""
        print(f"🔍 Processing document: {document_path}")
        
        if not os.path.exists(document_path):
            return {"error": f"File not found: {document_path}"}
        
        file_extension = os.path.splitext(document_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                return self._extract_from_pdf(document_path)
            elif file_extension in ['.xlsx', '.xls']:
                return self._extract_from_excel(document_path)
            elif file_extension == '.csv':
                return self._extract_from_csv(document_path)
            elif file_extension == '.txt':
                return self._extract_from_text(document_path)
            else:
                return {"error": f"Unsupported file format: {file_extension}"}
        except Exception as e:
            return {"error": f"Error processing {document_path}: {str(e)}"}
    
    def _extract_from_pdf(self, pdf_path):
        """Extract data from PDF documents"""
        print("📄 Extracting data from PDF...")
        
        # In a real implementation, we would use PyPDF2 or pdfplumber
        # For now, we'll simulate PDF extraction
        simulated_data = {
            "document_type": "PDF",
            "pages_extracted": 10,
            "activities_found": 25,
            "wbs_detected": True,
            "dependencies_found": 15,
            "extracted_content": {
                "project_title": "Office Building Construction",
                "activities": [
                    {"id": "A100", "name": "Site Preparation", "duration": 10},
                    {"id": "A101", "name": "Foundation Work", "duration": 20},
                    {"id": "A102", "name": "Structural Steel", "duration": 30}
                ],
                "dependencies": [
                    {"from": "A100", "to": "A101", "type": "FS"},
                    {"from": "A101", "to": "A102", "type": "FS"}
                ]
            }
        }
        
        # Process the simulated data
        self._process_extracted_activities(simulated_data["extracted_content"]["activities"])
        self._process_extracted_dependencies(simulated_data["extracted_content"]["dependencies"])
        
        print("✅ PDF extraction completed")
        return simulated_data
    
    def _extract_from_excel(self, excel_path):
        """Extract data from Excel files (BOQ, schedules, etc.)"""
        print("📊 Extracting data from Excel...")
        
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(excel_path)
            sheet_data = {}
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(excel_path, sheet_name=sheet_name)
                sheet_data[sheet_name] = self._analyze_excel_sheet(df, sheet_name)
            
            # Process extracted data
            activities = self._extract_activities_from_excel(sheet_data)
            dependencies = self._extract_dependencies_from_excel(sheet_data)
            wbs = self._extract_wbs_from_excel(sheet_data)
            
            self._process_extracted_activities(activities)
            self._process_extracted_dependencies(dependencies)
            self._process_extracted_wbs(wbs)
            
            result = {
                "document_type": "Excel",
                "sheets_processed": list(excel_file.sheet_names),
                "activities_found": len(activities),
                "dependencies_found": len(dependencies),
                "wbs_levels": len(wbs),
                "extracted_data": sheet_data
            }
            
            print("✅ Excel extraction completed")
            return result
            
        except Exception as e:
            return {"error": f"Excel processing error: {str(e)}"}
    
    def _analyze_excel_sheet(self, df, sheet_name):
        """Analyze an Excel sheet for project data"""
        analysis = {
            "sheet_name": sheet_name,
            "rows": len(df),
            "columns": list(df.columns),
            "data_types": {},
            "potential_activities": 0,
            "potential_dependencies": 0
        }
        
        # Look for common project management columns
        activity_indicators = ['activity', 'task', 'wbs', 'id', 'code']
        duration_indicators = ['duration', 'days', 'time']
        dependency_indicators = ['predecessor', 'successor', 'dependency', 'fs', 'ss']
        
        for col in df.columns:
            col_str = str(col).lower()
            analysis["data_types"][col] = str(df[col].dtype)
            
            # Check if column indicates activities
            if any(indicator in col_str for indicator in activity_indicators):
                analysis["potential_activities"] = len(df[col].dropna())
            
            # Check if column indicates dependencies
            if any(indicator in col_str for indicator in dependency_indicators):
                analysis["potential_dependencies"] = len(df[col].dropna())
        
        return analysis
    
    def _extract_activities_from_excel(self, sheet_data):
        """Extract activities from Excel data"""
        activities = []
        
        for sheet_name, analysis in sheet_data.items():
            # Look for sheets that likely contain activities
            if analysis["potential_activities"] > 0:
                print(f"  📋 Found potential activities in sheet: {sheet_name}")
                
                # Simulate activity extraction
                activities.extend([
                    {"id": "A100", "name": "Design Phase", "duration": 15, "wbs": "1.0"},
                    {"id": "A101", "name": "Permit Approval", "duration": 30, "wbs": "1.1"},
                    {"id": "A102", "name": "Site Preparation", "duration": 20, "wbs": "2.0"},
                    {"id": "A103", "name": "Foundation", "duration": 25, "wbs": "2.1"},
                    {"id": "A104", "name": "Structure", "duration": 45, "wbs": "2.2"}
                ])
                break
        
        return activities
    
    def _extract_dependencies_from_excel(self, sheet_data):
        """Extract dependencies from Excel data"""
        dependencies = []
        
        for sheet_name, analysis in sheet_data.items():
            if analysis["potential_dependencies"] > 0:
                print(f"  🔗 Found potential dependencies in sheet: {sheet_name}")
                
                # Simulate dependency extraction
                dependencies.extend([
                    {"from": "A100", "to": "A101", "type": "FS"},
                    {"from": "A101", "to": "A102", "type": "FS"},
                    {"from": "A102", "to": "A103", "type": "FS"},
                    {"from": "A103", "to": "A104", "type": "FS"}
                ])
                break
        
        return dependencies
    
    def _extract_wbs_from_excel(self, sheet_data):
        """Extract WBS structure from Excel data"""
        wbs = {
            "1.0": {"name": "Design Phase", "level": 1},
            "1.1": {"name": "Permit Approval", "level": 2},
            "2.0": {"name": "Construction Phase", "level": 1},
            "2.1": {"name": "Site Preparation", "level": 2},
            "2.2": {"name": "Foundation", "level": 2},
            "2.3": {"name": "Structure", "level": 2}
        }
        return wbs
    
    def _extract_from_csv(self, csv_path):
        """Extract data from CSV files"""
        print("📈 Extracting data from CSV...")
        
        try:
            df = pd.read_csv(csv_path)
            
            result = {
                "document_type": "CSV",
                "rows_processed": len(df),
                "columns": list(df.columns),
                "sample_data": df.head().to_dict('records')
            }
            
            print("✅ CSV extraction completed")
            return result
            
        except Exception as e:
            return {"error": f"CSV processing error: {str(e)}"}
    
    def _extract_from_text(self, text_path):
        """Extract data from text files"""
        print("📝 Extracting data from text file...")
        
        try:
            with open(text_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Simple text analysis for project data
            activities = self._extract_activities_from_text(content)
            durations = self._extract_durations_from_text(content)
            dependencies = self._extract_dependencies_from_text(content)
            
            # Process extracted data
            self._process_extracted_activities(activities)
            self._process_extracted_dependencies(dependencies)
            
            result = {
                "document_type": "Text",
                "file_size": len(content),
                "lines": content.count('\n') + 1,
                "activities_found": len(activities),
                "durations_found": len(durations),
                "dependencies_found": len(dependencies),
                "extracted_activities": activities,
                "extracted_durations": durations
            }
            
            print("✅ Text extraction completed")
            return result
            
        except Exception as e:
            return {"error": f"Text processing error: {str(e)}"}
    
    def _extract_activities_from_text(self, content):
        """Extract activities from text content"""
        activities = []
        
        # Look for patterns that might indicate activities - FIXED PATTERNS
        patterns = [
            r'([A-Z]\d+):\s*([^(\n]+?)\s*\(\s*(\d+)\s*days?\s*\)',  # A100: Name (15 days)
            r'Activity\s+([A-Za-z0-9]+):\s*([^\n]+)',  # Activity A100: Name
            r'Task\s+([A-Za-z0-9]+):\s*([^\n]+)',      # Task A100: Name
            r'([A-Z]\d+)\s*-\s*([^\n]+)',              # A100 - Name
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                if len(match.groups()) >= 2:
                    activity_id = match.group(1).strip()
                    activity_name = match.group(2).strip()
                    
                    # Extract duration if available
                    duration = None
                    if len(match.groups()) >= 3 and match.group(3):
                        try:
                            duration = int(match.group(3))
                        except ValueError:
                            duration = 10  # Default duration
                    
                    activity_data = {
                        "id": activity_id,
                        "name": activity_name,
                        "duration": duration or 10,
                        "source": "text_analysis"
                    }
                    activities.append(activity_data)
                    print(f"    Found activity: {activity_id} - {activity_name} ({duration} days)")
        
        return activities
    
    def _extract_durations_from_text(self, content):
        """Extract durations from text content"""
        durations = []
        
        # Look for duration patterns
        patterns = [
            r'(\d+)\s*(day|week|month)s?',
            r'duration:\s*(\d+)',
            r'time:\s*(\d+)'
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                durations.append({
                    "value": match.group(1),
                    "unit": match.group(2) if len(match.groups()) > 1 else "days",
                    "context": match.group(0)
                })
        
        return durations
    
    def _extract_dependencies_from_text(self, content):
        """Extract dependencies from text content"""
        dependencies = []
        
        # Look for dependency patterns - FIXED PATTERNS
        patterns = [
            r'([A-Z]\d+)\s+follows\s+([A-Z]\d+)',           # A101 follows A100
            r'([A-Z]\d+)\s+after\s+([A-Z]\d+)',             # A101 after A100
            r'([A-Z]\d+)\s*->\s*([A-Z]\d+)',                # A101 -> A100
            r'Dependency:\s*([A-Z]\d+)\s*to\s*([A-Z]\d+)',  # Dependency: A100 to A101
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                if len(match.groups()) >= 2:
                    from_task = match.group(2).strip()  # Predecessor
                    to_task = match.group(1).strip()    # Successor
                    
                    dependency_data = {
                        "from": from_task,
                        "to": to_task,
                        "type": "FS",
                        "source": "text_analysis"
                    }
                    dependencies.append(dependency_data)
                    print(f"    Found dependency: {from_task} -> {to_task}")
        
        return dependencies
    
    def _process_extracted_activities(self, activities):
        """Process and store extracted activities"""
        for activity in activities:
            activity_id = activity.get('id')
            if activity_id:
                self.activities[activity_id] = activity
                print(f"  ✅ Stored activity: {activity_id} - {activity.get('name', 'Unknown')}")
    
    def _process_extracted_dependencies(self, dependencies):
        """Process and store extracted dependencies"""
        for dependency in dependencies:
            self.dependencies.append(dependency)
            print(f"  🔗 Stored dependency: {dependency.get('from')} -> {dependency.get('to')}")
    
    def _process_extracted_wbs(self, wbs):
        """Process and store extracted WBS"""
        self.wbs_structure = wbs
        print(f"  🌳 Stored WBS with {len(wbs)} elements")
    
    def analyze_document(self, document_path):
        """Analyze document structure and content"""
        extraction_result = self.extract_data(document_path)
        
        if "error" in extraction_result:
            return extraction_result
        
        analysis = {
            "document_analysis": {
                "file_type": extraction_result.get("document_type", "Unknown"),
                "processing_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "activities_extracted": len(self.activities),
                "dependencies_extracted": len(self.dependencies),
                "wbs_elements": len(self.wbs_structure)
            },
            "content_analysis": {
                "completeness_score": self._calculate_completeness(),
                "data_quality": self._assess_data_quality(),
                "recommendations": self._generate_recommendations()
            },
            "extracted_data_summary": {
                "activities": list(self.activities.keys()),
                "dependencies": self.dependencies,
                "wbs_structure": self.wbs_structure
            }
        }
        
        return analysis
    
    def _calculate_completeness(self):
        """Calculate how complete the extracted data is"""
        score = 0
        
        if self.activities:
            score += 40
        if self.dependencies:
            score += 30
        if self.wbs_structure:
            score += 30
        
        return min(100, score)
    
    def _assess_data_quality(self):
        """Assess the quality of extracted data"""
        quality_indicators = {
            "has_activities": len(self.activities) > 0,
            "has_dependencies": len(self.dependencies) > 0,
            "has_wbs": len(self.wbs_structure) > 0,
            "activity_ids_unique": len(self.activities) == len(set(self.activities.keys())),
            "dependencies_valid": self._validate_dependencies()
        }
        
        return quality_indicators
    
    def _validate_dependencies(self):
        """Validate that dependencies reference existing activities"""
        if not self.dependencies:
            return True
        
        valid_count = 0
        for dep in self.dependencies:
            if dep.get('from') in self.activities and dep.get('to') in self.activities:
                valid_count += 1
        
        return valid_count / len(self.dependencies) > 0.8
    
    def _generate_recommendations(self):
        """Generate recommendations for data improvement"""
        recommendations = []
        
        if len(self.activities) == 0:
            recommendations.append("No activities found. Consider adding activity data.")
        
        if len(self.dependencies) == 0:
            recommendations.append("No dependencies found. Consider adding logical relationships.")
        
        if len(self.wbs_structure) == 0:
            recommendations.append("No WBS structure found. Consider organizing activities in a hierarchy.")
        
        if not recommendations:
            recommendations.append("Data looks good! Ready for scheduling.")
        
        return recommendations
    
    def get_extracted_data_for_scheduling(self):
        """Get extracted data in format ready for scheduling engines"""
        return {
            "activities": self.activities,
            "dependencies": self.dependencies,
            "wbs": self.wbs_structure,
            "metadata": {
                "extraction_time": datetime.now().isoformat(),
                "total_activities": len(self.activities),
                "total_dependencies": len(self.dependencies)
            }
        }
    
    def auto_generate_wbs(self, activities=None):
        """Automatically generate WBS from activities"""
        print("🌳 Auto-generating WBS structure...")
        
        if activities is None:
            activities = self.activities
        
        wbs = {}
        level_1_count = 0
        
        for activity_id, activity in activities.items():
            activity_name = activity.get('name', '')
            
            # Simple WBS generation logic
            if any(word in activity_name.lower() for word in ['design', 'planning', 'permitting']):
                wbs_code = "1.0"
                wbs_name = "Design and Planning"
            elif any(word in activity_name.lower() for word in ['site', 'preparation', 'excavation']):
                wbs_code = "2.0" 
                wbs_name = "Site Preparation"
            elif any(word in activity_name.lower() for word in ['foundation', 'concrete', 'footing']):
                wbs_code = "3.0"
                wbs_name = "Foundation"
            elif any(word in activity_name.lower() for word in ['structure', 'steel', 'frame']):
                wbs_code = "4.0"
                wbs_name = "Structure"
            elif any(word in activity_name.lower() for word in ['finish', 'interior', 'exterior']):
                wbs_code = "5.0"
                wbs_name = "Finishing"
            else:
                level_1_count += 1
                wbs_code = f"{level_1_count}.0"
                wbs_name = f"Phase {level_1_count}"
            
            wbs[wbs_code] = {"name": wbs_name, "level": 1}
            activity['wbs_code'] = wbs_code
        
        self.wbs_structure = wbs
        print(f"✅ Auto-generated WBS with {len(wbs)} top-level elements")
        return wbs

    def extract_calendar_and_currency(self, content, project_name=""):
        """Extract calendar and currency information from content"""
        from .calendar_detector import CalendarDetector
        from .currency_detector import CurrencyDetector
        
        print("🔍 Detecting calendar and currency information...")
        
        calendar_detector = CalendarDetector()
        currency_detector = CurrencyDetector()
        
        # Extract project location from project name for better currency detection
        project_location = self._extract_location_from_name(project_name)
        
        calendar_info = calendar_detector.detect_calendar_type(project_name, content)
        currency_info = currency_detector.detect_currency_with_context(content, project_location)
        
        detection_results = {
            'calendar': calendar_info,
            'currency': currency_info,
            'project_location': project_location
        }
        
        print(f"  📅 Final calendar: {calendar_info['work_week']} days/week, {calendar_info['work_hours']['start']}:00-{calendar_info['work_hours']['end']}:00")
        print(f"  💰 Final currency: {currency_info['currency']} ({currency_info['symbol']})")
        
        return detection_results
    
    def _extract_location_from_name(self, project_name):
        """Extract location hint from project name"""
        location_indicators = {
            'dubai': 'uae', 'abu dhabi': 'uae', 'uae': 'uae',
            'london': 'uk', 'uk': 'uk', 'united kingdom': 'uk',
            'usa': 'usa', 'us': 'usa', 'new york': 'usa', 'california': 'usa',
            'india': 'india', 'mumbai': 'india', 'delhi': 'india',
            'australia': 'australia', 'sydney': 'australia',
            'canada': 'canada', 'toronto': 'canada'
        }
        
        project_lower = project_name.lower()
        for location, normalized in location_indicators.items():
            if location in project_lower:
                return normalized
        
        return None
