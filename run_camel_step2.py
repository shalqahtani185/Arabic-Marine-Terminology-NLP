"""Stage 2: real CAMeL morphological disambiguation, POS phrase filtering.
Requires camel-tools and downloaded morphology/disambiguation model data.
Fail closed if unavailable: never substitute a heuristic and call it POS.
Development only. Test corpus is never loaded.
"""
import argparse,json,re,unicodedata
from pathlib import Path
from collections import defaultdict
import pandas as pd
ROOT=Path(__file__).resolve().parent
TOKEN=re.compile('[\u0621-\u064a]+')
DIAC=re.compile('[\u064b-\u065f\u0670\u0640]')

def normalize(text):
 text=DIAC.sub('',unicodedata.normalize('NFKC',str(text)))
 return text.translate(str.maketrans({'أ':'ا','إ':'ا','آ':'ا','ى':'ي'}))

def setup_camel():
 try:
  from camel_tools.disambig.mle import MLEDisambiguator
  disambig=MLEDisambiguator.pretrained('calima-msa-r13')
  return disambig
 except Exception as e:
  raise RuntimeError('CAMeL pretrained CALIMA MSA model unavailable. Install camel-tools and model data; see README. No POS results were produced. Original error: '+str(e)) from e

def get_tags(disambig,tokens):
 results=disambig.disambiguate(tokens)
 output=[]
 for tok,res in zip(tokens,results):
  analyses=getattr(res,'analyses',[])
  if analyses:
   top=analyses[0].analysis
   output.append({'token':tok,'pos':str(top.get('pos','unknown')).lower(),'lemma':str(top.get('lex','')),'analysis_status':'disambiguated'})
  else:
   output.append({'token':tok,'pos':'unknown','lemma':'','analysis_status':'no_analysis'})
 return output

def keep_phrase(tags):
 # Allow nominal phrases and adjectival modifiers; never claim this covers all Arabic noun phrases.
 allowed={'noun','noun_prop','adj'}
 pos=[x['pos'] for x in tags]
 return len(pos)>=2 and all(x in allowed for x in pos) and any(x in {'noun','noun_prop'} for x in pos)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--input',default='data/development.csv');ap.add_argument('--out',default='results');args=ap.parse_args()
 df=pd.read_csv(ROOT/args.input,dtype=str).fillna('')
 if set(df.split)!={'development'} or df.document_id.nunique()!=1:raise ValueError('Only development document allowed')
 out=ROOT/args.out;out.mkdir(parents=True,exist_ok=True)
 try:disambig=setup_camel()
 except Exception as e:
  (out/'CAMEL_NOT_RUN.txt').write_text(str(e)+'\n',encoding='utf-8')
  print(str(e));return 2
 tokens_by_unit=[];all_tags=[];seen={}
 for row in df.itertuples(index=False):
  tokens=TOKEN.findall(normalize(row.normalized_text))
  tags=get_tags(disambig,tokens)
  for i,t in enumerate(tags):
   all_tags.append({'unit_id':row.unit_id,'token_index':i,**t})
  tokens_by_unit.append((row.unit_id,tokens,tags))
 pd.DataFrame(all_tags).to_csv(out/'morphological_tokens.csv',index=False,encoding='utf-8-sig')
 for unit_id,tokens,tags in tokens_by_unit:
  for n in range(2,5):
   for i in range(len(tokens)-n+1):
    phrase=' '.join(tokens[i:i+n]);span=tags[i:i+n]
    if phrase not in seen:seen[phrase]={'candidate_term':phrase,'pos_pattern':'+'.join(x['pos'] for x in span),'lemma_pattern':' '.join(x['lemma'] for x in span),'keep_nominal_pattern':keep_phrase(span),'source_unit_id':unit_id,'analysis_status':'real_CAMeL_MLE_disambiguation'}
 candidates=pd.DataFrame(list(seen.values()))
 candidates.to_csv(out/'all_morphology_tagged_candidates.csv',index=False,encoding='utf-8-sig')
 candidates[candidates.keep_nominal_pattern].to_csv(out/'nominal_pattern_candidates.csv',index=False,encoding='utf-8-sig')
 stats={'development_paragraphs':len(df),'token_analyses':len(all_tags),'candidate_types':len(candidates),'nominal_candidates':int(candidates.keep_nominal_pattern.sum()),'model':'CAMeL MLE CALIMA MSA R13','test_used':False,'precision_recall_f1':None}
 (out/'step2_summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps(stats,ensure_ascii=False,indent=2));return 0
if __name__=='__main__':raise SystemExit(main())
