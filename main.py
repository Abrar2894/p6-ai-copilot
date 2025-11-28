"""
P6 AI Co-Pilot - Enhanced AI Version
Reads PDF documents and automatically generates complete project plans
"""
import pandas as pd
import re
from datetime import datetime, timedelta

class DocumentAI:
    def __init__(self):
        print("🧠 Document AI Engine Ready")
    
    def analyze_document(self, file_path):
        """Analyze project documents and extract activities"""
        print(f"  📖 Reading document: {file_path}")
        
        try:
            with open(file_path, 'r') as file:
                content = file.read()
            
            # Extract project information
            project_info = self._extract_project_info(content)
            activities = self._extract_activities(content)
            resources = self._extract_resources(content)
            
            print(f"  ✅ Found {len(activities)} activities and {len(resources)} resources")
            
            return {
                'project_info': project_info,
                'activities': activities,
                'resources': resources,
                'raw_content': content
            }
            
        except Exception as e:
            print(f"  ❌ Error analyzing document: {e}")
            return None
    
    def _extract_project_info(self, content):
        """Extract project name, duration, budget from document"""
        project_info = {}
        
        # Extract project name
        project_match = re.search(r'PROJECT:\s*([^\n]+)', content, re.IGNORECASE)
        if project_match:
            project_info['name'] = project_match.group(1).strip()
        else:
            project_info['name'] = "AI Generated Project"
        
        # Extract duration
        duration_match = re.search(r'DURATION:\s*(\d+)\s*days', content, re.IGNORECASE)
        if duration_match:
            project_info['duration'] = int(duration_match.group(1))
        else:
            project_info['duration'] = 180  # Default
        
        # Extract budget
        budget_match = re.search(r'BUDGET:\s*\$?([\d,]+)', content, re.IGNORECASE)
        if budget_match:
            project_info['budget'] = float(budget_match.group(1).replace(',', ''))
        else:
            project_info['budget'] = 1000000  # Default
        
        return project_info
    
    def _extract_activities(self, content):
        """Extract activities from document content using AI-like pattern matching"""
        activities = []
        
        # Pattern 1: Numbered activities with durations
        pattern1 = r'(\d+)\.\s*([^-]+?)\s*-\s*Duration:\s*(\d+)\s*days'
        matches1 = re.finditer(pattern1, content, re.IGNORECASE)
        
        for match in matches1:
            activities.append({
                'id': f"A{match.group(1).zfill(3)}",
                'name': match.group(2).strip(),
                'duration': int(match.group(3)),
                'original_name': match.group(2).strip()
            })
        
        # Pattern 2: Simple activity lines
        if not activities:
            lines = content.split('\n')
            for line in lines:
                if 'days' in line.lower() and any(word in line.lower() for word in ['activity', 'task', 'phase']):
                    # Simple extraction
                    duration_match = re.search(r'(\d+)\s*days', line)
                    if duration_match:
                        activity_name = re.sub(r'[-:]?\s*\d+\s*days', '', line).strip()
                        activities.append({
                            'id': f"A{len(activities)+1:03d}",
                            'name': activity_name,
                            'duration': int(duration_match.group(1)),
                            'original_name': activity_name
                        })
        
        return activities
    
    def _extract_resources(self, content):
        """Extract resources from document"""
        resources = []
        
        # Look for resource sections
        resource_section = re.search(r'RESOURCES?[^:]*:(.*?)(?=\n\n|\n[A-Z]|$)', content, re.IGNORECASE | re.DOTALL)
        if resource_section:
            resource_text = resource_section.group(1)
            resource_lines = [line.strip() for line in resource_text.split('\n') if line.strip()]
            
            for line in resource_lines:
                if line and not line.startswith('-'):
                    resources.append(line.strip())
        
        return resources

class ProjectBuilder:
    def __init__(self):
        print("🏗️ AI Project Builder Ready")
    
    def build_project(self, analyzed_data):
        """Build complete project from analyzed document data"""
        if not analyzed_data:
            return self._build_sample_project()
        
        project_info = analyzed_data['project_info']
        activities_data = analyzed_data['activities']
        resources_data = analyzed_data['resources']
        
        print(f"  🔨 Building project: {project_info['name']}")
        
        # Create activities with proper scheduling
        activities = self._schedule_activities(activities_data)
        
        # Assign resources
        activities = self._assign_resources(activities, resources_data)
        
        # Calculate costs
        activities = self._calculate_costs(activities, project_info.get('budget', 1000000))
        
        return {
            'project_info': project_info,
            'activities': activities,
            'resources': resources_data,
            'total_activities': len(activities),
            'total_duration': sum(act['duration'] for act in activities),
            'total_cost': sum(act.get('cost', 0) for act in activities)
        }
    
    def _schedule_activities(self, activities_data):
        """Schedule activities with realistic dates"""
        activities = []
        current_date = datetime.now()
        
        for i, activity_data in enumerate(activities_data):
            activity = activity_data.copy()
            
            # Calculate dates
            activity['start_date'] = current_date.strftime('%Y-%m-%d')
            activity['end_date'] = (current_date + timedelta(days=activity['duration'])).strftime('%Y-%m-%d')
            
            # Move to next activity (with some overlap for realism)
            current_date = current_date + timedelta(days=activity['duration'] - 2)  # 2 days overlap
            
            activities.append(activity)
        
        return activities
    
    def _assign_resources(self, activities, resources):
        """Assign appropriate resources to activities"""
        resource_mapping = {
            'site': ['Site', 'Excavation', 'Preparation', 'Clearing'],
            'concrete': ['Concrete', 'Foundation', 'Footing'],
            'steel': ['Steel', 'Structural', 'Erection'],
            'electrical': ['Electrical', 'Wiring', 'Power'],
            'plumbing': ['Plumbing', 'Pipe', 'Water'],
            'hvac': ['HVAC', 'Mechanical', 'Ventilation'],
            'finish': ['Paint', 'Finishing', 'Flooring', 'Drywall', 'Interior']
        }
        
        for activity in activities:
            activity_name_lower = activity['name'].lower()
            assigned = False
            
            for resource_type, keywords in resource_mapping.items():
                if any(keyword.lower() in activity_name_lower for keyword in keywords):
                    activity['resource'] = f"{resource_type.title()} Team"
                    assigned = True
                    break
            
            if not assigned:
                activity['resource'] = 'General Construction Crew'
        
        return activities
    
    def _calculate_costs(self, activities, total_budget):
        """Calculate realistic costs for activities"""
        total_duration = sum(act['duration'] for act in activities)
        if total_duration == 0:
            cost_per_day = total_budget / 100  # Fallback
        else:
            cost_per_day = total_budget / total_duration
        
        for activity in activities:
            activity['cost'] = round(activity['duration'] * cost_per_day)
        
        return activities
    
    def _build_sample_project(self):
        """Fallback: build sample project"""
        return {
            'project_info': {'name': 'Sample Project', 'duration': 100, 'budget': 500000},
            'activities': [
                {
                    'id': 'A001',
                    'name': 'Project Planning',
                    'duration': 10,
                    'start_date': datetime.now().strftime('%Y-%m-%d'),
                    'end_date': (datetime.now() + timedelta(days=10)).strftime('%Y-%m-%d'),
                    'resource': 'Project Manager',
                    'cost': 50000
                }
            ],
            'resources': ['Project Manager', 'Construction Crew'],
            'total_activities': 1,
            'total_duration': 10,
            'total_cost': 50000
        }

