import ezdxf, sys, json
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
doc=ezdxf.readfile(sys.argv[1]); sheets=json.load(open(sys.argv[2])); outdir=sys.argv[3]
ARQ=['A-PAR-EXIST','A-PAR-EXIST-H','A-PAR-NOVA','A-PAR-NOVA-H','A-PAR-COMPL','A-ESQ','A-PORTA','A-PORTA-NOVA','A-ESCADA','A-ABERTO','A-TXT-AMB','A-TXT-AREA','A-LOUCA','A-FIXO','A-AT','A-ID']
for s in sheets:
    layers=set(ARQ)|set(s['layers'])
    if 'IL' in s.get('prefix',[]): layers|={l.dxf.name for l in doc.layers if l.dxf.name.startswith('IL-')}
    for l in doc.layers: l.on = l.dxf.name in layers
    fig=plt.figure(figsize=(16.54,11.69))
    ax=fig.add_axes([0.03,0.10,0.94,0.84]); ax.set_axis_off()
    ctx=RenderContext(doc)
    for l in doc.layers:
        if l.dxf.name in ctx.layers: ctx.layers[l.dxf.name].is_visible = l.dxf.name in layers
    cfg=Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR)
    Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    fig.set_size_inches(16.54,11.69); ax.set_position([0.03,0.08,0.94,0.84])
    x0,y0,x1,y1=s['window']; ax.set_aspect('equal',adjustable='datalim'); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
    fig.text(0.03,0.965,s['title'],fontsize=18,weight='bold',family='serif')
    fig.text(0.03,0.945,s['sub'],fontsize=10,family='serif')
    fig.text(0.03,0.045,'MaxHaus 81 I (final 1) · João Baldinato 109 · MainFloor · COMPAT-PB R00 · 01/12/2026 · planta base prevalece; NE = nova execução. Pontos da base mapeados de HID-0007 rev.04 / EL-006 rev.09 (±10 cm): conferir em obra.',fontsize=8,family='serif')
    fig.text(0.03,0.028,'Pé-direito (base): 2,62 m laje a laje, piso acabado +0,02 · banho forro 2,33 · closet/terraço forro 2,32. Cotas em mm. Estudo compatibilizado — não substitui projeto de instalações com ART.',fontsize=8,family='serif')
    fig.text(0.97,0.965,s['code'],fontsize=18,weight='bold',ha='right',family='serif')
    fig.savefig(f"{outdir}/{s['file']}.pdf"); fig.savefig(f"{outdir}/{s['file']}.png",dpi=110); plt.close(fig)
    print('ok',s['file'])
