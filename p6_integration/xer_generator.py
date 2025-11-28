"""
Primavera P6 XER File Generator
Creates actual P6 files that can be imported directly into Primavera
"""
import datetime
import pandas as pd

class XERGenerator:
    def __init__(self):
        print("📤 P6 XER Generator Ready")
    
    def generate_xer_file(self, project_data, filename=None):
        """Generate Primavera P6 XER file from project data"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}.xer"
        
        print(f"  🏗️ Generating P6 XER file: {filename}")
        
        xer_content = []
        
        # XER Header
        xer_content.append("%ERMHDR\t15.2\t15.2\t1\t0")
        xer_content.append("%ERMHDR\t15.2\t15.2\t1\t0")
        
        # PROJECT Table
        xer_content.extend(self._generate_project_records(project_data))
        
        # CALENDAR Table
        xer_content.extend(self._generate_calendar_records())
        
        # TASK Table (Activities)
        xer_content.extend(self._generate_task_records(project_data))
        
        # TASKPRED Table (Dependencies)
        xer_content.extend(self._generate_dependency_records(project_data))
        
        # RESOURCE Table
        xer_content.extend(self._generate_resource_records(project_data))
        
        # Save XER file
        with open(filename, 'w', encoding='utf-8') as f:
            f.write('\n'.join(xer_content))
        
        print(f"  ✅ P6 XER file created: {filename}")
        return filename
    
    def _generate_project_records(self, project_data):
        """Generate PROJECT table records"""
        project = project_data['project_info']
        records = []
        
        # Header
        records.append("%T\tPROJECT")
        records.append("%F\tproj_id\tproj_short_name\tproj_name\tplan_start_date\tplan_end_date")
        
        # Project record
        plan_start = project_data['activities'][0]['start_date'] if project_data['activities'] else datetime.datetime.now().strftime('%Y-%m-%d')
        plan_end = project_data['activities'][-1]['end_date'] if project_data['activities'] else (datetime.datetime.now() + datetime.timedelta(days=30)).strftime('%Y-%m-%d')
        
        records.append(f"%R\t1\t{project['name'][:20]}\t{project['name']}\t{plan_start}\t{plan_end}")
        
        return records
    
    def _generate_calendar_records(self):
        """Generate CALENDAR table records"""
        records = []
        
        records.append("%T\tPROJCAL")
        records.append("%F\tclndr_id\tclndr_name\tbase_clndr_id\tdefault_flag\tproj_id")
        records.append("%R\t1\tStandard\t1\tY\t1")
        
        return records
    
    def _generate_task_records(self, project_data):
        """Generate TASK table records (activities)"""
        records = []
        
        records.append("%T\tTASK")
        records.append("%F\ttask_id\ttask_code\ttask_name\tproj_id\twbs_id\ttotal_float_hr_cnt\tstatus_code\trsrc_id\ttarget_drtn_hr_cnt\ttarget_start_date\ttarget_end_date\tact_start_date\tact_end_date")
        
        for i, activity in enumerate(project_data['activities']):
            task_id = i + 1
            task_code = activity['id']
            task_name = activity['name'][:120]  # P6 limit
            duration_hours = activity['duration'] * 8  # Convert days to hours
            
            # Calculate dates in P6 format
            start_date = activity['start_date']
            end_date = activity['end_date']
            
            records.append(f"%R\t{task_id}\t{task_code}\t{task_name}\t1\t1\t0\tTK_Active\t\t{duration_hours}\t{start_date}\t{end_date}\t\t")
        
        return records
    
    def _generate_dependency_records(self, project_data):
        """Generate TASKPRED table records (dependencies)"""
        records = []
        
        records.append("%T\tTASKPRED")
        records.append("%F\ttask_pred_id\tpred_task_id\tsucc_task_id\tproj_id\tpred_type\tlag_hr_cnt")
        
        # Create simple FS dependencies between consecutive activities
        pred_id = 1
        activities = project_data['activities']
        
        for i in range(len(activities) - 1):
            pred_task_id = i + 1
            succ_task_id = i + 2
            
            records.append(f"%R\t{pred_id}\t{pred_task_id}\t{succ_task_id}\t1\tPR_FS\t0")
            pred_id += 1
        
        return records
    
    def _generate_resource_records(self, project_data):
        """Generate RESOURCE table records"""
        records = []
        
        records.append("%T\tRSRC")
        records.append("%F\trsrc_id\trsrc_name\trsrc_type\tproj_id")
        
        # Get unique resources
        unique_resources = list(set(activity['resource'] for activity in project_data['activities']))
        
        for i, resource in enumerate(unique_resources):
            records.append(f"%R\t{i+1}\t{resource}\tLabor\t1")
        
        return records
    
    def generate_xer_summary(self, xer_file_path):
        """Generate summary of XER file contents"""
        try:
            with open(xer_file_path, 'r') as f:
                content = f.read()
            
            # Count records by table
            tables = {}
            for line in content.split('\n'):
                if line.startswith('%T'):
                    table_name = line.split('\t')[1]
                    tables[table_name] = tables.get(table_name, 0) + 1
            
            return {
                'file_path': xer_file_path,
                'file_size': len(content),
                'tables': tables,
                'total_records': sum(tables.values())
            }
        except Exception as e:
            return {'error': str(e)}
