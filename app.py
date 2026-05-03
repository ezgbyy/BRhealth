import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime

# --- BRHEALTH: ÇOKLU KULLANICI & GÖK MAVİSİ TASARIM ---
st.set_page_config(page_title="BRHealth | Smart Health OS", page_icon="💎", layout="wide")

# Gök Mavisi Tema ve Mobil Uygulama Görünümü
st.markdown("""
    <style>
    .main { background-color: #f0f9ff; color: #1e293b; }
    .metric-card {
        background-color: #ffffff;
        padding: 20px;
        border-radius: 15px;
        border-left: 5px solid #87CEEB;
        box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        margin-bottom: 15px;
    }
    h1, h2, h3 { color: #0369a1 !important; }
    .stButton>button {
        background: linear-gradient(135deg, #87CEEB 0%, #00BFFF 100%);
        color: white;
        border: none;
        padding: 12px 24px;
        border-radius: 12px;
        font-weight: 600;
        width: 100%;
    }
    </style>
    """, unsafe_allow_html=True)

# --- ÇOKLU KULLANICI DESTEĞİ (SESSION STATE) ---
# Bu kısım her kullanıcının verisinin kendi cihazında kalmasını sağlar
if 'user_data' not in st.session_state:
    st.session_state.user_data = {
        'meals': [],
        'water': 2.0,
        'steps': 0,
        'sport': 0
    }

# --- FONKSİYONLAR ---
def get_food_data(query):
    url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={query}&search_simple=1&action=process&json=1"
    try:
        r = requests.get(url).json()
        return [{"ad": x.get('product_name', 'Bilinmeyen'), 
                 "kcal_100g": x.get('nutriments', {}).get('energy-kcal_100g', 0)} 
                for x in r.get('products', []) if x.get('nutriments', {}).get('energy-kcal_100g')]
    except: return []

def bmr_hesapla(kilo, boy, yas, cinsiyet):
    if cinsiyet == "Erkek": return (10 * kilo) + (6.25 * boy) - (5 * yas) + 5
    return (10 * kilo) + (6.25 * boy) - (5 * yas) - 161

# --- ARAYÜZ ---
st.title("💎 BRHealth")
st.caption("Kişisel Sağlık ve Performans Paneli (Çoklu Kullanıcı Desteği)")

with st.sidebar:
    st.header("👤 Profil Ayarların")
    name = st.text_input("Adın", "Misafir")
    gender = st.selectbox("Cinsiyet", ["Kadın", "Erkek"])
    age = st.number_input("Yaş", 18, 100, 25)
    height = st.number_input("Boy (cm)", 100, 250, 170)
    weight = st.number_input("Kilo (kg)", 30.0, 250.0, 70.0)
    
    bmr = bmr_hesapla(weight, height, age, gender)
    st.markdown(f"<div class='metric-card'><small>Senin BMR Değerin</small><br><b style='font-size:20px;'>{int(bmr)} kcal</b></div>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["📝 Günlük Giriş", "📈 Analiz"])

with tab1:
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🍏 Ne Yedin?")
        search = st.text_input("Besin Ara...", key="food_search")
        if search:
            res = get_food_data(search)
            if res:
                selected = st.selectbox("Ürünü Seç", res, format_func=lambda x: f"{x['ad']} ({x['kcal_100g']} kcal/100g)")
                gram = st.number_input("Kaç Gram?", 1.0, 2000.0, 100.0)
                cal = (selected['kcal_100g'] / 100) * gram
                if st.button("Öğünü Ekle"):
                    st.session_state.user_data['meals'].append({"ad": selected['ad'], "kcal": cal})
                    st.success(f"{selected['ad']} eklendi!")
        
        st.divider()
        st.subheader("🏃 Hareket")
        st.session_state.user_data['steps'] = st.number_input("Adım Sayısı", 0, 50000, st.session_state.user_data['steps'])
        st.session_state.user_data['sport'] = st.number_input("Spor Kalorisi", 0, 5000, st.session_state.user_data['sport'])

    with col2:
        st.subheader("💧 Su")
        st.session_state.user_data['water'] = st.slider("Litre", 0.0, 5.0, st.session_state.user_data['water'])
        
        st.divider()
        total_in = sum(item['kcal'] for item in st.session_state.user_data['meals'])
        total_out = bmr + (st.session_state.user_data['steps'] * 0.04) + st.session_state.user_data['sport']
        balance = total_in - total_out
        
        st.metric("Alınan", f"{int(total_in)} kcal")
        st.metric("Harcanan", f"{int(total_out)} kcal")
        st.metric("Net", f"{int(balance)} kcal", delta=int(balance), delta_color="inverse")

with tab2:
    if st.session_state.user_data['meals']:
        df = pd.DataFrame(st.session_state.user_data['meals'])
        fig = px.pie(df, values='kcal', names='ad', title="Öğün Dağılımı", color_discrete_sequence=px.colors.sequential.Skyblue)
        st.plotly_chart(fig)
    else:
        st.info("Henüz veri girilmedi.")