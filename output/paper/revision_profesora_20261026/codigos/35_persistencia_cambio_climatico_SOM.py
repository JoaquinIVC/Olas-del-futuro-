"""Persistencia por modelo y escenario a partir de productos existentes 31-34."""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = Path(__file__).resolve().parent.parent
SOM = BASE / 'data' / 'processed' / 'som'
SALIDA = SOM / '35'
MODELOS = ['Access1.0', 'CMCC-CM', 'EC-EARTH', 'MIROC5', 'MRI-CGCM3']
ESCENARIOS = ['Historical', 'Mid RCP8.5', 'End RCP8.5']
ANIOS = {'Historical': (1985, 2004), 'Mid RCP8.5': (2026, 2045), 'End RCP8.5': (2081, 2100)}
METRICAS = {'periodos_anio': 'períodos/año', 'persistencia_media_h': 'h',
            'persistencia_mediana_h': 'h', 'frecuencia_pct': 'pp'}
CLAVES = ['modelo', 'escenario', 'SOM_nodo']
TOL = 1e-10


def exigir(condicion, mensaje):
    if not condicion:
        raise ValueError(mensaje)


def huella(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for bloque in iter(lambda: f.read(1024 * 1024), b''):
            h.update(bloque)
    return h.hexdigest()


def tabla_md(df):
    lineas = ['| ' + ' | '.join(df.columns) + ' |', '| ' + ' | '.join(['---'] * len(df.columns)) + ' |']
    for fila in df.itertuples(index=False, name=None):
        lineas.append('| ' + ' | '.join(f'{v:.3f}' if isinstance(v, (float, np.floating)) else str(v) for v in fila) + ' |')
    return '\n'.join(lineas)


def main():
    exigir(not SALIDA.exists() or not list(SALIDA.iterdir()), 'Ya hay productos 35; revisarlos antes de regenerar.')
    rutas = {'persistencia': SOM/'31/31_persistencia_modelo_nodo.csv',
             'periodos': SOM/'31/31_periodos_continuos_SOM.csv',
             'frecuencia': SOM/'33/33_frecuencia_modelo_escenario.csv',
             'cambios': SOM/'33/33_cambios_por_modelo.csv',
             'seleccion': SOM/'34/34_nodos_seleccionados.csv'}
    hashes = {str(p.relative_to(BASE)): huella(p) for p in rutas.values()}
    p = pd.read_csv(rutas['persistencia'])
    f = pd.read_csv(rutas['frecuencia'])
    c33 = pd.read_csv(rutas['cambios'])
    seleccion = pd.read_csv(rutas['seleccion'])
    periodos = pd.read_csv(rutas['periodos'], usecols=[*CLAVES, 'periodo_id', 'inicio', 'fin', 'N_registros', 'horas_representadas', 'duracion_intervalo_h'], parse_dates=['inicio', 'fin'])
    indice = pd.MultiIndex.from_product([MODELOS, ESCENARIOS, range(1, 101)], names=CLAVES)
    exigir(len(p) == 1500 and not p.duplicated(CLAVES).any(), 'Claves de persistencia incompletas o duplicadas.')
    exigir(set(p.set_index(CLAVES).index) == set(indice), 'Faltan combinaciones de modelo/escenario/nodo.')
    exigir(not p.isna().any().any() and (p.N_periodos > 0).all(), 'Persistencias faltantes o sin períodos.')
    exigir(len(periodos) == 392497 and periodos.N_registros.sum() == 876551, 'Totales de períodos inesperados.')
    exigir(not periodos.isna().any().any() and not periodos.duplicated(['modelo', 'escenario', 'periodo_id']).any(), 'Períodos inválidos.')
    exigir((periodos.horas_representadas == 3 * periodos.N_registros).all(), 'Duraciones incompatibles con el paso 3 h.')
    intervalo = (periodos.fin-periodos.inicio).dt.total_seconds()/3600
    exigir(np.allclose(intervalo, periodos.duracion_intervalo_h) and np.allclose(intervalo+3, periodos.horas_representadas), 'Intervalos de tiempo incompatibles.')
    # Auditoría de la tabla existente, sin reconstruir secuencias ni reasignar BMU.
    audit = periodos.groupby(CLAVES).agg(N_periodos=('periodo_id', 'size'), registros_total=('N_registros', 'sum'), persistencia_media_h=('horas_representadas', 'mean'), persistencia_mediana_h=('horas_representadas', 'median'))
    for col in audit.columns:
        exigir(np.allclose(audit[col], p.set_index(CLAVES).loc[audit.index, col], rtol=0, atol=TOL), f'Diferencia con código 31: {col}')
    p = p.merge(f[CLAVES+['N_registros', 'N_total', 'Porcentaje']], on=CLAVES, validate='one_to_one')
    exigir((p.registros_total == p.N_registros).all(), 'Conteos 31 y 33 distintos.')
    p['anios_ventana'] = p.escenario.map(lambda e: ANIOS[e][1]-ANIOS[e][0]+1)
    p['periodos_anio'] = p.N_periodos/p.anios_ventana
    p['frecuencia_pct'] = p.Porcentaje
    p['horas_validas_ventana'] = p.N_total*3
    exigir(np.allclose(100*p.N_periodos*p.persistencia_media_h/p.horas_validas_ventana, p.frecuencia_pct, rtol=0, atol=TOL), 'Identidad frecuencia/conteo/duración no se cumple.')
    # Cobertura y límites: no se completan faltantes ni se corrige censura de los períodos.
    cobertura = periodos.groupby(['modelo', 'escenario']).agg(N_periodos=('periodo_id', 'size'), N_validos=('N_registros', 'sum'), primer_registro=('inicio', 'min'), ultimo_registro=('fin', 'max')).reset_index()
    cobertura['N_esperados'] = cobertura.escenario.map(lambda e: int((pd.Timestamp(ANIOS[e][1]+1, 1, 1)-pd.Timestamp(ANIOS[e][0], 1, 1)).total_seconds()/10800))
    cobertura['N_faltantes'] = cobertura.N_esperados-cobertura.N_validos
    cobertura['Cobertura_pct'] = 100*cobertura.N_validos/cobertura.N_esperados
    exigir(cobertura.N_faltantes.sum() == 9 and (cobertura.N_faltantes >= 0).all(), 'Cobertura inesperada.')
    for e,(inicio,fin) in ANIOS.items():
        q=periodos[periodos.escenario==e]
        exigir(q.inicio.ge(pd.Timestamp(inicio,1,1)).all() and q.fin.lt(pd.Timestamp(fin+1,1,1)).all(), 'Períodos fuera de ventana.')

    partes=[]
    hist=p[p.escenario=='Historical'].set_index(['modelo','SOM_nodo'])
    for e in ESCENARIOS[1:]:
        fut=p[p.escenario==e].set_index(['modelo','SOM_nodo']).loc[hist.index]
        d=fut[[]].copy()
        d['escenario']=e
        for m in METRICAS:
            d[m+'_Historical']=hist[m]
            d[m+'_futuro']=fut[m]
            d['Delta_'+m]=fut[m]-hist[m]
        partes.append(d.reset_index())
    cambios=pd.concat(partes,ignore_index=True)
    v=cambios.merge(c33[CLAVES+['Delta_pp']],on=CLAVES,validate='one_to_one')
    exigir(len(v)==1000 and np.allclose(v.Delta_frecuencia_pct,v.Delta_pp,rtol=0,atol=TOL),'Cambios de frecuencia distintos del código 33.')
    largos=[]
    for m,unidad in METRICAS.items():
        g=cambios.groupby(['escenario','SOM_nodo'])
        r=g['Delta_'+m].agg(N_modelos='count',Delta_media='mean',Delta_mediana_modelos='median',Desviacion_modelos='std',Delta_min='min',Delta_max='max')
        r['Historical_media_modelos']=g[m+'_Historical'].mean()
        r['Futuro_media_modelos']=g[m+'_futuro'].mean()
        r['N_aumento']=g['Delta_'+m].agg(lambda x:int((x>TOL).sum()))
        r['N_disminucion']=g['Delta_'+m].agg(lambda x:int((x < -TOL).sum()))
        r['N_sin_cambio']=g['Delta_'+m].agg(lambda x:int((x.abs()<=TOL).sum()))
        r['N_mismo_signo_media']=np.where(r.Delta_media>TOL,r.N_aumento,np.where(r.Delta_media < -TOL,r.N_disminucion,r.N_sin_cambio))
        r['metrica']=m
        r['unidad_cambio']=unidad
        largos.append(r.reset_index())
    ensamble=pd.concat(largos,ignore_index=True)
    exigir((ensamble.N_modelos==5).all() and (ensamble[['N_aumento','N_disminucion','N_sin_cambio']].sum(axis=1)==5).all(),'Ensamble incompleto.')
    nodos=seleccion.SOM_nodo.sort_values().tolist()
    resumen=ensamble[ensamble.SOM_nodo.isin(nodos)].merge(seleccion[['SOM_nodo','Motivo_seleccion']],on='SOM_nodo',validate='many_to_one')
    SALIDA.mkdir(parents=True,exist_ok=True)
    for nombre,df in [('persistencia_modelo_escenario',p),('cambios_por_modelo',cambios),('ensamble_acuerdo',ensamble),('nodos_seleccionados',resumen),('cobertura',cobertura)]:
        df.to_csv(SALIDA/f'35_{nombre}.csv',index=False,encoding='utf-8-sig')

    # Misma escala de cada métrica entre Mid y End; rangos entre modelos, no IC.
    metricas_fig=['frecuencia_pct','periodos_anio','persistencia_media_h']
    titulos=['Frecuencia de registros','Número de períodos por año','Duración media de los períodos']
    limites={m:max(ensamble[(ensamble.metrica==m)&ensamble.SOM_nodo.isin(nodos)][['Delta_min','Delta_max']].abs().max().max()*1.12,0.01) for m in metricas_fig}
    for e,corto in zip(ESCENARIOS[1:],['Mid','End']):
        fig,axes=plt.subplots(1,3,figsize=(17,10),sharey=True,layout='constrained')
        for ax,m,titulo in zip(axes,metricas_fig,titulos):
            sub=ensamble[(ensamble.escenario==e)&(ensamble.metrica==m)].set_index('SOM_nodo').loc[nodos]
            y=np.arange(len(nodos))
            ax.hlines(y,sub.Delta_min,sub.Delta_max,color='0.65',linewidth=2)
            for i,modelo in enumerate(MODELOS):
                vals=cambios[(cambios.escenario==e)&(cambios.modelo==modelo)].set_index('SOM_nodo').loc[nodos,'Delta_'+m]
                ax.scatter(vals,y+(i-2)*0.07,s=15,color=plt.get_cmap('tab10')(i),label=modelo,zorder=3)
            ax.scatter(sub.Delta_media,y,color='black',marker='D',s=25,label='Media de cinco modelos',zorder=4)
            for pos,n in enumerate(sub.N_mismo_signo_media):
                ax.text(1.01,pos,f'{int(n)}/5',transform=ax.get_yaxis_transform(),va='center',fontsize=9)
            ax.axvline(0,color='0.4',ls='--',lw=1)
            ax.set(title=titulo,xlabel=f'Cambio [{METRICAS[m]}]',xlim=(-limites[m],limites[m]),yticks=y,yticklabels=[f'Nodo {n}' for n in nodos])
            ax.tick_params(labelleft=True)
            ax.grid(axis='x',alpha=0.2)
        axes[0].invert_yaxis()
        fig.suptitle(f'{e} - Historical | 18 nodos seleccionados en el código 34\nLínea gris: mínimo–máximo entre modelos; fracción: acuerdo con el signo de la media',fontsize=14)
        handles,labels=axes[0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='outside lower center',ncol=6,fontsize=9)
        fig.savefig(SALIDA/f'35_frecuencia_persistencia_{corto}.png',dpi=200)
        plt.close(fig)

    texto=['# Frecuencia, número de períodos y persistencia del SOM','',
        '## Definiciones y alcance','',
        'Se reutilizan los 392.497 períodos continuos y las 1.500 combinaciones modelo/escenario/nodo del código 31. No se reconstruyen las secuencias ni se recalculan PCA, SOM o BMU. Se comparan los 100 nodos; las figuras destacan los 18 seleccionados previamente en el código 34.','',
        'La duración es horas_representadas = N_registros × 3 h, tal como en el código 31. Un registro representa 3 h, aunque fin−inicio sea 0 h. La persistencia media y mediana se calculan sobre períodos, no ponderando cada período por su duración.','',
        'Períodos/año = N_periodos / 20: promedio sobre cada ventana completa (Historical 1985–2004, Mid 2026–2045, End 2081–2100). No es todavía un análisis de variabilidad anual ni una tasa de eventos extremos. Los períodos que cruzan un año no se dividen; se cuentan una vez dentro de la ventana.','',
        'Las medias del ensamble dan igual peso a los cinco modelos. La media de las cinco medianas se identifica como tal: no es la mediana de todos los períodos combinados y puede no ser múltiplo de 3 h. Los cambios se calculan por modelo frente a su Historical. La tabla de acuerdo distingue aumento, disminución y cambio nulo con tolerancia numérica 1e-10 en cada unidad; no es un umbral físico.','',
        'Se comprobó por modelo y escenario la identidad: frecuencia (%) = 100 × N_periodos × duración_media / horas_válidas_de_la_ventana. No debe sustituirse cada factor por su media multimodelo y esperar la misma identidad. Las diferencias de calendario y los nueve registros faltantes se conservan en los denominadores de frecuencia; los períodos/año usan los 20 años calendario.','',
        '## Resultados para los nodos seleccionados','']
    def fila(e,n,m):
        return ensamble[(ensamble.escenario==e)&(ensamble.SOM_nodo==n)&(ensamble.metrica==m)].iloc[0]
    for e in ESCENARIOS[1:]:
        filas=[]
        for n in nodos:
            r={'Nodo':n}
            for m,titulo in zip(metricas_fig,['Frecuencia (pp)','Períodos/año','Duración media (h)']):
                a=fila(e,n,m); r['Delta '+titulo]=a.Delta_media; r['Acuerdo '+titulo]=f'{int(a.N_mismo_signo_media)}/5'
            filas.append(r)
        texto += ['### '+e+' − Historical','',tabla_md(pd.DataFrame(filas)),'']
    texto += ['## Ejemplos interpretados','']
    for n in [71,100,5,61]:
        e='End RCP8.5'; num=fila(e,n,'periodos_anio'); dur=fila(e,n,'persistencia_media_h'); med=fila(e,n,'persistencia_mediana_h'); freq=fila(e,n,'frecuencia_pct')
        texto += [f'**Nodo {n}, End frente a Historical.** La frecuencia cambia {freq.Delta_media:+.3f} pp. El promedio de períodos/año pasa de {num.Historical_media_modelos:.2f} a {num.Futuro_media_modelos:.2f} (cambio {num.Delta_media:+.2f}; {int(num.N_aumento)} modelos aumentan y {int(num.N_disminucion)} disminuyen). La duración media pasa de {dur.Historical_media_modelos:.2f} a {dur.Futuro_media_modelos:.2f} h (cambio {dur.Delta_media:+.2f} h; {int(dur.N_aumento)} aumentan y {int(dur.N_disminucion)} disminuyen). En la mediana, {int(med.N_aumento)} modelos aumentan, {int(med.N_disminucion)} disminuyen y {int(med.N_sin_cambio)} mantienen su valor.','']
    texto += ['El nodo 100 presenta menos períodos por año y menor duración media en los cinco modelos en End. Ambos cambios acompañan su pérdida de frecuencia. En Mid ya disminuye el número de períodos en los cinco modelos, pero el cambio de duración media no es unánime.','',
        'En el nodo 71, el aumento del ensamble combina más períodos/año y mayor duración media, pero las discrepancias son diferentes: MIROC5 tiene menos períodos/año pese a una duración media mayor; Access1.0 tiene más períodos/año pese a una duración media menor. Por tanto, no debe atribuirse el resultado promedio a una respuesta temporal idéntica de los cinco modelos.','',
        'En el nodo 5 aumentan los períodos/año en los cinco modelos, mientras que la duración media aumenta en cuatro y disminuye en uno. Las medianas no cambian en ninguno de los cinco. Una mediana constante no implica que toda la distribución de duraciones permanezca igual.','',
        '## Texto para el informe','',
        '> El análisis de los períodos continuos complementa los cambios de frecuencia del SOM global al distinguir entre número de períodos y duración. En End RCP8.5, el nodo 100 presenta una disminución de ambas medidas en los cinco modelos, mientras que en el nodo 71 ambas aumentan en promedio, con diferencias en la respuesta individual de los modelos. El nodo 5 muestra un aumento unánime del número de períodos por año y un cambio menos concordante de la duración media, con medianas invariantes. Estos resultados muestran que la redistribución de frecuencias incluye cambios en la estructura temporal de los estados, sin implicar por sí misma cambios en la intensidad del oleaje o del viento.','',
        '## Verificación y límites','',
        f'Los conteos y las duraciones coinciden con los productos 31, y las frecuencias con el código 33. La cobertura contiene {int(cobertura.N_faltantes.sum())} registros faltantes; no se interpolan. El menor número de períodos en una combinación modelo/escenario/nodo es {int(p.N_periodos.min())}; los tamaños de muestra se entregan para su revisión.','',
        'Se conservan los segmentos observados por el código 31: los límites de las ventanas y los huecos pueden truncar períodos. No se aplica corrección por censura ni se unen segmentos a través de faltantes. Los conteos describen períodos observados, no necesariamente inicios físicos completos.','',
        'Las barras mínimo–máximo y la desviación estándar representan dispersión entre modelos, no intervalos de confianza. La concordancia no equivale a significancia estadística ni presupone independencia de modelos. No se estimó incertidumbre interanual; no se asignan etiquetas de tormenta, marejada o swell. Persistencia no equivale a intensidad.','',
        'El siguiente paso es estudiar la variación anual y mensual de estos mismos estados, distinguiendo cambios entre ventanas de su variabilidad temporal.','']
    (SALIDA/'35_interpretacion_persistencia.md').write_text('\n'.join(texto),encoding='utf-8')
    for pth in rutas.values():
        exigir(huella(pth)==hashes[str(pth.relative_to(BASE))], 'Una entrada cambió durante la ejecución.')
    manifiesto={'entradas_sha256':hashes,'script_sha256':huella(Path(__file__)),
        'filas':{'modelo_escenario':len(p),'cambios_por_modelo':len(cambios),'ensamble_acuerdo':len(ensamble),'seleccion':len(resumen),'cobertura':len(cobertura)},
        'validaciones':'Totales, claves, duraciones, agregados 31, identidad de frecuencia y cambios 33 verificados; entradas sin modificaciones.'}
    (SALIDA/'35_trazabilidad.json').write_text(json.dumps(manifiesto,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(manifiesto['filas']))
    for n in [71,100,5]:
        print('Nodo',n)
        for m in METRICAS:
            a=fila('End RCP8.5',n,m)
            print(m,round(a.Historical_media_modelos,4),round(a.Futuro_media_modelos,4),'delta',round(a.Delta_media,4),'aumentan/disminuyen/igual',a.N_aumento,a.N_disminucion,a.N_sin_cambio)
    print('Productos guardados en',SALIDA)


if __name__=='__main__':
    main()
