from pathlib import Path
import pandas as pd
from plotnine import ggplot,aes,geom_tile,geom_text,geom_line,geom_point,geom_errorbar,facet_grid,scale_fill_gradient,labs,theme_minimal,theme,element_text
from statsmodels.formula.api import ols
from statsmodels.stats.anova import anova_lm
from statsmodels.stats.multitest import multipletests
BASE=Path(__file__).resolve().parent
VISITS=[f"M{i}" for i in range(1,7)]
def dt(s):
    return pd.to_datetime(s.astype("string").str.replace(r"\.0$","",regex=True),format="%Y%m%d",errors="coerce")
def prepare():
    t=pd.read_csv(BASE/"Experimentos_Maiz_Agave_01_Tratamientos.csv")
    g=pd.read_csv(BASE/"Experimentos_Maiz_Agave_03_Maiz_Growth.csv")
    t=t.loc[t.Planta.astype("string").str.strip().str.casefold().eq("maíz") & t["ID-Completo"].notna()].copy()
    f=["Concentración Suelo Donante %","Frass MSN","Concentración Frass %"]
    a=t.melt(id_vars=f,value_vars=["R1","R2","R3","R4","R5","R6"],var_name="rep_plan",value_name="plant_id").dropna(subset=["plant_id"])
    a=a.rename(columns={f[0]:"suelo_pct",f[1]:"tipo_composta",f[2]:"composta_pct"})
    a["tipo_composta"]=a.tipo_composta.astype("string").str.replace(r"^\d+\.\s*","",regex=True).str.strip()
    for c in ["suelo_pct","composta_pct"]: a[c]=pd.to_numeric(a[c],errors="coerce")
    if a.plant_id.duplicated().any(): raise ValueError("Una planta aparece en más de un tratamiento de maíz.")
    if set(g.ID.dropna())-set(a.plant_id): raise ValueError("Hay plantas sin tratamiento.")
    m=g.merge(a,left_on="ID",right_on="plant_id",how="left",validate="one_to_one")
    parts=[]
    for i in range(1,7):
        p=f"M{i}_"
        parts.append(pd.DataFrame({"plant_id":m.ID,"replica":m.Replica,"suelo_donante_pct":m.suelo_pct,
          "tipo_composta":m.tipo_composta,"composta_pct":m.composta_pct,"visita":f"M{i}",
          "fecha":dt(m[p+"date"]),"altura_cm":pd.to_numeric(m[p+"height_cm"],errors="coerce"),
          "hojas_collar":pd.to_numeric(m[p+"collar_leaves"],errors="coerce"),
          "codigo_hongos":pd.to_numeric(m[p+"fungi"],errors="coerce"),"nota":m.Notes.astype("string")}))
    d=pd.concat(parts,ignore_index=True).dropna(subset=["altura_cm","hojas_collar","codigo_hongos"],how="all").copy()
    d["visita"]=pd.Categorical(d.visita,VISITS,ordered=True)
    d["suelo_label"]=pd.Categorical(d.suelo_donante_pct.map(lambda x:f"{x:g}%" if pd.notna(x) else "sin dato"),categories=["0%","2.5%","5%","10%","20%","100%"],ordered=True)
    d["dosis_label"]=pd.Categorical(d.composta_pct.map(lambda x:f"{x:g}%" if pd.notna(x) else "sin dato"),categories=["0%","1%","2%","5%","10%","20%","100%"],ordered=True)
    d["nota"]=d.nota.fillna("").str.strip()
    d.to_csv(BASE/"maiz_datos_limpios.csv",index=False,encoding="utf-8-sig")
    return d,m
def chart(d,y,file,title,legend,dec):
    s=d.dropna(subset=[y]).groupby(["tipo_composta","visita","suelo_label","dosis_label"],observed=True)[y].agg(media="mean",n="count").reset_index()
    s["label"]=s.media.map(lambda v:f"{v:.{dec}f}")
    p=(ggplot(s,aes(x="dosis_label",y="suelo_label",fill="media"))+geom_tile(color="white",size=.35)
       +geom_text(aes(label="label"),size=7,color="#1f2937")+facet_grid("tipo_composta ~ visita")
       +scale_fill_gradient(low="#eff6ff",high="#075985",name=legend)
       +labs(title=title,x="Concentración de composta (%)",y="Concentración de suelo donante (%)",
             caption="Cada celda muestra la media de las plantas disponibles.")
       +theme_minimal(base_size=10)+theme(figure_size=(16,9),axis_text_x=element_text(rotation=45,ha="right"),
             panel_spacing=.08,plot_title=element_text(weight="bold")))
    p.save(BASE/file,dpi=180,verbose=False)
