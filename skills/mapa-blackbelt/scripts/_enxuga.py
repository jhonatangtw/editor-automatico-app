import json,sys,os
src,dst=sys.argv[1],sys.argv[2]
M={'ne_10m_admin_0_countries':('paises_10m',['ADM0_A3','NAME','NAME_PT','CONTINENT']),
'ne_50m_admin_0_countries':('paises_50m',['ADM0_A3','NAME','NAME_PT','CONTINENT']),
'ne_10m_ocean':('oceano_10m',[]),'ne_10m_coastline':('costa_10m',[]),
'ne_10m_rivers_lake_centerlines':('rios_10m',['name','name_pt','scalerank','strokeweig']),
'ne_10m_lakes':('lagos_10m',['name','name_pt','scalerank']),
'ne_10m_populated_places_simple':('cidades_10m',['name','name_pt','adm0_a3','scalerank','pop_max','latitude','longitude'])}
def r(c): return [round(x,4) for x in c[:2]] if isinstance(c[0],(int,float)) else [r(x) for x in c]
for k,(n,pr) in M.items():
    d=json.load(open(f'{src}/{k}.geojson')); out=[]
    for f in d['features']:
        if not f['geometry'] or not f['geometry']['coordinates']: continue
        g=f['geometry']; out.append({'type':'Feature','properties':{p:f['properties'].get(p) for p in pr},'geometry':{'type':g['type'],'coordinates':r(g['coordinates'])}})
    json.dump({'type':'FeatureCollection','features':out},open(f'{dst}/{n}.json','w'),separators=(',',':'),ensure_ascii=False)
    print(n,len(out),os.path.getsize(f'{dst}/{n}.json')//1024,'KB')
