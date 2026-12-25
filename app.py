import csv, sys
from pathlib import Path
import pandas as pd
import streamlit as st
sys.path.insert(0,str(Path(__file__).parent/"src"))
from tagger import tag_rows

st.set_page_config(page_title="Menu Allergen Tagger",page_icon="🥗",layout="wide")
st.title("🥗 Menu Allergen Tagger")
st.caption("Conservative, explainable tagging with a human-review queue")
uploaded=st.file_uploader("Upload menu.csv (or use the included sample)",type=["csv"])
path=Path(__file__).parent/"data"/"menu.csv"
if uploaded:
    dishes=pd.read_csv(uploaded).fillna("")
elif path.exists():
    dishes=pd.read_csv(path).fillna("")
else:
    st.info("Upload the supplied menu.csv to begin."); st.stop()
required={"id","restaurant","dish_name","description","price"}
if not required.issubset(dishes.columns):
    st.error(f"Missing columns: {sorted(required-set(dishes.columns))}"); st.stop()
tagged=tag_rows(dishes.to_dict("records"))
out=pd.DataFrame(tagged)[["id","diet","nuts","dairy","gluten","needs_review"]]
review=dishes.merge(pd.DataFrame(tagged)[["id","needs_review","reason"]],on="id")
a,b,c=st.columns(3)
a.metric("Total dishes",len(out))
b.metric("Auto-tagged",(out.needs_review=="no").sum())
c.metric("Human review",(out.needs_review=="yes").sum())
st.subheader("Diet breakdown")
st.bar_chart(out[out.needs_review=="no"].diet.value_counts())
st.subheader("Tagging results")
st.dataframe(out,use_container_width=True,hide_index=True)
st.subheader("Human review queue")
st.dataframe(review[review.needs_review=="yes"][["id","restaurant","dish_name","description","reason"]],use_container_width=True,hide_index=True)
st.download_button("Download tags.csv",out.to_csv(index=False).encode(),file_name="tags.csv",mime="text/csv")
st.download_button("Download review_queue.csv",review[review.needs_review=="yes"].to_csv(index=False).encode(),file_name="review_queue.csv",mime="text/csv")
