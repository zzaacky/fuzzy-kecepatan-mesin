import re
import streamlit as st
import streamlit.components.v1 as components
from fuzzy_mesin import hitung_kecepatan_lengkap

st.set_page_config(page_title="Prediksi Kecepatan Mesin", page_icon="⚙️", layout="centered")

for k, v in [('suhu', 0.0), ('cahaya', 0.0), ('teks_suhu', "0.0 °C"), ('teks_cahaya', "0.0 Cd")]:
    if k not in st.session_state: st.session_state[k] = v

def update_dari_teks_suhu():
    angka = re.findall(r"[-+]?\d*\.\d+|\d+", st.session_state.teks_suhu)
    if angka:
        val = round(max(0.0, min(50.0, float(angka[0]))), 1)
        st.session_state.suhu, st.session_state.bridge_s = val, str(val)
    st.session_state.teks_suhu = f"{st.session_state.suhu:.1f} °C"

def update_dari_teks_cahaya():
    angka = re.findall(r"[-+]?\d*\.\d+|\d+", st.session_state.teks_cahaya)
    if angka:
        val = round(max(0.0, min(100.0, float(angka[0]))), 1)
        st.session_state.cahaya, st.session_state.bridge_c = val, str(val)
    st.session_state.teks_cahaya = f"{st.session_state.cahaya:.1f} Cd"

def sync_bridge_s():
    try:
        val = round(max(0.0, min(50.0, float(st.session_state.bridge_s))), 1)
        st.session_state.suhu, st.session_state.teks_suhu = val, f"{val:.1f} °C"
    except: pass

def sync_bridge_c():
    try:
        val = round(max(0.0, min(100.0, float(st.session_state.bridge_c))), 1)
        st.session_state.cahaya, st.session_state.teks_cahaya = val, f"{val:.1f} Cd"
    except: pass

LT, GT = chr(60), chr(62)
def tag(nama, isi="", atribut=""):
    sp = f" {atribut}" if atribut else ""
    return f"{LT}{nama}{sp}{GT}{isi}{LT}/{nama}{GT}"

css_isi = """
    header[data-testid="stHeader"], #MainMenu, footer { display: none !important; visibility: hidden !important; }
    .stApp { background-color: #DD5400; color: white; min-height: 100vh; display: flex; flex-direction: column; justify-content: center; }
    .block-container { padding: clamp(0.6rem, 2vw, 1.2rem) clamp(0.75rem, 3vw, 1.5rem) !important; max-width: 780px !important; width: 100% !important; }
    .judul-utama { text-align: center; font-size: clamp(17px, 3vw, 23px); font-weight: bold; color: white; margin-bottom: clamp(10px, 2vw, 16px); line-height: 1.3; }
    div[data-testid="stTextInput"]:has(input[aria-label="bridge_s"]), div[data-testid="stTextInput"]:has(input[aria-label="bridge_c"]) { position: absolute !important; left: -9999px !important; height: 0 !important; overflow: hidden !important; }
    div[data-testid="stVerticalBlockBorderWrapper"] { background-color: #1E1E1E !important; border: 1.5px solid #4A4A4A !important; border-radius: 8px !important; padding: clamp(12px, 2.5vw, 16px) clamp(14px, 3vw, 20px) !important; margin-top: 10px !important; box-shadow: 0 6px 16px rgba(0,0,0,0.3); width: 100% !important; }
    div[data-testid="stVerticalBlockBorderWrapper"] > div { background-color: #1E1E1E !important; }
    .panel-title { font-size: 13.5px; font-weight: bold; color: #E0E0E0; border-bottom: 1px solid #383838; padding-bottom: 6px; margin-bottom: 12px; }
    div[data-testid="stTextInput"] { margin-bottom: 0px !important; }
    div[data-testid="stTextInput"] label { color: #F0F0F0 !important; font-size: 12.5px !important; justify-content: center !important; width: 100% !important; text-align: center !important; }
    div[data-testid="stTextInput"] input, div[data-testid="stTextInput"] input:disabled { background-color: #2B2B2B !important; color: white !important; -webkit-text-fill-color: white !important; opacity: 1 !important; text-align: center !important; border: 1px solid #666666 !important; border-radius: 4px !important; font-size: 14px !important; height: 36px !important; padding: 0 8px !important; width: 100% !important; }
    .kategori-kuning { color: #FFFF00; font-weight: bold; text-align: center; font-size: 13.5px; margin-top: 6px; margin-bottom: 6px; }
    .watermark { text-align: right; font-weight: bold; font-size: 12px; color: #CCCCCC; margin-top: 8px; }
"""
st.markdown(tag("style", css_isi), unsafe_allow_html=True)
st.markdown(tag("div", "Prediksi Kecepatan Mesin Berdasarkan Sensor Suhu dan Cahaya", 'class="judul-utama"'), unsafe_allow_html=True)

