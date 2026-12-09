"""Demo minh họa dự báo khi thiếu dữ liệu. Chạy: streamlit run demo/app.py"""
import base64
import html
import random

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import core
import i18n
import overall as overall_tab
from i18n import tr

st.set_page_config(page_title=tr('Dự báo lượng bán thời trang', 'Fashion sales forecasting'), page_icon='🛍️',
                   layout='wide')

# Đổi ngôn ngữ làm Streamlit tạo lại widget; gán lại giá trị để lựa chọn của người dùng không bị mất.
for _key in ('lang', 'group', 'article', 'origin', 'scenario', 'chosen', 'overlay', 'show_actual',
             'rank_scenario', 'drop_scenario', 'pair_scenario', 'view', 'sample_group', 'metric'):
    if _key in st.session_state:
        st.session_state[_key] = st.session_state[_key]
st.session_state.setdefault('lang', 'vi')

# khóa trong core.MODELS -> (tên ngắn, màu, giải thích)
LOOK = {
    'Chỉ chuỗi bán (Fusion Sales)': (tr('Chỉ lịch sử bán', 'Sales history only'), '#6b7280',
                                     tr('Chỉ nhìn số lượng đã bán (Fusion Sales).', 'Looks at units sold only (Fusion Sales).')),
    'Đa phương thức, không Dropout': (tr('Đa phương thức cơ bản', 'Basic multimodal'), '#e8710a',
                                      tr('Dùng thêm ảnh và mô tả sản phẩm, không Dropout.',
                                         'Also uses product image and description, no Dropout.')),
    'Dropout p=0.2': ('Dropout 0.2', '#1f77b4', tr('Huấn luyện có che ngẫu nhiên 20% để quen với việc thiếu dữ liệu.',
                                                  'Trained with 20% random masking to get used to missing data.')),
    'Dropout p=0.3': ('Dropout 0.3', '#2a9d57', tr('Như trên, xác suất che 30%.', 'Same, with 30% masking.')),
    'Mask học được p=0.2': (tr('Mask học được', 'Learned mask'), '#8e44ad',
                            tr('Che 20%, dùng vector “bị thiếu” do mô hình tự học.',
                               '20% masking, with a learned “missing” vector.')),
}
SHORT = {k: v[0] for k, v in LOOK.items()}
DEFAULT_MODELS = [
    'Chỉ chuỗi bán (Fusion Sales)',
    'Đa phương thức, không Dropout',
    'Dropout p=0.2',
    'Mask học được p=0.2',
]

SCENARIO_EN = {
    'Đủ dữ liệu': 'Full data', 'Mất ảnh': 'No image', 'Mất mô tả': 'No description',
    'Mất ảnh và mô tả': 'No image, no description', 'Còn 9 tuần': '9 weeks left', 'Còn 6 tuần': '6 weeks left',
    'Còn 3 tuần': '3 weeks left',
}

# tên tình huống -> (có ảnh, có văn bản, số tuần lịch sử, khóa trong metrics_summary.csv)
SCENARIOS = {
    'Đủ dữ liệu': (True, True, 12, 'full'),
    'Mất ảnh': (False, True, 12, 'missing_image'),
    'Mất mô tả': (True, False, 12, 'missing_text'),
    'Mất ảnh và mô tả': (False, False, 12, 'missing_image_text'),
    'Còn 9 tuần': (True, True, 9, 'partial_history_9'),
    'Còn 6 tuần': (True, True, 6, 'partial_history'),
    'Còn 3 tuần': (True, True, 3, 'partial_history_3'),
}

