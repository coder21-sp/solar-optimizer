from datetime import datetime, timedelta
import math

class MaintenanceEngine:
    """
    Rule-based and ML-powered maintenance recommendation engine
    Suggests cleaning schedules, tilt adjustments, and performance alerts
    """
    
    def __init__(self):
        self.dust_threshold_high = 0.7  # 70% dust accumulation
        self.dust_threshold_medium = 0.5  # 50% dust accumulation
        self.temp_threshold_high = 45  # Celsius
        self.efficiency_loss_threshold = 0.15  # 15% loss
        
    def generate_recommendations(self, sensor_data):
        """Generate maintenance recommendations based on sensor data"""
        recommendations = []
        
        # Check dust levels
        dust_level = sensor_data.get('dust_level', 0)
        if dust_level >= self.dust_threshold_high:
            recommendations.append({
                'action_type': 'cleaning',
                'priority': 'high',
                'description': f'Immediate cleaning required. Dust level at {dust_level*100:.1f}%. Expected efficiency loss: {self._calculate_dust_loss(dust_level)*100:.1f}%',
                'estimated_gain': f'{self._calculate_dust_loss(dust_level)*100:.1f}% efficiency improvement',
                'urgency': 'immediate'
            })
        elif dust_level >= self.dust_threshold_medium:
            recommendations.append({
                'action_type': 'cleaning',
                'priority': 'medium',
                'description': f'Cleaning recommended within 2-3 days. Dust level at {dust_level*100:.1f}%',
                'estimated_gain': f'{self._calculate_dust_loss(dust_level)*100:.1f}% efficiency improvement',
                'urgency': 'soon'
            })
        
        # Check temperature
        temperature = sensor_data.get('temperature', 25)
        if temperature >= self.temp_threshold_high:
            recommendations.append({
                'action_type': 'cooling',
                'priority': 'medium',
                'description': f'High temperature detected ({temperature}°C). Consider improving ventilation or cooling system',
                'estimated_gain': f'{self._calculate_temp_loss(temperature)*100:.1f}% efficiency improvement',
                'urgency': 'monitor'
            })
        
        # Check panel tilt optimization
        tilt_recommendation = self._optimize_tilt(sensor_data.get('panel_tilt', 30))
        if tilt_recommendation:
            recommendations.append(tilt_recommendation)
        
        # Check sunlight intensity
        sunlight = sensor_data.get('sunlight_intensity', 0)
        if sunlight < 0.3 and dust_level < 0.3:
            recommendations.append({
                'action_type': 'alert',
                'priority': 'low',
                'description': f'Low sunlight intensity ({sunlight*100:.1f}%). Check for shading or weather conditions',
                'estimated_gain': 'N/A',
                'urgency': 'monitor'
            })
        
        # Check energy output efficiency
        energy_output = sensor_data.get('energy_output', 0)
        expected_output = self._calculate_expected_output(sensor_data)
        
        if expected_output > 0:
            actual_efficiency = energy_output / expected_output
            if actual_efficiency < (1 - self.efficiency_loss_threshold):
                recommendations.append({
                    'action_type': 'inspection',
                    'priority': 'high',
                    'description': f'Significant efficiency loss detected ({(1-actual_efficiency)*100:.1f}%). Comprehensive inspection recommended',
                    'estimated_gain': f'Up to {(1-actual_efficiency)*100:.1f}% efficiency recovery',
                    'urgency': 'immediate'
                })
        
        # If no issues found
        if not recommendations:
            recommendations.append({
                'action_type': 'status',
                'priority': 'low',
                'description': 'All systems operating within normal parameters. No immediate action required',
                'estimated_gain': 'N/A',
                'urgency': 'none'
            })
        
        return recommendations
    
    def _calculate_dust_loss(self, dust_level):
        """Calculate efficiency loss due to dust accumulation"""
        # Research shows dust can reduce efficiency by up to 30%
        return min(dust_level * 0.3, 0.3)
    
    def _calculate_temp_loss(self, temperature):
        """Calculate efficiency loss due to high temperature"""
        # Solar panels lose ~0.5% efficiency per degree above 25°C
        if temperature > 25:
            return min((temperature - 25) * 0.005, 0.15)
        return 0
    
    def _optimize_tilt(self, current_tilt):
        """Suggest optimal tilt angle based on season and location"""
        # Get current month to determine season
        current_month = datetime.now().month
        
        # Optimal tilt angles for India (assuming mid-latitude ~25°N)
        # Summer (Mar-Aug): Lower tilt
        # Winter (Sep-Feb): Higher tilt
        if 3 <= current_month <= 8:
            optimal_tilt = 15  # Summer tilt
            season = "summer"
        else:
            optimal_tilt = 35  # Winter tilt
            season = "winter"
        
        # Allow 5-degree tolerance
        if abs(current_tilt - optimal_tilt) > 5:
            return {
                'action_type': 'tilt_adjustment',
                'priority': 'medium',
                'description': f'Adjust panel tilt to {optimal_tilt}° for optimal {season} performance (current: {current_tilt}°)',
                'estimated_gain': f'{abs(current_tilt - optimal_tilt) * 0.5:.1f}% efficiency improvement',
                'urgency': 'planned'
            }
        return None
    
    def _calculate_expected_output(self, sensor_data):
        """Calculate expected energy output under ideal conditions"""
        # Simplified calculation based on sunlight intensity
        # Assumes 1 kW panel capacity
        panel_capacity = 1000  # Watts
        sunlight_intensity = sensor_data.get('sunlight_intensity', 0)
        
        # Ideal output under full sun (1000 W/m²)
        expected = panel_capacity * sunlight_intensity
        
        return expected
    
    def schedule_cleaning(self, dust_accumulation_rate=0.05):
        """
        Predict optimal cleaning schedule based on dust accumulation rate
        Returns days until next cleaning is recommended
        """
        days_to_medium = (self.dust_threshold_medium / dust_accumulation_rate)
        days_to_high = (self.dust_threshold_high / dust_accumulation_rate)
        
        return {
            'next_cleaning_recommended': int(days_to_medium),
            'next_cleaning_critical': int(days_to_high),
            'accumulation_rate': f'{dust_accumulation_rate*100:.1f}% per day'
        }
