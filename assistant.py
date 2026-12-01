"""Offline BI assistant: lexical retrieval, read-only analytics tools and cited answers."""
import argparse
import json
import math
import re
import sqlite3
import urllib.request
from collections import Counter
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
STOP = set("a an the is are was were do does did we i me my to of for in on it and can you please show what which how".split())
TOKEN = re.compile(r"[a-z0-9]+")
MIN_SCORE = .36


def tokens(text):
    return [word for word in TOKEN.findall(text.lower()) if word not in STOP]


def build_index(records):
    passages = [{"id": item["id"], "example": example, "tokens": tokens(example)}
                for item in records for example in item["examples"]]
    freq = Counter(term for doc in passages for term in set(doc["tokens"]))
    idf = {term: math.log((1+len(passages))/(1+count))+1 for term, count in freq.items()}
    for doc in passages:
        doc["vector"] = vector(doc.pop("tokens"), idf)
    return {"idf": idf, "passages": passages}


def vector(words, idf):
    weights = {word: count*idf[word] for word, count in Counter(words).items() if word in idf}
    norm = math.sqrt(sum(value**2 for value in weights.values()))
    return {word: value/norm for word,value in weights.items()} if norm else {}


def retrieve(question, index):
    query = vector(tokens(question), index["idf"])
    ranked = sorted(((sum(weight*doc["vector"].get(term,0) for term,weight in query.items()),doc["id"])
                     for doc in index["passages"]), key=lambda item: -item[0])
    if not ranked:
        return None, 0
    score, target = ranked[0]
    return (target if score >= MIN_SCORE else None), score


def load():
    intents = json.loads((BASE/"data/intents.json").read_text())
    knowledge = json.loads((BASE/"data/knowledge.json").read_text())
    data = pd.read_csv(BASE/"data/sales.csv")
    if data.empty or data.order_id.duplicated().any() or data.isna().any().any():
        raise ValueError("Invalid sales dataset")
    if (data[["revenue","cost"]]<0).any().any() or (data.cost>data.revenue).any():
        raise ValueError("Invalid financial values")
    with sqlite3.connect(":memory:") as conn:
        data.to_sql("sales",conn,index=False)
        results = {i["id"]: {"title":i["title"],"sql":i["sql"],
                   "rows":json.loads(pd.read_sql_query(i["sql"],conn).to_json(orient="records")),
                   "source":"data/sales.csv"}
                   for i in intents}
    for item in knowledge:
        results[item["id"]] = {"title":item["title"], "text":item["text"],
                               "source":f"data/knowledge.json · {item['id']}"}
    return {"index":build_index(intents+knowledge),"results":results,
            "minimum_score":MIN_SCORE, "record_count":len(data),
            "suggestions":[i["examples"][0].capitalize()+"?" for i in intents]+[knowledge[0]["examples"][0].capitalize()+"?"]}


def answer(question, bundle):
    target, score = retrieve(question,bundle["index"])
    if target is None:
        return {"title":"Insufficient match","text":"Try a supported sales, region, category, margin or reporting question.","score":round(score,3)}
    return {**bundle["results"][target],"score":round(score,3)}


def explain_with_ollama(question, result, model):
    """Optional local LLM narration; retrieved evidence remains the canonical answer."""
    if "source" not in result:
        return None
    prompt = ("Summarize the supplied result in at most three sentences. "
              "Use only the supplied evidence. Do not invent figures or claim predictions. "
              "If the question is narrower than the result, acknowledge the limitation. "
              "The narrative is advisory; retain the source table for verification.\n"
              + json.dumps({"question": question, "evidence": result}, ensure_ascii=False))
    request = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(request, timeout=90) as response:
        payload = json.load(response)
    return payload["response"]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question",nargs="?", help="Ask a business question")
    parser.add_argument("--export",action="store_true",help="Refresh static dashboard data")
    parser.add_argument("--ollama-model", help="Optional installed local Ollama model for narrative summaries")
    args=parser.parse_args()
    bundle=load()
    if args.export:
        (BASE/"docs/data.js").write_text("window.BI_DATA = "+json.dumps(bundle,indent=2)+";\n")
        (BASE/"outputs/example_answers.json").write_text(json.dumps({q:answer(q,bundle) for q in bundle["suggestions"]},indent=2))
        print("Exported dashboard data and sample answers")
    if args.question:
        result = answer(args.question,bundle)
        if args.ollama_model and "source" in result:
            try:
                result["llm_narrative"] = explain_with_ollama(args.question, result, args.ollama_model)
            except (OSError, ValueError, KeyError) as error:
                result["llm_error"] = str(error)
        print(json.dumps(result,indent=2))
    elif not args.export:
        parser.print_help()


if __name__=="__main__":
    main()