def render_sensor_unit(judul_sensor, aria_label, min_val, max_val, current_val, daftar_label):
    items_html = "".join(tag("div", tag("span", f"{t} {tag('b', a)}".strip()) + tag("span", "", 'class="tick"'), 'class="r-item"') for t, a in daftar_label)
    sl_css = (
        "*{box-sizing:border-box;font-family:sans-serif;}"
        "html,body{width:100%;height:212px;margin:0;padding:0;background:transparent;display:flex;flex-direction:column;align-items:center;justify-content:center;overflow:hidden;user-select:none;touch-action:none;}"
        ".hdr,.unit{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;}"
        ".hdr{margin-bottom:8px;}.hdr-sp-l,.ruler,.hdr-sp-r,.sp-r{width:85px;}.hdr-title{width:46px;text-align:center;font-size:15.5px;font-weight:bold;color:#FFF;white-space:nowrap;display:flex;justify-content:center;}"
        ".ruler{height:158px;display:flex;flex-direction:column;justify-content:space-between;text-align:right;font-size:12px;color:#FFF;padding-right:6px;border-right:2px solid rgba(255,255,255,0.95);white-space:nowrap;}"
        ".r-item{line-height:1;display:flex;align-items:center;justify-content:flex-end;gap:6px;}.tick{display:inline-block;width:8px;height:2px;background:#FFF;}"
        ".wadah{width:46px;height:174px;background:#1E1E1E;border:1.5px solid #444;border-radius:6px;display:flex;justify-content:center;align-items:center;box-shadow:0 3px 8px rgba(0,0,0,0.35);}"
        "input[type=range]{-webkit-appearance:none;appearance:none;width:158px;height:8px;background:#4A2200;border-radius:4px;outline:none;transform:rotate(-90deg);cursor:pointer;margin:0;}"
        "input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;appearance:none;width:18px;height:18px;border-radius:50%;background:#FFE600;border:2.5px solid #FFF;box-shadow:0 2px 5px rgba(0,0,0,0.7);cursor:grab;}"
    )
    sl_js = (
        f"const sl=document.getElementById('sl'),minV={min_val},maxV={max_val};"
        "function upd(){const p=((sl.value-minV)/(maxV-minV))*100;sl.style.background='linear-gradient(to right,#FFE600 0%,#FFE600 '+p+'%,#4A2200 '+p+'%,#4A2200 100%)';}"
        "upd();sl.addEventListener('input',upd);"
        f"sl.addEventListener('change',function(){{const inp=window.parent.document.querySelector('input[aria-label=\"{aria_label}\"]');"
        "if(inp){Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype,'value').set.call(inp,parseFloat(sl.value).toFixed(1));"
        "inp.dispatchEvent(new Event('input',{bubbles:true}));inp.dispatchEvent(new Event('change',{bubbles:true}));"
        "inp.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true}));}});"
    )
    hdr_html = tag("div", tag("div", "", 'class="hdr-sp-l"') + tag("div", judul_sensor, 'class="hdr-title"') + tag("div", "", 'class="hdr-sp-r"'), 'class="hdr"')
    inp_tag = f'{LT}input type="range" id="sl" min="{min_val}" max="{max_val}" step="0.1" value="{current_val}"{GT}'
    unit_html = tag("div", tag("div", items_html, 'class="ruler"') + tag("div", inp_tag, 'class="wadah"') + tag("div", "", 'class="sp-r"'), 'class="unit"')
    components.html(tag("html", tag("head", tag("style", sl_css)) + tag("body", hdr_html + unit_html + tag("script", sl_js))), height=212)

st.text_input("bridge_s", value=str(st.session_state.suhu), key="bridge_s", on_change=sync_bridge_s, label_visibility="collapsed")
st.text_input("bridge_c", value=str(st.session_state.cahaya), key="bridge_c", on_change=sync_bridge_c, label_visibility="collapsed")

col_suhu, col_cahaya = st.columns(2)
with col_suhu: render_sensor_unit("Suhu", "bridge_s", 0.0, 50.0, st.session_state.suhu, [("panas", "50"), ("hangat", "40"), ("normal", "30"), ("sejuk", "20"), ("dingin", "10"), ("suhu", "0")])
with col_cahaya: render_sensor_unit("Cahaya", "bridge_c", 0.0, 100.0, st.session_state.cahaya, [("terang", "100"), ("", "80"), ("normal", "60"), ("", "40"), ("gelap", "20"), ("cahaya", "0")])

data_suhu, data_cahaya = st.session_state.suhu, st.session_state.cahaya
kece, _, _, _ = hitung_kecepatan_lengkap(data_suhu, data_cahaya)
kondisi_suhu = 'Dingin' if data_suhu <= 15 else 'Sejuk' if data_suhu <= 25 else 'Normal' if data_suhu <= 30 else 'Hangat' if data_suhu <= 40 else 'Panas'
kondisi_cahaya = 'Gelap' if data_cahaya <= 35 else 'Normal' if data_cahaya <= 85 else 'Terang'
kondisi_mesin = 'Lambat' if kece <= 15 else 'Sedang' if kece <= 21 else 'Cepat'

with st.container(border=True):
    st.markdown(tag("div", "Fuzzy Logic", 'class="panel-title"'), unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        st.text_input("Jika suhu", key="teks_suhu", on_change=update_dari_teks_suhu)
        st.markdown(tag("div", kondisi_suhu, 'class="kategori-kuning"'), unsafe_allow_html=True)
    with c2:
        st.text_input("dan intensitas cahaya", key="teks_cahaya", on_change=update_dari_teks_cahaya)
        st.markdown(tag("div", kondisi_cahaya, 'class="kategori-kuning"'), unsafe_allow_html=True)
    with c3:
        st.text_input("maka kecepatan mesin", value=f"{kece:.2f} m/s", disabled=True)
        st.markdown(tag("div", kondisi_mesin, 'class="kategori-kuning"'), unsafe_allow_html=True)
        st.markdown(tag("div", "Dibuat oleh Zacky Haekal Fickry", 'class="watermark"'), unsafe_allow_html=True)
