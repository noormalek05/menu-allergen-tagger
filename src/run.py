import argparse, csv, json
from pathlib import Path
from tagger import tag_rows

def main():
    p=argparse.ArgumentParser(description="Conservative menu allergen tagging service")
    p.add_argument("--input", default="data/menu.csv")
    p.add_argument("--output", default="outputs/tags.csv")
    p.add_argument("--review", default="outputs/review_queue.csv")
    a=p.parse_args()
    rows=list(csv.DictReader(open(a.input,encoding="utf-8-sig",newline="")))
    tagged=tag_rows(rows)
    Path(a.output).parent.mkdir(parents=True,exist_ok=True)
    cols=["id","diet","nuts","dairy","gluten","needs_review"]
    with open(a.output,"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=cols); w.writeheader()
        for r in tagged: w.writerow({k:r[k] for k in cols})
    with open(a.review,"w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["id","dish_name","restaurant","description","reason"])
        w.writeheader()
        for src,out in zip(rows,tagged):
            if out["needs_review"]=="yes":
                w.writerow({**{k:src.get(k,"") for k in ["id","dish_name","restaurant","description"]},"reason":out["reason"]})
    print(json.dumps({"total":len(tagged),"auto_tagged":sum(x["needs_review"]=="no" for x in tagged),
      "needs_review":sum(x["needs_review"]=="yes" for x in tagged),
      "diet":{d:sum(x["diet"]==d for x in tagged) for d in ["veg","egg","non-veg"]}},indent=2))
if __name__=="__main__": main()
