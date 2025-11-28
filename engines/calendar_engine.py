import datetime
from datetime import timedelta

class CalendarEngine:
    def __init__(self):
        self.calendars = {}
        self.default_calendar = None
        self.initialize_default_calendar()
    
    def initialize_default_calendar(self):
        """Initialize the default calendar with standard working days"""
        self.default_calendar = {
            'name': 'Standard',
            'work_week': [1, 1, 1, 1, 1, 0, 0],  # Mon-Fri working, Sat-Sun non-working
            'work_hours': {'start': 8, 'end': 17},  # 8 AM to 5 PM
            'exceptions': {},
            'timezone': 'UTC'
        }
        self.calendars['Standard'] = self.default_calendar
        print("✅ Initialized default Standard calendar")
    
    def create_calendar(self, calendar_name, work_week=None, work_hours=None, timezone='UTC'):
        """Create a new calendar"""
        if work_week is None:
            work_week = [1, 1, 1, 1, 1, 0, 0]  # Mon-Fri working
        
        if work_hours is None:
            work_hours = {'start': 8, 'end': 17}
        
        calendar = {
            'name': calendar_name,
            'work_week': work_week,
            'work_hours': work_hours,
            'exceptions': {},
            'timezone': timezone
        }
        
        self.calendars[calendar_name] = calendar
        print(f"✅ Created calendar: {calendar_name}")
        return calendar
    
    def add_exception(self, calendar_name, date, exception_type='non_working', description=""):
        """Add calendar exception (holidays, special working days)"""
        if calendar_name not in self.calendars:
            print(f"❌ Calendar {calendar_name} not found")
            return False
        
        if 'exceptions' not in self.calendars[calendar_name]:
            self.calendars[calendar_name]['exceptions'] = {}
        
        # Convert date to string for consistent storage
        if isinstance(date, datetime.date):
            date_str = date.isoformat()
        else:
            date_str = str(date)
        
        self.calendars[calendar_name]['exceptions'][date_str] = {
            'type': exception_type,  # 'non_working' or 'working'
            'description': description
        }
        
        print(f"✅ Added {exception_type} exception to {calendar_name}: {date_str} - {description}")
        return True
    
    def is_working_day(self, calendar_name, date):
        """Check if a date is a working day in the specified calendar"""
        if calendar_name not in self.calendars:
            print(f"❌ Calendar {calendar_name} not found")
            return False
        
        calendar = self.calendars[calendar_name]
        
        # Check if date is an exception
        date_str = date.isoformat() if isinstance(date, datetime.date) else str(date)
        if date_str in calendar['exceptions']:
            exception = calendar['exceptions'][date_str]
            return exception['type'] == 'working'
        
        # Check regular work week
        weekday = date.weekday()  # Monday=0, Sunday=6
        return calendar['work_week'][weekday] == 1
    
    def calculate_finish_date(self, calendar_name, start_date, duration_days):
        """Calculate finish date considering working days only"""
        if calendar_name not in self.calendars:
            print(f"❌ Calendar {calendar_name} not found")
            return start_date
        
        current_date = start_date
        days_remaining = duration_days
        
        while days_remaining > 0:
            current_date += timedelta(days=1)
            if self.is_working_day(calendar_name, current_date):
                days_remaining -= 1
        
        return current_date
    
    def get_working_days_between(self, calendar_name, start_date, end_date):
        """Calculate number of working days between two dates"""
        if calendar_name not in self.calendars:
            print(f"❌ Calendar {calendar_name} not found")
            return 0
        
        working_days = 0
        current_date = start_date
        
        while current_date <= end_date:
            if self.is_working_day(calendar_name, current_date):
                working_days += 1
            current_date += timedelta(days=1)
        
        return working_days
    
    def assign_calendar_to_activity(self, activity_engine, activity_id, calendar_name):
        """Assign a specific calendar to an activity"""
        if calendar_name not in self.calendars:
            print(f"❌ Calendar {calendar_name} not found")
            return False
        
        # This would integrate with the Activity Engine
        # For now, we'll just track it in our calendar engine
        if not hasattr(self, 'activity_calendars'):
            self.activity_calendars = {}
        
        self.activity_calendars[activity_id] = calendar_name
        print(f"✅ Assigned calendar {calendar_name} to activity {activity_id}")
        return True
    
    def schedule_event(self, event_data):
        """Schedule calendar event (maintains backward compatibility)"""
        if isinstance(event_data, dict) and 'name' in event_data:
            print(f"✅ Scheduled event: {event_data['name']}")
        else:
            print(f"✅ Scheduled event: {event_data}")
        return event_data
    
    def get_upcoming_events(self, days=7):
        """Get upcoming events (placeholder for future implementation)"""
        return []
    
    def get_calendar_info(self, calendar_name):
        """Get detailed information about a calendar"""
        if calendar_name not in self.calendars:
            return None
        
        calendar = self.calendars[calendar_name].copy()
        
        # Count working days in a typical week
        working_days = sum(calendar['work_week'])
        calendar['working_days_per_week'] = working_days
        
        # Count exceptions
        exception_count = len(calendar['exceptions'])
        calendar['exception_count'] = exception_count
        
        return calendar
    
    def print_calendar_report(self):
        """Print a comprehensive calendar report"""
        print("\n📅 CALENDAR REPORT")
        print("=" * 50)
        
        for calendar_name, calendar in self.calendars.items():
            info = self.get_calendar_info(calendar_name)
            
            # Fix the work week display - convert generator to list
            day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            work_week_display = []
            for i, day in enumerate(calendar['work_week']):
                if day == 1:
                    work_week_display.append(day_names[i])
                else:
                    work_week_display.append('---')
            
            print(f"\n📋 {calendar_name} Calendar:")
            print(f"   Work Week: {', '.join(work_week_display)}")
            print(f"   Work Hours: {calendar['work_hours']['start']}:00 - {calendar['work_hours']['end']}:00")
            print(f"   Working Days/Week: {info['working_days_per_week']}")
            print(f"   Exceptions: {info['exception_count']}")
            
            if calendar['exceptions']:
                print("   Notable Exceptions:")
                for date, exception in list(calendar['exceptions'].items())[:3]:  # Show first 3
                    print(f"     - {date}: {exception['description']} ({exception['type']})")