st.markdown('''<style>
.stApp {background: linear-gradient(180deg,#eef2fb 0,#f7f8fc 380px,#f7f8fc 100%);}
.block-container {padding-top: 3.2rem; max-width: 1180px;}
.hero {position: relative; overflow: hidden; color:#fff; padding:26px 32px; border-radius:20px; margin-bottom:8px;
       background: linear-gradient(120deg,#0f2557 0%,#1f4f9e 55%,#5a4fcf 100%); box-shadow: 0 10px 28px rgba(25,50,120,.22);}
.hero:after {content:''; position:absolute; right:-60px; top:-90px; width:260px; height:260px; border-radius:50%;
             background: rgba(255,255,255,.09);}
.hero h1 {color:#fff; font-size:1.75rem; margin:0; padding:0;}
.hero p {margin:8px 0 14px; opacity:.9;}
.stat {display:inline-block; padding:4px 12px; margin:0 8px 4px 0; border-radius:999px; font-size:.8rem;
       background: rgba(255,255,255,.15); border:1px solid rgba(255,255,255,.22);}
.step {display:flex; align-items:center; gap:10px; margin:18px 0 6px; font-size:1.18rem; font-weight:700; color:#16233f;}
.step b {display:inline-flex; align-items:center; justify-content:center; width:30px; height:30px; border-radius:10px;
         color:#fff; font-size:.95rem; background: linear-gradient(135deg,#1f4f9e,#5a4fcf);}
.chip {display:inline-block; padding:3px 11px; border-radius:999px; font-size:.82rem; margin:0 6px 6px 0;}
.on {background:#e3f4e8; color:#17652f;} .off {background:#fde8e6; color:#a1281c;}
.tag {background:#eef0fb; color:#3b3f8f;}
.stTabs [data-baseweb="tab-list"] {gap:6px; background:#fff; padding:6px; border-radius:14px;
                                   box-shadow:0 2px 10px rgba(20,40,90,.07);}
.stTabs [data-baseweb="tab"] {border-radius:10px; padding:6px 18px; height:auto;}
.stTabs [aria-selected="true"] {background:#e9edfb;}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display:none;}
.stPlotlyChart {border-radius:14px; overflow:hidden; box-shadow:0 2px 12px rgba(20,40,90,.07);}
.stPlotlyChart .main-svg:first-of-type {background:#fff !important;}
[data-testid="stImage"] img {border-radius:12px; transition: transform .18s, box-shadow .18s;}
[data-testid="stImage"] img:hover {transform: translateY(-4px); box-shadow:0 8px 18px rgba(20,40,90,.18);}
.stButton > button {white-space: nowrap; padding-left: 0.45rem; padding-right: 0.45rem; border-radius:10px;}
.st-key-product_card, [class*="st-key-model_card"] {background:#fff; border-radius:14px;
                                                    box-shadow:0 2px 12px rgba(20,40,90,.07);}
.card-title {font-size: 0.9rem; font-weight: 600; line-height: 1.25; min-height: 2.25rem;}
.prod-name {font-size:1.15rem; font-weight:700; color:#16233f; margin-bottom:4px;}
.prod-sub {color:#6b7280; font-size:.82rem; margin-top:6px;}
.prod-img-wrap {position: relative; display: inline-block; width: 100%;}
.prod-img-wrap img {width: 100%; border-radius: 12px; display: block;}
.prod-img-masked img {opacity: 0.22; filter: grayscale(100%);}
.masked-overlay {position: absolute; inset: 0; display: flex; align-items: center; justify-content: center;
                 text-align: center; font-size: 0.78rem; font-weight: 600; color: #a1281c;
                 background: rgba(253,232,230,0.65); border-radius: 12px; padding: 6px;}
.no-local-img {border: 1px dashed #cbd5e1; border-radius: 8px; padding: 14px 10px; text-align: center;
               font-size: 0.8rem; color: #475569; background: #f8fafc;}
.desc-masked {text-decoration: line-through; color: #9ca3af;}
</style>''', unsafe_allow_html=True)


def step(number, title):
    st.markdown(f'<div class="step"><b>{number}</b>{title}</div>', unsafe_allow_html=True)


@st.cache_resource(show_spinner='Đang nạp dữ liệu và mô hình / Loading data and models…')
def resources():
    dm = core.load_data()
    articles = pd.read_csv(core.PROCESSED / 'selected_articles.csv', dtype={'article_id': str})
    summary = pd.read_csv(core.SUMMARY_CSV)
    return dm, core.load_models(dm), articles.set_index('article_id'), summary[summary.group == 'all']


try:
    dm, models, articles, overall = resources()
