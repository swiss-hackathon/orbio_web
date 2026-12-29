import re,os,glob,shutil,html
SRC='/home/user/canvas/project'; OUT='/home/user/web/out'
shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/assets/media')
for f in glob.glob('blobs/*'): shutil.copy(f,OUT+'/assets/media/')
shutil.copy('node_modules/preact/dist/preact.min.js',OUT+'/assets/preact.min.js')
shutil.copy('dc.js',OUT+'/assets/dc.js')
ext={l.split()[0]:l.split()[2] for l in open('need.txt')}
SLUG={'Main':'index'}
def slug(n): return SLUG.get(n,n.lower())
def link(m):
    n,frag=m.group(1),m.group(2) or ''
    p='/' if n=='Main' else '/'+slug(n)
    return 'href="'+p+frag+'"'
for f in sorted(glob.glob(SRC+'/*.dc.html')):
    if '.phone.' in f: continue
    name=os.path.basename(f)[:-8]; s=open(f).read()
    s=re.sub(r'href="([A-Za-z]+)\.dc\.html(#[^"]*)?"',link,s)
    s=re.sub(r'/_blob/([0-9a-f]{32})',lambda m:'/assets/media/'+m.group(1)+'.'+ext[m.group(1)],s)
    title=re.search(r'<title>(.*?)</title>',s).group(1)
    xdc=re.search(r'<x-dc>(.*)</x-dc>',s,re.S).group(1)
    hm=re.search(r'<helmet>(.*?)</helmet>',xdc,re.S); head=hm.group(1) if hm else ''
    body=xdc.replace(hm.group(0),'') if hm else xdc
    sm=re.search(r'<script type="text/x-dc" data-dc-script data-props=\'(.*?)\'>(.*?)</script>',s,re.S)
    props,code=sm.group(1),sm.group(2)
    assert '</script' not in code
    page=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<link rel="icon" href="/favicon.svg">
{head}
</head>
<body>
<div id="dc-root"></div>
<template id="dc-tpl">{body}</template>
<script type="text/plain" id="dc-src" data-props='{props}'>{code}</script>
<script src="/assets/preact.min.js"></script>
<script src="/assets/dc.js"></script>
</body>
</html>
'''
    open(f'{OUT}/{slug(name)}.html','w').write(page); print(name,'->',slug(name))
shutil.copy('/home/user/orbio_web/site/favicon.svg',OUT+'/favicon.svg')
open(OUT+'/vercel.json','w').write('{"cleanUrls": true, "trailingSlash": false}\n')
