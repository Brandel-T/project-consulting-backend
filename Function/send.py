import requests

url = "http://localhost:7071/api/matching"

data = {
  "FirstName": "Sophie",
  "LastName": "Keller",
  "Street": "Lindenstraße",
  "HouseNumber": 22,
  "PostalCode": "50667",
  "City": "Köln",
  "Country": "Deutschland",
  "Mail": "sophie.keller@example.com",
  "Telephone": "+4922"
}


response = requests.post(url, json=data)

print("Status Code:", response.status_code)
print("Response:", response.text)

# Datensatz schon vorhanden:
# data = [
#   {
#     "FirstName": "Max",
#     "LastName": "Beispiel",
#     "Street": "Musterweg",
#     "HouseNumber": 45,
#     "PostalCode": "80331",
#     "City": "München",
#     "Country": "Deutschland",
#     "Mail": "max.beispiel@example.com",
#     "Telephone": "0897654321"
#   }
# ]