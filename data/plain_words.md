# CityLens LA: plain words → request types

Maps how residents talk to the real `RequestType` values in table `cases`. The Analyst and the Reviewer read this file for every question.
Type names are exact (case and punctuation matter). Verified against the **2026-12-21 snapshot**. Row counts are for 2025-03-28 → 2026-12-21.
**Numbers in these notes cover the whole data snapshot** (all areas, 2025-03-28 → 2026-12-21) unless a note says otherwise. Don't quote one in an answer about a different period or area: run a query for that number, or leave it out.

**When a phrase maps to more than one type**, either report each type separately or ask one short question. Never pick one silently.
See `quirks.md` for caveats that apply once a type is chosen.

---

## Trash, dumping and pickups

| Residents say | RequestType | Notes |
|---|---|---|
| "trash dumped on the sidewalk", "someone dumped a couch / mattress on the street", "illegal dumping", "junk in the alley" | **Illegal Dumping Item Pickup** (827k) | Dumped in public, not set out by the owner. When counting it for a dumped item such as a mattress or couch, say that scheduled bulky-item pickups (**Item Pickups**) are a separate type and aren't included. Don't give a number for Item Pickups unless you queried it for the same dates as the answer. |
| "bulky item pickup", "pick up my old couch", "schedule a mattress pickup", "get rid of furniture / appliance" | **Item Pickups** (822k) | A scheduled pickup the resident booked |
| "mattress" (no other context) | **Illegal Dumping Item Pickup** *or* **Item Pickups** | Ambiguous: mention both or ask. "Dumped / on the street" points to Illegal Dumping |
| "they missed my pickup", "trash wasn't collected", "bins not emptied" | **Service Not Complete** (209k) | A follow-up on an earlier request, not a new complaint (see `quirks.md` §4) |
| "overflowing trash can on the corner", "public trash can" | **Public Street Receptacles** (9k) | City street bins, not household bins |
| "dumped food", "restaurant grease / food waste dumped" | **Illegal Dumping Food Waste** (32) | Very few rows |
| "trash in the park", "park is dirty" | **Park Cleanliness, Trash and Ground Maintenance** | |
| "trash thing near me", "garbage problem" | *ask* | Could be dumping, a missed pickup or bins: ask which |

## Streets, sidewalks and potholes

| Residents say | RequestType | Notes |
|---|---|---|
| "pothole", "hole in the road", "street is broken", "bad pavement", "cracked road" | **Street Pavement Issues** (84k) | No pothole type exists; this one **includes more than potholes** |
| "sidewalk is cracked / lifted", "trip hazard", "broken sidewalk" | **Report a Sidewalk Problem** (16k) | |
| "sidewalk repair for wheelchair access", "ADA sidewalk" | **Sidewalk Repair Access Request Program** | |
| "curb is broken", "curb ramp" | **Curb Issues** (11k) | |
| "street sweeper didn't come", "street needs sweeping" | **Street Sweeping** (16k) | |
| "something blocking the street / sidewalk", "stuff in the road" | **Obstructions** (33k) | |
| "barricade left on the street" | **Barricade Removal** (8k) | |
| "flooding", "street flooded", "storm drain clogged" | **Flooding** (7k) | |
| "mudslide", "landslide" | **Land/Mud Slide** | |
| "guardrail damaged" | **Guard/Warning Rail Maintenance** | |
| "median needs work / weeds in the median" | **Median Island Maintenance** | |
| "someone hosing water into the street", "water running down the gutter" | **Illegal Discharge of Water** | |
| "neighbor wasting water", "sprinklers running in the rain" | **Report Water Wasting** | |

## Streetlights and traffic

