// This file contain the code responsible for sending requestes to FastAPI

import 'dart:convert';

import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'https://phishing-detector-2l56.onrender.com';

  // Send a URL to the backend and receive its analysis.
  Future<Map<String, dynamic>> analyzeUrl(String url) async {
    final uri = Uri.parse('$baseUrl/analyze');

    final response = await http.post(
      uri,
      headers: {'Content-Type': 'application/json'},
      body: jsonEncode({'url': url}),
    );

    // Convert the JSON response into a Dart Map.
    if (response.statusCode == 200) {
      return jsonDecode(response.body) as Map<String, dynamic>;
    }

    // Report an error if the backend rejects the request.
    throw Exception(
      'Analysis failed: ${response.statusCode} - ${response.body}',
    );
  }
}
