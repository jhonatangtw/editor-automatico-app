import json,os,sys,importlib.util,shutil,glob,tempfile
cfg=json.load(open(os.path.expanduser("~/.claude.json")))["mcpServers"]["hwstudio"]["env"]; os.environ.update(cfg)
spec=importlib.util.spec_from_file_location("h",os.path.expanduser("~/hwstudio_mcp.py"));H=importlib.util.module_from_spec(spec);spec.loader.exec_module(H)
tsv,nome,dest=sys.argv[1:4]
jid=dict(l.rstrip("\n").split("\t") for l in open(tsv))[nome]
t=tempfile.mkdtemp(); r=H.t_baixar({"id":jid,"pasta":t}); a=r["arquivos"][0]
shutil.move(a,dest); print("ok",nome,"->",dest)
