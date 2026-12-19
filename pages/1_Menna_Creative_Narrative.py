from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]/"client_drops"/"menna"
st.set_page_config(page_title="Menna · Creative Narrative",page_icon="🎨",layout="wide")
st.title("🎨 Menna · Creative Campaign & Narrative")
st.caption("Faculty of Arts · campaign flight overview")
def load(label,name):
    f=st.sidebar.file_uploader(label,type="csv",key=name)
    return pd.read_csv(f) if f else pd.read_csv(ROOT/name)
st.sidebar.header("Client drop overrides")
ads=load("Meta ads export","meta_ads_export_v2.csv"); comments=load("Social comments sample","social_comments_sample.csv")
ads.columns=ads.columns.str.strip().str.lower(); comments.columns=comments.columns.str.strip().str.lower()
for c in ["impressions","clicks","saves","shares"]:
    if c not in ads: ads[c]=0
    ads[c]=pd.to_numeric(ads[c].astype(str).str.replace(",","",regex=False),errors="coerce").fillna(0)
if "spend_egp" not in ads: ads["spend_egp"]=0
ads["spend_egp"]=pd.to_numeric(ads.spend_egp.astype(str).str.replace(",","",regex=False),errors="coerce").fillna(0)
ads["date"]=pd.to_datetime(ads.get("date"),format="mixed",errors="coerce")
angles={"heritage":"Heritage","lifestyle":"Lifestyle","humor":"Humor","social proof":"Social Proof"}
ads["creative_angle"]=ads.creative_angle.fillna("Unlabelled").astype(str).str.strip().str.lower().map(angles).fillna("Unlabelled")
comments["flight_date"]=pd.to_datetime(comments.get("flight_date"),format="mixed",errors="coerce")
comments["sentiment_label"]=comments.get("sentiment_label",pd.Series(index=comments.index,dtype=object)).fillna("").astype(str).str.strip().str.lower().replace("","Unlabelled")
impr=ads.impressions.sum(); clicks=ads.clicks.sum(); pos=(comments.sentiment_label=="positive").sum(); neg=(comments.sentiment_label=="negative").sum()
c=st.columns(5); c[0].metric("Impressions",f"{impr:,.0f}"); c[1].metric("CTR",f"{clicks/impr:.2%}" if impr else "—"); c[2].metric("Engagement rate",f"{(ads.saves.sum()+ads.shares.sum())/impr:.2%}" if impr else "—"); c[3].metric("Saves / shares",f"{ads.saves.sum()/ads.shares.sum():.2f}×" if ads.shares.sum() else "—"); c[4].metric("Net sentiment",f"{(pos-neg)/(pos+neg):+.0%}" if pos+neg else "—")
a,b=st.columns([1.2,1]);
with a:
 st.subheader("Creative angle matrix"); opt=["All"]+sorted(ads.creative_angle.unique()); sel=st.selectbox("Filter angle",opt); data=ads if sel=="All" else ads[ads.creative_angle==sel]
 m=data.groupby("creative_angle",as_index=False).agg(Impressions=("impressions","sum"),Clicks=("clicks","sum"),Saves=("saves","sum"),Shares=("shares","sum"),Spend_EGP=("spend_egp","sum")); m["CTR"]=m.Clicks/m.Impressions.replace(0,np.nan)
 st.dataframe(m.style.format({"Spend_EGP":"{:,.2f}","CTR":"{:.2%}"}),use_container_width=True,hide_index=True)
 if len(m): st.plotly_chart(px.bar(m,x="creative_angle",y="CTR",color="creative_angle",title="CTR by creative angle"),use_container_width=True)
with b:
 st.subheader("Sentiment pulse"); valid=comments[comments.flight_date.notna()&comments.sentiment_label.isin(["positive","neutral","negative","mixed"])]
 if len(valid): st.plotly_chart(px.area(valid.groupby(["flight_date","sentiment_label"]).size().reset_index(name="comments"),x="flight_date",y="comments",color="sentiment_label",title="Audience sentiment by flight date"),use_container_width=True)
 else: st.info("No labeled comments with valid dates.")
st.subheader("Creative fatigue")
f=ads.dropna(subset=["date"]).groupby("date",as_index=False).agg(Impressions=("impressions","sum"),Clicks=("clicks","sum")); f["CTR"]=f.Clicks/f.Impressions.replace(0,np.nan); f["Frequency / day"]=np.arange(1,len(f)+1); f["Refresh candidate"]=f.CTR<f.CTR.median()*.8
if len(f):
 st.plotly_chart(px.scatter(f,x="Frequency / day",y="CTR",size="Impressions",color="Refresh candidate",hover_data=["date"],title="CTR versus delivery frequency"),use_container_width=True)
 if f["Refresh candidate"].any(): st.warning(f"🔄 Refresh candidate · {int(f['Refresh candidate'].sum())} day(s) below 80% of median CTR")
 else: st.success("Creative is holding above the fatigue threshold.")
with st.expander("Normalization notes"): st.write("Mixed ISO and US slash dates are parsed; commas are removed from spend; angles are trimmed and canonicalized. Missing sentiment is Unlabelled and excluded from pulse and net sentiment.")
