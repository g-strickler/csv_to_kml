import csv
# Input/output file paths
csv_file_path = "make_kml.csv"
kml_file_path = "antenna_locations.kml"

# Function to convert DMS (Degrees and Decimal Minutes) string to decimal degrees
def dms_to_decimal(dms_str):
    dms_str = dms_str.strip()
    try:
        degree_part, minute_part = dms_str.split('°')
        minute_part = minute_part.replace("'", "").strip()
        degrees = float(degree_part.strip())
        minutes = float(minute_part)
        return degrees + (minutes / 60)
    except Exception as e:
        print(f"Error parsing DMS string '{dms_str}': {e}")
        return None



with open(csv_file_path, newline='', encoding='utf-8') as csvfile:
    reader = csv.reader(csvfile)
    headers = next(reader)
    clean_headers = [h.replace('\n', ' ').strip() for h in headers]
    dict_reader = csv.DictReader(csvfile, fieldnames=clean_headers)

    placemarks = []

    for row in dict_reader:
        if all(not (v and v.strip()) for v in row.values()):
            continue

        lat_str = row['Latitude (N)']
        lon_str = row['Longitude (W )']
        lat = dms_to_decimal(lat_str)
        lon = dms_to_decimal(lon_str)

        if lat is None or lon is None:
            continue

        lon = -lon  # West is negative

        name = row['Site1']
        terrain = row['Terrain Height  (ft MSL†)']
        antenna = row['Antenna Height (ft AGL‡ except noted as MSL†)']

        # Create Placemark with static altitude (0) but info in description
        placemark = f"""
        <Placemark>
            <name>{name}</name>
            <description>
                <![CDATA[
                <b>Terrain Height:</b> {terrain} ft MSL<br/>
                <b>Antenna Height:</b> {antenna}
                ]]>
            </description>
            <Point>
                <coordinates>{lon},{lat},0</coordinates>
            </Point>
        </Placemark>
        """
        placemarks.append(placemark)

    # Build full KML file
    kml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Sites</name>
    {''.join(placemarks)}
  </Document>
</kml>"""

# Write to KML file
with open(kml_file_path, 'w', encoding='utf-8') as kmlfile:
    kmlfile.write(kml_content)

print(f"KML file created: {kml_file_path}")
