from engines.cost_engine import CostEngine

def main():
    print('=== TESTING COST ENGINE WITH EARNED VALUE MANAGEMENT ===')
    cost_engine = CostEngine()
    
    # Set baseline budgets for tasks
    print('\n📊 SETTING BASELINE BUDGETS:')
    cost_engine.set_baseline_budget('A101', 50000, 10, 0)    # $50K over 10 days
    cost_engine.set_baseline_budget('A202', 150000, 20, 10)  # $150K over 20 days
    cost_engine.set_baseline_budget('A102', 0, 0, 10)        # Milestone - no cost
    
    # Record actual costs over time
    print('\n💰 RECORDING ACTUAL COSTS:')
    # Task A101 costs
    cost_engine.record_actual_cost('A101', 12000, 1)   # Day 1
    cost_engine.record_actual_cost('A101', 15000, 5)   # Day 5
    cost_engine.record_actual_cost('A101', 8000, 8)    # Day 8
    
    # Task A202 costs
    cost_engine.record_actual_cost('A202', 25000, 12)  # Day 12
    cost_engine.record_actual_cost('A202', 35000, 18)  # Day 18
    
    print('\n📈 UPDATING TASK PROGRESS:')
    # Update progress at day 10
    cost_engine.update_task_progress('A101', 100, 10)  # 100% complete at day 10
    cost_engine.update_task_progress('A202', 40, 10)   # 40% complete at day 10
    cost_engine.update_task_progress('A102', 100, 10)  # Milestone complete
    
    print('\n📊 CHECKING COST PERFORMANCE:')
    task_ids = ['A101', 'A202', 'A102']
    project_evm = cost_engine.calculate_project_evm(task_ids)
    
    print(f"Project CPI: {project_evm['cost_performance_index']:.2f}")
    print(f"Project SPI: {project_evm['schedule_performance_index']:.2f}")
    print(f"Cost Variance: ${project_evm['cost_variance']:,.2f}")
    
    print('\n📅 CASH FLOW ANALYSIS:')
    cash_flow = cost_engine.generate_cash_flow_report(30)
    print(f"Cumulative Planned: ${cash_flow['cumulative_planned'].get(30, 0):,.2f}")
    print(f"Cumulative Actual: ${cash_flow['cumulative_actual'].get(30, 0):,.2f}")
    
    print('\n📋 COMPREHENSIVE COST REPORT:')
    cost_engine.print_cost_report(task_ids, 30)

if __name__ == "__main__":
    main()
