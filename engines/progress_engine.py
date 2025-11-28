class ProgressEngine:
    def __init__(self):
        self.progress_data = {}  # {task_id: progress_information}
        self.delay_analysis = {}
        self.recovery_plans = {}
        self.performance_trends = {}
    
    def record_progress(self, task_id, actual_start, actual_finish, percent_complete, current_day):
        """Record actual progress for a task"""
        self.progress_data[task_id] = {
            'actual_start': actual_start,
            'actual_finish': actual_finish,
            'percent_complete': percent_complete,
            'last_updated': current_day,
            'status': self._determine_status(percent_complete, actual_finish)
        }
        
        print(f"📊 Recorded progress for {task_id}: {percent_complete}% complete")
        return True
    
    def _determine_status(self, percent_complete, actual_finish):
        """Determine task status based on progress"""
        if percent_complete == 0:
            return "Not Started"
        elif percent_complete == 100:
            return "Completed"
        elif actual_finish is not None:
            return "Completed"
        else:
            return f"In Progress ({percent_complete}%)"
    
    def analyze_delays(self, task_id, baseline_schedule, current_day):
        """Analyze delays for a task compared to baseline"""
        if task_id not in self.progress_data:
            print(f"❌ No progress data for {task_id}")
            return None
        
        progress = self.progress_data[task_id]
        baseline = baseline_schedule.get(task_id, {})
        
        delay_analysis = {
            'task_id': task_id,
            'current_day': current_day,
            'analysis_date': current_day
        }
        
        # Start delay analysis
        planned_start = baseline.get('planned_start')
        actual_start = progress.get('actual_start')
        
        if planned_start is not None and actual_start is not None:
            start_delay = actual_start - planned_start
            delay_analysis['start_delay'] = start_delay
            delay_analysis['start_delay_status'] = self._get_delay_status(start_delay)
        else:
            delay_analysis['start_delay'] = None
            delay_analysis['start_delay_status'] = "No baseline data"
        
        # Finish delay analysis
        planned_finish = baseline.get('planned_finish')
        actual_finish = progress.get('actual_finish')
        percent_complete = progress.get('percent_complete', 0)
        
        if planned_finish is not None:
            if actual_finish is not None:
                # Task is completed
                finish_delay = actual_finish - planned_finish
                delay_analysis['finish_delay'] = finish_delay
                delay_analysis['finish_delay_status'] = self._get_delay_status(finish_delay)
                delay_analysis['completion_status'] = "Completed"
            else:
                # Task is in progress or not started
                expected_remaining = self._calculate_expected_remaining(baseline, progress, current_day)
                forecast_finish = current_day + expected_remaining
                forecast_delay = forecast_finish - planned_finish
                
                delay_analysis['forecast_finish'] = forecast_finish
                delay_analysis['forecast_delay'] = forecast_delay
                delay_analysis['forecast_delay_status'] = self._get_delay_status(forecast_delay)
                delay_analysis['expected_remaining_days'] = expected_remaining
                delay_analysis['completion_status'] = "In Progress"
        
        # Progress rate analysis (skip for milestones with zero duration)
        planned_duration = baseline.get('planned_duration', 1)
        if actual_start is not None and percent_complete > 0 and planned_duration > 0:
            elapsed_days = current_day - actual_start + 1
            planned_progress_rate = 100 / planned_duration
            actual_progress_rate = percent_complete / elapsed_days
            
            delay_analysis['planned_progress_rate'] = planned_progress_rate
            delay_analysis['actual_progress_rate'] = actual_progress_rate
            delay_analysis['progress_efficiency'] = actual_progress_rate / planned_progress_rate if planned_progress_rate > 0 else 0
        
        self.delay_analysis[task_id] = delay_analysis
        return delay_analysis
    
    def _get_delay_status(self, delay_days):
        """Get status description for delay"""
        if delay_days is None:
            return "No data"
        elif delay_days == 0:
            return "On Schedule"
        elif delay_days > 0:
            return f"Delayed by {delay_days} days"
        else:
            return f"Ahead by {abs(delay_days)} days"
    
    def _calculate_expected_remaining(self, baseline, progress, current_day):
        """Calculate expected remaining duration based on current progress rate"""
        percent_complete = progress.get('percent_complete', 0)
        actual_start = progress.get('actual_start', current_day)
        
        if percent_complete <= 0:
            return baseline.get('planned_duration', 1)
        
        elapsed_days = current_day - actual_start + 1
        progress_rate = percent_complete / elapsed_days
        
        if progress_rate > 0:
            remaining_percent = 100 - percent_complete
            expected_remaining = remaining_percent / progress_rate
            return max(1, int(round(expected_remaining)))
        else:
            return baseline.get('planned_duration', 1)
    
    def generate_recovery_plan(self, task_id, delay_analysis, available_float=0):
        """Generate recovery plan for a delayed task"""
        if not delay_analysis:
            return None
        
        recovery_plan = {
            'task_id': task_id,
            'current_delay': delay_analysis.get('forecast_delay') or delay_analysis.get('finish_delay', 0),
            'available_float': available_float,
            'recovery_strategies': [],
            'recommended_actions': []
        }
        
        current_delay = recovery_plan['current_delay']
        
        if current_delay <= 0:
            recovery_plan['recovery_needed'] = False
            recovery_plan['status'] = "No recovery needed - on or ahead of schedule"
            self.recovery_plans[task_id] = recovery_plan
            return recovery_plan
        
        recovery_plan['recovery_needed'] = True
        
        # Analyze recovery strategies based on delay severity
        if current_delay <= available_float:
            recovery_plan['recovery_strategies'].append("Use available float - no action required")
            recovery_plan['status'] = "Can absorb delay within available float"
        else:
            net_delay = current_delay - available_float
            recovery_plan['net_delay'] = net_delay
            
            # Recovery strategies
            if net_delay <= 5:
                recovery_plan['recovery_strategies'].append("Accelerate work - increase productivity")
                recovery_plan['recovery_strategies'].append("Add overtime (limited)")
                recovery_plan['recommended_actions'].append(f"Increase daily progress to recover {net_delay} days")
                recovery_plan['recovery_confidence'] = "High"
                
            elif net_delay <= 10:
                recovery_plan['recovery_strategies'].append("Add overtime and weekend work")
                recovery_plan['recovery_strategies'].append("Increase resource allocation")
                recovery_plan['recommended_actions'].append(f"Implement accelerated work plan for {net_delay} days recovery")
                recovery_plan['recovery_confidence'] = "Medium"
                
            else:
                recovery_plan['recovery_strategies'].append("Crash critical path - add significant resources")
                recovery_plan['recovery_strategies'].append("Fast-track overlapping activities")
                recovery_plan['recovery_strategies'].append("Consider scope reduction")
                recovery_plan['recommended_actions'].append(f"Major recovery effort needed for {net_delay} days delay")
                recovery_plan['recovery_confidence'] = "Low"
            
            recovery_plan['status'] = f"Recovery plan needed for {net_delay} days net delay"
        
        self.recovery_plans[task_id] = recovery_plan
        return recovery_plan
    
    def calculate_remaining_duration(self, task_id, baseline_duration, percent_complete):
        """Calculate remaining duration for a task"""
        if percent_complete >= 100:
            return 0
        
        if percent_complete <= 0:
            return baseline_duration
        
        # Simple linear calculation
        remaining_percent = 100 - percent_complete
        elapsed_equivalent = baseline_duration * (percent_complete / 100.0)
        
        if elapsed_equivalent > 0:
            progress_rate = percent_complete / elapsed_equivalent
            remaining_duration = remaining_percent / progress_rate
        else:
            remaining_duration = baseline_duration
        
        return max(0, int(round(remaining_duration)))
    
    def track_performance_trend(self, task_id, metric_name, value, period):
        """Track performance trends over time"""
        if task_id not in self.performance_trends:
            self.performance_trends[task_id] = {}
        
        if metric_name not in self.performance_trends[task_id]:
            self.performance_trends[task_id][metric_name] = []
        
        self.performance_trends[task_id][metric_name].append({
            'period': period,
            'value': value,
            'timestamp': period
        })
    
    def get_performance_trend(self, task_id, metric_name):
        """Get performance trend for a specific metric"""
        if (task_id in self.performance_trends and 
            metric_name in self.performance_trends[task_id]):
            return self.performance_trends[task_id][metric_name]
        return []
    
    def update_progress(self, task_id, percentage):
        """Maintain backward compatibility"""
        self.record_progress(task_id, None, None, percentage, 0)
        return True
    
    def get_overall_progress(self):
        """Calculate overall project progress"""
        if not self.progress_data:
            return 0
        
        total_progress = sum(data['percent_complete'] for data in self.progress_data.values())
        return total_progress / len(self.progress_data)
    
    def print_progress_report(self, task_ids, baseline_schedule, current_day):
        """Print comprehensive progress and delay report"""
        print("\n📈 PROGRESS AND DELAY ANALYSIS REPORT")
        print("=" * 70)
        
        print(f"\n📊 OVERALL PROGRESS STATUS (Day {current_day}):")
        overall_progress = self.get_overall_progress()
        completed_tasks = sum(1 for task_id in task_ids 
                            if task_id in self.progress_data 
                            and self.progress_data[task_id]['percent_complete'] == 100)
        
        print(f"Average Progress: {overall_progress:.1f}%")
        print(f"Completed Tasks: {completed_tasks}/{len(task_ids)}")
        
        print(f"\n🔍 DELAY ANALYSIS:")
        delayed_tasks = 0
        ahead_tasks = 0
        on_schedule_tasks = 0
        
        for task_id in task_ids:
            delay_info = self.analyze_delays(task_id, baseline_schedule, current_day)
            if delay_info:
                delay = delay_info.get('forecast_delay') or delay_info.get('finish_delay')
                if delay is not None:
                    if delay > 0:
                        delayed_tasks += 1
                    elif delay < 0:
                        ahead_tasks += 1
                    else:
                        on_schedule_tasks += 1
        
        print(f"Delayed Tasks: {delayed_tasks}")
        print(f"Ahead of Schedule: {ahead_tasks}")
        print(f"On Schedule: {on_schedule_tasks}")
        
        print(f"\n📋 TASK-LEVEL PROGRESS DETAILS:")
        for task_id in task_ids:
            if task_id in self.progress_data:
                progress = self.progress_data[task_id]
                delay_info = self.delay_analysis.get(task_id, {})
                
                status_icon = "✅" if progress['percent_complete'] == 100 else "🟡" if progress['percent_complete'] > 0 else "🔴"
                print(f"\n{status_icon} {task_id}: {progress['status']}")
                print(f"   Progress: {progress['percent_complete']}%")
                
                if delay_info:
                    delay_status = delay_info.get('forecast_delay_status') or delay_info.get('finish_delay_status', 'No delay data')
                    print(f"   Schedule: {delay_status}")
                    
                    # Show recovery plan if needed
                    if task_id in self.recovery_plans:
                        recovery = self.recovery_plans[task_id]
                        if recovery.get('recovery_needed'):
                            print(f"   🚨 RECOVERY: {recovery['status']}")
                            for action in recovery.get('recommended_actions', []):
                                print(f"      - {action}")
