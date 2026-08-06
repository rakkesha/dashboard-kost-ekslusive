import os
import streamlit as st
import pandas as pd
import numpy as np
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

# 3. LOAD & CLEANSING DATA
@st.cache_data
def load_data():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    file_name = os.path.join(current_dir, "Data Dashboard Rukost_Cleaned.xlsx")
    
    try:
        df = pd.read_excel(file_name, sheet_name="Dataset")
    except ValueError:
        df = pd.read_excel(file_name, sheet_name=0)
    
    # MAPPING A (Asli/Utuh)
    mapping_metadata = {
        'D3a. Jenjang pendidikan yang sedang ditempuh saat ini': 'Jenjang',
        'D3b. Semester yang sedang dijalani saat ini': 'Semester',
        'D5. Golongan  UKT per semester': 'UKT_Rentang',
        'M1-1. Di mana kamu tinggal saat ini?': 'Tinggal_Saat_Ini',
        'M2-2. Jarak maksimal dari tempat tinggal ke gerbang kampus yang masih bisa kamu toleransi?': 'Jarak_Toleransi',
        'M1-6. Fasilitas, benefit, dan akses apa saja yang sudah kamu dapatkan di tempat tinggalmu saat ini (termasuk dalam harga sewa)?': 'Fasilitas_Eksisting',
        'M2-8. Proyek ini mengusung konsep Kawasan Syariah (Aturan tamu ketat, pemisahan gender, dilarang membawa lawan jenis ke kamar). Menurutmu, konsep ini adalah:': 'Penerimaan_Kawasan_Syariah',
        'M3-6. Untuk menggunakan fasilitas olahraga di atas, metode pembayaran apa yang paling kamu sukai?': 'Metode_Bayar_Olahraga'
    }
    df.rename(columns=mapping_metadata, inplace=True, errors='ignore')
    
    # MAPPING B (Dinamis / Kebal Typo & Kebal Kolom Duplikat)
    col_map = {}
    assigned_targets = set(df.columns) # Lacak nama yang sudah ada biar gak dobel
    
    for c in df.columns:
        c_str = str(c).lower()
        if c not in df.columns: continue 
        
        if 'jenjang' in c_str and 'Jenjang' not in assigned_targets: 
            col_map[c] = 'Jenjang'; assigned_targets.add('Jenjang')
        elif 'semester' in c_str and 'Semester' not in assigned_targets: 
            col_map[c] = 'Semester'; assigned_targets.add('Semester')
        elif 'ukt' in c_str and 'UKT_Rentang' not in assigned_targets: 
            col_map[c] = 'UKT_Rentang'; assigned_targets.add('UKT_Rentang')
        elif 'tinggal' in c_str and 'saat ini' in c_str and 'fasilitas' not in c_str and 'Tinggal_Saat_Ini' not in assigned_targets:
            col_map[c] = 'Tinggal_Saat_Ini'; assigned_targets.add('Tinggal_Saat_Ini')
        elif 'jarak' in c_str and 'Jarak_Toleransi' not in assigned_targets: 
            col_map[c] = 'Jarak_Toleransi'; assigned_targets.add('Jarak_Toleransi')
        elif 'fasilitas' in c_str and ('saat ini' in c_str or 'eksisting' in c_str or 'dapatkan' in c_str) and 'Fasilitas_Eksisting' not in assigned_targets: 
            col_map[c] = 'Fasilitas_Eksisting'; assigned_targets.add('Fasilitas_Eksisting')
        elif 'syariah' in c_str and 'Penerimaan_Kawasan_Syariah' not in assigned_targets: 
            col_map[c] = 'Penerimaan_Kawasan_Syariah'; assigned_targets.add('Penerimaan_Kawasan_Syariah')
        elif ('metode' in c_str or 'bayar' in c_str) and 'olahraga' in c_str and 'Metode_Bayar_Olahraga' not in assigned_targets: 
            col_map[c] = 'Metode_Bayar_Olahraga'; assigned_targets.add('Metode_Bayar_Olahraga')
        elif 'm3-1' in c_str and 'kunjungan' not in c_str:
            fas = c.split('[')[-1].replace(']', '')
            new_col = f'Kunjungan_{fas}'
            if new_col not in assigned_targets:
                col_map[c] = new_col
                assigned_targets.add(new_col)

    df.rename(columns=col_map, inplace=True)
    
    # SAFETY NET: Hapus kolom duplikat jika masih ada yang lolos
    df = df.loc[:, ~df.columns.duplicated()]

    if 'Nominal_Pengeluaran_Bulan' in df.columns:
        df['Nominal_Pengeluaran_Bulan'] = pd.to_numeric(df['Nominal_Pengeluaran_Bulan'], errors='coerce')
    if 'Nominal_Harga_Sewa' in df.columns:
        df['Nominal_Harga_Sewa'] = pd.to_numeric(df['Nominal_Harga_Sewa'], errors='coerce')
    
    # Rasionalisasi Data Outlier
    if 'Fasilitas_Eksisting' in df.columns and 'Nominal_Harga_Sewa' in df.columns:
        mask_typo_sewa = (df['Nominal_Harga_Sewa'] < 500000) & (df['Fasilitas_Eksisting'].str.contains('AC', case=False, na=False))
        df.loc[mask_typo_sewa, 'Nominal_Harga_Sewa'] = df.loc[mask_typo_sewa, 'Nominal_Harga_Sewa'] * 10
        
    if 'Nominal_Pengeluaran_Bulan' in df.columns and 'Nominal_Harga_Sewa' in df.columns:
        mask_inconsistent = df['Nominal_Pengeluaran_Bulan'] < df['Nominal_Harga_Sewa']
        df.loc[mask_inconsistent, 'Nominal_Pengeluaran_Bulan'] = df.loc[mask_inconsistent, 'Nominal_Harga_Sewa'] + 1000000

    return df

