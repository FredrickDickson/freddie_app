Introduction

The AI-native identity platform designed to help developers and businesses verify users instantly, fight sophisticated fraud, and reduce costs by up to 70% — without compromising on UX, privacy, or control.
❌ The Problems with Legacy Identity Verification

Before Didit, the identity verification industry was stuck in the past:

    Exorbitant Costs: $1–$3 per check and minimum commitments crushed margins.
    Manual Reviews: Slow, human-based decisioning caused delays and errors.
    Opaque Pricing & Sales Loops: You couldn’t even test without speaking to sales.
    Developer-Hostile Integration: Poor docs, clunky SDKs, weeks-long integrations.
    Bundled, Inflexible Products: Forced to buy features you don’t need via restrictive contracts.
    Not Ready for AI Fraud: Struggling to detect deepfakes, spoofing, and synthetic identities.
    Slow & Painful User Flows: 60–90 second verification flows → users drop off.

✅ Enter Didit V3 — The New Standard for Digital Trust

Our mission is to build the open, modular identity layer of the internet, powered by AI and delivered in a developer-first way.
Principle	What it means for you
AI-Native	Fully automated verifications. Detect spoofs/synthetic fraud in milliseconds.
Developer-First	Open docs, clear pricing, instant sandbox — integrate in hours, not weeks.
Modular & Flexible	Compose workflows à la carte: IDV, AML, NFC, Liveness, Face Match, Age-Check.
Affordable	Free Core KYC. Prepaid credits. Pay only for successful checks. Up to 70% cheaper.
🚀 What You Can Build with Didit

    Seamless user onboarding (KYC / KYB)
    Age & geolocation compliant access
    Fraud-proof face authentication
    AML / politically exposed person screening
    Self-sovereign identity wallets
    Global ID document verification
Quick Start

This guide will take you from zero → first live verification in 3 simple steps.
🎥 Want to see it first?

Watch the full console + integration walkthrough here:
✅ Step 1 — Create Your Free Didit Account

    Go to business.didit.me
    Sign up with your business email and use the magic login link.
    Create your Organization workspace — where your team will manage workflows, API keys, and all verification activity.

✅ Step 2 — Build Your First Verification Workflow

    In the Console → Verifications → Workflows → Create New
    Choose a template:
        KYC – Standard onboarding
        Adaptive Age Verification – Fast selfie check w/ fallback to document
        Biometric Authentication – Password-less selfie login
        Address Verification
    Customize with blocks like Liveness Detection, Face Match, AML, NFC, fallback logic, etc.

✅ Step 3 — Configure Webhook & Copy API Key

    Go to Verifications → Settings → API & Webhooks
    Add your Webhook URL (Didit will post live status updates here)
    Copy your API Key (keep it secure – do not expose it in frontend code)

✅ Step 4 — Start a Verification Session
⚡ Option A — Verification Links (Fastest)

    In Verifications, click the “+” button and select a workflow.
    Generate a secure link or QR code.
    Send URL via email/SMS — or embed it in your product.

Or programmatically: POST /v2/session/ { "workflow_id": "your-workflow-id" }

    🔍

    Tip: You can find your workflow_id inside the console under Verifications → Workflows, where all your workflows are listed — simply copy the ID of the one you want to use.

💻 Option B — Standalone APIs (Advanced)

Call specific endpoints directly from your backend:

    /v2/id-verification/ – ID document check
    /v2/face-match/ – selfie vs ID
    /v2/aml/ – compliance lists
    /v2/passive-liveness/ – deepfake detection
    and more ...

Best for fully custom UI / backend-only flows.
✅ Step 5 — Receive Real-Time Results

Once a session starts, Didit will send webhook events to your endpoint allowing you to sync data without polling.

We send webhooks for the following event types:

    status.updated: Triggered whenever the verification status changes (e.g., from Not Started to In Progress, or from In Review to Approved). This includes the initial webhook sent when a session starts.
    data.updated: Triggered when KYC or POA data is manually updated by a reviewer via the API. This allows you to stay in sync with data corrections or manual reviews.

