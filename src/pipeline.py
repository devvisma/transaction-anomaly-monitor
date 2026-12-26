
"""Real-Time Transaction Anomaly Monitor MVP (synthetic data, seed 42).
Flags: amount outlier (per-account z-score), velocity burst, impossible travel, night high-value."""
import os, random, sqlite3
from datetime import datetime, timedelta
import pandas as pd
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def generate(n=8000, seed=42):
    rng=random.Random(seed); cities=["Bengaluru","Mumbai","Delhi","Chennai","Pune","Hyderabad"]
    start=datetime(2026,12,20); rows=[]
    for i in range(n):
        acct_n=rng.randint(1,400); acct=f"ACC{acct_n:04d}"; ts=start+timedelta(minutes=rng.randint(0,6*24*60))
        amt=round(max(50,rng.gauss(2500,1200)),2)
        rows.append(dict(txn_id=f"TXN{i:06d}",account=acct,ts=ts,amount=amt,city=cities[acct_n%len(cities)] if rng.random()<0.92 else rng.choice(cities),channel=rng.choice(["UPI","card","netbanking"])))
    # inject known anomalies
    for j in range(60):
        rows.append(dict(txn_id=f"ANOM{j:03d}",account=f"ACC{rng.randint(1,400):04d}",ts=start+timedelta(hours=rng.randint(0,140)),amount=round(rng.uniform(80000,250000),2),city=rng.choice(cities),channel="card"))
    return pd.DataFrame(rows).sort_values("ts").reset_index(drop=True)
def score(df):
    df=df.copy(); df["ts"]=pd.to_datetime(df["ts"])
    g=df.groupby("account")["amount"]; df["z"]=(df["amount"]-g.transform("mean"))/g.transform("std").fillna(1).replace(0,1)
    df=df.sort_values(["account","ts"])
    df["prev_ts"]=df.groupby("account")["ts"].shift(); df["prev_city"]=df.groupby("account")["city"].shift()
    df["mins_since_prev"]=(df["ts"]-df["prev_ts"]).dt.total_seconds()/60
    df["flag_outlier"]=df["z"]>3
    df["flag_velocity"]=df["mins_since_prev"]<2
    df["flag_travel"]=(df["mins_since_prev"]<60)&(df["city"]!=df["prev_city"])&df["prev_city"].notna()
    df["flag_night_hv"]=(df["ts"].dt.hour<5)&(df["amount"]>20000)
    flags=["flag_outlier","flag_velocity","flag_travel","flag_night_hv"]
    df["risk_score"]=df[flags].sum(axis=1)*25
    df["alert"]=df["risk_score"]>=25
    return df
def main():
    df=score(generate()); alerts=df[df.alert].copy()
    out=os.path.join(ROOT,"output"); os.makedirs(out,exist_ok=True)
    alerts.to_csv(os.path.join(out,"alerts.csv"),index=False)
    summary=df[["flag_outlier","flag_velocity","flag_travel","flag_night_hv"]].sum()
    con=sqlite3.connect(os.path.join(out,"anomaly.db")); df.to_sql("transactions",con,if_exists="replace",index=False); con.close()
    injected=int(alerts.txn_id.str.startswith("ANOM").sum())
    html=f"""<html><head><title>Transaction Anomaly Monitor</title></head><body style="font-family:sans-serif">
    <h1>Real-Time Transaction Anomaly Monitor</h1><p>Synthetic data (seed 42). Transactions scored: {len(df):,} · Alerts: {len(alerts):,} ({len(alerts)/len(df):.1%}) · Injected anomalies caught: {injected}/60</p>
    <h2>Flags</h2><ul>{''.join(f'<li>{k}: {v}</li>' for k,v in summary.items())}</ul>
    <h2>Top alerts</h2>{alerts.nlargest(10,'amount')[['txn_id','account','ts','amount','city','risk_score']].to_html(index=False)}</body></html>"""
    open(os.path.join(out,"dashboard.html"),"w").write(html)
    print(f"scored={len(df)} alerts={len(alerts)} injected_caught={injected}/60")
    print(summary.to_dict())
if __name__=="__main__": main()