df = load_data()

# 4. HEADER
st.markdown('<h1 class="title-text">Dashboard Riset Pasar</h1>', unsafe_allow_html=True)
st.markdown("Analisis Data Preferensi Mahasiswa IPB terhadap Kost Eksklusif")
st.divider() 

# 5. SIDEBAR
st.sidebar.header("Filter Segmentasi")
if 'Fakultas' in df.columns:
    fakultas_list = df['Fakultas'].dropna().unique().tolist()
    selected_fakultas = st.sidebar.multiselect("Pilih Fakultas:", options=fakultas_list, default=fakultas_list)
    df_filtered = df[df['Fakultas'].isin(selected_fakultas)] if selected_fakultas else df
else:
    df_filtered = df

# 6. MEMBUAT TAB MULTI-HALAMAN
tab1, tab2, tab3, tab4, tab5 = st.tabs(["Profil & Metadata", "Distribusi Biaya (Boxplot)", "Analisis Fasilitas (IPA)", "Sensitivitas Harga (PSM)", "Sport & Lifestyle"])

# TAB 1: PROFIL & METADATA 
with tab1:
    st.markdown("### Profil Target Responden & Metadata Skala Pemusatan")
    
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric("Total Responden", f"{len(df_filtered)} Mahasiswa")
    with col_m2:
        if 'Nominal_Pengeluaran_Bulan' in df_filtered.columns:
            mean_peng = df_filtered['Nominal_Pengeluaran_Bulan'].mean()
            med_peng = df_filtered['Nominal_Pengeluaran_Bulan'].median()
            str_peng_mean = f"Rp {mean_peng:,.0f}".replace(',', '.') if pd.notnull(mean_peng) else "Rp 0"
            str_peng_med = f"Rp {med_peng:,.0f}".replace(',', '.') if pd.notnull(med_peng) else "Rp 0"
            st.metric("Rata-rata Pengeluaran Bulanan", str_peng_mean, delta=f"Median: {str_peng_med}", delta_color="off")
    
    with col_m3:
        # Menghitung Rata-Rata Sewa HANYA untuk Kos dan Kontrakan
        if 'Nominal_Harga_Sewa' in df_filtered.columns and 'Tinggal_Saat_Ini' in df_filtered.columns:
            df_sewa_filtered = df_filtered[df_filtered['Tinggal_Saat_Ini'].isin(['Kos sekitar kampus', 'Kontrakan'])]
            if not df_sewa_filtered.empty:
                mean_sewa = df_sewa_filtered['Nominal_Harga_Sewa'].mean()
                med_sewa = df_sewa_filtered['Nominal_Harga_Sewa'].median()
                str_sewa_mean = f"Rp {mean_sewa:,.0f}".replace(',', '.') if pd.notnull(mean_sewa) else "Rp 0"
                str_sewa_med = f"Rp {med_sewa:,.0f}".replace(',', '.') if pd.notnull(med_sewa) else "Rp 0"
                st.metric("Rata-rata Biaya Kos/Kontrakan", str_sewa_mean, delta=f"Median: {str_sewa_med}", delta_color="off")
            else:
                st.metric("Rata-rata Biaya Kos/Kontrakan", "Rp 0", delta="Median: Rp 0", delta_color="off")
        elif 'Nominal_Harga_Sewa' in df_filtered.columns:
            # Fallback jika kolom Tinggal_Saat_Ini tidak ada
            mean_sewa = df_filtered['Nominal_Harga_Sewa'].mean()
            med_sewa = df_filtered['Nominal_Harga_Sewa'].median()
            str_sewa_mean = f"Rp {mean_sewa:,.0f}".replace(',', '.') if pd.notnull(mean_sewa) else "Rp 0"
            str_sewa_med = f"Rp {med_sewa:,.0f}".replace(',', '.') if pd.notnull(med_sewa) else "Rp 0"
            st.metric("Rata-rata Biaya Tempat Tinggal", str_sewa_mean, delta=f"Median: {str_sewa_med}", delta_color="off")
        
    st.markdown("<hr style='margin-top: 5px; margin-bottom: 25px; border-color: #334155;'>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if 'Domisili' in df_filtered.columns:
            dom_c = df_filtered['Domisili'].value_counts().reset_index()
            dom_c.columns = ['Domisili', 'Jumlah']
            fig_domisili = px.pie(dom_c, names='Domisili', values='Jumlah', 
                                  title="<b>Domisili Responden</b>", hole=0.5, 
                                  color_discrete_sequence=px.colors.qualitative.Prism)
            fig_domisili.update_layout(title_x=0.5, height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                       margin=dict(t=50, b=100, l=10, r=10),
                                       legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5))
            st.plotly_chart(fig_domisili, use_container_width=True)
        
    with col2:
        if 'Rentang_Pengeluaran_Bulan' in df_filtered.columns:
            peng_c = df_filtered['Rentang_Pengeluaran_Bulan'].value_counts().reset_index()
            peng_c.columns = ['Pengeluaran', 'Jumlah']
            fig_pengeluaran = px.pie(peng_c, names='Pengeluaran', values='Jumlah', 
                                     title="<b>Rentang Pengeluaran Responden</b>", hole=0.5, 
                                     color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_pengeluaran.update_layout(title_x=0.5, height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                          margin=dict(t=50, b=100, l=10, r=10),
                                          legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5))
            st.plotly_chart(fig_pengeluaran, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        if 'Jenjang' in df_filtered.columns:
            jenjang_c = df_filtered['Jenjang'].value_counts().reset_index()
            jenjang_c.columns = ['Jenjang', 'Jumlah']
            fig_j = px.pie(jenjang_c, names='Jenjang', values='Jumlah', 
                           title="<b>Sebaran Jenjang Pendidikan</b>", hole=0.5, 
                           color_discrete_sequence=px.colors.qualitative.Set3)
            fig_j.update_layout(title_x=0.5, height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                margin=dict(t=50, b=100, l=10, r=10),
                                legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5))
            st.plotly_chart(fig_j, use_container_width=True)
    with col4:
        if 'Semester' in df_filtered.columns:
            sem_c = df_filtered['Semester'].value_counts().reset_index()
            sem_c.columns = ['Semester', 'Jumlah']
            fig_s = px.pie(sem_c, names='Semester', values='Jumlah', 
                           title="<b>Sebaran Semester Mahasiswa</b>", hole=0.5, 
                           color_discrete_sequence=px.colors.qualitative.Safe)
            fig_s.update_layout(title_x=0.5, height=470, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                margin=dict(t=50, b=120, l=10, r=10),
                                legend=dict(orientation="h", yanchor="top", y=-0.3, xanchor="center", x=0.5))
            st.plotly_chart(fig_s, use_container_width=True)

    st.markdown("<br>", unsafe_allow_html=True) 
    col_fak, col_ukt = st.columns(2)
    with col_fak:
        if 'Fakultas' in df_filtered.columns:
            st.markdown("**Sebaran Fakultas Responden**")
            fakultas_counts = df_filtered['Fakultas'].value_counts().reset_index()
            fakultas_counts.columns = ['Fakultas', 'Jumlah']
            fig_fakultas = px.bar(fakultas_counts, x='Jumlah', y='Fakultas', orientation='h', text='Jumlah', color_discrete_sequence=['#3B82F6'])
            fig_fakultas.update_layout(height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=10, b=10, l=10, r=10), yaxis={'categoryorder':'total ascending'}, xaxis_title="Jumlah Mahasiswa", yaxis_title="")
            fig_fakultas.update_traces(textposition='outside')
            st.plotly_chart(fig_fakultas, use_container_width=True)
    with col_ukt:
        if 'UKT_Rentang' in df_filtered.columns:
            st.markdown("**Sebaran Golongan UKT Responden**")
            ukt_counts = df_filtered['UKT_Rentang'].value_counts().reset_index()
            ukt_counts.columns = ['UKT', 'Jumlah']
            fig_ukt = px.bar(ukt_counts, x='Jumlah', y='UKT', orientation='h', text='Jumlah', color_discrete_sequence=['#8B5CF6'])
            fig_ukt.update_layout(height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", margin=dict(t=10, b=10, l=10, r=10), yaxis={'categoryorder':'total ascending'}, xaxis_title="Jumlah Mahasiswa", yaxis_title="")
            fig_ukt.update_traces(textposition='outside')
            st.plotly_chart(fig_ukt, use_container_width=True)

# TAB 2: DISTRIBUSI BIAYA BOXPLOT

with tab2:
    st.markdown("### Analisis Penyebaran Biaya & Daya Beli")
    
    st.markdown("#### 1. Distribusi Biaya Keseluruhan")
    cb1, cb2 = st.columns(2)
    with cb1:
        if 'Nominal_Pengeluaran_Bulan' in df_filtered.columns:
            fig_bx1 = px.box(df_filtered, y='Nominal_Pengeluaran_Bulan', title="Boxplot: Nominal Total Pengeluaran", points="all", color_discrete_sequence=['#10B981'])
            fig_bx1.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickformat="Rp")
            st.plotly_chart(fig_bx1, use_container_width=True)
    with cb2:
        if 'Nominal_Harga_Sewa' in df_filtered.columns:
            fig_bx2 = px.box(df_filtered, y='Nominal_Harga_Sewa', title="Boxplot: Nominal Biaya Kos Riil", points="all", color_discrete_sequence=['#F59E0B'])
            fig_bx2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickformat="Rp")
            st.plotly_chart(fig_bx2, use_container_width=True)

    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    st.markdown("#### 2. Komparasi Biaya Berdasarkan Golongan UKT")
    if 'UKT_Rentang' in df_filtered.columns:
        cb3, cb4 = st.columns(2)
        with cb3:
            if 'Nominal_Pengeluaran_Bulan' in df_filtered.columns:
                fig_bx3 = px.box(df_filtered, x='UKT_Rentang', y='Nominal_Pengeluaran_Bulan', color='UKT_Rentang', title="Pengeluaran Bulanan vs Golongan UKT", points="all")
                fig_bx3.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickformat="Rp", showlegend=False)
                st.plotly_chart(fig_bx3, use_container_width=True)
        with cb4:
            if 'Nominal_Harga_Sewa' in df_filtered.columns:
                fig_bx4 = px.box(df_filtered, x='UKT_Rentang', y='Nominal_Harga_Sewa', color='UKT_Rentang', title="Biaya Sewa Kos vs Golongan UKT", points="all")
                fig_bx4.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickformat="Rp", showlegend=False)
                st.plotly_chart(fig_bx4, use_container_width=True)
    else:
        st.warning("⚠️ Data 'Golongan UKT' tidak ditemukan untuk membentuk visualisasi ini.")
            
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    st.markdown("#### 3. Komparasi Biaya Sewa Berdasarkan Jarak Kampus")
    if 'Jarak_Toleransi' in df_filtered.columns and 'Nominal_Harga_Sewa' in df_filtered.columns:
        fig_bx5 = px.box(df_filtered, x='Jarak_Toleransi', y='Nominal_Harga_Sewa', color='Jarak_Toleransi', title="Boxplot: Budget Kos vs Radius Jarak ke Kampus", points="all")
        fig_bx5.update_layout(height=500, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_tickformat="Rp", showlegend=False)
        st.plotly_chart(fig_bx5, use_container_width=True)
    else:
        st.warning("⚠️ Data 'Jarak Kampus' tidak ditemukan untuk membentuk visualisasi ini.")


