import 'package:flutter/material.dart';
import 'package:sizer/sizer.dart';

import '../../../core/app_export.dart';
import '../../../core/services/pdf_service.dart';
import '../../../widgets/custom_icon_widget.dart';

/// Contract preview widget
/// Displays formatted contract with zoom and navigation
class ContractPreviewWidget extends StatefulWidget {
  final Map<String, dynamic> contractData;

  const ContractPreviewWidget({
    super.key,
    required this.contractData,
  });

  @override
  State<ContractPreviewWidget> createState() => _ContractPreviewWidgetState();
}

class _ContractPreviewWidgetState extends State<ContractPreviewWidget> {
  final ScrollController _scrollController = ScrollController();
  double _textScale = 1.0;

  String _getContractTitle() {
    return 'RESIDENTIAL LEASE AGREEMENT';
  }


  void _zoomIn() {
    setState(() {
      _textScale = (_textScale + 0.1).clamp(0.8, 2.0);
    });
  }

  void _zoomOut() {
    setState(() {
      _textScale = (_textScale - 0.1).clamp(0.8, 2.0);
    });
  }


  @override
  void dispose() {
    _scrollController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Column(
      children: [
        Container(
          padding: EdgeInsets.symmetric(horizontal: 4.w, vertical: 2.h),
          decoration: BoxDecoration(
            color: theme.colorScheme.surface,
            border: Border(
              bottom: BorderSide(
                color: theme.colorScheme.outline.withValues(alpha: 0.2),
              ),
            ),
          ),
          child: Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Text(
                'Contract Preview',
                style: theme.textTheme.titleMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
              Row(
                children: [
                  IconButton(
                    icon: CustomIconWidget(
                      iconName: 'zoom_out',
                      color: theme.colorScheme.onSurface,
                      size: 5.w,
                    ),
                    onPressed: _zoomOut,
                  ),
                  Text(
                    '${(_textScale * 100).toInt()}%',
                    style: theme.textTheme.labelMedium,
                  ),
                  IconButton(
                    icon: CustomIconWidget(
                      iconName: 'zoom_in',
                      color: theme.colorScheme.onSurface,
                      size: 5.w,
                    ),
                    onPressed: _zoomIn,
                  ),
                  IconButton(
                    icon: CustomIconWidget(
                      iconName: 'download',
                      color: theme.colorScheme.primary,
                      size: 5.w,
                    ),
                    onPressed: () async {
                      final bytes = await PdfService().generateContractPdf(widget.contractData);
                      await PdfService().saveAndOpenPdf(bytes, 'Contract_${widget.contractData['contract_id']}.pdf');
                    },
                  ),
                ],
              ),
            ],
          ),
        ),
        Expanded(
          child: SingleChildScrollView(
            controller: _scrollController,
            padding: EdgeInsets.all(4.w),
            child: Container(
              padding: EdgeInsets.all(4.w),
              decoration: BoxDecoration(
                color: theme.colorScheme.surface,
                borderRadius: BorderRadius.circular(12),
                border: Border.all(
                  color: theme.colorScheme.outline.withValues(alpha: 0.2),
                ),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Center(
                    child: Column(
                      children: [
                        CustomIconWidget(
                          iconName: 'description',
                          color: theme.colorScheme.primary,
                          size: 12.w,
                        ),
                        SizedBox(height: 2.h),
                        Text(
                          _getContractTitle(),
                          style: theme.textTheme.titleLarge?.copyWith(
                            fontWeight: FontWeight.w700,
                            fontSize: (16 * _textScale).sp,
                          ),
                          textAlign: TextAlign.center,
                        ),
                        SizedBox(height: 1.h),
                        Container(
                          padding: EdgeInsets.symmetric(
                            horizontal: 3.w,
                            vertical: 1.h,
                          ),
                          decoration: BoxDecoration(
                            color: const Color(
                              0xFF2D5A27,
                            ).withValues(alpha: 0.1),
                            borderRadius: BorderRadius.circular(20),
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              CustomIconWidget(
                                iconName: 'verified',
                                color: const Color(0xFF2D5A27),
                                size: 4.w,
                              ),
                              SizedBox(width: 1.w),
                              Text(
                                'AI-Generated & Blockchain Verified',
                                style: theme.textTheme.labelSmall?.copyWith(
                                  color: const Color(0xFF2D5A27),
                                  fontWeight: FontWeight.w600,
                                  fontSize: (10 * _textScale).sp,
                                ),
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                  SizedBox(height: 4.h),
                  Text(
                    widget.contractData['draft'] ?? 'No draft available',
                    style: theme.textTheme.bodyMedium?.copyWith(
                      fontSize: (14 * _textScale).sp,
                      height: 1.6,
                    ),
                  ),
                  SizedBox(height: 4.h),
                  Container(
                    padding: EdgeInsets.all(3.w),
                    decoration: BoxDecoration(
                      color: const Color(0xFFE8B931).withValues(alpha: 0.1),
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: const Color(0xFFE8B931).withValues(alpha: 0.3),
                      ),
                    ),
                    child: Row(
                      children: [
                        CustomIconWidget(
                          iconName: 'info',
                          color: const Color(0xFFE8B931),
                          size: 5.w,
                        ),
                        SizedBox(width: 2.w),
                        Expanded(
                          child: Text(
                            'This contract is legally binding once signed by both parties. Please review carefully before proceeding.',
                            style: theme.textTheme.bodySmall?.copyWith(
                              color: theme.colorScheme.onSurfaceVariant,
                              fontSize: (12 * _textScale).sp,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }
}
