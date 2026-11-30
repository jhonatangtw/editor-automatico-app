# Carol "Musica2": storyboard.json -> prompts.json + quadros_spec.json (Nano Banana 2.1, 9:16, 2K)
import json,os
J=os.path.dirname(os.path.abspath(__file__)); R=os.path.dirname(J)
sb=json.load(open(J+'/storyboard.json'))
PER=R+"/PERSONAGENS/"; PRO=R+"/PRODUTO/"
REF={"C":PER+"01_CAROL.jpg","W":PER+"02_WALT.jpg","J":PER+"03_JENNY.jpg","A":PER+"04_AVERY.jpg","O":PER+"05_OPAL.jpg",
     "D":PER+"06_DRHALE.jpg","B":PER+"07_CLUBE.jpg","BR":PER+"08_BRAIN.jpg","P":PRO+"01-Produto.png","P3":PRO+"03-Produto.png"}
CAST={"C":"the grandmother CAROL (66, slim elegant white woman, heart-shaped face, grey-green eyes, soft silver chin-length bob, tortoiseshell glasses on a beaded cord, small pearl necklace, sage green cardigan over cream blouse, charcoal slacks; wine-red sweater only in the Christmas scenes)",
 "W":"the husband WALT (68, very tall broad-shouldered white man, square jaw, swept-back dark-blond hair streaked with silver, full blond-grey beard, light blue eyes, navy-grey flannel shirt, brown wool vest, khakis)",
 "J":"the daughter JENNY (40, white, resembles Carol, wavy light-brown shoulder-length hair, mustard knit sweater, jeans)",
 "A":"the granddaughter AVERY (2-year-old white toddler, round rosy face, big blue eyes, strawberry-blonde curls with a small red bow, red velvet dress with white collar, small brown teddy bear)",
 "O":"the old teacher OPAL (91, tiny slightly stooped white woman, deeply wrinkled smiling face, cotton-white hair in a low bun, round gold-rimmed glasses, lavender cardigan with cameo brooch, tweed skirt, wooden cane)",
 "D":"the neurologist DR. HALE (55, thin white man, bald on top with short grey sides, thin metal glasses, plain white lab coat with no text, light blue shirt, grey tie)",
 "B":"the five book-club ladies (white women 60-75: curly red hair with silk scarf; blonde bun with denim shirt; grey pixie cut with navy blazer; dark bangs with floral dress; platinum bob with colorful cat-eye glasses)",
 "BR":"the BRAIN character (cute Pixar anthropomorphic pink-coral brain with big blue eyes, small arms with white gloves, tiny sneakers)"}
STYLE=("A SINGLE FULL-BLEED VERTICAL 9:16 FRAME FROM A PIXAR 3D ANIMATED FEATURE FILM. Stylized Pixar/Disney 3D CGI characters, appealing exaggerated proportions, large expressive eyes, soft rounded shapes, subsurface scattering skin, hand-groomed stylized hair, fabric with visible weave micro-texture. THIS IS NOT A PHOTOGRAPH, not realistic, not a likeness of any real person. Present day, suburban Dallas, Texas; every human character is white. "
       "Use the reference images ONLY for character identity, wardrobe and style; do NOT copy the reference sheet layout, no turnaround, no grid, no panels, no split screen.")
TAIL=("Cinematic composition like a feature film still, shallow depth of field, soft shadows, global illumination, highly detailed PBR materials, shot on a full-frame cinema camera, 35mm lens, f/2.0, ISO 400, crisp focus on the main face, "
      "Octane render style, ultra detailed, cinematic lighting, 4K, subtle micro-texture. Vertical 9:16 full frame. NO text, NO letters, NO logos, NO watermark, NO blood; books, brochures, papers and signs have blank covers with no readable text.")
PROD=(" The supplement bottle is SMALL, real supplement size about 10 cm tall, fits in one hand enclosed by fingers, under 4% of the frame; its label copied exactly from the product reference (white bottle, white cap, turquoise brain logo, light-blue band). This is the ONLY text allowed.")
AMBT=(" The LAST reference image is the ENVIRONMENT REFERENCE, a frame of the same scene: match its location, set dressing, colours, time of day and lighting, but build a NEW composition and camera angle; do NOT copy its poses, its framing or any extra person or prop from it.")
# s["amb"]="S050": quadro certo da mesma cena, vai como última referência (regras C6/C7)
out=[];spec=[]
for s in sb:
    refs=s.get('refs',[])
    cast=" ".join(f"Character: {CAST[r]}." for r in refs if r in CAST)
    prod=PROD.replace("The supplement bottle is","The three-bottle kit: each bottle is") if "P3" in refs else (PROD if "P" in refs else "")
    p=f"{STYLE} {cast} SCENE: {s['prompt']}{prod}{AMBT if s.get('amb') else ''} {TAIL}".replace("  "," ")
    out.append({"id":s['id'],"refs":refs,"prompt":p})
    spec.append({"key":"q-"+s['id'],"modelo":"or:google/gemini-nano-banana-2.1",
      "entrada":{"prompt":p,"image_urls":["file:"+REF[r] for r in refs]+(["file:"+J+f"/QUADROS/{s['amb']}.jpg"] if s.get('amb') else []),"resolution":"2K","aspect_ratio":"9:16"},
      "out":J+f"/QUADROS/{s['id']}.jpg"})
json.dump(out,open(J+'/prompts.json','w'),ensure_ascii=False,indent=1)
os.makedirs(J+'/quadros',exist_ok=True); json.dump(spec,open(J+'/quadros/spec.json','w'),ensure_ascii=False,indent=1)
print(len(spec),"quadros"); print(out[2]['prompt'])
