# Evidence Ledger JSON Schema (`evidence-ledger.json`)

Every AppAutopsy analysis, comparison, or blueprint run emits a machine-readable `evidence-ledger.json` alongside `report.md` and `index.html`. This guarantees every claim, metric, state diagram node, and financial estimate is traceable to real evidence or clearly marked as a modeled assumption.

## Top-Level Structure

```json
{
  "schema_version": "0.2.0",
  "report_type": "analysis | comparison | blueprint",
  "title": "Human-readable report title",
  "generated_at": "2026-12-02T10:35:00Z",
  "build_fingerprint": {
    "target": "com.example.app",
    "platform": "android | ios | web | multi",
    "version": "2.4.1",
    "sha256": "<hex-sha256-or-null>",
    "artifact_path": "base.apk"
  },
  "authenticity": {
    "observed_pct": 68,
    "inferred_pct": 20,
    "unknown_pct": 12,
    "tools_used": ["adb", "store-intel", "browser"],
    "tools_unavailable": ["REA MCP"],
    "limitations": ["Release APK uses R8/ProGuard obfuscation in billing package."]
  },
  "apps": [
    {
      "id": "app_a",
      "name": "Example App",
      "package_or_url": "com.example.app",
      "platform": "android",
      "store_metrics": {
        "store_url": "https://play.google.com/store/apps/details?id=com.example.app",
        "fetched_at": "2026-12-02T10:35:00Z",
        "installs_label": "1M+",
        "installs_min": 1000000,
        "rating": 4.3,
        "rating_count": 18420,
        "iap_range": "$4.99 - $99.99",
        "last_updated": "2026-11-10",
        "developer": "Example Inc.",
        "category": "Productivity"
      },
      "financial_model": {
        "layer_a_cited": null,
        "layer_b_modeled": {
          "status": "modeled_estimate",
          "confidence": "low-medium",
          "monthly_gross_conservative_usd": 12000,
          "monthly_gross_base_usd": 28000,
          "monthly_gross_optimistic_usd": 54000,
          "formula": "estimated_active_users * conversion_rate * blended_arpu",
          "assumptions": {
            "estimated_active_users": 140000,
            "conversion_rate": 0.02,
            "blended_arpu_usd": 10.0
          }
        }
      },
      "review_pain_points": [
        {
          "theme": "Aggressive Paywall / Trial Lock",
          "share_pct": 34,
          "sample_count": 17,
          "quotes": ["Charges immediately before letting me test core feature."],
          "evidence_id": "EV-REV-01"
        }
      ]
    }
  ],
  "feature_matrix": [
    {
      "feature": "Offline Sync",
      "category": "Core Logic",
      "impact_class": "Growth Driver | Table Stakes | High-Friction Risk | Low Impact",
      "impact_score": 88,
      "friction_score": 25,
      "adoption_rate": "2/3 apps",
      "review_signal": "+18% positive mentions when present; 29% 1-star complaints when missing",
      "statuses": {
        "app_a": "present",
        "app_b": "not observed"
      },
      "evidence_ids": ["EV-04", "EV-REV-02"]
    }
  ],
  "diagrams": {
    "journey_mermaid": "flowchart LR\n  A[\"Onboarding [EV-01]\"] --> B[\"Paywall [EV-02]\"]",
    "architecture_mermaid": "flowchart TD\n  C[\"Mobile Client\"] --> D[\"REST API [EV-05]\"]"
  },
  "blueprint": {
    "opportunity_scorecard": {
      "demand_strength": 82,
      "competition_difficulty": 64,
      "user_dissatisfaction": 78,
      "monetization_clarity": 85
    },
    "mvp_items": [
      {
        "priority": "Must-Have",
        "title": "Offline-first local sync",
        "rationale": "Addresses top 1-star complaint in 2/3 competitors",
        "evidence_ids": ["EV-REV-02"]
      }
    ],
    "economics": {
      "monthly_fixed_cost_usd": 1500,
      "price_per_user_usd": 12,
      "variable_cost_per_user_usd": 1.5,
      "estimated_cac_usd": 18,
      "monthly_churn_rate": 0.06,
      "projections_12m": [
        {"month": 1, "conservative_usd": 600, "base_usd": 1200, "optimistic_usd": 2400}
      ]
    }
  },
  "evidence": [
    {
      "id": "EV-01",
      "status": "observed | inferred | unknown",
      "confidence": "high | medium | low",
      "title": "Onboarding & Auth Flow",
      "source_ref": "AndroidManifest.xml:L34",
      "snippet": "<activity android:name=\".ui.OnboardingActivity\" />",
      "limitation": "None"
    }
  ]
}
```
