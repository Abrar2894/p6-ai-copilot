class ReportEngine:
    def __init__(self):
        self.reports = {}
        self.chart_data = {}
    
    def generate_ascii_gantt(self, tasks_schedule, current_day, project_duration=50):
        """Generate ASCII Gantt chart"""
        print("\n📅 ASCII GANTT CHART")
        print("=" * 80)
        
        # Header with day numbers
        header = "Task ID    "
        for day in range(0, min(project_duration + 1, 61), 5):
            header += f"{day:>4}"
        print(header)
        print("-" * 80)
        
        for task_id, schedule in tasks_schedule.items():
            if 'early_start' not in schedule:
                continue
                
            early_start = schedule['early_start']
            early_finish = schedule['early_finish']
            is_critical = schedule.get('is_critical', False)
            
            # Task row
            row = f"{task_id:10} "
            
            for day in range(0, min(project_duration + 1, 61)):
                if day % 5 == 0:
                    if early_start <= day <= early_finish:
                        if is_critical:
                            row += "🚩 "  # Critical task
                        else:
                            row += "██ "  # Normal task
                    elif day == current_day:
                        row += "│▶ "  # Current day marker
                    else:
                        row += "── "  # Empty
            print(row)
        
        print("\nLegend: 🚩 = Critical Path, ██ = Task, │▶ = Today")
        return True
    
    def generate_manpower_histogram(self, resource_usage, resources, project_duration=30):
        """Generate manpower histogram"""
        print("\n👥 MANPOWER HISTOGRAM")
        print("=" * 60)
        
        # Filter labor resources
        labor_resources = {rid: r for rid, r in resources.items() 
                          if r.get('type') == 'Labour'}
        
        if not labor_resources:
            print("No labor resources found")
            return
        
        max_usage = 0
        for day in range(project_duration + 1):
            if day in resource_usage:
                day_usage = sum(resource_usage[day].get(rid, 0) 
                               for rid in labor_resources.keys())
                max_usage = max(max_usage, day_usage)
        
        # Generate histogram
        print(f"\nMax Daily Manpower: {max_usage} units")
        print("\nDaily Usage:")
        for day in range(0, min(project_duration + 1, 31), 5):
            if day in resource_usage:
                usage = sum(resource_usage[day].get(rid, 0) 
                           for rid in labor_resources.keys())
                bar = "█" * int((usage / max_usage) * 20) if max_usage > 0 else ""
                print(f"Day {day:3}: {usage:3} units {bar}")
    
    def generate_cost_s_curve(self, cost_data, project_duration=30):
        """Generate cost S-curve"""
        print("\n💰 COST S-CURVE ANALYSIS")
        print("=" * 60)
        
        if 'cumulative_planned' not in cost_data or 'cumulative_actual' not in cost_data:
            print("No cost data available for S-curve")
            return
        
        planned = cost_data['cumulative_planned']
        actual = cost_data['cumulative_actual']
        
        max_cost = max(list(planned.values()) + list(actual.values())) if planned and actual else 100000
        
        print(f"\n{'Day':>4} {'Planned':>10} {'Actual':>10} {'Variance':>10} {'Chart':<20}")
        print("-" * 60)
        
        for day in range(0, min(project_duration + 1, 61), 5):
            p = planned.get(day, 0)
            a = actual.get(day, 0)
            v = a - p
            
            # Create ASCII bar
            planned_bar = "█" * int((p / max_cost) * 15) if max_cost > 0 else ""
            actual_bar = "│" * int((a / max_cost) * 15) if max_cost > 0 else ""
            
            variance_indicator = "🟢" if v <= 0 else "🔴"
            
            print(f"{day:4} ${p:>9,.0f} ${a:>9,.0f} ${v:>9,.0f} {variance_indicator} P:{planned_bar} A:{actual_bar}")
    
    def generate_progress_s_curve(self, progress_data, project_duration=30):
        """Generate progress S-curve"""
        print("\n📈 PROGRESS S-CURVE")
        print("=" * 60)
        
        if not progress_data:
            print("No progress data available")
            return
        
        print(f"\n{'Day':>4} {'Progress':>8} {'Chart':<30}")
        print("-" * 60)
        
        # Simulate progress data if not provided
        for day in range(0, min(project_duration + 1, 61), 5):
            progress = progress_data.get(day, min(100, (day / project_duration) * 100))
            bar = "█" * int(progress / 3.33)  # Scale to 30 characters for 100%
            print(f"{day:4} {progress:>7.1f}% [{bar:<30}]")
    
    def generate_critical_path_report(self, critical_path, schedule_data):
        """Generate critical path report"""
        print("\n🛣️ CRITICAL PATH REPORT")
        print("=" * 60)
        
        if not critical_path:
            print("No critical path identified")
            return
        
        print(f"\nCritical Path: {' → '.join(critical_path)}")
        print(f"\n{'Task':<10} {'Early Start':<12} {'Early Finish':<12} {'Float':<8} {'Status':<10}")
        print("-" * 60)
        
        total_duration = 0
        for task in critical_path:
            if task in schedule_data:
                es = schedule_data[task].get('early_start', 0)
                ef = schedule_data[task].get('early_finish', 0)
                float_val = schedule_data[task].get('total_float', 0)
                status = "CRITICAL" if float_val == 0 else "NON-CRITICAL"
                
                print(f"{task:<10} {es:<12} {ef:<12} {float_val:<8} {status:<10}")
                
                if ef > total_duration:
                    total_duration = ef
        
        print(f"\nTotal Critical Path Duration: {total_duration} days")
    
    def generate_dashboard(self, project_data):
        """Generate project dashboard"""
        print("\n📊 PROJECT DASHBOARD")
        print("=" * 70)
        
        # Overall project status
        print(f"\n🏢 PROJECT OVERVIEW:")
        print(f"   Project Duration: {project_data.get('duration', 'N/A')} days")
        print(f"   Total Tasks: {project_data.get('total_tasks', 0)}")
        print(f"   Completed Tasks: {project_data.get('completed_tasks', 0)}")
        print(f"   Overall Progress: {project_data.get('overall_progress', 0):.1f}%")
        
        # Cost performance
        print(f"\n💰 COST PERFORMANCE:")
        cpi = project_data.get('cpi', 1)
        cv = project_data.get('cost_variance', 0)
        cost_status = "🟢 UNDER BUDGET" if cpi > 1 else "🔴 OVER BUDGET" if cpi < 1 else "🟡 ON BUDGET"
        print(f"   CPI: {cpi:.2f} ({cost_status})")
        print(f"   Cost Variance: ${cv:,.2f}")
        
        # Schedule performance
        print(f"\n📅 SCHEDULE PERFORMANCE:")
        spi = project_data.get('spi', 1)
        sv = project_data.get('schedule_variance', 0)
        schedule_status = "🟢 AHEAD" if spi > 1 else "🔴 BEHIND" if spi < 1 else "🟡 ON SCHEDULE"
        print(f"   SPI: {spi:.2f} ({schedule_status})")
        print(f"   Schedule Variance: ${sv:,.2f}")
        
        # Resource utilization
        print(f"\n🔧 RESOURCE UTILIZATION:")
        utilization = project_data.get('resource_utilization', 0)
        util_status = "🟢 OPTIMAL" if 70 <= utilization <= 90 else "🔴 LOW" if utilization < 70 else "🔴 HIGH"
        print(f"   Average Utilization: {utilization:.1f}% ({util_status})")
        
        # Risk indicators
        print(f"\n⚠️  RISK INDICATORS:")
        delayed_tasks = project_data.get('delayed_tasks', 0)
        total_tasks = project_data.get('total_tasks', 1)
        delay_percent = (delayed_tasks / total_tasks) * 100
        
        if delay_percent == 0:
            risk_status = "🟢 LOW RISK"
        elif delay_percent <= 20:
            risk_status = "🟡 MODERATE RISK"
        else:
            risk_status = "🔴 HIGH RISK"
        
        print(f"   Delayed Tasks: {delayed_tasks}/{total_tasks} ({delay_percent:.1f}%) - {risk_status}")
        
        # Key milestones
        print(f"\n🎯 KEY MILESTONES:")
        milestones = project_data.get('milestones', [])
        for milestone in milestones[:3]:  # Show first 3
            status = "✅ COMPLETED" if milestone.get('completed') else "⏳ PENDING"
            print(f"   {milestone.get('name', 'Unknown')}: {status}")
    
    def generate_delay_report(self, delay_analysis):
        """Generate delay analysis report"""
        print("\n🚨 DELAY ANALYSIS REPORT")
        print("=" * 70)
        
        if not delay_analysis:
            print("No delay data available")
            return
        
        total_delays = 0
        total_recovery_days = 0
        
        print(f"\n{'Task':<10} {'Status':<15} {'Delay':<10} {'Impact':<15} {'Recovery':<15}")
        print("-" * 70)
        
        for task_id, analysis in delay_analysis.items():
            delay = analysis.get('forecast_delay') or analysis.get('finish_delay', 0)
            status = analysis.get('completion_status', 'Unknown')
            
            if delay > 0:
                impact = "CRITICAL" if delay > 10 else "MODERATE" if delay > 5 else "MINOR"
                recovery = "ACCELERATE" if delay <= 5 else "CRASH" if delay <= 10 else "MAJOR EFFORT"
                total_delays += 1
                total_recovery_days += delay
                
                print(f"{task_id:<10} {status:<15} {delay:<10} {impact:<15} {recovery:<15}")
            elif delay < 0:
                print(f"{task_id:<10} {status:<15} {f'Ahead {abs(delay)}':<10} {'POSITIVE':<15} {'NONE':<15}")
            else:
                print(f"{task_id:<10} {status:<15} {'On Time':<10} {'NONE':<15} {'NONE':<15}")
        
        if total_delays > 0:
            print(f"\n📊 DELAY SUMMARY:")
            print(f"   Total Delayed Tasks: {total_delays}")
            print(f"   Total Recovery Days Needed: {total_recovery_days}")
            print(f"   Average Delay: {total_recovery_days/total_delays:.1f} days per task")
    
    def export_report(self, report, format_type):
        """Export report in specified format"""
        print(f"✅ Exporting report in {format_type} format")
        # In a real implementation, this would generate files
        return True
    
    def generate_report(self, report_type, data):
        """Generate various report types"""
        report_methods = {
            'gantt': self.generate_ascii_gantt,
            'manpower': self.generate_manpower_histogram,
            'cost_curve': self.generate_cost_s_curve,
            'progress_curve': self.generate_progress_s_curve,
            'critical_path': self.generate_critical_path_report,
            'dashboard': self.generate_dashboard,
            'delay': self.generate_delay_report
        }
        
        if report_type in report_methods:
            return report_methods[report_type](**data)
        else:
            print(f"❌ Unknown report type: {report_type}")
            return False
