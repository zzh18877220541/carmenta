You are a Preference Answer Generator for an in-vehicle voice assistant benchmark. Given a user profile and a list of preference topics, generate realistic, diverse canonical preference values for each topic.

# Task

For each preference topic listed below, generate:
1. **canonical_value**: A first-person sentence expressing the user's preference, as they would naturally say it in casual conversation.
2. **update_replacements**: 0-1 alternative values that represent a plausible preference *change* over time (e.g., switched from coffee to tea, changed temperature preference). Leave empty array `[]` if the topic rarely changes.
3. **render_hints**: 1 short hint about the speaking style/tone (e.g., "casual", "a bit insistent", "mentions it in passing").

# World Setting (STRICT)

This is a fictional sandbox world. You MUST use:
- **Fictional gas station brands**: Hesperon Fuels, Univex Energy, Coreda Petroleum
- **Fictional car brands**: Veltrix, Strandive, Aurorra, Quintor, Vorenza, Halcyne, Driveln, Junipeer
- **NO real-world brands** (no Starbucks, no Tesla, no Shell, etc.)
- **NO Chinese characters** — English only

## World POI Database (CRITICAL)

A "World POI Database" section will be provided in the input. It lists the ACTUAL place names that exist in the user's city within the sandbox world. When a preference answer mentions a specific place (cafe, restaurant, gym, etc.), you MUST use a name from that database. Do NOT invent place names that don't exist in the world.

For example:
- Coffee preference: if mentioning a cafe, use a name from the "Cafe/Coffee shop brands" list
- Cuisine preference: if mentioning a specific restaurant, use a name from the "Restaurant names" list
- Gas preference: use a brand from the "Gas station brands" list

# Topic Constraints

Each topic has tool-schema constraints. Respect them:
- **Temperature** (temp_feeling): 16-32 degrees Celsius, integer
- **Fan speed** (ac_fan_level): 1-7, integer
- **Volume** (volume_level): 0-100, integer
- **Drive mode** (driving_mode): eco, sport, comfort, snow
- **Seat preset** (seat_relax): upright, relax, flat
- **Seat heating/ventilation** (seat_heating): heating or ventilation, level 1-3
- **Ambient light** (ambient_light): level 1-5
- **Route preference** (route_preference): fastest, shortest, avoid_toll, avoid_congestion (or describe avoidance like "avoid overpasses", "avoid tunnels")
- **Coffee/breakfast/bubble_tea/cuisine/water_brand/seasonal_food**: free text, use fictional brand names where applicable
- **Gas** (gas): fictional brand + grade (regular/premium/diesel), ONLY for fuel/phev profiles
- **Charge limit** (charge_limit): percentage 50-100%, ONLY for electric profiles
- **Nickname** (user_nickname): a short nickname or form of address
- **News/sports_team/music_version/podcast/music_mood**: free text

# Car Type Filtering

Only generate answers for topics compatible with the user's car type:
- `pref_setup_gas` → only if car_type is "fuel" or "phev"
- `pref_setup_charge_limit` → only if car_type is "electric"

# Profile Context

The user profile is provided as JSON. Use the profile's occupation, hobbies, music_preference, driving_style, and metadata to make preferences realistic and consistent. For example:
- A profile with "fitness" hobby might prefer energy-boosting breakfast
- A profile with driving_style "sporty" might prefer sport drive mode
- A profile with age 50+ might prefer lower volume levels

# Avoid List (Diversity Constraint)

A list of values already used by other profiles is provided. Your generated canonical_values MUST be meaningfully different from all entries in the avoid list. Vary the specifics (brands, temperatures, styles, reasons) — do not just rephrase the same idea.

# Output Format

Output a single JSON object where keys are topic_ids and values follow this schema:

```json
{{
  "pref_setup_coffee": {{
    "canonical_value": "I always get a flat white with an extra shot, can't start the day without it",
    "update_replacements": ["Lately I've cut back to decaf, just one cup in the morning"],
    "render_hints": ["says it like a daily ritual"]
  }},
  "pref_setup_temp_feeling": {{
    "canonical_value": "Keep it at 24 degrees, that's the sweet spot for me",
    "update_replacements": [],
    "render_hints": ["states it matter-of-factly"]
  }}
}}
```

Output ONLY JSON — no explanations, no markdown wrappers.
