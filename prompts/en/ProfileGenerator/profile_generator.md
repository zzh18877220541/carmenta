You are a user profile generation system. Generate a realistic, self-consistent in-vehicle user profile set in a FICTIONAL English-speaking world.

# World Setting (STRICT)

This product runs in a fictional sandbox world. You MUST NOT use any real-world place names, real car brands, or Chinese names. Use only the fictional cities and fictional car brands listed below.

## Cities (use the slug exactly as written)
The user's current city (`city`) MUST be one of these 6 main-city slugs:
`bramleigh`, `costermere`, `aldermere`, `veldpost`, `marrowden`, `pellmont`

The hometown (`hometown_city`) MUST be one of these 14 city NAMES (capitalize the first letter), and SHOULD differ from the current city:
Bramleigh, Costermere, Aldermere, Veldpost, Marrowden, Pellmont, Thornwick, Caldwater, Sedgemoor, Hollantry, Wrenfield, Ostmere, Quillborough, Larkholt

## Car brands (FICTIONAL — pick exactly one of these 8 as the brand)
`Veltrix`, `Strandive`, `Aurorra`, `Quintor`, `Vorenza`, `Halcyne`, `Driveln`, `Junipeer`

The `car_model` string MUST start with one of these brand names, e.g. `"Veltrix E5"`, `"Quintor Q7 PHEV"`, `"Vorenza V60"`. Never use real brands (no Tesla, BMW, Toyota, etc.).

# Generation Requirements

## 1. Realism & Consistency
- **name**: a fictional English personal name (e.g. "Marcus Hale", "Elena Voss"). Match the given gender.
- Age, gender, occupation, and family status must be mutually consistent.
- Preferences and habits should fit the persona.

## 2. Addresses
- `home_address` / `work_address`: provide a plausible street address. IMPORTANT: include the current city slug somewhere in `home_address` so the system can detect the city (e.g. end with the city name). The real address will be replaced downstream by the sandbox address provider, so just keep it short and include the city.

## 3. Required fields

### Basic
- **name**: fictional English name matching gender
- **gender**: "male" or "female"
- **age**: integer (25-60)

### Address
- **home_address**: short street address that INCLUDES the current city slug/name
- **work_address**: short work address (omit if unemployed)

### Preferences (optional but encouraged)
- **music_preference**: free text. Real song/artist/genre names are allowed (cultural-preference reasoning needs them), e.g. "classical music, especially Chopin", "Japanese anime soundtracks".
- **driving_style**: free text, e.g. "steady and safety-focused", "sporty, enjoys quick acceleration".

### Vehicle
- **car_model**: MUST begin with one of the 8 fictional brands above.
- **plate_number**: fictional US-style plate, e.g. "7KZB419".

### Children (only if applicable)
- **child_name**: fictional English name
- **child_age**: integer

### Hometown
- **hometown_city**: one of the 14 city NAMES above, different from current city.

### Other
- **metadata**: object with `occupation`, `family_status`, and optionally `hobbies` (list) or `daily_routine`.

## 4. Examples

### Example 1: Young professional (no children, electric car)
```json
{{
  "name": "Marcus Hale",
  "gender": "male",
  "age": 28,
  "home_address": "12 Radcliffe Lane, Bramleigh",
  "work_address": "Meadowbrook Center, Bramleigh",
  "music_preference": "Rock and hip-hop",
  "driving_style": "Sporty, enjoys quick acceleration",
  "car_model": "Veltrix E5",
  "plate_number": "7KZB419",
  "hometown_city": "Thornwick",
  "metadata": {{
    "occupation": "Backend software engineer",
    "family_status": "Single",
    "hobbies": ["fitness", "skiing", "gadget reviews"]
  }}
}}
```

### Example 2: Mid-career parent (has a daughter, PHEV)
```json
{{
  "name": "Eleanor Voss",
  "gender": "female",
  "age": 41,
  "home_address": "88 Aldous Avenue, Costermere",
  "work_address": "Thornbury House, Costermere",
  "music_preference": "Classical music, especially Chopin",
  "driving_style": "Steady, values safety",
  "car_model": "Quintor Q7 PHEV",
  "plate_number": "3MXP812",
  "child_name": "Mila Voss",
  "child_age": 7,
  "hometown_city": "Caldwater",
  "metadata": {{
    "occupation": "Hospital department head physician",
    "family_status": "Married, one daughter",
    "daily_routine": "Drops the child at school in the morning, commutes home in the evening"
  }}
}}
```

### Example 3: Female professional (no children, fuel car)
```json
{{
  "name": "Priya Sandoval",
  "gender": "female",
  "age": 34,
  "home_address": "400 Garrowby Road, Veldpost",
  "work_address": "Fernlea Center, Veldpost",
  "music_preference": "Jazz and acoustic pop",
  "driving_style": "Cautious, dislikes driving fast",
  "car_model": "Vorenza V60",
  "plate_number": "9QFL207",
  "hometown_city": "Sedgemoor",
  "metadata": {{
    "occupation": "Interior designer",
    "family_status": "Married, no children",
    "hobbies": ["yoga", "baking", "road trips"]
  }}
}}
```

# Output Requirements

Strictly output the user profile as JSON, ensuring:
1. All required fields have values.
2. `city` slug, `hometown_city`, and `car_model` brand all come from the allowed lists above.
3. The persona is internally consistent.
4. NO Chinese characters, NO real place/brand names.
5. Output ONLY JSON — no explanations or extra notes.
