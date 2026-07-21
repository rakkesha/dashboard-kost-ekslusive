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
st.markdown('<h1 class="title-text">Dashboard Riset Pasar', unsafe_allow_html=True)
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
tab1, tab2, tab3, tab4 = st.tabs(["👤 Profil Demografi", "🏢 Analisis Fasilitas (IPA)", "💰 Sensitivitas Harga (PSM)", "⚽ Sport & Komunitas"])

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
# --- TAB 2: ANALISIS FASILITAS (IPA QUADRANT) ---
# ==========================================
with tab2:
    st.markdown("### Importance-Performance Analysis (IPA)")
    st.markdown("Pemetaan tingkat kepentingan dan kepuasan fasilitas dalam 4 kuadran prioritas.")
    
    imp_cols = [c for c in df_filtered.columns if c.startswith('Penting_') and not c.startswith('Penting_Olahraga')]
    sat_cols = [c for c in df_filtered.columns if c.startswith('Puas_') and not c.startswith('Puas_Olahraga')]
    
    fasilitas_names = [c.replace('Penting_', '') for c in imp_cols]
    
    imp_means = df_filtered[imp_cols].mean().values
    sat_means = df_filtered[sat_cols].mean().values
    
    df_ipa = pd.DataFrame({
        'Fasilitas': fasilitas_names,
        'Kepentingan': imp_means,
        'Kepuasan': sat_means
    })
    
    # Hitung batas kuadran (rata-rata dari seluruh kepuasan dan kepentingan)
    mean_imp = df_ipa['Kepentingan'].mean()
    mean_sat = df_ipa['Kepuasan'].mean()
    
    # Buat Scatter Plot
    fig_ipa = px.scatter(df_ipa, x='Kepuasan', y='Kepentingan', text='Fasilitas', hover_data=['Fasilitas'])
    
    fig_ipa.update_traces(
        textposition='top center', 
        marker=dict(size=12, color='#60A5FA', line=dict(width=1, color='White'))
    )
    
    # Tambahkan Garis Silang Kuadran
    fig_ipa.add_vline(x=mean_sat, line_dash="dash", line_color="#EF4444", opacity=0.7)
    fig_ipa.add_hline(y=mean_imp, line_dash="dash", line_color="#EF4444", opacity=0.7)
    
    # Tambahkan Label 4 Kuadran di Sudut Canvas
    fig_ipa.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, text="<b>Kuadran I (Prioritas Utama)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa.add_annotation(xref="paper", yref="paper", x=0.99, y=0.99, text="<b>Kuadran II (Pertahankan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa.add_annotation(xref="paper", yref="paper", x=0.01, y=0.01, text="<b>Kuadran III (Prioritas Rendah)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa.add_annotation(xref="paper", yref="paper", x=0.99, y=0.01, text="<b>Kuadran IV (Berlebihan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    
    fig_ipa.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                          xaxis_title="Performa Saat Ini (X)", yaxis_title="Tingkat Kepentingan (Y)")
    
    st.plotly_chart(fig_ipa, use_container_width=True)

    # (Opsional) Tetap pertahankan dropdown distribusi untuk client yang mau nge-drill down datanya
    with st.expander("Klik untuk melihat Detail Distribusi per Fasilitas"):
        pilihan_fasilitas = st.selectbox("Pilih Fasilitas:", options=fasilitas_names)
        col_penting, col_puas = f"Penting_{pilihan_fasilitas}", f"Puas_{pilihan_fasilitas}"
        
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


# ==========================================
# --- TAB 3: SENSITIVITAS HARGA (VAN WESTENDORP PSM) ---
# ==========================================
with tab3:
    st.markdown("### Van Westendorp - Price Sensitivity Meter (PSM)")
    st.markdown("Menganalisis persepsi harga responden untuk menemukan rentang harga sewa optimal.")
    
    df_price = df_filtered[['Harga_Terlalu_Murah', 'Harga_Murah_Wajar', 'Harga_Mulai_Mahal', 'Harga_Terlalu_Mahal']].dropna()
    
    # Ambil semua titik harga unik dan urutkan
    all_prices = pd.concat([df_price[c] for c in df_price.columns]).unique()
    all_prices.sort()
    
    # Logika Van Westendorp (Kumulatif Persentase)
    tc_pct = [(df_price['Harga_Terlalu_Murah'] >= p).mean() * 100 for p in all_prices]
    c_pct = [(df_price['Harga_Murah_Wajar'] >= p).mean() * 100 for p in all_prices]
    e_pct = [(df_price['Harga_Mulai_Mahal'] <= p).mean() * 100 for p in all_prices]
    te_pct = [(df_price['Harga_Terlalu_Mahal'] <= p).mean() * 100 for p in all_prices]
    
    df_vw = pd.DataFrame({
        'Harga': all_prices,
        'Terlalu Murah': tc_pct,
        'Murah': c_pct,
        'Mahal': e_pct,
        'Terlalu Mahal': te_pct
    })
    
    # Fungsi mencari titik potong otomatis (Intersection point)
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

    opp_x, opp_y = get_intersect(all_prices, tc_pct, te_pct)   # Optimal Price Point
    pmc_x, pmc_y = get_intersect(all_prices, tc_pct, e_pct)    # Lower Threshold
    pme_x, pme_y = get_intersect(all_prices, c_pct, te_pct)    # Upper Threshold
    
    # Format tabel panjang untuk Plotly
    df_vw_melt = df_vw.melt(id_vars='Harga', var_name='Kategori', value_name='Persentase (%)')
    
    # Plotting Garis Kurva
    fig_vw = px.line(df_vw_melt, x='Harga', y='Persentase (%)', color='Kategori',
                     color_discrete_map={
                         'Terlalu Murah': '#10B981', # Hijau
                         'Murah': '#3B82F6',         # Biru
                         'Mahal': '#F59E0B',         # Kuning
                         'Terlalu Mahal': '#EF4444'  # Merah
                     })
                     
    fig_vw.update_traces(line=dict(width=3))
    
    # Tambahkan tanda titik temu jika berhasil dihitung
    if opp_x and pmc_x and pme_x:
        fig_vw.add_trace(go.Scatter(x=[opp_x], y=[opp_y], mode='markers+text', 
                                    marker=dict(size=12, color='white', line=dict(width=2, color='black')),
                                    text=[f'Optimal Price Point<br>Rp {opp_x:,.0f}'], textposition='top center', showlegend=False))
                                    
        fig_vw.add_trace(go.Scatter(x=[pmc_x], y=[pmc_y], mode='markers+text', 
                                    marker=dict(size=12, color='white', line=dict(width=2, color='black')),
                                    text=[f'Lower Threshold<br>Rp {pmc_x:,.0f}'], textposition='bottom left', showlegend=False))
                                    
        fig_vw.add_trace(go.Scatter(x=[pme_x], y=[pme_y], mode='markers+text', 
                                    marker=dict(size=12, color='white', line=dict(width=2, color='black')),
                                    text=[f'Upper Threshold<br>Rp {pme_x:,.0f}'], textposition='top right', showlegend=False))
    
    fig_vw.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                         xaxis_tickformat="Rp", yaxis_title="Kumulatif Responden (%)",
                         legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5))
    
    st.plotly_chart(fig_vw, use_container_width=True)


