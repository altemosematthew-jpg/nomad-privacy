"""Puts the send strip and the follow strip on a reel that is already finished. The sound is copied untouched.
usage: python3 -I src/addcall.py in.mp4 out.mp4 "SEND TO SOMEONE WHO ..." from to y "FOLLOW FOR ..." from y      (seconds, and pixels from the top)"""
import os,sys; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+"/"; sys.path.insert(0,ROOT+"src")
import subprocess
from pop import *
def main(a,b,ask,t0,t1,y,more,t2,y2):
    t0,t1,y,t2,y2=map(float,(t0,t1,y,t2,y2)); R=subprocess.Popen(["ffmpeg","-v","error","-i",a,"-f","rawvideo","-pix_fmt","bgr0","-"],stdout=subprocess.PIPE)
    Q=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr0","-s",f"{W}x{H}","-r","30","-i","-","-i",a,"-map","0:v","-map","1:a","-c:a","copy","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","medium","-crf","14","-maxrate","14000k","-bufsize","20000k","-profile:v","high","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",b],stdin=subprocess.PIPE); n=0
    while 1:
        f=R.stdout.read(W*H*4)
        if len(f)<W*H*4: break
        t=n/30; n+=1
        if t0-.1<=t<=t1+.3 or t>=t2-.1:
            d=bytearray(f); s=cairo.ImageSurface.create_for_data(d,cairo.FORMAT_RGB24,W,H,W*4); c=cairo.Context(s); call(c,t,ask,t0,t1,y); call(c,t,more,t2,1e9,y2,plus=True); s.flush(); f=bytes(d)
        Q.stdin.write(f)
    Q.stdin.close(); assert Q.wait()==0; print(n,"frames,",b)
if __name__=="__main__": main(*sys.argv[1:])