except FileNotFoundError as err:
    st.error(str(err))
    st.stop()

dataset = dm.test_dataset
position = {key: i for i, key in enumerate(dataset.article_ids)}
table = articles.loc[dataset.article_ids]
groups = table.product_group_name.value_counts()


def random_product():
    # Ưu tiên sản phẩm còn bán trong 12 tuần trước mốc (chỉ dùng lịch sử) để biểu đồ không toàn số 0.
    start = dataset.origins[st.session_state.get('origin', 0)]
    recent = dataset.sales[:, start - 12:start].sum(axis=1)
    selling = [dataset.article_ids[i] for i in np.flatnonzero(recent >= 60)]
    pictured = [a for a in selling if (core.ROOT / 'demo/images' / f'{a}.jpg').is_file()]
    key = random.choice(pictured or selling)
    st.session_state.group = table.product_group_name[key]
    st.session_state.article = key


_, lang_col = st.columns([5, 1.5])
lang_col.segmented_control('Ngôn ngữ / Language', ['vi', 'en'], key='lang', label_visibility='collapsed',
                           format_func={'vi': 'Tiếng Việt', 'en': 'English'}.get)
title = tr('Dự báo lượng bán thời trang khi thiếu dữ liệu', 'Fashion sales forecasting with missing data')
lead = tr('Chọn một sản phẩm, thử “làm mất” dữ liệu và xem dự báo 2 tuần tới thay đổi ra sao.',
          'Pick a product, “remove” some data and see how the two-week forecast changes.')
stats = ''.join(f'<span class="stat">{x}</span>' for x in (
    tr('🧾 Dữ liệu H&M', '🧾 H&M data'), tr('👕 7 974 sản phẩm', '👕 7,974 products'),
    tr('🧠 5 mô hình × 3 lần huấn luyện', '🧠 5 models × 3 training runs'),
    tr('📅 Dự báo 2 tuần', '📅 2-week horizon')))
st.markdown(f'<div class="hero"><h1>🛍️ {title}</h1><p>{lead}</p>{stats}</div>', unsafe_allow_html=True)

tab_forecast, tab_overall, tab_help = st.tabs([tr('🔮 Dự báo thử', '🔮 Try a forecast'),
                                               tr('📊 Kết quả toàn tập test', '📊 Full test results'),
                                               tr('❓ Cách đọc', '❓ How to read')])

