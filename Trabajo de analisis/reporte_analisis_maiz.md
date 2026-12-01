# Análisis del crecimiento de maíz

## Limpieza y enlace

Se enlazaron 504 plantas con las referencias R1–R6 y se filtró a maíz, porque la hoja de tratamientos repite ubicaciones para agave. Se conservaron las mediciones y notas y se omitieron columnas administrativas. Los valores faltantes siguen vacíos, no se convirtieron en cero. El archivo limpio es maiz_datos_limpios.csv.
La figura del diseño confirma composta húmeda, seca y autoclavada. Los controles de 100% aparecen en las gráficas descriptivas; no entran al ANOVA por no completar el diseño factorial.

## Patrones descriptivos

- M1; altura media 4.53 cm (n=438); hojas de collar promedio 0.00 (n=446).
- M2; altura media 16.43 cm (n=463); hojas de collar promedio 0.56 (n=463).
- M3; altura media 23.88 cm (n=461); hojas de collar promedio 1.74 (n=463).
- M4; altura media 27.33 cm (n=463); hojas de collar promedio 2.30 (n=463).
- M5; altura media 31.85 cm (n=463); hojas de collar promedio 3.00 (n=463).
- M5, media más alta: 52.20 cm con suelo 2.5%, Seco 5% (n=5).
- M5, media más baja: 18.52 cm con suelo 5%, Húmedo 1% (n=6).

## Comparación estadística

Se aplicó ANOVA factorial de tres factores en M5, con 450 registros antes de quitar faltantes: suelo donante 0–20%, composta 1–20% y tipo húmedo/seco/autoclavado. Se excluyeron controles y tratamientos especiales de 100%. La réplica R1–R6 se incluyó como bloque. Los p-valores se corrigieron con Holm para los términos de los dos resultados. La tabla completa es comparaciones_estadisticas_M5.csv.
Términos con p ajustada < 0.05:
- altura_cm: C(suelo_donante_pct, Sum) (F=6.28, p ajustada=0.0006168).
- altura_cm: C(composta_pct, Sum) (F=73.86, p ajustada=3.474e-44).
- altura_cm: C(tipo_composta, Sum) (F=267.17, p ajustada=5.883e-70).
- altura_cm: C(suelo_donante_pct, Sum):C(composta_pct, Sum) (F=2.37, p ajustada=0.01861).
- altura_cm: C(composta_pct, Sum):C(tipo_composta, Sum) (F=13.76, p ajustada=2.682e-16).
- hojas_collar: C(composta_pct, Sum) (F=11.67, p ajustada=6.645e-08).
- hojas_collar: C(tipo_composta, Sum) (F=37.53, p ajustada=1.891e-14).
Estos resultados indican asociaciones en los datos, no prueban causalidad.

## Hongos y datos faltantes

- M1: código 0: 71 (14.1%); código 1: 433 (85.9%); n=504.
- M2: código 0: 100 (19.8%); código 1: 404 (80.2%); n=504.
- M3: código 0: 127 (25.2%); código 1: 377 (74.8%); n=504.
- M4: código 0: 146 (29.0%); código 1: 358 (71.0%); n=504.
- M5: código 0: 189 (37.5%); código 1: 315 (62.5%); n=504.
- Falta confirmar si código 1 significa presencia o ausencia de hongo; la gráfica no interpreta ese código.
- M1: 66 alturas faltantes de 504 registros.
- M2: 41 alturas faltantes de 504 registros.
- M3: 43 alturas faltantes de 504 registros.
- M4: 41 alturas faltantes de 504 registros.
- M5: 41 alturas faltantes de 504 registros.
- M6: sin mediciones; M6 está vacío.
- Incidencias anotadas (1):
  - R1-3-I7: 20261106: Damaged during students measurements.
- 19 alturas menores a 1 cm (mínimo 0.01); se conservaron para revisión.

## Interpretación y límites

En las gráficas, cada celda es la media de las réplicas para una combinación y visita; un color más intenso indica un valor promedio mayor y las celdas vacías indican ausencia de datos. El ANOVA compara el diseño factorial regular solo en M5, la última visita con mediciones. Las diferencias observadas no demuestran por sí solas causalidad. La interpretación de hongos requiere confirmar el código 0/1; conviene revisar las alturas muy pequeñas y la incidencia anotada.
## Conclusión personal

Estos tratamientos no demuestran que hayan causado las diferencias de altura observadas. Por ello, no se puede asegurar que sean clave para reactivar el crecimiento de plantaciones de agave en suelos cuya microbiota se ha deteriorado y donde las plantas dejaron de crecer.

Este análisis corresponde a plantas de maíz; por tanto, la conclusión sobre agave debe considerarse una cautela y no un resultado directo del experimento.
