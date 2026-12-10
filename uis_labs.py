"""UIS 教材实验：教学示例，不是实际仪器或模型性能实验。"""
from pathlib import Path
import json, math, shutil
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from scipy.stats import binom
BASE=Path(__file__).resolve().parent
OUT=BASE/'output'; OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':next((f for f in ['Noto Sans CJK SC','Noto Sans CJK JP','AR PL SungtiL GB'] if f in {x.name for x in font_manager.fontManager.ttflist}),'DejaVu Sans'),'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8a9a9f','axes.labelcolor':'#253239','xtick.color':'#364b52','ytick.color':'#364b52','svg.fonttype':'path','svg.hashsalt':'uis-labs-v0.1.0','figure.facecolor':'#fbfaf5','axes.facecolor':'#fbfaf5'})
BLUE='#2d6683'; GOLD='#b18743'; RED='#ac6455'; GRAY='#65787d'
rng=np.random.default_rng(5122026)
results={}
def save(fig,name):
    fig.savefig(OUT/(name+'.svg'),bbox_inches='tight',pad_inches=.08,metadata={'Date': None});plt.close(fig)
# 1. Duplicates: same number of displayed records, different independent sample counts.
a=rng.normal(size=(20000,10)).mean(1);b=rng.normal(size=(20000,100)).mean(1)
results['duplicates']={'trials':20000,'sd_duplicate_10x':float(a.std(ddof=1)),'sd_independent_100':float(b.std(ddof=1)),'theory_duplicate':1/math.sqrt(10),'theory_independent':.1}
fig,ax=plt.subplots(figsize=(6.6,2.5));bins=np.linspace(-1.2,1.2,61);ax.hist(a,bins=bins,density=True,histtype='stepfilled',alpha=.26,color=GOLD,label='10 个独立数，各复制 10 次');ax.hist(b,bins=bins,density=True,histtype='step',linewidth=1.8,color=BLUE,label='100 个独立数');ax.set(xlabel='样本均值',ylabel='密度');ax.legend(frameon=False,fontsize=8);ax.grid(axis='y',alpha=.16);save(fig,'duplicates')
# 2. Simple fixed-sample binary hypothesis classifier, tie randomization for even n.
ns=np.arange(1,42,2);risk=binom.cdf((ns-1)//2,ns,.8);results['binomial']={str(int(n)):float(r) for n,r in zip(ns,risk)}
fig,ax=plt.subplots(figsize=(6.5,2.45));ax.semilogy(ns,risk,'o-',ms=3,color=BLUE);ax.axhline(.05,color=GOLD,ls='--',label='5% 错误目标');ax.axhline(.01,color=RED,ls=':',label='1% 错误目标');ax.set(xlabel='独立观测数（奇数）',ylabel='单侧分类错误概率');ax.grid(alpha=.15);ax.legend(frameon=False,fontsize=8);save(fig,'binomial')
# 3. Actual public annual sunspot dataset, one-step prediction with observed lag values.
sunspots_path = BASE / 'sunspots.csv'
records = np.genfromtxt(sunspots_path, delimiter=',', names=True)
years = records['YEAR'].astype(int)
y = records['SUNACTIVITY']
assert np.array_equal(years, np.arange(1700, 2009)), 'Unexpected sunspot years'
shutil.copyfile(sunspots_path, OUT / 'sunspots.csv')
yr=years[2:];target=y[2:];X1=np.column_stack([np.ones(len(yr)),y[1:-1]]);X2=np.column_stack([np.ones(len(yr)),y[1:-1],y[:-2]])
train=yr<=1900;test=yr>1900
pred={'持久性基线':y[1:-1], 'AR(1)':X1@np.linalg.lstsq(X1[train],target[train],rcond=None)[0], 'AR(2)':X2@np.linalg.lstsq(X2[train],target[train],rcond=None)[0]}
results['sunspots']={'records':len(y),'train':int(train.sum()),'test':int(test.sum()),'mae':{k:[float(np.mean(np.abs(v[train]-target[train]))),float(np.mean(np.abs(v[test]-target[test])))] for k,v in pred.items()}}
fig,ax=plt.subplots(figsize=(6.6,2.45));ax.plot(years,y,color=BLUE,lw=1);ax.axvline(1900.5,color=RED,ls='--');ax.axvspan(1900.5,2008,color=GOLD,alpha=.12);ax.text(1798,max(y)*.94,'拟合段',ha='center',color=GRAY);ax.text(1952,max(y)*.94,'时间外测试',ha='center',color=RED);ax.set(xlabel='年份',ylabel='年太阳活动指数',xlim=(1700,2008));ax.grid(axis='y',alpha=.15);save(fig,'sunspots')
# 4. Synthetic spring calibration with known stiffness and offset; reproducible noisy readings.
x=np.linspace(.01,.08,8); true_k=30.;true_b=.15;force=true_k*x+true_b+rng.normal(0,.04,len(x));fit=np.linalg.lstsq(np.column_stack([x,np.ones(len(x))]),force,rcond=None)[0];test_x=np.array([.025,.065,.09]);test_force=true_k*test_x+true_b+rng.normal(0,.04,len(test_x));test_pred=fit[0]*test_x+fit[1]
results['spring']={'k':float(fit[0]),'b':float(fit[1]),'train_mae':float(np.mean(np.abs(fit[0]*x+fit[1]-force))),'test_mae':float(np.mean(np.abs(test_pred-test_force))),'test_x':test_x.tolist(),'test_force':test_force.tolist(),'test_pred':test_pred.tolist()};np.savetxt(OUT/'spring_train.csv',np.column_stack([x,force]),delimiter=',',header='extension_m,force_N',comments='');np.savetxt(OUT/'spring_test.csv',np.column_stack([test_x,test_force]),delimiter=',',header='extension_m,force_N',comments='')
fig,ax=plt.subplots(figsize=(6.55,2.45));xx=np.linspace(0,.1,100);ax.plot(xx,true_k*xx+true_b,color=GRAY,ls='--',label='设定真值（模拟）');ax.plot(xx,fit[0]*xx+fit[1],color=BLUE,label='最小二乘拟合');ax.scatter(x,force,color=GOLD,label='模拟训练读数',s=22);ax.scatter(test_x,test_force,color=RED,marker='s',label='独立模拟测试',s=23);ax.set(xlabel='伸长量（m）',ylabel='力（N）');ax.grid(alpha=.15);ax.legend(frameon=False,fontsize=7.8,ncol=2);save(fig,'spring')
# 5. Verify-vs-vote probability curves (analytical, not model measurements).
ps=np.linspace(0,1,201);fig,ax=plt.subplots(figsize=(6.6,2.45));ax.plot(ps,ps,color=GRAY,ls='--',label='单次成功');ax.plot(ps,1-(1-ps)**3,color=BLUE,label='三次独立试验 + 完美核验');ax.plot(ps,3*ps**2-2*ps**3,color=GOLD,label='三票独立二元多数表决');ax.axvline(.5,color=GRAY,lw=.8,ls=':');ax.set(xlabel='单次成功概率',ylabel='最终成功概率',xlim=(0,1),ylim=(0,1.02));ax.legend(frameon=False,fontsize=8);ax.grid(alpha=.15);save(fig,'verify')
# 6. Simulated design value curve and information gain.
q=np.linspace(.5,.99,100);h=-(q*np.log2(q)+(1-q)*np.log2(1-q));fig,ax=plt.subplots(figsize=(6.6,2.45));ax.plot(q,1-h,color=BLUE,lw=1.7);ax.scatter([.8,.95],[1-(-.8*math.log2(.8)-.2*math.log2(.2)),1-(-.95*math.log2(.95)-.05*math.log2(.05))],color=GOLD);ax.set(xlabel='对称二元传感器正确率',ylabel='单次互信息（bit）');ax.grid(alpha=.17);save(fig,'information')
(OUT/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2), encoding='utf-8');print(json.dumps(results,ensure_ascii=False,indent=2))