with tab_forecast:
    step(1, tr('Chọn sản phẩm', 'Pick a product'))
    c1, c2, c3, c4 = st.columns([2.2, 3.7, 1.35, 1.75], vertical_alignment='bottom')
    group = c1.selectbox(tr('Nhóm hàng', 'Product group'), groups.index, key='group',
                         format_func=lambda g: f'{i18n.name(i18n.GROUPS, g)} ({groups[g]})')
    # Xếp theo tổng giao dịch giai đoạn train (không dùng tuần test).
    options = list(table[table.product_group_name == group].total_transactions.sort_values(ascending=False).index)
    if st.session_state.get('article') not in options:
        st.session_state.article = options[0]

    def product_label(a):
        if i18n.vi():
            return (f'{i18n.name(i18n.TYPES, table.product_type_name[a])} '
                    f'{i18n.name(i18n.COLOURS, table.colour_group_name[a]).lower()} · {table.prod_name[a]} · {a}')
        return f'{table.prod_name[a]} · {table.colour_group_name[a]} · {a}'

    article = c2.selectbox(tr('Sản phẩm (gõ tên hoặc mã để tìm)', 'Product (type a name or code)'), options,
                           key='article', format_func=product_label)
    origin = c3.selectbox(tr('Dự báo từ tuần', 'Forecast from week'), range(len(dataset.origins)), key='origin',
                          format_func=lambda i: dataset.weeks[dataset.origins[i]])
    c4.button(tr('🎲 Ngẫu nhiên', '🎲 Random'), on_click=random_product, width='stretch',
              help=tr('Chọn ngẫu nhiên một sản phẩm còn bán đều trong 12 tuần gần nhất.',
                      'Pick a random product that sold steadily in the last 12 weeks.'))

    # Dải ảnh: các sản phẩm bán chạy nhất của nhóm (theo giai đoạn train) để bấm chọn nhanh.
    gallery = [a for a in options if (core.ROOT / 'demo/images' / f'{a}.jpg').is_file()][:8]
    if gallery:
        st.caption(tr('Bán chạy trong nhóm này — bấm để chọn:', 'Best sellers in this group — click to pick:'))
        for column, key in zip(st.columns(8), gallery):
            column.image(str(core.ROOT / 'demo/images' / f'{key}.jpg'), width='stretch')
            column.button(tr('Đang xem', 'Viewing') if key == article else tr('Chọn', 'Pick'), key=f'pick_{key}',
                          width='stretch', type='primary' if key == article else 'secondary',
                          on_click=st.session_state.__setitem__, args=('article', key))

    active_scenario = st.session_state.get('scenario', 'Đủ dữ liệu') or 'Đủ dữ liệu'
    card_has_image, card_has_text, _, _ = SCENARIOS[active_scenario]

    info = table.loc[article]
    with st.container(border=True, key='product_card'):
        image_path = core.ROOT / 'demo/images' / f'{article}.jpg'
        image_col, text_col = st.columns([1.1, 5])
        if image_path.is_file():
            b64 = base64.b64encode(image_path.read_bytes()).decode('ascii')
            masked_cls = '' if card_has_image else ' prod-img-masked'
            overlay_html = '' if card_has_image else f'<div class="masked-overlay">{tr("✗ Ảnh đã che<br>khỏi mô hình", "✗ Image hidden<br>from the model")}</div>'
            image_col.markdown(
                f'<div class="prod-img-wrap{masked_cls}"><img src="data:image/jpeg;base64,{b64}" alt="{article}">'
                f'{overlay_html}</div>',
                unsafe_allow_html=True,
            )
        else:
            note = (tr('Chưa tải tệp ảnh cục bộ<br><small>(mô hình vẫn dùng vector ảnh trích sẵn)</small>',
                       'No local image file<br><small>(the model still uses its precomputed image vector)</small>')
                    if card_has_image else '<span style="color:#a1281c;font-weight:600">'
                    + tr('✗ Ảnh đã che khỏi mô hình', '✗ Image hidden from the model') + '</span>')
            image_col.markdown(f'<div class="no-local-img">{note}</div>', unsafe_allow_html=True)

        tags = ''.join(f'<span class="chip tag">{html.escape(str(v))}</span>' for v in (
            i18n.name(i18n.TYPES, info.product_type_name), i18n.name(i18n.COLOURS, info.colour_group_name),
            i18n.name(i18n.LINES, info.index_group_name)))
        english = info.detail_desc if isinstance(info.detail_desc, str) else ''
        note = ''
        if not english:
            detail = tr('Không có mô tả.', 'No description.')
        elif not i18n.vi():
            detail = english
        elif english in i18n.DESCRIPTIONS:
            detail = i18n.DESCRIPTIONS[english]
            note = 'Bản dịch để hiển thị; mô hình đọc mô tả gốc tiếng Anh.'
        else:
            detail = english
            note = 'Sản phẩm này chưa có bản dịch, đang hiện mô tả gốc tiếng Anh.'
        desc_html = html.escape(detail)
        if not card_has_text:
            desc_html = (f'<span class="desc-masked">{desc_html}</span> <span class="chip off">'
                         + tr('✗ Mô tả đã che khỏi mô hình', '✗ Description hidden from the model') + '</span>')
        title_text = (f'{i18n.name(i18n.TYPES, info.product_type_name)} · {info.prod_name}'
                      if i18n.vi() else info.prod_name)
        text_col.markdown(f'<div class="prod-name">{html.escape(title_text)}</div>{tags}<br>{desc_html}'
                          f'<div class="prod-sub">{note}</div>', unsafe_allow_html=True)

    step(2, tr('Chọn tình huống thiếu dữ liệu', 'Choose what is missing'))
    st.session_state.setdefault('scenario', 'Đủ dữ liệu')
    scenario_name = st.segmented_control(tr('Tình huống', 'Scenario'), list(SCENARIOS), key='scenario',
                                         format_func=lambda x: tr(x, SCENARIO_EN[x]),
                                         label_visibility='collapsed') or 'Đủ dữ liệu'
    has_image, has_text, keep, summary_key = SCENARIOS[scenario_name]
    chips = [(tr('Ảnh sản phẩm', 'Product image'), has_image), (tr('Mô tả sản phẩm', 'Description'), has_text),
             (tr(f'Lịch sử bán: {keep}/12 tuần', f'Sales history: {keep}/12 weeks'), keep == 12)]
    st.markdown(''.join(f'<span class="chip {"on" if ok else "off"}">{"✓" if ok else "✗"} {label}</span>'
                        for label, ok in chips), unsafe_allow_html=True)

    st.session_state.setdefault('chosen', DEFAULT_MODELS)
    chosen = st.pills(tr('Mô hình muốn so sánh', 'Models to compare'), list(LOOK), selection_mode='multi',
                      key='chosen', format_func=SHORT.get)
    if not chosen:
        st.info(tr('Hãy chọn ít nhất một mô hình.', 'Pick at least one model.'))
    else:
        sample, batches = core.one_sample(dataset, position[article], origin)
        history = sample['history'].squeeze(-1).numpy()
        actual = sample['target'].numpy()
        start = dataset.origins[origin]
        past, future = dataset.weeks[start - 12:start], dataset.weeks[start:start + 2]
        weeks_all = [*past, *future]
        config = {'image': has_image, 'text': has_text, 'history_keep_weeks': keep}
        results = {}
        for name in chosen:
            cur_preds = core.predict(models[name], batches, config)[:, 0]
            full_preds = (cur_preds if scenario_name == 'Đủ dữ liệu'
                          else core.predict(models[name], batches, {'history_keep_weeks': 12})[:, 0])
            results[name] = (cur_preds, full_preds)

        step(3, tr('Kết quả', 'Results'))
        st.session_state.setdefault('show_actual', True)
        show_actual = st.toggle(tr('Hiện giá trị thực tế', 'Show actual sales'), key='show_actual',
                                help=tr('Tắt để đoán trước, rồi bật lên đối chiếu.', 'Turn off to guess first, then check.'))
        # Biểu đồ 1: chỉ lịch sử (và thực tế). Dự báo của các mô hình tách sang biểu đồ cột bên dưới
        # để không chồng lên nhau. Vùng tô đặt phía dưới đường (layer='below') để đường không bị mờ.
        st.markdown(tr('**Lịch sử bán 12 tuần**', '**12-week sales history**'))
        # Chỉ chồng đúng một đường dự báo lên biểu đồ lịch sử để dễ so với thực tế.
        st.session_state.setdefault('overlay', 'Dropout p=0.2')
        overlay = st.selectbox(tr('Chọn một mô hình để vẽ đường dự báo cạnh đường thực tế',
                                  'Pick one model to draw next to the actual line'), list(LOOK),
                               format_func=SHORT.get, key='overlay')
        overlay_seeds = (results[overlay][0] if overlay in results
                         else core.predict(models[overlay], batches, config)[:, 0])
        overlay_mean = overlay_seeds.mean(axis=0)
        fig = go.Figure()
        n_hidden = 12 - keep
        if n_hidden > 0:
            fig.add_vrect(x0=-0.45, x1=n_hidden - 0.5, fillcolor='#fde8e6', line_width=0, layer='below',
                          annotation_text=tr('Mô hình không thấy', 'Hidden from model'), annotation_position='top left')
            fig.add_scatter(x=list(range(n_hidden + 1)), y=history[:n_hidden + 1], mode='lines',
                            line=dict(color='#9ca3af', width=2, dash='dash'), showlegend=False, hoverinfo='skip')
            fig.add_scatter(x=list(range(n_hidden)), y=history[:n_hidden], mode='markers',
                            name=tr('Lịch sử bị che', 'Hidden history'), marker=dict(color='#9ca3af', size=8))
        fig.add_scatter(x=list(range(n_hidden, 12)), y=history[n_hidden:], mode='lines+markers',
                        name=tr('Đã bán (mô hình thấy)', 'Sold (seen by model)'), line=dict(color='#1c2433', width=3),
                        marker=dict(color='#1c2433', size=8))
        fig.add_vrect(x0=11.5, x1=13.45, fillcolor='#e8eefb', line_width=0, layer='below',
                      annotation_text=tr('Tuần dự báo', 'Forecast weeks'), annotation_position='top left')
        if show_actual:
            fig.add_scatter(x=[11, 12, 13], y=[history[-1], *actual], mode='lines+markers+text', name=tr('Thực tế', 'Actual'),
                            text=['', *(f'{v:,.0f}' for v in actual)],
                            textposition=['top center'] + ['bottom center' if f >= a else 'top center'
                                                           for f, a in zip(overlay_mean, actual)],
                            textfont=dict(color='#c0392b', size=13),
                            line=dict(color='#c0392b', width=2.5, dash='dot'),
                            marker=dict(symbol=['circle', 'star', 'star'], size=[1, 14, 14], color='#c0392b'))
        fig.add_scatter(x=[11, 12, 13], y=[history[-1], *overlay_mean], mode='lines+markers+text',
                        name=f'{tr("Dự báo", "Forecast")}: {SHORT[overlay]}', line=dict(color=LOOK[overlay][1], width=3),
                        marker=dict(symbol='square', size=[1, 11, 11], color=LOOK[overlay][1]),
                        text=['', *(f'{v:,.1f}' for v in overlay_mean)], textposition=['top center'] + ['top center' if not show_actual or f >= a else 'bottom center'
                                                       for f, a in zip(overlay_mean, actual)],
                        textfont=dict(color=LOOK[overlay][1], size=13))
        fig.update_layout(
            height=340, margin=dict(l=10, r=10, t=20, b=10), hovermode='x unified',
            yaxis_title=tr('Số lượng / tuần', 'Units / week'),
            xaxis=dict(tickmode='array', tickvals=list(range(14)), ticktext=weeks_all, range=[-0.55, 13.55]),
            plot_bgcolor='#fff', legend=dict(orientation='h', y=-0.22),
        )
        fig.update_yaxes(gridcolor='#e8ebf1', rangemode='tozero')
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})

        st.markdown(tr('**Dự báo của từng mô hình cho 2 tuần tới**', '**Each model’s forecast for the next 2 weeks**'))
        bars = go.Figure()
        if show_actual:
            bars.add_bar(x=future, y=actual, name=tr('Thực tế', 'Actual'), marker_color='#c0392b',
                         text=[f'{v:,.0f}' for v in actual], textposition='inside', insidetextanchor='start')
        for name, (seeds, _) in results.items():
            label, color, _ = LOOK[name]
            mean = seeds.mean(axis=0)
            bars.add_bar(x=future, y=mean, name=label, marker_color=color,
                         text=[f'{v:,.1f}' for v in mean], textposition='inside', insidetextanchor='start',
                         error_y=dict(type='data', symmetric=False, array=seeds.max(0) - mean,
                                      arrayminus=mean - seeds.min(0), thickness=1.2, color='#1c2433'))
        bars.update_layout(
            height=340, margin=dict(l=10, r=10, t=10, b=10), barmode='group', bargap=0.22, bargroupgap=0.06,
            yaxis_title=tr('Số lượng / tuần', 'Units / week'), xaxis=dict(type='category'), plot_bgcolor='#fff',
            legend=dict(orientation='h', y=-0.15), uniformtext=dict(minsize=11, mode='show'),
        )
        bars.update_traces(textangle=0, textfont_color='#fff')
        bars.update_yaxes(gridcolor='#e8ebf1', rangemode='tozero')
        st.plotly_chart(bars, use_container_width=True, config={'displayModeBar': False})

        columns = st.columns(len(chosen))
        for column, (name, (seeds, full)) in zip(columns, results.items()):
            mean = seeds.mean(0)
            change = mean.sum() - full.mean(0).sum()
            err_weekly = float(np.abs(mean - actual).mean())
            with column.container(border=True, key=f'model_card_{list(LOOK).index(name)}'):
                st.markdown(
                    f'<div class="card-title" title="{html.escape(LOOK[name][0])}">'
                    f'<span style="color:{LOOK[name][1]}">■</span> {html.escape(LOOK[name][0])}</div>',
                    unsafe_allow_html=True,
                )
                st.metric(tr('Tổng 2 tuần tới', 'Next 2 weeks'), f'{mean.sum():,.1f}',
                          None if scenario_name == 'Đủ dữ liệu' else f'{change:+,.1f} {tr("vs đủ DL", "vs full data")}',
                          delta_color='off')
                if show_actual:
                    st.caption(tr(f'Lệch thực tế: **{err_weekly:,.1f}** / tuần', f'Off by **{err_weekly:,.1f}** / week'))
        if show_actual:
            st.caption(tr(f'Thực tế 2 tuần: **{actual.sum():,.0f}** (sai số trên thẻ tính theo dự báo trung bình '
                          '3 seed). Đây chỉ là một sản phẩm, một thời điểm; muốn biết mô hình nào tốt hơn hãy xem tab '
                          '“Kết quả toàn tập test”.',
                          f'Actual 2-week sales: **{actual.sum():,.0f}** (card errors use the 3-seed mean forecast). '
                          'This is one product at one point in time; to compare models see “Full test results”.'))
        with st.expander(tr('Xem số chi tiết từng tuần', 'Weekly numbers')):
            model_col, total_col = tr('Mô hình', 'Model'), tr('Tổng 2 tuần', '2-week total')
            rows = [{model_col: LOOK[n][0], future[0]: s.mean(0)[0], future[1]: s.mean(0)[1], total_col: s.mean(0).sum()}
                    for n, (s, _) in results.items()]
            if show_actual:
                rows.append({model_col: tr('Thực tế', 'Actual'), future[0]: actual[0], future[1]: actual[1],
                             total_col: actual.sum()})
            st.dataframe(pd.DataFrame(rows).round(2), hide_index=True, width='stretch')

