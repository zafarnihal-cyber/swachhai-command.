from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import random, math, time
from datetime import datetime, timezone, timedelta

app = FastAPI(title="SwachhAI Command API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

BINS_SEED = [
("BIN-001","KR Market","Market",12.9658,77.5762,74),("BIN-002","Russell Market","Market",12.9824,77.6043,42),
("BIN-003","Yeshwanthpur APMC","Market",13.0221,77.5503,88),("BIN-004","Chickpet","Market",12.9651,77.5780,57),
("BIN-005","Indiranagar 100ft Rd","Commercial",12.9784,77.6408,69),("BIN-006","Koramangala 4th Block","Commercial",12.9345,77.6229,91),
("BIN-007","MG Road","Commercial",12.9756,77.6066,33),("BIN-008","ITPL Whitefield","Commercial",12.9860,77.7280,81),
("BIN-009","Electronic City Phase 1","Commercial",12.8452,77.6602,48),("BIN-010","Brigade Road","Commercial",12.9718,77.6067,62),
("BIN-011","Victoria Hospital","Hospital",12.9634,77.5748,77),("BIN-012","Manipal Hospital Old Airport Rd","Hospital",12.9592,77.6470,51),
("BIN-013","NIMHANS","Hospital",12.9437,77.6005,66),("BIN-014","Bowring Hospital","Hospital",12.9828,77.6080,39),
("BIN-015","Jayanagar 4th Block","Residential",12.9250,77.5838,46),("BIN-016","Malleshwaram 8th Cross","Residential",13.0067,77.5700,58),
("BIN-017","HSR Layout Sector 2","Residential",12.9121,77.6446,84),("BIN-018","Basavanagudi","Residential",12.9421,77.5686,29),
("BIN-019","Rajajinagar","Residential",13.0108,77.5550,53),("BIN-020","Vijayanagar","Residential",12.9719,77.5350,37),
("BIN-021","BTM Layout","Residential",12.9166,77.6101,72),("BIN-022","Bellandur","Commercial",12.9260,77.6762,79),
("BIN-023","Marathahalli Bridge","Commercial",12.9569,77.7011,64),("BIN-024","Shivajinagar","Market",12.9850,77.6045,86),
("BIN-025","JP Nagar 6th Phase","Residential",12.9077,77.5857,44),("BIN-026","Domlur","Commercial",12.9609,77.6387,56),
("BIN-027","Peenya Industrial Area","Commercial",13.0285,77.5197,68),("BIN-028","Banashankari","Residential",12.9255,77.5570,31),
]
TRUCKS_SEED = [
("KA-01-G-1042","Manjunath H.","North / Market",12.9658,77.5762,28),
("KA-01-G-2088","Ravi Kumar","Central",12.9756,77.6066,46),
("KA-03-G-4419","Suresh B.","South",12.9250,77.5838,18),
("KA-04-G-5521","Naveen Gowda","East / IT corridor",12.9784,77.6408,61),
("KA-05-G-7830","Prakash M.","Outer Ring Road",12.9260,77.6762,35),
]
bins=[]; trucks=[]; alerts=[]; tick_count=0; running=True; speed=1
def reset_data():
    global bins,trucks,alerts,tick_count,running,speed
    bins=[]
    for i,(bid,name,zone,lat,lon,fill) in enumerate(BINS_SEED):
        bins.append(dict(id=bid,name=name,zone=zone,lat=lat,lon=lon,fill=fill,capacity_kg=240,
            status="critical" if fill>80 else "warning" if fill>=50 else "normal", anomaly=None,
            rate=round(random.uniform(.22,.65)*(1.35 if zone=="Market" else 1.2 if zone=="Commercial" else 1.0),2),
            temperature=round(random.uniform(25,38),1),odor=round(random.uniform(1.2,8.8),1),
            history=[max(0,min(100,fill-random.randint(3,18))) for _ in range(5)]+[fill],
            assigned_truck=None, last_pickup=None))
    trucks=[]
    for i,(plate,driver,area,lat,lon,load) in enumerate(TRUCKS_SEED):
        trucks.append(dict(id=plate,driver=driver,area=area,lat=lat,lon=lon,load=load,capacity_kg=1200,
            fuel_l=round(random.uniform(35,72),1),distance_km=round(random.uniform(18,55),1),
            status="En route" if i in (0,2,3) else "Standby", route_index=0, stops=[],
            target_bin=None, progress=0.0, route_mode="AI optimized"))
    alerts=[]; tick_count=0; running=True; speed=1
    add_alert("SYSTEM","SwachhAI simulation initialized","success")
def add_alert(kind,message,severity="info"):
    alerts.insert(0,dict(id=f"AL-{int(time.time()*1000)}-{random.randint(10,99)}",time=datetime.now().strftime("%H:%M:%S"),kind=kind,message=message,severity=severity))
    del alerts[30:]
def update_status(b):
    if b["anomaly"]: b["status"]="offline" if b["anomaly"]=="Offline node" else "anomaly"
    else: b["status"]="critical" if b["fill"]>=80 else "warning" if b["fill"]>=50 else "normal"
reset_data()

@app.get("/api/health")
def health(): return {"status":"ok","service":"SwachhAI Command","time":datetime.now().isoformat()}
@app.get("/api/state")
def state():
    return {"bins":bins,"trucks":trucks,"alerts":alerts,"running":running,"speed":speed,"tick":tick_count,
            "metrics":{"efficiency":round(87.4+math.sin(tick_count/8)*2,1),"co2_saved":round(126.8+tick_count*.04,1),
            "traditional_km":184.6,"optimized_km":139.2,"fuel_saved":round((184.6-139.2)*.32*102,0)}}
class Control(BaseModel):
    speed: Optional[int]=None
class Action(BaseModel):
    bin_id: Optional[str]=None
@app.post("/api/control")
def control(c:Control):
    global running,speed
    if c.speed is not None: speed=c.speed if c.speed in (1,2,5) else 1
    return {"running":running,"speed":speed}
@app.post("/api/play")
def play():
    global running
    running=True; return {"running":running}
@app.post("/api/pause")
def pause():
    global running
    running=False; return {"running":running}
@app.post("/api/reset")
def reset():
    reset_data(); return state()
@app.post("/api/tick")
def tick():
    global tick_count
    if not running: return state()
    tick_count+=1
    hour=datetime.now().hour
    rush=1.35 if hour in (8,9,10,17,18,19,20) else 1.0
    for b in bins:
        if b["anomaly"]:
            if random.random()<.035: b["anomaly"]=None; add_alert("SENSOR",f"{b['name']}: sensor connection restored","success")
        else:
            mult=1.35 if b["zone"]=="Hospital" else 1.2 if b["zone"] in ("Market","Commercial") else 1
            b["fill"]=min(100,b["fill"]+b["rate"]*rush*mult*speed)
            if random.random()<.008:
                b["anomaly"]=random.choice(["Stuck ultrasonic reading","Sudden illegal dumping spike","Offline node"])
                add_alert("ANOMALY",f"{b['name']}: {b['anomaly']} detected","danger")
            b["history"]=(b["history"]+[round(b["fill"],1)])[-12:]
        update_status(b)
    # Move trucks toward target, then clear bins.
    for t in trucks:
        if not t["target_bin"]:
            candidates=[b for b in bins if b["fill"]>=65 and not b["anomaly"] and b["assigned_truck"] is None]
            if candidates and (t["status"]=="En route" or random.random()<.12):
                candidates.sort(key=lambda b: (0 if b["zone"]=="Hospital" else 1, -b["fill"]))
                target=candidates[0]; t["target_bin"]=target["id"]; target["assigned_truck"]=t["id"]
                t["stops"]=(t["stops"]+[target["name"]])[-5:]; t["status"]="En route"
        else:
            b=next(x for x in bins if x["id"]==t["target_bin"])
            t["progress"]+=.035*speed
            ratio=min(1,t["progress"])
            t["lat"] += (b["lat"]-t["lat"])*min(.35,.12*speed)
            t["lon"] += (b["lon"]-t["lon"])*min(.35,.12*speed)
            t["distance_km"]+=.12*speed; t["fuel_l"]=max(0,t["fuel_l"]-.015*speed)
            if ratio>=1:
                b["fill"]=0; b["history"]=(b["history"]+[0])[-12:]; b["assigned_truck"]=None; b["last_pickup"]=datetime.now().strftime("%H:%M:%S")
                t["load"]=min(100,t["load"]+round(random.uniform(4,9),1)); t["target_bin"]=None; t["progress"]=0
                add_alert("COLLECTION",f"{t['id']} cleared {b['name']}","success")
        t["load"]=max(8,min(98,t["load"]+random.uniform(-.15,.2)))
    return state()
@app.post("/api/dispatch")
def dispatch(a:Action):
    candidates=[b for b in bins if not b["anomaly"] and (a.bin_id is None or b["id"]==a.bin_id)]
    if not candidates: raise HTTPException(404,"No eligible bin found")
    candidates.sort(key=lambda b:(0 if b["zone"]=="Hospital" else 1,-b["fill"]))
    b=candidates[0]
    idle=next((t for t in trucks if not t["target_bin"]),None)
    if not idle: raise HTTPException(409,"All trucks are currently assigned")
    idle["target_bin"]=b["id"]; idle["progress"]=0; idle["status"]="En route"; b["assigned_truck"]=idle["id"]
    idle["stops"]=(idle["stops"]+[b["name"]])[-5:]
    add_alert("DISPATCH",f"{idle['id']} dispatched to {b['name']}","warning")
    return {"message":"Truck dispatched","truck":idle["id"],"bin":b["name"]}
@app.post("/api/overflow")
def overflow(a:Action):
    b=next((x for x in bins if x["id"]==a.bin_id),None) if a.bin_id else random.choice(bins)
    if not b: raise HTTPException(404,"Bin not found")
    b["fill"]=100; b["anomaly"]=None; update_status(b); b["history"]=(b["history"]+[100])[-12:]
    add_alert("OVERFLOW",f"Demo trigger: {b['name']} forced to 100%","danger")
    return {"message":f"{b['name']} forced to overflow"}