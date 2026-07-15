import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# 1. KONFIGURASI HALAMAN
st.set_page_config(page_title="Dashboard Seruma Dramaga", layout="wide", initial_sidebar_state="expanded")

# 2. CUSTOM CSS
st.markdown("""
    <style>
    .title-text {
        color: #60A5FA; 
        font-weight: 800; 
        padding-bottom: 0px;
    }
    div[data-testid="metric-container"] {
        background-color: #1E293B; 
        border: 1px solid #334155;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.2);
    }
    .stTabs [data-baseweb="tab-list"] button [data-testid="stMarkdownContainer"] p {
        font-size: 16px;
        font-weight: 600;
    }
    </style>
""", unsafe_allow_html=True)

# 3. LOAD DATA
@st.cache_data
def load_data():
    file_name = "Data Dashboard Rukost.xlsx"
    df = pd.read_excel(file_name, sheet_name="Dataset")
    df['Nominal_Pengeluaran_Bulan'] = pd.to_numeric(df['Nominal_Pengeluaran_Bulan'], errors='coerce')
    df['Nominal_Harga_Sewa'] = pd.to_numeric(df['Nominal_Harga_Sewa'], errors='coerce')
    return df

df = load_data()

# 4. HEADER
st.markdown('<h1 class="title-text">Dashboard Riset Pasar: Seruma Dramaga</h1>', unsafe_allow_html=True)
st.markdown("Analisis Data Preferensi Mahasiswa IPB terhadap Kost Eksklusif")
st.divider() 

# 5. SIDEBAR
st.sidebar.header("Filter Segmentasi")
fakultas_list = df['Fakultas'].dropna().unique().tolist()
selected_fakultas = st.sidebar.multiselect(
    "Pilih Fakultas:", 
    options=fakultas_list, 
    default=fakultas_list
)

if selected_fakultas:
    df_filtered = df[df['Fakultas'].isin(selected_fakultas)]
else:
    df_filtered = df

# 6. MEMBUAT TAB MULTI-HALAMAN
tab1, tab2, tab3, tab4 = st.tabs(["👤 Profil Demografi", "🏢 Analisis Fasilitas", "💰 Sensitivitas Harga", "⚽ Sport & Komunitas"])

# ==========================================
# --- TAB 1: DEMOGRAFI ---
# ==========================================
with tab1:
    st.markdown("### Profil Target Responden")
    
    col_m1, col_m2, col_m3 = st.columns(3)
    
    with col_m1:
        st.metric("Total Responden", f"{len(df_filtered)} Mahasiswa")
        
    with col_m2:
        avg_pengeluaran = df_filtered['Nominal_Pengeluaran_Bulan'].mean()
        str_pengeluaran = f"Rp {avg_pengeluaran:,.0f}".replace(',', '.') if pd.notnull(avg_pengeluaran) else "Rp 0"
        st.metric("Rata-rata Pengeluaran Bulanan", str_pengeluaran)
        
    with col_m3:
        avg_sewa = df_filtered['Nominal_Harga_Sewa'].mean()
        str_sewa = f"Rp {avg_sewa:,.0f}".replace(',', '.') if pd.notnull(avg_sewa) else "Rp 0"
        st.metric("Rata-rata Biaya Tempat Tinggal", str_sewa)
        
    st.markdown("<hr style='margin-top: 5px; margin-bottom: 25px; border-color: #334155;'>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Domisili Responden**")
        domisili_counts = df_filtered['Domisili'].value_counts().reset_index()
        domisili_counts.columns = ['Domisili', 'Jumlah']
        fig_domisili = px.pie(domisili_counts, names='Domisili', values='Jumlah', 
                              hole=0.5, color_discrete_sequence=px.colors.qualitative.Prism)
        fig_domisili.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                   margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_domisili, use_container_width=True)
        
    with col2:
        st.markdown("**Rentang Pengeluaran Responden**")
        pengeluaran_col = 'Rentang_Pengeluaran_Bulan'
        pengeluaran_counts = df_filtered[pengeluaran_col].value_counts().reset_index()
        pengeluaran_counts.columns = ['Pengeluaran', 'Jumlah']
        fig_pengeluaran = px.pie(pengeluaran_counts, names='Pengeluaran', values='Jumlah',
                                 hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_pengeluaran.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                      margin=dict(t=10, b=10, l=10, r=10))
        st.plotly_chart(fig_pengeluaran, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True) 
    st.markdown("**Sebaran Fakultas Responden**")
    fakultas_counts = df_filtered['Fakultas'].value_counts().reset_index()
    fakultas_counts.columns = ['Fakultas', 'Jumlah']
    
    fig_fakultas = px.bar(fakultas_counts, x='Jumlah', y='Fakultas', orientation='h',
                          text='Jumlah', color_discrete_sequence=['#3B82F6'])
    
    fig_fakultas.update_layout(height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                               margin=dict(t=10, b=10, l=10, r=10),
                               yaxis={'categoryorder':'total ascending'},
                               xaxis_title="Jumlah Mahasiswa", yaxis_title="")
    fig_fakultas.update_traces(textposition='outside')
    st.plotly_chart(fig_fakultas, use_container_width=True)

