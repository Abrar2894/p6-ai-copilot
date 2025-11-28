import re
from datetime import datetime

class CalendarDetector:
    def __init__(self):
        self.detected_calendars = {}
        
    def analyze_document_for_calendar(self, content):
        """Analyze document content for calendar information"""
        print("🗓️ Analyzing document for calendar information...")
        
        calendar_info = {
            'work_week': [1, 1, 1, 1, 1, 0, 0],  # Default: Mon-Fri
            'work_hours': {'start': 8, 'end': 17},  # Default: 8 AM - 5 PM
            'exceptions': [],
            'detected_patterns': [],
            'confidence': 'low'
        }
        
        # Look for work week patterns
        work_week_patterns = [
            (r'monday\s*to\s*friday', [1,1,1,1,1,0,0]),
            (r'mon\s*-\s*fri', [1,1,1,1,1,0,0]),
            (r'monday\s*-\s*friday', [1,1,1,1,1,0,0]),
            (r'weekdays', [1,1,1,1,1,0,0]),
            (r'monday\s*to\s*saturday', [1,1,1,1,1,1,0]),
            (r'mon\s*-\s*sat', [1,1,1,1,1,1,0]),
            (r'six.*day', [1,1,1,1,1,1,0]),
            (r'seven.*day', [1,1,1,1,1,1,1]),
            (r'24.*7', [1,1,1,1,1,1,1])
        ]
        
        for pattern, week_pattern in work_week_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                calendar_info['work_week'] = week_pattern
                calendar_info['detected_patterns'].append(f"Work week: {pattern}")
                calendar_info['confidence'] = 'medium'
                print(f"  📅 Detected work week pattern: {pattern}")
                break
        
        # Look for work hours
        hour_patterns = [
            r'working\s*hours?:\s*(\d+)[^\d]*(\d+)',
            r'work\s*time:\s*(\d+)[^\d]*(\d+)',
            r'(\d+)\s*am\s*to\s*(\d+)\s*pm',
            r'(\d+):\d*\s*-\s*(\d+):\d*',
            r'office\s*hours?:\s*(\d+)[^\d]*(\d+)'
        ]
        
        for pattern in hour_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                try:
                    start_hour = int(match.group(1))
                    end_hour = int(match.group(2))
                    
                    # Convert to 24-hour format if needed
                    if 'pm' in match.group(0).lower() and end_hour < 12:
                        end_hour += 12
                    
                    calendar_info['work_hours'] = {'start': start_hour, 'end': end_hour}
                    calendar_info['detected_patterns'].append(f"Work hours: {start_hour}-{end_hour}")
                    calendar_info['confidence'] = 'medium'
                    print(f"  ⏰ Detected work hours: {start_hour}-{end_hour}")
                    break
                except ValueError:
                    continue
        
        # Look for holidays and exceptions
        holiday_patterns = [
            r'holidays?[^.]*(?:january|february|march|april|may|june|july|august|september|october|november|december)[^.]*\.',
            r'public\s*holidays?[^.]*\.[^.]*',
            r'non.work(?:ing)?\s*days?[^.]*\.[^.]*',
            r'closed\s*on[^.]*\.[^.]*'
        ]
        
        for pattern in holiday_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                calendar_info['detected_patterns'].append("Holidays mentioned")
                calendar_info['confidence'] = 'high'
                print("  🎉 Detected holiday information")
                break
        
        # Look for shift patterns
        shift_patterns = [
            (r'first\s*shift', {'start': 6, 'end': 14}),
            (r'second\s*shift', {'start': 14, 'end': 22}),
            (r'third\s*shift', {'start': 22, 'end': 6}),
            (r'night\s*shift', {'start': 22, 'end': 6}),
            (r'day\s*shift', {'start': 6, 'end': 18})
        ]
        
        for pattern, hours in shift_patterns:
            if re.search(pattern, content, re.IGNORECASE):
                calendar_info['work_hours'] = hours
                calendar_info['detected_patterns'].append(f"Shift: {pattern}")
                calendar_info['confidence'] = 'high'
                print(f"  🔄 Detected shift pattern: {pattern}")
                break
        
        return calendar_info
    
    def detect_calendar_type(self, project_type, content):
        """Detect calendar type based on project type and content"""
        calendar_types = {
            'construction': {'work_week': [1,1,1,1,1,1,0], 'work_hours': {'start': 7, 'end': 18}},
            'office': {'work_week': [1,1,1,1,1,0,0], 'work_hours': {'start': 8, 'end': 17}},
            'manufacturing': {'work_week': [1,1,1,1,1,1,0], 'work_hours': {'start': 6, 'end': 22}},
            'it': {'work_week': [1,1,1,1,1,0,0], 'work_hours': {'start': 9, 'end': 18}},
            'healthcare': {'work_week': [1,1,1,1,1,1,1], 'work_hours': {'start': 0, 'end': 24}},
            'retail': {'work_week': [1,1,1,1,1,1,1], 'work_hours': {'start': 8, 'end': 22}}
        }
        
        # Try to detect project type from content
        detected_type = 'office'  # default
        
        for project_type_key, indicators in {
            'construction': ['construction', 'building', 'site', 'foundation', 'structure'],
            'manufacturing': ['manufacturing', 'production', 'factory', 'assembly'],
            'it': ['software', 'development', 'it', 'technology', 'coding'],
            'healthcare': ['hospital', 'medical', 'healthcare', 'clinic'],
            'retail': ['retail', 'store', 'shop', 'sales']
        }.items():
            if any(indicator in content.lower() for indicator in indicators):
                detected_type = project_type_key
                break
        
        base_calendar = calendar_types.get(detected_type, calendar_types['office'])
        print(f"  🏢 Detected project type: {detected_type}")
        
        # Override with document analysis
        document_calendar = self.analyze_document_for_calendar(content)
        
        # Merge results (document analysis overrides type-based detection)
        if document_calendar['confidence'] in ['medium', 'high']:
            final_calendar = {**base_calendar, **document_calendar}
            final_calendar['detected_type'] = detected_type
            final_calendar['source'] = 'document_analysis'
        else:
            final_calendar = base_calendar
            final_calendar['detected_type'] = detected_type
            final_calendar['source'] = 'type_based'
            final_calendar['detected_patterns'] = []
        
        return final_calendar
