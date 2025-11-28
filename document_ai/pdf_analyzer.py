"""
Enhanced PDF Analyzer with Better Resource Extraction
"""
import PyPDF2
import re

class PDFAnalyzer:
    def __init__(self):
        print("📄 PDF Analyzer Ready")
    
    def analyze_document(self, file_path):
        """Analyze document and extract project information - MAIN METHOD"""
        if not file_path:
            return self._create_sample_analysis()
        
        print(f"  📖 Analyzing document: {file_path}")
        
        try:
            # For now, handle .txt files as simulated PDFs
            if file_path.endswith('.txt'):
                with open(file_path, 'r') as file:
                    text = file.read()
                pages = 1
            else:
                # Real PDF processing
                with open(file_path, 'rb') as file:
                    reader = PyPDF2.PdfReader(file)
                    text = ""
                    for page_num in range(len(reader.pages)):
                        page = reader.pages[page_num]
                        text += page.extract_text() + "\n"
                    pages = len(reader.pages)
            
            print(f"  ✅ Extracted {len(text)} characters")
            
            # Extract project information
            project_info = self._extract_project_info(text)
            activities = self._extract_activities(text)
            resources = self._extract_resources(text)
            
            print(f"  📊 Found {len(activities)} activities and {len(resources)} resources")
            
            return {
                'project_info': project_info,
                'activities': activities,
                'resources': resources,
                'raw_content': text
            }
                
        except Exception as e:
            print(f"  ❌ Error analyzing document: {e}")
            return self._create_sample_analysis()
    
    def _extract_project_info(self, content):
        """Extract project name, duration, budget from document"""
        project_info = {}
        
        # Extract project name
        project_match = re.search(r'PROJECT:\s*([^\n]+)', content, re.IGNORECASE)
        if project_match:
            project_info['name'] = project_match.group(1).strip()
        else:
            # Try to find project name in other patterns
            name_match = re.search(r'Project:\s*([^\n]+)', content, re.IGNORECASE)
            if name_match:
                project_info['name'] = name_match.group(1).strip()
            else:
                # Extract from first line
                first_line = content.split('\n')[0].strip()
                if first_line and len(first_line) > 10:
                    project_info['name'] = first_line
                else:
                    project_info['name'] = "AI Generated Project"
        
        # Extract duration
        duration_match = re.search(r'DURATION:\s*(\d+)\s*days', content, re.IGNORECASE)
        if duration_match:
            project_info['duration'] = int(duration_match.group(1))
        else:
            # Calculate from activities or use default
            project_info['duration'] = 180  # Default
        
        # Extract budget
        budget_match = re.search(r'BUDGET:\s*\$?([\d,]+)', content, re.IGNORECASE)
        if budget_match:
            project_info['budget'] = float(budget_match.group(1).replace(',', ''))
        else:
            budget_match = re.search(r'\$([\d,]+)', content)
            if budget_match:
                project_info['budget'] = float(budget_match.group(1).replace(',', ''))
            else:
                project_info['budget'] = 1000000  # Default
        
        return project_info
    
    def _extract_activities(self, content):
        """Extract activities from document content"""
        activities = []
        
        # Improved pattern: numbered activities with durations
        pattern1 = r'(\d+)\.\s*([^-]+?)\s*-\s*Duration:\s*(\d+)\s*days'
        matches1 = re.finditer(pattern1, content, re.IGNORECASE)
        
        for match in matches1:
            activities.append({
                'name': match.group(2).strip(),
                'duration': int(match.group(3)),
                'original_name': match.group(2).strip()
            })
        
        # Pattern 2: Activities in bullet points with durations
        if not activities:
            pattern2 = r'[-•]\s*([^-]+?)\s*-\s*Duration:\s*(\d+)\s*days'
            matches2 = re.finditer(pattern2, content, re.IGNORECASE)
            for match in matches2:
                activities.append({
                    'name': match.group(1).strip(),
                    'duration': int(match.group(2)),
                    'original_name': match.group(1).strip()
                })
        
        # Pattern 3: Look for lines with numbers and "days" (more flexible)
        if len(activities) < 3:  # If we found very few activities, try broader search
            lines = content.split('\n')
            for line in lines:
                if 'days' in line.lower():
                    # Look for pattern: "Activity Name - Duration: X days"
                    duration_match = re.search(r'([A-Za-z][^:!?]*?)\s*[-:]?\s*Duration:\s*(\d+)\s*days', line, re.IGNORECASE)
                    if duration_match:
                        activity_name = duration_match.group(1).strip()
                        duration = int(duration_match.group(2))
                        # Remove numbers and bullets from start
                        activity_name = re.sub(r'^[\d\.\s\-•]*', '', activity_name)
                        if activity_name and len(activity_name) > 5:
                            activities.append({
                                'name': activity_name,
                                'duration': duration,
                                'original_name': activity_name
                            })
        
        return activities
    
    def _extract_resources(self, content):
        """Extract resources from document - IMPROVED VERSION"""
        resources = []
        
        # Multiple patterns for resource sections
        resource_patterns = [
            r'RESOURCES?[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)',
            r'MANPOWER[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)',
            r'STAFF[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)',
            r'CREW[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)',
            r'PERSONNEL[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)'
        ]
        
        for pattern in resource_patterns:
            resource_match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            if resource_match:
                resource_text = resource_match.group(1)
                # Split by lines and clean
                resource_lines = [line.strip() for line in resource_text.split('\n') if line.strip()]
                
                for line in resource_lines:
                    # Remove bullets, dashes, numbers
                    clean_line = re.sub(r'^[\s\-\d\.•]*', '', line)
                    if clean_line and len(clean_line) > 2:  # Reasonable length
                        resources.append(clean_line)
                
                if resources:
                    break  # Stop at first successful pattern
        
        # If no resources found in sections, look for common resource keywords
        if not resources:
            resource_keywords = [
                'Manager', 'Engineer', 'Technician', 'Crew', 'Team', 
                'Specialist', 'Coordinator', 'Supervisor', 'Operator'
            ]
            
            lines = content.split('\n')
            for line in lines:
                if any(keyword in line for keyword in resource_keywords):
                    # Extract potential resource
                    words = line.split()
                    for word in words:
                        if any(keyword in word for keyword in resource_keywords):
                            resources.append(word)
        
        return list(set(resources))  # Remove duplicates
    
    def _create_sample_analysis(self):
        """Create sample analysis if document reading fails"""
        return {
            'project_info': {
                'name': 'Sample Construction Project',
                'duration': 180,
                'budget': 2500000
            },
            'activities': [
                {'name': 'Site Preparation and Clearing', 'duration': 15, 'original_name': 'Site Preparation and Clearing'},
                {'name': 'Foundation Excavation', 'duration': 10, 'original_name': 'Foundation Excavation'},
                {'name': 'Concrete Foundation', 'duration': 20, 'original_name': 'Concrete Foundation'},
                {'name': 'Structural Steel Erection', 'duration': 30, 'original_name': 'Structural Steel Erection'}
            ],
            'resources': [
                'Project Manager', 'Site Supervisor', 'Concrete Crew', 
                'Steel Erection Team', 'Electrical Team', 'Plumbing Team'
            ],
            'raw_content': 'Sample project content'
        }
