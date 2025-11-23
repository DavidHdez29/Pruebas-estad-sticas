import streamlit as st

# ------------------------------
# FUNCIÓN PRINCIPAL DE LA APP
# ------------------------------

def main():
    st.title("Ruta de decisión: ¿Qué prueba estadística debo usar?")
    st.write(
        "Responde las siguientes preguntas sobre tus datos y tu objetivo de análisis. "
        "Al final, te sugeriré una o varias pruebas estadísticas posibles."
    )

    # 1. Tipo de datos
    tipo_datos = st.selectbox(
        "1. ¿Qué tipo de datos tienes?",
        [
            "Categóricos (Nominales u Ordinales)",
            "Continuos (Intervalos o Razón)",
            "Mixto (Un conjunto de datos categóricos y otro continuo)",
        ],
    )

    # 2. Tipo de grupos / diseño
    muestra = st.selectbox(
        "2. ¿Tu muestra es de dos grupos independientes o relacionados?",
        [
            "Dos grupos independientes",
            "Dos grupos relacionados (Mismo grupo en dos momentos o pares)",
            "Más de dos grupos independientes",
            "Más de dos grupos relacionados",
            "No aplicable",
        ],
    )

    # 3. Normalidad
    normalidad = st.selectbox(
        "3. ¿Los datos son normales?",
        [
            "Sí, los datos siguen una distribución normal",
            "No, los datos no siguen una distribución normal",
        ],
    )

    # 4. Homogeneidad de varianzas
    varianzas = st.selectbox(
        "4. ¿Tienes homogeneidad de varianzas entre los grupos?",
        [
            "Sí, las varianzas son homogéneas",
            "No, las varianzas no son homogéneas",
        ],
    )

    # 5. Número de grupos
    mas_de_dos = st.selectbox(
        "5. ¿Tienes más de dos grupos?",
        [
            "Sí, tengo más de dos grupos",
            "No, solo tengo dos grupos",
        ],
    )

    # 6. Objetivo principal
    objetivo = st.selectbox(
        "6. ¿Estás buscando comparar medias o distribuciones?",
        [
            "Comparar medias entre grupos",
            "Comparar distribuciones entre grupos",
            "Comparar la relación entre dos variables",
        ],
    )

    # 7. Relación entre las mediciones
    relacion_muestras = st.selectbox(
        "7. ¿Las variables que estás analizando están relacionadas o son independientes?",
        [
            "Las variables son independientes",
            "Las variables están relacionadas (dependientes o apareadas)",
        ],
    )

    # 8. Nivel de medición
    tipo_escala = st.selectbox(
        "8. ¿Tienes datos ordinales o nominales?",
        [
            "Sí, tengo datos ordinales",
            "Sí, tengo datos nominales",
            "No, los datos son continuos",
        ],
    )

    # 9. Predicción / relación
    prediccion = st.selectbox(
        "9. ¿El análisis incluye una predicción o relación entre dos variables?",
        [
            "Sí, estoy buscando establecer una relación o predicción entre dos variables",
            "No, solo quiero comparar grupos",
        ],
    )

    # 10. Tamaño de muestra
    tam_muestra = st.selectbox(
        "10. ¿Estás trabajando con muestras pequeñas?",
        [
            "Sí, tengo una muestra pequeña (menos de 30 muestras por grupo)",
            "No, tengo una muestra grande",
        ],
    )

    if st.button("Recomendar prueba estadística"):
        recomendacion, explicacion = decidir_prueba(
            tipo_datos,
            muestra,
            normalidad,
            varianzas,
            mas_de_dos,
            objetivo,
            relacion_muestras,
            tipo_escala,
            prediccion,
            tam_muestra,
        )

        st.subheader("Prueba(s) recomendada(s):")
        st.write(recomendacion)

        st.subheader("Explicación:")
        st.write(explicacion)


# -----------------------------------
# LÓGICA DE DECISIÓN (RULES ENGINE)
# -----------------------------------

