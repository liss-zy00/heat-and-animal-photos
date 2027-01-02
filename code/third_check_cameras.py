# Third check: fixed-hour insect cameras (Sittinger et al., Zenodo 10171524). Put Insect_Detect_R_scripts_data.zip next to this file.
import zipfile,re
import pandas as pd,numpy as np
z=zipfile.ZipFile('Insect_Detect_R_scripts_data.zip');R=[];M=[];W=[]
for n in z.namelist():
    c=re.search(r'camtrap\d_[^/_]+',n)
    if 'logs_record' in n and n.endswith('.csv'):d=pd.read_csv(z.open(n));d['cam']=c[0];R.append(d)
    if 'top1_final' in n:d=pd.read_csv(z.open(n));d['cam']=c[0];M.append(d)
    if 'data/weather' in n and n.endswith('.csv'):d=pd.read_csv(z.open(n));d['cam']=c[0];W.append(d)
R=pd.concat(R);M=pd.concat(M);W=pd.concat(W);R['h']=R.record_start_time.str[:2].astype(int);rg=np.random.default_rng(5)
R['date']=pd.to_datetime(R.record_start_date.astype(str)).dt.strftime('%Y-%m-%d');M['date']=M.date.astype(str)
E=R.groupby(['cam','date','h']).record_time_min.sum().rename('min').reset_index();E=E[E['min']>=10].merge(W[['cam','date','temp_max','rainfall_sum_mm']],on=['cam','date'])
HS=[7,8,10,16,18,19];E=E[E.h.isin(HS)&(E.rainfall_sum_mm<1)];E['dia']=E.cam+E.date;E['cm']=E.cam+E.date.str[:7]
q=E.groupby('dia').h.agg(set);E=E[E.dia.isin([d for d,s in q.items() if 16 in s and ({8,10}&s)])]
E['t']=E.temp_max-E.drop_duplicates('dia').groupby('cm').temp_max.mean().reindex(E.cm).values
G={'abelhas':['bee','bee_apis','bee_bombus'],'moscas-das-flores':['hfly_episyr','hfly_eupeo','hfly_eristal','hfly_sphaero','hfly_syrphus','hfly_myathr'],'outras moscas':['fly','fly_small','fly_sarco','fly_empi'],'todos os insetos':None,'sujeira (controle)':['none_dirt'],'sombra (controle)':['none_shadow']}
M['h']=pd.to_datetime(M.start_time).dt.hour
print('dias',E.dia.nunique(),'quente-frio desvio',E.drop_duplicates('dia').t.std().round(2))
def prep(l,inj=0):
    m=M[M.top1.isin(l)] if l else M[~M.top1.astype(str).str.startswith('none')]
    c=m.groupby(['cam','date','h']).size().rename('n').reset_index();D=E.merge(c,on=['cam','date','h'],how='left');D['n']=D.n.fillna(0)
    if inj:
        k=D.h==16;f=np.exp(inj*D.t[k]/5);D.loc[k,'n']=rg.poisson(D.n[k]*f)
    return D
def ajusta(D,w=None):
    # condicional por dia (multinomial): base por camera x mes x hora, b por hora
    D=D.sort_values('dia');di,d=np.unique(D.dia,return_inverse=True);cm,c=np.unique(D.cm+'_'+D.h.astype(str),return_inverse=True);hi=D.h.map({h:i for i,h in enumerate(HS)}).values;n=D.n.values.copy();t=D.t.values;of=np.log(D['min'].values)
    ww=np.ones(len(di)) if w is None else w;nw=n*ww[d]
    a=np.zeros(len(cm));b=np.zeros(len(HS));N=np.bincount(d,nw)
    for it in range(60):
        e=np.exp(of+a[c]+b[hi]*t);mu=e*(N/np.bincount(d,e))[d]
        a+=np.clip(np.log((np.bincount(c,nw,len(cm))+.05)/(np.bincount(c,mu,len(cm))+.05)),-2,2)
        g=np.bincount(hi,(nw-mu)*t,len(HS));H=np.bincount(hi,mu*t*t,len(HS))+1e-6;s=np.clip(.8*g/H,-.2,.2);b+=s
        if it>25 and abs(s).max()<1e-5:break
    return b
I={h:i for i,h in enumerate(HS)}
def med(b):return np.array([b[I[16]]-(b[I[8]]+b[I[10]])/2,b[I[16]]-(b[I[18]]+b[I[19]])/2])*5
def roda(nome,D,B=400):
    f=med(ajusta(D));nd=D.dia.nunique();bs=np.array([med(ajusta(D,np.bincount(rg.integers(0,nd,nd),minlength=nd).astype(float))) for _ in range(B)]);p=np.percentile(bs,[2.5,97.5],0);x=lambda v:100*(np.exp(v)-1)
    print(f'{nome:22} n={int(D.n.sum()):6} a cada +5C: 16h contra manha {x(f[0]):+.0f}% [{x(p[0][0]):+.0f};{x(p[1][0]):+.0f}] | contra 18-19h {x(f[1]):+.0f}% [{x(p[0][1]):+.0f};{x(p[1][1]):+.0f}]',flush=True)
for k,l in G.items():roda(k,prep(l))
roda('todos, com -30% posto',prep(None,np.log(.7)),100)