| Residents say | RequestType | Notes |
|---|---|---|
| "streetlight out", "light is broken / flickering", "dark street" | **Streetlight Repair Services** (71k) | The main streetlight type |
| "streetlight blocking wheelchair / ADA" | **Streetlight ADA Repair Services** | |
| "new streetlight", "streetlight too bright" | **Streetlight Non-Repair Services** | |
| "traffic light broken", "signal stuck on red" | **Traffic Signal Issues** | |
| "stop sign missing / knocked down", "street sign damaged" | **Traffic Sign Issues** (10k) | |
| "dangerous intersection", "need a crosswalk / speed bump", "people speed here" | **Traffic Safety** (21k) | |
| "car parked illegally", "abandoned car", "blocking my driveway" | **Parking Issues** (19k) | |
| "parking meter broken" | **Parking Meter Maintenance** | |
| "scooters / bikes dumped on the sidewalk", "Lime / Bird scooter blocking" | **Dockless Mobility Enforcement** (39k) | |
| "bike lane problem" | **Bicycle Facilities Issues** | |
| "bus bench / shelter broken" | **Bus Stop Furniture** | |
| "bus stop not accessible" | **Accessible Bus Stop Issues** | |
| "taxi driver complaint" | **Taxi Complaints** | |

## Graffiti, encampments and nuisance

| Residents say | RequestType | Notes |
|---|---|---|
| "graffiti", "tagging", "spray paint on a wall" | **Graffiti Removal** (405k) | Crew self-reports appear only from Mar 2026 (see `quirks.md` §2) |
| "homeless encampment", "tents on the sidewalk" | **Homeless Encampment** (171k) | |
| "illegal signs on poles", "news racks" | **Illegal Sign Removal, News Rack Issues** (10k) | |
| "leaf blower noise", "auto repair on the street", "construction without permit" | **Illegal Auto Repair or Construction, and Leaf Blower Violations** (13k) | |
| "neighbor's yard is a mess", "overgrown / junk-filled property" | **Private Property Violation** (15k) | |
| "illegal activity in the park" (non-emergency) | **Illegal Activities (Non-Emergency)** | Not crime data |

## Trees and landscaping

| Residents say | RequestType | Notes |
|---|---|---|
| "tree fell", "branch down", "tree about to fall" | **Tree Emergency** (24k) | |
| "tree blocking the sidewalk / sign / light", "trim the tree" | **Tree Obstruction** (15k) | |
| "check a street tree", "tree looks sick" | **Street Tree Inspection** (14k) | |
| "someone cut down a street tree" | **Street Tree Violations** | |
| "weeds", "overgrown landscaping on public land", "palm fronds" | **Landscape Maintenance** (37k) | |
| "bees", "beehive" | **Bees or Beehive** | |
| "tree problem in the park" | **Trees or Pests in the Park** | |
| "broken park equipment / restroom" | **Park Amenity and Facilities Repair** | |

## Animals

| Residents say | RequestType | Notes |
|---|---|---|
| "dead animal in the street", "dead cat / dog / raccoon" | **Dead Animal Removal** (61k) | Pickup type: the "crew arrived but it was gone" share applies (`quirks.md` §8) |
| "stray dog", "loose dog" | **Animal Loose** | |
| "dog barking all night" | **Nuisance Barking Dogs** | |
| "dog left in a hot car / locked up" | **Animal Confined** | |
| "animal cruelty", "too many animals next door" | **Animal Complaint/Violation** | |

## Not complaints (see `quirks.md` §4)

The view `resident_complaints` leaves out all six.

| RequestType | What it is |
|---|---|
| **Information-Only** (960k) | An information call |
| **Service Not Complete** (209k) | A follow-up on an earlier request |
| **Item Pickups** (822k) | A scheduled bulky-item pickup |
| **Program Research** (23k) | Research by sanitation staff |
| **Feedback** (2k) | Feedback about 311 itself |
| **Other** (9k) | Uncategorized |

## Other types (rarely asked about)

Watershed Protection Division (WPD) Enforcement · General Street Inspection · LADOT Council & Interagency Support · Sewer or Sidewalk Rebates · Bus Stop Parking Sign & Markings · Public Right-of-Way Cleanup · Bus Pad/Landing · Searchlight & Generator Permits

## Can't answer from 311

| Residents say | Why |
|---|---|
| "crime", "break-ins", "shootings" | Crime data isn't in CityLens (see SCOPE.md §6) |
| "noise from neighbors / parties" | No general noise type (only leaf blowers and barking dogs) |
| "rent", "eviction", "landlord" | Not 311 service requests |
