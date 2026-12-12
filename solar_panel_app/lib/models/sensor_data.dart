class SensorData {
  final String timestamp;
  final double energyOutput;
  final double sunlightIntensity;
  final double temperature;
  final double dustLevel;
  final double panelTilt;
  final double humidity;
  final int panelCapacity;
  final String status;

  SensorData({
    required this.timestamp,
    required this.energyOutput,
    required this.sunlightIntensity,
    required this.temperature,
    required this.dustLevel,
    required this.panelTilt,
    required this.humidity,
    required this.panelCapacity,
    required this.status,
  });

  factory SensorData.fromJson(Map<String, dynamic> json) {
    return SensorData(
      timestamp: json['timestamp'] ?? '',
      energyOutput: (json['energy_output'] ?? 0).toDouble(),
      sunlightIntensity: (json['sunlight_intensity'] ?? 0).toDouble(),
      temperature: (json['temperature'] ?? 0).toDouble(),
      dustLevel: (json['dust_level'] ?? 0).toDouble(),
      panelTilt: (json['panel_tilt'] ?? 0).toDouble(),
      humidity: (json['humidity'] ?? 0).toDouble(),
      panelCapacity: json['panel_capacity'] ?? 1000,
      status: json['status'] ?? 'unknown',
    );
  }

  double get efficiency => (energyOutput / panelCapacity) * 100;
}

class Recommendation {
  final String actionType;
  final String priority;
  final String description;
  final String estimatedGain;
  final String urgency;

  Recommendation({
    required this.actionType,
    required this.priority,
    required this.description,
    required this.estimatedGain,
    required this.urgency,
  });

  factory Recommendation.fromJson(Map<String, dynamic> json) {
    return Recommendation(
      actionType: json['action_type'] ?? '',
      priority: json['priority'] ?? 'low',
      description: json['description'] ?? '',
      estimatedGain: json['estimated_gain'] ?? 'N/A',
      urgency: json['urgency'] ?? 'none',
    );
  }
}
