import pymupdf, sys, re, html
SIZES={24.0:'h1',16.5:'h2',13.5:'h3'}
def esc(s): return html.escape(s, quote=False)
def span_html(s, links):
    t=esc(s["text"].replace('​',''))
    if not t: return ''
    f=s["font"]
    if 'Semib' in f or 'Bold' in f: t='<strong>'+t+'</strong>'
    if 'Ital' in f: t='<em>'+t+'</em>'
    return t
def line_html(spans, links):
    out=[]; cur=None; buf=[]
    def flush():
        if not buf: return
        txt=''.join(buf)
        out.append('<a href="%s">%s</a>'%(esc(cur),txt) if cur else txt)
    for s in spans:
        r=pymupdf.Rect(s["bbox"]); c=pymupdf.Point((r.x0+r.x1)/2,(r.y0+r.y1)/2)
        u=None
        for L in links:
            if L.get('uri') and L['from'].contains(c): u=L['uri']; break
        if u!=cur: flush(); buf=[]; cur=u
        buf.append(span_html(s,links))
    flush()
    h=''.join(out)
    h=h.replace('</strong><strong>','')
    return h
def table_rows(page, tb):
    x0,y0,x1,y1=tb.bbox
    ys=sorted({round(d['rect'].y0,1) for d in page.get_drawings() if d['rect'].height<1.6 and d['rect'].width>30 and d['rect'].x0>=x0-3 and d['rect'].x1<=x1+3 and y0-3<=d['rect'].y0<=y1+3})
    rows=[]; bounds=[]
    vs=[d['rect'].y0 for d in page.get_drawings() if d['rect'].width<1.6 and d['rect'].height>5 and x0-3<=d['rect'].x0<=x1+3 and d['rect'].y1>=y0-3 and d['rect'].y0<=y1+3]
    top=(min(vs)-2) if vs else y0
    vb=[d['rect'].y1 for d in page.get_drawings() if d['rect'].width<1.6 and d['rect'].height>5 and x0-3<=d['rect'].x0<=x1+3 and d['rect'].y1>=y0-3 and d['rect'].y0<=y1+3]
    bottom=(max(vb)+2) if vb else y1
    for r,cells in zip(tb.rows, tb.extract()):
        yc=(r.bbox[1]+r.bbox[3])/2
        if yc<top or yc>bottom: continue
        k=sum(1 for y in ys if y<yc)
        cells=[(c or '').replace('\n',' ').strip() for c in cells]
        if bounds and bounds[-1]==k:
            prev=rows[-1]
            for i,c in enumerate(cells):
                if c:
                    if prev[i].endswith('-') : prev[i]=prev[i]+c
                    else: prev[i]=(prev[i]+' '+c).strip()
        else:
            rows.append(cells); bounds.append(k)
    return rows, top, bottom
