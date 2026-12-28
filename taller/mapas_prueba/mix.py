import subprocess
S=[0.25,3.0,7.4,11.5,15.5,19.7,22.7,26.8,29.4];T=34.6;n=9;ck=30.15+1.35
i=' '.join(f'-i aud/s{k}.wav' for k in range(n))
f=';'.join(f'[{k+1}]aresample=44100,adelay={int(S[k]*1000)}[a{k}]' for k in range(n))+';'+''.join(f'[a{k}]' for k in range(n))+f'amix=inputs={n}:normalize=0,loudnorm=I=-15:TP=-2:LRA=11,aresample=44100,apad=whole_dur={T},aformat=channel_layouts=stereo[v];[{n+1}]volume=0.17[m];[{n+2}]adelay={int(ck*1000)}|{int(ck*1000)},volume=0.4[c];[v][m][c]amix=inputs=3:normalize=0:duration=longest,volume=1dB,alimiter=limit=0.84:level=0[o]'
subprocess.run(f'ffmpeg -y -v error -i video.mp4 {i} -i aud/music.wav -i /home/claude/lib/click.wav -filter_complex "{f}" -map 0:v -map "[o]" -c:v copy -c:a aac -b:a 192k -ar 44100 -t {T} -movflags +faststart mapas_prueba.mp4',shell=True,check=True)
