from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS


def _to_deg(values):
    d, m, s = values
    return d + (m / 60.0) + (s / 3600.0)


def exif_data(path: str):
    img = Image.open(path)
    raw = img._getexif() or {}
    out = {}
    gps = {}
    for tag_id, value in raw.items():
        tag = TAGS.get(tag_id, tag_id)
        if tag == "GPSInfo":
            for gtag_id, gval in value.items():
                gtag = GPSTAGS.get(gtag_id, gtag_id)
                gps[gtag] = gval
        else:
            out[str(tag)] = str(value)

    if gps:
        lat = gps.get("GPSLatitude")
        lat_ref = gps.get("GPSLatitudeRef")
        lon = gps.get("GPSLongitude")
        lon_ref = gps.get("GPSLongitudeRef")
        if lat and lon:
            lat_f = _to_deg([float(x) for x in lat])
            lon_f = _to_deg([float(x) for x in lon])
            if lat_ref == "S":
                lat_f = -lat_f
            if lon_ref == "W":
                lon_f = -lon_f
            out["GPSLatitude"] = lat_f
            out["GPSLongitude"] = lon_f
            out["GoogleMaps"] = f"https://www.google.com/maps?q={lat_f},{lon_f}"
    return out