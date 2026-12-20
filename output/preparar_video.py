from pathlib import Path
import re
import pypdfium2 as pdfium

base = Path(__file__).resolve().parent
out = base / 'video_defensa_recursos'
out.mkdir(exist_ok=True)
raw = Path(r'C:\Users\chico\.codex\attachments\61a0f2ac-674b-4371-839d-402b7926f19e\Texto pegado.txt').read_text(encoding='utf-8-sig')
titles = ['Clasificación SOM y cambios proyectados del clima de oleaje y viento','¿Qué cambia en el oleaje y el viento frente a Valparaíso?','Qué representa un nodo SOM','Pregunta, objetivos e hipótesis','Materiales · base de oleaje y viento','Métodos · preparación y PCA','Metodología del proyecto','Cómo comparé los períodos','Cómo elegí la malla para mostrar los estados','Qué altura de ola representa cada nodo','Cómo cambia la frecuencia en End','End muestra mayor redistribución que Mid','Dos estados de altura similar cambian en sentidos opuestos','La persistencia cambia según el estado','Qué respondí a los objetivos','Hasta dónde llegan los resultados','Cómo ampliar el análisis','Bibliografía']
pattern = '|'.join(re.escape(f'Diapositiva {i} · {title}') for i,title in enumerate(titles,1))
parts = re.split(pattern, raw)[1:]
assert len(parts)==18, len(parts)
pdf = pdfium.PdfDocument(str(base / 'pdf' / 'Defensa_Tesis_Simplificada_v2.pdf'))
order = [0,1,2,3,4,6,5,*range(7,18)]
for i,(part,page) in enumerate(zip(parts,order),1):
    text = part.strip().replace('$1/\\sqrt{2}$', 'uno dividido por la raíz cuadrada de dos').replace('$H_{m0}$','altura significativa').replace('$T_{peak}$','período de pico')
    text = text.replace('96,474 %','96 coma 474 por ciento').replace('876.551','876 mil 551').replace('876.560','876 mil 560').replace('10×10','diez por diez').replace('7×7','siete por siete').replace('5×5','cinco por cinco').replace('5/5','cinco de cinco')
    (out / f'{i:02}.txt').write_text(text,encoding='utf-8')
    pdf[page].render(scale=1.5).to_pil().convert('RGB').save(out / f'{i:02}.png')
print('Preparadas',len(parts),'diapositivas')
