from getpass import getpass

from fastapi.testclient import TestClient

from app.main import app

email = input("Super Admin email: ").strip()
password = getpass("Super Admin password (hidden): ")

client = TestClient(app)

login = client.post(
    "/api/v1/auth/login",
    data={"username": email, "password": password},
)

print("\nLOGIN STATUS:", login.status_code)

if login.status_code != 200:
    print("Login response:", login.json())
    raise SystemExit(1)

token = login.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}

profile = client.get("/api/v1/auth/me", headers=headers)
print("\nPROFILE STATUS:", profile.status_code)
print("PROFILE:", profile.json())

catalogue = client.get(
    "/api/v1/management/experiences",
    headers=headers,
)

print("\nCATALOGUE STATUS:", catalogue.status_code)

if catalogue.status_code == 200:
    experiences = catalogue.json()
    print("EXPERIENCES FOUND:", len(experiences))

    for item in experiences:
        print(
            f"- {item['title']} | "
            f"{item['status']} | "
            f"{item['verification_status']}"
        )
else:
    print("Catalogue response:", catalogue.json())
