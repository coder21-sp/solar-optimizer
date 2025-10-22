import random
import math
from datetime import datetime, timedelta

class SensorSimulator:
    """
    IoT Sensor Simulator for Solar Panel Monitoring
    Generates realistic sensor data for testing and demonstration
    Can be replaced with real sensor integration
    """
    
    def __init__(self, panel_capacity=1000, location_latitude=25.0):
        self.panel_capacity = panel_capacity  # Watts
        self.location_latitude = location_latitude  # Degrees (for India ~25°N)
        self.dust_accumulation = 0.0  # Starts clean
        self.dust_rate = 0.02  # 2% per day in dusty environments
        self.current_tilt = 30.0  # Default tilt angle
        
        # Simulation state
        self.last_cleaning = datetime.now()
        self.simulation_time = datetime.now()
    
    def get_current_reading(self):
        """
        Get current sensor readings (simulated)
        Returns all sensor data as a dictionary
        """
        current_time = datetime.now()
        
        # Calculate sunlight intensity based on time of day
        sunlight_intensity = self._calculate_sunlight_intensity(current_time)
        
        # Calculate temperature (varies with sunlight and time)
        temperature = self._calculate_temperature(current_time, sunlight_intensity)
        
        # Calculate dust level (accumulates over time)
        dust_level = self._calculate_dust_level(current_time)
        
        # Calculate humidity (varies with time and weather)
        humidity = self._calculate_humidity(current_time)
        
        # Calculate energy output based on all factors
        energy_output = self._calculate_energy_output(
            sunlight_intensity, temperature, dust_level, self.current_tilt, humidity
        )
        
        return {
            'timestamp': current_time.isoformat(),
            'energy_output': round(energy_output, 2),
            'sunlight_intensity': round(sunlight_intensity, 3),
            'temperature': round(temperature, 1),
            'dust_level': round(dust_level, 3),
            'panel_tilt': round(self.current_tilt, 1),
            'humidity': round(humidity, 3),
            'panel_capacity': self.panel_capacity,
            'status': 'operational'
        }
    
    def _calculate_sunlight_intensity(self, current_time):
        """
        Calculate sunlight intensity based on time of day
        Returns value between 0 (night) and 1 (peak sun)
        """
        hour = current_time.hour + current_time.minute / 60.0
        
        # Sun is up roughly 6 AM to 6 PM
        if hour < 6 or hour > 18:
            return 0.0  # Night time
        
        # Peak sun around noon (12 PM)
        # Use sine wave to model sun intensity
        sun_position = (hour - 6) / 12.0  # Normalize to 0-1
        intensity = math.sin(sun_position * math.pi)
        
        # Add some random variation for clouds/weather
        weather_factor = random.uniform(0.8, 1.0)
        
        # Seasonal variation (stronger in summer months)
        month = current_time.month
        if 3 <= month <= 5:  # Summer
            seasonal_factor = 1.0
        elif 6 <= month <= 9:  # Monsoon
            seasonal_factor = 0.7
        elif 10 <= month <= 11:  # Post-monsoon
            seasonal_factor = 0.9
        else:  # Winter
            seasonal_factor = 0.85
        
        return max(0, min(1, intensity * weather_factor * seasonal_factor))
    
    def _calculate_temperature(self, current_time, sunlight_intensity):
        """
        Calculate ambient temperature in Celsius
        Varies with time of day and sunlight intensity
        """
        hour = current_time.hour + current_time.minute / 60.0
        
        # Base temperature varies by time of day
        base_temp = 25  # Average temperature
        
        # Temperature rises during day
        if 6 <= hour <= 18:
            time_factor = math.sin((hour - 6) / 12.0 * math.pi)
            temp = base_temp + (15 * time_factor)  # Up to +15°C during peak
        else:
            temp = base_temp - 5  # Cooler at night
        
        # Sunlight adds heat to panels (panels get hotter than ambient)
        panel_heat = sunlight_intensity * 10  # Panels can be 10°C hotter in full sun
        
        # Seasonal variation
        month = current_time.month
        if 3 <= month <= 5:  # Summer
            temp += 5
        elif 12 <= month <= 2:  # Winter
            temp -= 5
        
        # Random variation
        temp += random.uniform(-2, 2)
        
        return max(15, min(50, temp + panel_heat))
    
    def _calculate_dust_level(self, current_time):
        """
        Calculate dust accumulation level (0 = clean, 1 = very dusty)
        Accumulates over time since last cleaning
        """
        days_since_cleaning = (current_time - self.last_cleaning).days
        
        # Dust accumulates daily
        self.dust_accumulation = min(1.0, days_since_cleaning * self.dust_rate)
        
        # Higher dust in dry months (March-June)
        month = current_time.month
        if 3 <= month <= 6:
            dust_multiplier = 1.5
        elif 7 <= month <= 9:  # Monsoon reduces dust
            dust_multiplier = 0.5
        else:
            dust_multiplier = 1.0
        
        dust_level = self.dust_accumulation * dust_multiplier
        
        # Add random variation
        dust_level += random.uniform(-0.05, 0.05)
        
        return max(0, min(1, dust_level))
    
    def _calculate_humidity(self, current_time):
        """
        Calculate relative humidity (0-1)
        Varies with season and time of day
        """
        month = current_time.month
        hour = current_time.hour
        
        # Base humidity by season
        if 7 <= month <= 9:  # Monsoon
            base_humidity = 0.8
        elif 3 <= month <= 6:  # Summer (dry)
            base_humidity = 0.4
        else:  # Winter/Post-monsoon
            base_humidity = 0.6
        
        # Higher humidity in morning/evening
        if 5 <= hour <= 9 or 17 <= hour <= 20:
            time_factor = 1.2
        else:
            time_factor = 1.0
        
        humidity = base_humidity * time_factor
        
        # Random variation
        humidity += random.uniform(-0.1, 0.1)
        
        return max(0, min(1, humidity))
    
    def _calculate_energy_output(self, sunlight, temperature, dust, tilt, humidity):
        """
        Calculate actual energy output considering all factors
        """
        # Base output from sunlight
        base_output = self.panel_capacity * sunlight * 0.20  # 20% base efficiency
        
        # Temperature losses (0.5% per degree above 25°C)
        if temperature > 25:
            temp_loss_factor = 1 - ((temperature - 25) * 0.005)
        else:
            temp_loss_factor = 1.0
        
        # Dust losses (up to 30%)
        dust_loss_factor = 1 - (dust * 0.30)
        
        # Tilt efficiency (optimal around 30° for mid-latitudes)
        optimal_tilt = 30
        tilt_loss_factor = 1 - (abs(tilt - optimal_tilt) * 0.01)
        tilt_loss_factor = max(0.7, tilt_loss_factor)  # Minimum 70%
        
        # Humidity minor effect
        humidity_loss_factor = 1 - (humidity * 0.05)
        
        # Calculate final output
        output = (base_output * temp_loss_factor * dust_loss_factor * 
                 tilt_loss_factor * humidity_loss_factor)
        
        # Add small random noise
        output += random.uniform(-5, 5)
        
        return max(0, output)
    
    def simulate_cleaning(self):
        """Simulate panel cleaning - resets dust accumulation"""
        self.last_cleaning = datetime.now()
        self.dust_accumulation = 0.0
        return {'status': 'cleaned', 'timestamp': self.last_cleaning.isoformat()}
    
    def adjust_tilt(self, new_tilt):
        """Adjust panel tilt angle"""
        if 0 <= new_tilt <= 90:
            self.current_tilt = new_tilt
            return {'status': 'adjusted', 'new_tilt': new_tilt}
        return {'status': 'error', 'message': 'Tilt must be between 0 and 90 degrees'}
    
    def get_historical_data(self, hours=24, interval_minutes=30):
        """
        Generate historical data for the past N hours
        Useful for testing and visualization
        """
        historical_data = []
        current_time = datetime.now()
        
        for i in range(int(hours * 60 / interval_minutes)):
            timestamp = current_time - timedelta(minutes=i * interval_minutes)
            
            # Temporarily set simulation time for accurate calculations
            old_time = self.simulation_time
            self.simulation_time = timestamp
            
            reading = self.get_current_reading()
            reading['timestamp'] = timestamp.isoformat()
            historical_data.append(reading)
            
            self.simulation_time = old_time
        
        return list(reversed(historical_data))
