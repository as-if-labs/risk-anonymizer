import csv
import uuid

IDENTITY_FIELDS = ["name", "email", "phone", "address"]

with open("customers.csv", newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

risk_fields = [f for f in fieldnames if f not in IDENTITY_FIELDS]

with open("identity.csv", "w", newline="") as identity_f, \
     open("risk_profile.csv", "w", newline="") as risk_f:

    identity_writer = csv.DictWriter(identity_f, fieldnames=IDENTITY_FIELDS + ["token"])
    identity_writer.writeheader()

    risk_writer = csv.DictWriter(risk_f, fieldnames=risk_fields + ["token"])
    risk_writer.writeheader()

    for row in rows:
        token = str(uuid.uuid4())

        identity_writer.writerow({**{k: row[k] for k in IDENTITY_FIELDS}, "token": token})
        risk_writer.writerow({**{k: row[k] for k in risk_fields}, "token": token})

print(f"Wrote identity.csv and risk_profile.csv for {len(rows)} rows.")
