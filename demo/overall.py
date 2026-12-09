"""Tab kết quả toàn tập test. Chỉ đọc số đã lưu trong results/missing_gaps_v1, không tính lại."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import core
from i18n import tr

def models():
    """khóa trong CSV -> (tên hiển thị, màu)"""
    return {
        'sales_transformer': ('Sales Transformer', '#374151'),
        'fusion_sales': (tr('Chỉ lịch sử bán', 'Sales history only'), '#6b7280'),
        'full_training': (tr('Đa phương thức cơ bản', 'Basic multimodal'), '#e8710a'),
        'dropout_zero': ('Dropout 0.2', '#1f77b4'),
        'dropout_zero_p03': ('Dropout 0.3', '#2a9d57'),
        'dropout_learned': (tr('Mask học được', 'Learned mask'), '#8e44ad'),
    }


def scenarios():
    return {
        'full': tr('Đủ dữ liệu', 'Full data'), 'missing_image': tr('Mất ảnh', 'No image'),
        'missing_text': tr('Mất mô tả', 'No description'),
        'missing_image_text': tr('Mất ảnh và mô tả', 'No image, no description'),
        'partial_history_9': tr('Còn 9 tuần', '9 weeks left'), 'partial_history': tr('Còn 6 tuần', '6 weeks left'),
        'partial_history_3': tr('Còn 3 tuần', '3 weeks left'),
    }


def groups():
    return {'all': tr('Tất cả sản phẩm', 'All products'), 'active': tr('Chỉ sản phẩm còn bán', 'Still selling only'),
            'inactive': tr('Chỉ sản phẩm đã ngừng bán', 'Stopped selling only')}


METRICS = {'MAE': ('MAE_mean', '{:.4f}'), 'RMSE': ('RMSE_mean', '{:.4f}'), 'wMAPE (%)': ('wMAPE_mean', '{:.2f}')}
VIEWS = {'sum': ('💡 Tóm tắt', '💡 Summary'), 'rank': ('🏆 Ai sai ít nhất?', '🏆 Who errs least?'),
         'drop': ('📉 Thiếu dữ liệu hại thế nào?', '📉 Cost of missing data'),
         'sure': ('⚖️ Khác biệt có đáng tin?', '⚖️ Is the gap real?'), 'table': ('📋 Bảng số', '📋 Numbers')}


@st.cache_data
def load():
    return pd.read_csv(core.SUMMARY_CSV), pd.read_csv(core.SUMMARY_CSV.parent / 'paired_by_seed.csv')


def matrix_of(summary, group, column):
    """Bảng tình huống × mô hình. Mô hình chỉ dùng chuỗi bán: mất ảnh/mô tả bằng đủ dữ liệu."""
    part = summary[summary.group == group].set_index(['model', 'scenario'])[column]
    rows = {}
    for model, (label, _) in models().items():
        sales_only = model in ('sales_transformer', 'fusion_sales')
        rows[label] = [part[(model, 'full' if sales_only and s.startswith('missing') else s)] for s in scenarios()]
    return pd.DataFrame(rows, index=list(scenarios()))


def show(fig, height):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor='#fff')
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})


def verdict(paired, group, scenario, left, right):
    """Đọc kiểm định ghép cặp 3 seed -> (biểu tượng, câu kết luận, chênh MAE trung bình, số liệu từng seed)."""
    block = paired[(paired.group == group) & (paired.left_scenario == scenario)
                   & (paired.left == left) & (paired.right == right)].sort_values('seed')
    better, worse = int((block.CI95_high < 0).sum()), int((block.CI95_low > 0).sum())
    if better == 3:
        mark, words = '✅', tr('Tốt hơn rõ ràng', 'Clearly better')
    elif worse == 3:
        mark, words = '❌', tr('Kém hơn rõ ràng', 'Clearly worse')
    elif better == 2 and worse == 0:
        mark, words = '🟡', tr('Có vẻ tốt hơn, chưa chắc (2/3 lần huấn luyện)', 'Seems better, not certain (2 of 3 runs)')
    elif worse == 2 and better == 0:
        mark, words = '🟡', tr('Có vẻ kém hơn, chưa chắc (2/3 lần huấn luyện)', 'Seems worse, not certain (2 of 3 runs)')
    else:
        mark, words = '➖', tr('Chưa phân được hơn kém', 'No clear winner')
    return mark, words, float(block.MAE_difference.mean()), block


def summary_view(summary, paired, group):
    mae, names = matrix_of(summary, group, 'MAE_mean'), models()
    cards = [
        (tr('Ảnh và mô tả có giúp dự báo tốt hơn không?', 'Do images and descriptions improve the forecast?'),
         'full', 'full_training', 'sales_transformer',
         tr('Đủ dữ liệu · Đa phương thức cơ bản so với Sales Transformer',
            'Full data · Basic multimodal versus Sales Transformer')),
        (tr('Mất ảnh và mô tả: Dropout có giúp mô hình chịu được không?',
            'No image or description: does Dropout help the model cope?'),
         'missing_image_text', 'dropout_zero', 'full_training',
         tr('Dropout 0.2 so với Đa phương thức cơ bản', 'Dropout 0.2 versus Basic multimodal')),
        (tr('Chỉ còn 3 tuần lịch sử: Mask học được có hơn không?', 'Only 3 weeks of history: is the learned mask better?'),
         'partial_history_3', 'dropout_learned', 'sales_transformer',
         tr('Mask học được so với Sales Transformer', 'Learned mask versus Sales Transformer')),
    ]
    for number, (question, scenario, left, right, note) in enumerate(cards):
        mark, words, _, _ = verdict(paired, group, scenario, left, right)
        row = mae.loc[scenario]
        with st.container(border=True, key=f'model_card_summary_{number}'):
            st.markdown(f'#### {question}')
            st.markdown(f'### {mark} {words}')
            first, second = st.columns(2)
            for column, key, other in ((first, left, right), (second, right, None)):
                label = names[key][0]
                value = row[label]
                column.metric(tr(f'Sai số của {label}', f'{label} error'), f'{value:.3f}',
                              None if other is None
                              else f'{value - row[names[other][0]]:+.3f} {tr("so với bên kia", "vs the other")}',
                              delta_color='inverse')
            if left == 'dropout_learned':
                full = mae.loc['full']
                a, b = full[names[left][0]], full[names[right][0]]
                st.caption(tr(f'Đổi lại, khi đủ dữ liệu sai số của Mask học được là {a:.3f}, còn Sales Transformer là {b:.3f}.',
                              f'The trade-off: with full data the learned mask errs {a:.3f}, Sales Transformer {b:.3f}.'))
            st.caption(note + tr(' · sai số = số sản phẩm đoán lệch trung bình mỗi tuần, càng nhỏ càng tốt.',
                                 ' · error = average units missed per week, lower is better.'))


def ranking(summary, group, metric):
    column, fmt = METRICS[metric]
    names = scenarios()
    scenario = st.selectbox(tr('Chọn tình huống', 'Scenario'), list(names), format_func=names.get, key='rank_scenario')
    values = matrix_of(summary, group, column).loc[scenario].sort_values()
    gap = (values / values.iloc[0] - 1) * 100
    colors = dict(models().values())
    labels = [f'{fmt.format(v)}   ' + (tr('🥇 thấp nhất', '🥇 lowest') if i == 0 else f'(+{g:.1f}%)')
              for i, (v, g) in enumerate(zip(values, gap))]
    fig = go.Figure(go.Bar(y=values.index, x=values.values, orientation='h', text=labels, textposition='inside',
                           insidetextanchor='start', textfont=dict(color='#fff', size=13),
                           marker_color=[colors[m] for m in values.index]))
    fig.update_yaxes(autorange='reversed')
    fig.update_xaxes(rangemode='tozero', gridcolor='#e8ebf1',
                     title=tr(f'{metric} — thanh càng ngắn, đoán càng sát', f'{metric} — shorter bar is closer'))
    show(fig, 320)
    st.caption(tr('Phần trăm trong ngoặc: sai nhiều hơn mô hình đứng đầu bao nhiêu. Dưới khoảng 1% thường không đáng '
                  'kể; muốn chắc hãy xem mục “Khác biệt có đáng tin?”.',
                  'The percentage is how much more a model errs than the leader. Below about 1% usually does not matter; '
                  'check “Is the gap real?” to be sure.'))


def degradation(summary, group, metric):
    values = matrix_of(summary, group, METRICS[metric][0])
    change = ((values / values.loc['full'] - 1) * 100).drop(index='full')
    names = scenarios()
    st.session_state.setdefault('drop_scenario', 'missing_image_text')
    scenario = st.selectbox(tr('Khi mất gì?', 'What is missing?'), list(change.index), format_func=names.get,
                            key='drop_scenario')
    row = change.loc[scenario].sort_values()
    colors = ['#2a9d57' if v < 1 else '#e0a100' if v < 5 else '#c0392b' for v in row]
    fig = go.Figure(go.Bar(y=row.index, x=row.values, orientation='h', marker_color=colors,
                           hovertemplate='%{y}: %{x:+.1f}%<extra></extra>'))
    for label, v in row.items():
        text = (f'{tr("gần như không đổi", "almost unchanged")} ({round(v, 1) or 0.0:+.1f}%)'
                if abs(v) < 0.5 else f'{v:+.1f}%')
        fig.add_annotation(x=max(v, 0), y=label, text=text, showarrow=False, xanchor='left', xshift=6)
    fig.update_yaxes(autorange='reversed')
    fig.update_xaxes(title=tr(f'Sai số ({metric}) tăng thêm so với khi đủ dữ liệu', f'{metric} increase versus full data'),
                     ticksuffix='%', range=[min(-1.0, row.min() * 1.4), max(6.0, row.max() * 1.25)],
                     gridcolor='#e8ebf1')
    show(fig, 320)
    st.markdown(tr('🟢 dưới 1%: chịu được tốt  ·  🟡 1–5%: bị ảnh hưởng  ·  🔴 trên 5%: ảnh hưởng nặng',
                   '🟢 below 1%: copes well  ·  🟡 1–5%: affected  ·  🔴 above 5%: badly affected'))
    st.caption(tr('Đây là độ bền (so với chính mô hình đó), không phải độ chính xác. Mô hình chỉ dùng lịch sử bán '
                  'không đổi khi mất ảnh/mô tả vì vốn không dùng chúng.',
                  'This measures robustness (against the model itself), not accuracy. Sales-only models do not change '
                  'without images or text because they never use them.'))


def certainty(paired, group):
    st.markdown(tr('Một mô hình thấp hơn vài phần nghìn có thể chỉ do may rủi. Mục này kiểm tra điều đó trên '
                   '**3 lần huấn luyện** của mỗi mô hình.',
                   'A gap of a few thousandths can be pure luck. This checks it across **3 training runs** per model.'))
    names, labels = scenarios(), models()
    st.session_state.setdefault('pair_scenario', 'missing_image_text')
    scenario = st.selectbox(tr('Chọn tình huống', 'Scenario'), list(names), format_func=names.get, key='pair_scenario')
    pairs = [('dropout_zero', 'full_training'), ('full_training', 'sales_transformer'),
             ('dropout_zero', 'sales_transformer'), ('dropout_zero_p03', 'sales_transformer'),
             ('dropout_learned', 'sales_transformer')]
    fig, count = go.Figure(), 0
    for number, (left, right) in enumerate(pairs):
        mark, words, difference, block = verdict(paired, group, scenario, left, right)
        label, color = labels[left]
        with st.container(border=True, key=f'model_card_pair_{number}'):
            first, second = st.columns([1.2, 1])
            first.markdown(f'**{label}** {tr("so với", "vs")} *{labels[right][0]}*')
            second.markdown(f'{mark} **{words}**')
        pair = f'{label} vs {labels[right][0]}'
        fig.add_scatter(x=block.MAE_difference, y=[f'{pair} · {tr("lần", "run")} {i}' for i in (1, 2, 3)], mode='markers',
                        marker=dict(color=color, size=10),
                        error_x=dict(type='data', symmetric=False, array=block.CI95_high - block.MAE_difference,
                                     arrayminus=block.MAE_difference - block.CI95_low, thickness=2, color=color))
        count += len(block)
    with st.expander(tr('Xem chi tiết kỹ thuật (khoảng tin cậy 95%)', 'Technical detail (95% confidence intervals)')):
        fig.add_vline(x=0, line_color='#1c2433')
        fig.update_yaxes(autorange='reversed')
        fig.update_xaxes(title=tr('Chênh MAE: bên trái số 0 là mô hình đứng trước tốt hơn',
                                  'MAE difference: left of zero means the first model is better'), gridcolor='#e8ebf1')
        fig.update_layout(showlegend=False)
        show(fig, 90 + 26 * count)
        st.caption(tr('Paired block bootstrap theo sản phẩm × khối 2 tuần gốc, lặp 400 lần, riêng từng seed. '
                      'Chưa hiệu chỉnh đa kiểm định; tập test đã dùng lại nên đây là phân tích thăm dò.',
                      'Paired block bootstrap over product × 2-origin blocks, 400 resamples, per seed. No multiple-testing '
                      'correction; the test set has been reused, so this is exploratory.'))


def full_table(summary, group, metric):
    column, fmt = METRICS[metric]
    values = matrix_of(summary, group, column).rename(index=scenarios())
    low, high = float(values.min().min()) * 0.92, float(values.max().max()) * 1.03
    fig = go.Figure()
    for label, color in models().values():
        fig.add_bar(x=values.index, y=values[label], name=label, marker_color=color,
                    hovertemplate='%{x}<br>%{y:.4f}<extra>' + label + '</extra>')
    fig.update_layout(barmode='group', legend=dict(orientation='h', y=-0.18))
    fig.update_yaxes(range=[low, high], gridcolor='#e8ebf1',
                     title=tr(f'{metric} (trục bắt đầu từ {low:.2f})', f'{metric} (axis starts at {low:.2f})'))
    show(fig, 400)
    st.caption(tr('Cột càng thấp càng tốt. Trục không bắt đầu từ 0 để thấy được khác biệt, nên chênh lệch trông lớn '
                  'hơn thực tế. Bấm tên mô hình ở chú thích để ẩn/hiện.',
                  'Lower is better. The axis does not start at 0, so gaps look bigger than they are. Click a model in the '
                  'legend to hide or show it.'))
    st.dataframe(values.style.format(fmt).highlight_min(axis=1, color='#d9f0df'), width='stretch')
    st.caption(tr(f'{metric}; ô xanh là thấp nhất trong hàng.', f'{metric}; green is the lowest in the row.'))
    st.download_button(tr('⬇️ Tải bảng (CSV)', '⬇️ Download (CSV)'),
                       values.to_csv(index_label=tr('Tình huống', 'Scenario')).encode('utf-8-sig'),
                       file_name=f'results_{group}_{column}.csv', mime='text/csv')


def render():
    summary, paired = load()
    st.markdown(tr('##### Chấm điểm các mô hình trên toàn bộ tập kiểm tra', '##### Scoring the models on the whole test set'))
    st.session_state.setdefault('view', 'sum')
    view = st.segmented_control(tr('Bạn muốn biết gì?', 'What do you want to know?'), list(VIEWS), key='view',
                                format_func=lambda v: tr(*VIEWS[v])) or 'sum'
    metric, group_names = 'MAE', groups()
    with st.expander(tr('⚙️ Bộ lọc nâng cao (không bắt buộc)', '⚙️ Advanced filters (optional)')):
        group = st.radio(tr('Tính trên sản phẩm nào?', 'Which products?'), list(group_names), key='sample_group',
                         format_func=group_names.get, horizontal=True,
                         help=tr('Còn bán / ngừng bán xét theo 12 tuần trước mốc dự báo.',
                                 'Selling or stopped is judged on the 12 weeks before the forecast.'))
        if view in ('rank', 'drop', 'table'):
            metric = st.radio(tr('Cách đo sai số', 'Error measure'), list(METRICS), key='metric', horizontal=True,
                              help=tr('MAE: lệch trung bình mỗi tuần. RMSE: phạt nặng lần đoán sai lớn. '
                                      'wMAPE: tổng sai số chia tổng lượng bán.',
                                      'MAE: average weekly miss. RMSE: punishes large misses. '
                                      'wMAPE: total error over total sales.'))
    count = summary[(summary.group == group) & (summary.scenario == 'full')].n_predictions.iloc[0]
    st.caption(tr(f'Đang xem: {group_names[group].lower()} — ' + f'{int(count):,}'.replace(',', ' ')
                  + ' lượt dự báo, trung bình 3 lần huấn luyện.',
                  f'Showing: {group_names[group].lower()} — {int(count):,} forecasts, mean of 3 training runs.'))
    if view == 'sum':
        summary_view(summary, paired, group)
    elif view == 'rank':
        ranking(summary, group, metric)
    elif view == 'drop':
        degradation(summary, group, metric)
    elif view == 'sure':
        certainty(paired, group)
    else:
        full_table(summary, group, metric)
    st.caption(tr('Nguồn số: results/missing_gaps_v1. Tập kiểm tra đã được dùng nhiều lần nên các so sánh chỉ mang '
                  'tính thăm dò.',
                  'Source: results/missing_gaps_v1. The test set has been reused, so comparisons are exploratory.'))