def decidir_prueba(
    tipo_datos,
    muestra,
    normalidad,
    varianzas,
    mas_de_dos,
    objetivo,
    relacion_muestras,
    tipo_escala,
    prediccion,
    tam_muestra,
):
    """
    Dado todo lo que respondió la persona, devolvemos:
    - nombre(s) de prueba(s) sugeridas
    - explicación corta
    """

    # 1) Si el objetivo es RELACIÓN entre variables
    if objetivo == "Comparar la relación entre dos variables" or (
        prediccion.startswith("Sí")
    ):
        # Relación / correlación / regresión
        if tipo_datos == "Continuos (Intervalos o Razón)" and tipo_escala == "No, los datos son continuos":
            if normalidad.startswith("Sí"):
                return (
                    "Correlación de Pearson (y opcionalmente Regresión lineal simple)",
                    "Tienes variables continuas con distribución aproximadamente normal. "
                    "Pearson permite medir la fuerza y dirección de la relación lineal; "
                    "la regresión lineal simple te permite predecir una variable a partir de la otra.",
                )
            else:
                return (
                    "Correlación de Spearman",
                    "Tienes variables continuas pero sin normalidad. Spearman trabaja con rangos "
                    "y es adecuada para relaciones monótonas sin asumir distribución normal.",
                )
        else:
            # Datos ordinales / categóricos
            if tipo_escala.startswith("Sí, tengo datos ordinales"):
                return (
                    "Correlación de Spearman",
                    "Tus datos son al menos ordinales. Spearman usa rangos y no requiere normalidad, "
                    "por lo que es adecuada para evaluar la asociación entre las variables.",
                )
            else:
                return (
                    "Chi-cuadrada de independencia",
                    "Tus variables son categóricas (nominales). La prueba Chi-cuadrada de independencia "
                    "permite evaluar si hay asociación entre ambas variables.",
                )

    # 2) Si el objetivo es comparar GRUPOS (medias o distribuciones)
    # 2.1 Datos continuos (clásico: t, ANOVA, Mann-Whitney, etc.)
    if tipo_datos == "Continuos (Intervalos o Razón)":
        # ¿Más de dos grupos?
        if mas_de_dos.startswith("Sí") or "Más de dos" in muestra:
            # Más de dos grupos independientes (lo más típico)
            if normalidad.startswith("Sí") and varianzas.startswith("Sí"):
                return (
                    "ANOVA de un factor",
                    "Tienes datos continuos, más de dos grupos e información compatible con normalidad "
                    "y homogeneidad de varianzas. ANOVA de un factor es la prueba paramétrica adecuada.",
                )
            else:
                return (
                    "Kruskal-Wallis",
                    "Tienes datos continuos pero no se cumplen los supuestos de ANOVA (normalidad u homogeneidad). "
                    "Kruskal-Wallis es la alternativa no paramétrica para comparar tres o más grupos independientes.",
                )
        else:
            # Solo dos grupos
            if "independientes" in muestra:
                if normalidad.startswith("Sí") and varianzas.startswith("Sí"):
                    return (
                        "t de Student para muestras independientes",
                        "Tienes dos grupos independientes, datos continuos, distribución aproximadamente normal "
                        "y varianzas homogéneas. La t de Student para independientes es la prueba paramétrica indicada.",
                    )
                elif normalidad.startswith("Sí") and varianzas.startswith("No"):
                    return (
                        "t de Welch para muestras independientes",
                        "Tienes datos normales pero las varianzas no son homogéneas. La t de Welch ajusta el cálculo "
                        "para manejar varianzas desiguales entre grupos.",
                    )
                else:
                    return (
                        "U de Mann-Whitney",
                        "Tienes dos grupos independientes pero los datos no son normales "
                        "o la muestra es pequeña. Mann-Whitney es la alternativa no paramétrica "
                        "para comparar distribuciones entre dos grupos.",
                    )
            elif "relacionados" in muestra:
                if normalidad.startswith("Sí"):
                    return (
                        "t de Student para muestras relacionadas",
                        "Tienes dos mediciones relacionadas (por ejemplo, antes–después) con datos continuos y normales. "
                        "La t de Student pareada compara las medias de las diferencias.",
                    )
                else:
                    return (
                        "Prueba de Wilcoxon para muestras relacionadas",
                        "Tienes dos mediciones relacionadas pero sin normalidad. Wilcoxon trabaja con rangos de las "
                        "diferencias y es la alternativa no paramétrica a la t pareada.",
                    )

    # 2.2 Datos categóricos (Chi-cuadrada, etc.)
    if tipo_datos == "Categóricos (Nominales u Ordinales)":
        # Comúnmente se usan tablas de contingencia
        if mas_de_dos.startswith("Sí") or "Más de dos" in muestra:
            return (
                "Chi-cuadrada de independencia",
                "Tus variables son categóricas y estás comparando más de dos categorías/grupos. "
                "La prueba Chi-cuadrada de independencia permite evaluar si hay relación entre las categorías.",
            )
        else:
            return (
                "Chi-cuadrada de independencia (o prueba exacta de Fisher si las frecuencias esperadas son muy bajas)",
                "Tus datos son categóricos y comparas dos grupos o dos categorías. La Chi-cuadrada evalúa la asociación; "
                "si las frecuencias esperadas son muy pequeñas, puede ser más adecuado usar la prueba exacta de Fisher.",
            )

    # 2.3 Datos mixtos (una variable categórica y otra continua)
    if tipo_datos == "Mixto (Un conjunto de datos categóricos y otro continuo)":
        # Aquí depende del número de grupos de la variable categórica
        if mas_de_dos.startswith("Sí") or "Más de dos" in muestra:
            if normalidad.startswith("Sí") and varianzas.startswith("Sí"):
                return (
                    "ANOVA de un factor",
                    "Tienes una variable continua (resultado) y una categórica con tres o más grupos, "
                    "con normalidad y homogeneidad. ANOVA de un factor es adecuado para comparar las medias.",
                )
            else:
                return (
                    "Kruskal-Wallis",
                    "Tienes una variable continua y una categórica con tres o más grupos, "
                    "pero no se cumplen los supuestos paramétricos. Kruskal-Wallis es la alternativa no paramétrica.",
                )
        else:
            if normalidad.startswith("Sí") and varianzas.startswith("Sí"):
                return (
                    "t de Student para muestras independientes",
                    "Tienes una variable continua y una categórica con dos grupos, "
                    "con normalidad y varianzas homogéneas. La t independiente permite comparar las medias.",
                )
            elif normalidad.startswith("Sí") and varianzas.startswith("No"):
                return (
                    "t de Welch",
                    "Tienes una variable continua y una categórica con dos grupos, datos normales "
                    "pero varianzas desiguales. La t de Welch ajusta la comparación de medias.",
                )
            else:
                return (
                    "U de Mann-Whitney",
                    "Tienes una variable continua y una categórica con dos grupos, pero no se cumple la normalidad. "
                    "Mann-Whitney compara las distribuciones entre los dos grupos.",
                )

    # Si nada encaja bien:
    return (
        "No se pudo determinar una prueba clara",
        "Revisa que las respuestas que diste describan bien tu diseño. "
        "En casos muy específicos quizá necesites asesoría estadística más avanzada.",
    )


# Punto de entrada de Streamlit
if __name__ == "__main__":
    main()

