from engines.resource_engine import ResourceEngine

def main():
    print('=== TESTING RESOURCE ENGINE ===')
    resource_engine = ResourceEngine()
    
    # Create resources
    resource_engine.create_resource('ENG1', 'Senior Engineer', 'Labour', max_units=2, cost_per_unit=100)
    resource_engine.create_resource('LAB1', 'Construction Labor', 'Labour', max_units=10, cost_per_unit=50)
    resource_engine.create_resource('CRANE1', 'Tower Crane', 'Equipment', max_units=1, cost_per_unit=500)
    resource_engine.create_resource('TRUCK1', 'Concrete Truck', 'Equipment', max_units=3, cost_per_unit=200)
    
    # Assign resources to tasks
    print('\n📋 ASSIGNING RESOURCES:')
    resource_engine.assign_resource('A101', 'ENG1', units=1, start_day=0, duration=10)
    resource_engine.assign_resource('A101', 'LAB1', units=3, start_day=0, duration=10)
    resource_engine.assign_resource('A202', 'ENG1', units=1, start_day=5, duration=20)  # This will cause over-allocation
    resource_engine.assign_resource('A202', 'LAB1', units=6, start_day=5, duration=20)
    resource_engine.assign_resource('A202', 'CRANE1', units=1, start_day=10, duration=15)
    resource_engine.assign_resource('A202', 'TRUCK1', units=2, start_day=15, duration=5)
    
    print('\n📊 RESOURCE UTILIZATION:')
    utilization = resource_engine.get_resource_utilization()
    for resource_id, data in utilization.items():
        print(f'{resource_id}: {data["current_usage"]}/{data["max_units"]} units ({data["utilization_percent"]:.1f}%)')
    
    print('\n🔍 CHECKING OVER-ALLOCATIONS:')
    project_duration = 30
    resource_engine.calculate_resource_usage(project_duration)
    over_allocations = resource_engine.detect_over_allocations(project_duration)
    
    print('\n💰 COST CALCULATION:')
    cost_data = resource_engine.calculate_resource_costs(project_duration)
    print(f'Total Resource Cost: ${cost_data["total_cost"]:,.2f}')
    
    print('\n🔄 ATTEMPTING RESOURCE LEVELING:')
    # Mock task schedule with float information
    tasks_schedule = {
        'A101': {'total_float': 5},
        'A202': {'total_float': 10}
    }
    resource_engine.level_resources(project_duration, tasks_schedule)
    
    print('\n📈 FINAL RESOURCE REPORT:')
    resource_engine.print_resource_report(project_duration)

if __name__ == "__main__":
    main()
