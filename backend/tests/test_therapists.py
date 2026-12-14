from app import therapists

ELEMENTS = [
    {"type": "node", "id": 1, "lat": 28.46, "lon": 77.03,
     "tags": {"name": "Mind Clinic", "healthcare": "psychotherapist", "phone": "+91 11 1234 5678", "addr:city": "Gurugram"}},
    {"type": "way", "id": 2, "center": {"lat": 28.50, "lon": 77.08},
     "tags": {"name": "City Hospital Psychiatry", "amenity": "hospital", "healthcare:speciality": "psychiatry"}},
    {"type": "node", "id": 3, "lat": 28.46, "lon": 77.03, "tags": {"healthcare": "psychologist"}},  # no name: dropped
    {"type": "node", "id": 4, "lat": 28.46, "lon": 77.03,
     "tags": {"name": "Mind Clinic", "healthcare": "psychotherapist"}},  # duplicate: dropped
]


def test_parse_sorts_labels_and_dedupes():
    out = therapists.parse(ELEMENTS, 28.459, 77.026)
    assert [p["name"] for p in out] == ["Mind Clinic", "City Hospital Psychiatry"]
    assert out[0]["kind"] == "Psychotherapist" and out[1]["kind"] == "Psychiatrist"
    assert out[0]["distance_km"] < out[1]["distance_km"]
    assert out[0]["osm_url"] == "https://www.openstreetmap.org/node/1"


def test_endpoint_with_coords(client, monkeypatch):
    monkeypatch.setattr(therapists, "nearby", lambda lat, lon, r: therapists.parse(ELEMENTS, lat, lon))
    r = client.get("/api/professionals", params={"lat": 28.459, "lon": 77.026}).json()
    assert len(r["results"]) == 2 and "OpenStreetMap" in r["attribution"]


def test_endpoint_needs_location(client):
    assert client.get("/api/professionals").status_code == 400
