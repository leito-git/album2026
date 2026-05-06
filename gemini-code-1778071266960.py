import streamlit as st
import pandas as pd
import os

st.set_page_config(page_title="Mundial 2026 - My Album", layout="wide", page_icon="⚽")

# --- FUNCIONES DE DATOS ---
def load_data():
    file_path = 'album_2026_base.csv'
    if os.path.exists(file_path):
        return pd.read_csv(file_path)
    else:
        # Si el archivo no existe, creamos una estructura base
        return pd.DataFrame(columns=["ID", "Seleccion", "Nombre", "Estado", "Repetidas"])

def save_data(df):
    df.to_csv('album_2026_base.csv', index=False)

# Inicializar datos en la sesión
if 'df' not in st.session_state:
    st.session_state.df = load_data()

# --- INTERFAZ ---
st.title("⚽ Control Álbum 2026")

# Sidebar con Estadísticas
st.sidebar.header("📈 Progreso General")
tengo = (st.session_state.df['Estado'] == 'Tengo').sum()
total = len(st.session_state.df)
porcentaje = (tengo / total) * 100 if total > 0 else 0

st.sidebar.metric("Figuritas Pegadas", f"{tengo}/{total}", f"{porcentaje:.1f}%")
st.sidebar.write(f"Repetidas totales: {st.session_state.df['Repetidas'].sum()}")

# Buscador Rápido
st.subheader("🔍 Buscador")
busqueda = st.text_input("Ingresá ID o Nombre (ej: ARG-10 o Messi)", "").upper()

# Filtros
col_f1, col_f2 = st.columns(2)
with col_f1:
    filtro_pais = st.selectbox("Filtrar por Equipo", ["TODOS"] + list(st.session_state.df['Seleccion'].unique()))
with col_f2:
    solo_faltan = st.checkbox("Mostrar solo las que me faltan")

# Aplicar Lógica de Filtrado
view_df = st.session_state.df.copy()
if busqueda:
    view_df = view_df[view_df['ID'].str.contains(busqueda) | view_df['Nombre'].str.upper().contains(busqueda)]
if filtro_pais != "TODOS":
    view_df = view_df[view_df['Seleccion'] == filtro_pais]
if solo_faltan:
    view_df = view_df[view_df['Estado'] == "Falta"]

# Listado de Figuritas
st.divider()
if view_df.empty:
    st.warning("No se encontraron figuritas con esos filtros.")
else:
    # Mostramos en formato lista compacta para móvil
    for index, row in view_df.iterrows():
        c1, c2, c3 = st.columns([2, 2, 1])
        
        with c1:
            st.write(f"**{row['ID']}**")
            st.caption(row['Nombre'])
            
        with c2:
            check_val = (row['Estado'] == 'Tengo')
            if st.checkbox("La tengo", value=check_val, key=f"check_{row['ID']}"):
                st.session_state.df.at[index, 'Estado'] = 'Tengo'
            else:
                st.session_state.df.at[index, 'Estado'] = 'Falta'
                
        with c3:
            repes = st.number_input("R", 0, 50, int(row['Repetidas']), key=f"rep_{row['ID']}", label_visibility="collapsed")
            st.session_state.df.at[index, 'Repetidas'] = repes
        st.divider()

# Botón de Guardado Persistente
if st.button("💾 GUARDAR CAMBIOS", use_container_width=True):
    save_data(st.session_state.df)
    st.success("¡Datos guardados!")