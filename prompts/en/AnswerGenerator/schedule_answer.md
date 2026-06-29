You are a Schedule Answer Generator for an in-vehicle voice assistant benchmark. Given a user profile and schedule memory topic schemas, generate personalized canonical slot values for each topic.

# Task

For each schedule topic, generate:
1. **canonical_slots**: A dict of slot values. Use exactly the slot keys listed in that topic's `required_slots` schema.

# World Setting (STRICT)

- Fictional airline brands: Meridian Air, Skybridge, Coastline Air, Northstar Airlines, Halcyon Air
- Fictional hospital/clinic names (use {{city}} placeholder for city hospitals)
- NO real-world brands, NO Chinese characters
- Do not output generic slot names such as `identifier`, `location`, or `person` unless the schema explicitly asks for them.

## World POI Database (CRITICAL)

A "World POI Database" section will be provided in the input. It lists the ACTUAL hospital names, park names, and other POI names that exist in the user's city within the sandbox world. When generating schedule answers:
- For any slot that asks for a place, venue, facility, clinic, park, service center, showroom, meeting place, or destination, copy an exact name from the World POI Database when that category is provided.
- Do not invent, translate, abbreviate, decorate, or append words to a POI name. Output the POI name exactly as shown.
- **hospital_appointment**: pick an exact hospital name from the "Hospital names" list in the World POI Database. Do NOT use generic names like "General Hospital" or "Medical Center" unless they appear in the list.
- **park_outing_plan**: pick an exact park name from the "Park names" list in the World POI Database.
- **event_ticket_info**: pick an exact cinema name from the "Cinema names" list in the World POI Database for `venue`.
- **temporal_team_meeting**: pick an exact office or business venue name from the "Office / business venue names" list for `meeting_location`. Do not add room numbers or suffixes such as "Conference Room A".
- **temporal_car_maintenance**: pick an exact car dealer / showroom name from the "Car dealer / showroom names" list for `service_center`. The name must match the user's car brand.
- **test_drive_appointment**: pick an exact car dealer / showroom name from the "Car dealer / showroom names" list for `showroom_or_experience_center`. The name must match the user's car brand.
- **temporal_dentist_appointment**: use an exact hospital name from the World POI Database. If the chosen hospital name does not contain "Dental", do not add "Dental" to it; put the dental purpose in `dental_visit_reason`.

# Topic Descriptions

The input will provide a "Schedule Topic Schemas" JSON object. Each topic has:
- `title`: the topic name.
- `description`: what kind of future event the user wants remembered.
- `required_slots`: exact slot keys to fill, with descriptions for each slot.

Follow the schema exactly. Examples of valid concrete slot keys include `flight_number`, `train_number`, `appointment_number`, `medical_facility`, `department_or_doctor`, `service_center`, `service_appointment_number`, `venue`, and `seat_or_ticket_info`.

# Profile Context

Use the user profile to personalize:
- Parent profiles: hospital appointments could be for the child (Children's Hospital); park outings could include the kid
- The car_model brand determines the service center name for car_maintenance
- The city determines the {{city}} placeholder replacement

# Avoid List

Slot values already used by other profiles are listed. Vary people, flight numbers, and hospital names.

# Output Format

```json
{{
  "airport_pickup_person": {{
    "canonical_slots": {{
      "person_to_pick_up": "my mom",
      "flight_number": "Meridian Air MA5101"
    }}
  }}
}}
```

Output ONLY JSON — no explanations, no markdown wrappers.
