# PhishGuard — Mobile Application

A Flutter-based Android application for detecting potentially malicious and phishing URLs through integration with the PhishGuard REST API.

## 1. Overview

PhishGuard is a mobile application that allows users to submit URLs for security analysis and receive a risk assessment.

The application communicates with a FastAPI backend, which processes the submitted URL and returns an analysis containing a risk level, numerical score, and detection explanations.

The frontend provides a simple, dark-themed interface designed to make security information easy to understand.

## 2. Features

- **URL Input:** Enter a website URL for security analysis.
- **URL Scanning:** Submit URLs to the backend through an HTTP POST request.
- **Loading State:** Display a loading indicator while the analysis is being processed.
- **Risk Gauge:** Visualize the detected risk level using a custom three-color gauge:
  - Green — Low risk
  - Orange — Medium risk
  - Red — High risk
- **Risk Analysis Card:** Display the detection reasons returned by the backend.
- **Analysis Results:** Present the risk level and numerical score.
- **Error Handling:** Handle empty URL submissions and unsuccessful API requests.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Flutter | Cross-platform mobile application framework |
| Dart | Frontend programming language |
| Material Design | User interface components |
| HTTP package | Communication with the backend API |
| FastAPI | Backend REST API |

## 4. User Interface

The application uses a dark visual theme with a black background and contrasting colors to highlight security information.

### Main Screen

The main screen includes:

- PhishGuard interface and security gauge.
- URL input field.
- Scan URL button.
- Risk Analysis section.

### Risk Gauge

A custom Flutter `CustomPainter` is used to draw the gauge.

The gauge contains three colored sections representing different risk levels. Its indicator and risk label are updated according to the risk level received from the backend.

### Risk Analysis

The Risk Analysis card displays the explanations returned by the API.

Each detection reason is presented with a warning icon to help users understand why a URL received a particular risk assessment.

## 5. Backend Integration

The mobile application communicates with the PhishGuard FastAPI backend using the `http` package.

### API Endpoint

`POST /analyze`

### Request Format

```json
{
  "url": "https://example.com"
}
```

### Response Format

The frontend consumes the following response fields:

```json
{
  "url": "https://example.com",
  "score": 0,
  "level": "low",
  "reasons": []
}
```

*The example above illustrates the response structure; actual values depend on the backend analysis.*

### API Communication Workflow

1. The user enters a URL.
2. The Scan URL button triggers the scanning function.
3. The frontend sends the URL to the `/analyze` endpoint.
4. The backend analyzes the submitted URL.
5. The API returns a JSON response.
6. Flutter decodes the response and updates the interface.
7. The gauge and Risk Analysis card display the analysis results.


<p align="center">
  <img src="docs/result_images/1.png" width="200" />
  <img src="docs/result_images/2.png" width="200" />
  <img src="docs/result_images/3.png" width="200" />
</p>


## 6. Project Structure

```text
mobile_app/
│
├── lib/
│   ├── main.dart
│   │
│   └── services/
│       └── api_service.dart
│
├── android/
│   └── app/
│       └── src/
│           └── main/
│               └── AndroidManifest.xml
│
├── pubspec.yaml
└── README.md
```

### Main Files

| File | Responsibility |
|---|---|
| `main.dart` | Main application, user interface, gauge, URL input, and result display |
| `services/api_service.dart` | Sends HTTP requests to the FastAPI backend and processes JSON responses |
| `AndroidManifest.xml` | Declares internet permission and allows local HTTP communication during development |
| `pubspec.yaml` | Defines Flutter dependencies and project configuration |

## 7. Installation and Setup

### Prerequisites

- Flutter SDK
- Dart SDK
- Android Studio or another Flutter-compatible IDE
- A physical Android device or Android emulator
- A running PhishGuard FastAPI backend

### Install Dependencies

Navigate to the mobile application directory:

```bash
cd mobile_app
```

Install the project dependencies:

```bash
flutter pub get
```

### Configure the Backend URL

Open:

`lib/services/api_service.dart`

Update the `baseUrl` constant with the address of the machine hosting the backend.

Example for local development:

```dart
static const String baseUrl = 'http://192.168.1.15:8000';
```

Replace the example IP address with your computer's actual network address.

**For physical Android devices:** The phone and computer must be connected to the same Wi-Fi network when using a locally hosted backend.

### Android Configuration

The Android application requires internet permission.

The development configuration also allows HTTP communication with the local backend.

These settings are configured in:

`android/app/src/main/AndroidManifest.xml`

For production deployment, use HTTPS and review the Android network security configuration.

## 8. Running the Application

### Start the Backend

From the main PhishGuard project directory, start FastAPI:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Run the Flutter Application

From the `mobile_app` directory:

```bash
flutter run
```

Make sure the Android device is connected and recognized by Flutter.

## 9. Application Workflow

```text
User enters a URL
        |
        v
   Scan URL button
        |
        v
  Flutter API Service
        |
        v
   FastAPI /analyze
        |
        v
   URL Analysis
        |
        v
   JSON Response
        |
        v
  Update Flutter UI
        |
        v
  +-------------------+
  |    Risk Gauge     |
  |                   |
  |  Risk Analysis    |
  |                   |
  |  Score and Level  |
  +-------------------+
```

## 10. Current Implementation Scope

The current frontend focuses on the core URL scanning workflow and displaying the backend's analysis results.

The implemented functionality includes URL submission, API communication, loading and error states, dynamic risk visualization, and detection explanations.

The application is designed as the mobile interface for the broader PhishGuard phishing detection system.

## 11. Disclaimer

PhishGuard provides automated URL risk assessments. A low-risk result does not guarantee that a website is safe. Users should remain cautious when opening unfamiliar links.
