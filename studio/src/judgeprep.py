"""Setup only: builds the naturalness judge (UTMOS22, MIT licence) from its published weights, with no torch needed.
judge.skel.onnx holds the wiring; the weights come from the project's own release file."""
import sys,zipfile,pickle,os,numpy as np,onnx
from onnx import numpy_helper as nh
KIND=dict(FloatStorage=np.float32,DoubleStorage=np.float64,LongStorage=np.int64,IntStorage=np.int32,HalfStorage=np.float16,BoolStorage=np.bool_)
def weights(pt):
    """Read a torch checkpoint as plain numpy arrays. Only tensors are allowed in."""
    z=zipfile.ZipFile(pt); names=z.namelist(); root=next(n for n in names if n.endswith("data.pkl"))[:-len("data.pkl")]
    def rebuild(st,off,size,stride,*a): n=int(np.prod(size)) if size else 1; c=np.cumprod((1,)+tuple(size[::-1]))[:-1][::-1] if size else (); assert tuple(stride)==tuple(int(v) for v in c) or n<=1 or 1 in size,"unusual layout"; return st[off:off+n].reshape(size)
    class U(pickle.Unpickler):
        def find_class(s,m,n):
            if (m,n)==("collections","OrderedDict"): from collections import OrderedDict; return OrderedDict
            if n in ("_rebuild_tensor_v2","_rebuild_parameter"): return rebuild if n=="_rebuild_tensor_v2" else (lambda d,*a: d)
            if n in KIND: return n
            raise pickle.UnpicklingError(f"{m}.{n} is not allowed")
        def persistent_load(s,p): _,kind,key,_,_=p; return np.frombuffer(z.read(root+"data/"+str(key)),KIND[kind if isinstance(kind,str) else kind.__name__])
    return U(z.open(root+"data.pkl")).load()
def skeleton(full,pt,out):
    m=onnx.load(full); W=weights(pt); n=0
    for t in m.graph.initializer:
        k=t.name[2:] if t.name.startswith("m.") else t.name
        if k in W and tuple(W[k].shape)==tuple(t.dims) and np.array_equal(nh.to_array(t),W[k]): t.ClearField("raw_data"); t.ClearField("float_data"); t.doc_string="W:"+k; n+=1
    onnx.save(m,out); print("wiring only:",round(os.path.getsize(out)/1e6,2),"MB,",n,"of",len(m.graph.initializer),"weights come from the release file")
def build(skel,pt,out):
    m=onnx.load(skel); W=weights(pt)
    for t in m.graph.initializer:
        if t.doc_string.startswith("W:"): a=np.ascontiguousarray(W[t.doc_string[2:]]); t.raw_data=a.tobytes(); t.doc_string=""
    onnx.save(m,out); print("judge ready:",round(os.path.getsize(out)/1e6),"MB")
if __name__=="__main__": (skeleton if sys.argv[1]=="skeleton" else build)(*sys.argv[2:5])
