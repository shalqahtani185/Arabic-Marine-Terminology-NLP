"""Fixed development-fit TF-IDF baseline and optional CAMeL+POS+C-value evaluation.
Never use test labels to select parameters. Scores are term-type exact-match, not span F1.
"""
import argparse,json,re,unicodedata,sys
from collections import Counter,defaultdict
from math import log2
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
ROOT=Path(__file__).resolve().parent
STOP={'في','من','على','الى','عن','أن','ان','مع','او','و','ب','ل','هو','هي','هذه','هذا','التي','الذي','لا','قد','تم'}
AR=re.compile('[\u0621-\u064a]+');DIAC=re.compile('[\u064b-\u065f\u0670\u0640]')
def norm(s):
 s=DIAC.sub('',unicodedata.normalize('NFKC',str(s)))
 return s.translate(str.maketrans({'أ':'ا','إ':'ا','آ':'ا','ى':'ي'}))
def toks(s):return AR.findall(norm(s))
def grams(s):
 ts=toks(s)
 for n in range(1,5):
  for i in range(len(ts)-n+1):
   x=ts[i:i+n]
   if x[0] not in STOP and x[-1] not in STOP:yield ' '.join(x)
def evaluate(pred,gold):
 p=set(pred);g=set(gold);tp=p&g;fp=p-g;fn=g-p
 precision=len(tp)/len(p) if p else 0;recall=len(tp)/len(g) if g else 0
 f1=2*precision*recall/(precision+recall) if precision+recall else 0
 return {'selected':len(p),'gold_types':len(g),'tp':len(tp),'fp':len(fp),'fn':len(fn),'precision':round(precision,5),'recall':round(recall,5),'f1':round(f1,5)},tp,fp,fn

def main():
 a=argparse.ArgumentParser();a.add_argument('--enhanced',action='store_true');a.add_argument('--top-k',type=int,default=100);args=a.parse_args()
 dev=pd.read_csv(ROOT/'data/development.csv',dtype=str).fillna('')
 test=pd.read_csv(ROOT/'data/test_heldout.csv',dtype=str).fillna('')
 gold=pd.read_csv(ROOT/'data/gold_term_types.csv',dtype=str).fillna('')
 assert dev.document_id.nunique()==test.document_id.nunique()==1
 assert set(dev.document_id).isdisjoint(set(test.document_id))
 assert set(dev.split)=={'development'} and set(test.split)=={'test'}
 # Gold is used only after prediction files are produced. Normalization matches the reference convention.
 vec=TfidfVectorizer(analyzer=lambda text:list(grams(text)),lowercase=False,norm='l2',use_idf=True,smooth_idf=True)
 vec.fit(dev.normalized_text)
 # Restrict candidates to terms actually present in held-out document, using development-fitted IDF.
 # OOV candidate terms receive no TF-IDF score and are explicitly excluded, a baseline limitation.
 matrix=vec.transform(test.normalized_text)
 scores=dict(zip(vec.get_feature_names_out(),matrix.sum(axis=0).A1))
 observed={g for text in test.normalized_text for g in grams(text) if len(g.split())>=2}
 baseline=sorted([(term,float(scores[term])) for term in observed if term in scores and scores[term]>0],key=lambda x:(-x[1],x[0]))
 (ROOT/'results').mkdir(exist_ok=True)
 pd.DataFrame(baseline,columns=['term','test_tfidf_using_dev_idf']).to_csv(ROOT/'results/baseline_ranked_test_candidates.csv',index=False,encoding='utf-8-sig')
 systems={'TFIDF_baseline':baseline[:args.top_k]}
 if args.enhanced:
  try:
   from camel_tools.disambig.mle import MLEDisambiguator
   disambig=MLEDisambiguator.pretrained('calima-msa-r13')
  except Exception as e:raise RuntimeError('Real CAMeL model required for enhanced system; no proxy substituted: '+str(e))
  # Disambiguate each test paragraph; no gold terms used to select candidates.
  freq=Counter();pos_by_phrase={};locations=defaultdict(set)
  for row in test.itertuples(index=False):
   tokens=toks(row.normalized_text)
   analyses=disambig.disambiguate(tokens)
   pos=[]
   for r in analyses:
    vals=getattr(r,'analyses',[])
    pos.append(str(vals[0].analysis.get('pos','unknown')).lower() if vals else 'unknown')
   for n in range(2,5):
    for i in range(len(tokens)-n+1):
     phrase=' '.join(tokens[i:i+n]);freq[phrase]+=1;locations[phrase].add(row.unit_id)
     if phrase not in pos_by_phrase:pos_by_phrase[phrase]=pos[i:i+n]
  nested=defaultdict(set)
  for long in freq:
   t=long.split()
   for n in range(2,len(t)):
    for i in range(len(t)-n+1):nested[' '.join(t[i:i+n])].add(long)
  eligible=[]
  for term,count in freq.items():
   pos=pos_by_phrase[term]
   if not (all(x in {'noun','noun_prop','adj'} for x in pos) and any(x in {'noun','noun_prop'} for x in pos)):continue
   longer=nested.get(term,set());avg=sum(freq[t] for t in longer)/len(longer) if longer else 0
   score=log2(len(term.split()))*(count-avg)
   eligible.append((term,float(score)))
  eligible.sort(key=lambda x:(-x[1],x[0]))
  pd.DataFrame(eligible,columns=['term','c_value']).to_csv(ROOT/'results/enhanced_ranked_test_candidates.csv',index=False,encoding='utf-8-sig')
  systems['CAMeL_POS_CValue']=eligible[:args.top_k]
 # Scoring is intentionally after both ranking lists have been generated.
 goldset={norm(x) for x in gold.normalized_term if str(x).strip() and len(norm(x).split())>=2}
 summaries={}
 for name,ranked in systems.items():
  pred=[term for term,_ in ranked]
  metrics,tp,fp,fn=evaluate(pred,goldset);summaries[name]=metrics
  details=[{'term':term,'outcome':'TP' if term in tp else 'FP','score':score} for term,score in ranked]
  details +=[{'term':term,'outcome':'FN','score':''} for term in sorted(fn)]
  pd.DataFrame(details).to_csv(ROOT/f'results/{name}_error_analysis.csv',index=False,encoding='utf-8-sig')
 (ROOT/'results/evaluation_metrics.json').write_text(json.dumps({'evaluation':'multiword term-type exact normalized match (2-4 words)','top_k':args.top_k,'document_level_split':True,'reviewer_count':1,'systems':summaries,'warning':'Single-reviewer reference is candidate-seeded, incomplete reference risk; scores are narrow exploratory measurements, not independent generalization.'},ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(summaries,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
