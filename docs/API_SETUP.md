# API setup

Landlight runs today with **no keys**: everything is public files. Keys are only needed for the next phase. All listed keys are free. Keep every key in a server-side `.env` file (see `.env.example`), never in `index.html`, the repository, screenshots or logs.

| Key | Needed for | Where to register | Cost |
|---|---|---|---|
| `NREL_API_KEY` | PVWatts / NSRDB / WIND Toolkit site-level resource (instead of county averages) | https://developer.nrel.gov/signup/ | Free, rate-limited |
| `EIA_API_KEY` | Direct EIA API pulls (instead of PUDL files) | https://www.eia.gov/opendata/register.php | Free |
| `USDA_NASS_API_KEY` | County land value and cropland proxies (Quick Stats) | https://quickstats.nass.usda.gov/api | Free |
| `CENSUS_API_KEY` | 2020 Census and ACS county data (optional; works without a key at low volume) | https://api.census.gov/data/key_signup.html | Free |
| `ANTHROPIC_API_KEY` | AI assistant and permitting reader on the public site (needs a small backend) | Anthropic Console | Paid per use; **ask will before enabling** |

## Optional paid integrations (not used; need will's approval)
Regrid nationwide parcel and owner data (the only practical way to cover all 50 states; Regrid also runs a free program for some academic and nonprofit users, which may be worth asking about), LandGate or Paces data feeds, Enverus queue analytics, commercial hosting-capacity data. Pricing is not public for most of these; get quotes before deciding.

## Data that needs no key
PUDL S3 (EIA, VCE, ATB, Census), LBNL Queued Up (manual download), FEMA NFHL, USFWS NWI, PAD-US, HIFLD open data, OpenStreetMap / Overpass, Federal Register API.
