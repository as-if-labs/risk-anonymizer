import csv

with open("identity.csv", newline="") as f:
    identity_reader = csv.DictReader(f)
    identity_fields = identity_reader.fieldnames
    identity_rows = {row["token"]: row for row in identity_reader}

with open("risk_profile.csv", newline="") as f:
    risk_reader = csv.DictReader(f)
    risk_fields = [field for field in risk_reader.fieldnames if field != "token"]
    risk_rows = list(risk_reader)

fieldnames = [f for f in identity_fields if f != "token"] + ["token"] + risk_fields

with open("combined.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()

    for risk_row in risk_rows:
        token = risk_row["token"]
        identity_row = identity_rows[token]

        combined_row = {k: v for k, v in identity_row.items() if k != "token"}
        combined_row["token"] = token
        combined_row.update({k: risk_row[k] for k in risk_fields})

        writer.writerow(combined_row)

print(f"Wrote combined.csv with {len(risk_rows)} rows.")