# ==========================================
# --- TAB 4: SPORT & KOMUNITAS ---
# ==========================================
with tab4:
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
    
    # --- MULAI REVISI IPA SPORT CENTER ---
    st.markdown("### Importance-Performance Analysis (IPA) - Fasilitas Olahraga")
    st.markdown("Pemetaan tingkat kepentingan dan performa fasilitas olahraga dalam 4 kuadran prioritas.")
    
    imp_sport_cols = [c for c in df_filtered.columns if c.startswith('Penting_Olahraga_')]
    sat_sport_cols = [c for c in df_filtered.columns if c.startswith('Performa_Olahraga_')]
    
    sport_names = [c.replace('Penting_Olahraga_', '') for c in imp_sport_cols]
    
    imp_sport_means = df_filtered[imp_sport_cols].mean().values
    sat_sport_means = df_filtered[sat_sport_cols].mean().values
    
    df_ipa_sport = pd.DataFrame({
        'Fasilitas': sport_names,
        'Kepentingan': imp_sport_means,
        'Kepuasan': sat_sport_means
    })
    
    # Hitung batas kuadran (rata-rata)
    mean_imp_sport = df_ipa_sport['Kepentingan'].mean()
    mean_sat_sport = df_ipa_sport['Kepuasan'].mean()
    
    # Buat Scatter Plot IPA Sport
    fig_ipa_sport = px.scatter(df_ipa_sport, x='Kepuasan', y='Kepentingan', text='Fasilitas', hover_data=['Fasilitas'])
    
    fig_ipa_sport.update_traces(
        textposition='top center', 
        marker=dict(size=12, color='#10B981', line=dict(width=1, color='White')) # Pakai warna hijau biar beda dari Tab 2
    )
    
    # Tambahkan Garis Silang Kuadran
    fig_ipa_sport.add_vline(x=mean_sat_sport, line_dash="dash", line_color="#EF4444", opacity=0.7)
    fig_ipa_sport.add_hline(y=mean_imp_sport, line_dash="dash", line_color="#EF4444", opacity=0.7)
    
    # Tambahkan Label Kuadran
    fig_ipa_sport.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, text="<b>Kuadran I (Prioritas Utama)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa_sport.add_annotation(xref="paper", yref="paper", x=0.99, y=0.99, text="<b>Kuadran II (Pertahankan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa_sport.add_annotation(xref="paper", yref="paper", x=0.01, y=0.01, text="<b>Kuadran III (Prioritas Rendah)</b>", showarrow=False, align="left", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    fig_ipa_sport.add_annotation(xref="paper", yref="paper", x=0.99, y=0.01, text="<b>Kuadran IV (Berlebihan)</b>", showarrow=False, align="right", bgcolor="rgba(0,0,0,0.4)", font=dict(color="white"))
    
    fig_ipa_sport.update_layout(height=600, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", 
                                xaxis_title="Performa Saat Ini (X)", yaxis_title="Tingkat Kepentingan (Y)")
    
    st.plotly_chart(fig_ipa_sport, use_container_width=True)

    # Tetap sediakan drill-down bar chart di dalam expander biar rapi
    with st.expander("Klik untuk melihat Detail Distribusi per Fasilitas Olahraga"):
        pilihan_olahraga = st.selectbox("Pilih Fasilitas Olahraga:", options=sport_names)
        
        col_sport_penting = f"Penting_Olahraga_{pilihan_olahraga}"
        col_sport_puas = f"Performa_Olahraga_{pilihan_olahraga}"
        
        dist_sport_penting = df_filtered[col_sport_penting].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
        dist_sport_penting.columns = ['Skor', 'Jumlah Responden']
        
        dist_sport_puas = df_filtered[col_sport_puas].value_counts().reindex([1, 2, 3, 4]).fillna(0).reset_index()
        dist_sport_puas.columns = ['Skor', 'Jumlah Responden']
        
        col_sp1, col_sp2 = st.columns(2)
        with col_sp1:
            fig_sp_penting = px.bar(dist_sport_penting, x='Skor', y='Jumlah Responden', text='Jumlah Responden', title=f"Distribusi Kepentingan: {pilihan_olahraga}", color_discrete_sequence=['#2DD4BF'])
            fig_sp_penting.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_sp_penting, use_container_width=True)
        with col_sp2:
            fig_sp_puas = px.bar(dist_sport_puas, x='Skor', y='Jumlah Responden', text='Jumlah Responden', title=f"Distribusi Performa: {pilihan_olahraga}", color_discrete_sequence=['#F59E0B'])
            fig_sp_puas.update_layout(xaxis=dict(tickmode='linear', tick0=1, dtick=1), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_sp_puas, use_container_width=True)
            
    st.markdown("<hr style='border-color: #334155;'>", unsafe_allow_html=True)