with tab_overall:
    overall_tab.render()

with tab_help:
    st.markdown(tr('##### Các mô hình', '##### Models'))
    for label, color, text in LOOK.values():
        st.markdown(f'<span style="color:{color}">■</span> **{label}** — {text}', unsafe_allow_html=True)
    st.markdown(tr('''
##### Trên biểu đồ
- Đường đen liền: số đã bán trong các tuần lịch sử mà mô hình được phép quan sát.
- Đường xám nét đứt trên nền đỏ: phần lịch sử bị che khỏi mô hình trong tình huống cắt ngắn lịch sử.
- Đường đỏ chấm có ngôi sao: số bán thực tế của 2 tuần được dự báo.
- Đường có ô vuông: dự báo của một mô hình bạn chọn ngay trên biểu đồ lịch sử.
- Biểu đồ cột: mỗi màu là một mô hình, cột đỏ là thực tế; cột là trung bình 3 lần huấn luyện (seed), vạch đứng là khoảng giữa giá trị nhỏ nhất và lớn nhất của 3 seed.

##### Giới hạn
Đây là minh họa trên dữ liệu lịch sử H&M (2020-W27 đến W38), không phải hệ thống vận hành thực tế.
Số liệu là lượng bán quan sát được, không có tồn kho, nên không phản ánh nhu cầu bị mất do hết hàng.
''', '''
##### On the charts
- Solid dark line: units sold in the history weeks the model is allowed to see.
- Grey dashed line on red: history hidden from the model in the shortened-history scenarios.
- Red dotted line with stars: actual sales in the 2 forecast weeks.
- Line with squares: forecast of the one model you picked on the history chart.
- Bar chart: one colour per model, red is actual; bars are the mean of 3 training runs (seeds), whiskers span the minimum and maximum of the 3 seeds.

##### Limits
This is an illustration on historical H&M data (2020-W27 to W38), not a production system.
The numbers are observed sales without stock levels, so lost demand from stock-outs is not captured.
'''))
