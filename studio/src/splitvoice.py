"""Cut the Kokoro voice model into three stages (timing, melody, sound) so the director can shape each one. Runs once, in setup."""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import onnx,os,sys
from onnx.utils import Extractor
S=ROOT+"models/kokoro-v1.0.onnx"; O=ROOT+"models/split/"; os.makedirs(O,exist_ok=True)
P=dict(a=(["tokens","style","speed"],["/encoder/Cast_output_0","/encoder/Div_output_0"]),b=(["tokens","style","/encoder/Cast_output_0"],["/encoder/Reshape_output_0","/encoder/Reshape_1_output_0","/encoder/MatMul_1_output_0"]),c=(["/encoder/MatMul_1_output_0","/encoder/Reshape_output_0","/encoder/Reshape_1_output_0","style"],["audio"]))
T={"/encoder/Cast_output_0":onnx.TensorProto.INT64}
if __name__=="__main__":
    O=sys.argv[1] if len(sys.argv)>1 else O; os.makedirs(O,exist_ok=True)
    m=onnx.shape_inference.infer_shapes(onnx.load(S)); known={v.name for v in list(m.graph.value_info)+list(m.graph.input)+list(m.graph.output)}
    for i,o in P.values():
        for n in i+o:
            if n not in known: m.graph.value_info.append(onnx.helper.make_tensor_value_info(n,T.get(n,onnx.TensorProto.FLOAT),None)); known.add(n)
    e=Extractor(m)
    for k,(i,o) in P.items(): onnx.save(e.extract_model(i,o),O+k+".onnx"); print(k,round(os.path.getsize(O+k+".onnx")/1e6),"MB")
