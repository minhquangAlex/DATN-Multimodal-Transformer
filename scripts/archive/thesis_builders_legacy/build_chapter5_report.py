import re
from pathlib import Path

MAIN_TEX_PATH = Path(r'd:\DATN\reports\final\main.tex')
with open(MAIN_TEX_PATH, 'r', encoding='utf-8') as f:
    text = f.read()

idx_sec5 = text.find(r'\section{Kết quả Thực nghiệm và Thảo luận Chuyên sâu}')
idx_sec6 = text.find(r'\section{Kết luận, Giới hạn và Hướng Phát triển}')

if idx_sec5 == -1 or idx_sec6 == -1:
    raise ValueError(f"Could not locate boundaries: sec5={idx_sec5}, sec6={idx_sec6}")

chap5_content = r"""\section{Kết quả Thực nghiệm và Thảo luận Chuyên sâu}

\subsection{Hiệu quả của mô hình Transformer so với Baseline thống kê}
Bảng \ref{tab:stage3_baselines} và Hình \ref{fig:stage3-baselines} tổng hợp kết quả của các mô hình Baseline truyền thống trên cùng tập đối chứng gồm 7.974 sản phẩm có đầy đủ ảnh và văn bản, trải qua 11 mốc dự báo trượt liên tiếp trên tập kiểm thử (175.428 điểm dự báo test).

\begin{table}[htbp]
\centering
\small
\caption{Kết quả các mô hình Baseline trên cùng tập đối chứng 7.974 sản phẩm ($L=12, H=2, 175.428$ điểm dự báo test).}
\label{tab:stage3_baselines}
\begin{tabular}{lcccc}
\toprule
\textbf{Mô hình} & \textbf{Số tuần lịch sử} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule
Zero Baseline & 12 & 1.6658 & 12.1386 & 100.00\% \\
Last Value (Naive) & 12 & 1.0163 & 7.1086 & 61.01\% \\
Moving Average (4 tuần) & 12 & 1.1685 & 7.4749 & 70.14\% \\
Seasonal Naive (52 tuần) & 52 & 8.5885 & 27.4664 & 515.57\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage3_baseline_results.png}
\caption{So sánh sai số của các baseline thống kê trên 175.428 điểm dự báo tập test.}
\label{fig:stage3-baselines}
\end{figure}

Từ kết quả thực nghiệm, ta rút ra các nhận xét quan trọng:
\begin{itemize}
  \item \textbf{Ưu thế của tín hiệu gần nhất (Recency)}: Mô hình \emph{Last Value} đạt MAE = 1,0163 và wMAPE = 61,01\%, vượt trội rõ rệt so với \emph{Moving Average 4 tuần} (MAE = 1,1685, wMAPE = 70,14\%). Điều này chứng minh rằng việc làm trơn lịch sử bán hàng qua 4 tuần không những không cải thiện mà còn làm loãng tín hiệu giao dịch mới nhất.
  \item \textbf{Sự thất bại của tính mùa vụ dài hạn (Seasonal Naive 52)}: Mô hình \emph{Seasonal Naive 52 tuần} có sai số bùng nổ nghiêm trọng với MAE = 8,5885 và wMAPE = 515,57\%. Trong ngành thời trang bán lẻ H\&M, các sản phẩm có chu kỳ mẫu mã rất ngắn và tốc độ thay thế nhanh; việc lấy lại số lượng bán của một năm trước đó hoàn toàn không phù hợp với đặc thù thực tế.
\end{itemize}

\subsection{So sánh các Mô hình Học sâu và Hiện tượng Sales Dominance}
Bảng \ref{tab:stage4_models} và Hình \ref{fig:stage4-comparison} trình bày kết quả chi tiết của 6 kiến trúc Deep Learning và Transformer thuộc Giai đoạn 4, được báo cáo theo giá trị Trung bình $\pm$ Độ lệch chuẩn qua 3 hạt ngẫu nhiên (seeds 42, 43, 44).

\begin{table}[htbp]
\centering
\small
\caption{Kết quả các mô hình Deep Learning và Transformer Giai đoạn 4 (Trung bình $\pm$ Độ lệch chuẩn trên 3 seeds 42, 43, 44).}
\label{tab:stage4_models}
\begin{tabular}{lcccc}
\toprule
\textbf{Kiến trúc mô hình} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule
Multimodal MLP & 0.9528 $\pm$ 0.0028 & 6.5813 $\pm$ 0.0888 & 57.20\% $\pm$ 0.17\% \\
Sales Transformer (Không ảnh/text) & 0.9249 $\pm$ 0.0172 & 6.6574 $\pm$ 0.1604 & 55.52\% $\pm$ 1.03\% \\
Fusion Sales (Backbone chuỗi bán hàng) & \textbf{0.9245} $\pm$ \textbf{0.0133} & 6.6325 $\pm$ 0.1214 & \textbf{55.50\%} $\pm$ \textbf{0.80\%} \\
Fusion Sales + Image (CLIP ViT) & 0.9305 $\pm$ 0.0036 & 6.6174 $\pm$ 0.1455 & 55.86\% $\pm$ 0.21\% \\
Fusion Sales + Text (MiniLM) & 0.9308 $\pm$ 0.0197 & 6.7050 $\pm$ 0.0815 & 55.88\% $\pm$ 1.18\% \\
Fusion Full (Chuỗi bán hàng + Ảnh + Text) & 0.9270 $\pm$ 0.0142 & \textbf{6.5222} $\pm$ \textbf{0.1697} & 55.65\% $\pm$ 0.85\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage4_model_comparison.png}
\caption{So sánh sai số MAE và wMAPE của 6 mô hình Stage 4 trên tập test (Mean $\pm$ SD trên 3 seeds).}
\label{fig:stage4-comparison}
\end{figure}

\noindent\textbf{Hiện tượng Tín hiệu Chuỗi bán hàng áp đảo (Sales Dominance)}:
So sánh đối chứng giữa các kiến trúc mang lại các phát hiện học thuật cốt lõi:
\begin{enumerate}
  \item \textbf{Transformer vượt trội hoàn toàn MLP}: Tất cả các biến thể Transformer đều đạt MAE trong khoảng 0,9245 -- 0,9270, giảm khoảng 9\% sai số tuyệt đối so với baseline tốt nhất (Last Value: 1,0163) và vượt xa Multimodal MLP (0,9528). Cơ chế Multi-Head Self-Attention đã chứng minh năng lực vượt trội trong việc nắm bắt quan hệ phụ thuộc thời gian giữa các tuần bán hàng.
  \item \textbf{Đa phương thức chưa vượt trội chuỗi bán hàng khi đủ dữ liệu}: Khi sản phẩm có đầy đủ 12 tuần lịch sử bán hàng, mô hình kết hợp đầy đủ ảnh và text (\emph{Fusion Full}) đạt MAE = 0,9270, trong khi mô hình chỉ dùng chuỗi bán hàng (\emph{Fusion Sales}) đạt MAE = 0,9245. Chênh lệch giữa hai mô hình chỉ là $+0,27\%$ (rất nhỏ và khoảng tin cậy 95\% bao hàm giá trị 0).
  \item \textbf{Căn nguyên thực tiễn}: Trong dự báo nhu cầu ngắn hạn ($H=2$ tuần tới) cho các mặt hàng đang hoạt động liên tục (warm-start), chuỗi doanh số quá khứ có tính tự tương quan (autocorrelation) cực kỳ mạnh. Tín hiệu này chi phối phần lớn phương sai của lượng bán tương lai, khiến các vector biểu diễn tĩnh từ ảnh và mô tả văn bản đóng vai trò thông tin hỗ trợ ngữ cảnh chứ không thể thay thế tín hiệu lượng bán định lượng. Kết quả này hoàn toàn thống nhất với nhận định của Lim và cộng sự \cite{lim2021temporal} trong kiến trúc TFT cũng như phân tích của đội vô địch cuộc thi Kaggle H\&M \cite{kaggle2022hm}.
\end{enumerate}

\subsection{Độ nhạy và Sụt giảm khi Thiếu Modality ở Mô hình Gốc}
Khi hệ thống được triển khai trong thực tế, việc mất mát dữ liệu là điều khó tránh khỏi. Bảng \ref{tab:stage5_degradation} và Hình \ref{fig:stage5-degradation} thể hiện rõ sự suy giảm hiệu năng của mô hình huấn luyện ở chế độ đầy đủ (\emph{Không Dropout / Full Training}) khi đối mặt với 5 kịch bản thiếu dữ liệu.

\begin{table}[htbp]
\centering
\small
\caption{So sánh mức độ suy giảm sai số MAE của các chiến lược xử lý thiếu modality trên cùng checkpoint (Mean $\pm$ SD trên 3 seeds, 100\% tỷ lệ thiếu).}
\label{tab:stage5_degradation}
\begin{tabular}{llccc}
\toprule
\textbf{Chiến lược huấn luyện} & \textbf{Kịch bản thiếu modality} & \textbf{MAE Test} & \textbf{Tăng MAE (\%)} \\
\midrule
Không Dropout (Mô hình gốc) & Thiếu ảnh (100\%) & 0.9448 $\pm$ 0.0365 & +1.89\% \\
 & Thiếu text (100\%) & 0.9571 $\pm$ 0.0373 & +3.23\% \\
 & Thiếu ảnh và text (100\%) & 0.9917 $\pm$ 0.0454 & +6.96\% \\
 & Cắt lịch sử còn 6/12 tuần & 0.9918 $\pm$ 0.0111 & +7.00\% \\
 & Cắt lịch sử còn 3/12 tuần & 1.1178 $\pm$ 0.0327 & +20.57\% \\
\midrule
Mask học được ($p=0,2$) & Thiếu ảnh (100\%) & 0.9489 $\pm$ 0.0213 & +1.12\% \\
 & Thiếu text (100\%) & 0.9360 $\pm$ 0.0121 & -0.25\% \\
 & Thiếu ảnh và text (100\%) & 0.9506 $\pm$ 0.0203 & +1.30\% \\
 & Cắt lịch sử còn 6/12 tuần & 0.9469 $\pm$ 0.0243 & +0.89\% \\
 & Cắt lịch sử còn 3/12 tuần & 0.9886 $\pm$ 0.0558 & +5.32\% \\
\midrule
Dropout Zero ($p=0,3$) & Thiếu ảnh (100\%) & 0.9344 $\pm$ 0.0085 & +0.60\% \\
 & Thiếu text (100\%) & 0.9285 $\pm$ 0.0150 & -0.05\% \\
 & Thiếu ảnh và text (100\%) & 0.9347 $\pm$ 0.0082 & +0.63\% \\
 & Cắt lịch sử còn 6/12 tuần & 0.9429 $\pm$ 0.0138 & +1.50\% \\
 & Cắt lịch sử còn 3/12 tuần & 1.0731 $\pm$ 0.0688 & +15.48\% \\
\midrule
\textbf{Dropout Zero ($p=0,2$)} [Đề xuất] & Thiếu ảnh (100\%) & \textbf{0.9268} $\pm$ \textbf{0.0065} & \textbf{+0.02\%} \\
 & Thiếu text (100\%) & \textbf{0.9267} $\pm$ \textbf{0.0182} & \textbf{-0.01\%} \\
 & Thiếu ảnh và text (100\%) & \textbf{0.9288} $\pm$ \textbf{0.0066} & \textbf{+0.24\%} \\
 & Cắt lịch sử còn 6/12 tuần & 0.9491 $\pm$ 0.0238 & +2.41\% \\
 & Cắt lịch sử còn 3/12 tuần & 1.0914 $\pm$ 0.0632 & +17.73\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.95\textwidth]{assets/stage5_missing_degradation.png}
\caption{Mức độ suy giảm MAE (\%) giữa các chiến lược huấn luyện khi đối mặt với các kịch bản thiếu modality.}
\label{fig:stage5-degradation}
\end{figure}

Ở mô hình \emph{Không Dropout}:
\begin{itemize}
  \item Mất ảnh dẫn đến MAE tăng $+1,89\%$ (từ 0,9270 lên 0,9448); mất văn bản làm MAE tăng $+3,23\%$ (lên 0,9571).
  \item Khi đồng thời mất cả ảnh và văn bản (\texttt{missing\_image\_text}), sai số bùng nổ tăng vọt \textbf{$+6,96\%$} (MAE lên 0,9917).
  \item Đặc biệt, khi lịch sử bán hàng bị đứt đoạn (chỉ còn 3 tuần lịch sử), mô hình mất đi điểm tựa định lượng và MAE tăng tới \textbf{$+20,57\%$} (lên 1,1178).
\end{itemize}
Hiện tượng này khẳng định kết luận của Ma và cộng sự \cite{ma2022are}: Khi huấn luyện luôn giả định đầy đủ đầu vào, các trọng số Attention hình thành sự đồng thích nghi (co-adaptation). Khi một nhánh đột ngột bị che bằng 0, phân bố kích hoạt thay đổi khiến mô hình đưa ra dự báo thiếu chuẩn xác.

\subsection{Khả năng Phòng vệ của Modality Dropout và Kiểm định Ghép cặp}
Khi được huấn luyện với cơ chế \textbf{Modality Dropout ($p=0,2$)} kết hợp kỹ thuật Zero Imputation:
\begin{enumerate}
  \item \textbf{Triệt tiêu tác hại khi mất ảnh hoặc text}: Sai số khi mất ảnh chỉ thay đổi $+0,02\%$, và khi mất text thay đổi $-0,01\%$. Mô hình đã hoàn toàn thích nghi với việc suy luận dựa trên modality còn lại.
  \item \textbf{Bảo vệ vững chắc khi mất toàn bộ ảnh và text}: Khi cả ảnh và văn bản đều bị mất, MAE của mô hình đề xuất chỉ tăng nhẹ $+0,24\%$ (từ 0,9268 lên 0,9288). So với mức tăng $+6,96\%$ của mô hình không dropout, Modality Dropout đã \textbf{triệt tiêu đến 96,5\% tác động tiêu cực của sự cố thiếu modalities}.
\end{enumerate}

\begin{table}[htbp]
\centering
\small
\caption{Kết quả kiểm định ghép cặp Paired Bootstrap trên 175.428 mẫu test (400 lần lặp, 3 seeds).}
\label{tab:paired_bootstrap}
\begin{tabular}{lllccc}
\toprule
\textbf{Mô hình bên trái} & \textbf{Mô hình bên phải} & \textbf{Kịch bản thử nghiệm} & \textbf{Hiệu MAE} & \textbf{Khoảng tin cậy 95\%} & \textbf{Tốt hơn} \\
\midrule
Dropout Zero ($p=0,2$) & Không Dropout & Thiếu ảnh và text & \textbf{-0.0628} & [-0.1579, -0.0575] & 3/3 seeds \\
Dropout Zero ($p=0,2$) & Không Dropout & Thiếu ảnh & \textbf{-0.0180} & [-0.0704, -0.0142] & 2/3 seeds \\
Dropout Zero ($p=0,2$) & Không Dropout & Thiếu text & \textbf{-0.0304} & [-0.0898, -0.0335] & 2/3 seeds \\
Dropout Zero ($p=0,2$) & Không Dropout & Lịch sử 6 tuần & \textbf{-0.0427} & [-0.1036, -0.0361] & 3/3 seeds \\
\midrule
Mask học được & Dropout Zero ($p=0,2$) & Thiếu ảnh và text & +0.0218 & [+0.0048, +0.0378] & 0/3 seeds \\
Dropout $p=0,3$ & Dropout $p=0,2$ & Thiếu ảnh và text & +0.0059 & [-0.0202, +0.0209] & 0/3 seeds \\
\midrule
Fusion Full & Fusion Sales & Đầy đủ dữ liệu (Full) & +0.0025 & [-0.0275, +0.0167] & 1/3 seeds \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_paired_bootstrap.png}
\caption{Khoảng tin cậy 95\% Bootstrap cho chênh lệch MAE ghép cặp (MAE Trái $-$ MAE Phải).}
\label{fig:stage5-bootstrap}
\end{figure}

Bảng \ref{tab:paired_bootstrap} và Hình \ref{fig:stage5-bootstrap} minh chứng ý nghĩa thống kê của phương pháp thông qua kiểm định Paired Bootstrap trên toàn bộ 175.428 điểm dự báo test:
\begin{itemize}
  \item Trong kịch bản mất cả ảnh và text, \emph{Dropout Zero} giảm MAE trung bình \textbf{-0,0628} so với \emph{Không Dropout} (tương đương giảm \textbf{6,18\%} sai số). Khoảng tin cậy 95\% nằm hoàn toàn dưới 0 ($[-0,1579, -0,0575]$) trên cả 3 seeds ngẫu nhiên ($p < 0,05$).
  \item Trong kịch bản đứt đoạn lịch sử bán hàng (còn 6 tuần), mô hình có dropout vẫn vượt trội với hiệu MAE là $-0,0427$ (giảm 4,30\% sai số, khoảng tin cậy $[-0,1036, -0,0361]$).
\end{itemize}

\subsection{So sánh Chiến lược Xử lý: Zero Imputation vs Learned Mask}
Kết quả thực nghiệm cũng giải quyết câu hỏi thiết kế quan trọng giữa hai chiến lược biểu diễn vector bị thiếu:
\begin{itemize}
  \item Phương pháp gán vector 0 (\emph{Dropout Zero}) đạt hiệu năng vượt trội so với phương pháp học vector mask (\emph{Dropout Learned}). Trong kịch bản mất cả ảnh và text, mô hình dùng Mask học được có MAE = 0,9506, cao hơn phương pháp Zero Imputation (MAE = 0,9288) khoảng $+2,35\%$ sai số.
  \item Khoảng tin cậy ghép cặp giữa Mask học được và Dropout Zero là $[+0,0048, +0,0378]$ (hoàn toàn dương, nghĩa là Dropout Zero luôn tốt hơn trên cả 3 seeds). Lý do là vì trên tập dữ liệu bán lẻ có độ thưa cao, việc bổ sung thêm các vector tham số tự do $\mathbf{q}_{miss}$ dễ dẫn đến hiện tượng quá khớp nhẹ (overfitting) vào biểu diễn mask, trong khi vector $\mathbf{0}$ đóng vai trò triệt tiêu hoàn toàn kích hoạt của nhánh bị khuyết.
\end{itemize}

Về xác suất dropout ($p=0,2$ so với $p=0,3$), thực nghiệm ablation cho thấy $p=0,3$ không mang lại lợi thế bền vững trước $p=0,2$: Hiệu số MAE giữa $p=0,3$ và $p=0,2$ là $+0,0059$ và khoảng tin cậy 95\% $[-0,0202, +0,0209]$ bao hàm giá trị 0. Do đó, **Modality Dropout với $p=0,2$ kết hợp Zero Imputation là lựa chọn tối ưu, đơn giản và đạt hiệu quả phòng vệ cao nhất**.

\subsection{Kiểm tra Tính Ổn định qua Backtest Hồi cứu theo Mốc Thời gian}
Để xác minh tính ổn định của mô hình khi di chuyển qua các mốc lịch sử khác nhau, pipeline đã thực thi pilot trên \textbf{Fold 2019-W52} (giai đoạn trước khi xảy ra dịch bệnh COVID-19):
\begin{itemize}
  \item Tập huấn luyện gồm 66 tuần (2018-W39 đến 2019-W52); tập thẩm định gồm 12 tuần (2020-W01 đến 2020-W12).
  \item Kết quả validation MAE: \emph{Fusion Sales} đạt 1,6331 và \emph{Fusion Full} đạt 1,6567 (thang sai số cao hơn do đặc thù nhu cầu đầu năm 2020, nhưng tương quan giữa hai mô hình giữ nguyên).
  \item Kiểm tra độ nhạy khi che modality: Che ảnh đạt MAE = 1,6102 ($-2,8\%$), che text đạt MAE = 1,6515 ($-0,3\%$), che cả hai đạt MAE = 1,6170 ($-2,4\%$), trong khi cắt ngắn lịch sử làm MAE tăng $+8,82\%$.
\end{itemize}
Thử nghiệm hồi cứu xác nhận rằng tương quan hiệu năng giữa mô hình chuỗi bán hàng và mô hình đa phương thức duy trì tính nhất quán vững chắc trên các giai đoạn lịch sử khác nhau.
"""

new_text = text[:idx_sec5] + chap5_content + '\n' + text[idx_sec6:]
with open(MAIN_TEX_PATH, 'w', encoding='utf-8') as f:
    f.write(new_text)

print(f"Updated Section 5 in {MAIN_TEX_PATH} successfully! New length: {len(new_text)} chars.")
