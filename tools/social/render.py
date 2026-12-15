"""Render the Brazilian launch series on macOS with Pillow, numpy and imageio-ffmpeg."""
import json,math,subprocess,sys,wave
from pathlib import Path
from functools import lru_cache
import numpy as np
import imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(__file__).resolve().parents[2]
out=Path(sys.argv[1]).resolve()
(out/'videos').mkdir(exist_ok=True,parents=True)
(out/'capas').mkdir(exist_ok=True)
data=json.loads((root/'tools/atlas.json').read_text())
series=['América do Sul|br ar uy','Capitais da Europa|pt it fr','Uma cor em comum|jp ca dk','Vizinhos do Brasil|pe co bo','Pela África|za ke gh','Capitais da Ásia|kr in th','Ilhas do mundo|is cu nz','Será que é a mesma?|ie ci it','América Central|pa cr gt','Capitais da América|ca mx us','Pela Oceania|au fj to','Cruzes do norte|se no fi','Capitais da África|eg ma sn','Estrelas na bandeira|cl vn cn','Volta ao mundo|np bt mz']
navy='#142E4B';blue='#1354BD';gold='#FFCE55';mint='#80E0AF';cream='#FFF9E9'
@lru_cache(None)
def font(n):
 return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf',n)
def label(im,y,s,n,color=navy,x=540,w=860):
 d=ImageDraw.Draw(im)
 while d.textlength(s,font(n))>w:n-=1
 d.text((x,y),s,font=font(n),fill=color,anchor='mm')
def tile(im,box,r,c,edge=navy):
 x,y,u,v=box; d=ImageDraw.Draw(im)
 d.rounded_rectangle((x+5,y+12,u+5,v+12),r,edge)
 d.rounded_rectangle(box,r,c,edge,5)
def star(im,x,y,r,c):
 a=[i*math.pi/4 for i in range(8)]
 ImageDraw.Draw(im).polygon([(x+math.cos(t)*r*f,y+math.sin(t)*r*f) for t,f in zip(a,[1,.36]*4)],c)
def icon(im,x,y,n):
 logo=Image.open(root/'assets/icon.png').convert('RGB').resize((n,n),Image.Resampling.LANCZOS)
 mask=Image.new('L',(n,n));ImageDraw.Draw(mask).rounded_rectangle((0,0,n,n),n//4,255)
 im.paste(logo,(x,y),mask)
base=Image.new('RGB',(1080,1920),cream)
d=ImageDraw.Draw(base)
for i in range(0,1920,60):
 d.line((0,i,1080,i),'#EFE9D9',2);d.line((i,0,i,1920),'#EFE9D9',2)
for p in [(65,370,55,gold),(979,173,43,mint),(985,1390,65,gold),(96,1610,35,blue)]:star(base,*p)
icon(base,110,176,108);label(base,230,'ABC Atlas',62,x=403)
avatar=Image.new('RGB',(1080,1080),gold);icon(avatar,150,150,780);avatar.save(out/'perfil.png')
end=base.copy()
icon(end,350,458,380)
label(end,995,'Fez 3 de 3?',124)
label(end,1150,'Jogue mais uma rodada',68,blue)
tile(end,(162,1260,918,1420),80,gold)
label(end,1340,'abcatlas.app',86)
label(end,1530,'App Store   +   Google Play',46)
rate=44100;audio=np.zeros(21*rate)
def note(t,hz,duration,vol=.13):
 a=np.arange(int(rate*duration))/rate
 audio[int(t*rate):int(t*rate)+len(a)]+=vol*np.sin(2*np.pi*hz*a)*np.sin(np.pi*a/duration)**2*np.exp(-3*a/duration)
for j in range(3):
 for t in range(4):note(6*j+t,600+t*80,.17,.23)
 for k,f in enumerate([523,659,784,1047]):note(j*6+4+k*.115,f,.49,.29)
for k,f in enumerate([392,523,659,784,659,1047]):note(18+k*.24,f,.67,.28)
wav=out/'trilha.wav'
with wave.open(str(wav),'wb') as a:
 a.setparams((1,2,rate,0,'NONE','NONE'));a.writeframes((audio*32767).astype('<i2').tobytes())
copy=['# ABC Atlas • 15 desafios','Uma publicação por dia em Reels, Shorts e TikTok. Use a capa correspondente e deixe https://abcatlas.app/ no perfil.','Perfil sugerido — Qual é a bandeira? Descubra países e capitais em família. Jogue no ABC Atlas ↓','Cores — azul '+blue+', marinho '+navy+', amarelo '+gold+', menta '+mint+', papel '+cream+'. Fonte Arial Rounded Bold. Preserve a área central ao cortar.','']
for i,row in enumerate(series,1):
 title,ids=row.split('|');cap=title.startswith('Capitais')
 name=f'{i:02d}'; print(name,title,flush=True)
 question='Qual é a capital?' if cap else 'De qual país é'
 hook='deste país?' if cap else 'esta bandeira?'
 copy.extend([f'## {name} • {title}',('Olhe a bandeira e diga a capital.' if cap else 'Reconhece o país pela bandeira?')+' São quatro segundos por resposta. Conseguiu acertar as três? Jogue mais em abcatlas.app #ABCAtlas #Bandeira #Geografia',''])
 proc=subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-s','1080x1920','-r','24','-i','-','-i',str(wav),'-c:v','libx264','-threads','5','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(out/'videos'/(name+'.mp4'))],stdin=subprocess.PIPE)
 for j,key in enumerate(ids.split()):
  country,city=[v['pt'] for v in data[key][:2]]
  card=base.copy();tile(card,(734,184,933,266),40,navy);label(card,225,f'{j+1} / 3',46,cream,833)
  label(card,398,title,58,blue)
  label(card,552,question,103)
  label(card,679,country if cap else hook,108,blue)
  tile(card,(118,815,952,1300),50,'white')
  flag=ImageOps.contain(Image.open(root/f'assets/flags/{key}.png').convert('RGBA'),(680,390),Image.Resampling.LANCZOS)
  card.paste(flag,(535-flag.width//2,1055-flag.height//2),flag)
  reveal=card.copy()
  tile(reveal,(118,1360,952,1600),45,mint)
  label(reveal,1450,city if cap else country,88,w=770)
  label(reveal,1544,country if cap else 'Capital • '+city,52,w=760)
  if j==0:
   cover=card.copy();tile(cover,(180,1380,900,1535),78,gold);label(cover,1458,'DESAFIO  '+name,68);cover.save(out/'capas'/(name+'.jpg'),quality=95)
  for n in range(144):
   if n<96:
    frame=card.copy();d=ImageDraw.Draw(frame)
    d.rounded_rectangle((129,1440,781,1496),28,navy)
    d.rounded_rectangle((135,1446,180+595*(1-n/96),1490),22,gold)
    r=73+int(10*math.exp(-(n%24)/4))
    d.ellipse((882-r,1468-r,882+r,1468+r),blue)
    label(frame,1468,str(4-n//24),85,'white',882)
   else:
    frame=reveal.copy()
    for x,y in [(101,1350),(951,1592)]:star(frame,x,y,30+16*math.sin((n-96)*.2),blue)
   proc.stdin.write(frame.tobytes())
 for n in range(72):
  frame=end.copy();star(frame,739,479,59+15*math.sin(n*.2),gold);proc.stdin.write(frame.tobytes())
 proc.stdin.close();assert proc.wait()==0
(out/'Publicações.md').write_text('\n'.join(copy))
