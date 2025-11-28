from engines.progress_engine import ProgressEngine

def main():
    print('=== TESTING PROGRESS ENGINE ===')
    progress_engine = ProgressEngine()
    
    # Baseline schedule (from CPM engine)
    baseline_schedule = {
        'A101': {'planned_start': 0, 'planned_finish': 9, 'planned_duration': 10},
        'A202': {'planned_start': 10, 'planned_finish': 29, 'planned_duration': 20},
        'A102': {'planned_start': 10, 'planned_finish': 10, 'planned_duration': 0}
    }
    
    current_day = 15
    
    print(f'\n📅 CURRENT PROJECT DAY: {current_day}')
    
    # Record actual progress
    print('\n📊 RECORDING ACTUAL PROGRESS:')
    progress_engine.record_progress('A101', 0, 12, 100, current_day)    # Completed but delayed finish
    progress_engine.record_progress('A202', 8, None, 60, current_day)   # Started early, 60% complete
    progress_engine.record_progress('A102', 10, 10, 100, current_day)   # Milestone completed on time
    
    print('\n🔍 ANALYZING DELAYS:')
    for task_id in ['A101', 'A202', 'A102']:
        delay_analysis = progress_engine.analyze_delays(task_id, baseline_schedule, current_day)
        if delay_analysis:
            print(f'\n{task_id} Delay Analysis:')
            for key, value in delay_analysis.items():
                if key not in ['task_id', 'analysis_date']:
                    print(f'  {key}: {value}')
    
    print('\n🔄 GENERATING RECOVERY PLANS:')
    # Simulate available float from CPM
    available_float = {'A101': 0, 'A202': 5, 'A102': 0}
    
    for task_id in ['A101', 'A202']:
        delay_info = progress_engine.delay_analysis.get(task_id)
        if delay_info:
            recovery_plan = progress_engine.generate_recovery_plan(task_id, delay_info, available_float.get(task_id, 0))
            if recovery_plan and recovery_plan.get('recovery_needed'):
                print(f'\n🚨 Recovery Plan for {task_id}:')
                print(f'   Current Delay: {recovery_plan["current_delay"]} days')
                print(f'   Available Float: {recovery_plan["available_float"]} days')
                print(f'   Status: {recovery_plan["status"]}')
                for strategy in recovery_plan['recovery_strategies']:
                    print(f'   Strategy: {strategy}')
    
    print('\n📈 CALCULATING REMAINING DURATIONS:')
    for task_id in ['A101', 'A202', 'A102']:
        if task_id in progress_engine.progress_data:
            progress = progress_engine.progress_data[task_id]
            baseline_duration = baseline_schedule[task_id]['planned_duration']
            remaining = progress_engine.calculate_remaining_duration(task_id, baseline_duration, progress['percent_complete'])
            print(f'{task_id}: {progress["percent_complete"]}% complete, {remaining} days remaining')
    
    print('\n📋 COMPREHENSIVE PROGRESS REPORT:')
    progress_engine.print_progress_report(['A101', 'A202', 'A102'], baseline_schedule, current_day)

if __name__ == "__main__":
    main()
