"""Figure 6 본문 판 가로축 후보 비교(261111b 22:20경, 검토 요청용).
후보 1: 평균비 로그 lnRR_fav(effects.csv 열). 후보 2: (A+B 평균 - A 평균) x 유리한 방향 부호 / |정상군 평균 - 모델군 평균|.
[261111b 22:50경 외부 검토 반영] 묶음 단위를 실험·표·지표로 바꿨다(황기×갈근 표8 mRNA·표9 단백질이 같은 이름이라 합쳐졌다), 순위상관의 동률은 평균 순위.
지표마다 모델 손상 크기 |ln(정상군/모델군)| 와 그 지표 비교들의 |lnRR_fav| 중앙값을 나란히 적고 순위상관을 낸다.
사용: python3 -I code/scripts/261111_cnki_fig6/compare_xaxis.py <results/runs/2611 폴더> > <출력.txt>
"""
import csv,glob,math,os,statistics as st,sys
os.chdir(sys.argv[1])
T='261111_cnki_cui_like/transcribe/'
cells={}
for f in glob.glob(T+'cells_tr_cnki_*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8')):
        try: cells[(r['key'],r['table'],r['group'],r['endpoint'])]=float(r['mean'])
        except: pass
pairs={}
for r in csv.DictReader(open(T+'pairs_tr_cnki.csv',encoding='utf-8')): pairs[r['pair_id']]=r
rows=[]
for f in sorted(glob.glob('261111_cnki_fig6/fig6_*_plot_data.csv')):
    exp=f.split('fig6_')[1][:-14]
    for r in csv.DictReader(open(f,encoding='utf-8')):
        p=pairs[r['pair_id']]; k=(r['key'],r['table'])
        mn=cells.get(k+(p['group_normal'],r['endpoint'])); mm=cells.get(k+(p['group_model'],r['endpoint']))
        mA,mAB=float(r['mA']),float(r['mAB']); fav=float(r['favorable_sign'])
        d=(mAB-mA)*fav
        rows.append(dict(exp=exp,ep=r['table']+':'+r['endpoint'],lnfav=float(r['lnRR_fav']),
            gap=None if mn is None or mm is None else abs(mn-mm),
            dis=None if mn is None or mm is None else abs(math.log(mn/mm)) if mn>0 and mm>0 else None,
            mA=mA,d=d,vr=float(r['variance_ratio'])))
print('비교',len(rows),'정상·모델 평균 찾음',sum(r['gap'] is not None for r in rows))
# 지표별: 모델 손상 크기(|ln 정상/모델|) 와 |lnRR_fav| 중앙값
eps={}
for r in rows: eps.setdefault((r['exp'],r['ep']),[]).append(r)
out=[]
for (e,ep),L in eps.items():
    dis=L[0]['dis']; med=st.median(abs(x['lnfav']) for x in L)
    rest=[x['d']/x['gap'] for x in L if x['gap']]
    out.append((e,ep,dis,med,st.median(rest) if rest else None, L[0]['gap'], L[0]['mA']))
out.sort(key=lambda t:(t[2] or 0))
print('실험|지표|모델손상 |ln(정상/모델)||중앙 |lnRR_fav||회복비 중앙|정상-모델 차|A평균')
for t in out: print('%s|%s|%s|%.3f|%s|%s|%.3g'%(t[0][:14],t[1],'%.3f'%t[2] if t[2] is not None else '-',t[3],'%.2f'%t[4] if t[4] is not None else '-',('%.3g'%t[5]) if t[5] is not None else '-',t[6]))
ds=[t[2] for t in out if t[2] is not None]; ms=[t[3] for t in out if t[2] is not None]
def rank(v):  # 동률은 평균 순위(표준 Spearman)
    s=sorted(range(len(v)),key=lambda i:v[i]); r=[0.0]*len(v); i=0
    while i<len(s):
        j=i
        while j+1<len(s) and v[s[j+1]]==v[s[i]]: j+=1
        for k in range(i,j+1): r[s[k]]=(i+j)/2
        i=j+1
    return r
a,b=rank(ds),rank(ms); n=len(a); ma,mb=sum(a)/n,sum(b)/n
rho=sum((x-ma)*(y-mb) for x,y in zip(a,b))/math.sqrt(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))
print('지표',n,'모델손상 크기와 |lnRR_fav| 중앙값의 Spearman',round(rho,2))
allf=[abs(r['lnfav']) for r in rows]; print('|lnRR_fav| 범위',round(min(allf),4),round(max(allf),3), '분위 10/50/90',[round(sorted(allf)[int(q*len(allf))],3) for q in (.1,.5,.9)])
rest=[r['d']/r['gap'] for r in rows if r['gap']]; print('회복비 범위',round(min(rest),2),round(max(rest),2),'|회복비|>1 개수',sum(abs(x)>1 for x in rest),'>3',sum(abs(x)>3 for x in rest))
