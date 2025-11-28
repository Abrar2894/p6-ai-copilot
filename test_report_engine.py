from engines.report_engine import ReportEngine

def main():
    print('=== TESTING REPORT ENGINE ===')
    report_engine = ReportEngine()
    
    # Sample data for reports
    tasks_schedule = {
        'A100': {'early_start': 0, 'early_finish': 0, 'is_critical': False},
        'A101': {'early_start': 0, 'early_finish': 9, 'is_critical': True},
        'A102': {'early_start': 10, 'early_finish': 10, 'is_critical': True},
        'A201': {'early_start': 10, 'early_finish': 10, 'is_critical': False},
        'A202': {'early_start': 10, 'early_finish': 29, 'is_critical': True}
    }
    
    resource_usage = {
        0: {'LAB1': 3, 'ENG1': 1},
        5: {'LAB1': 9, 'ENG1': 2, 'CRANE1': 1},
        10: {'LAB1': 6, 'ENG1': 1, 'CRANE1': 1},
        15: {'LAB1': 6, 'ENG1': 1, 'CRANE1': 1, 'TRUCK1': 2},
        20: {'LAB1': 6, 'ENG1': 1, 'CRANE1': 1}
    }
    
    resources = {
        'ENG1': {'type': 'Labour', 'name': 'Engineer'},
        'LAB1': {'type': 'Labour', 'name': 'Labor'},
        'CRANE1': {'type': 'Equipment', 'name': 'Crane'},
        'TRUCK1': {'type': 'Equipment', 'name': 'Truck'}
    }
    
    cost_data = {
        'cumulative_planned': {0: 0, 5: 25000, 10: 50000, 15: 100000, 20: 150000, 25: 175000, 30: 200000},
        'cumulative_actual': {0: 0, 5: 20000, 10: 45000, 15: 85000, 20: 120000, 25: 140000, 30: 160000}
    }
    
    progress_data = {0: 0, 5: 15, 10: 35, 15: 60, 20: 80, 25: 90, 30: 100}
    
    critical_path = ['A101', 'A102', 'A202']
    
    project_data = {
        'duration': 30,
        'total_tasks': 5,
        'completed_tasks': 2,
        'overall_progress': 65.0,
        'cpi': 1.16,
        'cost_variance': 15000,
        'spi': 1.91,
        'schedule_variance': 25000,
        'resource_utilization': 85.5,
        'delayed_tasks': 1,
        'milestones': [
            {'name': 'Design Complete', 'completed': True},
            {'name': 'Construction Start', 'completed': True},
            {'name': 'Project Complete', 'completed': False}
        ]
    }
    
    delay_analysis = {
        'A101': {'completion_status': 'Completed', 'finish_delay': 3},
        'A202': {'completion_status': 'In Progress', 'forecast_delay': -9},
        'A102': {'completion_status': 'Completed', 'finish_delay': 0}
    }
    
    print('\n📊 GENERATING VARIOUS REPORTS:')
    
    print('\n1. GANTT CHART:')
    report_engine.generate_ascii_gantt(tasks_schedule, current_day=15, project_duration=30)
    
    print('\n2. MANPOWER HISTOGRAM:')
    report_engine.generate_manpower_histogram(resource_usage, resources, project_duration=30)
    
    print('\n3. COST S-CURVE:')
    report_engine.generate_cost_s_curve(cost_data, project_duration=30)
    
    print('\n4. PROGRESS S-CURVE:')
    report_engine.generate_progress_s_curve(progress_data, project_duration=30)
    
    print('\n5. CRITICAL PATH REPORT:')
    report_engine.generate_critical_path_report(critical_path, tasks_schedule)
    
    print('\n6. PROJECT DASHBOARD:')
    report_engine.generate_dashboard(project_data)
    
    print('\n7. DELAY REPORT:')
    report_engine.generate_delay_report(delay_analysis)
    
    print('\n✅ ALL REPORTS GENERATED SUCCESSFULLY!')

if __name__ == "__main__":
    main()
