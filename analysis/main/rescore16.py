# Recompute value scores for respondents with at least 16 valid portrait items (was 17).
import pandas as pd, numpy as np, sys
V=dict(conformity=['ipfrule','ipbhprp'],tradition=['ipmodst','imptrad'],benevolence=['iphlppl','iplylfr'],universalism=['ipeqopt','ipudrst','impenv'],selfdirection=['ipcrtiv','impfree'],stimulation=['impdiff','ipadvnt'],hedonism=['ipgdtim','impfun'],achievement=['ipshabt','ipsuces'],power=['imprich','iprspot'],security=['impsafe','ipstrgv'])
HO=dict(conservation=['conformity','tradition','security'],openness=['selfdirection','stimulation','hedonism'],selftransc=['benevolence','universalism'],selfenh=['achievement','power'])
items=sum(V.values(),[])
for f in sys.argv[1:]:
    h=pd.read_csv(f,low_memory=False)
    x=h[items].where((h[items]>=1)&(h[items]<=6)); r=7-x; n=x.notna().sum(1)
    assert (n==h.n_val_items).all()
    mr=r.mean(1); ok=n>=16
    old=h['v_power'].notna().sum()
    for k,it in V.items(): h['v_'+k]=(r[it].mean(1)-mr).where(ok)
    for k,p in HO.items(): h['ho_'+k]=sum(h['v_'+q] for q in p)/len(p)
    h.to_csv(f,index=False); print(f, old, '->', h['v_power'].notna().sum())
