import 'dart:async';
import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import '../models/sensor_data.dart';

class ApiService extends ChangeNotifier {
  // Change this to your computer's IP address if testing on physical device
  // Use your computer's IP address when on same WiFi network
  static const String baseUrl = 'http://192.168.33.233:5000/api';
  
  SensorData? currentSensorData;
  List<SensorData> historicalData = [];
  List<Recommendation> recommendations = [];
  bool isLoading = false;
  String? errorMessage;
  
  Timer? _autoRefreshTimer;

  ApiService() {
    fetchAllData();
    startAutoRefresh();
  }

  void startAutoRefresh() {
    _autoRefreshTimer = Timer.periodic(
      const Duration(seconds: 30),
      (_) => fetchAllData(),
    );
  }

  void stopAutoRefresh() {
    _autoRefreshTimer?.cancel();
  }

  Future<void> fetchAllData() async {
    await Future.wait([
      fetchCurrentSensorData(),
      fetchHistoricalData(),
      fetchRecommendations(),
    ]);
  }

  Future<void> fetchCurrentSensorData() async {
    try {
      isLoading = true;
      errorMessage = null;
      notifyListeners();

      final response = await http.get(
        Uri.parse('$baseUrl/sensor/current'),
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        currentSensorData = SensorData.fromJson(data);
        errorMessage = null;
      } else {
        errorMessage = 'Failed to load sensor data: ${response.statusCode}';
      }
    } catch (e) {
      errorMessage = 'Error connecting to server: $e';
      if (kDebugMode) print('Error fetching current sensor data: $e');
    } finally {
      isLoading = false;
      notifyListeners();
    }
  }

  Future<void> fetchHistoricalData() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/sensor/history?hours=24'),
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        historicalData = data
            .map((item) => SensorData.fromJson(item))
            .take(48)
            .toList();
      }
    } catch (e) {
      if (kDebugMode) print('Error fetching historical data: $e');
    }
  }

  Future<void> fetchRecommendations() async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/maintenance/recommendations'),
      ).timeout(const Duration(seconds: 10));

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        final List<dynamic> recs = data['recommendations'] ?? [];
        recommendations = recs
            .map((item) => Recommendation.fromJson(item))
            .toList();
      }
    } catch (e) {
      if (kDebugMode) print('Error fetching recommendations: $e');
    }
  }

  @override
  void dispose() {
    stopAutoRefresh();
    super.dispose();
  }
}
