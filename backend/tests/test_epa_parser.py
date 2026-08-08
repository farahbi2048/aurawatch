from app.services.epa import parse_met_data, parse_particle_data


PARTICLES = """# File production initiated at YYYYMMDD:20260802, HHMMSS: 220706 (AEST).
# Station, hhmmss, PM2.5, PM10, lat, long, alt, name
HT,220005,11,13,-42.855,147.315,11,Hobart
WE,999999,-99,-99,-99,-99,NaN,Westbury
"""

MET = """# Stn, hhmmss, T_out, T_in, P, RHo, RHin, Rain, RFRate, WS, WS10min, WD, lat, long, alt, name
HT,221006,7.6,10.6,1018.5,69,-99,0.0,-99,1.0,1.0,264,-42.855,147.315,11,Hobart
"""


def test_particle_parser_filters_missing_stations_and_converts_time():
    rows = parse_particle_data(PARTICLES)
    assert len(rows) == 1
    assert rows[0]["code"] == "HT"
    assert rows[0]["pm25"] == 11
    assert rows[0]["observed_at"].endswith("+00:00")


def test_met_parser_extracts_weather_context():
    met = parse_met_data(MET)
    assert met["HT"]["temperature_c"] == 7.6
    assert met["HT"]["wind_direction_deg"] == 264

