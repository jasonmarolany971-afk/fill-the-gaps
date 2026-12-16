"""Phase 3. usage: uncertainty.py models   (comma list = ensemble)
1) fit calibration on validation scenes only -> results/calibration.json
2) apply on test / held-out: official metrics (results/model_final.csv), coverage, NLL, sparsification."""
from model import *; from bench import bench_frames; from eval_model import pre; from multiprocessing import Pool; import json
LEV=np.array([.1,.2,.3,.4,.5,.6,.683,.7,.8,.9,.95,.99]); Q=np.linspace(0,.95,20)
def work(a):
    meta,g,r,m,al,ep,cal=a; s=np.sqrt(al**2+ep**2)*(cal["scale"] if cal else 1); e=np.abs(g-r)[m]; u=np.maximum(s[m],1e-9*np.ptp(g)); rg=np.ptp(g)
    row={**meta,**compute_metrics(g,r,m,s)}
    row["NLL"]=float(np.mean(.5*(e/u)**2+np.log(u/rg)+.5*np.log(2*np.pi)))          # errors in units of the data range
    row["epi_share"]=float((ep[m]**2).sum()/((al[m]**2+ep[m]**2).sum()+1e-30))
    o=np.argsort(-u); oe=np.sort(e)[::-1]; c=lambda v:[float(np.sqrt(np.mean(v[int(q*len(v)):]**2))/rg) for q in Q]
    row["sp_model"],row["sp_oracle"]=json.dumps(c(e[o])),json.dumps(c(oe))
    if cal:
        for l,k in zip(LEV,cal["k"]): row[f"cov_{l:g}"]=float(np.mean(e<=k*u))        # k: quantiles fitted on validation
        from scipy.stats import norm
        for l in LEV: row[f"gcov_{l:g}"]=float(np.mean(e<=norm.ppf(.5+l/2)*u))        # plain Gaussian intervals
    z=np.random.default_rng(0).choice(e/u,min(1500,len(e)),replace=False); return row,z
def run(models,splits,cal,tag="unet_ens"):
    fr=bench_frames(); fr=fr[fr.split.isin(splits)]; J=[(r._asdict(),p,f) for r in fr.itertuples(index=False) for p,f in BENCH]
    def gen(po):
        for r,p,f,g,m,x,pr in po.imap(pre,J,chunksize=4):
            st=r["modality"]=="STEM"; ms=models["STEM" if st else "SICM"]; mean,al,ep=predict(ms,x,m,st,pre=pr)
            yield dict(method=tag,split=r["split"],seq=r["seq"],key=r["key"],pattern=p,nominal=f),g,mean,m,al,ep,(cal or {}).get("STEM" if st else "SICM")
    with Pool(5) as po,Pool(4) as pq: O=list(pq.imap(work,gen(po),chunksize=4))
    return pd.DataFrame([o[0] for o in O]),[o[1] for o in O]
if __name__=="__main__":
    M=json.load(open(ROOT/"models/final.json")); models={k:[load(n) for n in v] for k,v in M.items()}; cal={}
    for mod,sp in (("SICM","val"),("STEM","stem_val")):
        d,z=run(models,[sp],None); z=np.concatenate(z)
        s=float(np.quantile(z,.9)/1.645); cal[mod]=dict(scale=s,nll_scale=float(np.sqrt(np.mean(z**2))),k=[float(np.quantile(z/s,l)) for l in LEV],levels=LEV.tolist(),fitted_on=sp)
        print(mod,"before: cov90",round(d.coverage_90.mean(),3),"NLL",round(d.NLL.mean(),3),cal[mod],flush=True)
    json.dump(cal,open(ROOT/"results/calibration.json","w"),indent=1)
    d,_=run(models,["val","stem_val","test","heldout","stem_test"],cal); d.to_csv(ROOT/"results/model_final.csv",index=False)
    b=pd.read_csv(ROOT/"results/baselines.csv"); a=pd.concat([b,d])
    print(a.groupby(["split","method"])[["NRMSE","PSNR","SSIM","Pearson","gradient_Pearson","distribution_distance","spectrum_error","uncertainty_vs_error_Pearson","coverage_90","NLL"]].mean().round(4).to_string())
    print(d.groupby("split")[[c for c in d if c.startswith(("cov_","gcov_"))]+["epi_share"]].mean().round(3).T.to_string())
