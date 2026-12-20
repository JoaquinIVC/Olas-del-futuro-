from pathlib import Path
import subprocess

base = Path(__file__).resolve().parent
folder = base / 'video_defensa_recursos'
ffmpeg = Path(r'C:\Users\chico\AppData\Local\Overwolf\Extensions\ncfplpkmiejjaklknfnkgcpapnhkggmlcppckhcb\270.0.25\obs\bin\64bit\ffmpeg.exe')
for i in range(1,19):
    stem = f'{i:02}'
    subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','error','-y','-loop','1','-framerate','10','-i',str(folder / f'{stem}.png'),'-i',str(folder / f'{stem}.wav'),'-vf','scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p','-c:v','libx264','-preset','veryfast','-tune','stillimage','-c:a','aac','-b:a','128k','-shortest',str(folder / f'{stem}.mp4')],check=True)
    print(stem,flush=True)
concat = folder / 'lista.txt'
concat.write_text(''.join(f"file '{i:02}.mp4'\n" for i in range(1,19)),encoding='utf-8')
subprocess.run([str(ffmpeg),'-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(concat),'-c','copy','-movflags','+faststart',str(base / 'Video_defensa_SOM_narrado.mp4')],check=True)
