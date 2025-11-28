class ResourceEngine:
    def __init__(self):
        self.resources = {}  # {resource_id: resource_data}
        self.assignments = {}  # {task_id: [resource_assignments]}
        self.resource_usage = {}  # Daily resource usage tracking
        self.rates = {}  # Resource rates for cost calculation
    
    def create_resource(self, resource_id, name, resource_type, max_units=1, cost_per_unit=0, calendar="Standard"):
        """Create a new resource"""
        resource = {
            'id': resource_id,
            'name': name,
            'type': resource_type,  # Labour, Equipment, Material, etc.
            'max_units': max_units,
            'available_units': max_units,
            'cost_per_unit': cost_per_unit,
            'calendar': calendar,
            'skills': [],
            'current_usage': 0
        }
        
        self.resources[resource_id] = resource
        self.rates[resource_id] = cost_per_unit
        print(f"✅ Created resource: {resource_id} - {name} ({resource_type})")
        return resource
    
    def assign_resource(self, task_id, resource_id, units=1, start_day=0, duration=1):
        """Assign resource to a task"""
        if resource_id not in self.resources:
            print(f"❌ Resource {resource_id} not found")
            return False
        
        resource = self.resources[resource_id]
        
        # Check if resource has enough available units
        if units > resource['available_units']:
            print(f"❌ Not enough available units for {resource_id}. Available: {resource['available_units']}, Requested: {units}")
            return False
        
        if task_id not in self.assignments:
            self.assignments[task_id] = []
        
        assignment = {
            'resource_id': resource_id,
            'units': units,
            'start_day': start_day,
            'duration': duration,
            'end_day': start_day + duration - 1
        }
        
        self.assignments[task_id].append(assignment)
        
        # Update resource availability
        resource['available_units'] -= units
        resource['current_usage'] += units
        
        print(f"✅ Assigned {units} units of {resource_id} to task {task_id} (days {start_day}-{assignment['end_day']})")
        return True
    
    def unassign_resource(self, task_id, resource_id):
        """Remove resource assignment from a task"""
        if task_id not in self.assignments:
            print(f"❌ No assignments found for task {task_id}")
            return False
        
        # Find and remove the assignment
        assignment_to_remove = None
        for assignment in self.assignments[task_id]:
            if assignment['resource_id'] == resource_id:
                assignment_to_remove = assignment
                break
        
        if assignment_to_remove:
            self.assignments[task_id].remove(assignment_to_remove)
            
            # Restore resource availability
            resource = self.resources[resource_id]
            resource['available_units'] += assignment_to_remove['units']
            resource['current_usage'] -= assignment_to_remove['units']
            
            print(f"✅ Unassigned {resource_id} from task {task_id}")
            
            # Remove task from assignments if no more resources
            if not self.assignments[task_id]:
                del self.assignments[task_id]
            
            return True
        
        print(f"❌ Resource {resource_id} not assigned to task {task_id}")
        return False
    
    def calculate_resource_usage(self, project_duration):
        """Calculate daily resource usage across the project"""
        self.resource_usage = {}
        
        # Initialize usage tracking for all days
        for day in range(project_duration + 1):
            self.resource_usage[day] = {}
            for resource_id in self.resources:
                self.resource_usage[day][resource_id] = 0
        
        # Calculate daily usage from assignments
        for task_id, assignments in self.assignments.items():
            for assignment in assignments:
                resource_id = assignment['resource_id']
                units = assignment['units']
                start_day = assignment['start_day']
                end_day = assignment['end_day']
                
                for day in range(start_day, end_day + 1):
                    if day <= project_duration:
                        self.resource_usage[day][resource_id] += units
        
        return self.resource_usage
    
    def detect_over_allocations(self, project_duration):
        """Detect resource over-allocations"""
        print("🔍 Checking for resource over-allocations...")
        over_allocations = {}
        
        if not self.resource_usage:
            self.calculate_resource_usage(project_duration)
        
        for day in range(project_duration + 1):
            day_over_allocations = {}
            for resource_id, usage in self.resource_usage[day].items():
                resource = self.resources[resource_id]
                if usage > resource['max_units']:
                    day_over_allocations[resource_id] = {
                        'usage': usage,
                        'max_units': resource['max_units'],
                        'over_by': usage - resource['max_units']
                    }
            
            if day_over_allocations:
                over_allocations[day] = day_over_allocations
        
        if over_allocations:
            print("❌ Over-allocations detected!")
            for day, resources in over_allocations.items():
                print(f"  Day {day}:")
                for resource_id, data in resources.items():
                    print(f"    {resource_id}: {data['usage']}/{data['max_units']} units (over by {data['over_by']})")
        else:
            print("✅ No resource over-allocations detected")
        
        return over_allocations
    
    def level_resources(self, project_duration, tasks_schedule):
        """Basic resource leveling algorithm"""
        print("🔄 Performing resource leveling...")
        
        over_allocations = self.detect_over_allocations(project_duration)
        if not over_allocations:
            print("✅ No leveling needed - resources are balanced")
            return True
        
        leveled = False
        max_iterations = 100
        iteration = 0
        
        while over_allocations and iteration < max_iterations:
            iteration += 1
            
            for day, over_allocated_resources in over_allocations.items():
                for resource_id, data in over_allocated_resources.items():
                    # Find tasks using this resource on this day that can be delayed
                    movable_tasks = self._find_movable_tasks(resource_id, day, tasks_schedule)
                    
                    for task_id in movable_tasks:
                        if self._delay_task(task_id, resource_id, tasks_schedule):
                            print(f"  📅 Delayed task {task_id} to resolve {resource_id} over-allocation on day {day}")
                            leveled = True
                            break
            
            # Recalculate usage and check again
            self.calculate_resource_usage(project_duration)
            over_allocations = self.detect_over_allocations(project_duration)
        
        if leveled:
            print("✅ Resource leveling completed successfully")
        else:
            print("⚠️  Resource leveling partially completed - some over-allocations may remain")
        
        return leveled
    
    def _find_movable_tasks(self, resource_id, problem_day, tasks_schedule):
        """Find tasks that can be moved to resolve over-allocation"""
        movable_tasks = []
        
        for task_id, assignments in self.assignments.items():
            for assignment in assignments:
                if (assignment['resource_id'] == resource_id and 
                    assignment['start_day'] <= problem_day <= assignment['end_day']):
                    
                    # Check if task has float (can be delayed)
                    if task_id in tasks_schedule:
                        task_schedule = tasks_schedule[task_id]
                        if hasattr(task_schedule, 'get') and task_schedule.get('total_float', 0) > 0:
                            movable_tasks.append(task_id)
        
        return movable_tasks
    
    def _delay_task(self, task_id, resource_id, tasks_schedule):
        """Delay a task to resolve resource conflict"""
        if task_id not in self.assignments:
            return False
        
        # Simple delay by 1 day for demonstration
        for assignment in self.assignments[task_id]:
            if assignment['resource_id'] == resource_id:
                assignment['start_day'] += 1
                assignment['end_day'] += 1
                return True
        
        return False
    
    def calculate_resource_costs(self, project_duration):
        """Calculate total resource costs for the project"""
        total_cost = 0
        resource_costs = {}
        
        if not self.resource_usage:
            self.calculate_resource_usage(project_duration)
        
        for resource_id in self.resources:
            resource_cost = 0
            resource = self.resources[resource_id]
            cost_per_unit = resource['cost_per_unit']
            
            for day in range(project_duration + 1):
                daily_usage = self.resource_usage[day][resource_id]
                resource_cost += daily_usage * cost_per_unit
            
            resource_costs[resource_id] = resource_cost
            total_cost += resource_cost
        
        return {
            'total_cost': total_cost,
            'resource_costs': resource_costs
        }
    
    def get_resource_utilization(self):
        """Get current resource utilization"""
        utilization = {}
        for resource_id, resource in self.resources.items():
            utilization[resource_id] = {
                'current_usage': resource['current_usage'],
                'max_units': resource['max_units'],
                'utilization_percent': (resource['current_usage'] / resource['max_units']) * 100 if resource['max_units'] > 0 else 0,
                'available_units': resource['available_units']
            }
        return utilization
    
    def print_resource_report(self, project_duration):
        """Print comprehensive resource report"""
        print("\n📊 RESOURCE REPORT")
        print("=" * 60)
        
        # Resource Summary
        print(f"\n🏗️  RESOURCE SUMMARY:")
        print(f"Total Resources: {len(self.resources)}")
        print(f"Total Assignments: {sum(len(assignments) for assignments in self.assignments.values())}")
        
        utilization = self.get_resource_utilization()
        total_utilization = sum(data['utilization_percent'] for data in utilization.values()) / len(utilization) if utilization else 0
        print(f"Average Utilization: {total_utilization:.1f}%")
        
        # Individual Resource Details
        print(f"\n🔧 RESOURCE DETAILS:")
        for resource_id, resource in self.resources.items():
            util_data = utilization[resource_id]
            print(f"\n{resource_id} - {resource['name']} ({resource['type']})")
            print(f"  Usage: {util_data['current_usage']}/{util_data['max_units']} units ({util_data['utilization_percent']:.1f}%)")
            print(f"  Cost: ${resource['cost_per_unit']}/unit")
            print(f"  Calendar: {resource['calendar']}")
        
        # Cost Analysis
        print(f"\n💰 COST ANALYSIS:")
        cost_data = self.calculate_resource_costs(project_duration)
        print(f"Total Resource Cost: ${cost_data['total_cost']:,.2f}")
        for resource_id, cost in cost_data['resource_costs'].items():
            print(f"  {resource_id}: ${cost:,.2f}")
        
        # Assignment Details
        print(f"\n📋 ASSIGNMENT DETAILS:")
        for task_id, assignments in self.assignments.items():
            if assignments:
                print(f"\nTask {task_id}:")
                for assignment in assignments:
                    resource = self.resources[assignment['resource_id']]
                    print(f"  └─ {assignment['resource_id']}: {assignment['units']} units (days {assignment['start_day']}-{assignment['end_day']})")
