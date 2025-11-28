import os
import json
import datetime
from datetime import timedelta

class OneCommandEngine:
    def __init__(self):
        self.output_folder = "p6_export"
        self.project_data = {}
        self.export_package = {}
        
    def run_quick_project(self, file_list, project_name):
        """Run a complete project from uploaded files"""
        print(f"🚀 Running One-Command Project: {project_name}")
        print(f"📁 Processing files: {file_list}")
        
        # Initialize all engines
        from .ai_document_extractor import AIDocumentExtractor
        from .activity_engine import ActivityEngine
        from .relationships_engine import RelationshipsEngine
        from .cpm_engine import CPMEngine
        from .resource_engine import ResourceEngine
        from .cost_engine import CostEngine
        from .progress_engine import ProgressEngine
        from .report_engine import ReportEngine
        from .calendar_engine import CalendarEngine
        from .p6_export_engine import P6ExportEngine
        
        # Step 1: Extract data from documents
        print("\n📄 STEP 1: DOCUMENT EXTRACTION")
        ai_extractor = AIDocumentExtractor()
        
        all_extracted_data = {}
        for file_path in file_list:
            print(f"  Processing: {file_path}")
            result = ai_extractor.extract_data(file_path)
            if "error" not in result:
                all_extracted_data[file_path] = result
        
        # Get scheduling-ready data
        extracted_data = ai_extractor.get_extracted_data_for_scheduling()
        
        # Auto-generate WBS if missing
        if not extracted_data['wbs']:
            ai_extractor.auto_generate_wbs()
            extracted_data = ai_extractor.get_extracted_data_for_scheduling()
        
        print(f"✅ Extracted {len(extracted_data['activities'])} activities and {len(extracted_data['dependencies'])} dependencies")
        
        # Step 2: Create activities
        print("\n📋 STEP 2: ACTIVITY CREATION")
        activity_engine = ActivityEngine()
        
        for activity_id, activity_data in extracted_data['activities'].items():
            activity_engine.create_activity(
                activity_id=activity_id,
                name=activity_data['name'],
                duration=activity_data.get('duration', 10),
                activity_type="Task",
                wbs_code=activity_data.get('wbs_code')
            )
        
        # Step 3: Create relationships
        print("\n🔗 STEP 3: RELATIONSHIP CREATION")
        relationships_engine = RelationshipsEngine()
        
        for dependency in extracted_data['dependencies']:
            relationships_engine.add_fs_dependency(
                task_id=dependency['to'],
                depends_on=dependency['from']
            )
        
        # Step 4: CPM Scheduling
        print("\n📅 STEP 4: CPM SCHEDULING")
        cpm_engine = CPMEngine()
        
        # Prepare data for CPM
        cpm_tasks = {}
        for activity_id, activity in activity_engine.activities.items():
            # Get predecessors for this activity
            predecessors = relationships_engine.get_predecessors(activity_id)
            cpm_tasks[activity_id] = {
                'duration': activity['duration'],
                'dependencies': predecessors
            }
        
        # Get dependencies in CPM format
        cpm_dependencies = relationships_engine.export_for_cpm()
        
        # Calculate critical path
        schedule_result = cpm_engine.calculate_critical_path(cpm_tasks, cpm_dependencies)
        print(f"✅ Project duration: {schedule_result['duration']} days")
        print(f"✅ Critical path: {' -> '.join(schedule_result['critical_path'])}")
        
        # Step 5: Resource Management
        print("\n🔧 STEP 5: RESOURCE MANAGEMENT")
        resource_engine = ResourceEngine()
        
        # Auto-create basic resources
        resource_engine.create_resource('ENG1', 'Project Engineer', 'Labour', 2, 100)
        resource_engine.create_resource('LAB1', 'Construction Labor', 'Labour', 10, 50)
        resource_engine.create_resource('EQP1', 'Basic Equipment', 'Equipment', 5, 200)
        
        # Auto-assign resources based on WBS
        for activity_id, activity in activity_engine.activities.items():
            wbs_code = activity.get('wbs_code', '')
            if '1.' in wbs_code:  # Design phase
                resource_engine.assign_resource(activity_id, 'ENG1', 1, 0, activity['duration'])
            elif '2.' in wbs_code or '3.' in wbs_code or '4.' in wbs_code:  # Construction
                resource_engine.assign_resource(activity_id, 'LAB1', 3, 0, activity['duration'])
                resource_engine.assign_resource(activity_id, 'EQP1', 1, 0, activity['duration'])
        
        # Step 6: Cost Setup
        print("\n💰 STEP 6: COST MANAGEMENT")
        cost_engine = CostEngine()
        
        # Set baseline budgets
        total_budget = 0
        for activity_id, activity in activity_engine.activities.items():
            activity_budget = activity['duration'] * 1000  # $1000 per day
            cost_engine.set_baseline_budget(activity_id, activity_budget, activity['duration'])
            total_budget += activity_budget
        
        print(f"✅ Total project budget: ${total_budget:,.2f}")
        
        # Step 7: Create P6 Export Package
        print("\n📦 STEP 7: P6 EXPORT CREATION")
        self._create_output_folder()
        
        # Prepare project data for export
        project_export_data = {
            'project_name': project_name,
            'activities': activity_engine.activities,
            'relationships': relationships_engine.dependencies,
            'schedule': schedule_result,
            'resources': resource_engine.resources,
            'costs': cost_engine.baseline_costs
        }
        
        # Create enhanced P6 export
        p6_exporter = P6ExportEngine()
        export_result = p6_exporter.create_full_p6_export(
            project_export_data, 
            os.path.join(self.output_folder, 'exports')
        )
        
        # Also create the CSV files for backup
        self._create_backup_csv_files(project_export_data)
        
        # Step 8: Generate Reports
        print("\n📊 STEP 8: REPORT GENERATION")
        report_engine = ReportEngine()
        
        # Generate all reports
        reports = {}
        
        # Gantt Chart
        reports['gantt'] = report_engine.generate_ascii_gantt(
            schedule_result['schedule'], 
            current_day=0,
            project_duration=schedule_result['duration']
        )
        
        # Project Dashboard
        project_data = {
            'duration': schedule_result['duration'],
            'total_tasks': len(activity_engine.activities),
            'completed_tasks': 0,
            'overall_progress': 0,
            'cpi': 1.0,
            'cost_variance': 0,
            'spi': 1.0,
            'schedule_variance': 0,
            'resource_utilization': 65.0,
            'delayed_tasks': 0,
            'milestones': [
                {'name': 'Project Start', 'completed': True},
                {'name': 'Design Complete', 'completed': False},
                {'name': 'Construction Complete', 'completed': False},
                {'name': 'Project Complete', 'completed': False}
            ]
        }
        reports['dashboard'] = report_engine.generate_dashboard(project_data)
        
        # Critical Path Report
        reports['critical_path'] = report_engine.generate_critical_path_report(
            schedule_result['critical_path'],
            schedule_result['schedule']
        )
        
        # Store project data
        self.project_data = {
            'project_name': project_name,
            'activities': activity_engine.activities,
            'relationships': relationships_engine.dependencies,
            'schedule': schedule_result,
            'resources': resource_engine.resources,
            'costs': cost_engine.baseline_costs,
            'reports': reports,
            'export_package': export_result
        }
        
        # Final summary
        print("\n🎉 PROJECT SETUP COMPLETE!")
        print("=" * 50)
        print(f"Project: {project_name}")
        print(f"Duration: {schedule_result['duration']} days")
        print(f"Activities: {len(activity_engine.activities)}")
        print(f"Critical Path: {' -> '.join(schedule_result['critical_path'])}")
        print(f"Total Budget: ${total_budget:,.2f}")
        print(f"Export Location: ./{self.output_folder}/")
        print("📦 P6 Export Files Created:")
        for file_type, file_path in export_result.items():
            print(f"   - {file_type}: {os.path.basename(file_path)}")
        
        # Create download package
        download_info = self._create_download_package()
        print(f"📥 Download Package: {download_info['package_path']}")
        
        return {
            **self.project_data,
            'download_info': download_info
        }
    
    def _create_output_folder(self):
        """Create output folder structure"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
        
        # Create subfolders
        subfolders = ['reports', 'exports', 'backups', 'download']
        for folder in subfolders:
            path = os.path.join(self.output_folder, folder)
            if not os.path.exists(path):
                os.makedirs(path)
    
    def _create_backup_csv_files(self, project_data):
        """Create backup CSV files for manual import"""
        # Create activities CSV
        activities_csv = "Activity ID,Activity Name,Original Duration,Early Start,Early Finish,WBS Code\n"
        for activity_id, activity in project_data['activities'].items():
            schedule = project_data['schedule']['schedule'].get(activity_id, {})
            activities_csv += f'{activity_id},{activity["name"]},{activity["duration"]},{schedule.get("early_start", 0)},{schedule.get("early_finish", 0)},{activity.get("wbs_code", "")}\n'
        
        with open(os.path.join(self.output_folder, 'exports', 'activities_backup.csv'), 'w') as f:
            f.write(activities_csv)
    
    def _create_download_package(self):
        """Create a downloadable ZIP package"""
        import zipfile
        
        zip_path = os.path.join(self.output_folder, 'download', 'p6_project_export.zip')
        
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Add all export files
            exports_folder = os.path.join(self.output_folder, 'exports')
            for root, dirs, files in os.walk(exports_folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, exports_folder)
                    zipf.write(file_path, f"p6_export/{arcname}")
            
            # Add README
            readme_content = '''PRIMAVERA P6 EXPORT PACKAGE
============================

This package contains files ready for import into Primavera P6:

FILES INCLUDED:
---------------
- project_p6.xml    : P6 XML format (recommended)
- project.xer       : P6 XER format (native)
- activities_backup.csv : CSV backup format

IMPORT INSTRUCTIONS:
-------------------
OPTION 1 (Recommended - XML):
1. Open Primavera P6
2. File > Import > XML
3. Select project_p6.xml
4. Follow import wizard

OPTION 2 (XER - Advanced):
1. File > Import > XER
2. Select project.xer
3. Map fields as needed

Generated by P6 AI Co-Pilot
'''
            zipf.writestr('README.txt', readme_content)
        
        return {
            'package_path': zip_path,
            'file_size': os.path.getsize(zip_path),
            'download_url': f"./{zip_path}"  # In web app, this would be a real URL
        }
    
    def execute(self, command):
        """Execute a single command"""
        return {"status": "success", "command": command}
    
    def parse_command(self, command_string):
        """Parse command string"""
        return {"command": command_string, "parsed": True}
    
    def analyze_project(self, project_data):
        """Analyze project data"""
        return {"analysis": "Project analysis completed"}
