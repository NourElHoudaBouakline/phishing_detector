import 'package:flutter/material.dart';

import 'services/api_service.dart';

import 'dart:math' as math;

void main() {
  runApp(const PhishGuardApp());
}

// ============================================================
// 1. ROOT OF THE APPLICATION
// ============================================================

class PhishGuardApp extends StatelessWidget {
  const PhishGuardApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,

      // Application name
      title: 'PhishGuard',

      // Define the general theme of the application
      theme: ThemeData(
        brightness: Brightness.dark,
        scaffoldBackgroundColor: Colors.black,
        fontFamily: 'Roboto',
      ),

      // The first screen displayed when the application starts
      home: const ScanPage(),
    );
  }
}

// ============================================================
// 2. MAIN SCAN SCREEN
// ============================================================

class ScanPage extends StatefulWidget {
  const ScanPage({super.key});

  @override
  State<ScanPage> createState() => _ScanPageState();
}

class _ScanPageState extends State<ScanPage> {
  // Controls the text written inside the URL field.
  final TextEditingController urlController = TextEditingController();

  @override
  void dispose() {
    // Release the controller when this screen is removed.
    urlController.dispose();
    super.dispose();
  }

  // Instance of the API service to send requests to the backend.
  // Handles communication with the FastAPI backend.
  final ApiService apiService = ApiService();

  // Stores the URL analysis returned by the backend.
  Map<String, dynamic>? analysisResult;

  // Stores an error message if the request fails.
  String? errorMessage;

  // Indicates whether an analysis request is running.
  bool isLoading = false;
  Future<void> scanUrl() async {
    // Read the URL entered by the user.
    final url = urlController.text.trim();

    // Do not send an empty URL.
    if (url.isEmpty) {
      ScaffoldMessenger.of(context)
          .showSnackBar(const SnackBar(content: Text('Please enter an URL')));
      return;
    }

    // Update the interface before sending the request.
    setState(() {
      isLoading = true;
      analysisResult = null;
      errorMessage = null;
    });

    try {
      // Send the URL to FastAPI and wait for the result.
      final result = await apiService.analyzeUrl(url);

      if (!mounted) return;

      setState(() {
        analysisResult = result;
      });
    } catch (e) {
      if (!mounted) return;

      setState(() {
        errorMessage = e.toString();
      });
    } finally {
      if (!mounted) return;

      setState(() {
        isLoading = false;
      });
    }
  }