# ==========================================
# --- TAB 2: ANALISIS FASILITAS ---
# ==========================================
with tab2:
    st.markdown("### Analisis Kepentingan vs Kepuasan (Rata-rata)")
    
    imp_cols = [c for c in df_filtered.columns if c.startswith('Penting_') and not c.startswith('Penting_Olahraga')]
    sat_cols = [c for c in df_filtered.columns if c.startswith('Puas_') and not c.startswith('Puas_Olahraga')]
    
    fasilitas_names = [c.replace('Penting_', '') for c in imp_cols]
    
    imp_means = df_filtered[imp_cols].mean().values
    sat_means = df_filtered[sat_cols].mean().values
    
    fig_fasilitas = go.Figure(data=[
        go.Bar(name='Tingkat Kepentingan', x=fasilitas_names, y=imp_means, marker_color='#2DD4BF'),
        go.Bar(name='Kepuasan Saat Ini', x=fasilitas_names, y=sat_means, marker_color='#F59E0B') 
    ])
    
    fig_fasilitas.update_layout(barmode='group', height=500, 
                                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                title_text="Skor Rata-rata (Skala 1-4) per Fasilitas",
                                xaxis_tickangle=-45,
                                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
    
    st.plotly_chart(fig_fasilitas, use_container_width=True)

    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    st.markdown("### Detail Distribusi Skor per Fasilitas")
    
    pilihan_fasilitas = st.selectbox("Pilih Fasilitas untuk melihat sebaran skor responden:", options=fasilitas_names)
    
    col_penting = f"Penting_{pilihan_fasilitas}"
    col_puas = f"Puas_{pilihan_fasilitas}"
    
    dist_penting = df_filtered[col_penting].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
    dist_penting.columns = ['Skor', 'Jumlah Responden']
    
    dist_puas = df_filtered[col_puas].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
    dist_puas.columns = ['Skor', 'Jumlah Responden']
    
    col_dist1, col_dist2 = st.columns(2)
    
    with col_dist1:
        fig_dist_penting = px.bar(dist_penting, x='Skor', y='Jumlah Responden', text='Jumlah Responden',
                                  title=f"Distribusi Kepentingan: {pilihan_fasilitas}",
                                  color_discrete_sequence=['#2DD4BF'])
        fig_dist_penting.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1),
                                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        fig_dist_penting.update_traces(textposition='outside')
        st.plotly_chart(fig_dist_penting, use_container_width=True)
        
    with col_dist2:
        fig_dist_puas = px.bar(dist_puas, x='Skor', y='Jumlah Responden', text='Jumlah Responden',
                               title=f"Distribusi Kepuasan: {pilihan_fasilitas}",
                               color_discrete_sequence=['#F59E0B'])
        fig_dist_puas.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), 
                                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        fig_dist_puas.update_traces(textposition='outside')
        st.plotly_chart(fig_dist_puas, use_container_width=True)


# ==========================================
# --- TAB 3: SENSITIVITAS HARGA ---
# ==========================================
with tab3:
    st.markdown("### Kurva Penerimaan Harga Rukost Premium")
    
    harga_mahal = df_filtered['Harga_Terlalu_Mahal'].median()
    harga_mulai_mahal = df_filtered['Harga_Mulai_Mahal'].median()
    harga_wajar = df_filtered['Harga_Murah_Wajar'].median()
    harga_murah = df_filtered['Harga_Terlalu_Murah'].median()
    
    df_harga = pd.DataFrame({
        'Kategori Psikologis': ['Terlalu Murah (Meragukan)', 'Murah (Wajar)', 'Mulai Mahal (Batas Atas)', 'Terlalu Mahal'],
        'Nilai Tengah (Median)': [harga_murah, harga_wajar, harga_mulai_mahal, harga_mahal]
    })
    
    fig_harga = px.line(df_harga, x='Kategori Psikologis', y='Nilai Tengah (Median)', markers=True,
                        text='Nilai Tengah (Median)',
                        color_discrete_sequence=['#10B981']) 
    
    fig_harga.update_traces(fill='tozeroy', textposition="top center", line=dict(width=4), marker=dict(size=10))
    fig_harga.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                            yaxis_tickformat="Rp", height=500)
    
    st.plotly_chart(fig_harga, use_container_width=True)


