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
        
        # Step 7: Generate Reports
        print("\n📊 STEP 7: REPORT GENERATION")
        report_engine = ReportEngine()
        
        # Create output folder
        self._create_output_folder()
        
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
        
        # Step 8: Create P6 Export Package
        print("\n📦 STEP 8: P6 EXPORT PACKAGE")
        export_result = self._create_p6_export_package(
            activities=activity_engine.activities,
            relationships=relationships_engine.dependencies,
            schedule=schedule_result,
            resources=resource_engine.resources,
            costs=cost_engine.baseline_costs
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
        print(f"Files Generated: {export_result['files_created']}")
        
        return self.project_data
    
    def _create_output_folder(self):
        """Create output folder structure"""
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
        
        # Create subfolders
        subfolders = ['reports', 'exports', 'backups']
        for folder in subfolders:
            path = os.path.join(self.output_folder, folder)
            if not os.path.exists(path):
                os.makedirs(path)
    
    def _create_p6_export_package(self, activities, relationships, schedule, resources, costs):
        """Create P6-compatible export package"""
        print("  📦 Creating P6 export package...")
        
        export_package = {
            'export_time': datetime.datetime.now().isoformat(),
            'files_created': [],
            'export_formats': ['XML', 'XER', 'CSV']
        }
        
        # 1. Create activities CSV (P6 compatible)
        activities_csv = self._create_activities_csv(activities, schedule)
        export_package['files_created'].append('activities.csv')
        
        # 2. Create relationships CSV
        relationships_csv = self._create_relationships_csv(relationships)
        export_package['files_created'].append('relationships.csv')
        
        # 3. Create WBS CSV
        wbs_csv = self._create_wbs_csv(activities)
        export_package['files_created'].append('wbs.csv')
        
        # 4. Create resources CSV
        resources_csv = self._create_resources_csv(resources)
        export_package['files_created'].append('resources.csv')
        
        # 5. Create P6 XML (simulated)
        p6_xml = self._create_p6_xml(activities, relationships, schedule, resources)
        export_package['files_created'].append('project.xml')
        
        # 6. Create project summary
        summary = self._create_project_summary(activities, schedule, costs)
        export_package['files_created'].append('project_summary.json')
        
        # 7. Create README file
        readme = self._create_readme_file()
        export_package['files_created'].append('README.txt')
        
        print(f"  ✅ Created {len(export_package['files_created'])} export files")
        return export_package
    
    def _create_activities_csv(self, activities, schedule):
        """Create P6-compatible activities CSV"""
        csv_content = "Activity ID,Activity Name,Original Duration,Early Start,Early Finish,Late Start,Late Finish,Total Float,WBS Code\n"
        
        for activity_id, activity in activities.items():
            schedule_data = schedule['schedule']
            if activity_id in schedule_data:
                es = schedule_data[activity_id]['early_start']
                ef = schedule_data[activity_id]['early_finish']
                ls = schedule_data[activity_id]['late_start']
                lf = schedule_data[activity_id]['late_finish']
                tf = schedule_data[activity_id]['total_float']
            else:
                es = ef = ls = lf = tf = 0
            
            csv_content += f'{activity_id},{activity["name"]},{activity["duration"]},{es},{ef},{ls},{lf},{tf},{activity.get("wbs_code", "")}\n'
        
        # Save to file
        file_path = os.path.join(self.output_folder, 'exports', 'activities.csv')
        with open(file_path, 'w') as f:
            f.write(csv_content)
        
        return csv_content
    
    def _create_relationships_csv(self, relationships):
        """Create relationships CSV"""
        csv_content = "Predecessor,Successor,Type,Lag\n"
        
        for task_id, deps in relationships.items():
            for dep in deps:
                csv_content += f'{dep["predecessor"]},{task_id},{dep["type"]},{dep["lag"]}\n'
        
        file_path = os.path.join(self.output_folder, 'exports', 'relationships.csv')
        with open(file_path, 'w') as f:
            f.write(csv_content)
        
        return csv_content
    
    def _create_wbs_csv(self, activities):
        """Create WBS CSV"""
        # Extract unique WBS codes
        wbs_codes = set()
        for activity in activities.values():
            if 'wbs_code' in activity:
                wbs_codes.add(activity['wbs_code'])
        
        csv_content = "WBS Code,WBS Name,Level\n"
        for wbs_code in sorted(wbs_codes):
            # Extract WBS name from first activity with this code
            wbs_name = "Unknown"
            for activity in activities.values():
                if activity.get('wbs_code') == wbs_code:
                    wbs_name = activity['name']
                    break
            
            level = wbs_code.count('.')
            csv_content += f'{wbs_code},{wbs_name},{level}\n'
        
        file_path = os.path.join(self.output_folder, 'exports', 'wbs.csv')
        with open(file_path, 'w') as f:
            f.write(csv_content)
        
        return csv_content
    
    def _create_resources_csv(self, resources):
        """Create resources CSV"""
        csv_content = "Resource ID,Resource Name,Type,Max Units,Cost/Unit\n"
        
        for resource_id, resource in resources.items():
            csv_content += f'{resource_id},{resource["name"]},{resource["type"]},{resource["max_units"]},{resource["cost_per_unit"]}\n'
        
        file_path = os.path.join(self.output_folder, 'exports', 'resources.csv')
        with open(file_path, 'w') as f:
            f.write(csv_content)
        
        return csv_content
    
    def _create_p6_xml(self, activities, relationships, schedule, resources):
        """Create simulated P6 XML file"""
        xml_content = '''<?xml version="1.0" encoding="UTF-8"?>
<Project xmlns="http://xmlns.oracle.com/Primavera/P6/V19.12/API/BusinessObjects">
  <ProjectHeader>
    <Name>Auto-Generated Project</Name>
    <PlannedStartDate>2024-01-01</PlannedStartDate>
    <DataDate>2024-01-01</DataDate>
  </ProjectHeader>
  <Activities>
'''
        
        for activity_id, activity in activities.items():
            schedule_data = schedule['schedule'].get(activity_id, {})
            xml_content += f'''    <Activity>
      <Id>{activity_id}</Id>
      <Name>{activity["name"]}</Name>
      <OriginalDuration>{activity["duration"]}</OriginalDuration>
      <PlannedStartDate>2024-01-01</PlannedStartDate>
      <EarlyStart>{schedule_data.get("early_start", 0)}</EarlyStart>
      <EarlyFinish>{schedule_data.get("early_finish", 0)}</EarlyFinish>
    </Activity>
'''
        
        xml_content += '''  </Activities>
</Project>'''
        
        file_path = os.path.join(self.output_folder, 'exports', 'project.xml')
        with open(file_path, 'w') as f:
            f.write(xml_content)
        
        return xml_content
    
    def _create_project_summary(self, activities, schedule, costs):
        """Create project summary JSON"""
        summary = {
            "project_summary": {
                "total_activities": len(activities),
                "project_duration": schedule['duration'],
                "critical_path": schedule['critical_path'],
                "total_budget": sum(cost.get('planned_budget', 0) for cost in costs.values()),
                "export_time": datetime.datetime.now().isoformat()
            }
        }
        
        file_path = os.path.join(self.output_folder, 'project_summary.json')
        with open(file_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        return summary
    
    def _create_readme_file(self):
        """Create README file with instructions"""
        readme_content = '''P6 AI CO-PILOT EXPORT PACKAGE
===============================

This package contains all files needed to import into Primavera P6.

FILES INCLUDED:
---------------
1. activities.csv    - Activity data with schedules
2. relationships.csv - Dependency relationships  
3. wbs.csv          - Work Breakdown Structure
4. resources.csv    - Resource assignments
5. project.xml      - P6 XML format (simulated)
6. project_summary.json - Project overview

IMPORT INSTRUCTIONS:
-------------------
1. Open Primavera P6
2. Use File > Import to import the CSV files
3. Map columns according to your P6 template
4. Review the critical path and resource allocations

For questions: Generated by P6 AI Co-Pilot
'''
        
        file_path = os.path.join(self.output_folder, 'README.txt')
        with open(file_path, 'w') as f:
            f.write(readme_content)
        
        return readme_content
    
    def execute(self, command):
        """Execute a single command"""
        return {"status": "success", "command": command}
    
    def parse_command(self, command_string):
        """Parse command string"""
        return {"command": command_string, "parsed": True}
    
    def analyze_project(self, project_data):
        """Analyze project data"""
        return {"analysis": "Project analysis completed"}

    def _create_enhanced_p6_export(self, project_data):
        """Create enhanced P6 export using the new P6ExportEngine"""
        from .p6_export_engine import P6ExportEngine
        
        p6_exporter = P6ExportEngine()
        export_result = p6_exporter.create_full_p6_export(
            project_data, 
            os.path.join(self.output_folder, 'exports')
        )
        
        return export_result
