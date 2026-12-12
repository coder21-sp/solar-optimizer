import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../services/api_service.dart';
import '../widgets/metric_card.dart';
import '../widgets/chart_widget.dart';
import '../widgets/recommendation_card.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _selectedIndex = 0;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('🌞 Solar Panel Optimizer'),
        actions: [
          Consumer<ApiService>(
            builder: (context, api, _) {
              return IconButton(
                icon: const Icon(Icons.refresh),
                onPressed: api.isLoading ? null : () => api.fetchAllData(),
              );
            },
          ),
        ],
      ),
      body: Consumer<ApiService>(
        builder: (context, api, _) {
          if (api.errorMessage != null) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error_outline, size: 64, color: Colors.red),
                  const SizedBox(height: 16),
                  Text(
                    api.errorMessage!,
                    textAlign: TextAlign.center,
                    style: const TextStyle(fontSize: 16),
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => api.fetchAllData(),
                    child: const Text('Retry'),
                  ),
                ],
              ),
            );
          }

          if (api.isLoading && api.currentSensorData == null) {
            return const Center(child: CircularProgressIndicator());
          }

          return IndexedStack(
            index: _selectedIndex,
            children: [
              _buildDashboard(api),
              _buildCharts(api),
              _buildRecommendations(api),
            ],
          );
        },
      ),
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _selectedIndex,
        onTap: (index) => setState(() => _selectedIndex = index),
        items: const [
          BottomNavigationBarItem(
            icon: Icon(Icons.dashboard),
            label: 'Dashboard',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.show_chart),
            label: 'Charts',
          ),
          BottomNavigationBarItem(
            icon: Icon(Icons.build),
            label: 'Maintenance',
          ),
        ],
      ),
    );
  }

  Widget _buildDashboard(ApiService api) {
    final data = api.currentSensorData;
    if (data == null) return const Center(child: Text('No data available'));

    return RefreshIndicator(
      onRefresh: api.fetchAllData,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          _buildStatusBanner(data),
          const SizedBox(height: 16),
          GridView.count(
            crossAxisCount: 2,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            mainAxisSpacing: 12,
            crossAxisSpacing: 12,
            childAspectRatio: 1.3,
            children: [
              MetricCard(
                title: 'Energy Output',
                value: '${data.energyOutput.toStringAsFixed(1)} W',
                icon: Icons.flash_on,
                color: Colors.blue,
              ),
              MetricCard(
                title: 'Efficiency',
                value: '${data.efficiency.toStringAsFixed(1)}%',
                icon: Icons.speed,
                color: Colors.green,
              ),
              MetricCard(
                title: 'Sunlight',
                value: '${(data.sunlightIntensity * 100).toStringAsFixed(0)}%',
                icon: Icons.wb_sunny,
                color: Colors.orange,
              ),
              MetricCard(
                title: 'Temperature',
                value: '${data.temperature.toStringAsFixed(1)}°C',
                icon: Icons.thermostat,
                color: Colors.red,
              ),
              MetricCard(
                title: 'Dust Level',
                value: '${(data.dustLevel * 100).toStringAsFixed(0)}%',
                icon: Icons.cloud,
                color: Colors.brown,
              ),
              MetricCard(
                title: 'Panel Tilt',
                value: '${data.panelTilt.toStringAsFixed(1)}°',
                icon: Icons.architecture,
                color: Colors.purple,
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildStatusBanner(data) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.orange.shade400, Colors.orange.shade700],
        ),
        borderRadius: BorderRadius.circular(12),
      ),
      child: Row(
        children: [
          const Icon(Icons.check_circle, color: Colors.white, size: 32),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'System Status',
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  data.status.toUpperCase(),
                  style: const TextStyle(color: Colors.white70),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCharts(ApiService api) {
    return RefreshIndicator(
      onRefresh: api.fetchAllData,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Energy Output (Last 24 Hours)',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 16),
          ChartWidget(data: api.historicalData),
          const SizedBox(height: 24),
          const Text(
            'Historical Trends',
            style: TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          const Text('Complete historical analytics coming soon!'),
        ],
      ),
    );
  }

  Widget _buildRecommendations(ApiService api) {
    return RefreshIndicator(
      onRefresh: api.fetchAllData,
      child: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          const Text(
            'Maintenance Recommendations',
            style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 16),
          if (api.recommendations.isEmpty)
            const Center(
              child: Padding(
                padding: EdgeInsets.all(32),
                child: Text('No recommendations at this time'),
              ),
            )
          else
            ...api.recommendations.map(
              (rec) => RecommendationCard(recommendation: rec),
            ),
        ],
      ),
    );
  }
}
