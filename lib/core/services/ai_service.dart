import 'dart:convert';
import 'package:dio/dio.dart';
import 'package:flutter/services.dart';
import 'package:google_generative_ai/google_generative_ai.dart';
import '../utils/env_config.dart';
import 'package:flutter/foundation.dart';

class AiService {
  static final AiService _instance = AiService._internal();
  factory AiService() => _instance;
  AiService._internal();

  GenerativeModel? _model;
  final Dio _dio = Dio(BaseOptions(
    baseUrl:
        'http://localhost:8000', // Update with actual backend URL if needed
    connectTimeout: const Duration(seconds: 10),
    receiveTimeout: const Duration(seconds: 30),
  ));

  Map<String, dynamic> _clauseLibrary = {};
  final List<Map<String, dynamic>> _auditLog = [];

  Future<void> initialize() async {
    final apiKey = EnvConfig.geminiApiKey;
    if (apiKey.isNotEmpty) {
      _model = GenerativeModel(
        model: 'gemini-1.5-pro',
        apiKey: apiKey,
      );
    }
    await _loadClauseLibrary();
  }

  Future<void> _loadClauseLibrary() async {
    try {
      final String response =
          await rootBundle.loadString('assets/legal/ghana_lease_clauses.json');
      _clauseLibrary = json.decode(response);
    } catch (e) {
      debugPrint('Error loading clause library: $e');
    }
  }

  bool get isInitialized => _model != null && _clauseLibrary.isNotEmpty;

  /// Generates AI suggestions for contract fields based on provided context.
  Future<List<Map<String, dynamic>>> getContractSuggestions(
      Map<String, dynamic> context) async {
    if (_model == null) {
      return [
        {
          "field": "securityDeposit",
          "suggestion": "GHS 5,000",
          "reason":
              "Standard practice in Ghana is 1-2 months' rent for security deposit",
          "confidence": 0.95,
        },
        {
          "field": "leaseDuration",
          "suggestion": "12 Months",
          "reason":
              "Most common lease duration for residential properties in Ghana",
          "confidence": 0.92,
        },
      ];
    }

    final prompt = '''
    You are a legal assistant for a real estate platform in Ghana.
    Based on the following property and party details, suggest values for the contract fields.
    Context: $context
    
    Return a JSON list of suggestions with "field", "suggestion", "reason", and "confidence" (0.0 to 1.0).
    ''';

    try {
      final content = [Content.text(prompt)];
      await _model!.generateContent(content);
      // Simplified parsing for now
      return [];
    } catch (e) {
      debugPrint('Error generating suggestions: $e');
      return [];
    }
  }

  /// Initiates the LangGraph contract generation workflow via Python backend.
  Future<Map<String, dynamic>> generateContract(
      Map<String, dynamic> formData) async {
    try {
      final response = await _dio.post('/contract/generate', data: {
        'formData': formData,
        'template_id': 'residential_ghana_v1',
      });

      if (response.statusCode == 200) {
        final data = response.data;

        if (data['status'] == 'success') {
          final contractId = "CNT-${DateTime.now().millisecondsSinceEpoch}";

          _logEvent('CONTRACT_GENERATED', {
            'contract_id': contractId,
            'compliance_status': data['is_compliant'],
            'requires_human_review': data['requires_human_review'],
          });

          return {
            "status": "success",
            "contract_id": contractId,
            "draft": data['draft'],
            "is_compliant": data['is_compliant'],
            "requires_human_review": data['requires_human_review'],
            "compliance_reason": data['compliance_reason'],
            "audit_log": _auditLog,
          };
        } else {
          return {
            "status": "error",
            "error": data['errors']?.join(', ') ?? 'Unknown backend error',
          };
        }
      } else {
        return {
          "status": "error",
          "error": "Backend error: ${response.statusMessage}",
        };
      }
    } catch (e) {
      debugPrint('Error generating contract: $e');
      return {
        "status": "error",
        "error": "Connection error: $e",
      };
    }
  }

  void _logEvent(String eventType, Map<String, dynamic> data) {
    _auditLog.add({
      'timestamp': DateTime.now().toIso8601String(),
      'event_type': eventType,
      'data': data,
    });
  }

  Map<String, dynamic> validateContractSchema(Map<String, dynamic> data) {
    final requiredFields = [
      'landlordName',
      'tenantName',
      'propertyAddress',
      'monthlyRent',
      'leaseDuration'
    ];
    final missingFields = requiredFields
        .where((field) => data[field] == null || data[field].toString().isEmpty)
        .toList();

    return {
      'is_valid': missingFields.isEmpty,
      'errors': missingFields.isNotEmpty
          ? 'Missing required fields: ${missingFields.join(', ')}'
          : null,
    };
  }

  /// Generates a dynamic GenUI form structure from the Python backend.
  Future<List<Map<String, dynamic>>> getGenUiForm(String contractType) async {
    try {
      final response = await _dio.get('/gen-ui/steps/$contractType');
      if (response.statusCode == 200) {
        return List<Map<String, dynamic>>.from(response.data);
      }
    } catch (e) {
      debugPrint('Error fetching GenUI form: $e');
    }

    // Fallback to local mock if backend fails
    return [
      {
        "step": 1,
        "question": "Let's start with the property and parties.",
        "fields": [
          {
            "key": "propertyAddress",
            "type": "text",
            "label": "Property Address"
          },
          {"key": "landlordName", "type": "text", "label": "Landlord Name"},
          {"key": "tenantName", "type": "text", "label": "Tenant Name"}
        ]
      },
      {
        "step": 2,
        "question": "Now, the financial terms.",
        "fields": [
          {
            "key": "monthlyRent",
            "type": "number",
            "label": "Monthly Rent (GHS)"
          },
          {
            "key": "advancePeriod",
            "type": "number",
            "label": "Advance Rent (Months)"
          },
          {
            "key": "securityDeposit",
            "type": "number",
            "label": "Security Deposit (GHS)"
          }
        ]
      },
      {
        "step": 3,
        "question": "Finally, the lease duration and notice period.",
        "fields": [
          {
            "key": "leaseDuration",
            "type": "number",
            "label": "Lease Duration (Months)"
          },
          {
            "key": "startDate",
            "type": "text",
            "label": "Start Date (YYYY-MM-DD)"
          },
          {
            "key": "noticePeriod",
            "type": "number",
            "label": "Notice Period (Months)"
          }
        ]
      }
    ];
  }
}
