"""Export fitted sklearn inference without retraining."""
import argparse, gzip, hashlib, json
from pathlib import Path
import joblib
import numpy as np

def export(model_path, output):
    model=joblib.load(model_path)
    prep=model['prep']; forest=model['reg'].regressor_; numeric=prep.named_transformers_['numeric']
    metadata={'model_sha256':hashlib.sha256(model_path.read_bytes()).hexdigest(),'input_width':int(forest.n_features_in_),
        'numeric':[{'name':name,'fill':float(numeric['impute'].statistics_[i]),'mean':float(numeric['scale'].mean_[i]),'scale':float(numeric['scale'].scale_[i])} for i,name in enumerate(prep.transformers_[0][2])],
        'categories':{},'parts':[],'roots':[]}
    for group in ('categorical','city','city_area'):
        transformer=prep.named_transformers_[group]
        enc=transformer['encode'] if group=='categorical' else transformer
        cols=next(cols for name,_,cols in prep.transformers_ if name==group)
        base=[str(c[0]) for c in enc.categories_]
        offset=int(prep.output_indices_[group].start)
        for i,(col,cats,width) in enumerate(zip(cols,enc.categories_,enc._n_features_outs)):
            options=[str(v) for v in cats]+['__UNKNOWN__']
            rows=[base[:i]+[v]+base[i+1:] for v in options]
            matrix=enc.transform(np.array(rows,dtype=object))
            start=sum(enc._n_features_outs[:i]); mapping={}
            for label,row in zip(options,matrix):
                active=np.flatnonzero(row[start:start+width])
                mapping[label]=int(offset+start+active[0]) if len(active) else -1
            unknown=mapping.pop('__UNKNOWN__')
            metadata['categories'][col]={'values':mapping,'unknown':unknown}
    features=[]; jumps=[]; values=[]; total=0
    for estimator in forest.estimators_:
        t=estimator.tree_;n=t.node_count;metadata['roots'].append(total);total+=n
        leaf=t.children_left==-1
        assert np.all(leaf|(t.children_left==np.arange(n)+1))
        right=np.where(leaf,0,t.children_right-np.arange(n));assert right.max()<65535
        features.append(np.where(leaf,65535,t.feature).astype('<u2'))
        jumps.append(right.astype('<u2'))
        values.append(np.where(leaf,t.value.reshape(-1),t.threshold).astype('<f8'))
    pad=(-total*4)%8
    raw=b''.join((np.concatenate(features).tobytes(),np.concatenate(jumps).tobytes(),bytes(pad),np.concatenate(values).tobytes()))
    compressed=gzip.compress(raw,compresslevel=9,mtime=0)
    metadata.update(node_count=total,jump_offset=total*2,value_offset=total*4+pad,compressed_bytes=len(compressed))
    for i,start in enumerate(range(0,len(compressed),512*1024)):
        name=f'forest-{i:02d}.bin';(output/'public/model'/name).write_bytes(compressed[start:start+512*1024]);metadata['parts'].append('/model/'+name)
    (output/'src/model/metadata.json').write_text(json.dumps(metadata,separators=(',',':'))+'\n')
    print(len(metadata['roots']),total,len(compressed))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('model',type=Path);parser.add_argument('--output',type=Path,default=Path(__file__).resolve().parents[1]);args=parser.parse_args();export(args.model,args.output)
