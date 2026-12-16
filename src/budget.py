"""Phase 4: quality vs fraction measured, per pattern; model vs classical baselines -> results/budget.csv"""
from model import *; from multiprocessing import Pool; import json
MISS=[.1,.2,.25,1/3,.5,2/3,.75,.8,.9]; PAT=["random_rows","regular_rows","pixel_runs","random_cols"]
def pre(a):
    r,p,f=a; g=images()[r["key"]].astype(float); m=bench_mask(r["key"],g.shape,p,round(f,4),seed=2000); x=np.where(m,0,g); meta=dict(split=r["split"],seq=r["seq"],key=r["key"],pattern=p,measured=round(1-f,3)); B=[]
    for n in ("biharmonic","linear","telea"): B.append(dict(method=n,**meta,**compute_metrics(g,run_fill(BASELINES[n],g,m),m)))
    return meta,g,m,x,prepare(x,m),r["modality"]=="STEM",B
def sc(a): meta,g,r,m,s=a; return dict(method="unet",**meta,**compute_metrics(g,r,m,s))
if __name__=="__main__":
    M=json.load(open(ROOT/"models/final.json")); models={k:[load(n) for n in v] for k,v in M.items()}; cal=json.load(open(ROOT/"results/calibration.json"))
    fr=pd.concat([eval_subset("test",8),eval_subset("heldout",12),eval_subset("stem_test",4)]); J=[(r._asdict(),p,f) for r in fr.itertuples(index=False) for p in PAT for f in MISS]; R=[]
    with Pool(5) as po,Pool(4) as pq:
        def gen():
            for meta,g,m,x,pr,st,B in po.imap(pre,J,chunksize=4):
                R.extend(B); k="STEM" if st else "SICM"; r,al,ep=predict(models[k],x,m,st,pre=pr); yield meta,g,r,m,apply_cal(np.sqrt(al**2+ep**2),g[~m],m,cal[k])
        U=list(pq.imap(sc,gen(),chunksize=4))
    d=pd.DataFrame(R+U); d.to_csv(ROOT/"results/budget.csv",index=False)
    for s,g in d.groupby("split"):
        for met in ("PSNR","SSIM"): print("\n",s,met); print(g.pivot_table(index=["pattern","measured"],columns="method",values=met).round(3).to_string())
