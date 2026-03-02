import 'package:dio/dio.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import 'package:flutter/foundation.dart';

class KycService {
  static final KycService _instance = KycService._internal();
  factory KycService() => _instance;
  KycService._internal();

  final Dio _dio = Dio(
    BaseOptions(
      baseUrl:
          'http://localhost:8000', // Update with actual backend URL if needed
      connectTimeout: const Duration(seconds: 10),
      receiveTimeout: const Duration(seconds: 30),
    ),
  );

  final _supabase = Supabase.instance.client;

  /// Creates a KYC session and returns the verification URL.
  Future<Map<String, dynamic>> createKycSession() async {
    final user = _supabase.auth.currentUser;
    if (user == null) {
      return {"status": "error", "error": "User not authenticated"};
    }

    try {
      final response = await _dio.post(
        '/kyc/session',
        data: {
          'user_id': user.id,
          'callback_url': null, // Optional: Add your deep link or redirect URL
        },
      );

      if (response.statusCode == 200 || response.statusCode == 201) {
        return {
          "status": "success",
          "session_id": response.data['session_id'],
          "url": response.data['url'],
        };
      } else {
        return {
          "status": "error",
          "error": "Backend error: ${response.statusMessage}",
        };
      }
    } catch (e) {
      debugPrint('Error creating KYC session: $e');
      return {"status": "error", "error": "Connection error: $e"};
    }
  }

  /// Fetches the current KYC status from the user's profile.
  Future<String> getKycStatus() async {
    final user = _supabase.auth.currentUser;
    if (user == null) return 'UNVERIFIED';

    try {
      final response = await _supabase
          .from('profiles')
          .select('kyc_status')
          .eq('id', user.id)
          .single();

      return response['kyc_status'] ?? 'UNVERIFIED';
    } catch (e) {
      debugPrint('Error fetching KYC status: $e');
      return 'UNVERIFIED';
    }
  }

  /// Stream for real-time KYC status updates.
  Stream<String> kycStatusStream() {
    final user = _supabase.auth.currentUser;
    if (user == null) return Stream.value('UNVERIFIED');

    return _supabase
        .from('profiles')
        .stream(primaryKey: ['id'])
        .eq('id', user.id)
        .map((event) => event.first['kyc_status'] ?? 'UNVERIFIED');
  }
}
