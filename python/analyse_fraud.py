from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

BASE=Path(__file__).resolve().parents[1]
DATA=BASE/"data/credit_card_transactions.csv"
OUT=BASE/"reports"; OUT.mkdir(exist_ok=True)

def add_rules(df):
    x=df.sort_values(["card_id","transaction_timestamp","transaction_id"]).copy()
    # Count transactions in the trailing 10-minute interval, including current row.
    counts=[]
    for card, g in x.groupby("card_id",sort=False):
        times=g.transaction_timestamp.astype("int64").to_numpy()
        left=0; arr=[]
        for right,t in enumerate(times):
            while t-times[left] > 10*60*1_000_000_000:
                left+=1
            arr.append(right-left+1)
        counts.extend(zip(g.index,arr))
    velocity=pd.Series(dict(counts))
    x["velocity_count_10m"]=velocity.reindex(x.index).astype(int)
    x["rule_high_amount"]=(x.amount>=2500).astype(int)
    x["rule_velocity"]=(x.velocity_count_10m>=3).astype(int)
    x["rule_foreign_high_value"]=((x.country!="India") & (x.amount>=1200)).astype(int)
    x["is_flagged"]=((x[["rule_high_amount","rule_velocity","rule_foreign_high_value"]].sum(axis=1))>0).astype(int)
    x["triggered_rules"]=x.apply(lambda r:", ".join(name for name,col in [
        ("high_amount","rule_high_amount"),("velocity_10m","rule_velocity"),
        ("foreign_high_value","rule_foreign_high_value")] if r[col]),axis=1)
    return x

