"""MSFS game materials. Shared PBR lookup textures keep colours without one draw call per paint."""
from sdk import *
import sys,shutil,subprocess
from PIL import Image,ImageDraw
sys.path.insert(0,str(WORK/'vendor'))
GLAZING=('facade','courtglass','jetglass','clear','railglass')
LAMPS=('linear','glowIce','light','downlight','amber','neon','tailLamp','storyLight','apronLED','claimLight','amberglass','frost','cellred','lemon')
SKINS=('roof','roofCool','arcRoof','shellBright')
SWATCH={m:i for i,m in enumerate(PALETTE)}
# Low luminance proxy for reflected architectural lighting. Use the same
# metal albedo as a modulation map, coupled to the MSFS day/night switch.
ROOF_WASH={'shell':(.021,.079,.194),'skin':(.017,.106,.211)}
def uv_lookup(m):return [(SWATCH[m]%16+.5)/16.,(SWATCH[m]//16+.5)/16.]
def folded_profile(td):
    # Two mathematical shader lookup tables for the 65/300 rolled seam.
    # The visual colour remains the ImageGen metal panel material. The
    # transverse profile repeats 14 times in the 4.2 m UV period.
    x=(np.arange(2048)+.5)*4200./2048
    x=(x+150.)%300.-150.
    bevel=np.exp(-.5*(x/6.4)**2)
    slope=-65.*x/(6.4**2)*bevel
    for offset in (-92.,92.):
        d=x-offset
        slope-=1.2*d*np.exp(-.5*(d/5.4)**2)/(5.4**2)
    slope+=.022*np.sin(x*np.pi/150.)
    n=unit(np.stack([-slope,np.zeros_like(x),np.ones_like(x)],axis=1))
    ao=1.-.181*np.exp(-.5*((abs(x)-14.)/4.5)**2)
    rough=.398+.044*np.sin(x*np.pi/150.)-.141*bevel
    comp=np.stack([ao,rough,np.full_like(x,.593)],axis=1)
    for name,data in [('roof_NORM',n*.5+.5),('roof_COMP',comp)]:
        lookup=np.rint(np.clip(data,0,1)*255.).astype(np.uint8)
        Image.fromarray(np.tile(lookup[None,:,:],(256,1,1))).save(td/('tfu_'+name+'.png'))

def textures(src):
    import imageio_ffmpeg
    td=src/'ZUTF_ModelLib/texture'
    td.mkdir(parents=True,exist_ok=True)
    def sidecar(name,slot='DECAL0'):
        elem=Element('BitmapConfiguration')
        sub(elem,'BitmapSlot').text='MTL_BITMAP_'+slot
        if slot=='METAL_ROUGH_AO':sub(elem,'ForceNoAlpha').text='true'
        xml(elem,td/('tfu_'+name+'.png.xml'))
    for k in sorted(WORK.glob('signs[0-9]*.png')):
        shutil.copyfile(k,td/('tfu_'+k.name))
        sidecar(k.stem)
    for name,file,w,h in [('display_lightbox','lightbox',2048,1024),('display_cityscreen','cityscreen',2048,1024),('granite','granite',1024,1024),('taxi_panda','taxi_panda',512,512),('tarmac','asphalt',1024,1024),('display_bridgeads','bridgeads',2048,1024),('guestroom','guestroom',1024,1024),('cover','cover',512,512),('tyres','tyres',1024,1024),('canopy','canopy',1024,1024),('sedum','sedum',1024,1024),('roof','roof',1024,1024),('paving','pavement',2048,2048),('display_panda','panda',2048,1024),('display_shu','shu',2048,1024),
                           ('display_fragrance','fragrance',2048,1024),('display_silkroad','silkroad',2048,1024)]:
        source=ROOT/'assets/surfaces'/(file+'.png')
        dest=td/('tfu_'+name+'.png')
        if not dest.is_file() or source.stat().st_mtime>dest.stat().st_mtime:
            # Only resource sizing and RGB encoding for the SDK, no logo/image compositing.
            subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-i',str(source),
                '-vf',f'scale={w}:{h}:flags=lanczos','-pix_fmt','rgba' if name in ('canopy','tyres','cover','taxi_panda') else 'rgb24','-frames:v','1',str(dest)],check=True)
        sidecar(name)
    folded_profile(td)
    sidecar('roof_NORM','NORMAL')
    sidecar('roof_COMP','METAL_ROUGH_AO')
    # 32x32 texels per tint; sample only the cell centre, at constant UV.
    albedo=Image.new('RGB',(512,512))
    parameter=Image.new('RGB',albedo.size)
    radiance=Image.new('RGB',albedo.size)
    for name,i in SWATCH.items():
        col,metal,rough,*misc=PALETTE[name]
        tile=(32*(i%16),32*(i//16),32*(i%16)+31,32*(i//16)+31)
        ImageDraw.Draw(albedo).rectangle(tile,'#'+col)
        ImageDraw.Draw(parameter).rectangle(tile,(255,round(rough*255),round(metal*255)))
        emission=('#'+col if name in LAMPS else {'window':'#865d39','serviceGlass':'#393e40','skylight':'#385865',
            'jetglass':'#926441','facade':'#78563e','courtglass':'#957950','clear':'#39332d',
            'railglass':'#28211c','slate':'#151820','plaster':'#302b26','silk':'#36302c',
            'roof':'#1e5680','shellBright':'#1b466f','arcRoof':'#205e91','roofCool':'#205885'}.get(name,'#000000'))
        ImageDraw.Draw(radiance).rectangle(tile,emission)
    for name,img,kind in [('atlas',albedo,'DECAL0'),('atlas_COMP',parameter,'METAL_ROUGH_AO'),('atlas_LIT',radiance,'EMISSIVE')]:
        img.save(td/('tfu_'+name+'.png'));sidecar(name,kind)

def layout(m,lod,roof=False,glass=True):
    if m.startswith(('signs','display_','room','ink_')):return m
    if lod==0 and m=='floor':return 'granite'
    if m in ('canopy','taxi_panda'):return m
    if m=='sedum' and lod<2:return 'sedum'
    if m=='asphalt' and lod<2:return 'tarmac'
    if lod<2 and roof and m in SKINS:return 'skin' if m=='roofCool' else 'shell'
    if lod==0 and m in ('stone','concrete','cement','base'):return 'paving'
    if lod<2 and glass and m in GLAZING:return 'glazed' if m not in ('clear','railglass')else 'clear'
    if lod<3 and m in LAMPS:return 'lamps'
    return 'atlas'
class SceneryModel(Model):
    def ext(self,e):
        ex=self.data.setdefault('extensionsUsed',[])
        if e not in ex:ex.append(e)
    def picture(self,name):
        uri='tfu_'+name+'.png'
        for i,tex in enumerate(self.images):
            if tex['uri']==uri:return {'index':i}
        i=len(self.images)
        self.images.append({'uri':uri});self.tex.append({'source':i})
        return {'index':i}
    def material(self,key):
        if key in self.mats:return self.mats[key][0]
        p={'baseColorFactor':[1.,1.,1.,1.],'metallicFactor':1.,'roughnessFactor':1.}
        mat={'name':'TFU_'+key,'pbrMetallicRoughness':p,'doubleSided':True}
        def lum(texture,k,night=True):
            mat['emissiveFactor']=[k,k,k]
            mat['emissiveTexture']=self.picture(texture)
            if night:
                ext='ASOBO_material_day_night_switch';self.ext(ext)
                mat.setdefault('extensions',{})[ext]={}
        if key in ('atlas','glazed','clear','lamps'):
            p['baseColorTexture']=self.picture('atlas')
            p['metallicRoughnessTexture']=self.picture('atlas_COMP')
            if key in ('glazed','clear'):
                p['baseColorFactor'][3]=.51 if key=='glazed' else .29
                mat.update(alphaMode='BLEND')
                lum('atlas_LIT',.44)
            elif key=='lamps':lum('atlas_LIT',1.)
            else:lum('atlas_LIT',.53)
        elif key in ('roomGlow','roomDark'):
            p.update(baseColorTexture=self.picture('guestroom'),metallicFactor=.019,roughnessFactor=.56)
            if key=='roomGlow':lum('guestroom',1.)
        elif key in ('canopy','taxi_panda'):
            p.update(baseColorTexture=self.picture(key),metallicFactor=0.,roughnessFactor=.823 if key=='canopy' else .319)
            mat.update(alphaMode='MASK',alphaCutoff=.374)
        elif key.startswith('ink_'):
            p.update(baseColorTexture=self.picture(key[4:]),metallicFactor=.029,roughnessFactor=.37)
        elif key=='granite':
            p.update(baseColorTexture=self.picture(key),metallicFactor=.189,roughnessFactor=.106)
        elif key=='tarmac':
            p.update(baseColorTexture=self.picture('tarmac'),metallicFactor=.06,roughnessFactor=.771)
        elif key=='sedum':
            p.update(baseColorTexture=self.picture('sedum'),metallicFactor=0.,roughnessFactor=.855)
        elif key in ['shell','skin','paving']:
            paving=key=='paving'
            p['baseColorTexture']=self.picture('paving' if paving else 'roof')
            if key=='skin':p['baseColorFactor']=[.78,.83,.858,1.]
            if paving:
                p.update(metallicFactor=.07,roughnessFactor=.68)
            else:
                lum('roof',.1)
                mat['emissiveFactor']=list(ROOF_WASH[key])
                ctrl=self.picture('roof_COMP')
                p['metallicRoughnessTexture']=ctrl
                mat['occlusionTexture']={**ctrl,'strength':.69}
                mat['normalTexture']={**self.picture('roof_NORM'),'scale':.718}
        else:
            p['baseColorTexture']=self.picture(key)
            p.update(metallicFactor=.015,roughnessFactor=.393)
            lum(key,.365 if key in ('display_shu','display_fragrance') else .88 if key.startswith('display') else .47,False)
        i=len(self.mats);self.mats[key]=i,mat
        return i
    def attach_light(self,name,source,aim,kelvin,intensity,spread=105.):
        # MSFS macro lights point down from a positive X quarter-turn in glTF.
        ext='ASOBO_macro_light';self.ext(ext)
        point=y_up(np.array([source]))[0]
        d=unit(y_up(np.array([aim-source])))[0]
        q=np.r_[np.cross([0.,0.,1.],d),1.+d[2]]
        if np.linalg.norm(q)<1e-5:q=[1.,0.,0.,0.]
        q=unit(np.array(q)).tolist()
        l=dict(color=list(kt for kt in kelvin),intensity=float(intensity),cone_angle=float(spread),has_simmetry=False,
             flash_frequency=0.,flash_duration=0.,flash_phase=0.,rotation_speed=0.,day_night_cycle=True)
        nodes=self.data['nodes']
        self.data['scenes'][0]['nodes'].append(len(nodes))
        nodes.append(dict(name=name,translation=point.tolist(),rotation=q,scale=[1.,1.,1.],extensions={ext:l}))
