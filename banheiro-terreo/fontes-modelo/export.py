import bpy,json
from pathlib import Path
B=Path('/Users/giovanybelo/Library/CloudStorage/GoogleDrive-giovanybelo@gmail.com/My Drive/10. MaxHaus/02.1. Mainfloor');O=B/'2026-11-27_R100';(O/'_fontes/Texturas').mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(B/'3.1. Bath/2026-11-24_Estudos_Bleu_Nuit_Linho/02_Linho/Banheiro.blend'))
objects=[];mats={}
for o in bpy.data.objects:
 if o.type not in {'MESH','CURVE'} or not (o.name.startswith(('Novo ','Heritage','Sifao preto','Prateleira Tauari')) or ('Bath04 | Gouache' in o.name and 'Base rejunte' in o.name)):continue
 eo=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=eo.to_mesh();me.calc_loop_triangles();verts=[list(eo.matrix_world@v.co) for v in me.vertices];uv=me.uv_layers.active
 fs=[]
 for tri in me.loop_triangles:
  ma=me.materials[tri.material_index] if me.materials else None;key=ma.name if ma else 'Default'
  if key not in mats:
   p=ma.node_tree.nodes.get('Principled BSDF') if ma and ma.use_nodes else None;co=list(p.inputs['Base Color'].default_value) if p else [.6,.6,.6,1];info={'rgba':co}
   if p:
    for l in ma.node_tree.links:
     if l.to_socket==p.inputs['Base Color'] and l.from_node.type=='TEX_IMAGE':
      im=l.from_node.image;path=O/'_fontes/Texturas'/(str(len(mats))+'.png');im.filepath_raw=str(path);im.file_format='PNG';im.save();info['texture']=str(path)
   mats[key]=info
  fs.append({'v':list(tri.vertices),'uv':[list(uv.data[i].uv) if uv else [0,0] for i in tri.loops],'mat':key})
 objects.append({'name':o.name,'verts':verts,'faces':fs});eo.to_mesh_clear()
(O/'_fontes/geometry.json').write_text(json.dumps({'objects':objects,'materials':mats}))
print('EXPORTED',len(objects),sum(len(o['faces']) for o in objects),flush=True)
