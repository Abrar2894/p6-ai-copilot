from engines.calendar_engine import CalendarEngine
import datetime

def main():
    print('=== TESTING ENHANCED CALENDAR ENGINE ===')
    calendar_engine = CalendarEngine()

    # Create a special calendar for construction work
    calendar_engine.create_calendar(
        'Construction', 
        work_week=[1, 1, 1, 1, 1, 1, 0],  # Mon-Sat working
        work_hours={'start': 7, 'end': 18}  # 7 AM to 6 PM
    )

    # Add holidays and exceptions
    today = datetime.date.today()
    next_week = today + datetime.timedelta(days=7)

    calendar_engine.add_exception('Standard', today, 'non_working', 'Testing Holiday')
    calendar_engine.add_exception('Construction', next_week, 'non_working', 'Site Safety Inspection')
    calendar_engine.add_exception('Construction', today + datetime.timedelta(days=1), 'working', 'Weekend Overtime')

    print('\n📅 Testing Working Days:')
    test_dates = [today, today + datetime.timedelta(days=1), today + datetime.timedelta(days=2)]
    for date in test_dates:
        standard_working = calendar_engine.is_working_day('Standard', date)
        construction_working = calendar_engine.is_working_day('Construction', date)
        print(f'{date}: Standard={standard_working}, Construction={construction_working}')

    print('\n📈 Testing Date Calculations:')
    start_date = today
    duration = 5
    finish_standard = calendar_engine.calculate_finish_date('Standard', start_date, duration)
    finish_construction = calendar_engine.calculate_finish_date('Construction', start_date, duration)

    print(f'Standard Calendar: Start={start_date}, Duration={duration} days → Finish={finish_standard}')
    print(f'Construction Calendar: Start={start_date}, Duration={duration} days → Finish={finish_construction}')

    print('\n🔗 Assigning Calendars to Activities:')
    calendar_engine.assign_calendar_to_activity(None, 'A202', 'Construction')
    calendar_engine.assign_calendar_to_activity(None, 'A101', 'Standard')

    print('\n📊 Calendar Information:')
    standard_info = calendar_engine.get_calendar_info('Standard')
    construction_info = calendar_engine.get_calendar_info('Construction')
    print(f'Standard: {standard_info["working_days_per_week"]} working days/week')
    print(f'Construction: {construction_info["working_days_per_week"]} working days/week')

    calendar_engine.print_calendar_report()

if __name__ == "__main__":
    main()
