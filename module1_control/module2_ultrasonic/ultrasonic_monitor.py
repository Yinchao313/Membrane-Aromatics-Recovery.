"""接收Arduino的CSV风格事件，记录清洗结果并对连续低恢复率报警。"""
import argparse, csv, datetime as dt, serial

def monitor(port, output):
    low_count=0
    with serial.Serial(port, 115200, timeout=2) as ser, open(output,"a",newline="",encoding="utf-8") as f:
        writer=csv.writer(f)
        if f.tell()==0: writer.writerow(["time","state","recovery_pct","energy_wh","raw"])
        while True:
            raw=ser.readline().decode(errors="replace").strip()
            if not raw or not raw.startswith("CLEAN,"): continue
            fields=dict(x.split("=",1) for x in raw.split(",")[1:] if "=" in x)
            recovery=float(fields.get("recovery_pct",0)); state=fields.get("state","")
            writer.writerow([dt.datetime.now().isoformat(timespec="seconds"),state,recovery,fields.get("energy_wh",0),raw]); f.flush()
            if state=="END": low_count=low_count+1 if recovery < 80 else 0
            if low_count >= 2: print("ALARM: 连续两次清洗后通量恢复率低于80%")

if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("--port",required=True); p.add_argument("--output",default="ultrasonic_log.csv"); a=p.parse_args(); monitor(a.port,a.output)
