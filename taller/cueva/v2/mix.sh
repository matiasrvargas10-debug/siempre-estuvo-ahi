cd /home/claude/cueva/v2
F=$(python3 -c "print(2**(1/12))")   # +1 semitono: menos grave
P="asetrate=44100*$F,aresample=44100,atempo=1/$F,highpass=f=70,equalizer=f=150:t=q:w=1:g=-2.5,equalizer=f=3200:t=q:w=1:g=1.5"
c(){ ffmpeg -y -v error -i $1.wav -af "atrim=$2:$3,asetpts=PTS-STARTPTS,afade=t=out:st=$(python3 -c "print($3-$2-.05)"):d=0.05" t_$1.wav; }
for n in a b c e h i j2 k; do cp $n.wav t_$n.wav; done
c d 0 2.52; c g 0 2.45
ffmpeg -y -v error -i f.wav -filter_complex "[0]atrim=0:1.24,asetpts=PTS-STARTPTS[x];[0]atrim=2.0:4.03,asetpts=PTS-STARTPTS[y];[0]atrim=4.39:5.26,asetpts=PTS-STARTPTS[z];[x][y][z]concat=n=3:v=0:a=1" t_f.wav
for n in a b c d e f g h i j2 k; do L=$(ffmpeg -i t_$n.wav -af ebur128 -f null - 2>&1 | grep " I:" | tail -1 | awk '{print $2}'); ffmpeg -y -v error -i t_$n.wav -af "$P,volume=$(python3 -c "print(-14-($L))")dB" -ar 44100 o_$n.wav; done
