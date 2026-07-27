# risk-anonymizer

A small utility that splits a customer CSV into two decoupled files — one holding personally identifiable information (PII), the other holding insurance risk data — linked only by a random UUID token.

## What it does

`anonymizer.py` reads `customers.csv` and, for every row:

1. Generates a random UUID token.
2. Writes `name`, `email`, `phone`, and `address` (plus the token) to `identity.csv`.
3. Writes every other column — the risk-related fields — (plus the same token) to `risk_profile.csv`.

The result is two files that can be stored, processed, and access-controlled separately. Neither file alone contains a full customer record: `identity.csv` has no risk data, and `risk_profile.csv` has no name, email, phone, or address. The only thing connecting a person to their risk profile is the token, which carries no meaning on its own.

### Sample data

`customers.csv` contains 5 fake Ontario, Canada customers for testing, with auto/home insurance risk fields:

- `age`, `years_licensed`
- `postal_code_prefix` (first 3 characters of the postal code, e.g. `N7M`)
- `vehicle_year`, `vehicle_make`, `annual_mileage_km`
- `claims_last_5_years`
- `home_type`

Run it with:

```bash
python3 anonymizer.py
```

This produces `identity.csv` and `risk_profile.csv` in the same directory.

### Reassembling a record: `rejoin.py`

`rejoin.py` reverses the split. It reads `identity.csv` and `risk_profile.csv`, matches rows on the shared `token` column, and writes `combined.csv` with the full record restored — all identity columns plus all risk columns, with the token included once.

This models the *binding* stage of the workflow: the moment a customer actually selects a carrier and the insurer needs the complete picture — identity and risk together — to issue a policy. Up to that point, the two halves of the record are kept apart; rejoining is a deliberate, singular step rather than the default state of the data.

Run it with:

```bash
python3 rejoin.py
```

This produces `combined.csv` in the same directory.

## Why separate identity from risk data?

Insurance risk profiles (driving history, claims, vehicle details, home type, etc.) are sensitive on their own, but they become far more sensitive once tied directly to a name, email, phone number, and home address. Combining them in one record creates a single point of failure: any leak, breach, or unauthorized access exposes both *who someone is* and *how risky an insurer considers them* in one shot.

Separating the two datasets, linked only by an opaque token, provides several benefits:

- **Reduced blast radius.** If `risk_profile.csv` (or the system storing it) is compromised, the attacker gets risk scores and vehicle/home details, but no way to identify whose data it is — and vice versa for `identity.csv`.
- **Least-privilege access.** Underwriting or pricing models often only need the risk fields, not the customer's contact details. Teams and systems that compute or consume risk scores can be given access to `risk_profile.csv` without ever touching PII.
- **Easier compliance.** Privacy regulations (e.g. PIPEDA in Canada, GDPR-style regimes elsewhere) generally treat directly identifying information with stricter handling requirements than de-identified data. Keeping them physically separate makes it easier to apply different retention, encryption, and access policies to each.
- **Safer analytics and sharing.** `risk_profile.csv` can be shared with actuaries, analysts, or third-party modeling tools without exposing customer identities, since the token isn't reversible to a name without access to `identity.csv`.

This is a simplified, local demonstration of the pattern (a proper implementation would encrypt the token mapping, restrict file access, and avoid ever holding both files on the same system) but the core idea — decouple identity from risk data, link only through an opaque token — is the same principle used in real de-identification pipelines.