def main():
    raw=pd.read_csv(DATA)
    required=["transaction_id","card_id","transaction_timestamp","amount","country","channel","merchant_id","is_fraud"]
    missing=sorted(set(required)-set(raw.columns))
    if missing: raise ValueError(f"Missing columns: {missing}")
    raw["transaction_timestamp"]=pd.to_datetime(raw.transaction_timestamp,errors="coerce")
    raw["amount"]=pd.to_numeric(raw.amount,errors="coerce")
    raw["is_fraud"]=pd.to_numeric(raw.is_fraud,errors="coerce")
    quality=[
        f"Raw rows: {len(raw)}",
        f"Exact duplicate rows: {int(raw.duplicated().sum())}",
        f"Duplicate transaction IDs: {int(raw.transaction_id.duplicated().sum())}",
        f"Missing timestamps: {int(raw.transaction_timestamp.isna().sum())}",
        f"Missing amounts: {int(raw.amount.isna().sum())}",
        f"Non-positive amounts: {int((raw.amount<=0).sum())}",
        f"Fraud label distribution:\\n{raw.is_fraud.value_counts(dropna=False).to_string()}"
    ]
    (OUT/"data_quality_report.txt").write_text("\\n\\n".join(quality),encoding="utf-8")
    df=raw.drop_duplicates().dropna(subset=required).copy()
    df=df[(df.amount>0)&df.is_fraud.isin([0,1])]
    df["is_fraud"]=df.is_fraud.astype(int)
    flagged=add_rules(df)
    tp=int(((flagged.is_flagged==1)&(flagged.is_fraud==1)).sum())
    fp=int(((flagged.is_flagged==1)&(flagged.is_fraud==0)).sum())
    fn=int(((flagged.is_flagged==0)&(flagged.is_fraud==1)).sum())
    tn=int(((flagged.is_flagged==0)&(flagged.is_fraud==0)).sum())
    precision=tp/(tp+fp) if tp+fp else 0
    recall=tp/(tp+fn) if tp+fn else 0
    f1=2*precision*recall/(precision+recall) if precision+recall else 0
    metrics=pd.DataFrame([
        ["True Positive",tp],["False Positive",fp],["False Negative",fn],["True Negative",tn],
        ["Precision",round(precision,4)],["Recall",round(recall,4)],["F1 Score",round(f1,4)],
        ["Fraud prevalence",round(flagged.is_fraud.mean(),4)],["Flag rate",round(flagged.is_flagged.mean(),4)]
    ],columns=["metric","value"])
    metrics.to_csv(OUT/"fraud_evaluation_metrics.csv",index=False)
    flagged.to_csv(OUT/"flagged_transactions.csv",index=False)
    # Rule contribution and overlap
    rule_summary=[]
    for col,label in [("rule_high_amount","High amount"),("rule_velocity","Velocity >=3 / 10m"),("rule_foreign_high_value","Foreign high value")]:
        mask=flagged[col].eq(1)
        rule_summary.append([label,int(mask.sum()),int(flagged.loc[mask,"is_fraud"].sum()),round(float(flagged.loc[mask,"is_fraud"].mean()),4) if mask.any() else 0])
    pd.DataFrame(rule_summary,columns=["rule","flagged_transactions","labelled_fraud","fraud_share_in_rule_flags"]).to_csv(OUT/"rule_summary.csv",index=False)
    by_channel=flagged.groupby("channel",as_index=False).agg(transactions=("transaction_id","count"),flagged=("is_flagged","sum"),labelled_fraud=("is_fraud","sum"))
    by_channel["flag_rate_pct"]=(100*by_channel.flagged/by_channel.transactions).round(2)
    by_channel.to_csv(OUT/"channel_summary.csv",index=False)
    flagged["transaction_date"]=flagged.transaction_timestamp.dt.date
    daily=flagged.groupby("transaction_date",as_index=False).agg(transactions=("transaction_id","count"),flagged=("is_flagged","sum"),fraud=("is_fraud","sum"))
    daily.to_csv(OUT/"daily_fraud_trend.csv",index=False)
    # Explicit midnight edge-case audit: velocity flags within 10 minutes but across calendar date.
    x=flagged.sort_values(["card_id","transaction_timestamp"])
    cross=[]
    for card,g in x.groupby("card_id"):
        g=g.reset_index(drop=True)
        for i in range(1,len(g)):
            delta=(g.loc[i,"transaction_timestamp"]-g.loc[i-1,"transaction_timestamp"]).total_seconds()/60
            if 0<delta<=10 and g.loc[i,"transaction_timestamp"].date()!=g.loc[i-1,"transaction_timestamp"].date():
                cross.append([card,g.loc[i-1,"transaction_id"],g.loc[i,"transaction_id"],g.loc[i-1,"transaction_timestamp"],g.loc[i,"transaction_timestamp"],delta])
    pd.DataFrame(cross,columns=["card_id","previous_transaction_id","current_transaction_id","previous_timestamp","current_timestamp","gap_minutes"]).to_csv(OUT/"midnight_edge_cases.csv",index=False)
    summary=[
        "CREDIT CARD FRAUD PATTERN ANALYSIS","",
        f"Raw rows: {len(raw)}",f"Clean rows after exact deduplication: {len(flagged)}",
        f"Fraud prevalence: {flagged.is_fraud.mean()*100:.2f}%",
        f"Flagged transactions: {int(flagged.is_flagged.sum())}",
        f"True positives: {tp}",f"False positives: {fp}",f"False negatives: {fn}",f"True negatives: {tn}",
        f"Precision: {precision:.4f}",f"Recall: {recall:.4f}",f"F1 score: {f1:.4f}",
        f"Midnight cross-date velocity pairs: {len(cross)}",
        "Rules: amount >= 2500; >=3 transactions per card in rolling 10 minutes; non-India country and amount >= 1200.",
        "All records are synthetic and for education only."
    ]
    (OUT/"insights.txt").write_text("\\n".join(summary),encoding="utf-8")
    # Charts
    cm=pd.DataFrame([[tn,fp],[fn,tp]],index=["Actual legitimate","Actual fraud"],columns=["Not flagged","Flagged"])
    ax=cm.plot.bar(stacked=True,title="Rule-based Flagging vs Ground Truth",figsize=(8,5))
    ax.set_ylabel("Transactions"); plt.tight_layout(); plt.savefig(OUT/"confusion_matrix.png",dpi=150); plt.close()
    rs=pd.read_csv(OUT/"rule_summary.csv")
    ax=rs.plot.bar(x="rule",y="flagged_transactions",legend=False,title="Transactions Flagged by Rule",figsize=(8,5))
    ax.set_ylabel("Flagged transactions"); ax.tick_params(axis="x",rotation=15); plt.tight_layout(); plt.savefig(OUT/"rule_flags.png",dpi=150); plt.close()
    ax=by_channel.plot.bar(x="channel",y="flag_rate_pct",legend=False,title="Flag Rate by Transaction Channel",figsize=(8,5))
    ax.set_ylabel("Flag rate (%)"); plt.tight_layout(); plt.savefig(OUT/"channel_flag_rate.png",dpi=150); plt.close()
    print({"transactions":len(flagged),"fraud_prevalence_pct":round(100*flagged.is_fraud.mean(),2),
           "flagged":int(flagged.is_flagged.sum()),"precision":round(precision,4),"recall":round(recall,4),"f1":round(f1,4),
           "midnight_pairs":len(cross)})
if __name__=="__main__": main()
