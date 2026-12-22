import streamlit as st
import pandas as pd
import re
from datetime import datetime, date, timedelta
import calendar
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ==========================================
# 0. Page Config
# ==========================================
st.set_page_config(page_title="Callie DE - SEO Dashboard", page_icon="🇩🇪", layout="wide")

# ================= 登录验证 =================
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    st.markdown("### 🔐 Callie DE 登录")
    col1, col2 = st.columns([1, 2])
    with col1:
        u = st.text_input("用户名")
        p = st.text_input("密码", type="password")
        if st.button("登录"):
            if u == "Callie" and p == "calliede2026":
                st.session_state["logged_in"] = True
                st.rerun()
            else:
                st.error("用户名或密码错误")
    st.stop()
# ============================================

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');
    
    html, body, [class*="css"] { font-family: 'Poppins', 'Segoe UI', sans-serif !important; color: #2D235C !important; }
    [data-testid="stAppViewContainer"], .stApp { background-color: #F1F5F9 !important; }
    [data-testid="stHeader"] { background-color: transparent !important; }

    .soft-card {
        background-color: #ffffff; border: 1px solid #E2E8F0; border-radius: 28px; padding: 30px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.08), 0 4px 10px -2px rgba(15, 23, 42, 0.04);
        margin-bottom: 24px; transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .soft-card:hover { transform: translateY(-4px); box-shadow: 0 20px 40px -10px rgba(15, 23, 42, 0.12), 0 10px 15px -5px rgba(15, 23, 42, 0.08); }
    
    .welcome-banner {
        background: linear-gradient(135deg, #1A1A24 0%, #9B1B30 65%, #D4AF37 100%); 
        border-radius: 28px; padding: 32px 40px; color: white; margin-bottom: 30px; 
        box-shadow: 0 16px 32px -10px rgba(155, 27, 48, 0.4); position: relative; overflow: hidden;
    }
    .welcome-banner h1 { color: white !important; font-size: 36px; font-weight: 800; margin: 0 0 8px 0; display: flex; align-items: center; }
    .welcome-banner p { color: rgba(255,255,255,0.9) !important; font-size: 16px; margin: 0; }
    
    .progress-track { background-color: #F0F1F6; border-radius: 999px; height: 18px; width: 100%; position: relative; }
    .progress-fill-red { background: linear-gradient(90deg, #FF8491 0%, #FF6475 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(255, 100, 117, 0.6); }
    .progress-fill-blue { background: linear-gradient(90deg, #6BE1F0 0%, #42D2E6 100%); height: 100%; border-radius: 999px; transition: width 0.8s ease; box-shadow: 0 6px 16px -4px rgba(66, 210, 230, 0.6); }
    .rocket-icon { position: absolute; right: -12px; top: -6px; font-size: 22px; filter: drop-shadow(0 4px 6px rgba(0,0,0,0.15)); }
    
    .icon-square { display: inline-flex; align-items: center; justify-content: center; width: 48px; height: 48px; border-radius: 16px; margin-right: 16px; font-size: 22px; }
    .icon-small { width: 36px; height: 36px; border-radius: 12px; margin-right: 12px; font-size: 16px; }
    
    .bg-red { background-color: #FFF0F2; color: #FF6475; }
    .bg-blue { background-color: #E8F9FB; color: #42D2E6; }
    .bg-purple { background-color: #F1F0F7; color: #2D235C; }
    .bg-orange { background-color: #FFF6E5; color: #FFB000; }
    .bg-gray { background-color: #F6F8FA; color: #8E8CA7; }
    
    .flex-center { display: flex; align-items: center; }

    div[data-testid="stButton"] button { background-color: #ffffff; border: 2px solid #F0F1F6; border-radius: 20px; color: #2D235C; font-weight: 600; padding: 6px 24px; box-shadow: 0 4px 10px rgba(45, 35, 92, 0.03); transition: all 0.3s ease; }
    div[data-testid="stButton"] button:hover { transform: scale(1.03); background-color: #2D235C; border-color: #2D235C; box-shadow: 0 10px 20px -6px rgba(45, 35, 92, 0.4); color: #ffffff; }
    
    .text-main { color: #2D235C !important; }
    .text-muted { color: #8E8CA7 !important; }
    
    .funnel-item { flex: 1; border-right: 2px solid #F0F1F6; padding-left: 20px; }
    .funnel-item:last-child { border-right: none; }
    .funnel-title { color: #8E8CA7; font-size: 13px; font-weight:500; margin: 0 0 8px 0; display: flex; align-items: center; }
    .funnel-dot { font-size: 10px; margin-right: 8px; }
    .funnel-value { color: #2D235C; font-size: 32px; font-weight: 700; margin: 0; }
    
    .inner-box { padding: 20px 24px; border-radius: 20px; flex: 1; margin-right: 16px; }
    .inner-box:last-child { margin-right: 0; }
    .box-deep { background-color: #2D235C; border: none; color: white;}
    .box-light { background-color: #ffffff; border: 2px solid #F0F1F6; }
    .box-label { font-size: 13px; margin: 0 0 12px 0; display: flex; align-items: center; font-weight:500;}
    .box-value-dark { font-size: 30px; font-weight: 700; color: #2D235C; margin: 0; }
    .box-value-white { font-size: 30px; font-weight: 700; color: #ffffff; margin: 0; }
    .compare-date-str { font-size: 12px; color: #8E8CA7; font-weight: normal; margin-left: 8px; }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 1. Data Loader & Smart Matching
# ==========================================
def parse_date_safe(val):
    if pd.isna(val):
        return None
    s = str(val).strip()
    if not s or s.lower() == 'nan' or s.isdigit():
        return None
    s_norm = re.sub(r'[年月]', '/', s).replace('日', '').replace('.', '/').strip()
    try:
        dt = pd.to_datetime(s_norm, errors='raise')
        if 2020 <= dt.year <= 2035:
            return dt.date()
    except Exception:
        return None
    return None

def count_dates_in_row(row_vals):
    non_empty = [v for v in row_vals[1:] if pd.notna(v) and str(v).strip() != '']
    if not non_empty:
        return 0
    step = max(1, len(non_empty) // 60)
    cnt = 0
    for v in non_empty[::step]:
        if parse_date_safe(v) is not None:
            cnt += 1
            if cnt >= 5:
                return cnt
    return cnt

@st.cache_data(ttl=300)
def load_and_clean_data():
    csv_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vT4KTuYQtC6xsRIwgWLDK9aJUhqmKDmUg4XmMxbsKadyj4QSRM9GNvDjyYz7z8vzKj8nohA7a8ukiLz/pub?gid=0&single=true&output=csv"
    bust_url = f"{csv_url}&_t={int(datetime.now().timestamp())}"
    
    df_raw = pd.read_csv(bust_url, header=None)

    col0_raw = df_raw.iloc[:, 0].fillna('').astype(str).str.strip()
    col0_norm = col0_raw.apply(lambda s: re.sub(r'[\s\u3000\-_.·/（）()【】\[\]]+', '', '' if pd.isna(s) else str(s)).lower())

    # 扫描全表找到所有日期表头行
    date_rows = [r for r in range(len(df_raw)) if count_dates_in_row(df_raw.iloc[r]) >= 5]

    # 策略 1：按站点名宽松匹配 Callie DE
    de_matches = col0_norm[
        col0_norm.str.contains('calliede', na=False)
        | col0_norm.str.contains('德语', na=False)
        | col0_norm.str.contains('德国', na=False)
        | col0_norm.isin(['de', 'de站'])
    ].index.tolist()

    end_idx = len(df_raw)
    if de_matches:
        start_idx = de_matches[0]
        if start_idx in date_rows:
            header_idx = start_idx
            data_start = start_idx + 1
        elif (start_idx + 1) in date_rows:
            header_idx = start_idx + 1
            data_start = start_idx + 2
        elif (start_idx - 1) in date_rows:
            header_idx = start_idx - 1
            data_start = start_idx + 1
        else:
            above = [r for r in date_rows if r < start_idx]
            header_idx = above[-1] if above else (date_rows[0] if date_rows else 0)
            data_start = start_idx + 1

        for r in range(data_start, len(df_raw)):
            v = col0_norm.iloc[r]
            is_other_site = (v.startswith('callie') and 'calliede' not in v) or v in ['fr', 'es', 'it', 'uk', 'us', 'se', 'fi', 'nl', 'jp']
            if is_other_site or (r in date_rows and r > data_start):
                end_idx = r
                break
    elif len(date_rows) >= 2:
        # 策略 2：第 2 个日期表头区块（FR=0, DE=1, ES=2）
        header_idx = date_rows[1]
        data_start = header_idx + 1
        end_idx = date_rows[2] if len(date_rows) >= 3 else len(df_raw)
    else:
        # 策略 3：按第 2 个 'ga4seo销售额' / 'seo流量' 定位 DE 区块，并用全表日期行作表头
        metric_hits = col0_norm[col0_norm.str.contains('ga4seo销售额', na=False)].index.tolist()
        if len(metric_hits) < 2:
            metric_hits = col0_norm[col0_norm == 'seo流量'].index.tolist()
        if len(metric_hits) >= 2:
            hit = metric_hits[1]
            header_idx = date_rows[0] if date_rows else 0
            data_start = max(header_idx + 1, hit - 2)
            end_idx = metric_hits[2] - 2 if len(metric_hits) >= 3 else min(len(df_raw), hit + 22)
        else:
            header_idx = date_rows[0] if date_rows else (21 if len(df_raw) > 21 else 0)
            data_start = 23 if len(df_raw) > 23 else 1
            end_idx = 40 if len(df_raw) >= 40 else len(df_raw)

    raw_columns = list(df_raw.iloc[header_idx])
    df_de = df_raw.iloc[data_start:end_idx].copy()
    
    clean_columns = []
    for i, col in enumerate(raw_columns):
        if i == 0: clean_columns.append("Metric")
        else:
            col_str = '' if pd.isna(col) else str(col).strip()
            if col_str == '' or col_str.lower() == 'nan': clean_columns.append(f"空列_{i}")
            elif col_str in clean_columns: clean_columns.append(f"{col_str}_重复_{i}")
            else: clean_columns.append(col_str)
                
    df_de.columns = clean_columns
    df_de.reset_index(drop=True, inplace=True)
    df_de['Metric'] = df_de['Metric'].fillna('').astype(str).str.strip()
    df_de['Metric_Norm'] = df_de['Metric'].str.replace(' ', '', regex=False).str.lower()
    df_de = df_de[(df_de['Metric'] != '') & (df_de['Metric'].str.lower() != 'nan')]
    cols_to_keep = [c for c in df_de.columns if "空列_" not in c]

    debug_info = {
        "shape": df_raw.shape,
        "date_rows": date_rows,
        "header_idx": header_idx,
        "data_start": data_start,
        "end_idx": end_idx,
        "col0_preview": [f"Row {i+1}: {col0_raw.iloc[i]}" for i in range(min(50, len(df_raw))) if col0_raw.iloc[i] and col0_raw.iloc[i].lower() != 'nan'],
        "header_preview": [str(x) for x in raw_columns[:10]]
    }
    return df_de[cols_to_keep], debug_info

@st.cache_data(ttl=300)
def load_gsc_data():
    gsc_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vSdRQFVxjh71cKOiUdcf-j5Ob2GQzc_1WidEtXXx1tdc9Qjz5bWgzJtSEDbMU86i_4ATkmNV8rPITg1/pub?gid=0&single=true&output=csv"
    bust_url = f"{gsc_url}&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(bust_url, header=None)
    
    row0 = df_raw.iloc[0].ffill()
    row1 = df_raw.iloc[1]
    
    new_cols = []
    for c, m in zip(row0, row1):
        c_str = '' if pd.isna(c) else str(c).strip()
        m_str = '' if pd.isna(m) else str(m).strip()
        if '日' in m_str or 'date' in m_str.lower() or c_str == '' or c_str.lower() == 'nan':
            new_cols.append(m_str)
        else:
            new_cols.append(f"{c_str}_{m_str}")
            
    df = df_raw.iloc[2:].copy()
    df.columns = new_cols
    
    date_col = None
    for col in df.columns:
        if '日' in str(col) or 'date' in str(col).lower():
            date_col = col
            break
            
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce').dt.date
        df = df.dropna(subset=[date_col]).sort_values(date_col)
    return df, date_col

@st.cache_data(ttl=300)
def load_ai_perf_data():
    ai_url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vRdK5Va7wCzGJ3ysGE8H3oeCWjjGEVLZud1Y31ghdO68zLgrOfkfwLnh3VU_lhZttlUziSG4f7ZRTLU/pub?output=csv"
    bust_url = f"{ai_url}&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(bust_url, header=None)
    
    row0 = df_raw.iloc[0].ffill()
    row1 = df_raw.iloc[1]
    
    new_cols = []
    for c, m in zip(row0, row1):
        c_str = '' if pd.isna(c) else str(c).strip()
        m_str = '' if pd.isna(m) else str(m).strip()
        if '日' in m_str or 'date' in m_str.lower() or c_str == '' or c_str.lower() == 'nan':
            new_cols.append(m_str)
        else:
            new_cols.append(f"{c_str}_{m_str}")
            
    df = df_raw.iloc[2:].copy()
    df.columns = new_cols
    
    date_col = None
    for col in df.columns:
        if '日' in str(col) or 'date' in str(col).lower():
            date_col = col
            break
            
    if date_col:
        df[date_col] = pd.to_datetime(df[date_col], errors='coerce').dt.date
        df = df.dropna(subset=[date_col]).sort_values(date_col)
    return df, date_col

@st.cache_data(ttl=300)
def load_geo_sales_data():
    geo_url = f"https://docs.google.com/spreadsheets/d/1taQD16KiTD5fqERfTo4EerlmfAUAdaXAZCUMMddRjJ8/export?format=csv&gid=0&_t={int(datetime.now().timestamp())}"
    df_raw = pd.read_csv(geo_url, header=None)
    df = df_raw.iloc[:, :2].copy()
    df.columns = ['Date', 'GEO_Sales']
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce').dt.date
    df = df.dropna(subset=['Date']).sort_values('Date')
    df['GEO_Sales'] = pd.to_numeric(
        df['GEO_Sales'].fillna('').astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).str.strip(),
        errors='coerce'
    ).fillna(0.0)
    return df

try:
    with st.spinner('🚀 同步 Callie DE 德语站最新数据...'):
        df_de, de_debug = load_and_clean_data()
        try: df_gsc, date_col_gsc = load_gsc_data()
        except Exception: df_gsc, date_col_gsc = pd.DataFrame(), None
        try: df_ai, date_col_ai = load_ai_perf_data()
        except Exception: df_ai, date_col_ai = pd.DataFrame(), None
        try: df_geo = load_geo_sales_data()
        except Exception: df_geo = pd.DataFrame(columns=['Date', 'GEO_Sales'])

        # ==========================================
        # ⭐ T-2 GA 数据延迟基准日 & T-1 GEO Superset 基准日
        # ==========================================
        real_today = datetime.now().date()
        data_date = real_today - timedelta(days=2)
        current_year, current_month = data_date.year, data_date.month

        geo_data_date = real_today - timedelta(days=1)
        geo_year, geo_month = geo_data_date.year, geo_data_date.month

        st.markdown(f"""
<div class="welcome-banner">
<h1><img src="https://flagcdn.com/w80/de.png" style="height: 36px; margin-right: 16px; border-radius: 4px; box-shadow: 0 2px 6px rgba(0,0,0,0.3);" alt="Germany Flag">Hallo, Callie DE Team!</h1>
<p>Germany (DE) SEO Global Dashboard • Data Date: {data_date.strftime('%Y-%m-%d')} (T-2 GA Delay)</p>
</div>
""", unsafe_allow_html=True)
        
        col_btn, col_target1, col_target2 = st.columns([1.5, 2, 2])
        with col_btn:
            if st.button("🔄 Sync Data (刷新底层缓存)"):
                load_and_clean_data.clear()
                load_gsc_data.clear()
                load_ai_perf_data.clear()
                load_geo_sales_data.clear()
                st.rerun()
                
        # --- 12月份目标设定 ---
        with col_target1: target_sales = st.number_input("🎯 DE Sales Target ($)", value=13000.0, step=500.0)
        with col_target2: target_traffic = st.number_input("⚡ DE Traffic Target", value=16000.0, step=1000.0)

        col_geo_pad, col_geo_target1, col_geo_target2 = st.columns([1.5, 2, 2])
        with col_geo_target1: target_geo_sales = st.number_input("🤖 GEO Sales Target ($)", value=7000.0, step=200.0)
        with col_geo_target2: target_geo_traffic = st.number_input("🚀 GEO Traffic Target", value=1900.0, step=100.0)
                
        # ==========================================
        # 2. 日期匹配与强力精准查表引擎
        # ==========================================
        date_mapping = {}
        for col in df_de.columns:
            if col not in ['Metric', 'Metric_Norm']:
                dt = parse_date_safe(col)
                if dt is not None:
                    date_mapping[col] = dt

        if not date_mapping:
            st.warning("⚠️ 未能从 DE 主表解析出任何日期列，请展开下方诊断信息并截图。")
            with st.expander("🔍 数据源结构诊断", expanded=True):
                st.write(de_debug)
        
        mtd_start = date(current_year, current_month, 1)
        mtd_cols = [col for col, dt in date_mapping.items() if dt.year == current_year and dt.month == current_month and dt <= data_date]
        lm_year = current_year if current_month > 1 else current_year - 1
        lm_month = current_month - 1 if current_month > 1 else 12
        lm_day = min(data_date.day, calendar.monthrange(lm_year, lm_month)[1])
        lm_start = date(lm_year, lm_month, 1)
        lm_end = date(lm_year, lm_month, lm_day)
        lm_cols = [col for col, dt in date_mapping.items() if lm_start <= dt <= lm_end]

        ly_year = current_year - 1
        ly_day = min(data_date.day, calendar.monthrange(ly_year, current_month)[1])
        ly_start = date(ly_year, current_month, 1)
        ly_end = date(ly_year, current_month, ly_day)
        ly_cols = [col for col, dt in date_mapping.items() if ly_start <= dt <= ly_end]

        curr_str = f"({current_month:02d}/01 - {current_month:02d}/{data_date.day:02d})"
        lm_str = f"({lm_year}/{lm_month:02d}/01 - {lm_month:02d}/{lm_day:02d})"
        ly_str = f"({ly_year}/{current_month:02d}/01 - {current_month:02d}/{ly_day:02d})"

        # GEO Superset 独立 T-1 日期范围（前一天）
        geo_mtd_start = date(geo_year, geo_month, 1)
        geo_lm_year = geo_year if geo_month > 1 else geo_year - 1
        geo_lm_month = geo_month - 1 if geo_month > 1 else 12
        geo_lm_day = min(geo_data_date.day, calendar.monthrange(geo_lm_year, geo_lm_month)[1])
        geo_lm_start = date(geo_lm_year, geo_lm_month, 1)
        geo_lm_end = date(geo_lm_year, geo_lm_month, geo_lm_day)

        geo_ly_year = geo_year - 1
        geo_ly_day = min(geo_data_date.day, calendar.monthrange(geo_ly_year, geo_month)[1])
        geo_ly_start = date(geo_ly_year, geo_month, 1)
        geo_ly_end = date(geo_ly_year, geo_month, geo_ly_day)

        geo_curr_str = f"({geo_month:02d}/01 - {geo_month:02d}/{geo_data_date.day:02d})"
        geo_lm_str = f"({geo_lm_year}/{geo_lm_month:02d}/01 - {geo_lm_month:02d}/{geo_lm_day:02d})"
        geo_ly_str = f"({geo_ly_year}/{geo_month:02d}/01 - {geo_month:02d}/{geo_ly_day:02d})"

        def get_sum(possible_names, cols, is_currency=False):
            if isinstance(possible_names, str): possible_names = [possible_names]
            data = pd.DataFrame()
            for p in possible_names:
                target = p.replace(' ', '').lower()
                matched = df_de[df_de['Metric_Norm'] == target]
                if not matched.empty:
                    data = matched
                    break
            if data.empty:
                for p in possible_names:
                    target = p.replace(' ', '').lower()
                    matched = df_de[df_de['Metric_Norm'].str.contains(target, na=False)]
                    if not matched.empty:
                        data = matched
                        break
            if not data.empty and cols:
                valid_cols = [c for c in cols if c in data.columns]
                if valid_cols:
                    vals = data[valid_cols].iloc[0].fillna('').astype(str).str.replace(',', '', regex=False)
                    if is_currency: vals = vals.str.replace('$', '', regex=False)
                    return float(pd.to_numeric(vals, errors='coerce').fillna(0).sum())
            return 0.0

        def get_geo_superset_sum(start_d, end_d):
            if df_geo is None or df_geo.empty or not start_d or not end_d: return 0.0
            mask = (df_geo['Date'] >= start_d) & (df_geo['Date'] <= end_d)
            return float(df_geo.loc[mask, 'GEO_Sales'].sum())

        mtd_sales = get_sum(['ga4seo销售额'], mtd_cols, True)
        lm_sales = get_sum(['ga4seo销售额'], lm_cols, True)
        ly_sales = get_sum(['ga4seo销售额'], ly_cols, True)

        mtd_traffic = get_sum(['seo流量'], mtd_cols)
        lm_traffic = get_sum(['seo流量'], lm_cols)
        ly_traffic = get_sum(['seo流量'], ly_cols)

        # GEO Superset 按 T-1（前一天）汇总
        mtd_geo_sales_superset = get_geo_superset_sum(geo_mtd_start, geo_data_date)
        lm_geo_sales_superset = get_geo_superset_sum(geo_lm_start, geo_lm_end)
        ly_geo_sales_superset = get_geo_superset_sum(geo_ly_start, geo_ly_end)

        mtd_geo_sales_ga4 = get_sum(['aiassistant销售额'], mtd_cols, True)
        lm_geo_sales_ga4 = get_sum(['aiassistant销售额'], lm_cols, True)
        ly_geo_sales_ga4 = get_sum(['aiassistant销售额'], ly_cols, True)

        mtd_geo_traffic = get_sum(['aiassistant流量'], mtd_cols)
        lm_geo_traffic = get_sum(['aiassistant流量'], lm_cols)
        ly_geo_traffic = get_sum(['aiassistant流量'], ly_cols)

        prog_sales = (mtd_sales / target_sales) if target_sales > 0 else 0
        prog_traffic = (mtd_traffic / target_traffic) if target_traffic > 0 else 0
        gap_sales = max(0, target_sales - mtd_sales)
        gap_traffic = max(0, target_traffic - mtd_traffic)

        prog_geo_sales = (mtd_geo_sales_superset / target_geo_sales) if target_geo_sales > 0 else 0
        prog_geo_traffic = (mtd_geo_traffic / target_geo_traffic) if target_geo_traffic > 0 else 0
        gap_geo_sales = max(0, target_geo_sales - mtd_geo_sales_superset)
        gap_geo_traffic = max(0, target_geo_traffic - mtd_geo_traffic)

        st.markdown('<div class="flex-center" style="margin:20px 0;"><div class="icon-square bg-orange"><i class="fa-solid fa-bullseye"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Target Achievement (Monat)</h3></div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-sack-dollar" style="color:#FF6475; margin-right:8px;"></i> Sales Progress (GA4 Data)</div>
<div style="color: #FF6475; font-size: 14px; font-weight: 700;">Gap: $ {gap_sales:,.2f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">$ {mtd_sales:,.2f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_sales:,.2f}</span>
</div>
<div class="progress-track"><div class="progress-fill-red" style="width: {min(prog_sales*100, 100)}%;"></div><span class="rocket-icon">🎯</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #FF6475; font-weight: 800; font-size: 18px;">{prog_sales*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-users" style="color:#42D2E6; margin-right:8px;"></i> Traffic Progress</div>
<div style="color: #42D2E6; font-size: 14px; font-weight: 700;">Gap: {gap_traffic:,.0f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">{mtd_traffic:,.0f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_traffic:,.0f}</span>
</div>
<div class="progress-track"><div class="progress-fill-blue" style="width: {min(prog_traffic*100, 100)}%;"></div><span class="rocket-icon">⚡</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #42D2E6; font-weight: 800; font-size: 18px;">{prog_traffic*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)

        # --- GEO 销售额和流量完成情况 ---
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-robot" style="color:#8B5CF6; margin-right:8px;"></i> GEO Sales Progress (Superset Data) <span class="compare-date-str">{geo_curr_str}</span></div>
<div style="color: #8B5CF6; font-size: 14px; font-weight: 700;">Gap: $ {gap_geo_sales:,.2f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">$ {mtd_geo_sales_superset:,.2f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_geo_sales:,.2f}</span>
</div>
<div class="progress-track"><div class="progress-fill-red" style="width: {min(prog_geo_sales*100, 100)}%; background: linear-gradient(90deg, #A78BFA 0%, #8B5CF6 100%); box-shadow: 0 6px 16px -4px rgba(139, 92, 246, 0.6);"></div><span class="rocket-icon">🤖</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #8B5CF6; font-weight: 800; font-size: 18px;">{prog_geo_sales*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)
        with col_g2:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-bolt" style="color:#10B981; margin-right:8px;"></i> GEO Traffic Progress (GA4 Data)</div>
<div style="color: #10B981; font-size: 14px; font-weight: 700;">Gap: {gap_geo_traffic:,.0f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">{mtd_geo_traffic:,.0f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_geo_traffic:,.0f}</span>
</div>
<div class="progress-track"><div class="progress-fill-blue" style="width: {min(prog_geo_traffic*100, 100)}%; background: linear-gradient(90deg, #34D399 0%, #10B981 100%); box-shadow: 0 6px 16px -4px rgba(16, 185, 129, 0.6);"></div><span class="rocket-icon">🚀</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #10B981; font-weight: 800; font-size: 18px;">{prog_geo_traffic*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-sack-dollar" style="color:#FF6475; margin-right:8px;"></i> Sales Progress (GA4 Data)</div>
<div style="color: #FF6475; font-size: 14px; font-weight: 700;">Gap: $ {gap_sales:,.2f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">$ {mtd_sales:,.2f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_sales:,.2f}</span>
</div>
<div class="progress-track"><div class="progress-fill-red" style="width: {prog_sales*100}%;"></div><span class="rocket-icon">🎯</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #FF6475; font-weight: 800; font-size: 18px;">{prog_sales*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-users" style="color:#42D2E6; margin-right:8px;"></i> Traffic Progress</div>
<div style="color: #42D2E6; font-size: 14px; font-weight: 700;">Gap: {gap_traffic:,.0f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">{mtd_traffic:,.0f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_traffic:,.0f}</span>
</div>
<div class="progress-track"><div class="progress-fill-blue" style="width: {prog_traffic*100}%;"></div><span class="rocket-icon">⚡</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #42D2E6; font-weight: 800; font-size: 18px;">{prog_traffic*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)

        # --- GEO 销售额和流量完成情况 ---
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-robot" style="color:#8B5CF6; margin-right:8px;"></i> GEO Sales Progress (Superset Data) <span class="compare-date-str">{geo_curr_str}</span></div>
<div style="color: #8B5CF6; font-size: 14px; font-weight: 700;">Gap: $ {gap_geo_sales:,.2f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">$ {mtd_geo_sales_superset:,.2f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ $ {target_geo_sales:,.2f}</span>
</div>
<div class="progress-track"><div class="progress-fill-red" style="width: {prog_geo_sales*100}%; background: linear-gradient(90deg, #A78BFA 0%, #8B5CF6 100%); box-shadow: 0 6px 16px -4px rgba(139, 92, 246, 0.6);"></div><span class="rocket-icon">🤖</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #8B5CF6; font-weight: 800; font-size: 18px;">{prog_geo_sales*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)
        with col_g2:
            st.markdown(f"""
<div class="soft-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
<div class="flex-center text-muted" style="font-size: 15px; font-weight: 500;"><i class="fa-solid fa-bolt" style="color:#10B981; margin-right:8px;"></i> GEO Traffic Progress (GA4 Data)</div>
<div style="color: #10B981; font-size: 14px; font-weight: 700;">Gap: {gap_geo_traffic:,.0f}</div>
</div>
<div style="margin-bottom: 28px; display: flex; align-items: baseline;">
<span class="text-main" style="font-size: 38px; font-weight: 700;">{mtd_geo_traffic:,.0f}</span>
<span class="text-muted" style="font-size: 16px; margin-left: 8px;">/ {target_geo_traffic:,.0f}</span>
</div>
<div class="progress-track"><div class="progress-fill-blue" style="width: {prog_geo_traffic*100}%; background: linear-gradient(90deg, #34D399 0%, #10B981 100%); box-shadow: 0 6px 16px -4px rgba(16, 185, 129, 0.6);"></div><span class="rocket-icon">🚀</span></div>
<div style="text-align: right; margin-top: 16px;"><span style="color: #10B981; font-weight: 800; font-size: 18px;">{prog_geo_traffic*100:.1f}%</span></div>
</div>
""", unsafe_allow_html=True)

        st.markdown('<div class="flex-center" style="margin:30px 0 20px 0;"><div class="icon-square bg-purple"><i class="fa-solid fa-chart-simple"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">MTD Monitoring</h3></div>', unsafe_allow_html=True)
        def get_trend_ui(pct): return ("#FF6475" if pct < 0 else "#22C55E", "#FFF0F2" if pct < 0 else "#F0FDF4", "↓" if pct < 0 else "↑")

        mom_sales_pct = ((mtd_sales - lm_sales) / lm_sales) * 100 if lm_sales > 0 else 0.0
        yoy_sales_pct = ((mtd_sales - ly_sales) / ly_sales) * 100 if ly_sales > 0 else 0.0
        c1_m, bg1_m, arr1_m = get_trend_ui(mom_sales_pct)
        c1_y, bg1_y, arr1_y = get_trend_ui(yoy_sales_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Sales MTD (GA4) <span class="compare-date-str">{curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">$ {mtd_sales:,.2f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {lm_sales:,.2f}</h2><span style="color: {c1_m}; font-weight: 600; background: {bg1_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr1_m} {abs(mom_sales_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {ly_sales:,.2f}</h2><span style="color: {c1_y}; font-weight: 600; background: {bg1_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr1_y} {abs(yoy_sales_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)
        
        mom_traf_pct = ((mtd_traffic - lm_traffic) / lm_traffic) * 100 if lm_traffic > 0 else 0.0
        yoy_traf_pct = ((mtd_traffic - ly_traffic) / ly_traffic) * 100 if ly_traffic > 0 else 0.0
        c2_m, bg2_m, arr2_m = get_trend_ui(mom_traf_pct)
        c2_y, bg2_y, arr2_y = get_trend_ui(yoy_traf_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Traffic MTD <span class="compare-date-str">{curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">{mtd_traffic:,.0f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{lm_traffic:,.0f}</h2><span style="color: {c2_m}; font-weight: 600; background: {bg2_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr2_m} {abs(mom_traf_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{ly_traffic:,.0f}</h2><span style="color: {c2_y}; font-weight: 600; background: {bg2_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr2_y} {abs(yoy_traf_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)

        def get_gsc_period_sum(start_d, end_d, seg='点击（GSC）'):
            if df_gsc is None or df_gsc.empty or not date_col_gsc: return 0.0
            c_clk = f"{seg}_点击次数"
            if c_clk not in df_gsc.columns: c_clk = f"{seg}_点击" 
            if c_clk not in df_gsc.columns:
                for c in df_gsc.columns:
                    if seg.replace(' ', '').replace('（', '(').replace('）', ')').lower() in str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower() and ('点击' in c or 'click' in c.lower()):
                        c_clk = c
                        break
            if c_clk not in df_gsc.columns: return 0.0
            mask = (df_gsc[date_col_gsc] >= start_d) & (df_gsc[date_col_gsc] <= end_d)
            sub_df = df_gsc[mask]
            if sub_df.empty: return 0.0
            vals = sub_df[c_clk].fillna('').astype(str).str.replace(',', '', regex=False).str.replace('%', '', regex=False)
            return float(pd.to_numeric(vals, errors='coerce').fillna(0).sum())

        mtd_gsc = get_gsc_period_sum(mtd_start, data_date)
        lm_gsc = get_gsc_period_sum(lm_start, lm_end)
        ly_gsc = get_gsc_period_sum(ly_start, ly_end)
        
        mom_gsc_pct = ((mtd_gsc - lm_gsc) / lm_gsc) * 100 if lm_gsc > 0 else 0.0
        yoy_gsc_pct = ((mtd_gsc - ly_gsc) / ly_gsc) * 100 if ly_gsc > 0 else 0.0
        c3_m, bg3_m, arr3_m = get_trend_ui(mom_gsc_pct)
        c3_y, bg3_y, arr3_y = get_trend_ui(yoy_gsc_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">GSC Clicks MTD <span class="compare-date-str">{curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">{mtd_gsc:,.0f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{lm_gsc:,.0f}</h2><span style="color: {c3_m}; font-weight: 600; background: {bg3_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr3_m} {abs(mom_gsc_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{ly_gsc:,.0f}</h2><span style="color: {c3_y}; font-weight: 600; background: {bg3_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr3_y} {abs(yoy_gsc_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)

        # --- MTD Monitoring: GEO 销售额 (superset 按 T-1，GA4 按 T-2) 和 GEO 流量 (GA4 按 T-2) ---
        mom_geo_sup_pct = ((mtd_geo_sales_superset - lm_geo_sales_superset) / lm_geo_sales_superset) * 100 if lm_geo_sales_superset > 0 else 0.0
        yoy_geo_sup_pct = ((mtd_geo_sales_superset - ly_geo_sales_superset) / ly_geo_sales_superset) * 100 if ly_geo_sales_superset > 0 else 0.0
        c4_m, bg4_m, arr4_m = get_trend_ui(mom_geo_sup_pct)
        c4_y, bg4_y, arr4_y = get_trend_ui(yoy_geo_sup_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">GEO销售额 MTD（superset） <span class="compare-date-str">{geo_curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">$ {mtd_geo_sales_superset:,.2f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{geo_lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {lm_geo_sales_superset:,.2f}</h2><span style="color: {c4_m}; font-weight: 600; background: {bg4_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr4_m} {abs(mom_geo_sup_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{geo_ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {ly_geo_sales_superset:,.2f}</h2><span style="color: {c4_y}; font-weight: 600; background: {bg4_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr4_y} {abs(yoy_geo_sup_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)

        mom_geo_ga4_pct = ((mtd_geo_sales_ga4 - lm_geo_sales_ga4) / lm_geo_sales_ga4) * 100 if lm_geo_sales_ga4 > 0 else 0.0
        yoy_geo_ga4_pct = ((mtd_geo_sales_ga4 - ly_geo_sales_ga4) / ly_geo_sales_ga4) * 100 if ly_geo_sales_ga4 > 0 else 0.0
        c5_m, bg5_m, arr5_m = get_trend_ui(mom_geo_ga4_pct)
        c5_y, bg5_y, arr5_y = get_trend_ui(yoy_geo_ga4_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">GEO销售额 MTD（GA4） <span class="compare-date-str">{curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">$ {mtd_geo_sales_ga4:,.2f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {lm_geo_sales_ga4:,.2f}</h2><span style="color: {c5_m}; font-weight: 600; background: {bg5_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr5_m} {abs(mom_geo_ga4_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">$ {ly_geo_sales_ga4:,.2f}</h2><span style="color: {c5_y}; font-weight: 600; background: {bg5_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr5_y} {abs(yoy_geo_ga4_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)

        mom_geo_trf_pct = ((mtd_geo_traffic - lm_geo_traffic) / lm_geo_traffic) * 100 if lm_geo_traffic > 0 else 0.0
        yoy_geo_trf_pct = ((mtd_geo_traffic - ly_geo_traffic) / ly_geo_traffic) * 100 if ly_geo_traffic > 0 else 0.0
        c6_m, bg6_m, arr6_m = get_trend_ui(mom_geo_trf_pct)
        c6_y, bg6_y, arr6_y = get_trend_ui(yoy_geo_trf_pct)

        st.markdown(f"""
<div class="soft-card" style="display: flex; justify-content: space-between; text-align: left; padding-bottom:30px;">
<div style="flex: 1;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">GEO流量 MTD（GA4） <span class="compare-date-str">{curr_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 32px;">{mtd_geo_traffic:,.0f}</h2></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Month <span class="compare-date-str">{lm_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{lm_geo_traffic:,.0f}</h2><span style="color: {c6_m}; font-weight: 600; background: {bg6_m}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr6_m} {abs(mom_geo_trf_pct):.1f}% MoM</span></div>
<div style="flex: 1; border-left: 2px solid #F0F1F6; padding-left: 30px;"><p class="text-muted" style="font-size: 14px; margin-bottom: 8px;">Last Year <span class="compare-date-str">{ly_str}</span></p><h2 class="text-main" style="margin: 0; font-size: 26px; margin-bottom: 12px;">{ly_geo_traffic:,.0f}</h2><span style="color: {c6_y}; font-weight: 600; background: {bg6_y}; padding: 4px 12px; border-radius: 8px; font-size: 13px;">{arr6_y} {abs(yoy_geo_trf_pct):.1f}% YoY</span></div>
</div>
""", unsafe_allow_html=True)

        st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # ⭐ Annual Trends (YoY Overview)
        # ==========================================
        st.markdown('<div class="flex-center" style="margin-bottom:6px;"><div class="icon-square bg-blue"><i class="fa-solid fa-chart-line"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Annual Trends (YoY Overview)</h3></div>', unsafe_allow_html=True)
        st.caption("Auto-aggregated monthly trends comparing 2026 vs 2025 across all available data.")
        
        def hex_to_rgba(hex_color, alpha=0.1):
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f'rgba({r}, {g}, {b}, {alpha})'
            
        def get_yoy_data(key_words, target_year, is_gsc=False):
            res_dict = {str(m): 0.0 for m in range(1, 13)}
            last_valid_month = 12
            if target_year == current_year:
                last_valid_month = current_month - 1 if current_month > 1 else 1

            def safe_clean(x):
                if pd.isna(x) or str(x).strip() == '' or str(x).strip().lower() == 'nan': return 0.0
                v = pd.to_numeric(str(x).replace(',', '').replace('$', '').replace('%', ''), errors='coerce')
                return 0.0 if pd.isna(v) else float(v)

            if is_gsc:
                if df_gsc is None or df_gsc.empty or not date_col_gsc: return []
                c_tgt = ""
                for c in df_gsc.columns:
                    c_clean = str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                    kw_clean = str(key_words).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                    if kw_clean in c_clean and '点击' in c_clean:
                        c_tgt = c
                        break
                if not c_tgt: return []
                
                df_t = df_gsc[pd.to_datetime(df_gsc[date_col_gsc]).dt.year == target_year].copy()
                if df_t.empty: return []
                df_t['m'] = pd.to_datetime(df_t[date_col_gsc]).dt.month
                
                grp = df_t.groupby('m')[c_tgt].apply(lambda x: float(x.apply(safe_clean).sum())).to_dict()
                for m, v in grp.items(): res_dict[str(m)] = v
            else:
                data_match = pd.DataFrame()
                for kw in str(key_words).split('|'):
                    kw_clean = kw.replace(' ','').replace('（', '(').replace('）', ')').lower()
                    matched = df_de[df_de['Metric_Norm'].str.contains(kw_clean, na=False)]
                    if not matched.empty:
                        data_match = matched
                        break
                if data_match.empty: return []
                
                for c, dt in date_mapping.items():
                    if dt.year == target_year and c in data_match.columns:
                        res_dict[str(dt.month)] += safe_clean(data_match[c].iloc[0])
                        
            final_vals = [res_dict[str(m)] for m in range(1, 13)]
            if all(v == 0 or pd.isna(v) for v in final_vals): return []
            
            if is_gsc and target_year == 2025:
                final_vals = [None, None, None, None] + final_vals[4:]
            
            if target_year < current_year:
                last_m_idx = 12
                for i in range(11, -1, -1):
                    if final_vals[i] is not None and final_vals[i] != 0:
                        last_m_idx = i + 1
                        break
                return final_vals[:last_m_idx]
            else:
                return final_vals[:last_valid_month]

        def get_geo_superset_yoy_data(target_year):
            res_dict = {str(m): 0.0 for m in range(1, 13)}
            last_valid_month = 12
            if target_year == geo_year:
                last_valid_month = geo_month - 1 if geo_month > 1 else 1

            if df_geo is not None and not df_geo.empty:
                df_t = df_geo[pd.to_datetime(df_geo['Date']).dt.year == target_year].copy()
                if not df_t.empty:
                    df_t['m'] = pd.to_datetime(df_t['Date']).dt.month
                    grp = df_t.groupby('m')['GEO_Sales'].sum().to_dict()
                    for m, v in grp.items():
                        res_dict[str(int(m))] = float(v)

            if target_year == 2026:
                geo_superset_2026_hist = {
                    1: 34.65, 2: 322.59, 3: 527.85, 4: 960.31, 5: 1008.29,
                    6: 923.72, 7: 1899.73, 8: 1369.87, 9: 1701.57, 10: 2475.91
                }
                for m, val in geo_superset_2026_hist.items():
                    if res_dict[str(m)] == 0.0:
                        res_dict[str(m)] = val

            final_vals = [res_dict[str(m)] for m in range(1, 13)]
            if all(v == 0 or pd.isna(v) for v in final_vals):
                return []

            if target_year < geo_year:
                last_m_idx = 12
                for i in range(11, -1, -1):
                    if final_vals[i] is not None and final_vals[i] != 0:
                        last_m_idx = i + 1
                        break
                return final_vals[:last_m_idx]
            else:
                return final_vals[:last_valid_month]

        col_yoy_1, col_yoy_2 = st.columns(2)
        month_labels = [f"{m}月" for m in range(1, 13)]
        layout_yoy = dict(font=dict(family="Poppins", color="#8E8CA7"), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=10), height=250, legend=dict(orientation="h", y=1.15, x=0.5, xanchor="center", itemwidth=50))
        
        with col_yoy_1:
            st.markdown('<div class="soft-card" style="padding:16px 24px; margin-bottom:16px; border-radius:16px;"><div class="flex-center"><div class="icon-small bg-gray flex-center" style="margin-bottom:0;"><i class="fa-solid fa-chart-line"></i></div><span class="text-main" style="font-weight:700;">SEO 点击数据对比 (GSC 2026 vs 2025 YoY)</span></div></div>', unsafe_allow_html=True)
            y_tbs = st.tabs(['站内点击走势 (非品牌词非Blog非utm)', 'GSC 总点击趋势', 'Blog 点击走势'])
            y_ks = ['点击(非品牌词非Blog非utm)', '点击(GSC)', '点击(Blog)']
            for i, tb in enumerate(y_tbs):
                with tb:
                    v25 = get_yoy_data(y_ks[i], 2025, True)
                    v26 = get_yoy_data(y_ks[i], 2026, True)
                    fy = go.Figure()
                    if v25: fy.add_trace(go.Scatter(x=month_labels[:len(v25)], y=v25, mode='lines+markers', name='2025年', line=dict(color='#F59E0B', width=3, shape='spline'), marker=dict(size=10, color='#F59E0B', line=dict(width=2, color='white'))))
                    if v26: fy.add_trace(go.Scatter(x=month_labels[:len(v26)], y=v26, mode='lines+markers', name='2026年', line=dict(color='#3B82F6', width=3, shape='spline'), marker=dict(size=10, color='#3B82F6', line=dict(width=2, color='white')), fill='tozeroy', fillcolor=hex_to_rgba('#3B82F6', 0.1)))
                    fy.update_layout(**layout_yoy); fy.update_xaxes(showgrid=True, gridcolor='#F0F1F6'); fy.update_yaxes(showgrid=True, gridcolor='#F0F1F6')
                    st.plotly_chart(fy, use_container_width=True)
        with col_yoy_2:
            st.markdown('<div class="soft-card" style="padding:16px 24px; margin-bottom:16px; border-radius:16px;"><div class="flex-center"><div class="icon-small bg-gray flex-center" style="margin-bottom:0;"><i class="fa-solid fa-robot"></i></div><span class="text-main" style="font-weight:700;">GEO数据月度对比</span></div></div>', unsafe_allow_html=True)
            a_tbs = st.tabs(['GEO销售额（GA4）月度对比', 'GEO销售额（Superset）', 'GEO流量（GA4）月度对比'])
            with a_tbs[0]:
                v25 = get_yoy_data('aiassistant销售额', 2025, False)
                v26 = get_yoy_data('aiassistant销售额', 2026, False)
                fa1 = go.Figure()
                if v25: fa1.add_trace(go.Scatter(x=month_labels[:len(v25)], y=v25, mode='lines+markers', name='2025年', line=dict(color='#F59E0B', width=3, shape='spline'), marker=dict(size=10, color='#F59E0B', line=dict(width=2, color='white'))))
                if v26: fa1.add_trace(go.Scatter(x=month_labels[:len(v26)], y=v26, mode='lines+markers', name='2026年', line=dict(color='#3B82F6', width=3, shape='spline'), marker=dict(size=10, color='#3B82F6', line=dict(width=2, color='white')), fill='tozeroy', fillcolor=hex_to_rgba('#3B82F6', 0.1)))
                fa1.update_layout(**layout_yoy); fa1.update_xaxes(showgrid=True, gridcolor='#F0F1F6'); fa1.update_yaxes(showgrid=True, gridcolor='#F0F1F6', tickprefix="$")
                st.plotly_chart(fa1, use_container_width=True)
            with a_tbs[1]:
                v25 = get_geo_superset_yoy_data(2025)
                v26 = get_geo_superset_yoy_data(2026)
                fa_sup = go.Figure()
                if v25: fa_sup.add_trace(go.Scatter(x=month_labels[:len(v25)], y=v25, mode='lines+markers', name='2025年', line=dict(color='#F59E0B', width=3, shape='spline'), marker=dict(size=10, color='#F59E0B', line=dict(width=2, color='white'))))
                if v26: fa_sup.add_trace(go.Scatter(x=month_labels[:len(v26)], y=v26, mode='lines+markers', name='2026年', line=dict(color='#3B82F6', width=3, shape='spline'), marker=dict(size=10, color='#3B82F6', line=dict(width=2, color='white')), fill='tozeroy', fillcolor=hex_to_rgba('#3B82F6', 0.1)))
                fa_sup.update_layout(**layout_yoy); fa_sup.update_xaxes(showgrid=True, gridcolor='#F0F1F6'); fa_sup.update_yaxes(showgrid=True, gridcolor='#F0F1F6', tickprefix="$")
                st.plotly_chart(fa_sup, use_container_width=True)
            with a_tbs[2]:
                v25 = get_yoy_data('aiassistant流量', 2025, False)
                v26 = get_yoy_data('aiassistant流量', 2026, False)
                fa2 = go.Figure()
                if v25: fa2.add_trace(go.Scatter(x=month_labels[:len(v25)], y=v25, mode='lines+markers', name='2025年', line=dict(color='#F59E0B', width=3, shape='spline'), marker=dict(size=10, color='#F59E0B', line=dict(width=2, color='white'))))
                if v26: fa2.add_trace(go.Scatter(x=month_labels[:len(v26)], y=v26, mode='lines+markers', name='2026年', line=dict(color='#3B82F6', width=3, shape='spline'), marker=dict(size=10, color='#3B82F6', line=dict(width=2, color='white')), fill='tozeroy', fillcolor=hex_to_rgba('#3B82F6', 0.1)))
                fa2.update_layout(**layout_yoy); fa2.update_xaxes(showgrid=True, gridcolor='#F0F1F6'); fa2.update_yaxes(showgrid=True, gridcolor='#F0F1F6')
                st.plotly_chart(fa2, use_container_width=True)

        st.markdown('<br><hr style="border:1px solid #E2E8F0; margin: 20px 0;"><br>', unsafe_allow_html=True)

        # ==========================================
        # 4. 全局漏斗分析区间 (加入时间聚合引擎)
        # ==========================================
        valid_dates = list(date_mapping.values())
        if df_geo is not None and not df_geo.empty:
            valid_dates = valid_dates + df_geo['Date'].tolist()
        min_date = min(valid_dates) if valid_dates else date.today()
        max_date = max(valid_dates) if valid_dates else date.today()

        header_col1, header_col2, header_col3, header_col4 = st.columns([1.5, 1, 1, 1.2])
        with header_col1:
            st.markdown('<div class="flex-center" style="margin-bottom:6px;"><div class="icon-square bg-blue"><i class="fa-regular fa-calendar"></i></div><h3 class="text-main" style="margin:0; font-size:22px;">Interval Analysis</h3></div>', unsafe_allow_html=True)
            st.caption("Modules below are strictly bounded by your date selection.")
        with header_col2:
            primary_dates = st.date_input("🗓️ Primary Date Range", [min_date, max_date])
        with header_col3:
            enable_compare = st.checkbox("🔄 Enable Trend Comparison")
            if enable_compare:
                compare_dates = st.date_input("🗓️ Compare Date Range", [min_date - timedelta(days=30), max_date - timedelta(days=30)])
            else: compare_dates = []
        with header_col4:
            st.markdown('<div style="margin-top:2px;"></div>', unsafe_allow_html=True)
            agg_opt = st.radio("📊 Trend Aggregation", ["日 (Daily)", "周 (Weekly)", "月 (Monthly)"], horizontal=True)
            agg_map = {"日 (Daily)": "D", "周 (Weekly)": "W", "月 (Monthly)": "M"}
            freq = agg_map[agg_opt]

        if len(primary_dates) == 2: start_d1, end_d1 = primary_dates
        else: start_d1 = end_d1 = primary_dates[0]
        
        if enable_compare and len(compare_dates) == 2: start_d2, end_d2 = compare_dates
        else: start_d2 = end_d2 = None

        filtered_cols_1 = [col for col, dt in date_mapping.items() if start_d1 <= dt <= end_d1]
        filtered_cols_2 = [col for col, dt in date_mapping.items() if start_d2 and start_d2 <= dt <= end_d2] if enable_compare else []

        if date_col_gsc and not df_gsc.empty:
            mask_g1 = (df_gsc[date_col_gsc] >= start_d1) & (df_gsc[date_col_gsc] <= end_d1)
            df_gsc_1 = df_gsc[mask_g1].copy()
            dates_g1 = df_gsc_1[date_col_gsc].astype(str).tolist()
            if enable_compare and start_d2:
                mask_g2 = (df_gsc[date_col_gsc] >= start_d2) & (df_gsc[date_col_gsc] <= end_d2)
                df_gsc_2 = df_gsc[mask_g2].copy()
                dates_g2 = df_gsc_2[date_col_gsc].astype(str).tolist()
            else:
                df_gsc_2 = pd.DataFrame()
                dates_g2 = []
        else:
            df_gsc_1, df_gsc_2, dates_g1, dates_g2 = pd.DataFrame(), pd.DataFrame(), [], []

        if date_col_ai and not df_ai.empty:
            mask_a1 = (df_ai[date_col_ai] >= start_d1) & (df_ai[date_col_ai] <= end_d1)
            df_ai_1 = df_ai[mask_a1].copy()
            dates_a1 = df_ai_1[date_col_ai].astype(str).tolist()
            if enable_compare and start_d2:
                mask_a2 = (df_ai[date_col_ai] >= start_d2) & (df_ai[date_col_ai] <= end_d2)
                df_ai_2 = df_ai[mask_a2].copy()
                dates_a2 = df_ai_2[date_col_ai].astype(str).tolist()
            else:
                df_ai_2 = pd.DataFrame()
                dates_a2 = []
        else:
            df_ai_1, df_ai_2, dates_a1, dates_a2 = pd.DataFrame(), pd.DataFrame(), [], []

        if df_geo is not None and not df_geo.empty:
            mask_geo1 = (df_geo['Date'] >= start_d1) & (df_geo['Date'] <= end_d1)
            df_geo_1 = df_geo[mask_geo1].copy()
            dates_geo1 = df_geo_1['Date'].astype(str).tolist()
            if enable_compare and start_d2:
                mask_geo2 = (df_geo['Date'] >= start_d2) & (df_geo['Date'] <= end_d2)
                df_geo_2 = df_geo[mask_geo2].copy()
                dates_geo2 = df_geo_2['Date'].astype(str).tolist()
            else:
                df_geo_2 = pd.DataFrame(columns=['Date', 'GEO_Sales'])
                dates_geo2 = []
        else:
            df_geo_1, df_geo_2, dates_geo1, dates_geo2 = pd.DataFrame(columns=['Date', 'GEO_Sales']), pd.DataFrame(columns=['Date', 'GEO_Sales']), [], []

        def aggregate_trend(raw_dates, raw_values, freq='D', agg='sum'):
            if not raw_dates or not raw_values or len(raw_dates) == 0: return [], []
            df_temp = pd.DataFrame({'date': pd.to_datetime(raw_dates), 'val': raw_values})
            df_temp.set_index('date', inplace=True)
            if freq == 'D': res = df_temp.resample('D')
            elif freq == 'W': res = df_temp.resample('W-MON')
            elif freq == 'M': res = df_temp.resample('ME')
            
            if agg == 'sum': df_agg = res.sum().fillna(0)
            else: df_agg = res.mean().fillna(0)
                
            if freq == 'M': out_dates = df_agg.index.strftime('%Y-%m').tolist()
            else: out_dates = df_agg.index.strftime('%Y-%m-%d').tolist()
            return out_dates, df_agg['val'].tolist()

        # ==========================================
        # 5. 区间漏斗与资产
        # ==========================================
        int_traffic = get_sum(['seo流量'], filtered_cols_1)
        int_blog = get_sum(['seoblog流量'], filtered_cols_1)
        int_insite = get_sum(['seo站内流量'], filtered_cols_1)
        int_site_total = get_sum(['网站总流量'], filtered_cols_1)
        
        int_bounce_rate = 0.0
        bounce_data = df_de[df_de['Metric_Norm'].str.contains('跳出率', na=False)]
        if not bounce_data.empty and filtered_cols_1:
            valid_br_cols = [c for c in filtered_cols_1 if c in bounce_data.columns]
            if valid_br_cols:
                br_vals = bounce_data[valid_br_cols].iloc[0].fillna('').astype(str).str.replace('%', '', regex=False)
                br_series = pd.to_numeric(br_vals, errors='coerce').dropna()
                if not br_series.empty: int_bounce_rate = float(br_series.mean())

        int_ga4_sales = get_sum(['ga4seo销售额'], filtered_cols_1, True)
        int_super_sales = get_sum(['supersetseo销售额'], filtered_cols_1, True)
        ai_sales = get_sum(['aiassistant销售额'], filtered_cols_1, True)
        ai_traffic = get_sum(['aiassistant流量'], filtered_cols_1)
        geo_superset_sales = float(df_geo_1['GEO_Sales'].sum()) if not df_geo_1.empty else 0.0
        
        def get_latest(possible_names, cols):
            if isinstance(possible_names, str): possible_names = [possible_names]
            data = pd.DataFrame()
            for p in possible_names:
                target = p.replace(' ', '').lower()
                matched = df_de[df_de['Metric_Norm'] == target]
                if data.empty: matched = df_de[df_de['Metric_Norm'].str.contains(target, na=False)]
                if not matched.empty:
                    data = matched
                    break
            if not data.empty and cols:
                valid_cols = [c for c in cols if c in data.columns]
                if valid_cols:
                    vals = data[valid_cols].iloc[0].replace(['None', 'nan', '', '#DIV/0!'], pd.NA).dropna()
                    if not vals.empty:
                        val = str(vals.iloc[-1]).replace(',', '').replace('$', '')
                        num = pd.to_numeric(val, errors='coerce')
                        return 0 if pd.isna(num) else float(num)
            return 0
            
        google_index = get_latest('收录', filtered_cols_1)
        google_backlinks = get_latest('外链', filtered_cols_1)
        google_domain = get_latest('外链域名广度', filtered_cols_1)

        comp_traffic = get_sum(['seo流量'], filtered_cols_2) if filtered_cols_2 else 0
        comp_blog = get_sum(['seoblog流量'], filtered_cols_2) if filtered_cols_2 else 0
        comp_insite = get_sum(['seo站内流量'], filtered_cols_2) if filtered_cols_2 else 0
        comp_site_total = get_sum(['网站总流量'], filtered_cols_2) if filtered_cols_2 else 0
        
        comp_bounce_rate = 0.0
        if not bounce_data.empty and filtered_cols_2:
            valid_br_cols_c = [c for c in filtered_cols_2 if c in bounce_data.columns]
            if valid_br_cols_c:
                br_vals_c = bounce_data[valid_br_cols_c].iloc[0].fillna('').astype(str).str.replace('%', '', regex=False)
                br_series_c = pd.to_numeric(br_vals_c, errors='coerce').dropna()
                if not br_series_c.empty: comp_bounce_rate = float(br_series_c.mean())

        comp_ga4_sales = get_sum(['ga4seo销售额'], filtered_cols_2, True) if filtered_cols_2 else 0
        comp_super_sales = get_sum(['supersetseo销售额'], filtered_cols_2, True) if filtered_cols_2 else 0
        comp_ai_sales = get_sum(['aiassistant销售额'], filtered_cols_2, True) if filtered_cols_2 else 0
        comp_ai_traffic = get_sum(['aiassistant流量'], filtered_cols_2) if filtered_cols_2 else 0
        comp_geo_superset_sales = float(df_geo_2['GEO_Sales'].sum()) if (enable_compare and not df_geo_2.empty) else 0.0
        comp_google_index = get_latest('收录', filtered_cols_2) if filtered_cols_2 else 0
        comp_google_backlinks = get_latest('外链', filtered_cols_2) if filtered_cols_2 else 0
        comp_google_domain = get_latest('外链域名广度', filtered_cols_2) if filtered_cols_2 else 0

        def format_cmp(v1, v2, is_curr=False, is_pct=False, inverse=False, dark_bg=False):
            if not enable_compare: return ""
            if v2 == 0 and v1 > 0: pct = 999999
            elif v2 == 0 and v1 == 0: pct = 0
            else: pct = ((v1 - v2) / v2) * 100
            v2_str = f"$ {v2:,.2f}" if is_curr else (f"{v2:.2f}%" if is_pct else f"{v2:,.0f}")
            if pct == 0: c, arr, p_str = "#8E8CA7", "", "0.0%"
            else:
                c = "#22C55E" if (pct > 0 and not inverse) or (pct < 0 and inverse) else "#FF6475"
                arr = "↑" if pct > 0 else "↓"
                p_str = f"{abs(pct):.1f}%" if pct != 999999 else "+∞%"
            vs_c = "rgba(255,255,255,0.7)" if dark_bg else "#8E8CA7"
            return f"<div style='font-size:13px; color:{vs_c}; font-weight:500; margin-top:4px;'>vs {v2_str} <span style='color:{c}; font-weight:700; margin-left:4px;'>{arr} {p_str}</span></div>"

        st.markdown(f"""
<div class="soft-card">
<h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;"><div class="icon-small bg-blue flex-center" style="justify-content:center;"><i class="fa-solid fa-filter"></i></div> Traffic Funnel Health</h4>
<div style="display: flex; justify-content: space-between; border-bottom: 2px dashed #F0F1F6; padding-bottom: 24px; margin-bottom: 18px;">
<div class="funnel-item" style="padding-left: 0;"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#2D235C;"></i> SEO 流量</p><p class="funnel-value" style="margin: 0;">{int_traffic:,.0f}</p>{format_cmp(int_traffic, comp_traffic)}</div>
<div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#42D2E6;"></i> SEO Blog 流量</p><p class="funnel-value" style="margin: 0;">{int_blog:,.0f}</p>{format_cmp(int_blog, comp_blog)}</div>
<div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#FF6475;"></i> SEO 站内流量</p><p class="funnel-value" style="margin: 0;">{int_insite:,.0f}</p>{format_cmp(int_insite, comp_insite)}</div>
<div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#FFB000;"></i> 网站总流量</p><p class="funnel-value" style="margin: 0;">{int_site_total:,.0f}</p>{format_cmp(int_site_total, comp_site_total)}</div>
<div class="funnel-item"><p class="funnel-title"><i class="fa-solid fa-circle funnel-dot" style="color:#8E8CA7;"></i> 跳出率</p><p class="funnel-value" style="margin: 0;">{int_bounce_rate:.2f}%</p>{format_cmp(int_bounce_rate, comp_bounce_rate, is_pct=True, inverse=True)}</div>
</div>
<p class="text-muted" style="font-size: 12px; margin: 0;">✦ Real-time data mapped for Callie DE.</p>
</div>
""", unsafe_allow_html=True)
        
        st.markdown(f"""
<div class="soft-card">
<h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;"><div class="icon-small bg-red flex-center" style="justify-content:center;"><i class="fa-solid fa-sack-dollar"></i></div> Sales Breakdown (Selected Interval)</h4>
<div style="display: flex; gap: 20px;">
<div class="inner-box box-deep" style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;"><p class="box-label" style="justify-content: center; margin-bottom: 8px; color:rgba(255,255,255,0.9);"><i class="fa-solid fa-circle" style="color:#FF6475; font-size:8px; margin-right:8px;"></i> GA4 SEO Sales (Primary Source)</p><p class="box-value-white" style="font-size: 36px; margin: 0;">$ {int_ga4_sales:,.2f}</p>{format_cmp(int_ga4_sales, comp_ga4_sales, is_curr=True, dark_bg=True)}</div>
<div class="inner-box box-light" style="flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;"><p class="box-label text-muted" style="justify-content: center; margin-bottom: 8px;"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> Superset SEO Sales</p><p class="box-value-dark" style="font-size: 36px; margin: 0;">$ {int_super_sales:,.2f}</p>{format_cmp(int_super_sales, comp_super_sales, is_curr=True)}</div>
</div>
</div>
""", unsafe_allow_html=True)

        if date_col_gsc and not df_gsc_1.empty:
            gsc_metrics_list = ['点击（GSC）', '点击（非品牌词点击）', '点击（Blog）', '点击（非Blog）', '点击（非品牌词非Blog）', '点击（非品牌词非Blog非utm）']
            gsc_colors = ['#FF6475', '#42D2E6', '#FFB000', '#8B5CF6', '#2D235C', '#10B981']
            
            def get_gsc_clicks_sum_local(df_source, seg):
                if df_source is None or df_source.empty: return 0.0
                c_clk = f"{seg}_点击次数"
                if c_clk not in df_source.columns: c_clk = f"{seg}_点击" 
                if c_clk not in df_source.columns:
                    for c in df_source.columns:
                        if seg.replace(' ', '').replace('（', '(').replace('）', ')').lower() in str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower() and ('点击' in c or 'click' in c.lower()):
                            c_clk = c
                            break
                if c_clk not in df_source.columns: return 0.0
                vals = df_source[c_clk].fillna('').astype(str).str.replace(',', '', regex=False).str.replace('%', '', regex=False)
                return float(pd.to_numeric(vals, errors='coerce').fillna(0).sum())

            gsc_html = ""
            gsc_html += '<div class="soft-card">\n'
            gsc_html += '<h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;"><div class="icon-small bg-orange flex-center" style="justify-content:center;"><i class="fa-brands fa-google"></i></div> GSC Clicks Breakdown (Selected Interval)</h4>\n'
            gsc_html += '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">\n'
            
            for idx, m_name in enumerate(gsc_metrics_list):
                v1 = get_gsc_clicks_sum_local(df_gsc_1, m_name)
                v2 = get_gsc_clicks_sum_local(df_gsc_2, m_name) if enable_compare else 0
                c_hex = gsc_colors[idx]
                gsc_html += f'<div class="inner-box box-light">\n'
                gsc_html += f'<p class="box-label text-muted" style="margin-bottom:8px;"><i class="fa-solid fa-circle" style="color:{c_hex}; font-size:8px; margin-right:8px;"></i> {m_name}</p>\n'
                gsc_html += f'<p class="box-value-dark" style="margin: 0; font-size: 28px;">{v1:,.0f}</p>\n'
                gsc_html += f'{format_cmp(v1, v2)}\n'
                gsc_html += f'</div>\n'
                
            gsc_html += '</div></div>\n'
            st.markdown(gsc_html, unsafe_allow_html=True)

        if date_col_ai and not df_ai_1.empty:
            ai_metrics_cards = [
                ("AI Performance（GSC）展示", ['aiperformance(gsc)', 'aiperformance(总)', 'aiperformance'], 'imp', '#8B5CF6'),
                ("AI Performance（非Blog）展示", ['aiperformance(非blog)'], 'imp', '#42D2E6'),
                ("AI Performance（Blog）展示", ['aiperformance(blog)'], 'imp', '#FF6475'),
                ("AI Performance（GSC）点击", ['aiperformance(gsc)', 'aiperformance(总)', 'aiperformance'], 'clk', '#FFB000'),
                ("AI Performance（非Blog）点击", ['aiperformance(非blog)'], 'clk', '#10B981'),
                ("AI Performance（Blog）点击", ['aiperformance(blog)'], 'clk', '#2D235C')
            ]

            def get_ai_perf_sum_local(df_source, target_keys, metric_type='imp'):
                if df_source is None or df_source.empty: return 0.0
                suffixes = ['展示', 'impression', '曝光'] if metric_type == 'imp' else ['点击', 'click']
                def sum_col(col_name):
                    col_data = df_source[col_name]
                    if isinstance(col_data, pd.DataFrame): col_data = col_data.iloc[:, 0]
                    vals = col_data.fillna('').astype(str).str.replace(',', '', regex=False).str.replace('%', '', regex=False)
                    return float(pd.to_numeric(vals, errors='coerce').fillna(0).sum())
                # 第一轮：精准匹配「前缀_指标类型」
                for k in target_keys:
                    k_clean = str(k).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                    for c in df_source.columns:
                        c_clean = str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                        if c_clean.startswith(f"{k_clean}_"):
                            sub_part = c_clean.split('_', 1)[1]
                            if any(s in sub_part for s in suffixes):
                                return sum_col(c)
                # 第二轮：宽松兜底匹配（避免展示与点击互相串行）
                for k in target_keys:
                    k_clean = str(k).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                    for c in df_source.columns:
                        c_clean = str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower()
                        if k_clean in c_clean:
                            is_clk_col = ('点击' in c_clean or 'click' in c_clean)
                            if (metric_type == 'clk' and is_clk_col) or (metric_type == 'imp' and not is_clk_col):
                                return sum_col(c)
                return 0.0

            ai_perf_html = ""
            ai_perf_html += '<div class="soft-card">\n'
            ai_perf_html += '<h4 class="text-main" style="margin-top: 0; margin-bottom: 24px; display: flex; align-items: center; font-size:18px;"><div class="icon-small bg-purple flex-center" style="justify-content:center;"><i class="fa-solid fa-microchip"></i></div> AI Performance Breakdown (Selected Interval)</h4>\n'
            ai_perf_html += '<div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">\n'

            for m_name, target_keys, m_type, c_hex in ai_metrics_cards:
                v1_ai = get_ai_perf_sum_local(df_ai_1, target_keys, m_type)
                v2_ai = get_ai_perf_sum_local(df_ai_2, target_keys, m_type) if enable_compare else 0
                ai_perf_html += f'<div class="inner-box box-light" style="margin-right: 0;">\n'
                ai_perf_html += f'<p class="box-label text-muted" style="margin-bottom:8px;"><i class="fa-solid fa-circle" style="color:{c_hex}; font-size:8px; margin-right:8px;"></i> {m_name}</p>\n'
                ai_perf_html += f'<p class="box-value-dark" style="margin: 0; font-size: 28px;">{v1_ai:,.0f}</p>\n'
                ai_perf_html += f'{format_cmp(v1_ai, v2_ai)}\n'
                ai_perf_html += f'</div>\n'

            ai_perf_html += '</div></div>\n'
            st.markdown(ai_perf_html, unsafe_allow_html=True)

        col_ai, col_google = st.columns(2)
        with col_ai:
            st.markdown(f"""
<div class="soft-card" style="height: 100%;">
<p class="asset-card-title" style="margin-bottom:12px;"><span class="icon-small bg-purple flex-center" style="display:inline-flex; justify-content:center; margin-bottom:-4px;"><i class="fa-solid fa-robot"></i></span> GEO数据</p>
<div style="display: flex; margin-top:16px;">
<div class="inner-box box-deep"><p class="box-label" style="color:rgba(255,255,255,0.8);"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> GEO销售额（superset）</p><p class="box-value-white" style="margin: 0;">$ {geo_superset_sales:,.2f}</p>{format_cmp(geo_superset_sales, comp_geo_superset_sales, is_curr=True, dark_bg=True)}</div>
<div class="inner-box box-light"><p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#8B5CF6; font-size:8px; margin-right:8px;"></i> GEO销售额（GA4）</p><p class="box-value-dark" style="margin: 0;">$ {ai_sales:,.2f}</p>{format_cmp(ai_sales, comp_ai_sales, is_curr=True)}</div>
<div class="inner-box box-light"><p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#2D235C; font-size:8px; margin-right:8px;"></i> GEO流量（GA4）</p><p class="box-value-dark" style="margin: 0;">{ai_traffic:,.0f}</p>{format_cmp(ai_traffic, comp_ai_traffic)}</div>
</div>
</div>
""", unsafe_allow_html=True)
            
        with col_google:
            st.markdown(f"""
<div class="soft-card" style="height: 100%;">
<p class="asset-card-title" style="margin-bottom:12px;"><span class="icon-small bg-orange flex-center" style="display:inline-flex; justify-content:center; margin-bottom:-4px;"><i class="fa-brands fa-google"></i></span> Google Assets</p>
<div style="display: flex; margin-top:16px;">
<div class="inner-box box-light" style="flex: 1.2;"><p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#FFB000; font-size:8px; margin-right:8px;"></i> Indexing</p><p class="box-value-dark" style="margin: 0;">{google_index:,.0f}</p>{format_cmp(google_index, comp_google_index)}</div>
<div class="inner-box box-light"><p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#FF6475; font-size:8px; margin-right:8px;"></i> Backlinks</p><p class="box-value-dark" style="margin: 0;">{google_backlinks:,.0f}</p>{format_cmp(google_backlinks, comp_google_backlinks)}</div>
<div class="inner-box box-light"><p class="box-label text-muted"><i class="fa-solid fa-circle" style="color:#42D2E6; font-size:8px; margin-right:8px;"></i> Domains</p><p class="box-value-dark" style="margin: 0;">{google_domain:,.0f}</p>{format_cmp(google_domain, comp_google_domain)}</div>
</div>
</div>
""", unsafe_allow_html=True)

        # ==========================================
        # 6. 图表与明细 
        # ==========================================
        def hex_to_rgba(hex_color, alpha=0.1):
            hex_color = hex_color.lstrip('#')
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            return f'rgba({r}, {g}, {b}, {alpha})'

        def get_trend_series(possible_names, cols, is_curr=False):
            if isinstance(possible_names, str): possible_names = [possible_names]
            data = pd.DataFrame()
            for p in possible_names:
                target = p.replace(' ', '').lower()
                matched = df_de[df_de['Metric_Norm'] == target]
                if data.empty: matched = df_de[df_de['Metric_Norm'].str.contains(target, na=False)]
                if not matched.empty:
                    data = matched
                    break
            if not data.empty and cols:
                valid_cols = [c for c in cols if c in data.columns]
                if valid_cols:
                    vals = data[valid_cols].iloc[0].fillna('').astype(str).str.replace(',', '', regex=False)
                    if is_curr: vals = vals.str.replace('$', '', regex=False)
                    return pd.to_numeric(vals, errors='coerce').fillna(0).tolist()
            return []

        sales_metrics_options = ['GA4 SEO销售额', 'Superset SEO销售额', 'GEO销售额（superset）', 'GEO销售额（GA4）']
        sales_colors = {'GA4 SEO销售额': '#FF6475', 'Superset SEO销售额': '#FFB000', 'GEO销售额（superset）': '#10B981', 'GEO销售额（GA4）': '#8B5CF6'}

        traffic_metrics_options = ['SEO流量', 'SEO Blog 流量', 'SEO 站内流量', '网站总流量', 'AI Assistant 流量']
        traffic_colors = {'SEO流量': '#2D235C', 'SEO Blog 流量': '#42D2E6', 'SEO 站内流量': '#FF6475', '网站总流量': '#FFB000', 'AI Assistant 流量': '#8B5CF6'}
        
        font_style = dict(family="Poppins, sans-serif", color="#8E8CA7")
        dates1 = [date_mapping[d].strftime('%Y-%m-%d') for d in filtered_cols_1]
        dates2 = [date_mapping[d].strftime('%Y-%m-%d') for d in filtered_cols_2] if filtered_cols_2 else []
        
        # --- Sales Chart ---
        st.markdown("""
<div class="soft-card" style="padding: 16px 24px; margin-bottom: 16px; border-radius: 16px;">
    <div class="flex-center">
        <div class="icon-small bg-red flex-center" style="justify-content:center; margin-bottom: 0;">
            <i class="fa-solid fa-chart-area"></i>
        </div>
        <span class="text-main" style="font-weight:700; font-size:16px;">Sales Trend Breakdown</span>
    </div>
</div>
""", unsafe_allow_html=True)
        selected_sales_metrics = st.multiselect("Select Sales Metrics", sales_metrics_options, default=['GA4 SEO销售额'], label_visibility="collapsed", key="sales_sel")
        
        fig_sales = go.Figure()
        if selected_sales_metrics:
            for metric in selected_sales_metrics:
                color = sales_colors[metric]
                if metric == 'GEO销售额（superset）':
                    s_raw1 = df_geo_1['GEO_Sales'].tolist() if not df_geo_1.empty else []
                    d_agg1, s_trend1 = aggregate_trend(dates_geo1, s_raw1, freq, 'sum')
                    s_raw2 = df_geo_2['GEO_Sales'].tolist() if (enable_compare and not df_geo_2.empty) else []
                    _, s_trend2 = aggregate_trend(dates_geo2, s_raw2, freq, 'sum') if s_raw2 else ([], [])
                else:
                    if metric == 'GA4 SEO销售额': search_names = ['ga4seo销售额']
                    elif metric == 'GEO销售额（GA4）': search_names = ['aiassistant销售额']
                    else: search_names = ['supersetseo销售额']
                    
                    s_raw1 = get_trend_series(search_names, filtered_cols_1, True)
                    d_agg1, s_trend1 = aggregate_trend(dates1, s_raw1, freq, 'sum')
                    s_raw2 = get_trend_series(search_names, filtered_cols_2, True) if filtered_cols_2 else []
                    _, s_trend2 = aggregate_trend(dates2, s_raw2, freq, 'sum') if s_raw2 else ([], [])
                
                if not enable_compare:
                    fig_sales.add_trace(go.Scatter(x=d_agg1, y=s_trend1, mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white')), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.1)))
                else:
                    max_len = max(len(s_trend1), len(s_trend2))
                    prefix = "Day" if freq == 'D' else ("Week" if freq == 'W' else "Month")
                    x_axis = [f"{prefix} {j+1}" for j in range(max_len)]
                    
                    fig_sales.add_trace(go.Scatter(x=x_axis[:len(s_trend1)], y=s_trend1, mode='lines+markers', name=f'{metric} (Pri)', line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white'))))
                    fig_sales.add_trace(go.Scatter(x=x_axis[:len(s_trend2)], y=s_trend2, mode='lines+markers', name=f'{metric} (Cmp)', line=dict(color=color, width=3, dash='dash', shape='spline'), marker=dict(size=10)))
            
        fig_sales.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6', tickprefix="$"), legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
        st.plotly_chart(fig_sales, use_container_width=True)
        
        # --- Traffic Chart ---
        st.markdown("""
<div class="soft-card" style="padding: 16px 24px; margin-bottom: 16px; margin-top: 20px; border-radius: 16px;">
    <div class="flex-center">
        <div class="icon-small bg-blue flex-center" style="justify-content:center; margin-bottom: 0;">
            <i class="fa-solid fa-chart-line"></i>
        </div>
        <span class="text-main" style="font-weight:700; font-size:16px;">Traffic Breakdown</span>
    </div>
</div>
""", unsafe_allow_html=True)
        selected_traffic_metrics = st.multiselect("Select Traffic Metrics", traffic_metrics_options, default=['SEO流量'], label_visibility="collapsed", key="traf_sel")
        
        fig_traffic = go.Figure()
        if selected_traffic_metrics:
            for metric in selected_traffic_metrics:
                color = traffic_colors[metric]
                search_names = [metric.replace(' ', '').lower()]
                if metric == 'SEO Blog 流量': search_names = ['seoblog流量']
                elif metric == 'SEO 站内流量': search_names = ['seo站内流量']
                elif metric == '网站总流量': search_names = ['网站总流量']
                elif metric == 'AI Assistant 流量': search_names = ['aiassistant流量']
                elif metric == 'SEO流量': search_names = ['seo流量']

                t_raw1 = get_trend_series(search_names, filtered_cols_1)
                d_agg1, t_trend1 = aggregate_trend(dates1, t_raw1, freq, 'sum')
                
                if not enable_compare:
                    fig_traffic.add_trace(go.Scatter(x=d_agg1, y=t_trend1, mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white')), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.1)))
                else: 
                    t_raw2 = get_trend_series(search_names, filtered_cols_2) if filtered_cols_2 else []
                    _, t_trend2 = aggregate_trend(dates2, t_raw2, freq, 'sum') if t_raw2 else ([], [])
                    
                    max_len = max(len(t_trend1), len(t_trend2))
                    prefix = "Day" if freq == 'D' else ("Week" if freq == 'W' else "Month")
                    x_axis = [f"{prefix} {j+1}" for j in range(max_len)]
                    
                    fig_traffic.add_trace(go.Scatter(x=x_axis[:len(t_trend1)], y=t_trend1, mode='lines+markers', name=f'{metric} (Pri)', line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white'))))
                    fig_traffic.add_trace(go.Scatter(x=x_axis[:len(t_trend2)], y=t_trend2, mode='lines+markers', name=f'{metric} (Cmp)', line=dict(color=color, width=3, dash='dash', shape='spline'), marker=dict(size=10)))

        fig_traffic.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=0), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6'), legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
        st.plotly_chart(fig_traffic, use_container_width=True)

        if date_col_gsc and not df_gsc_1.empty:
            def clean_gsc(s):
                if pd.isna(s): return 0
                return pd.to_numeric(str(s).replace(',', '').replace('%', ''), errors='coerce')

            def get_gsc_clicks_series(df_source, seg):
                if df_source.empty: return []
                c_clk = f"{seg}_点击次数"
                if c_clk not in df_source.columns:
                    c_clk = f"{seg}_点击" 
                if c_clk not in df_source.columns:
                    for c in df_source.columns:
                        if seg.replace(' ', '').replace('（', '(').replace('）', ')').lower() in str(c).replace(' ', '').replace('（', '(').replace('）', ')').lower() and ('点击' in c or 'click' in c.lower()):
                            c_clk = c
                            break
                if c_clk in df_source.columns:
                    return df_source[c_clk].apply(clean_gsc).fillna(0).tolist()
                return []

            gsc_segments = ['点击（GSC）', '点击（非品牌词点击）', '点击（Blog）', '点击（非Blog）', '点击（非品牌词非Blog）', '点击（非品牌词非Blog非utm）']
            gsc_trend_colors = {
                '点击（GSC）': '#2D235C',
                '点击（非品牌词点击）': '#42D2E6',
                '点击（Blog）': '#FF6475',
                '点击（非Blog）': '#FFB000',
                '点击（非品牌词非Blog）': '#8B5CF6',
                '点击（非品牌词非Blog非utm）': '#10B981'
            }
            
            # --- GSC Clicks Trend ---
            st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)
            selected_gsc_metrics = st.multiselect("Select GSC Metrics", gsc_segments, default=['点击（GSC）'], label_visibility="collapsed", key="gsc_trend_sel")
            
            fig_gsc_trend = go.Figure()
            if selected_gsc_metrics and not df_gsc_1.empty:
                for metric in selected_gsc_metrics:
                    color = gsc_trend_colors[metric]
                    y_gsc1_raw = get_gsc_clicks_series(df_gsc_1, metric)
                    d_agg1, y_gsc1 = aggregate_trend(dates_g1, y_gsc1_raw, freq, 'sum')
                    
                    if not enable_compare:
                        fig_gsc_trend.add_trace(go.Scatter(x=d_agg1, y=y_gsc1, mode='lines+markers', name=metric, line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white')), fill='tozeroy', fillcolor=hex_to_rgba(color, 0.1)))
                    else:
                        y_gsc2_raw = get_gsc_clicks_series(df_gsc_2, metric) if not df_gsc_2.empty else []
                        _, y_gsc2 = aggregate_trend(dates_g2, y_gsc2_raw, freq, 'sum') if y_gsc2_raw else ([], [])
                        
                        max_len = max(len(y_gsc1), len(y_gsc2))
                        prefix = "Day" if freq == 'D' else ("Week" if freq == 'W' else "Month")
                        x_axis = [f"{prefix} {j+1}" for j in range(max_len)]
                        
                        fig_gsc_trend.add_trace(go.Scatter(x=x_axis[:len(y_gsc1)], y=y_gsc1, mode='lines+markers', name=f'{metric} (Pri)', line=dict(color=color, width=3, shape='spline'), marker=dict(size=12, color=color, line=dict(width=2.5, color='white'))))
                        fig_gsc_trend.add_trace(go.Scatter(x=x_axis[:len(y_gsc2)], y=y_gsc2, mode='lines+markers', name=f'{metric} (Cmp)', line=dict(color=color, width=3, dash='dash', shape='spline'), marker=dict(size=10)))
                
                fig_gsc_trend.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=10, b=10), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6'), legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                st.plotly_chart(fig_gsc_trend, use_container_width=True)
            
            # --- GSC Detailed Tabs ---
            gsc_tabs = st.tabs(gsc_segments)
                
            for i, tab in enumerate(gsc_tabs):
                with tab:
                    seg = gsc_segments[i]
                    c_clk = f"{seg}_点击次数"
                    c_imp = f"{seg}_展示"
                    c_ctr = f"{seg}_点击率"
                    c_pos = f"{seg}_排名"
                    
                    avail_cols = list(df_gsc.columns)
                    if c_clk not in avail_cols: c_clk = avail_cols[1] if len(avail_cols)>1 else avail_cols[-1]
                    if c_imp not in avail_cols: c_imp = avail_cols[2] if len(avail_cols)>2 else avail_cols[-1]
                    if c_ctr not in avail_cols: c_ctr = avail_cols[3] if len(avail_cols)>3 else avail_cols[-1]
                    if c_pos not in avail_cols: c_pos = avail_cols[4] if len(avail_cols)>4 else avail_cols[-1]
                    
                    with st.expander(f"⚙️ 数据列校准 (如当前无数据，请点此手动指定列)"):
                        c1, c2, c3, c4 = st.columns(4)
                        with c1: c_clk = st.selectbox("点击次数 (Clicks)", avail_cols, index=avail_cols.index(c_clk), key=f"clk_{i}")
                        with c2: c_imp = st.selectbox("展示 (Impressions)", avail_cols, index=avail_cols.index(c_imp), key=f"imp_{i}")
                        with c3: c_ctr = st.selectbox("点击率 (CTR)", avail_cols, index=avail_cols.index(c_ctr), key=f"ctr_{i}")
                        with c4: c_pos = st.selectbox("排名 (Position)", avail_cols, index=avail_cols.index(c_pos), key=f"pos_{i}")
                        
                    y_clk1_raw = df_gsc_1[c_clk].apply(clean_gsc).fillna(0).tolist()
                    y_imp1_raw = df_gsc_1[c_imp].apply(clean_gsc).fillna(0).tolist()
                    y_ctr1_raw = df_gsc_1[c_ctr].apply(clean_gsc).fillna(0).tolist()
                    y_pos1_raw = df_gsc_1[c_pos].apply(clean_gsc).fillna(0).tolist()

                    d_agg1, y_clk1 = aggregate_trend(dates_g1, y_clk1_raw, freq, 'sum')
                    _, y_imp1 = aggregate_trend(dates_g1, y_imp1_raw, freq, 'sum')
                    _, y_ctr1 = aggregate_trend(dates_g1, y_ctr1_raw, freq, 'mean')
                    _, y_pos1 = aggregate_trend(dates_g1, y_pos1_raw, freq, 'mean')

                    if not enable_compare:
                        fig_g1 = make_subplots(specs=[[{"secondary_y": True}]])
                        fig_g1.add_trace(go.Bar(x=d_agg1, y=y_clk1, name="点击次数", marker=dict(color='rgba(66, 210, 230, 0.65)', line=dict(color='#42D2E6', width=2))), secondary_y=False)
                        fig_g1.add_trace(go.Scatter(x=d_agg1, y=y_imp1, mode='lines+markers', name="展示", line=dict(color='#FF6475', width=3, shape='spline'), marker=dict(size=12, color='#FF6475', line=dict(width=2.5, color='white'))), secondary_y=True)
                        
                        fig_g1.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=30, b=0), height=280, legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                        fig_g1.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
                        fig_g1.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
                        st.plotly_chart(fig_g1, use_container_width=True)
                        
                        fig_g2 = make_subplots(specs=[[{"secondary_y": True}]])
                        fig_g2.add_trace(go.Scatter(x=d_agg1, y=y_ctr1, mode='lines+markers', name="点击率 (%)", line=dict(color='#22C55E', width=3, shape='spline'), marker=dict(size=12, color='#22C55E', line=dict(width=2.5, color='white'))), secondary_y=False)
                        fig_g2.add_trace(go.Scatter(x=d_agg1, y=y_pos1, mode='lines+markers', name="排名", line=dict(color='#8B5CF6', width=2, dash='dot', shape='spline'), marker=dict(size=10, color='#8B5CF6', line=dict(width=2, color='white'))), secondary_y=True)
                        
                        fig_g2.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=30, b=0), height=280, legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                        fig_g2.update_yaxes(autorange="reversed", secondary_y=True) 
                        fig_g2.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
                        fig_g2.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
                        st.plotly_chart(fig_g2, use_container_width=True)
                    else:
                        y_clk2_raw = df_gsc_2[c_clk].apply(clean_gsc).fillna(0).tolist() if not df_gsc_2.empty else []
                        y_imp2_raw = df_gsc_2[c_imp].apply(clean_gsc).fillna(0).tolist() if not df_gsc_2.empty else []
                        y_ctr2_raw = df_gsc_2[c_ctr].apply(clean_gsc).fillna(0).tolist() if not df_gsc_2.empty else []
                        y_pos2_raw = df_gsc_2[c_pos].apply(clean_gsc).fillna(0).tolist() if not df_gsc_2.empty else []
                        
                        _, y_clk2 = aggregate_trend(dates_g2, y_clk2_raw, freq, 'sum') if y_clk2_raw else ([], [])
                        _, y_imp2 = aggregate_trend(dates_g2, y_imp2_raw, freq, 'sum') if y_imp2_raw else ([], [])
                        _, y_ctr2 = aggregate_trend(dates_g2, y_ctr2_raw, freq, 'mean') if y_ctr2_raw else ([], [])
                        _, y_pos2 = aggregate_trend(dates_g2, y_pos2_raw, freq, 'mean') if y_pos2_raw else ([], [])

                        max_len = max(len(y_clk1), len(y_clk2))
                        prefix = "Day" if freq == 'D' else ("Week" if freq == 'W' else "Month")
                        x_axis = [f"{prefix} {j+1}" for j in range(max_len)]

                        fig_g1 = make_subplots(specs=[[{"secondary_y": True}]])
                        fig_g1.add_trace(go.Bar(x=x_axis[:len(y_clk1)], y=y_clk1, name="点击次数 (Pri)", marker=dict(color='rgba(66, 210, 230, 0.65)', line=dict(color='#42D2E6', width=2))), secondary_y=False)
                        fig_g1.add_trace(go.Bar(x=x_axis[:len(y_clk2)], y=y_clk2, name="点击次数 (Cmp)", marker=dict(color='rgba(142, 140, 167, 0.3)', line=dict(color='#8E8CA7', width=2))), secondary_y=False)
                        fig_g1.add_trace(go.Scatter(x=x_axis[:len(y_imp1)], y=y_imp1, mode='lines+markers', name="展示 (Pri)", line=dict(color='#FF6475', width=3, shape='spline'), marker=dict(size=12, color='#FF6475', line=dict(width=2.5, color='white'))), secondary_y=True)
                        fig_g1.add_trace(go.Scatter(x=x_axis[:len(y_imp2)], y=y_imp2, mode='lines+markers', name="展示 (Cmp)", line=dict(color='rgba(255, 100, 117, 0.5)', width=3, dash='dash', shape='spline'), marker=dict(size=10)), secondary_y=True)

                        fig_g1.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=30, b=0), height=280, legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                        fig_g1.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
                        fig_g1.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
                        st.plotly_chart(fig_g1, use_container_width=True)
                        
                        fig_g2 = make_subplots(specs=[[{"secondary_y": True}]])
                        fig_g2.add_trace(go.Scatter(x=x_axis[:len(y_ctr1)], y=y_ctr1, mode='lines+markers', name="点击率 (Pri)", line=dict(color='#22C55E', width=3, shape='spline'), marker=dict(size=12, color='#22C55E', line=dict(width=2.5, color='white'))), secondary_y=False)
                        fig_g2.add_trace(go.Scatter(x=x_axis[:len(y_ctr2)], y=y_ctr2, mode='lines+markers', name="点击率 (Cmp)", line=dict(color='rgba(34, 197, 94, 0.5)', width=3, dash='dash', shape='spline'), marker=dict(size=10)), secondary_y=False)
                        fig_g2.add_trace(go.Scatter(x=x_axis[:len(y_pos1)], y=y_pos1, mode='lines+markers', name="排名 (Pri)", line=dict(color='#8B5CF6', width=2, dash='dot', shape='spline'), marker=dict(size=10, color='#8B5CF6', line=dict(width=2, color='white'))), secondary_y=True)
                        fig_g2.add_trace(go.Scatter(x=x_axis[:len(y_pos2)], y=y_pos2, mode='lines+markers', name="排名 (Cmp)", line=dict(color='rgba(139, 92, 246, 0.5)', width=2, dash='dash', shape='spline'), marker=dict(size=8)), secondary_y=True)

                        fig_g2.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=30, b=0), height=280, legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                        fig_g2.update_yaxes(autorange="reversed", secondary_y=True) 
                        fig_g2.update_xaxes(showgrid=True, gridcolor='#F0F1F6')
                        fig_g2.update_yaxes(showgrid=True, gridcolor='#F0F1F6', secondary_y=False)
                        st.plotly_chart(fig_g2, use_container_width=True)

        if date_col_ai and not df_ai_1.empty:
            # --- AI Perf Chart ---
            st.markdown('<div style="margin-top:20px;"></div>', unsafe_allow_html=True)
            ai_metrics_options = [c for c in df_ai.columns if c != date_col_ai]
            selected_ai_metrics = st.multiselect("Select AI Metrics", ai_metrics_options, default=ai_metrics_options[:1] if ai_metrics_options else None, label_visibility="collapsed", key="ai_sel")
            
            fig_ai = go.Figure()
            if selected_ai_metrics:
                colors = ['#8B5CF6', '#42D2E6', '#FF6475', '#FFB000', '#22C55E']
                for idx, metric in enumerate(selected_ai_metrics):
                    c_color = colors[idx % len(colors)]
                    
                    def clean_ai(s):
                        if pd.isna(s): return 0
                        return pd.to_numeric(str(s).replace(',', '').replace('%', ''), errors='coerce')
                    
                    y_ai1_raw = df_ai_1[metric].apply(clean_ai).fillna(0).tolist()
                    d_agg1, y_ai1 = aggregate_trend(dates_a1, y_ai1_raw, freq, 'sum')
                    
                    if not enable_compare:
                        fig_ai.add_trace(go.Scatter(x=d_agg1, y=y_ai1, mode='lines+markers', name=metric, line=dict(color=c_color, width=3, shape='spline'), marker=dict(size=12, color=c_color, line=dict(width=2.5, color='white')), fill='tozeroy', fillcolor=hex_to_rgba(c_color, 0.1)))
                    else:
                        y_ai2_raw = df_ai_2[metric].apply(clean_ai).fillna(0).tolist() if not df_ai_2.empty else []
                        _, y_ai2 = aggregate_trend(dates_a2, y_ai2_raw, freq, 'sum') if y_ai2_raw else ([], [])
                        
                        max_len = max(len(y_ai1), len(y_ai2))
                        prefix = "Day" if freq == 'D' else ("Week" if freq == 'W' else "Month")
                        x_axis = [f"{prefix} {j+1}" for j in range(max_len)]
                        
                        fig_ai.add_trace(go.Scatter(x=x_axis[:len(y_ai1)], y=y_ai1, mode='lines+markers', name=f'{metric} (Pri)', line=dict(color=c_color, width=3, shape='spline'), marker=dict(size=12, color=c_color, line=dict(width=2.5, color='white'))))
                        fig_ai.add_trace(go.Scatter(x=x_axis[:len(y_ai2)], y=y_ai2, mode='lines+markers', name=f'{metric} (Cmp)', line=dict(color=c_color, width=3, dash='dash', shape='spline'), marker=dict(size=10)))
                
                fig_ai.update_layout(font=font_style, paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(l=0, r=0, t=30, b=0), height=350, xaxis=dict(showgrid=True, gridcolor='#F0F1F6'), yaxis=dict(showgrid=True, gridcolor='#F0F1F6'), legend=dict(orientation="h", y=1.12, x=0, xanchor="left", itemwidth=50))
                st.plotly_chart(fig_ai, use_container_width=True)
            elif df_ai_1.empty:
                st.info("所选时间段暂无 AI Performance 数据。")

        # ==========================================
        # 10. Raw Tables
        # ==========================================
        st.markdown("""
<div class="soft-card" style="padding: 16px 24px; margin-top: 30px; margin-bottom: 16px; border-radius: 16px;">
    <div class="flex-center">
        <div class="icon-small bg-gray flex-center" style="justify-content:center; margin-bottom: 0;">
            <i class="fa-solid fa-database"></i>
        </div>
        <span class="text-main" style="font-weight:700; font-size:16px;">Raw Data Matrix (Callie DE)</span>
    </div>
</div>
""", unsafe_allow_html=True)
        df_display = df_de[['Metric'] + filtered_cols_1].copy()
        df_display.columns = ['Metric'] + dates1
        df_display = df_display.set_index('Metric')
        st.dataframe(df_display, use_container_width=True, height=350)
        
        if date_col_gsc and not df_gsc_1.empty:
            st.markdown("""
<div class="soft-card" style="padding: 16px 24px; margin-top: 30px; margin-bottom: 16px; border-radius: 16px;">
    <div class="flex-center">
        <div class="icon-small bg-gray flex-center" style="justify-content:center; margin-bottom: 0;">
            <i class="fa-brands fa-google"></i>
        </div>
        <span class="text-main" style="font-weight:700; font-size:16px;">Raw Data Matrix (GSC)</span>
    </div>
</div>
""", unsafe_allow_html=True)
            st.dataframe(df_gsc_1, use_container_width=True, height=350)
            
        if date_col_ai and not df_ai_1.empty:
            st.markdown("""
<div class="soft-card" style="padding: 16px 24px; margin-top: 30px; margin-bottom: 16px; border-radius: 16px;">
    <div class="flex-center">
        <div class="icon-small bg-gray flex-center" style="justify-content:center; margin-bottom: 0;">
            <i class="fa-solid fa-microchip"></i>
        </div>
        <span class="text-main" style="font-weight:700; font-size:16px;">Raw Data Matrix (AI Performance)</span>
    </div>
</div>
""", unsafe_allow_html=True)
            st.dataframe(df_ai_1, use_container_width=True, height=350)

except Exception as e:
    st.error("Error occurred during rendering:")
    st.write(e)
