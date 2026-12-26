"""Verify the published 630 seasonal rows from CDS hourly point data.
Install cdsapi and configure a CDS account with both CC BY licences accepted.
Raw files remain in a temporary directory. No published files are overwritten.
"""
import csv, math, tempfile, zipfile, io
from pathlib import Path
from collections import defaultdict
from datetime import datetime, timedelta
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

def hourly(anc,k,start,last):
    import cdsapi
    part,var,field = ("land","2m_temperature","t2m") if k=="temp" else ("single-levels","total_precipitation","tp")
    x,y=float(anc[k+"_lon"]),float(anc[k+"_lat"])
    req=dict(variable=[var],location=dict(longitude=x,latitude=y),date=[start+"/"+last],data_format="csv")
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/"source.zip"
        cdsapi.Client().retrieve("reanalysis-era5-"+part+"-timeseries",req,str(path))
        a=datetime.fromisoformat(start)
        count=(datetime.fromisoformat(last)-a).days
        v=[]
        with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as stream:
            for i,r in enumerate(csv.DictReader(io.TextIOWrapper(stream))):
                assert a+timedelta(hours=i)==datetime.fromisoformat(r["valid_time"])
                assert abs(float(r["latitude"])-y)<1e-5 and abs(float(r["longitude"])-x)<1e-5
                v.append(float(r[field]))
        assert len(v)==(count+1)*24 and all(map(math.isfinite,v))
        daily={"time":[(a+timedelta(days=d)).date().isoformat() for d in range(count)]}
        if k=="rain":
            daily["precipitation_sum"]=[round(1000*math.fsum(v[i+1:i+25]),8) for i in range(0,count*24,24)]
        else:
            for fn in (min,max):
                daily["temperature_2m_"+fn.__name__]=[round(fn(v[i:i+24])-273.15,6) for i in range(0,count*24,24)]
        return {"daily":daily}

def main() -> None:
    meta_path = DATA_DIR / "regions_metadata.csv"
    with meta_path.open("r", encoding="utf-8", newline="") as f:
        anchors = list(csv.DictReader(f))

    # Map existing English display names if available
    name_map: dict[str, str] = {}
    existing_gs = DATA_DIR / "growing_seasons_1995_2024.csv"
    if existing_gs.exists():
        with existing_gs.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                name_map[row["region"]] = row["name"]

    seasons_rows: list[dict] = []
    for anc in sorted(anchors, key=lambda r: r["region"]):
        rid = anc["region"]
        lat = float(anc["climate_lat"])
        lon = float(anc["climate_lon"])
        is_nh = lat >= 0
        hemi = "NH" if is_nh else "SH"
        start = "1995-04-01" if is_nh else "1994-10-01"
        end = "2024-10-31" if is_nh else "2024-04-30"
        gs_months = {4, 5, 6, 7, 8, 9, 10} if is_nh else {10, 11, 12, 1, 2, 3, 4}
        harvest_months = {9, 10} if is_nh else {3, 4}
        ripen_months = {7, 8, 9} if is_nh else {1, 2, 3}

        last="2024-11-01" if is_nh else "2024-05-01"
        temp_data=hourly(anc,"temp",start,last)
        prcp_data=hourly(anc,"rain",start,last)
        td, pd = temp_data["daily"], prcp_data["daily"]
        if td["time"] != pd["time"]:
            raise ValueError(f"{rid}: Calendar mismatch between ERA5-Land and ERA5")

        y_gdd: dict[int, float] = defaultdict(float)
        y_rain: dict[int, float] = defaultdict(float)
        y_hrain: dict[int, float] = defaultdict(float)
        y_hd: dict[int, int] = defaultdict(int)

        for d_str, tx, tn, pr in zip(
            td["time"], td["temperature_2m_max"], td["temperature_2m_min"], pd["precipitation_sum"]
        ):
            if not all(isinstance(v, (int, float)) and math.isfinite(v) for v in (tx, tn, pr)):
                raise ValueError(f"{rid} {d_str}: Invalid daily value")
            yr, mo = int(d_str[:4]), int(d_str[5:7])
            if mo not in gs_months:
                continue
            sy = yr if (is_nh or mo < 10) else yr + 1
            if 1995 <= sy <= 2024:
                tmean = 0.5 * (tx + tn)
                y_gdd[sy] += max(0.0, tmean - 10.0)
                y_rain[sy] += pr
                if mo in harvest_months:
                    y_hrain[sy] += pr
                if mo in ripen_months and tx > 35.0:
                    y_hd[sy] += 1

        display_name = name_map.get(rid, rid.title())
        for yr in range(1995, 2025):
            seasons_rows.append({
                "region": rid,
                "name": display_name,
                "hemisphere": hemi,
                "year": yr,
                "gdd_c": round(y_gdd[yr], 1),
                "rain_mm": round(y_rain[yr], 1),
                "harvest_rain_mm": round(y_hrain[yr], 1),
                "heat_days_gt35": int(y_hd[yr]),
            })
        print(f"  [OK] {rid:13s} ({hemi}) 30 seasons aggregated", flush=True)

    if len(seasons_rows) != 630:
        raise RuntimeError(f"Expected 630 seasonal rows, got {len(seasons_rows)}")

    with existing_gs.open(encoding="utf-8") as f:
        published={(r["region"],int(r["year"])):r for r in csv.DictReader(f)}
    assert len(published)==630
    for row in seasons_rows:
        ref=published[row["region"],row["year"]]
        for key in ["gdd_c","rain_mm","harvest_rain_mm","heat_days_gt35"]:
            assert float(ref[key])==row[key],(row["region"],row["year"],key)
    print("Verified 630 seasonal records.")

if __name__=="__main__":
    main()