✅ Step 6 — Manage & Monitor in the Console

    View session progress in real time
    Download PDF / CSV reports for compliance
    Blocklist suspicious IDs or faces
    Manually delete or reject sessions
API Authentication

Didit V2 uses API Keys to authenticate requests and ensure that only authorized applications can access our services. All API requests must include a secret API key sent via an HTTP header. Requests that do not include a valid key, or use an incorrect key, will be rejected with a 401 Unauthorized error status code.
Finding Your API Key

In Didit, API keys are scoped to a specific Application within your account. An Application is a workspace where you can configure workflows and manage verifications for a particular project or environment.

An API key is generated automatically for each Application you create. To find your key:

    Log in to the Didit Business Console.
    Select the Application you want to work with from the dropdown menu at the top.
    Navigate to the Verifications section in the left-hand sidebar.
    Click the Settings icon (⚙️) in the top right corner of the Verifications page.
    Your API Key will be displayed in this section. You can copy it from here.

    🚧
    Your API Key is a Secret Treat your API key like a password. It provides full access to the API on behalf of your Application.

Making Authenticated Requests

To authenticate an API request, you must include your secret API key in the x-api-key HTTP header.

Here is an example of an authenticated request to our Create Session endpoint using cURL:

curl --request POST \
     --url https://verification.didit.me/v2/session/ \
     --header 'accept: application/json' \
     --header 'content-type: application/json' \
     --header 'x-api-key: YOUR_API_KEY' \
     --data '
{
  "workflow_id": "WORKFLOW_ID",
  "vendor_data": "USER_ID",
  "callback": "CALLBACK_URL"
}
'
User Flow

At Didit, we’ve engineered the end-to-end identity verification journey to be fast, frictionless, and fraud-resistant — ensuring you onboard more good users while keeping bad actors out.

This guide explains what a typical end-user experiences when going through an ID Document Check + Liveness Test, and highlights optimization features like smart screen skipping, built-in retries, and actionable feedback, which together dramatically improve completion rates.
🔓 The Free KYC Flow (ID Verification + Liveness + Face Match)

Below is a high-level flow showing every stage, from landing to final outcome.
🔍 Step-by-Step Breakdown
1. Start Screen — Set Expectations

The user lands on a clean, branded screen telling them exactly what will happen next (e.g. “You’ll need your ID and your face”). This boosts confidence and reduces drop-off.
2. Smart Country & Document Selection (Friction Removed)

Normally, the user chooses their country and document type (Passport, ID Card, etc).

    ⚡

    If your workflow is configured for a single document type, this screen is automatically skipped, taking the user straight to capture — making the journey faster.

3. ID Capture with Intelligent Retries

The user is asked to photograph the front of their document.
A. Instant Photo Quality Check (On-device)

Before we submit, Didit instantly checks for glare, blur, cutoff edges, etc.

    ✅ Looks good → continue
    ❌ Problem detected → user is asked if they want to retake, avoiding needless failures

B. Full Backend Validation + Guided Retry Loop

Once the image is submitted for validation:

    If it passes → proceed to liveness

    If it fails, instead of a generic error, we show explicit instructions:
        “Document expired”
        “Unsupported document type”
        “MRZ unreadable – retake in stronger light”

This self-serve retry loop significantly increases pass-through rates.

    See the full list of possible validation outcomes under ID Verification Warnings.

4. Liveness + Face Match Challenge (With Built-in Timeout Retries)

A selfie liveness check ensures a real user is present and prevents replay/deepfake attacks.

If the user doesn’t respond in time (e.g. doesn’t blink or look up), the process retries once automatically instead of hard-failing.
5. Final Outcome