class ExcelReporter:
    def __init__(self):
        print("📊 Advanced Excel Reporter Ready")
    
    def generate_comprehensive_report(self, project_data, filename=None):
        """Generate comprehensive Excel report"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}_AI_Report.xlsx"
        
        activities_df = pd.DataFrame(project_data['activities'])
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Activity List
            activities_df.to_excel(writer, sheet_name='Activity List', index=False)
            
            # Project Summary
            summary_data = {
                'Metric': ['Project Name', 'Total Activities', 'Total Duration (days)', 'Total Budget', 'Calculated Cost'],
                'Value': [
                    project_data['project_info']['name'],
                    project_data['total_activities'],
                    project_data['total_duration'],
                    f"${project_data['project_info'].get('budget', 0):,}",
                    f"${project_data['total_cost']:,}"
                ]
            }
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Project Summary', index=False)
            
            # Resource Summary
            resource_data = {
                'Resource': project_data['resources'],
                'Assigned Activities': [len([act for act in project_data['activities'] if act.get('resource') == resource]) for resource in project_data['resources']]
            }
            resource_df = pd.DataFrame(resource_data)
            resource_df.to_excel(writer, sheet_name='Resource Summary', index=False)
        
        print(f"  ✅ Comprehensive report saved: {filename}")
        return filename

class P6AICoPilot:
    def __init__(self):
        print("🚀 P6 AI Co-Pilot Enhanced Version Initialized!")
        self.document_ai = DocumentAI()
        self.project_builder = ProjectBuilder()
        self.excel_reporter = ExcelReporter()
    
    def process_project_documents(self, document_paths, project_name=None):
        """Main function: Process documents and generate complete project"""
        print(f"📄 AI Processing {len(document_paths)} document(s)...")
        
        all_analyzed_data = []
        
        for doc_path in document_paths:
            analyzed_data = self.document_ai.analyze_document(doc_path)
            if analyzed_data:
                all_analyzed_data.append(analyzed_data)
        
        # Use the first document's project info or custom name
        if all_analyzed_data and not project_name:
            project_name = all_analyzed_data[0]['project_info']['name']
        elif not project_name:
            project_name = "AI Generated Project"
        
        # Build project
        project_data = self.project_builder.build_project(
            all_analyzed_data[0] if all_analyzed_data else None
        )
        
        # Update project name
        project_data['project_info']['name'] = project_name
        
        # Generate reports
        excel_file = self.excel_reporter.generate_comprehensive_report(project_data)
        
        return {
            'project_data': project_data,
            'excel_file': excel_file,
            'document_count': len(all_analyzed_data)
        }

def main():
    """Enhanced AI version with document processing"""
    print("=" * 60)
    print("🤖 P6 AI CO-PILOT - ENHANCED AI VERSION")
    print("DOCUMENT PROCESSING + AUTOMATIC PROJECT GENERATION")
    print("=" * 60)
    
    # Initialize AI Co-Pilot
    copilot = P6AICoPilot()
    
    # Process our sample construction document
    documents = ['sample_construction_project.pdf.txt']
    
    result = copilot.process_project_documents(documents)
    
    project = result['project_data']
    
    print(f"\n🎉 AI PROJECT GENERATION COMPLETE!")
    print(f"📋 Project: {project['project_info']['name']}")
    print(f"📊 Activities: {project['total_activities']}")
    print(f"⏱️  Duration: {project['total_duration']} days")
    print(f"💰 Budget: ${project['project_info'].get('budget', 0):,}")
    print(f"💵 Calculated Cost: ${project['total_cost']:,}")
    print(f"📁 Excel Report: {result['excel_file']}")
    
    print(f"\n📋 ACTIVITIES CREATED:")
    for activity in project['activities']:
        print(f"   {activity['id']}: {activity['name']} ({activity['duration']} days) - {activity['resource']} - ${activity['cost']:,}")

if __name__ == "__main__":
    main()
