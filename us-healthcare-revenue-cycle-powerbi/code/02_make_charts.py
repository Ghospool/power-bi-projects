"""Step 2 - draw the four analysis charts in /images from outputs/expected_values.json (run step 1 first)."""
import json, os, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..")+os.sep
E=json.load(open(P+"outputs/expected_values.json")); A=P+"images/"
NAVY="#0B2A4A";BLUE="#1F6FB2";TEAL="#1FA39A";SLATE="#5B6B7F";AMBER="#E0A526";RED="#C8453D";GREEN="#2E9E6B";LIGHT="#F3F5F8"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False,"axes.edgecolor":"#C9D1DB","axes.labelcolor":SLATE,"xtick.color":SLATE,"ytick.color":SLATE,"axes.titleweight":"bold","axes.titlecolor":NAVY,"axes.titlesize":11})
M=lambda v:f"\\${v/1e6:.2f}M"
# 1 date fix comparison
orig=E["original_model_reference"]["monthly_gross_original"]; fixed={k:v["gross"] for k,v in E["monthly_service"].items()}
months=sorted(set(orig)|set(fixed)); x=np.arange(len(months)); lab=[__import__("datetime").datetime.strptime(m,"%Y-%m").strftime("%b %y") for m in months]
fig,ax=plt.subplots(figsize=(9,3.8),dpi=200)
ax.bar(x-0.2,[orig.get(m,0)/1e6 for m in months],0.4,color="#B7C2CF",label="Original model (day/month swapped on 33,293 rows)")
ax.bar(x+0.2,[fixed.get(m,0)/1e6 for m in months],0.4,color=BLUE,label="Corrected (both date formats parsed)")
ax.set_xticks(x);ax.set_xticklabels(lab,fontsize=8);ax.set_ylabel("Gross charges (\\$M)");ax.legend(frameon=False,fontsize=8,loc="upper right")
ax.annotate("False Oct-20 spike",xy=(10-0.2,1.03),xytext=(8.3,3.2),fontsize=8,color=RED,arrowprops=dict(arrowstyle="->",color=RED))
ax.annotate("Jan-20 understated\nby \\$4.4M",xy=(1+0.2,6.43),xytext=(2.3,5.6),fontsize=8,color=NAVY,arrowprops=dict(arrowstyle="->",color=NAVY))
ax.set_title("Date parsing defect: monthly gross charges, original vs corrected",loc="left");fig.tight_layout();fig.savefig(A+"01_date_fix_before_after.png");plt.close()
# 2 waterfall
t=E["total"]; steps=[("Gross\ncharges",t["gross"]),("Contractual\nadj.",-t["contractual"]),("Denial\nadj.",-t["denial_adj"]),("Other\nadj.",-t["other_adj"]),("Insurance\npayments",-t["ins"]),("Patient\npayments",-t["pat"])]
fig,ax=plt.subplots(figsize=(9,3.8),dpi=200); run=0
for i,(n,v) in enumerate(steps):
    if i==0: ax.bar(i,v/1e6,color=NAVY); run=v; ax.text(i,v/1e6+.15,M(v),ha="center",fontsize=8)
    else:
        col=TEAL if "payments" in n else (RED if "Denial" in n else SLATE)
        ax.bar(i,v/1e6,bottom=run/1e6,color=col); ax.text(i,(run)/1e6+.15,"-"+M(-v),ha="center",fontsize=8); run+=v
ax.bar(len(steps),run/1e6,color=AMBER); ax.text(len(steps),run/1e6+.15,M(run),ha="center",fontsize=8)
ax.set_ylim(0,14.5);ax.set_xticks(range(len(steps)+1));ax.set_xticklabels([s[0] for s in steps]+["Open\nbalance"],fontsize=8);ax.set_ylabel("\\$M")
ax.set_title("Where each charge dollar goes: \\$12.96M gross to \\$2.62M open balance (derived)",loc="left");fig.tight_layout();fig.savefig(A+"02_revenue_waterfall.png");plt.close()
# 3 payer yield + denied
pay=E["payer"]; order=sorted(pay,key=lambda k:-pay[k]["gross"]); ny=t["yield_"]
fig,axs=plt.subplots(1,2,figsize=(9,3.6),dpi=200)
axs[0].barh(order[::-1],[pay[k]["yield_"]*100 for k in order[::-1]],color=[RED if pay[k]["yield_"]<ny-0.03 else BLUE for k in order[::-1]])
axs[0].axvline(ny*100,color=NAVY,ls="--",lw=1);axs[0].text(ny*100+.3,3.4,f"Network {ny*100:.1f}%",fontsize=8,color=NAVY)
for i,k in enumerate(order[::-1]): axs[0].text(pay[k]["yield_"]*100+.3,i,f'{pay[k]["yield_"]*100:.1f}%',va="center",fontsize=8)
axs[0].set_xlim(55,76);axs[0].set_title("Collection yield by payer (%)",loc="left")
axs[1].barh(order[::-1],[pay[k]["denied"]/1e3 for k in order[::-1]],color=SLATE)
for i,k in enumerate(order[::-1]): axs[1].text(pay[k]["denied"]/1e3+4,i,f'\\${pay[k]["denied"]/1e3:,.0f}K ({pay[k]["denied"]/pay[k]["gross"]*100:.1f}% of gross)',va="center",fontsize=7.5)
axs[1].set_xlim(0,450);axs[1].set_title("Denied charges by payer (\\$K)",loc="left");axs[1].set_yticklabels([])
fig.tight_layout();fig.savefig(A+"03_payer_yield_and_denials.png");plt.close()
# 4 scenario
sc=E["scenario"]; fig,ax=plt.subplots(figsize=(9,3.2),dpi=200)
pcts=np.arange(0,1.01,.1); ax.plot(pcts*100,[sc["full_closure_total"]*p/1e3 for p in pcts],color=GREEN,marker="o")
ax.set_xlabel("Share of each payer's yield gap to best payer closed (%)");ax.set_ylabel("Additional collections (\\$K)")
ax.set_title("Illustrative scenario: collections uplift by gap closure (not a forecast)",loc="left")
for p in (0.5,1.0): ax.annotate(f"\\${sc['full_closure_total']*p/1e3:,.0f}K",(p*100,sc["full_closure_total"]*p/1e3),textcoords="offset points",xytext=(-12,8),fontsize=8)
fig.tight_layout();fig.savefig(A+"04_scenario_gap_closure.png");plt.close()
