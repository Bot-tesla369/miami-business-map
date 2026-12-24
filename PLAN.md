# Plan: Miami business map

**Question:** Where is each type of business in Miami-Dade, and where are the businesses with no website?

**Who can use it:** web agencies, suppliers and anyone who wants to open or sell to local businesses.

## Data
- Private DataLoom database (about 71,000 businesses), built from [Overture Maps Places](https://docs.overturemaps.org/guides/places/) and checked with the Miami-Dade County Local Business Tax registry.
- Only totals are published. Contacts and single businesses stay private.

## Steps
- [x] 1. Total the private database with SQL, by business type, city and map cell.
- [x] 2. Check the totals against the source and hide groups with fewer than 5 businesses.
- [x] 3. Measure the share with no website, by type and by city, with confidence intervals.
- [x] 4. Find the best areas for a web agency: many businesses and a high share with no website.
- [x] 5. Build the map dashboard with filters.
- [x] 6. Write the results and the limits.

## Main risk
"No website" means that no website was found in the sources. The business can still have one.