def line_chart(d):
    q=d.loc[d.suelo_donante_pct.isin([0,2.5,5,10,20]) & d.composta_pct.isin([1,2,5,10,20]) & d.tipo_composta.isin(["Húmedo","Seco","Autoclavado"])].dropna(subset=["altura_cm"])
    q["dosis_label"]=q["dosis_label"].cat.remove_unused_categories()
    s=q.groupby(["tipo_composta","suelo_donante_pct","suelo_label","composta_pct","dosis_label","visita"],observed=True).altura_cm.agg(media="mean",sd="std",n="count").reset_index()
    s["ee"]=s["sd"]/s["n"]**0.5
    p=(ggplot(s,aes(x="visita",y="media",color="dosis_label",group="dosis_label"))
       +geom_line(size=.8)+geom_point(size=1.8)
       +geom_errorbar(aes(ymin="media-ee",ymax="media+ee"),width=.08,alpha=.45)
       +facet_grid("tipo_composta ~ suelo_label")
       +labs(title="Altura del maíz a través de las visitas",
             subtitle="Una línea por concentración de composta; paneles por tipo de composta y suelo donante",
             x="Visita",y="Altura media (cm)",color="Composta (%)",
             caption="Diseño factorial regular. Puntos = media; barras = ± error estándar. Controles especiales no incluidos.")
       +theme_minimal(base_size=10)
       +theme(figure_size=(16,9),axis_text_x=element_text(rotation=0),
              panel_spacing=.08,plot_title=element_text(weight="bold")))
    p.save(BASE/"grafica_lineal_altura_maiz.png",dpi=180,verbose=False)
def anova_m5(d):
    q=d.loc[d.visita.astype("string").eq("M5") & d.suelo_donante_pct.isin([0,2.5,5,10,20])
       & d.composta_pct.isin([1,2,5,10,20]) & d.tipo_composta.isin(["Húmedo","Seco","Autoclavado"])].copy()
    form="C(suelo_donante_pct, Sum)*C(composta_pct, Sum)*C(tipo_composta, Sum)+C(replica, Sum)"
    rows=[]
    for y in ["altura_cm","hojas_collar"]:
        z=q.dropna(subset=[y]); model=ols(f"{y} ~ {form}",data=z).fit(); tab=anova_lm(model,typ=3)
        for term,r in tab.iterrows():
            if term not in ("Intercept","Residual") and not term.startswith("C(replica"):
                rows.append({"variable":y,"termino":term,"n":len(z),"F":r["F"],"p":r["PR(>F)"]})
    out=pd.DataFrame(rows)
    if len(out):
        out["p_ajustada_Holm"]=multipletests(out.p,method="holm")[1]
        out["significativo_p_ajustada_menor_0_05"]=out.p_ajustada_Holm<.05
    out.to_csv(BASE/"comparaciones_estadisticas_M5.csv",index=False,encoding="utf-8-sig")
    return out,q
