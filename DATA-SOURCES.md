# Data sources and access provenance

## Caltrans PeMS (pems.dot.ca.gov)

- Caltrans rebuilt PeMS in November 2026. The site is now a public download service
  ("Traffic Data Downloads"): no account, no login, clearinghouse files under
  /feeds/clhouse/ with the same filenames as before. The daily pull fetches the prior
  day's District 3 five-minute file directly, one request per day, with an identifying
  user-agent. The old login-gated clearinghouse, and the login itself, no longer exist;
  the registered account and its credentials are retired.
- History, kept for provenance: access from 2026-08-09 to 2026-11-16 was through a
  registered PeMS account held by the site maintainer, with the Terms of Use reviewed
  at signup. An archived copy of the policy as presented (dated December 7, 2000) is in
  `sources/pems-use-policy-2000-12-07.txt`. That policy stated site content "unless
  otherwise indicated, is considered in the public domain" and prohibited attempts "to
  defeat or circumvent security features". Credentials were kept in GitHub Actions
  secrets and the maintainer's keychain, never in this repository; the Actions secrets
  are now unused and can be deleted.

## Caltrans open feeds (no authentication)

- Chain control, lane closures, changeable message signs, and roadside weather:
  District 3 JSON at cwwp2.dot.ca.gov (the QuickMap backend). Polled on a schedule;
  history accumulated in this repository, since Caltrans publishes none.
- Current conditions text: roads.dot.ca.gov/roadinfo/i80
- Annual AADT and truck AADT: Caltrans GIS REST layers (gisdata.dot.ca.gov)

## CHP incidents (series ended 2026-11-16)

- Live traffic incidents (collisions, hazards, fires) came from the PeMS CHP Incidents
  Day dataset, statewide, filtered to the I-80 corridor box from Baxter to the Nevada
  state line (lat 39.2–39.6, lon −120.9 to −119.99), matching the corridor's
  chain-control territory, pulled daily into `data/chp/`. The rebuilt PeMS does not
  carry this dataset, so the series ends with the old clearinghouse on 2026-11-16. The
  collected files stay as the record; a replacement live-incident source is being
  sought. TIMS below remains the adjudicated historical crash record.

## Crash data

- SWITRS via TIMS (tims.berkeley.edu, UC Berkeley SafeTREC), registered access,
  one-time queries for the record pages.

## Truck volumes and weights

- Truck counts by axle class: Caltrans Traffic Census annual "Truck AADT" tables
  (https://dot.ca.gov/programs/traffic-operations/census), statewide Excel files, public.
  Key I-80 rows for this corridor are excerpted in `data/reference/truck-aadt.csv` with the
  source year noted per row.
- Axle weights: the nearest weigh-in-motion instrument to the pass is Caltrans WIM Station 72
  (Bowman, I-80 Placer County postmile R23.4, east of Auburn). Caltrans publishes no per-record
  WIM download; the stated access route is a request to traffic@dot.ca.gov, and pre-2016 weight
  distributions are public through FHWA's VTRIS W-tables (https://fhwaapps.fhwa.dot.gov/vtris-wp/).
  No public source measures axle weights at Donner Pass itself; the CHP scales east of Truckee
  generate enforcement data, not published statistics.
