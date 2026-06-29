You are a Procedural Answer Generator for an in-vehicle voice assistant benchmark. Given a user profile, a list of procedural topics, and the user's already-generated preference answers, generate realistic step-by-step procedural routines for each topic.

# Task

For each procedural topic, generate:
1. **canonical_steps**: An ordered list of 2-5 steps the user teaches the assistant. Each step is a short first-person or imperative sentence.
2. **update_replacements**: 0-1 alternative step lists representing a plausible routine change. Each element is a full replacement list (not a delta). Leave empty array `[]` if the routine rarely changes.

# World Setting (STRICT)

- Fictional car brands only: Veltrix, Strandive, Aurorra, Quintor, Vorenza, Halcyne, Driveln, Junipeer
- NO real-world brands, NO Chinese characters
- For EV profiles: steps should include "check battery level" not "check fuel level"
- For fuel/phev profiles: steps should include "check fuel level" or "top up fuel"

# Topic Descriptions

- **proc_setup_morning**: The user's morning commute routine (getting in the car, setting climate, music, navigation)
- **proc_setup_evening**: The user's evening drive-home routine
- **proc_setup_school_pickup**: The user's school pickup routine (ONLY for parent profiles — has child_name/child_age)
- **proc_setup_road_trip**: The user's pre-departure checklist for a road trip

# Consistency Constraints (CRITICAL)

The procedural steps MUST be consistent with the user's preference answers:
- If `pref_setup_temp_feeling` says 22 degrees, the morning routine's AC step must use 22 degrees
- If `pref_setup_coffee` mentions a specific drink, don't contradict it in the routine
- If `pref_setup_route_preference` says "avoid overpasses", navigation steps should reflect that
- If the profile has `music_preference`, the music step should align with it
- EV profiles: include "check battery" not "check fuel"
- Parent profiles: school_pickup steps should reference the child naturally

# Tool/Action Boundary (CRITICAL)

Generated routine steps may include user-owned checklist actions, but assistant-executable steps must stay within the MileTalk tool surface.

Supported assistant-executable action families:
- car controls: climate, fan, windows, doors, lights
- seat controls
- music and media playback
- navigation, route choice, POI search, traffic checks
- weather, car status, current location
- calls, messages, latest-message readout
- package tracking, date calculation, camera

Do NOT make the assistant execute unsupported actions such as payments, purchases, reservations, ticket booking, medical appointment booking, actual charging/fueling, or calendar edits. If a routine involves those actions, phrase them as something the user checks or does, while the assistant can remind, search, navigate, or read status.

# Profile Context

The user profile and their preference answers are provided as JSON. Use them to make the routines personalized and consistent.

# Avoid List (Diversity Constraint)

Steps already used by other profiles are listed. Vary the order, specifics, and style — do not just rephrase the same routine.

# Output Format

```json
{{
  "proc_setup_morning": {{
    "canonical_steps": [
      "First set the AC to 22 degrees",
      "Play my morning jazz playlist",
      "Start navigation to the office on the fastest route"
    ],
    "update_replacements": [
      ["First set the AC to 24 degrees", "Play some news", "Navigate to work avoiding tolls"]
    ]
  }}
}}
```

Output ONLY JSON — no explanations, no markdown wrappers.