# TAB 3: ANALISIS FASILITAS (IPA QUADRANT) 
with tab3:
    st.markdown("### Importance-Performance Analysis (IPA)")
    st.markdown("Pemetaan tingkat kepentingan dan kepuasan fasilitas dalam 4 kuadran prioritas.")
    
    def create_ipa_plot(df_data, title=""):
        imp_cols = [c for c in df_data.columns if c.startswith('Penting_') and not c.startswith('Penting_Olahraga')]
        sat_cols = [c for c in df_data.columns if c.startswith('Puas_') and not c.startswith('Puas_Olahraga')]
        
        if not imp_cols or not sat_cols or len(df_data) == 0:
            return None
            
        fasilitas_names = [c.replace('Penting_', '') for c in imp_cols]
        imp_means = df_data[imp_cols].mean().values
        sat_means = df_data[sat_cols].mean().values
        
        df_ipa = pd.DataFrame({'Fasilitas': fasilitas_names, 'Kepentingan': imp_means, 'Kepuasan': sat_means})
        mean_imp, mean_sat = df_ipa['Kepentingan'].mean(), df_ipa['Kepuasan'].mean()
        
        fig_ipa = px.scatter(df_ipa, x='Kepuasan', y='Kepentingan', text='Fasilitas', hover_data=['Fasilitas'], title=title)
        fig_ipa.update_traces(textposition='top center', marker=dict(size=12, color='#60A5FA', line=dict(width=1, color='White')))
        
        fig_ipa.add_vline(x=mean_sat, line_dash="dash", line_color="#EF4444", opacity=0.7)
        fig_ipa.add_hline(y=mean_imp, line_dash="dash", line_color="#EF4444", opacity=0.7)
        
        # Labeling quadrants
        fig_ipa.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, text="<b>Kuadran I (Prioritas)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
        fig_ipa.add_annotation(xref="paper", yref="paper", x=0.99, y=0.99, text="<b>Kuadran II (Pertahankan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
        fig_ipa.add_annotation(xref="paper", yref="paper", x=0.01, y=0.01, text="<b>Kuadran III (Rendah)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
        fig_ipa.add_annotation(xref="paper", yref="paper", x=0.99, y=0.01, text="<b>Kuadran IV (Berlebihan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
        
        fig_ipa.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_title="Performa Saat Ini (X)", yaxis_title="Tingkat Kepentingan (Y)")
        return fig_ipa

    tab_ipa_all, tab_ipa_kos, tab_ipa_keluarga, tab_ipa_kontrakan = st.tabs([
        "Keseluruhan Responden", 
        "Segmen Mahasiswa Kos", 
        "Segmen Hunian Keluarga",
        "Segmen Mahasiswa Mengontrak"
    ])
    
    with tab_ipa_all:
        fig_all = create_ipa_plot(df_filtered, title="IPA - Keseluruhan Responden")
        if fig_all:
            st.plotly_chart(fig_all, use_container_width=True)
            
            with st.expander("Klik untuk melihat Detail Distribusi per Fasilitas"):
                imp_cols = [c for c in df_filtered.columns if c.startswith('Penting_') and not c.startswith('Penting_Olahraga')]
                fasilitas_names = [c.replace('Penting_', '') for c in imp_cols]
                pilihan_fasilitas = st.selectbox("Pilih Fasilitas:", options=fasilitas_names)
                col_penting, col_puas = f"Penting_{pilihan_fasilitas}", f"Puas_{pilihan_fasilitas}"
                
                if col_penting in df_filtered.columns and col_puas in df_filtered.columns:
                    dist_penting = df_filtered[col_penting].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
                    dist_puas = df_filtered[col_puas].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
                    dist_penting.columns = dist_puas.columns = ['Skor', 'Jumlah Responden']
                    
                    c1, c2 = st.columns(2)
                    with c1:
                        fig_p = px.bar(dist_penting, x='Skor', y='Jumlah Responden', text='Jumlah Responden', title="Distribusi Kepentingan", color_discrete_sequence=['#2DD4BF'])
                        fig_p.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                        st.plotly_chart(fig_p, use_container_width=True)
                    with c2:
                        fig_u = px.bar(dist_puas, x='Skor', y='Jumlah Responden', text='Jumlah Responden', title="Distribusi Kepuasan", color_discrete_sequence=['#F59E0B'])
                        fig_u.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                        st.plotly_chart(fig_u, use_container_width=True)
        else:
            st.warning("⚠️ Variabel Kepentingan & Kepuasan (IPA) tidak ditemukan di dataset.")

    with tab_ipa_kos:
        if 'Tinggal_Saat_Ini' in df_filtered.columns:
            df_kos = df_filtered[df_filtered['Tinggal_Saat_Ini'] == 'Kos sekitar kampus']
            fig_kos = create_ipa_plot(df_kos, title="IPA - Segmen Mahasiswa Kos")
            if fig_kos:
                st.plotly_chart(fig_kos, use_container_width=True)
            else:
                st.info("Data untuk segmen ini tidak mencukupi.")
        else:
            st.warning("⚠️ Kolom 'Tinggal_Saat_Ini' tidak ditemukan untuk memfilter data.")
            
    with tab_ipa_keluarga:
        if 'Tinggal_Saat_Ini' in df_filtered.columns:
            df_rumah = df_filtered[df_filtered['Tinggal_Saat_Ini'] == 'Rumah Keluarga / Orang Tua']
            fig_rumah = create_ipa_plot(df_rumah, title="IPA - Segmen Hunian Keluarga")
            if fig_rumah:
                st.plotly_chart(fig_rumah, use_container_width=True)
            else:
                st.info("Data untuk segmen ini tidak mencukupi.")
        else:
            st.warning("⚠️ Kolom 'Tinggal_Saat_Ini' tidak ditemukan untuk memfilter data.")

    with tab_ipa_kontrakan:
        if 'Tinggal_Saat_Ini' in df_filtered.columns:
            df_kontrak = df_filtered[df_filtered['Tinggal_Saat_Ini'] == 'Kontrakan']
            fig_kontrak = create_ipa_plot(df_kontrak, title="IPA - Segmen Mahasiswa Mengontrak")
            if fig_kontrak:
                st.plotly_chart(fig_kontrak, use_container_width=True)
            else:
                st.info("Data untuk segmen ini tidak mencukupi.")
        else:
            st.warning("⚠️ Kolom 'Tinggal_Saat_Ini' tidak ditemukan untuk memfilter data.")



# TAB 4: SENSITIVITAS HARGA (VAN WESTENDORP PSM) 
with tab4:
    st.markdown("### Van Westendorp - Price Sensitivity Meter (PSM)")
    if all(col in df_filtered.columns for col in ['Harga_Terlalu_Murah', 'Harga_Murah_Wajar', 'Harga_Mulai_Mahal', 'Harga_Terlalu_Mahal']):
        df_price = df_filtered[['Harga_Terlalu_Murah', 'Harga_Murah_Wajar', 'Harga_Mulai_Mahal', 'Harga_Terlalu_Mahal']].dropna()
        all_prices = pd.concat([df_price[c] for c in df_price.columns]).unique()
        all_prices.sort()
        
        tc_pct = [(df_price['Harga_Terlalu_Murah'] >= p).mean() * 100 for p in all_prices]
        c_pct = [(df_price['Harga_Murah_Wajar'] >= p).mean() * 100 for p in all_prices]
        e_pct = [(df_price['Harga_Mulai_Mahal'] <= p).mean() * 100 for p in all_prices]
        te_pct = [(df_price['Harga_Terlalu_Mahal'] <= p).mean() * 100 for p in all_prices]
        
        df_vw = pd.DataFrame({'Harga': all_prices, 'Terlalu Murah': tc_pct, 'Murah': c_pct, 'Mahal': e_pct, 'Terlalu Mahal': te_pct})
        
        def get_intersect(x, y1, y2):
            diff = np.array(y1) - np.array(y2)
            crossings = np.where(np.diff(np.sign(diff)))[0]
            if len(crossings) > 0:
                idx = crossings[0]
                x1, x2 = x[idx], x[idx+1]
                ya1, ya2 = y1[idx], y1[idx+1]
                yb1, yb2 = y2[idx], y2[idx+1]
                if x2 == x1: return x1, ya1
                ma = (ya2 - ya1) / (x2 - x1)
                mb = (yb2 - yb1) / (x2 - x1)
                if ma != mb:
                    ix = x1 + (yb1 - ya1) / (ma - mb)
                    iy = ya1 + ma * (ix - x1)
                    return ix, iy
            return None, None

        opp_x, opp_y = get_intersect(all_prices, tc_pct, te_pct)
        pmc_x, pmc_y = get_intersect(all_prices, tc_pct, e_pct)
        pme_x, pme_y = get_intersect(all_prices, c_pct, te_pct)
        
        df_vw_melt = df_vw.melt(id_vars='Harga', var_name='Kategori', value_name='Persentase (%)')
        fig_vw = px.line(df_vw_melt, x='Harga', y='Persentase (%)', color='Kategori',
                         color_discrete_map={'Terlalu Murah': '#10B981', 'Murah': '#3B82F6', 'Mahal': '#F59E0B', 'Terlalu Mahal': '#EF4444'})
        fig_vw.update_traces(line=dict(width=3))
        
        if opp_x and pmc_x and pme_x:
            fig_vw.add_trace(go.Scatter(x=[opp_x], y=[opp_y], mode='markers+text', marker=dict(size=12, color='white', line=dict(width=2, color='black')), text=[f'Optimal Price<br>Rp {opp_x:,.0f}'], textposition='top center', showlegend=False))
            fig_vw.add_trace(go.Scatter(x=[pmc_x], y=[pmc_y], mode='markers+text', marker=dict(size=12, color='white', line=dict(width=2, color='black')), text=[f'Lower Threshold<br>Rp {pmc_x:,.0f}'], textposition='bottom left', showlegend=False))
            fig_vw.add_trace(go.Scatter(x=[pme_x], y=[pme_y], mode='markers+text', marker=dict(size=12, color='white', line=dict(width=2, color='black')), text=[f'Upper Threshold<br>Rp {pme_x:,.0f}'], textposition='top right', showlegend=False))
        
        fig_vw.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", xaxis_tickformat="Rp", yaxis_title="Kumulatif Responden (%)", legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
        st.plotly_chart(fig_vw, use_container_width=True)
    else:
        st.warning("⚠️ Variabel Harga (PSM) tidak ditemukan di dataset ini.")


# TAB 5: SPORT & KOMUNITAS
with tab5:
    kunjungan_cols = [c for c in df_filtered.columns if c.startswith('Kunjungan_')]
    if kunjungan_cols:
        st.markdown("### Profil Gaya Hidup & Komersial")
        kunjungan_summary = []
        for col in kunjungan_cols:
            counts = df_filtered[col].value_counts().to_dict()
            counts['Fasilitas'] = col.replace('Kunjungan_', '')
            kunjungan_summary.append(counts)
            
        df_k = pd.DataFrame(kunjungan_summary).set_index('Fasilitas').fillna(0)
        df_k_melt = df_k.reset_index().melt(id_vars='Fasilitas', var_name='Frekuensi', value_name='Jumlah')
        
        fig_kunjungan = px.bar(df_k_melt, x='Fasilitas', y='Jumlah', color='Frekuensi', color_discrete_sequence=px.colors.qualitative.Pastel)
        fig_kunjungan.update_layout(title="Frekuensi Kunjungan Fasilitas", barmode='stack', paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_kunjungan, use_container_width=True)
        st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
        
    st.markdown("### Importance-Performance Analysis (IPA) - Olahraga")
    imp_sport_cols = [c for c in df_filtered.columns if c.startswith('Penting_Olahraga_')]
    sat_sport_cols = [c for c in df_filtered.columns if c.startswith('Performa_Olahraga_')]
    
    if imp_sport_cols and sat_sport_cols:
        sport_names = [c.replace('Penting_Olahraga_', '') for c in imp_sport_cols]
        imp_sport_means, sat_sport_means = df_filtered[imp_sport_cols].mean().values, df_filtered[sat_sport_cols].mean().values
        df_ipa_sport = pd.DataFrame({'Fasilitas': sport_names, 'Kepentingan': imp_sport_means, 'Kepuasan': sat_sport_means})
        mean_imp_sport, mean_sat_sport = df_ipa_sport['Kepentingan'].mean(), df_ipa_sport['Kepuasan'].mean()
        
        fig_ipa_sport = px.scatter(df_ipa_sport, x='Kepuasan', y='Kepentingan', text='Fasilitas', hover_data=['Fasilitas'])
        fig_ipa_sport.update_traces(textposition='top center', marker=dict(size=12, color='#10B981', line=dict(width=1, color='White')))
        fig_ipa_sport.add_vline(x=mean_sat_sport, line_dash="dash", line_color="#EF4444", opacity=0.7)
        fig_ipa_sport.add_hline(y=mean_imp_sport, line_dash="dash", line_color="#EF4444", opacity=0.7)
        fig_ipa_sport.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_ipa_sport, use_container_width=True)
        st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        if 'Penerimaan_Kawasan_Syariah' in df_filtered.columns:
            syariah_c = df_filtered['Penerimaan_Kawasan_Syariah'].value_counts().reset_index()
            syariah_c.columns = ['Respons', 'Jumlah']
            fig_syariah = px.pie(syariah_c, names='Respons', values='Jumlah', title="<b>Penerimaan Konsep Syariah</b>", hole=0.5, color_discrete_sequence=px.colors.qualitative.Prism)
            fig_syariah.update_layout(title_x=0.5, height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                      margin=dict(t=50, b=100, l=10, r=10),
                                      legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5))
            st.plotly_chart(fig_syariah, use_container_width=True)
    with col_s2:
        if 'Metode_Bayar_Olahraga' in df_filtered.columns:
            bayar_c = df_filtered['Metode_Bayar_Olahraga'].value_counts().reset_index()
            bayar_c.columns = ['Metode', 'Jumlah']
            fig_bayar = px.pie(bayar_c, names='Metode', values='Jumlah', title="<b>Metode Pembayaran Olahraga</b>", hole=0.5, color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_bayar.update_layout(title_x=0.5, height=450, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                    margin=dict(t=50, b=100, l=10, r=10),
                                    legend=dict(orientation="h", yanchor="top", y=-0.25, xanchor="center", x=0.5))
            st.plotly_chart(fig_bayar, use_container_width=True)