  // ====== risk analysis card widget ======
  Widget buildRiskAnalysisCard() {
    final reasons = analysisResult?['reasons'] as List<dynamic>? ?? [];

    return Container(
      width: double.infinity,
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(
        color: const Color(0xFF1C1C1E),
        borderRadius: BorderRadius.circular(16),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Text(
            'Risk Analysis',
            style: TextStyle(
              color: Colors.white,
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),

          const SizedBox(height: 16),

          if (analysisResult == null)
            const Text(
              'Scan a URL to see the analysis.',
              style: TextStyle(color: Colors.white70),
            )
          else if (reasons.isEmpty)
            const Text(
              'No suspicious indicators detected.',
              style: TextStyle(color: Colors.green),
            )
          else
            ...reasons.map(
              (reason) => Padding(
                padding: const EdgeInsets.only(bottom: 12),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    const Icon(
                      Icons.warning_amber_rounded,
                      color: Colors.orange,
                      size: 20,
                    ),

                    const SizedBox(width: 10),

                    Expanded(
                      child: Text(
                        reason.toString(),
                        style: const TextStyle(
                          color: Colors.white70,
                          fontSize: 14,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
        ],
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: Colors.black,

      // SafeArea prevents content from overlapping
      // the phone's status bar and screen edges.
      body: SafeArea(
        child: SingleChildScrollView(
          // Allows the screen to scroll when content
          // is taller than the available screen.
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 12),

            child: Column(
              children: [
                const SizedBox(height: 15),

                // ------------------------------------------------
                // SECURITY GAUGE
                // ------------------------------------------------
                SecurityGauge(level: analysisResult?['level'] ?? 'low'),

                const SizedBox(height: 25),

                // ------------------------------------------------
                // URL INPUT FIELD
                // ------------------------------------------------
                Align(
                  alignment: Alignment.centerLeft,
                  child: Padding(
                    padding: const EdgeInsets.only(left: 12),
                    child: Text(
                      'Link',
                      style: TextStyle(
                        color: Colors.grey.shade400,
                        fontSize: 10,
                      ),
                    ),
                  ),
                ),

                const SizedBox(height: 4),

                Container(
                  height: 55,
                  padding: const EdgeInsets.symmetric(horizontal: 15),

                  decoration: BoxDecoration(
                    color: Colors.black,
                    borderRadius: BorderRadius.circular(30),
                    border: Border.all(color: Colors.grey.shade600, width: 1.5),
                  ),

                  child: Row(
                    children: [
                      Expanded(
                        child: TextField(
                          controller: urlController,

                          // Text color
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12,
                          ),

                          // Hint shown when the field is empty
                          decoration: const InputDecoration(
                            hintText: 'Enter a URL',
                            hintStyle: TextStyle(color: Colors.grey),

                            // Remove TextField's default underline
                            border: InputBorder.none,
                          ),

                          // Use a keyboard appropriate for URL entry
                          keyboardType: TextInputType.url,
                        ),
                      ),

                      // Search icon
                      const Icon(Icons.search, color: Colors.white, size: 22),
                    ],
                  ),
                ),

                const SizedBox(height: 22),

                // ------------------------------------------------
                // SCAN BUTTON
                // ------------------------------------------------
                SizedBox(
                  width: double.infinity,
                  height: 55,

                  child: ElevatedButton(
                    onPressed: isLoading ? null : scanUrl,

                    style: ElevatedButton.styleFrom(
                      backgroundColor: const Color(0xFF2363B5),
                      foregroundColor: Colors.white,
                      shape: RoundedRectangleBorder(
                        borderRadius: BorderRadius.circular(22),
                      ),
                    ),
                    child: isLoading
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(
                              color: Colors.white,
                              strokeWidth: 2.5,
                            ),
                          )
                        : const Text(
                            'SCAN NOW',
                            style: TextStyle(fontSize: 13),
                            textAlign: TextAlign.center,
                          ),
                  ),
                ),

                const SizedBox(height: 18),

                if (errorMessage != null)
                  Text(
                    errorMessage!,
                    style: const TextStyle(color: Colors.red),
                  ),

                if (analysisResult != null) ...[
                  Text(
                    'Risk Level: ${analysisResult!['level']}',
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),

                  Text(
                    'Score: ${analysisResult!['score']}',
                    style: const TextStyle(color: Colors.white),
                  ),

                  const SizedBox(height: 8),
                ],

                // RISK ANALYSIS CARD
                const SizedBox(height: 20),
                buildRiskAnalysisCard(),
                const SizedBox(height: 20),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// ============================================================
// 3. REUSABLE ANALYSIS ROW
// ============================================================

class AnalysisRow extends StatelessWidget {
  // Data that changes for every row
  final String title;
  final String value;

  const AnalysisRow({super.key, required this.title, required this.value});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 12),

      // Separates each row with a thin line
      decoration: BoxDecoration(
        border: Border(
          bottom: BorderSide(color: Colors.grey.shade800, width: 0.8),
        ),
      ),

      child: Row(
        children: [
          // Left side: information name
          Expanded(
            child: Text(
              title,
              style: const TextStyle(color: Colors.white, fontSize: 12),
            ),
          ),

          // Right side: information value
          Expanded(
            child: Text(
              value,
              style: const TextStyle(color: Color(0xFF69A75A), fontSize: 12),
            ),
          ),
        ],
      ),
    );
  }
}

// ============================================================
// 4. CUSTOM SECURITY GAUGE
// ============================================================

class SecurityGauge extends StatelessWidget {
  final String level;

  const SecurityGauge({super.key, this.level = 'low'});

  @override
  Widget build(BuildContext context) {
    // Needle angle in degrees, pointing at the middle of each section.
    // Arc starts at 135° and sweeps 270° clockwise:
    // green 135–225, orange 225–315, red 315–405.
    double needleAngle;
    Color riskColor;
    String riskLabel;

    switch (level.toLowerCase()) {
      case 'high':
        needleAngle = 360;
        riskColor = const Color.fromARGB(255, 209, 7, 68);
        riskLabel = 'High Risk';
        break;
      case 'medium':
        needleAngle = 270;
        riskColor = const Color(0xFFFFA63B);
        riskLabel = 'Medium Risk';
        break;
      default:
        needleAngle = 180;
        riskColor = const Color(0xFF48C53D);
        riskLabel = 'Low Risk';
    }

    return Column(
      children: [
        SizedBox(
          height: 170,
          width: 260,
          child: CustomPaint(
            painter: GaugePainter(
              needleAngle: needleAngle,
              needleColor: riskColor,
            ),
          ),
        ),
        const SizedBox(height: 8),
        Text(
          riskLabel,
          style: TextStyle(
            color: riskColor,
            fontSize: 20,
            fontWeight: FontWeight.bold,
          ),
        ),
      ],
    );
  }
}

// ============================================================
// 5. GAUGE DRAWING LOGIC
// ============================================================

class GaugePainter extends CustomPainter {
  // Needle direction in degrees.
  final double needleAngle;
  final Color needleColor;

  const GaugePainter({required this.needleAngle, required this.needleColor});

  @override
  void paint(Canvas canvas, Size size) {
    final center = Offset(size.width / 2, size.height * 0.60);
    final radius = size.width * 0.40;
    const strokeWidth = 50.0;

    final green = const Color(0xFF48C53D);
    final orange = const Color(0xFFFFA63B);
    final red = const Color.fromARGB(255, 209, 7, 68);

    const startAngle = 135 * math.pi / 180;
    const totalSweep = 270 * math.pi / 180;
    const sectionSweep = totalSweep / 3;
    const gap = 0.06;

    final colors = [green, orange, red];

    // Three arc segments
    for (int i = 0; i < 3; i++) {
      final paint = Paint()
        ..color = colors[i]
        ..style = PaintingStyle.stroke
        ..strokeWidth = strokeWidth
        ..strokeCap = StrokeCap.butt;

      canvas.drawArc(
        Rect.fromCircle(center: center, radius: radius),
        startAngle + i * sectionSweep,
        sectionSweep - gap,
        false,
        paint,
      );
    }

    // ---------------- NEEDLE ----------------
    // Convert degrees to radians, then to x/y coordinates.
    final needleRad = needleAngle * math.pi / 180;
    final needleLength = radius * 0.72;

    final needleEnd = Offset(
      center.dx + needleLength * math.cos(needleRad),
      center.dy + needleLength * math.sin(needleRad),
    );

    final needlePaint = Paint()
      ..color = needleColor
      ..style = PaintingStyle.stroke
      ..strokeWidth = 6
      ..strokeCap = StrokeCap.round;

    canvas.drawLine(center, needleEnd, needlePaint);

    // Needle hub
    canvas.drawCircle(center, 19, Paint()..color = Colors.white);
    canvas.drawCircle(center, 14, Paint()..color = const Color(0xFFD5D5D5));
  }

  @override
  bool shouldRepaint(covariant GaugePainter oldDelegate) {
    return oldDelegate.needleAngle != needleAngle ||
        oldDelegate.needleColor != needleColor;
  }
}
