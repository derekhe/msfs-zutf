"""Typeset bilingual signs, wayfinding, gate monitors and material atlases.
Only the rasterised sign faces are packed. No font files or reference photos are bundled.
"""
from PIL import Image,ImageDraw,ImageFont
from modelkit import WORK,os,ROOT
from functools import lru_cache
import math,random
fontdir=ROOT/'assets'
@lru_cache(maxsize=64)
def font(size,bold=True):
    p=os.getenv('TFU_FONT')
    if not p:
        p='C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc'
        if not os.path.isfile(p):p='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
    return ImageFont.truetype(p,max(8,int(size)))
def fit(d,xy,wh,string,color,bold=True):
    if not string:return
    box=d.textbbox((0,0),string,font=font(100,bold))
    factor=min(wh[0]/(box[2]-box[0]+1),wh[1]/(box[3]-box[1]+1))
    f=font(round(factor*100),bold)
    l,t,r,b=d.textbbox((0,0),string,font=f)
    d.text((xy[0]-(r+l)/2,xy[1]-(b+t)/2),string,color,font=f)
def panel(txt,style,w,h):
    rng=random.Random(txt)
    white='#f4f6f0';gold='#ffdb42';black='#10131b'
    bg,fg={'gold':('#141817',gold),'stand':('#fbbb12','#131819'),'rooftop':('#ffdc0c','#0c0f0e'),'island':('#5c3933','#ffd651'),
       'led':('#151b1e','#fff3c9'),'vehicle':('#ebedeb','#124870'),'electric':('#81c785','#0f3a33'),
       'cabdoor':('#aeb6bf','#174d26'),'taxi':('#ebeee6','#bc2638'),'cabplate':('#164490','#f3feff'),
       'wood':('#744634',white),'red':('#a33b2a',white),'gate':('#101b23',gold),'pale':('#dadacf','#292f35'),
       'teal':('#137d7c',white),'shop':('#352627','#ffedc5'),'jade':('#0d5255','#ebcc7e'),
       'light':('#f3e8cd','#392e23'),'arrow':('#151718',gold),'metro':('#166e66',white),
       'floor':('#212d32',white),'blue':('#102743',white),'clock':('#262726','#feb03a')}.get(style,(black,white))
    im=Image.new('RGB',(w,h),bg);d=ImageDraw.Draw(im)
    if style=='portal':
        d.rectangle((0,0,w,h),'#794d39')
        d.rectangle((0,.471*h,w,.54*h),'#573c30')
        fit(d,(w*.5,h*.237),(w*.74,h*.344),'安全检查 Security Check',gold)
        en='Domestic Departures' if txt=='国内出发' else 'International Departures'
        fit(d,(w*.5,h*.749),(w*.933,h*.319),txt+'  '+en,gold)
        return im
    if style=='claim':
        d.rectangle((0,0,w,h),'#131b22')
        fit(d,(w*.199,h*.264),(w*.301,h*.37),txt,gold)
        d.rounded_rectangle((.048*w,.531*h,.178*w,.705*h),radius=.013*w,fill='#159ab9')
        d.rounded_rectangle((.084*w,.564*h,.137*w,.662*h),radius=.012*w,outline=white,width=max(2,round(.007*w)))
        fit(d,(w*.202,h*.781),(w*.322,h*.089),'行李提取',white)
        fit(d,(w*.208,h*.872),(w*.325,h*.071),'Baggage Claim',white)
        d.rectangle((w*.391,h*.048,w*.973,h*.92),'#0d1721')
        for i in range(4):
            y=h*(.13+.186*i)
            d.rectangle((.416*w,y-h*.068,.946*w,y+h*.066),'#193351' if i%2==0 else '#172943')
            if i==0:fit(d,(.681*w,y),(.487*w,h*.086),'航班     始发地    状态',white)
            elif i==1:fit(d,(.681*w,y),(.481*w,h*.078),'Flight  Origin  Status','#a8d6e7',False)
            elif i==2:fit(d,(.681*w,y),(.415*w,h*.061),'—        —        —','#8cb3ce')
            else:fit(d,(.681*w,y),(.468*w,h*.072),'天府    TFU','#a3c4da')
        return im
    if style=='arrive':
        d.rectangle((0,0,w,h),'#141920')
        for i,(zh,en,c) in enumerate([('中转    ↑','Transfers','#b14178'),('行李查询','Baggage Inquiry','#1d7588'),('出口   ↑','Exit','#39a8cd')]):
            x=w*(.055+i*.326)
            d.rounded_rectangle((x-.036*w,.264*h,x+.028*w,.747*h),radius=.006*w,fill=c)
            if i==0:
                for t in [-1,1]:
                    yy=h*(.5-.084*t)
                    d.line([(x-w*.019*t,yy),(x+.013*w*t,yy),(x+.006*w*t,yy-.058*h*t)],fill=white,width=max(2,round(.021*h)))
            else:fit(d,(x-.003*w,.5*h),(.043*w,.32*h),['','?','↑'][i],white)
            fit(d,(x+.151*w,h*.341),(.215*w,h*.327),zh,white)
            fit(d,(x+.151*w,h*.714),(.203*w,h*.226),en,white,False)
        return im
    if style in ('electric','cabplate'):
        d.rounded_rectangle((.023*w,.063*h,.977*w,.936*h),radius=.055*h,outline=fg,width=max(1,int(.022*h)))
        fit(d,(.5*w,.48*h),(.877*w,.691*h),txt,fg)
        return im
    if style=='kerb':
        # Wide black fascia and legible island letters, as at the departures
        # median. Use airport location labels rather than live flight data.
        door,a,b,ca,cb=txt.split('/')
        d.rectangle((0,0,w,h),'#141614')
        fit(d,(w*.229,h*.127),(w*.391,h*.168),door,gold)
        fit(d,(w*.70,h*.069),(w*.485,h*.074),ca,white)
        fit(d,(w*.70,h*.154),(w*.485,h*.057),cb,white)
        d.rectangle((w*.038,h*.234,w*.962,h*.348),'#eceeec')
        fit(d,(w*.344,h*.29),(w*.53,h*.068),'值机区域   Check-in',black)
        fit(d,(w*.828,h*.29),(w*.228,h*.062),'柜台  Zone',black)
        for i,lab in enumerate([a,b,a+'  '+b]):
            y=.349+i*.155
            d.rectangle((w*.038,h*y,w*.67,h*(y+.15)),'#364665')
            d.rectangle((w*.673,h*y,w*.962,h*(y+.15)),'#eed359')
            fit(d,(w*.36,h*(y+.076)),(w*.587,h*.081),['值机     Check-in','托运     Bag Drop','服务     Services'][i],white)
            fit(d,(w*.815,h*(y+.076)),(w*.263,h*.091),lab,black)
        fit(d,(w*.5,h*.908),(w*.905,h*.078),('T2' if door[0]=='2'else 'T1')+'    成都天府      CHENGDU TIANFU',white)
        return im
    if style=='chengdu':
        fit(d,(w*.056,h*.53),(w*.082,h*.887),'I','#fc1730')
        heart=[]
        for i in range(100):
            a=i*math.pi/50
            y=13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)
            heart.append((w*(.168+.07*math.sin(a)**3),h*(.463-y*.024)))
        d.polygon(heart,'#fc1730')
        fit(d,(w*.609,h*.53),(w*.72,h*.92),'ChengDu','#85dcfe')
        return im
    if style=='intsign':
        for j,line in enumerate(txt.split('|')):
            fit(d,(w*.50,h*(.264+.481*j)),(w*.938,h*.388),line,white if '服务'in line else gold)
        return im
    if style=='duty':
        d.rectangle((0,0,w,h),'#493929')
        fit(d,(w*.5,h*.51),(w*.89,h*.731),txt,'#f2fcff')
        return im
    if style=='wrongway':
        d.rectangle((0,0,w,h),'#f1f5f7')
        for y,string in [(.27,'请  勿'),(.73,'进  入')]:
            fit(d,(w*.5,h*y),(w*.896,h*.39),string,'#cf261b')
        return im
    if style=='notice':
        d.rectangle((0,0,w,h),'#f1f6ff')
        d.rectangle((0,h*.86,w,h),'#1c78b6')
        for y,string,color in [(.26,'请勿进入',black),(.48,'禁止触摸','#bd2423'),(.71,'Do Not Touch','#bc3331')]:
            fit(d,(w*.5,h*y),(w*.91,h*.163),string,color)
        return im
    if style in ['screen','fids','desk']:
        bg='#0b1e4d';d.rectangle((0,0,w,h),bg)
        if style=='fids':
            d.rectangle((0,0,w,h*.105),'#14223d')
            fit(d,(w*.31,h*.052),(w*.58,h*.064),'航班信息    FLIGHTS',white)
            fit(d,(w*.89,h*.054),(w*.18,h*.057),'TFU',gold)
            names=['上海虹桥','广州','北京首都','深圳','杭州','昆明','海口','三亚','长沙','哈尔滨','南京','厦门','青岛','武汉','大连','重庆','济南']
            for j in range(16):
                y=(.116+j*.054)*h
                if j%2==0:d.rectangle((0,y,w,y+.052*h),'#123870')
                for x,s,c in [(.095,f'{7+j//5:02}:{(j%5)*10:02}',white),(.29,rng.choice(['3U','CA','MU','CZ'])+str(rng.randrange(3000,9999)),gold),(.53,rng.choice(names),white),(.761,str(rng.randrange(201,252)),gold),(.908,'• • •','#55eac6')]:
                    fit(d,(w*x,y+.024*h),(w*.176,h*.03),s,c)
        elif style=='desk':
            d.rectangle((0,0,w,h*.22),'#15335c')
            fit(d,(w*.5,h*.13),(w*.94,h*.12),'成都天府国际机场    TFU',white)
            fit(d,(w*.5,h*.48),(w*.9,h*.29),txt,gold)
            fit(d,(w*.5,h*.8),(w*.9,h*.145),'值机    CHECK-IN',white,False)
            d.rectangle((0,.95*h,w,h),'#42a5d9')
        else:
            d.rectangle((0,0,w,h*.25),'#163055')
            fit(d,(w*.5,h*.127),(w*.92,h*.15),'登机口   GATE',white)
            fit(d,(w*.5,h*.53),(w*.94,h*.37),txt,gold)
            fit(d,(w*.5,h*.868),(w*.87,h*.115),'成都天府    TFU',white)
        return im
    if style=='art':
        # Original artwork inspired by bronze birds, reliefs and the Sichuan basin.
        d.rectangle((0,0,w,h),'#154e5d')
        for j,col in enumerate(['#a5bdac','#5aafa3','#217e79','#17585c','#0d4044']):
            d.polygon([(0,h)]+[(i,h*(.31+j*.103+math.sin(i/w*11+1.7*j)*.108+math.sin(i/w*21+4*j)*.05)) for i in range(0,w+3,3)]+[(w,h)],col)
        for j in range(5):
            f=.12+j*.018
            d.ellipse((w*.76-h*f,h*.43-h*f,w*.76+h*f,h*.43+h*f),outline='#d4ae58',width=3)
        fit(d,(w*.229,h*.751),(w*.39,h*.092),txt,'#f7d694')
        return im
    lines=txt.split('|')
    if style in ('way','arrow','gate','metro'):
        d.rectangle((.013*w,.045*h,.987*w,.059*h),'#353a3c')
    if len(lines)==1:fit(d,(w*.5,h*.49),(w*.945,h*.72),txt,fg)
    elif len(lines)==2:
        fit(d,(w*.5,h*.335),(w*.925,h*.445),lines[0],gold if style in ('gate','way') else fg)
        fit(d,(w*.5,h*.798),(w*.9,h*.215),lines[1],fg,False)
    else:
        for j,text in enumerate(lines):fit(d,(w*.5,h*(j+.5)/len(lines)),(w*.92,h*.65/len(lines)),text,gold if j==0 else fg)
    return im
