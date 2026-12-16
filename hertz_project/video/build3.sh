# 클립이 있으면 clips/<id>.mp4 를 쓰고, 없으면 그래픽 컷(seg/<id>.mp4)을 씁니다.
set -e
cd "$(dirname "$0")"; mkdir -p seg2 clips
# 한 클립을 여러 컷으로 나눠 쓰는 경우
if [ -f clips/c08.mp4 ]; then i=0; for x in a b c; do ffmpeg -nostdin -v error -y -ss $i -i clips/c08.mp4 -t 1.2 -an -c:v libx264 -crf 18 clips/c08$x.mp4; i=$((i+1)); done; fi
if [ -f clips/c10.mp4 ]; then ffmpeg -nostdin -v error -y -ss 2.25 -i clips/c07a.mp4 -vf setpts=2.2*PTS -an -c:v libx264 -crf 18 clips/c11.mp4; fi
while read id dur bw; do
 if [ -f clips/$id.mp4 ]; then
  G=""; [ "$bw" = bw ] && G=",hue=s=0,eq=contrast=1.25"
  ffmpeg -nostdin -v error -y -i clips/$id.mp4 -loop 1 -i ov/$id.png -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setpts=PTS-STARTPTS$G[v];[v][1:v]overlay=0:0:shortest=1,format=yuv420p" -t $dur -an -c:v libx264 -preset veryfast -crf 18 seg2/$id.mp4
 else cp seg/$id.mp4 seg2/$id.mp4; fi
done <<LIST
c01 2.0 bw
c02 2.0 bw
c03 2.0 no
c04 2.0 bw
c05a 2.0 no
c05b 2.0 no
c06 2.5 no
c07a 2.25 no
c07b 2.25 no
c08a 1.0 bw
c08b 1.0 bw
c08c 1.0 bw
c09a 1.2 bw
c09b 1.8 bw
c10 3.4 no
c11 5.8 no
LIST
ls seg2/*.mp4 | sort | sed "s/^/file '/;s/$/'/" > list2.txt
ffmpeg -nostdin -v error -y -f concat -safe 0 -i list2.txt -c copy v2.mp4
ffmpeg -nostdin -v error -y -i v2.mp4 -i mix.wav -c:v copy -af alimiter=limit=0.84:level=disabled -c:a aac -b:a 192k -shortest -movflags +faststart "../헤르츠_연말싱글파티_릴스_완성본_v2.mp4"
echo done
