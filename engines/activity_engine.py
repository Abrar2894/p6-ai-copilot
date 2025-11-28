class ActivityEngine:
    def __init__(self):
        self.activities = {}
        self.wbs_hierarchy = {}
        self.activity_types = ['Task', 'Milestone', 'LOE', 'WBS']
        self.activity_codes = {}
    
    def create_activity(self, activity_id, name, duration, activity_type="Task", wbs_code=None):
        """Create a new activity with full details"""
        activity = {
            'id': activity_id,
            'name': name,
            'duration': duration,
            'type': activity_type,
            'wbs_code': wbs_code,
            'actual_start': None,
            'actual_finish': None,
            'percent_complete': 0,
            'constraints': None,
            'calendar': None,
            'resources': [],
            'costs': {}
        }
        
        self.activities[activity_id] = activity
        
        # Add to WBS hierarchy
        if wbs_code:
            self._add_to_wbs(wbs_code, activity_id)
        
        print(f"✅ Created activity: {activity_id} - {name} ({activity_type})")
        return activity
    
    def _add_to_wbs(self, wbs_code, activity_id):
        """Add activity to WBS hierarchy"""
        wbs_parts = wbs_code.split('.')
        current_level = self.wbs_hierarchy
        
        for part in wbs_parts:
            if part not in current_level:
                current_level[part] = {}
            current_level = current_level[part]
        
        if 'activities' not in current_level:
            current_level['activities'] = []
        current_level['activities'].append(activity_id)
    
    def get_wbs_structure(self):
        """Get the complete WBS hierarchy"""
        return self.wbs_hierarchy
    
    def get_activities_by_type(self, activity_type):
        """Get all activities of a specific type"""
        return [activity for activity in self.activities.values() 
                if activity['type'] == activity_type]
    
    def update_progress(self, activity_id, percent_complete, actual_start=None, actual_finish=None):
        """Update activity progress"""
        if activity_id in self.activities:
            self.activities[activity_id]['percent_complete'] = percent_complete
            if actual_start:
                self.activities[activity_id]['actual_start'] = actual_start
            if actual_finish:
                self.activities[activity_id]['actual_finish'] = actual_finish
            return True
        return False
    
    def add_activity_code(self, code_type, code_value, description):
        """Add activity code for categorization"""
        if code_type not in self.activity_codes:
            self.activity_codes[code_type] = {}
        self.activity_codes[code_type][code_value] = description
    
    def assign_activity_code(self, activity_id, code_type, code_value):
        """Assign activity code to an activity"""
        if activity_id in self.activities:
            if 'codes' not in self.activities[activity_id]:
                self.activities[activity_id]['codes'] = {}
            self.activities[activity_id]['codes'][code_type] = code_value
            return True
        return False
    
    def track_activity(self, activity_type, details):
        """Track project activities"""
        activity = {
            "type": activity_type,
            "details": details,
            "timestamp": "now"
        }
        return activity
    
    def get_recent_activities(self, limit=10):
        """Get recent activities"""
        return list(self.activities.values())[-limit:]
    
    def export_activities_for_cpm(self):
        """Export activities in CPM engine format"""
        cpm_format = {}
        for activity_id, activity in self.activities.items():
            cpm_format[activity_id] = {
                'duration': activity['duration'],
                'dependencies': []  # Would come from RelationshipsEngine
            }
        return cpm_format
    
    def print_activity_report(self):
        """Print a detailed activity report"""
        print("\n📋 ACTIVITY REPORT")
        print("=" * 50)
        for activity_id, activity in self.activities.items():
            status = "🔴 Not Started" if activity['percent_complete'] == 0 else \
                    "🟡 In Progress" if activity['percent_complete'] < 100 else \
                    "✅ Completed"
            print(f"{activity_id} - {activity['name']}")
            print(f"  Type: {activity['type']} | WBS: {activity['wbs_code']}")
            print(f"  Duration: {activity['duration']} days | Progress: {activity['percent_complete']}% {status}")
            if activity.get('codes'):
                print(f"  Codes: {activity['codes']}")
            print()