# ==========================================
# --- TAB 4: SPORT & KOMUNITAS (REVISI LAYOUT) ---
# ==========================================
with tab4:
    st.markdown("### Potensi Komersial & Gaya Hidup")
    
    # 1. Kebutuhan Tenant Komersial (Stacked Bar)
    st.markdown("**Frekuensi Kunjungan Fasilitas Komersial**")
    kunjungan_cols = [c for c in df_filtered.columns if 'Kunjungan_' in c]
    
    kunjungan_summary = []
    for col in kunjungan_cols:
        counts = df_filtered[col].value_counts().to_dict()
        counts['Fasilitas'] = col.replace('Kunjungan_', '')
        kunjungan_summary.append(counts)
        
    df_k = pd.DataFrame(kunjungan_summary).set_index('Fasilitas').fillna(0)
    df_k_melt = df_k.reset_index().melt(id_vars='Fasilitas', var_name='Frekuensi', value_name='Jumlah')
    
    fig_kunjungan = px.bar(df_k_melt, x='Fasilitas', y='Jumlah', color='Frekuensi', 
                           color_discrete_sequence=px.colors.qualitative.Pastel)
    fig_kunjungan.update_layout(barmode='stack', paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig_kunjungan, use_container_width=True)
    
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    # 2. Sport Center (Detail Distribusi dengan Dropdown)
    st.markdown("### Analisis Kebutuhan Sport Center")
    
    # Ambil daftar nama olahraga saja (tanpa embel-embel Penting_Olahraga)
    imp_sport_cols = [c for c in df_filtered.columns if c.startswith('Penting_Olahraga_')]
    sport_names = [c.replace('Penting_Olahraga_', '') for c in imp_sport_cols]
    
    pilihan_olahraga = st.selectbox("Pilih Fasilitas Olahraga untuk melihat sebaran skor responden:", options=sport_names)
    
    col_sport_penting = f"Penting_Olahraga_{pilihan_olahraga}"
    col_sport_puas = f"Performa_Olahraga_{pilihan_olahraga}"
    
    dist_sport_penting = df_filtered[col_sport_penting].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
    dist_sport_penting.columns = ['Skor', 'Jumlah Responden']
    
    dist_sport_puas = df_filtered[col_sport_puas].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
    dist_sport_puas.columns = ['Skor', 'Jumlah Responden']
    
    col_sp1, col_sp2 = st.columns(2)
    
    with col_sp1:
        fig_sp_penting = px.bar(dist_sport_penting, x='Skor', y='Jumlah Responden', text='Jumlah Responden',
                                  title=f"Distribusi Kepentingan: {pilihan_olahraga}",
                                  color_discrete_sequence=['#2DD4BF'])
        fig_sp_penting.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1),
                                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        fig_sp_penting.update_traces(textposition='outside')
        st.plotly_chart(fig_sp_penting, use_container_width=True)
        
    with col_sp2:
        fig_sp_puas = px.bar(dist_sport_puas, x='Skor', y='Jumlah Responden', text='Jumlah Responden',
                               title=f"Distribusi Performa Saat Ini: {pilihan_olahraga}",
                               color_discrete_sequence=['#F59E0B'])
        fig_sp_puas.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), 
                                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        fig_sp_puas.update_traces(textposition='outside')
        st.plotly_chart(fig_sp_puas, use_container_width=True)
    
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
   # 3. Konsep Kawasan & Pembayaran (Pie Charts Ukuran Proporsional/Sama dengan Tab 1)
    st.markdown("### Preferensi Konsep Kawasan & Pembayaran")
    col_s1, col_s2 = st.columns(2)
    
    with col_s1:
        st.markdown("**Penerimaan Konsep Kawasan Syariah**")
        syariah_counts = df_filtered['Penerimaan_Kawasan_Syariah'].value_counts().reset_index()
        syariah_counts.columns = ['Respons', 'Jumlah']
        fig_syariah = px.pie(syariah_counts, names='Respons', values='Jumlah', hole=0.5,
                             color_discrete_sequence=px.colors.qualitative.Prism)
        # Legend dipindah ke bawah (orientation="h") biar pie chart bisa mekar
        fig_syariah.update_layout(height=480, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                  margin=dict(t=20, b=20, l=10, r=10), 
                                  legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5))
        st.plotly_chart(fig_syariah, use_container_width=True)
        
    with col_s2:
        st.markdown("**Metode Pembayaran Olahraga Favorit**")
        bayar_counts = df_filtered['Metode_Bayar_Olahraga'].value_counts().reset_index()
        bayar_counts.columns = ['Metode', 'Jumlah']
        fig_bayar = px.pie(bayar_counts, names='Metode', values='Jumlah', hole=0.5,
                           color_discrete_sequence=px.colors.qualitative.Pastel)
        # Legend dipindah ke bawah (orientation="h") biar pie chart bisa mekar
        fig_bayar.update_layout(height=480, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                margin=dict(t=20, b=20, l=10, r=10),
                                legend=dict(orientation="h", yanchor="top", y=-0.1, xanchor="center", x=0.5))
        st.plotly_chart(fig_bayar, use_container_width=True)