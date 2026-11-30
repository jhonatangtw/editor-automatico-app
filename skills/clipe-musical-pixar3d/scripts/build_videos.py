# storyboard.json -> videos_lote/spec.json (Seedance 2.0 Mini, i2v, 720p 9:16, sem áudio)
import json,os,math,re
J=os.path.dirname(os.path.abspath(__file__))
sb=json.load(open(J+'/storyboard.json'))
# cenas que mudaram na refação (o quadro aprovado é outro)
OV={}   # {"S126":"ação descrita a partir do quadro NOVO"}
def cam(c):
    c=c.lower()
    if "pull-out" in c: return "slow pull-back"
    if "zoom" in c: return "quick punch-in zoom then hold"
    if "push-in" in c: return "slow push-in"
    if "travelling" in c: return "slow lateral tracking"
    if "giro" in c: return "slow partial orbit around the subject"
    if "rack focus" in c: return "slow focus pull"
    return "nearly static camera with a very subtle slow drift"
spec=[];tot=0
for s in sb:
    d=min(15,max(4,math.ceil(s['t1']-s['t0']-1e-6))); tot+=d
    scene=OV.get(s['id'],s['prompt']).rstrip('. ')
    scene=re.sub(r"\s*\((no gore|no text)\)","",scene)
    p=(f"{scene}. Gentle natural animation of this exact image: characters breathe, blink and make the small movements described, hair and fabric move softly, lights flicker gently. "
       f"Camera: {cam(s['camera'])}. Pixar 3D animated film style, smooth natural motion, every character keeps the exact same face, skin tone and clothes as the image. "
       "No scene change, no new characters, no text on screen.")
    spec.append({"key":"v-"+s['id'],"modelo":"or:bytedance/seedance-2.0-mini",
      "entrada":{"prompt":p,"image_url":"file:"+J+f"/QUADROS/{s['id']}.jpg","duration":d,"resolution":"720p","aspect_ratio":"9:16","generate_audio":False},
      "out":J+f"/VIDEOS/{s['id']}.mp4"})
os.makedirs(J+'/videos_lote',exist_ok=True); os.makedirs(J+'/VIDEOS',exist_ok=True)
json.dump(spec,open(J+'/videos_lote/spec.json','w'),ensure_ascii=False,indent=1)
print(len(spec),"planos",tot,"s  US$",round(tot*0.0756,2))
