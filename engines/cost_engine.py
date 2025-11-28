class CostEngine:
    def __init__(self):
        self.cost_data = {}  # {task_id: cost_information}
        self.baseline_costs = {}
        self.actual_costs = {}
        self.earned_value_data = {}
        self.cost_forecasts = {}
        self.cash_flow = {}
    
    def set_baseline_budget(self, task_id, planned_budget, planned_duration, planned_start=0):
        """Set baseline budget for a task"""
        self.baseline_costs[task_id] = {
            'planned_budget': planned_budget,
            'planned_duration': planned_duration,
            'planned_start': planned_start,
            'planned_finish': planned_start + planned_duration - 1 if planned_duration > 0 else planned_start,
            'budget_at_completion': planned_budget
        }
        
        # Initialize actual costs if not exists
        if task_id not in self.actual_costs:
            self.actual_costs[task_id] = {
                'actual_cost': 0,
                'actual_duration': 0,
                'actual_start': None,
                'actual_finish': None
            }
        
        print(f"✅ Set baseline budget for {task_id}: ${planned_budget:,.2f} over {planned_duration} days")
        return True
    
    def record_actual_cost(self, task_id, cost_amount, period_day=None):
        """Record actual cost for a task"""
        if task_id not in self.actual_costs:
            self.actual_costs[task_id] = {
                'actual_cost': 0,
                'actual_duration': 0,
                'actual_start': None,
                'actual_finish': None
            }
        
        self.actual_costs[task_id]['actual_cost'] += cost_amount
        
        # Update period if provided
        if period_day is not None:
            if period_day not in self.cash_flow:
                self.cash_flow[period_day] = 0
            self.cash_flow[period_day] += cost_amount
        
        print(f"💰 Recorded actual cost for {task_id}: ${cost_amount:,.2f}")
        return True
    
    def update_task_progress(self, task_id, percent_complete, current_day):
        """Update task progress for earned value calculation"""
        if task_id not in self.baseline_costs:
            print(f"❌ No baseline budget set for {task_id}")
            return False
        
        baseline = self.baseline_costs[task_id]
        
        # Calculate Earned Value metrics
        planned_value = self._calculate_planned_value(task_id, current_day)
        earned_value = baseline['planned_budget'] * (percent_complete / 100.0)
        actual_cost = self.actual_costs[task_id]['actual_cost']
        
        # Calculate performance indices
        cost_performance_index = earned_value / actual_cost if actual_cost > 0 else 0
        schedule_performance_index = earned_value / planned_value if planned_value > 0 else 0
        
        # Calculate variances
        cost_variance = earned_value - actual_cost
        schedule_variance = earned_value - planned_value
        
        # Store earned value data
        self.earned_value_data[task_id] = {
            'current_day': current_day,
            'percent_complete': percent_complete,
            'planned_value': planned_value,
            'earned_value': earned_value,
            'actual_cost': actual_cost,
            'cost_performance_index': cost_performance_index,
            'schedule_performance_index': schedule_performance_index,
            'cost_variance': cost_variance,
            'schedule_variance': schedule_variance,
            'budget_at_completion': baseline['budget_at_completion']
        }
        
        # Update forecasts
        self._update_forecasts(task_id)
        
        print(f"📈 Updated EVM for {task_id}: {percent_complete}% complete, EV=${earned_value:,.2f}, AC=${actual_cost:,.2f}, PV=${planned_value:,.2f}")
        return True
    
    def _calculate_planned_value(self, task_id, current_day):
        """Calculate Planned Value (PV) for a task at current day"""
        if task_id not in self.baseline_costs:
            return 0
        
        baseline = self.baseline_costs[task_id]
        planned_start = baseline['planned_start']
        planned_duration = baseline['planned_duration']
        total_budget = baseline['planned_budget']
        
        # If task has zero duration (milestone), PV is 0 until completion, then full budget
        if planned_duration == 0:
            if current_day >= planned_start:
                return total_budget  # Milestone achieved
            else:
                return 0
        
        # If task hasn't started yet
        if current_day < planned_start:
            return 0
        
        # If task is completed
        if current_day >= planned_start + planned_duration:
            return total_budget
        
        # Calculate PV based on linear distribution (simplified)
        elapsed_duration = current_day - planned_start + 1
        planned_percent = min(100, (elapsed_duration / planned_duration) * 100)
        
        return total_budget * (planned_percent / 100.0)
    
    def _update_forecasts(self, task_id):
        """Update cost and schedule forecasts"""
        if task_id not in self.earned_value_data:
            return
        
        ev_data = self.earned_value_data[task_id]
        baseline = self.baseline_costs[task_id]
        
        bac = baseline['budget_at_completion']
        ac = ev_data['actual_cost']
        ev = ev_data['earned_value']
        cpi = ev_data['cost_performance_index']
        spi = ev_data['schedule_performance_index']
        
        # Estimate at Completion (EAC) - various methods
        eac_methods = {}
        
        # Method 1: EAC = BAC / CPI
        eac_methods['bac_cpi'] = bac / cpi if cpi > 0 else bac
        
        # Method 2: EAC = AC + (BAC - EV)
        eac_methods['ac_remaining'] = ac + (bac - ev)
        
        # Method 3: EAC = AC + (BAC - EV) / CPI
        eac_methods['ac_remaining_cpi'] = ac + ((bac - ev) / cpi) if cpi > 0 else ac + (bac - ev)
        
        # Use most likely method (Method 3)
        estimate_at_completion = eac_methods['ac_remaining_cpi']
        
        # Estimate to Complete (ETC)
        estimate_to_complete = estimate_at_completion - ac
        
        # Variance at Completion (VAC)
        variance_at_completion = bac - estimate_at_completion
        
        # To Complete Performance Index (TCPI)
        tcpi_bac = (bac - ev) / (bac - ac) if (bac - ac) > 0 else 0
        tcpi_eac = (bac - ev) / (estimate_at_completion - ac) if (estimate_at_completion - ac) > 0 else 0
        
        self.cost_forecasts[task_id] = {
            'estimate_at_completion': estimate_at_completion,
            'estimate_to_complete': estimate_to_complete,
            'variance_at_completion': variance_at_completion,
            'to_complete_performance_index_bac': tcpi_bac,
            'to_complete_performance_index_eac': tcpi_eac,
            'forecast_methods': eac_methods
        }
    
    def calculate_project_evm(self, task_ids):
        """Calculate aggregate EVM for the entire project"""
        total_bac = 0
        total_pv = 0
        total_ev = 0
        total_ac = 0
        
        for task_id in task_ids:
            if task_id in self.baseline_costs:
                total_bac += self.baseline_costs[task_id]['budget_at_completion']
            
            if task_id in self.earned_value_data:
                ev_data = self.earned_value_data[task_id]
                total_pv += ev_data['planned_value']
                total_ev += ev_data['earned_value']
                total_ac += ev_data['actual_cost']
        
        # Calculate aggregate indices
        project_cpi = total_ev / total_ac if total_ac > 0 else 0
        project_spi = total_ev / total_pv if total_pv > 0 else 0
        project_cv = total_ev - total_ac
        project_sv = total_ev - total_pv
        
        # Project forecasts
        project_eac = total_bac / project_cpi if project_cpi > 0 else total_bac
        project_vac = total_bac - project_eac
        project_etc = project_eac - total_ac
        
        return {
            'budget_at_completion': total_bac,
            'planned_value': total_pv,
            'earned_value': total_ev,
            'actual_cost': total_ac,
            'cost_performance_index': project_cpi,
            'schedule_performance_index': project_spi,
            'cost_variance': project_cv,
            'schedule_variance': project_sv,
            'estimate_at_completion': project_eac,
            'variance_at_completion': project_vac,
            'estimate_to_complete': project_etc
        }
    
    def generate_cash_flow_report(self, project_duration):
        """Generate cash flow analysis"""
        planned_cash_flow = {}
        actual_cash_flow = {}
        
        # Calculate planned cash flow (linear distribution)
        for task_id, baseline in self.baseline_costs.items():
            # Skip tasks with zero duration (milestones) or zero budget
            if baseline['planned_duration'] == 0 or baseline['planned_budget'] == 0:
                continue
                
            daily_planned = baseline['planned_budget'] / baseline['planned_duration']
            for day in range(baseline['planned_start'], baseline['planned_finish'] + 1):
                if day <= project_duration:
                    if day not in planned_cash_flow:
                        planned_cash_flow[day] = 0
                    planned_cash_flow[day] += daily_planned
        
        # Actual cash flow (from recorded costs)
        actual_cash_flow = self.cash_flow.copy()
        
        # Fill in zeros for days without actual costs
        for day in range(project_duration + 1):
            if day not in actual_cash_flow:
                actual_cash_flow[day] = 0
        
        return {
            'planned_cash_flow': planned_cash_flow,
            'actual_cash_flow': actual_cash_flow,
            'cumulative_planned': self._calculate_cumulative(planned_cash_flow),
            'cumulative_actual': self._calculate_cumulative(actual_cash_flow)
        }
    
    def _calculate_cumulative(self, cash_flow):
        """Calculate cumulative cash flow"""
        cumulative = {}
        running_total = 0
        
        for day in sorted(cash_flow.keys()):
            running_total += cash_flow[day]
            cumulative[day] = running_total
        
        return cumulative
    
    def track_cost(self, task_id, cost):
        """Maintain backward compatibility with existing method"""
        self.record_actual_cost(task_id, cost)
        return True
    
    def calculate_total_cost(self):
        """Calculate total actual cost across all tasks"""
        total = sum(data['actual_cost'] for data in self.actual_costs.values())
        return total
    
    def print_cost_report(self, task_ids, project_duration):
        """Print comprehensive cost performance report"""
        print("\n💰 COST PERFORMANCE REPORT")
        print("=" * 70)
        
        # Project-level EVM
        project_evm = self.calculate_project_evm(task_ids)
        
        print(f"\n🏢 PROJECT LEVEL EARNED VALUE MANAGEMENT:")
        print(f"Budget at Completion (BAC): ${project_evm['budget_at_completion']:,.2f}")
        print(f"Planned Value (PV): ${project_evm['planned_value']:,.2f}")
        print(f"Earned Value (EV): ${project_evm['earned_value']:,.2f}")
        print(f"Actual Cost (AC): ${project_evm['actual_cost']:,.2f}")
        print(f"Cost Performance Index (CPI): {project_evm['cost_performance_index']:.2f}")
        print(f"Schedule Performance Index (SPI): {project_evm['schedule_performance_index']:.2f}")
        print(f"Cost Variance (CV): ${project_evm['cost_variance']:,.2f}")
        print(f"Schedule Variance (SV): ${project_evm['schedule_variance']:,.2f}")
        
        # Performance interpretation
        cpi_status = "🔴 OVER BUDGET" if project_evm['cost_performance_index'] < 1 else "🟢 ON BUDGET" if project_evm['cost_performance_index'] == 1 else "🟢 UNDER BUDGET"
        spi_status = "🔴 BEHIND SCHEDULE" if project_evm['schedule_performance_index'] < 1 else "🟢 ON SCHEDULE" if project_evm['schedule_performance_index'] == 1 else "🟢 AHEAD OF SCHEDULE"
        
        print(f"\n📊 PERFORMANCE SUMMARY:")
        print(f"Cost Performance: {cpi_status} (CPI: {project_evm['cost_performance_index']:.2f})")
        print(f"Schedule Performance: {spi_status} (SPI: {project_evm['schedule_performance_index']:.2f})")
        
        # Forecasts
        print(f"\n🔮 COST FORECASTS:")
        print(f"Estimate at Completion (EAC): ${project_evm['estimate_at_completion']:,.2f}")
        print(f"Estimate to Complete (ETC): ${project_evm['estimate_to_complete']:,.2f}")
        print(f"Variance at Completion (VAC): ${project_evm['variance_at_completion']:,.2f}")
        
        # Task-level details
        print(f"\n📋 TASK-LEVEL COST PERFORMANCE:")
        for task_id in task_ids:
            if task_id in self.earned_value_data:
                ev_data = self.earned_value_data[task_id]
                forecast = self.cost_forecasts.get(task_id, {})
                
                print(f"\n{task_id}:")
                print(f"  Progress: {ev_data['percent_complete']}% | EV: ${ev_data['earned_value']:,.2f} | AC: ${ev_data['actual_cost']:,.2f}")
                print(f"  CPI: {ev_data['cost_performance_index']:.2f} | SPI: {ev_data['schedule_performance_index']:.2f}")
                if forecast:
                    print(f"  EAC: ${forecast.get('estimate_at_completion', 0):,.2f} | ETC: ${forecast.get('estimate_to_complete', 0):,.2f}")
        
        # Cash flow analysis
        print(f"\n💵 CASH FLOW ANALYSIS:")
        cash_flow_data = self.generate_cash_flow_report(project_duration)
        cumulative_planned = cash_flow_data['cumulative_planned']
        cumulative_actual = cash_flow_data['cumulative_actual']
        
        if cumulative_planned:
            final_day = max(cumulative_planned.keys())
            print(f"Planned Total: ${cumulative_planned[final_day]:,.2f}")
            print(f"Actual Total: ${cumulative_actual.get(final_day, 0):,.2f}")
            variance = cumulative_actual.get(final_day, 0) - cumulative_planned[final_day]
            status = "OVER BUDGET" if variance > 0 else "UNDER BUDGET" if variance < 0 else "ON BUDGET"
            print(f"Cash Flow Variance: ${variance:,.2f} ({status})")
