"""Step 1 - rebuild every aggregated table in /data and outputs/expected_values.json from the raw billing CSVs.

Usage:  python code/01_build_summary_tables.py <folder with raw CSVs> [repo root]
The raw training files are not redistributed here; point the first argument at your own copy
(FactTable.csv, DimPayer.csv, DimHospital.csv, DimCptCode.csv, DimPhysician.csv, DimSpeciality.csv, DimTransaction.csv).
"""
import sys, os, json
import pandas as pd, numpy as np
D = sys.argv[1].rstrip("/\\") + os.sep
ROOT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

f=pd.read_csv(D+'FactTable.csv',low_memory=False)
def pdte(s):
    a=pd.to_datetime(s,format='%d-%m-%Y',errors='coerce'); b=pd.to_datetime(s.where(s.str.contains('/')),format='%m/%d/%Y',errors='coerce'); return a.fillna(b)
f['svc']=pdte(f.dimDateServicePK); f['post']=pdte(f.dimDatePostPK)
f['adj_err']=pd.to_numeric(f.Adjustment,errors='coerce').isna(); f['adj']=pd.to_numeric(f.Adjustment,errors='coerce').fillna(0)
f['gross']=f['Gross Expenses']; f['ins']=f.Insurance_Payment; f['pat']=f.Patient_Payment; f['pay']=f.ins+f.pat
f['open']=f.gross-f.adj-f.pay
tx=pd.read_csv(D+'DimTransaction.csv'); pa=pd.read_csv(D+'DimPayer.csv'); lo=pd.read_csv(D+'DimHospital.csv'); cp=pd.read_csv(D+'DimCptCode.csv'); ph=pd.read_csv(D+'DimPhysician.csv',dtype={'SpecialityCode':str}); sp=pd.read_csv(D+'DimSpeciality.csv',dtype={'SpecialityCode':str},encoding='utf-8-sig')
f=f.merge(tx[['dimTransactionPK','AdjustmentReason']],on='dimTransactionPK').merge(pa,on='dimPayerPK').merge(lo,on='dimLocationPK').merge(cp[['dimCPTCodePK','CptGrouping']],on='dimCPTCodePK')
f=f.merge(ph[['dimPhysicianPK','SpecialityCode','ProviderFTE']],on='dimPhysicianPK').merge(sp[['SpecialityCode','ProviderSpecialty']],on='SpecialityCode',how='left')
assert len(f)==83999
f['contr']=np.where(f.AdjustmentReason=='Contractual',f.adj,0); f['den_adj']=np.where(f.AdjustmentReason=='Denial',f.adj,0); f['den_gross']=np.where(f.AdjustmentReason=='Denial',f.gross,0)
def kp(g):
    G=g.gross.sum();P=g.pay.sum();A=g.adj.sum()
    return dict(rows=int(len(g)),gross=G,adj=A,ins=g.ins.sum(),pat=g.pat.sum(),pay=P,open=G-A-P,ar=g.AR.sum(),yield_=P/G if G else None,net_rate=P/(G-A) if G-A else None,adj_rate=A/G if G else None,
        contractual=g.contr.sum(),denial_adj=g.den_adj.sum(),other_adj=A-g.contr.sum()-g.den_adj.sum(),denied=g.den_gross.sum(),units=int(g.CPTUnits.sum()),patients=int(g.dimPatientPK.nunique()),providers=int(g.dimPhysicianPK.nunique()))
E={}
E['total']=kp(f)
for key,col in [('payer','PayerName'),('location','LocationName'),('cpt_group','CptGrouping'),('adj_reason','AdjustmentReason'),('specialty','ProviderSpecialty')]:
    E[key]={str(k):kp(g) for k,g in f.groupby(col)}
E['monthly_service']={str(k):kp(g) for k,g in f.groupby(f.svc.dt.to_period('M'))}
E['monthly_post_gross']={str(k):g.gross.sum() for k,g in f.groupby(f.post.dt.to_period('M'))}
# FTE
act=f.groupby('dimPhysicianPK').size().index; E['total']['active_fte']=float(ph[ph.dimPhysicianPK.isin(act)].ProviderFTE.sum())
sf=f.groupby('ProviderSpecialty').dimPhysicianPK.unique()
for s,pids in sf.items(): E['specialty'][s]['active_fte']=float(ph[ph.dimPhysicianPK.isin(pids)].ProviderFTE.sum())
# data quality
E['dq']=dict(rows=len(f),adj_errors=int(f.adj_err.sum()),no_service_date=int(f.svc.isna().sum()),no_post_date=int(f.post.isna().sum()),posted_before_service=int(((f.post-f.svc).dt.days<0).sum()),neg_ar=int((f.AR<0).sum()),
    ar_reconcile_rows=int((abs(f.AR-f.open_row if 'open_row' in f else f.AR-(f.gross-f.adj-f.pay))<0.01).sum()),avg_lag=float((f.post-f.svc).dt.days.mean()),
    service_min=str(f.svc.min().date()),service_max=str(f.svc.max().date()),post_max=str(f.post.max().date()))
E['dq']['ar_reconcile_pct']=E['dq']['ar_reconcile_rows']/E['dq']['rows']
# scenario: bench best payer
y={k:v['yield_'] for k,v in E['payer'].items()}; best=max(y.values())
E['scenario']=dict(best_payer_yield=best,per_payer={k:E['payer'][k]['gross']*max(0,best-y[k]) for k in y})
E['scenario']['full_closure_total']=sum(E['scenario']['per_payer'].values())
E['scenario']['at_50pct']=0.5*E['scenario']['full_closure_total']
E['original_model_reference']=dict(rows=83989,gross=12958739.97,pay=8986938.21,ar=3971801.76,monthly_gross_original={'2019-12':4536021.05,'2020-01':2010431.52,'2020-02':1683872.83,'2020-03':1266976.41,'2020-04':483683.44,'2020-05':207488.29,'2020-06':471602.31,'2020-07':383560.9,'2020-08':306612.68,'2020-09':183358.86,'2020-10':1030527.38,'2020-11':289681.9,'2020-12':104922.4})
os.makedirs(os.path.join(ROOT,"outputs"),exist_ok=True); os.makedirs(os.path.join(ROOT,"data"),exist_ok=True)
json.dump(E,open(os.path.join(ROOT,"outputs","expected_values.json"),"w"),indent=1,default=float)
def tab(key,name):
    df=pd.DataFrame(E[key]).T.reset_index().rename(columns={"index":name})
    df=df.rename(columns={"yield_":"collection_yield","net_rate":"net_collection_rate"})
    df.round(4).to_csv(os.path.join(ROOT,"data",f"summary_by_{key}.csv"),index=False)
for k,n in [("payer","payer"),("location","location"),("cpt_group","cpt_group"),("adj_reason","adjustment_reason"),("specialty","specialty"),("monthly_service","service_month")]: tab(k,n)
pd.DataFrame([E["dq"]]).T.reset_index().rename(columns={"index":"check",0:"value"}).to_csv(os.path.join(ROOT,"data","data_quality_summary.csv"),index=False)
pd.DataFrame({"payer":list(E["scenario"]["per_payer"]),"gap_closure_value_at_100pct":list(E["scenario"]["per_payer"].values())}).round(2).to_csv(os.path.join(ROOT,"data","scenario_gap_closure.csv"),index=False)
print("rows",E["total"]["rows"],"gross",round(E["total"]["gross"],2),"payments",round(E["total"]["pay"],2))
