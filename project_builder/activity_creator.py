"""
Enhanced Activity Creator with PDF Analysis
"""
import pandas as pd
from datetime import datetime, timedelta

class ActivityCreator:
    def __init__(self):
        print("🎯 Activity Creator Ready")
    
    def build_project(self, analyzed_data):
        """Build complete project from analyzed document data - MAIN METHOD"""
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
            activity['id'] = f"A{i+1:03d}"
            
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
        current_date = datetime.now()
        
        sample_activities = [
            {
                'id': 'A001',
                'name': 'Project Planning',
                'duration': 10,
                'start_date': current_date.strftime('%Y-%m-%d'),
                'end_date': (current_date + timedelta(days=10)).strftime('%Y-%m-%d'),
                'resource': 'Project Manager',
                'cost': 50000
            },
            {
                'id': 'A002',
                'name': 'Site Preparation',
                'duration': 15,
                'start_date': (current_date + timedelta(days=8)).strftime('%Y-%m-%d'),
                'end_date': (current_date + timedelta(days=23)).strftime('%Y-%m-%d'),
                'resource': 'Site Team',
                'cost': 75000
            }
        ]
        
        return {
            'project_info': {'name': 'Sample Project', 'duration': 100, 'budget': 500000},
            'activities': sample_activities,
            'resources': ['Project Manager', 'Construction Crew'],
            'total_activities': len(sample_activities),
            'total_duration': sum(act['duration'] for act in sample_activities),
            'total_cost': sum(act.get('cost', 0) for act in sample_activities)
        }