After checks complete, the user is shown one of three screens:
Result	Description
Approved	The ideal outcome. The data from the ID, the liveness and face match, and the verification is successful. The user is informed that they have been verified.
Declined	The system confidently determines that the verification cannot be approved (e.g., a fraudulent document is detected, the liveness test fails definitively, or there is a data mismatch). The user is shown a "Verification failed" screen.
In Review	In some cases, the automated checks may not be able to reach a conclusive decision. Instead of a rejection, the session is flagged for manual review. The user is informed that their submission is under review and they will be notified of the result. This fallback mechanism ensures that legitimate users who have trouble with the automated flow are not unfairly rejected.

✅ Conclusion: by combining smart UX, progressive validation, actionable feedback, and graceful retries, the Didit verification journey keeps good users moving — and keeps bad actors out — without manual intervention.

ID Verification

Didit's ID Verification delivers enterprise-grade document authentication across 130+ languages, 4000+ document types, and 220+ countries and territories.

Powered by cutting-edge AI, computer vision, and biometric technology, our solution ensures fast, accurate, and secure identity verification at scale. Designed to combat fraud, simplify compliance, and enhance user experience, Didit provides a robust and trustworthy platform that meets the highest industry standards.

    Intelligent Capture

    Effortlessly begin the verification process with our intuitive, AI-driven capture system:

    Document Capture: Users upload or photograph their ID documents with real-time assistance:
        Auto-detection of document type and issuing country
        Real-time visual cues for optimal positioning, lighting, and focus
        Automatic capture when conditions are ideal—no manual retries needed
        Supports a wide range of documents: passports, driver’s licenses, national ID cards, and residence permits

    📘
    Why it matters: Our intelligent capture reduces user friction and ensures high-quality submissions on the first attempt, boosting conversion rates and trust.

    Advanced Data Processing

    Extract and validate identity data with unmatched precision:
        Data Extraction: State-of-the-art technology processes all key fields:

            Full name, date of birth, document number, issue/expiry dates, nationality, and more

            High-precision OCR for text recognition

            MRZ (Machine-Readable Zone) parsing and barcode decoding
        Data Validation:
            Cross-references data between visual zones, MRZ, and barcodes for consistency
            Format and pattern matching to detect anomalies
            Real-time queries against government databases (where permitted) for authoritative verification

    📘
    Why it matters: Comprehensive data processing ensures accuracy and eliminates errors, giving you confidence in every verification.

    Advanced Analysis

    Our AI-powered system performs comprehensive checks:
        Document authenticity verification
        Tamper detection and image integrity analysis
        Document liveness detection to prevent fraud from:
            Screen captures of digital documents
            Photos of documents displayed on screens
            Printed document copies
            Manipulated documents with altered portraits
        Security feature validation (holograms, watermarks, etc.)
        Template matching against certified database
    Seamless Results & Integration

    Get actionable insights instantly with flexible delivery options:
        Real-Time Results:
            Immediate updates via an intuitive dashboard
            Instant webhook notifications for automated workflows
            RESTful API for seamless integration into your existing systems
        Comprehensive Reporting:
            Detailed PDF reports with verification outcomes and evidence
            Audit trails for compliance and record-keeping
            Customizable options to align with your operational needs

    📘
    Why it matters: Fast, accessible results empower your team to act quickly while maintaining a secure, auditable process.

Document Requirements

For optimal verification success, documents must meet these standards:
General Requirements

    Government-issued and valid within its configured validity period
    Physically intact (no damage, scratches, or stains obscuring details)
    All critical information (full name, date of birth, MRZ, etc.) clearly legible
    Consistent data across all submitted documents

Image Requirements

    Original, real-time photo (no screenshots, scans, or digital copies)
    Supported formats: JPG, JPEG, PNG, PDF
    Maximum file size: 5MB
    Full-color image with all document corners visible
    Free from glare, shadows, digital editing, or manipulation
    Physical documents required (digital IDs supported only in select regions where officially recognized)

Additional Settings by Country & Document Type

