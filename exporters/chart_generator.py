"""
Advanced Chart Generator for S-Curves and Histograms
"""
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class ChartGenerator:
    def __init__(self):
        print("📈 Advanced Chart Generator Ready")
        plt.style.use('seaborn-v0_8')
    
    def generate_s_curve(self, project_data, filename=None):
        """Generate professional S-curve for the project"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}_s_curve.png"
        
        activities = project_data['activities']
        
        if not activities:
            print("  ⚠️  No activities for S-curve")
            return None
        
        # Calculate cumulative values over time
        start_date = min(datetime.strptime(act['start_date'], '%Y-%m-%d') for act in activities)
        end_date = max(datetime.strptime(act['end_date'], '%Y-%m-%d') for act in activities)
        
        dates = []
        planned_values = []
        cumulative_cost = 0
        
        current_date = start_date
        while current_date <= end_date:
            daily_cost = 0
            for activity in activities:
                act_start = datetime.strptime(activity['start_date'], '%Y-%m-%d')
                act_end = datetime.strptime(activity['end_date'], '%Y-%m-%d')
                
                if act_start <= current_date <= act_end:
                    # Distribute cost evenly over activity duration
                    daily_cost += activity.get('cost', 0) / (activity['duration'])
            
            cumulative_cost += daily_cost
            dates.append(current_date)
            planned_values.append(cumulative_cost)
            current_date += timedelta(days=1)
        
        # Create S-curve plot
        fig, ax = plt.subplots(figsize=(12, 6))
        
        ax.plot(dates, planned_values, 'b-', linewidth=3, label='Planned Value (PV)')
        ax.fill_between(dates, planned_values, alpha=0.3, color='blue')
        
        ax.set_title(f"S-Curve: {project_data['project_info']['name']}", fontsize=16, fontweight='bold')
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Cumulative Cost ($)', fontsize=12)
        ax.legend(fontsize=10)
        ax.grid(True, alpha=0.3)
        
        # Format y-axis as currency
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✅ S-curve saved: {filename}")
        return filename
    
    def generate_resource_histogram(self, project_data, filename=None):
        """Generate resource histogram"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}_histogram.png"
        
        activities = project_data['activities']
        
        if not activities:
            print("  ⚠️  No activities for histogram")
            return None
        
        # Count activities per resource
        resource_counts = {}
        for activity in activities:
            resource = activity['resource']
            resource_counts[resource] = resource_counts.get(resource, 0) + 1
        
        # Create histogram
        fig, ax = plt.subplots(figsize=(10, 6))
        
        resources = list(resource_counts.keys())
        counts = list(resource_counts.values())
        
        bars = ax.bar(resources, counts, color='skyblue', edgecolor='navy', alpha=0.7)
        
        # Add value labels on bars
        for bar, count in zip(bars, counts):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                   f'{count}', ha='center', va='bottom', fontweight='bold')
        
        ax.set_title(f"Resource Histogram: {project_data['project_info']['name']}", fontsize=16, fontweight='bold')
        ax.set_xlabel('Resources', fontsize=12)
        ax.set_ylabel('Number of Activities', fontsize=12)
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✅ Resource histogram saved: {filename}")
        return filename
    
    def generate_cost_pie_chart(self, project_data, filename=None):
        """Generate cost distribution pie chart"""
        if not filename:
            filename = f"{project_data['project_info']['name'].replace(' ', '_')}_cost_pie.png"
        
        activities = project_data['activities']
        
        if not activities:
            return None
        
        # Group costs by resource type
        resource_costs = {}
        for activity in activities:
            resource = activity['resource']
            cost = activity.get('cost', 0)
            resource_costs[resource] = resource_costs.get(resource, 0) + cost
        
        # Create pie chart
        fig, ax = plt.subplots(figsize=(10, 8))
        
        labels = list(resource_costs.keys())
        sizes = list(resource_costs.values())
        
        wedges, texts, autotexts = ax.pie(sizes, labels=labels, autopct='%1.1f%%',
                                         startangle=90, shadow=True)
        
        # Beautify the chart
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        ax.set_title(f"Cost Distribution: {project_data['project_info']['name']}", fontsize=16, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"  ✅ Cost pie chart saved: {filename}")
        return filename
    
    def generate_all_charts(self, project_data, base_filename=None):
        """Generate all charts for a project"""
        if not base_filename:
            base_filename = project_data['project_info']['name'].replace(' ', '_')
        
        charts = {
            's_curve': self.generate_s_curve(project_data, f"{base_filename}_s_curve.png"),
            'histogram': self.generate_resource_histogram(project_data, f"{base_filename}_histogram.png"),
            'cost_pie': self.generate_cost_pie_chart(project_data, f"{base_filename}_cost_pie.png")
        }
        
        return charts