def report(d,m,stats,q):
    L=["# Análisis del crecimiento de maíz","","## Limpieza y enlace","",
      f"Se enlazaron {m.ID.nunique()} plantas con las referencias R1–R6 y se filtró a maíz, "
      "porque la hoja de tratamientos repite ubicaciones para agave. Se conservaron las mediciones "
      "y notas y se omitieron columnas administrativas. Los valores faltantes siguen vacíos, no se "
      "convirtieron en cero. El archivo limpio es maiz_datos_limpios.csv.",
      "La figura del diseño confirma composta húmeda, seca y autoclavada. Los controles de 100% "
      "aparecen en las gráficas descriptivas; no entran al ANOVA por no completar el diseño factorial.","",
      "## Patrones descriptivos",""]
    for v in VISITS:
        x=d.loc[d.visita.astype("string").eq(v)]; h=x.altura_cm.dropna(); l=x.hojas_collar.dropna()
        if len(h) or len(l):
            text=[v]
            if len(h): text.append(f"altura media {h.mean():.2f} cm (n={len(h)})")
            if len(l): text.append(f"hojas de collar promedio {l.mean():.2f} (n={len(l)})")
            L.append("- "+"; ".join(text)+".")
    x=d.loc[d.visita.astype("string").eq("M5") & d.suelo_donante_pct.isin([0,2.5,5,10,20]) & d.composta_pct.isin([1,2,5,10,20]) & d.tipo_composta.isin(["Húmedo","Seco","Autoclavado"])].dropna(subset=["altura_cm"])
    if len(x):
        z=x.groupby(["suelo_donante_pct","tipo_composta","composta_pct"],observed=True).altura_cm.agg(["mean","count"]).reset_index()
        z=z.loc[z["count"]>=4]
        hi,lo=z.loc[z["mean"].idxmax()],z.loc[z["mean"].idxmin()]
        L += [f"- M5, media más alta: {hi['mean']:.2f} cm con suelo {hi.suelo_donante_pct:g}%, "
              f"{hi.tipo_composta} {hi.composta_pct:g}% (n={int(hi['count'])}).",
              f"- M5, media más baja: {lo['mean']:.2f} cm con suelo {lo.suelo_donante_pct:g}%, "
              f"{lo.tipo_composta} {lo.composta_pct:g}% (n={int(lo['count'])})."]
    L += ["","## Comparación estadística","",
      f"Se aplicó ANOVA factorial de tres factores en M5, con {len(q)} registros antes de quitar "
      "faltantes: suelo donante 0–20%, composta 1–20% y tipo húmedo/seco/autoclavado. Se excluyeron "
      "controles y tratamientos especiales de 100%. La réplica R1–R6 se incluyó como bloque. Los p-valores se corrigieron con Holm para los "
      "términos de los dos resultados. La tabla completa es comparaciones_estadisticas_M5.csv."]
    if len(stats):
        sig=stats.loc[stats.significativo_p_ajustada_menor_0_05]
        if sig.empty: L.append("Ningún término tuvo p ajustada < 0.05.")
        else:
            L.append("Términos con p ajustada < 0.05:")
            for _,r in sig.iterrows(): L.append(f"- {r.variable}: {r.termino} (F={r.F:.2f}, p ajustada={r.p_ajustada_Holm:.4g}).")
        L.append("Estos resultados indican asociaciones en los datos, no prueban causalidad.")
    L += ["","## Hongos y datos faltantes",""]
    f=d.dropna(subset=["codigo_hongos"])
    for v,x in f.groupby("visita",observed=True):
        c=x.codigo_hongos.value_counts().sort_index()
        L.append(f"- {v}: "+"; ".join(f"código {k:g}: {int(n)} ({n/len(x):.1%})" for k,n in c.items())+f"; n={len(x)}.")
    L.append("- Falta confirmar si código 1 significa presencia o ausencia de hongo; la gráfica no interpreta ese código.")
    for v in VISITS:
        x=d.loc[d.visita.astype("string").eq(v)]
        L.append(f"- {v}: {int(x.altura_cm.isna().sum())} alturas faltantes de {len(x)} registros." if len(x) else f"- {v}: sin mediciones; M6 está vacío.")
    notes=d.loc[d.nota.ne(""),["plant_id","nota"]].drop_duplicates()
    if len(notes):
        L.append(f"- Incidencias anotadas ({len(notes)}):")
        for _,r in notes.iterrows(): L.append(f"  - {r.plant_id}: {r.nota}")
    tiny=d.dropna(subset=["altura_cm"]).loc[lambda x:x.altura_cm<1]
    if len(tiny): L.append(f"- {len(tiny)} alturas menores a 1 cm (mínimo {tiny.altura_cm.min():g}); se conservaron para revisión.")
    L += ["","## Interpretación y límites","",
      "En las gráficas, cada celda es la media de las réplicas para una combinación y visita; un color más intenso "
      "indica un valor promedio mayor y las celdas vacías indican ausencia de datos. El ANOVA compara el diseño "
      "factorial regular solo en M5, la última visita con mediciones. Las diferencias observadas no demuestran "
      "por sí solas causalidad. La interpretación de hongos requiere confirmar el código 0/1; conviene revisar "
      "las alturas muy pequeñas y la incidencia anotada."]
    (BASE/"reporte_analisis_maiz.md").write_text("\n".join(L)+"\n",encoding="utf-8")
def main():
    d,m=prepare()
    chart(d,"altura_cm","grafica_altura_maiz.png","Altura del maíz por tratamiento y visita","Altura media (cm)",1)
    chart(d,"hojas_collar","grafica_hojas_collar_maiz.png","Hojas de collar por tratamiento y visita","Media de hojas",2)
    f=d.copy(); f["prop_codigo_1"]=f.codigo_hongos.eq(1).where(f.codigo_hongos.notna()).astype(float)
    chart(f,"prop_codigo_1","grafica_codigo_hongos.png","Proporción con código de hongos 1 (significado por confirmar)","Proporción código 1",2)
    line_chart(d)
    s,q=anova_m5(d); report(d,m,s,q)
    print("Listo: CSV limpio, 3 gráficas, comparación estadística y reporte.")
if __name__=="__main__": main()

