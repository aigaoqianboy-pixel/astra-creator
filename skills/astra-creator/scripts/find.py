"""Search the independent production notes packaged alongside this Skill."""
from pathlib import Path
import argparse
import json
import re
import unicodedata

def norm(s):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s).lower())

def select(records, queries):
    q = [norm(v) for v in queries if norm(v)]
    ranked = []
    for item in records:
        if item["id"] in q:
            return [item]
        key = norm(" ".join([item[k] for k in ("type","method","title","terms")]))
        content = norm(" ".join(item.values()))
        score = sum(12 if v in {norm(tag) for tag in item["terms"].split()} else 5 if v in key else 2 if v in content else 0 for v in q)
        if score or not q:
            ranked.append((score, item))
    return [item for _,item in sorted(ranked, key=lambda x:-x[0])]

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="用案例编号或几个关键词查找创作方法")
    p.add_argument("terms",nargs="*")
    p.add_argument("--limit",type=int,default=3)
    args=p.parse_args()
    records=json.loads((Path(__file__).resolve().parents[1]/"references/catalog.json").read_text(encoding="utf-8"))
    result=select(records,args.terms)
    if not result:
        print("没有匹配的先例。按交付物参阅 references/index.md。")
    for item in result[:max(1,args.limit)]:
        print("{id} · {type} · {method}　{title}\n{by}　{url}\n同类创作　{prompt}\n制作　{rule}\n验收　{check}\n返修　{fix}\n".format(**item))
