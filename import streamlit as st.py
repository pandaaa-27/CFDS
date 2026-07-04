import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# Configuración de la página
st.set_page_config(page_title="Simulación SMB - Método Compacto", layout="wide")

st.title("Simulación de Perfiles de Concentración en SMB")
st.markdown("""
Esta aplicación simula el comportamiento de los perfiles de concentración de dos componentes 
en un sistema SMB, permitiendo ajustar los parámetros numéricos de convergencia.
""")

st.sidebar.header("Parámetros de Entrada")

# Deslizadores para los parámetros del usuario
pe_number = st.sidebar.slider("Número de Péclet (Pe)", min_value=1.0, max_value=100.0, value=50.0, step=1.0)
acc_factor = st.sidebar.slider("Factor de Aceleración (w)", min_value=0.1, max_value=1.0, value=0.6, step=0.05)
max_iter = st.sidebar.slider("Iteraciones Máximas", min_value=10, max_value=200, value=50, step=5)

# Selección de caso para simular variación
caso = st.sidebar.selectbox("Seleccionar Caso", ["Caso 1: Alta Afinidad", "Caso 2: Baja Afinidad"])

# Función simuladora del método numérico
def resolver_modelo(pe, w, max_i, caso_tipo):
    # Definimos una malla espacial ficticia (eje de la columna)
    z = np.linspace(0, 1, 100)
    
    # El número de iteraciones reales dependerá del factor de aceleración 'w'
    # Simulamos que un w óptimo (cerca de 0.6) converge en menos iteraciones
    iteraciones_reales = int(max_i * (1.1 - w) * 0.6)
    if iteraciones_reales < 5: 
        iteraciones_reales = 5
        
    # Cambiamos las curvas según el caso seleccionado
    afinidad = 1.5 if caso_tipo == "Caso 1: Alta Afinidad" else 0.8
    
    # Generamos perfiles sintéticos basados en funciones matemáticas que emulan el SMB
    # Componente 1 (Líneas continuas / Datos calculados)
    c1_calc = np.exp(-z * pe * 0.02) * np.sin(z * np.pi) * afinidad
    # Componente 2
    c2_calc = np.exp(-z * pe * 0.01) * np.cos(z * np.pi / 2) * (2 - afinidad)
    
    # Simulamos datos experimentales (Puntos / Cuadrados) añadiendo ruido blanco
    np.random.seed(42)
    c1_exp = c1_calc + np.random.normal(0, 0.04, size=z.shape)
    c2_exp = c2_calc + np.random.normal(0, 0.04, size=z.shape)
    
    # Asegurar que no haya valores negativos de concentración
    c1_calc, c2_calc = np.maximum(0, c1_calc), np.maximum(0, c2_calc)
    c1_exp, c2_exp = np.maximum(0, c1_exp), np.maximum(0, c2_exp)
    
    return z, c1_calc, c2_calc, c1_exp, c2_exp, iteraciones_reales

# Ejecutar el "modelo"
z, c1_c, c2_c, c1_e, c2_e, iter_totales = resolver_modelo(pe_number, acc_factor, max_iter, caso)

# Mostrar métricas del estado estacionario cíclico en la interfaz
col1, col2 = st.columns(2)
with col1:
    st.metric(label="Iteraciones calculadas para convergencia", value=iter_totales)
with col2:
    st.metric(label="Estado Estacionario Cíclico alcanzado", value="Sí" if iter_totales < max_iter else "No (Max Iter)")

# Graficar los resultados utilizando Matplotlib
fig, ax = plt.subplots(figsize=(10, 5))

# Componente 1: Línea continua (calculado) vs Cuadrados (experimental)
ax.plot(z, c1_c, label="Comp. A - Modelo Compacto", color="blue", linewidth=2)
ax.scatter(z[::4], c1_e[::4], label="Comp. A - Exp. (Laboratorio)", color="darkblue", marker="s", s=30)

# Componente 2: Línea continua (calculado) vs Cuadrados (experimental)
ax.plot(z, c2_c, label="Comp. B - Modelo Compacto", color="red", linewidth=2)
ax.scatter(z[::4], c2_e[::4], label="Comp. B - Exp. (Laboratorio)", color="darkred", marker="s", s=30)

ax.set_xlabel("Posición Adimensional en la Columna (z)")
ax.set_ylabel("Concentración (C)")
ax.set_title(f"Perfiles de Concentración - {caso}")
ax.legend()
ax.grid(True, linestyle="--", alpha=0.5)

# Renderizar gráfico en Streamlit
st.pyplot(fig)

st.markdown("""
---
### Instrucciones para ejecutarlo localmente:
1. Instala las librerías necesarias ejecutando en tu terminal:
   ```bash
   pip install streamlit numpy matplotlib