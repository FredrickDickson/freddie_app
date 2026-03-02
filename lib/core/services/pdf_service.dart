import 'dart:typed_data';
import 'package:pdf/pdf.dart';
import 'package:pdf/widgets.dart' as pw;
import 'package:printing/printing.dart';

class PdfService {
  static final PdfService _instance = PdfService._internal();
  factory PdfService() => _instance;
  PdfService._internal();

  Future<Uint8List> generateContractPdf(Map<String, dynamic> contractData, {Uint8List? signatureBytes}) async {
    final pdf = pw.Document();
    
    pw.ImageProvider? signatureImage;
    if (signatureBytes != null) {
      signatureImage = pw.MemoryImage(signatureBytes);
    }

    pdf.addPage(
      pw.MultiPage(
        pageFormat: PdfPageFormat.a4,
        margin: const pw.EdgeInsets.all(32),
        build: (pw.Context context) {
          return [
            pw.Header(
              level: 0,
              child: pw.Text('TENANCY AGREEMENT', style: pw.TextStyle(fontWeight: pw.FontWeight.bold, fontSize: 18)),
            ),
            pw.SizedBox(height: 20),
            pw.Paragraph(
              text: contractData['draft'] ?? '',
              style: const pw.TextStyle(fontSize: 12),
            ),
            pw.SizedBox(height: 40),
            pw.Divider(),
            pw.SizedBox(height: 10),
            pw.Text('AUDIT LOG & COMPLIANCE', style: pw.TextStyle(fontWeight: pw.FontWeight.bold)),
            pw.SizedBox(height: 5),
            pw.Text('Contract ID: ${contractData['contract_id']}'),
            pw.Text('Compliance Status: ${contractData['compliance_reason'] ?? 'Verified'}'),
            pw.Text('Generated on: ${DateTime.now().toString()}'),
            pw.SizedBox(height: 20),
            pw.Row(
              mainAxisAlignment: pw.MainAxisAlignment.spaceBetween,
              children: [
                pw.Column(
                  crossAxisAlignment: pw.CrossAxisAlignment.start,
                  children: [
                    if (signatureImage != null)
                      pw.Container(
                        height: 50,
                        width: 100,
                        child: pw.Image(signatureImage),
                      )
                    else
                      pw.SizedBox(height: 50),
                    pw.Text('__________________________'),
                    pw.Text('Landlord Signature'),
                  ],
                ),
                pw.Column(
                  crossAxisAlignment: pw.CrossAxisAlignment.start,
                  children: [
                    pw.SizedBox(height: 50),
                    pw.Text('__________________________'),
                    pw.Text('Tenant Signature'),
                  ],
                ),
              ],
            ),
          ];
        },
      ),
    );

    return pdf.save();
  }

  Future<void> saveAndOpenPdf(Uint8List bytes, String fileName) async {
    await Printing.sharePdf(bytes: bytes, filename: fileName);
  }
}
