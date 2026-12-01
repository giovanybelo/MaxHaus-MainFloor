import ctypes as C,json,os
from pathlib import Path
class Ref(C.Structure):_fields_=[('ptr',C.c_void_p)]
class P3(C.Structure):_fields_=[('x',C.c_double),('y',C.c_double),('z',C.c_double)]
class Transform(C.Structure):_fields_=[('values',C.c_double*16)]
class Bounds(C.Structure):_fields_=[('min',P3),('max',P3)]
class Color(C.Structure):_fields_=[('red',C.c_ubyte),('green',C.c_ubyte),('blue',C.c_ubyte),('alpha',C.c_ubyte)]
version=os.environ.get('SU_VERSION','2026')
app='SketchUp' if version=='2026' else 'LayOut'
if version=='2024':
 pending=list(Path('/Applications/SketchUp 2024/LayOut.app/Contents/Frameworks').glob('libCommon*.dylib'))
 for _ in range(8):
  for dep in pending[:]:
   try:C.CDLL(str(dep),mode=C.RTLD_GLOBAL);pending.remove(dep)
   except OSError:pass
lib=C.CDLL(f'/Applications/SketchUp {version}/{app}.app/Contents/Frameworks/SketchUpAPI.framework/SketchUpAPI')
lib.SUInitialize()
def fn(n,*args):
 f=getattr(lib,n)
 if 'ToEntity' in n or 'ToDrawingElement' in n or 'ToComponentInstance' in n:f.restype=Ref
 return f(*args)
def ok(n,*args):
 r=fn(n,*args)
 if r:raise RuntimeError((n,r))
def ref(n,*args):
 r=Ref();ok(n,*args,C.byref(r));return r
def count(n,*args):
 v=C.c_size_t();ok(n,*args,C.byref(v));return v.value
def arr(prefix,kind,parent):
 n=count(prefix+'GetNum'+kind,parent);a=(Ref*n)();got=C.c_size_t();ok(prefix+'Get'+kind,parent,C.c_size_t(n),a,C.byref(got));return list(a)[:got.value]
def string(n,obj):
 s=ref('SUStringCreate');r=fn(n,obj,C.byref(s))
 if r:return ''
 l=count('SUStringGetUTF8Length',s);buf=C.create_string_buffer(l+1);got=C.c_size_t();ok('SUStringGetUTF8',s,C.c_size_t(l+1),buf,C.byref(got));ok('SUStringRelease',C.byref(s));return buf.value.decode()
def boolean(n,obj):
 b=C.c_bool();ok(n,obj,C.byref(b));return b.value
def pid(e):
 x=C.c_int64();ok('SUEntityGetPersistentID',e,C.byref(x));return x.value
def bounds(de):
 b=Bounds();ok('SUDrawingElementGetBoundingBox',de,C.byref(b));return [[p.x*.0254,p.y*.0254,p.z*.0254] for p in (b.min,b.max)]
def groups(es):return arr('SUEntities','Groups',es)
def instances(es):return arr('SUEntities','Instances',es)
def load(p):
 return ref('SUModelCreateFromFile',str(p).encode()) if False else _load(p)
def _load(p):
 m=Ref();ok('SUModelCreateFromFile',C.byref(m),str(p).encode());return m
if __name__=='__main__':
 import sys
 m=load(sys.argv[1]);es=ref('SUModelGetEntities',m);rows=[]
 for typ,items in [('Group',groups(es)),('ComponentInstance',instances(es))]:
  for g in items:
   de=fn('SU'+typ+'ToDrawingElement',g);entity=fn('SU'+typ+'ToEntity',g)
   rows.append(dict(id=pid(entity),type=typ,name=string('SU'+typ+'GetName',g),hidden=boolean('SUDrawingElementGetHidden',de),bounds=bounds(de)))
 Path(sys.argv[2]).write_text(json.dumps(rows,indent=2));print('loaded',len(rows));ok('SUModelRelease',C.byref(m));lib.SUTerminate()
