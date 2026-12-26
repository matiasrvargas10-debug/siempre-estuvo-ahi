cd /home/claude/cueva/v3
c(){ ffmpeg -y -v error -i $1.wav -af "atrim=$2:$3,asetpts=PTS-STARTPTS" p_$4.wav; }
cp 1a_1.wav p_1a.wav; c 1b_1 0 0.48 1b1; c 1b_1 0.48 9 1b2; cp 2a_2.wav p_2a.wav; cp 2b_1.wav p_2b.wav; cp 3_1.wav p_3.wav; cp 4_1.wav p_4.wav; cp 5_1.wav p_5.wav
c 6_1 0 2.03 6a; c 6_1 2.03 9 6b; cp 7a_1.wav p_7a.wav; cp 7b_1.wav p_7b.wav; cp 8a_1c.wav p_8a.wav; c 8b_1 0 0.82 8b1; c 8b_1 0.82 9 8b2
# mismo volumen por frase entera (los trozos usan el de su frase)
for g in "1a_1:1a" "1b_1:1b1 1b2" "2a_2:2a" "2b_1:2b" "3_1:3" "4_1:4" "5_1:5" "6_1:6a 6b" "7a_1:7a" "7b_1:7b" "8a_1c:8a" "8b_1:8b1 8b2"; do
 s=${g%%:*}; ffmpeg -y -v error -stream_loop 3 -i $s.wav /tmp/l.wav; L=$(ffmpeg -i /tmp/l.wav -af ebur128 -f null - 2>&1 | grep " I:" | tail -1 | awk '{print $2}')
 for p in ${g#*:}; do ffmpeg -y -v error -i p_$p.wav -af "volume=$(python3 -c "print(-14.5-($L))")dB,afade=t=in:d=0.012" -ar 44100 o_$p.wav; done; done