def convert(path):
    d=pymupdf.open(path)
    items=[]  # (kind, data)
    for pn,page in enumerate(d):
        links=page.get_links()
        tabs=page.find_tables().tables
        tr=[table_rows(page,t) for t in tabs]
        tboxes=[pymupdf.Rect(t.bbox[0],top,t.bbox[2],bot) for t,(rows,top,bot) in zip(tabs,tr)]
        bullets=[(dr['rect'].x0,(dr['rect'].y0+dr['rect'].y1)/2) for dr in page.get_drawings() if 2<dr['rect'].width<7 and 2<dr['rect'].height<7]
        elems=[]
        for (rows,top,bot),tb in zip(tr,tboxes): elems.append((tb.y0,'table',rows))
        for b in page.get_text("dict")["blocks"]:
            for l in b.get("lines",[]):
                r=pymupdf.Rect(l["bbox"])
                if any(tb.intersects(r) and tb.contains(pymupdf.Point((r.x0+r.x1)/2,(r.y0+r.y1)/2)) for tb in tboxes): continue
                sp=[s for s in l["spans"] if s["text"].strip('​')!='' ]
                if not sp: continue
                txt=''.join(s["text"] for s in sp).strip()
                if re.fullmatch(r'\d+ / \d+',txt): continue
                size=round(sp[0]["size"],1)
                yc=(r.y0+r.y1)/2
                bl=[bx for bx,by in bullets if abs(by-yc)<6 and 0<r.x0-bx<25]
                elems.append((r.y0,'line',dict(x=r.x0,y0=r.y0,y1=r.y1,size=size,txt=txt,html=line_html(sp,links),bullet=(bl[0] if bl else None),page=pn)))
        elems.sort(key=lambda e:e[0])
        for e in elems: items.append(e[1:])
    out=[]; para=None; lst=[] ; prev=None; last_table_hdr=None
    def close_para():
        nonlocal para
        if para is not None: out.append('<p>'+para+'</p>'); para=None
    def close_lists(level=0):
        while len(lst)>level:
            kind,_=lst.pop(); out.append('</li></%s>'%kind)
    for kind,data in items:
        if kind=='table':
            rows=[r for r in data if any(c for c in r)]
            if not rows: continue
            if out and out[-1]=='</tbody></table>' and last_table_hdr and len(rows[0])==len(last_table_hdr):
                out.pop()
                if rows[0]==last_table_hdr: rows=rows[1:]
                if rows and not rows[0][0] and out[-1].startswith('<tr>'):
                    import html as H
                    prevcells=re.findall(r'<td>(.*?)</td>',out[-1])
                    prevcells=[H.unescape(c) for c in prevcells]
                    merged=[(a+' '+b).strip() for a,b in zip(prevcells,rows[0])]
                    out[-1]='<tr>'+''.join('<td>%s</td>'%esc(c) for c in merged)+'</tr>'; rows=rows[1:]
                out.extend('<tr>'+''.join('<td>%s</td>'%esc(c) for c in r)+'</tr>' for r in rows)
                out.append('</tbody></table>'); prev=None; continue
            close_para(); close_lists()
            last_table_hdr=rows[0]
            out.append('<table><thead><tr>'+''.join('<th>%s</th>'%esc(c) for c in rows[0])+'</tr></thead><tbody>')
            out.extend('<tr>'+''.join('<td>%s</td>'%esc(c) for c in r)+'</tr>' for r in rows[1:])
            out.append('</tbody></table>'); prev=None; continue
        L=data
        if L['size']==10.5: continue
        tag=SIZES.get(L['size'])
        if tag:
            close_para(); close_lists()
            if out and prev and prev.get('tag')==tag and prev['page']==L['page'] and L['y0']-prev['y1']<6:
                out[-1]=out[-1].replace('</%s>'%tag,' '+L['html']+'</%s>'%tag)
            else: out.append('<%s>%s</%s>'%(tag,L['html'],tag))
            L['tag']=tag; prev=L; continue
        num=re.match(r'^(\d+)\.\s',L['txt'])
        h=L['html']
        if L['bullet'] is not None or (num and (not prev or prev.get('tag') is not None or L['y0']-prev['y1']>2 or prev['page']!=L['page'] or para is None)):
            close_para()
            kind_='ul' if L['bullet'] is not None else 'ol'
            bx=L['bullet'] if L['bullet'] is not None else L['x']
            if num: h=re.sub(r'^\d+\.\s*','',h,count=1)
            # level
            while lst and lst[-1][1]>bx+3: kind,_=lst.pop(); out.append('</li></%s>'%kind)
            if lst and abs(lst[-1][1]-bx)<=3 and lst[-1][0]==kind_: out.append('</li><li>'+h)
            else:
                if lst and abs(lst[-1][1]-bx)<=3: k,_=lst.pop(); out.append('</li></%s>'%k)
                lst.append((kind_,bx)); out.append('<%s><li>%s'%(kind_,h))
            L['tag']=None; L['item']=True; prev=L; continue
        # continuation?
        same=prev is not None and prev.get('tag') is None
        gap=(L['y0']-prev['y1']) if same and prev['page']==L['page'] else (0 if same else 99)
        if lst and same and prev.get('item') and L['x']>lst[-1][1]+3 and gap<7:
            out[-1]=out[-1]+('' if out[-1].endswith('-') else ' ')+h; L['item']=True; L['tag']=None; prev=L; continue
        if para is not None and same and not prev.get('item') and gap<7:
            para+=('' if para.endswith('-') else ' ')+h; L['tag']=None; prev=L; continue
        close_para(); close_lists(); para=h; L['tag']=None; prev=L
    close_para(); close_lists()
    s='\n'.join(out)
    s=re.sub(r'-\s(?=[a-zà-ÿ])', lambda m:'-', s) if False else s
    return s
if __name__=='__main__':
    open(sys.argv[2],'w',encoding='utf-8').write(convert(sys.argv[1]))