Configure fine-grained rules per country and document type directly from the console. These controls let you tailor acceptance criteria and transcription preferences to your compliance needs.

    Expiration mode: Choose how to handle documents with past expiration dates.
        Reject expired: If the document’s expiration date is earlier than today, mark it as expired and reject.
        Allow expired: Do not flag or block documents with a past expiration date.
    Preferred character format: Select how extracted names and fields should be normalized.
        Prefer Latin characters (A–Z): Example: "Mohammed"
        Prefer original script (non‑Latin): Example: "محمد"
    Regional support & subtypes: Enable documents by region and specify acceptable subtypes when a document type contains many variations.
        Example: For United States driver’s licenses, select the exact subtypes you accept (e.g., Arizona Commercial Driver License, Indiana Operator License (REAL ID), New York Enhanced Driver License, etc.).
        Use the "Accepted subtypes" control to quickly include/exclude many variants (e.g., "128 selected").

    Tip: These settings apply per country and document type, so you can be strict in some markets while more permissive in others.
Document Geolocation

Didit's Document Address Geolocation verification offers a comprehensive solution to validate user addresses efficiently and accurately. Our system leverages advanced AI technology and external data sources to ensure the authenticity and validity of address information.

    Capture

    Users upload an image of their document with their address information
    Support for multiple document types (passports, IDs, permits)
    Multi-language and format support
    Our advanced AI extracts the data from the document

    Data Extraction

    The address is validated with different sources and geolocated by IP
    Integration with Google Maps and OpenStreetMap
    Component-level address validation
    Fictitious address detection to avoid possible fraud

    Analysis

    A full report is generated on the validation status
    Detailed verification results with standardized outputs
    Comprehensive verification reports
    Results can be received via dashboard, webhooks or API

    📘
    Our system supports global address formats and provides standardized outputs regardless of the input document type or region.

Report Structure

The Document Geolocation report returns a JSON object with a root-level address field containing all verification results.
Core Response Fields

interface DocumentGeolocationResponse {
  address: string;
  parsed_address: {
    id: string;
    label: string;
    street_1: string;
    street_2: string | null;
    city: string;
    region: string;
    postal_code: string;
    raw_results: {
      geometry: {
        location: {
          lat: number;
          lng: number;
        };
        location_type: string;
        viewport: {
          northeast: {
            lat: number;
            lng: number;
          };
          southwest: {
            lat: number;
            lng: number;
          };
        };
      };
      formatted_address: string;
    };
  };
}

Response Fields
Address Information

    address: Complete address as extracted from document
    parsed_address.street_1: Primary street information
    parsed_address.street_2: Secondary street information
    parsed_address.city: City name
    parsed_address.region: State or region
    parsed_address.postal_code: ZIP or postal code

Geolocation Data

    raw_results.geometry.location: Precise coordinates
    raw_results.location_type: Accuracy level of geolocation
    raw_results.viewport: Coordinate boundaries
    raw_results.formatted_address: Standardized address format

Sample JSON Response

{
  "address": "Avda de Madrid 34, Madrid, Madrid",
  "parsed_address": {
    "id": "7c6280a2-fb6a-4258-93d5-2ac987cbc6ba",
    "city": "Madrid",
    "label": "Spain ID Card Address",
    "region": "Madrid",
    "street_1": "Avda de Madrid 34",
    "street_2": null,
    "postal_code": "28822",
    "raw_results": {
      "geometry": {
        "location": {
          "lat": 37.4222804,
          "lng": -122.0843428
        },
        "location_type": "ROOFTOP",
        "viewport": {
          "northeast": {
            "lat": 37.4237349802915,
            "lng": -122.083183169709
          },
          "southwest": {
            "lat": 37.4210370197085,
            "lng": -122.085881130292
          }
        }
      },
      "formatted_address": "Avda de Madrid 34, Madrid, Madrid 28822, Spain"
    }
  }
}
Security and Privacy Considerations

Address information extracted from documents should be handled with appropriate security measures and in compliance with relevant data protection regulations. Implement proper access controls and data retention policies for this sensitive information.