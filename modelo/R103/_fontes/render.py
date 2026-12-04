import bpy,json,gzip,math,os
from pathlib import Path
from mathutils import Vector
r=Path(__file__).resolve().parent.parent
with gzip.open(r/'Blender_Living/living_mesh.json.gz','rt') as f:data=json.load(f)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def linear(v):return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
mats={}
for key,d in data['materials'].items():
 m=bpy.data.materials.new(d['name']);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');co=d['color'];bs.inputs['Base Color'].default_value=(*[linear(c) for c in co[:3]],co[3]);bs.inputs['Roughness'].default_value=.72
 if 'texture' in d:
  tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(d['texture']);m.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
 if 'Boucle' in d['name'] or 'R68 | Doble' in d['name']:
  noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=600
  bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.45;bump.inputs['Distance'].default_value=.002
  m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.92
 if any(q in d['name'] for q in ['R88 | Linho','R88 | Colcha']):
  noise=m.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=450
  bump=m.node_tree.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.001
  m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height']);m.node_tree.links.new(bump.outputs['Normal'],bs.inputs['Normal']);bs.inputs['Roughness'].default_value=.96
 if co[3]<.95:
  bs.inputs['Transmission Weight'].default_value=.15;bs.inputs['Alpha'].default_value=co[3];bs.inputs['Roughness'].default_value=.06;bs.inputs['IOR'].default_value=1.45
 mats[key]=m
objs=[]
for row in data['objects']:
 mesh=bpy.data.meshes.new(row['name']);mesh.from_pydata(row['verts'],[],row['faces']);mesh.materials.append(mats[row['material']]);mesh.update();uv=mesh.uv_layers.new()
 for p in mesh.polygons:
  for li in p.loop_indices:uv.data[li].uv=row['uv'][mesh.loops[li].vertex_index]
  if any(n in row['name'] for n in ['Sofa','Modo','Cosmos']):p.use_smooth=True
 if any(n in row['name'] for n in ['Doble','Saarinen','Cama Voga']):
  import bmesh
  bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bm.to_mesh(mesh);bm.free()
  for pp in mesh.polygons:pp.use_smooth=True
 o=bpy.data.objects.new(row['name'],mesh);bpy.context.collection.objects.link(o);o['original_name']=row['name'];objs.append(o)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.cycles.max_bounces=5
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.85,.88,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.7
def area(name,loc,target,energy,size,color):
 light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.specular_factor=.08;light.shape='DISK';light.size=size;light.color=color
 obj=bpy.data.objects.new(name,light);bpy.context.collection.objects.link(obj);obj.location=loc;obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
for args in [('Fachada',(3.75,.8,2.2),(0,0,.4),150,3,(1,.94,.86)),('Claraboia',(2.1,3.1,3.25),(2,2,.2),190,2,(1,.95,.88)),('Sala',(1.7,-.5,2.5),(2,-1.5,1),55,1.8,(1,.82,.66)),('Quarto',(3.7,-3,2),(1.1,-3,.4),120,2,(1,.93,.83)),('Office',(-2.8,-4.5,2),(-3,-1,.4),100,1.7,(1,.92,.82)),('Office bancada',(-2.8,-.6,2.35),(-3.6,-1,.7),65,1.4,(1,.87,.75)),('Banho',(-.85,-.65,2.25),(-1,-1.7,1),48,1,(1,.92,.84))]:area(*args)
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.cycles.samples=24;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
 prefs.compute_device_type='METAL';prefs.get_devices()
 for dev in prefs.devices:dev.use=dev.type=='METAL'
 if any(dev.use for dev in prefs.devices):s.cycles.device='GPU'
except Exception:pass
cam=bpy.data.cameras.new('Interiores');ob=bpy.data.objects.new('Interiores',cam);bpy.context.collection.objects.link(ob);s.camera=ob;cam.clip_start=.035
views={'Living':((.32,1.61,1.53),(2.9,-.72,1.13),19),'Quarto-1':((.35,-1.9,1.55),(2.34,-4.25,.94),20),'Office-Quarto-2':((-2.05,.13,1.54),(-3.09,-2.55,1.16),17),'Banheiro':((-.32,.03,1.74),(-1.10,-1.67,1.28),16)}
def view(room):
 loc,target,lens=views[room];ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler();cam.lens=lens
def finish(name,rgb,wood=False):
 m=bpy.data.materials.new(name);m.use_nodes=True;nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF');c=[linear(i/255) for i in rgb];bs.inputs['Base Color'].default_value=(*c,1)
 if wood:
  coord=nodes.new('ShaderNodeTexCoord');v=nodes.new('ShaderNodeVectorMath');v.operation='MULTIPLY';v.inputs[1].default_value=(33,2,1.2);links.new(coord.outputs['Generated'],v.inputs[0]);noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3;links.new(v.outputs[0],noise.inputs[0]);ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(*[i*.45 for i in c],1);ramp.color_ramp.elements[1].color=(*[min(1,i*1.4) for i in c],1);links.new(noise.outputs['Fac'],ramp.inputs[0]);links.new(ramp.outputs[0],bs.inputs['Base Color'])
 return m
bpy.context.preferences.filepaths.save_version=0;view('Living');bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(r/'MaxHaus_R103_Visualizacao.blend'),compress=True)
for variant in ['Base','A-Solar-Tauari','B-Linho-Louro']:
 if variant!='Base':
  a=variant.startswith('A');fac=finish('Parede das janelas',(55,74,84) if a else (155,112,91));bed=finish('Quarto principal',(222,211,191) if a else (196,168,143));office=finish('Parede da bancada',(181,194,191) if a else (212,195,173));panel=finish('Painel de madeira ilustrativo',(185,147,96) if a else (98,65,49),True)
  textile=finish('Azul da peseira',(52,73,94) if a else (43,60,76));
  for obj in objs:
   name=obj['original_name'];mat=None
   if 'Manta branca' in name:mat=textile
   elif not a and 'Sofa cama encosto' in name:mat=textile
   elif name.split(' / ')[0]=='Wall_17':mat=fac
   elif name.split(' / ')[0]=='Wall_11' or name.startswith('R77 | Tijolos quarto'):mat=bed
   elif name.split(' / ')[0]=='Wall_18':mat=office
   elif name.startswith(('R95 | Painel sala','R95 | P03 folha')) and 'metal' not in obj.data.materials[0].name.lower():mat=panel
   if mat:obj.data.materials[0]=mat
 for room in views:
  if room=='Banheiro' and variant!='Base':continue
  view(room);out=r/room;out.mkdir(exist_ok=True);s.render.filepath=str(out/(variant+'.jpg'));bpy.ops.render.render(write_still=True)
