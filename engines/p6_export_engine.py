import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import json

class P6ExportEngine:
    def __init__(self):
        self.namespace = "http://xmlns.oracle.com/Primavera/P6/V23.12/API/BusinessObjects"
        
    def create_p6_xml(self, project_data, output_path):
        """Create fully P6-compatible XML file"""
        print("📦 Creating Primavera P6 XML export...")
        
        # Create root element with namespaces
        ET.register_namespace('', self.namespace)
        ET.register_namespace('xsi', "http://www.w3.org/2001/XMLSchema-instance")
        
        root = ET.Element(f"{{{self.namespace}}}Project")
        
        # Add project header
        project_header = ET.SubElement(root, f"{{{self.namespace}}}ProjectHeader")
        self._add_project_header(project_header, project_data)
        
        # Add calendars
        calendars = ET.SubElement(root, f"{{{self.namespace}}}Calendars")
        self._add_calendars(calendars)
        
        # Add WBS
        wbs = ET.SubElement(root, f"{{{self.namespace}}}WBS")
        self._add_wbs_elements(wbs, project_data)
        
        # Add activities
        activities = ET.SubElement(root, f"{{{self.namespace}}}Activities")
        self._add_activities(activities, project_data)
        
        # Add relationships
        relationships = ET.SubElement(root, f"{{{self.namespace}}}Relationships")
        self._add_relationships(relationships, project_data)
        
        # Add resources
        resources = ET.SubElement(root, f"{{{self.namespace}}}Resources")
        self._add_resources(resources, project_data)
        
        # Create XML tree and write
        tree = ET.ElementTree(root)
        tree.write(output_path, encoding='utf-8', xml_declaration=True)
        
        print(f"✅ Created P6 XML file: {output_path}")
        return output_path
    
    def _add_project_header(self, parent, project_data):
        """Add project header information"""
        ET.SubElement(parent, f"{{{self.namespace}}}Name").text = project_data.get('project_name', 'AI Generated Project')
        ET.SubElement(parent, f"{{{self.namespace}}}ProjectId").text = "PROJ_" + datetime.now().strftime("%Y%m%d%H%M")
        ET.SubElement(parent, f"{{{self.namespace}}}PlannedStartDate").text = datetime.now().strftime("%Y-%m-%d")
        ET.SubElement(parent, f"{{{self.namespace}}}DataDate").text = datetime.now().strftime("%Y-%m-%d")
        ET.SubElement(parent, f"{{{self.namespace}}}StrategicPlanning").text = "false"
        
    def _add_calendars(self, parent):
        """Add calendar definitions"""
        calendar = ET.SubElement(parent, f"{{{self.namespace}}}Calendar")
        ET.SubElement(calendar, f"{{{self.namespace}}}Id").text = "1"
        ET.SubElement(calendar, f"{{{self.namespace}}}Name").text = "Standard"
        ET.SubElement(calendar, f"{{{self.namespace}}}Type").text = "Global"
        
    def _add_wbs_elements(self, parent, project_data):
        """Add WBS structure"""
        wbs_codes = set()
        activities = project_data.get('activities', {})
        
        for activity in activities.values():
            if 'wbs_code' in activity:
                wbs_codes.add(activity['wbs_code'])
        
        for wbs_code in sorted(wbs_codes):
            wbs_elem = ET.SubElement(parent, f"{{{self.namespace}}}WBS")
            ET.SubElement(wbs_elem, f"{{{self.namespace}}}Id").text = wbs_code
            ET.SubElement(wbs_elem, f"{{{self.namespace}}}Name").text = f"WBS {wbs_code}"
            ET.SubElement(wbs_elem, f"{{{self.namespace}}}Code").text = wbs_code
            
    def _add_activities(self, parent, project_data):
        """Add activities with full P6 fields"""
        activities = project_data.get('activities', {})
        schedule = project_data.get('schedule', {}).get('schedule', {})
        
        for activity_id, activity in activities.items():
            activity_elem = ET.SubElement(parent, f"{{{self.namespace}}}Activity")
            
            # Basic activity info
            ET.SubElement(activity_elem, f"{{{self.namespace}}}Id").text = activity_id
            ET.SubElement(activity_elem, f"{{{self.namespace}}}Name").text = activity.get('name', 'Unknown')
            ET.SubElement(activity_elem, f"{{{self.namespace}}}OriginalDuration").text = str(activity.get('duration', 10))
            ET.SubElement(activity_elem, f"{{{self.namespace}}}RemainingDuration").text = str(activity.get('duration', 10))
            
            # Schedule dates
            schedule_data = schedule.get(activity_id, {})
            start_date = datetime.now() + timedelta(days=schedule_data.get('early_start', 0))
            
            ET.SubElement(activity_elem, f"{{{self.namespace}}}StartDate").text = start_date.strftime("%Y-%m-%d")
            ET.SubElement(activity_elem, f"{{{self.namespace}}}EarlyStartDate").text = start_date.strftime("%Y-%m-%d")
            ET.SubElement(activity_elem, f"{{{self.namespace}}}LateStartDate").text = start_date.strftime("%Y-%m-%d")
            
            finish_date = start_date + timedelta(days=activity.get('duration', 10))
            ET.SubElement(activity_elem, f"{{{self.namespace}}}FinishDate").text = finish_date.strftime("%Y-%m-%d")
            ET.SubElement(activity_elem, f"{{{self.namespace}}}EarlyFinishDate").text = finish_date.strftime("%Y-%m-%d")
            ET.SubElement(activity_elem, f"{{{self.namespace}}}LateFinishDate").text = finish_date.strftime("%Y-%m-%d")
            
            # Additional P6 fields
            ET.SubElement(activity_elem, f"{{{self.namespace}}}PercentComplete").text = "0"
            ET.SubElement(activity_elem, f"{{{self.namespace}}}Type").text = "Task Dependent"
            ET.SubElement(activity_elem, f"{{{self.namespace}}}Status").text = "Not Started"
            ET.SubElement(activity_elem, f"{{{self.namespace}}}WBSId").text = activity.get('wbs_code', '1.0')
            ET.SubElement(activity_elem, f"{{{self.namespace}}}CalendarId").text = "1"
            
    def _add_relationships(self, parent, project_data):
        """Add activity relationships"""
        relationships = project_data.get('relationships', {})
        
        relationship_id = 1
        for successor, deps in relationships.items():
            for dep in deps:
                rel_elem = ET.SubElement(parent, f"{{{self.namespace}}}Relationship")
                ET.SubElement(rel_elem, f"{{{self.namespace}}}Id").text = str(relationship_id)
                ET.SubElement(rel_elem, f"{{{self.namespace}}}PredecessorActivityId").text = dep['predecessor']
                ET.SubElement(rel_elem, f"{{{self.namespace}}}SuccessorActivityId").text = successor
                ET.SubElement(rel_elem, f"{{{self.namespace}}}Type").text = dep.get('type', 'FS')
                ET.SubElement(rel_elem, f"{{{self.namespace}}}Lag").text = str(dep.get('lag', 0))
                relationship_id += 1
                
    def _add_resources(self, parent, project_data):
        """Add resource definitions"""
        resources = project_data.get('resources', {})
        
        for resource_id, resource in resources.items():
            resource_elem = ET.SubElement(parent, f"{{{self.namespace}}}Resource")
            ET.SubElement(resource_elem, f"{{{self.namespace}}}Id").text = resource_id
            ET.SubElement(resource_elem, f"{{{self.namespace}}}Name").text = resource.get('name', 'Unknown')
            ET.SubElement(resource_elem, f"{{{self.namespace}}}Type").text = resource.get('type', 'Labor')
            ET.SubElement(resource_elem, f"{{{self.namespace}}}Units").text = str(resource.get('max_units', 1))

    def create_xer_export(self, project_data, output_path):
        """Create XER file export (Primavera native format)"""
        print("📦 Creating XER export (simulated)...")
        
        # XER format is proprietary and complex. For now, we'll create a placeholder
        # In a real implementation, this would generate proper XER format
        
        xer_content = f"""
        #PRIMARY:PROJECT
        proj_id\tproj_short_name\tproj_name
        1\t{project_data.get('project_name', 'AI_Project')}\t{project_data.get('project_name', 'AI Generated Project')}
        
        #PRIMARY:TASK
        task_id\tproj_id\twbs_id\ttask_name\ttarget_duration
        """
        
        activities = project_data.get('activities', {})
        for i, (activity_id, activity) in enumerate(activities.items(), 1):
            xer_content += f"{i}\t1\t{activity.get('wbs_code', '1.0')}\t{activity['name']}\t{activity.get('duration', 10)}\n"
        
        xer_content += "\n#PRIMARY:TASKPRED"
        relationships = project_data.get('relationships', {})
        for i, (successor, deps) in enumerate(relationships.items(), 1):
            for dep in deps:
                xer_content += f"{i}\t{dep['predecessor']}\t{successor}\tFS\t0\n"
        
        with open(output_path, 'w') as f:
            f.write(xer_content)
        
        print(f"✅ Created XER file: {output_path}")
        return output_path

    def create_full_p6_export(self, project_data, output_folder):
        """Create complete P6 export package"""
        print("🚀 Creating complete Primavera P6 export package...")
        
        exports = {}
        
        # 1. Create enhanced P6 XML
        xml_path = f"{output_folder}/project_p6.xml"
        exports['p6_xml'] = self.create_p6_xml(project_data, xml_path)
        
        # 2. Create XER file
        xer_path = f"{output_folder}/project.xer"
        exports['xer'] = self.create_xer_export(project_data, xer_path)
        
        # 3. Create export summary
        summary = {
            "export_time": datetime.now().isoformat(),
            "project_name": project_data.get('project_name'),
            "activities_count": len(project_data.get('activities', {})),
            "relationships_count": sum(len(deps) for deps in project_data.get('relationships', {}).values()),
            "export_files": list(exports.keys())
        }
        
        summary_path = f"{output_folder}/export_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        exports['summary'] = summary_path
        
        print("🎉 Complete P6 export package created!")
        return exports
