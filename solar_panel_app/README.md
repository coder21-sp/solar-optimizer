# Solar Panel Optimizer - Flutter Mobile App

A mobile application for monitoring and optimizing solar panel efficiency in real-time.

## Features

- **Real-time Dashboard**: Monitor energy output, efficiency, temperature, dust levels, and more
- **Interactive Charts**: Visualize energy production over the last 24 hours
- **AI Maintenance Recommendations**: Get actionable alerts for cleaning, tilt adjustment, and system optimization
- **Auto-refresh**: Data updates every 30 seconds
- **Pull-to-refresh**: Manual refresh capability on all screens
- **Beautiful UI**: Modern Material Design with dark mode support

## Prerequisites

- **Flutter SDK**: Install from [flutter.dev](https://flutter.dev/docs/get-started/install)
- **Backend API**: The Flask backend must be running on `http://localhost:5000`

## Installation

### 1. Install Flutter

Download and install Flutter SDK from [flutter.dev](https://flutter.dev/docs/get-started/install/windows)

Add Flutter to your PATH and verify:
```powershell
flutter doctor
```

### 2. Install Dependencies

```powershell
cd solar_panel_app
flutter pub get
```

### 3. Configure API Endpoint

If testing on a physical device, update the API URL in `lib/services/api_service.dart`:

```dart
// For Android Emulator
static const String baseUrl = 'http://10.0.2.2:5000/api';

// For iOS Simulator
static const String baseUrl = 'http://localhost:5000/api';

// For Physical Device (replace with your computer's IP)
static const String baseUrl = 'http://192.168.1.100:5000/api';
```

## Running the App

### Start Backend First
Make sure the Flask backend is running:
```powershell
cd ..
python backend/app.py
```

### Run Flutter App

**On Android Emulator:**
```powershell
flutter run
```

**On Physical Device:**
1. Enable USB Debugging on your phone
2. Connect via USB
3. Run: `flutter run`

**On Chrome (Web):**
```powershell
flutter run -d chrome
```

## Building for Production

### Android APK
```powershell
flutter build apk --release
```
Output: `build/app/outputs/flutter-apk/app-release.apk`

### Android App Bundle (for Play Store)
```powershell
flutter build appbundle --release
```

### iOS (requires Mac)
```powershell
flutter build ios --release
```

## Project Structure

```
solar_panel_app/
├── lib/
│   ├── main.dart                  # App entry point
│   ├── models/
│   │   └── sensor_data.dart       # Data models
│   ├── services/
│   │   └── api_service.dart       # API communication
│   ├── screens/
│   │   └── home_screen.dart       # Main screen
│   └── widgets/
│       ├── metric_card.dart       # Metric display widget
│       ├── chart_widget.dart      # Chart visualization
│       └── recommendation_card.dart  # Maintenance alert widget
├── pubspec.yaml                   # Dependencies
└── README.md
```

## Dependencies

- **flutter**: UI framework
- **http**: API requests
- **provider**: State management
- **fl_chart**: Charts and graphs
- **pull_to_refresh**: Pull-to-refresh functionality
- **shimmer**: Loading animations

## Troubleshooting

**Cannot connect to backend:**
- Ensure Flask backend is running on port 5000
- For physical devices, use your computer's IP address
- Check firewall settings

**Flutter not found:**
- Add Flutter SDK to your system PATH
- Restart terminal after installation
- Run `flutter doctor` to diagnose issues

**Dependencies error:**
- Run `flutter pub get`
- Try `flutter clean` then `flutter pub get`

## Features Overview

### Dashboard Tab
- Real-time energy output and efficiency
- Sunlight intensity and temperature
- Dust level and panel tilt angle
- System status indicator

### Charts Tab
- 24-hour energy output line chart
- Historical trends visualization

### Maintenance Tab
- AI-generated recommendations
- Priority-based alerts (High/Medium/Low)
- Estimated efficiency gains
- Urgency indicators

## API Integration

The app connects to the Flask backend at:
- `GET /api/sensor/current` - Current sensor readings
- `GET /api/sensor/history?hours=24` - Historical data
- `GET /api/maintenance/recommendations` - Maintenance alerts

## License

MIT License - See main project LICENSE file