def make_atlas(labels):
    if not labels:return {}
    records=[]
    for key,i in labels.items():
        txt,style,aspect=key
        w=448 if len(txt)>6 else 216
        if style in ('electric','cabplate','taxi','cabdoor'):w=192
        elif style=='claim':w=448
        elif style in ('fids','art','kerb','arrive','portal'):w=768
        elif style in ('gold','gate','island','stand'):w=232 if len(txt)<=6 else 576
        elif len(txt)>14:w=752
        if aspect>9:w=1024
        h=min(768,max(55,round(w/aspect)))
        records.append((w,h,key))
    size=4096
    def blank():return Image.new('RGB',(size,size),(15,17,21))
    def finish(a,id):a.save(WORK/f'signs{id}.png',compress_level=3)
    atlas=blank();out={};id=0
    x=y=5;row=0
    for w,h,key in sorted(records,key=lambda r:-r[1]):
        if x+w+6>size:
            x=5;y+=row+10;row=0
        if y+h+6>size:
            finish(atlas,id);id+=1;atlas=blank()
            x=y=5;row=0
        img=panel(key[0],key[1],w,h)
        # Bleed at the edges avoids mip-map contamination.
        atlas.paste(img.resize((w+8,h+8)),(x-4,y-4));atlas.paste(img,(x,y))
        a,b=(x+.7)/size,(x+w-.7)/size
        c,d=1-(y+h-.7)/size,1-(y+.7)/size
        out[key]=('signs'+str(id),[(a,c),(b,c),(b,d),(a,d)])
        x+=w+10;row=max(row,h)
    finish(atlas,id)
    return out
