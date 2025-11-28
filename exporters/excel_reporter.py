"""
Enhanced Excel Reporter
"""
import pandas as pd
import os

class ExcelReporter:
    def __init__(self):
        print("📊 Excel Reporter Ready")
    
    def generate_comprehensive_report(self, project_data, filename=None):
        """Generate comprehensive Excel report - MAIN METHOD"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}_AI_Report.xlsx"
        
        print(f"  📈 Creating comprehensive Excel report: {filename}")
        
        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                # Activity List
                activities_df = pd.DataFrame(project_data['activities'])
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
                if project_data.get('resources'):
                    resource_counts = {}
                    for activity in project_data['activities']:
                        resource = activity.get('resource', 'Unknown')
                        resource_counts[resource] = resource_counts.get(resource, 0) + 1
                    
                    resource_data = {
                        'Resource': list(resource_counts.keys()),
                        'Activity Count': list(resource_counts.values())
                    }
                    resource_df = pd.DataFrame(resource_data)
                    resource_df.to_excel(writer, sheet_name='Resource Summary', index=False)
            
            print(f"  ✅ Excel report saved: {filename}")
            return filename
            
        except Exception as e:
            print(f"  ❌ Error creating Excel report: {e}")
            return None
