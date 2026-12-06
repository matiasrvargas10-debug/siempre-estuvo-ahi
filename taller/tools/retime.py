import re,sys,json,subprocess
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def retime(folder,clips,trig_fix,out):
    starts=[];t=0.3
    for c in clips: starts.append(t); t+=dur(f"{folder}/{c}")+0.5
    total=starts[-1]+dur(f"{folder}/{clips[-1]}")+2.2
    s=open(f"{folder}/render.py").read()
    block=s[s.index('SC = ['):s.index(']',s.index('SC = ['))+1]
    rows=re.findall(r'\((\d+\.\d+), (\d+\.\d+), (.*?)\),\n',block)
    bounds=[0.0]+[st-0.2 for st in starts[1:]]+[total]
    new='SC = [\n'+''.join(f'    ({bounds[i]:.2f}, {bounds[i+1]:.2f}, {r[2]}),\n' for i,r in enumerate(rows))+']'
    s=s.replace(block,new)
    s=re.sub(r'TOTAL = [\d.]+',f'TOTAL = {total:.2f}',s)
    for old,(sc,rel) in trig_fix.items():
        s=s.replace(old,f't>{bounds[sc]+rel:.2f}').replace(old.replace('t>','(t-')+')/',f'(t-{bounds[sc]+rel:.2f})/')
    open(f"{folder}/render.py",'w').write(s)
    # audio filter
    ins=' '.join(f'-i {folder}/{c}' for c in clips)
    n=len(clips)
    fc=';'.join(f'[{i+1}]adelay={int(starts[i]*1000)}|{int(starts[i]*1000)}[a{i}]' for i in range(n))
    fc+=';'+''.join(f'[a{i}]' for i in range(n))+f'amix=inputs={n}:normalize=0,aformat=channel_layouts=stereo[v];[{n+1}]atrim=0:{total:.2f},volume=0.18[m];[v][m]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]'
    cmd=f'cd {folder} && python3 render.py && ffmpeg -y -v error -i video.mp4 {ins.replace(folder+"/","")} -i aud/music.wav -filter_complex "{fc}" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest {out}'
    print(total); return cmd
c1=retime('/home/claude/reel11',['aud/s0.wav','aud/d0.wav','aud/s2.wav','aud/s3.wav','aud/s4.wav','aud/s5.wav','aud/s6.wav','aud/q.wav','aud/p3.wav'],{'t>25.4':(6,2.7)},'preso_mataro.mp4')
c2=retime('/home/claude/reel23',['aud/s0.wav','aud/d0.wav','aud/s2.wav','aud/d1.wav','aud/d2.wav','aud/s5.wav','aud/s6.wav','aud/p3.wav'],{'t>7.5':(1,1.9),'t>13.5':(2,2.5),'t>28.0':(5,2.7)},'puig_i_cadafalch_70.mp4')
open('/home/claude/cmds.sh','w').write(c1+'\n'+c2+'\n')
