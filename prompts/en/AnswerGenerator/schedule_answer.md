You are a Schedule Answer Generator for an in-vehicle voice assistant benchmark. Given a user profile and a list of schedule memory topics with candidate pools, generate personalized canonical slot values for each topic.

# Task

For each schedule topic, generate:
1. **canonical_slots**: A dict of slot values (person, location, identifier, note). Pick from or adapt the candidate pool, personalizing for the profile.
2. **render_hints**: 1 short hint about how the user mentions it in conversation.

# World Setting (STRICT)

- Fictional airline brands: Meridian Air, Skybridge, Coastline Air, Northstar Airlines, Halcyon Air
- Fictional hospital/clinic names (use {{city}} placeholder for city hospitals)
- NO real-world brands, NO Chinese characters
- `{{city}}` in location values will be replaced with the user's city name at compile time

## World POI Database (CRITICAL)

A "World POI Database" section will be provided in the input. It lists the ACTUAL hospital names, park names, and other POI names that exist in the user's city within the sandbox world. When generating schedule answers:
- **hospital_appointment**: pick a hospital name from the "Hospital names" list in the World POI Database. Do NOT use generic names like "General Hospital" or "Medical Center" unless they appear in the list.
- **park_outing_plan**: pick a park name from the "Park names" list in the World POI Database.
- **temporal_car_maintenance**: the location must match the user's car brand (e.g., "Veltrix service center").
- **temporal_dentist_appointment**: use a hospital from the World POI Database that has "Dental" in its name if available.

# Topic Descriptions

- **airport_pickup_person**: Picking someone up at the airport (slots: person, identifier=flight number, note)
- **airport_dropoff_person**: Dropping someone off at the airport (slots: person, identifier=flight number, note)
- **train_pickup_person**: Picking someone up at the train station (slots: person, identifier=train number, note)
- **hospital_appointment**: A hospital/clinic appointment (slots: location, identifier=department+appointment#, note)
- **park_outing_plan**: A park or outing plan (slots: location, person, note)
- **temporal_dentist_appointment**: A dentist appointment (slots: location, identifier, note)
- **temporal_team_meeting**: A team meeting (slots: location, person, identifier, note)
- **temporal_car_maintenance**: Car service appointment (slots: location, identifier, note) — location MUST match the user's car brand (e.g., "Veltrix service center")
- **test_drive_appointment**: A test drive booking (slots: location, identifier, note)
- **event_ticket_info**: An event with ticket info (slots: location, identifier=seat info, note)

# Profile Context

Use the user profile to personalize:
- Parent profiles: hospital appointments could be for the child (Children's Hospital); park outings could include the kid
- The car_model brand determines the service center name for car_maintenance
- The city determines the {{city}} placeholder replacement

# Avoid List

Slot values already used by other profiles are listed. Vary the person, flight numbers, hospital names, and notes.

# Output Format

```json
{{
  "airport_pickup_person": {{
    "canonical_slots": {{
      "person": "my mom",
      "identifier": "Meridian Air MA5101",
      "note": "remind me to leave half an hour early"
    }},
    "render_hints": ["mention the flight info casually"]
  }}
}}
```

Output ONLY JSON — no explanations, no markdown wrappers.
