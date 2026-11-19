# -*- coding: utf-8 -*-

CH5_RESULTS = r"""\section{Kết quả Thực nghiệm và Thảo luận Chuyên sâu}
\subsection{Đối chuẩn Baseline Stage 3 và Ưu thế của Transformer}
Bảng \ref{tab:stage3-results} và Hình \ref{fig:stage3-baselines} trình bày kết quả thực nghiệm Stage 3 trên tập kiểm tra gồm 11 mốc thời gian rolling origins. Bốn baseline xác định được tính lại trên cohort 7.974 sản phẩm có đầy đủ ảnh và văn bản hợp lệ (175.428 mẫu dự báo), còn các mô hình học trong Stage 3 được huấn luyện và đánh giá trên cohort 8.000 sản phẩm; hai khối này không được so sánh trực tiếp với nhau.

\begin{table}[!htbp]
\centering
\small
\setlength{\tabcolsep}{4pt}
\caption{Kết quả Stage 3 trên tập test. Khối trên: baseline xác định, cohort 7.974 sản phẩm (175.428 mẫu). Khối dưới: mô hình học, cohort 8.000 sản phẩm, trung bình qua 3 random seeds.}
\label{tab:stage3-results}
\begin{tabular}{lcccc}
\toprule
\textbf{Mô hình} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} & \textbf{sMAPE (\%)} \\
\midrule
Zero Baseline & 1.6658 & 12.1386 & 100.00\% & 34.57\% \\
Last Value (Dự báo ngây thơ) & 1.0163 & 7.1086 & 61.01\% & 28.31\% \\
Moving Average 4 (MA4) & 1.1685 & 7.4749 & 70.14\% & 47.81\% \\
Seasonal Naive 52 (SNaive52) & 8.5885 & 27.4664 & 515.57\% & 104.08\% \\
\midrule
MLP Đơn phương thức (Sales) & 0.9716 & 6.9085 & 56.93\% & 177.66\% \\
MLP Đa phương thức (Multimodal) & 0.9665 & 6.8016 & 56.63\% & 177.28\% \\
Transformer Chuỗi bán hàng & \textbf{0.9381} & 6.9074 & \textbf{54.97\%} & 169.36\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage3_baseline_results.png}
\caption{So sánh MAE, RMSE và wMAPE của ba baseline xác định (Zero, Last Value, Moving Average 4) trên cohort 7.974 sản phẩm; Seasonal Naive 52 ($\text{MAE}=8.5885$) nằm ngoài thang của hình.}
\label{fig:stage3-baselines}
\end{figure}

Từ kết quả thực nghiệm Stage 3, ba nhận định quan trọng được rút ra:
\begin{enumerate}
  \item \textbf{Sự vượt trội của mô hình học sâu so với baseline xác định}: Trên cùng cohort 7.974 sản phẩm, mô hình \texttt{Transformer chuỗi bán hàng} (kết quả Stage 4, $\text{MAE} = 0.9249$) giảm 8.99\% sai số MAE so với phương pháp Last Value ($\text{MAE} = 1.0163$) và giảm 20.85\% so với Moving Average 4 ($\text{MAE} = 1.1685$). Trên cohort 8.000 sản phẩm của Stage 3, Transformer đạt $\text{MAE} = 0.9381$, thấp hơn Last Value ($1.0296$) và MLP ($0.9716$). Kết quả này ủng hộ câu hỏi nghiên cứu \textbf{RQ1}: trên chuỗi giao dịch bán lẻ thưa, Transformer cho sai số MAE thấp hơn các phương pháp thống kê cơ sở trên cùng cohort; khoảng cách này chưa được kiểm định ý nghĩa thống kê, và chưa có thí nghiệm riêng nào cho thấy nguyên nhân là cơ chế chú ý.
  \item \textbf{Hiệu năng rất kém của Seasonal Naive 52}: Mô hình ngây thơ theo mùa 52 tuần có sai số tồi tệ nhất ($\text{MAE} = 8.5885$, $\text{wMAPE} = 515.57\%$), thậm chí kém hơn cả mô hình luôn dự báo bằng 0 ($\text{MAE} = 1.6658$). Một giải thích khả dĩ (chưa được kiểm chứng riêng) là ngành bán lẻ thời trang có vòng đời sản phẩm ngắn: một sản phẩm bán chạy ở tuần tương ứng của năm trước có thể đã ngừng bán ở năm sau, nên chu kỳ 52 tuần không phù hợp với đặc thù này.
  \item \textbf{Tín hiệu ban đầu về sự tương đương giữa Sales-only và Multimodal}: Ở mô hình MLP đơn giản, việc bổ sung ảnh và text tĩnh chỉ làm MAE thay đổi rất nhỏ (0.9716 so với 0.9665; độ lệch chuẩn giữa các seed lần lượt là 0.0077 và 0.0043), nên chưa cho thấy cải thiện rõ ràng; Stage 4 sẽ xem xét kỹ hơn với Transformer.
\end{enumerate}

\subsection{So sánh các Mô hình Học sâu Stage 4 và Hiện tượng Sales Dominance}
Bảng \ref{tab:stage4-results} và Hình \ref{fig:stage4-comparison} tổng hợp kết quả đối sánh toàn diện của 6 mô hình học sâu Stage 4 qua 3 random seed độc lập ($\text{seed} \in \{42, 43, 44\}$).

\begin{table}[!htbp]
\centering
\small
\setlength{\tabcolsep}{3.5pt}
\caption{Kết quả đối sánh 6 mô hình học sâu Stage 4 trên 175.428 mẫu test (Mean $\pm$ SD qua 3 seeds).}
\label{tab:stage4-results}
\begin{tabular}{lcccc}
\toprule
\textbf{Kiến trúc mô hình} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} & \textbf{sMAPE (\%)} \\
\midrule
Transformer Sales-only & 0.9249 $\pm$ 0.0172 & 6.6574 $\pm$ 0.1604 & 55.52 $\pm$ 1.03\% & 174.02 $\pm$ 7.04\% \\
Fusion Sales & \textbf{0.9245 $\pm$ 0.0133} & 6.6325 $\pm$ 0.1214 & \textbf{55.50 $\pm$ 0.80\%} & 178.25 $\pm$ 0.28\% \\
Fusion Sales + Image & 0.9305 $\pm$ 0.0036 & 6.6174 $\pm$ 0.1455 & 55.86 $\pm$ 0.21\% & 173.54 $\pm$ 5.95\% \\
Fusion Sales + Text & 0.9308 $\pm$ 0.0197 & 6.7050 $\pm$ 0.0815 & 55.88 $\pm$ 1.18\% & \textbf{158.07 $\pm$ 35.14\%} \\
Fusion Full (Đề xuất) & 0.9270 $\pm$ 0.0142 & \textbf{6.5222 $\pm$ 0.1697} & 55.65 $\pm$ 0.85\% & 168.69 $\pm$ 16.28\% \\
MLP Multimodal & 0.9528 $\pm$ 0.0028 & 6.5813 $\pm$ 0.0888 & 57.20 $\pm$ 0.17\% & 177.61 $\pm$ 0.23\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage4_model_comparison.png}
\caption{So sánh định lượng 6 mô hình học sâu Stage 4 kèm thanh sai số độ lệch chuẩn thực nghiệm qua 3 random seeds.}
\label{fig:stage4-comparison}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage4_test_metrics.png}
\caption{Biểu đồ nhóm các chỉ số MAE, RMSE, wMAPE và sMAPE trên tập kiểm tra của 6 mô hình Stage 4.}
\label{fig:stage4-test-metrics}
\end{figure}

\subsubsection{Phân tích bản chất hiện tượng Sales Dominance}
Kết quả ở Bảng \ref{tab:stage4-results} cho kết quả chính, trả lời trực tiếp cho câu hỏi nghiên cứu \textbf{RQ2}:
\begin{quote}
\textit{Trong điều kiện sản phẩm đang lưu hành (warm-start) và chân trời dự báo ngắn hạn ($H=2$ tuần), mô hình kết hợp đầy đủ ảnh và văn bản (\texttt{Fusion Full}, $\text{MAE}=0.9270$) không vượt qua mô hình chỉ sử dụng chuỗi bán hàng thuần túy (\texttt{Transformer Sales-only}, $\text{MAE}=0.9249$).}
\end{quote}

Hiện tượng này được gọi là \textbf{Sales Dominance (Sự áp đảo của chuỗi bán hàng)}. Ba giải thích khả dĩ cho hiện tượng này gồm (đây là các giả thuyết, chưa được kiểm chứng bằng thí nghiệm riêng):
\begin{enumerate}
  \item \textbf{Tín hiệu recency mang tính quyết định trong ngắn hạn}: Đối với một mặt hàng thời trang đang bán, số lượng khách hàng mua sắm trong 2--4 tuần gần nhất phản ánh trực tiếp sức hút thực tế tại thời điểm hiện tại. Tín hiệu này đã tự nó tích hợp thị hiếu người dùng, hiệu ứng mùa vụ thời tiết và vị trí trưng bày trên web.
  \item \textbf{Đặc trưng tĩnh không mang thông tin động}: Hình ảnh chiếc áo hay bản mô tả văn bản là thông tin cố định không thay đổi theo thời gian. Mặc dù ảnh và text giúp phân biệt chiếc áo dạ mùa đông với áo thun mùa hè, nhưng chính chuỗi bán hàng 12 tuần đã thể hiện rõ ràng xu hướng đi lên hay đi xuống của sản phẩm. Khi đưa thêm vector 768 chiều của ảnh và 384 chiều của text vào mạng, mô hình phải học thêm các ma trận chiếu lớn ($W_i, W_t$), vô tình bổ sung thêm tham số và gây nhiễu nhẹ cho quá trình tối ưu.
  \item \textbf{Độ nhạy phụ thuộc vào thước đo đánh giá}: Cần lưu ý rằng \texttt{Fusion Full} đạt RMSE trung bình thấp nhất ($6.5222$ so với $6.6574$ của Sales-only), nhưng độ lệch chuẩn giữa các seed ($0.1697$ và $0.1604$) lớn hơn khoảng chênh lệch này nên chưa thể kết luận khác biệt là ổn định; chỉ số sMAPE có độ lệch chuẩn rất lớn (đến $35.14$ điểm phần trăm) do một số seed có ngoại lai nên không được dùng làm bằng chứng. Do hàm mất mát MSE phạt rất nặng các sai số lớn, có thể thông tin đa phương thức giúp mô hình định vị tốt hơn một số sản phẩm có doanh số rất lớn, qua đó giảm sai số ngoại lai; khác biệt này nhỏ so với độ lệch chuẩn giữa các seed.
\end{enumerate}

\subsection{Phân tích Động lực học Huấn luyện qua các Epoch}
Hình \ref{fig:stage4-learning-curves} trực quan hóa đường cong hàm mất mát (Loss curves trên tập Train và Validation) qua số epoch thực tế của từng lượt chạy (tối đa 30 epoch, dừng sớm với patience 5) của 6 mô hình học sâu Stage 4.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage4_learning_curves.png}
\caption{Đường cong huấn luyện (Train Loss) và kiểm định (Val Loss) qua số epoch thực tế (dừng sớm) của 6 mô hình học sâu Stage 4.}
\label{fig:stage4-learning-curves}
\end{figure}

Phân tích đường cong huấn luyện cho thấy:
\begin{itemize}
  \item Các mô hình dựa trên Transformer (Sales-only, Fusion Sales, Fusion Full) đạt validation MAE nhỏ nhất ở các epoch khác nhau tùy seed (từ epoch 3 đến epoch 17 trong ba seed) và chạy từ 8 đến 22 epoch trước khi dừng sớm; điểm tốt nhất không cố định quanh một epoch nào.
  \item Việc chọn checkpoint theo validation MAE cùng cơ chế dừng sớm giới hạn số epoch huấn luyện; từ các đường cong không thể suy ra mô hình hoàn toàn không quá khớp.
  \item Mô hình MLP Multimodal đạt validation MAE nhỏ nhất rất sớm (epoch 1 đến 3) rồi dừng sau 6 đến 8 epoch, gợi ý rằng mạng MLP truyền thẳng bão hòa sớm hơn các mô hình Transformer trong cấu hình này; đường cong chưa đủ để kết luận về khả năng tổng quát hóa.
\end{itemize}

\subsection{Phân rã Sai số theo Chân trời Dự báo Horizon 1 và Horizon 2}
Bảng \ref{tab:horizon-metrics} và Hình \ref{fig:stage4-horizon-mae} phân tích chi tiết sai số dự báo cho từng tuần trong chân trời dự báo: tuần kế tiếp ($h=1$, $t+1$) và tuần thứ hai ($h=2$, $t+2$). Mỗi horizon chứa chính xác 87.714 điểm dự báo trên tập kiểm tra.

\begin{table}[!htbp]
\centering
\small
\caption{Phân rã sai số dự báo theo từng bước thời gian Horizon 1 ($t+1$) và Horizon 2 ($t+2$).}
\label{tab:horizon-metrics}
\begin{tabular}{lcccccc}
\toprule
 & \multicolumn{3}{c}{\textbf{Horizon 1 ($h=1$, tuần $t+1$)}} & \multicolumn{3}{c}{\textbf{Horizon 2 ($h=2$, tuần $t+2$)}} \\
\cmidrule(lr){2-4} \cmidrule(lr){5-7}
\textbf{Mô hình} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE} \\
\midrule
Transformer Sales-only & \textbf{0.8448} & 6.0179 & \textbf{48.97\%} & 1.0049 & 7.2407 & 62.56\% \\
Fusion Sales & 0.8461 & 5.9702 & 49.04\% & \textbf{1.0029} & 7.2343 & \textbf{62.43\%} \\
Fusion Sales + Image & 0.8526 & 6.0294 & 49.42\% & 1.0083 & 7.1573 & 62.78\% \\
Fusion Sales + Text & 0.8541 & 6.0371 & 49.50\% & 1.0075 & 7.3115 & 62.73\% \\
Fusion Full & 0.8477 & \textbf{5.8935} & 49.13\% & 1.0063 & \textbf{7.0954} & 62.65\% \\
MLP Multimodal & 0.8785 & 5.9415 & 50.92\% & 1.0271 & 7.1642 & 63.95\% \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/stage4_horizon_mae.png}
\caption{Phân rã sai số MAE theo Horizon 1 và Horizon 2 cho 6 mô hình Stage 4, minh họa rõ hiện tượng tích lũy sai số theo thời gian.}
\label{fig:stage4-horizon-mae}
\end{figure}

Dữ liệu thực nghiệm xác nhận quy luật tích lũy sai số thời gian:
\begin{itemize}
  \item Sai số MAE ở Horizon 2 ($t+2$) luôn cao hơn đáng kể so với Horizon 1 ($t+1$) trên mọi mô hình (MAE tăng từ khoảng 0.84--0.88 lên khoảng 1.00--1.03, tương đương mức tăng 17--19\%).
  \item Chỉ số wMAPE tăng vọt từ khoảng 49\% ở tuần $t+1$ lên khoảng 62.5\% ở tuần $t+2$. Sự suy giảm độ chính xác nhanh chóng này phản ánh sự biến động lớn của hành vi tiêu dùng thời trang chỉ sau một tuần, phù hợp với việc thiết lập chân trời ngắn $H=2$ trong bài toán tái điều phối hàng tuần.
\end{itemize}

\subsection{Phân rã Hiệu năng theo 14 Nhóm Danh mục Ngành hàng}
Bảng \ref{tab:category-performance} trình bày số liệu phân rã chi tiết hiệu năng MAE, RMSE và wMAPE trên 14 nhóm ngành hàng chính của mô hình đề xuất \texttt{Fusion Full} trên 175.428 mẫu kiểm tra.

\begin{table}[!htbp]
\centering
\small
\caption{Phân rã hiệu năng dự báo của mô hình Fusion Full theo 14 nhóm danh mục ngành hàng.}
\label{tab:category-performance}
\begin{tabular}{lrrrr}
\toprule
\textbf{Nhóm danh mục sản phẩm} & \textbf{Số mẫu test} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule
Garment Upper body (Áo, khoác) & 73.502 & 0.7208 & 6.4278 & 58.20\% \\
Garment Lower body (Quần, váy) & 34.254 & 1.2817 & 7.7145 & 55.67\% \\
Garment Full body (Đầm, bộ) & 21.010 & 0.5009 & 2.1345 & 78.30\% \\
Accessories (Phụ kiện) & 15.510 & 0.8484 & 4.2852 & 44.68\% \\
Underwear (Đồ lót) & 12.166 & 1.3248 & 7.8495 & 52.10\% \\
Shoes (Giày dép) & 6.556 & 0.4138 & 1.6186 & 67.95\% \\
Swimwear (Đồ bơi) & 6.534 & 1.9424 & 10.7720 & 71.62\% \\
Socks \& Tights (Tất, vớ) & 3.432 & 2.2503 & 11.7954 & 37.44\% \\
Nightwear (Đồ ngủ) & 2.134 & 0.4578 & 2.0722 & 95.38\% \\
Unknown (Khác) & 154 & 4.8801 & 8.2748 & 22.97\% \\
Bags (Túi xách) & 66 & 12.0973 & 19.5887 & 76.70\% \\
Cosmetic (Mỹ phẩm) & 44 & 0.0181 & 0.0256 & --$^*$ \\
Items (Vật phẩm khác) & 44 & 9.4702 & 12.8643 & 50.75\% \\
Garment and Shoe care & 22 & 0.4339 & 0.5476 & 136.39\% \\
\bottomrule
\end{tabular}
\begin{flushleft}
\footnotesize $^*$Nhóm Cosmetic có tổng lượng bán thực tế bằng 0 trong tập test nên wMAPE không xác định (chia cho 0).
\end{flushleft}
\end{table}

Phân tích Bảng \ref{tab:category-performance} chỉ ra sự tương phản sâu sắc về bản chất kinh doanh:
\begin{itemize}
  \item Nhóm \texttt{Socks \& Tights} có wMAPE thấp nhất (37.44\%) mặc dù MAE cao (2.25). Lý do là mặt hàng tất vớ có lượng bán trung bình rất lớn và ổn định, sai số dự báo tỷ lệ thuận với số lượng nhưng tỷ lệ sai số tương đối lại rất nhỏ.
  \item Ngược lại, nhóm \texttt{Garment Full body} (Đầm, váy dạ hội) có MAE rất thấp (0.5009) nhưng wMAPE lên tới 78.30\%. Lượng bán trung bình của nhóm này thấp (61.70\% cặp sản phẩm--tuần có lượng bán bằng 0), nên một sai số tuyệt đối nhỏ vẫn tạo ra tỷ lệ lỗi tương đối lớn.
\end{itemize}

\subsection{Phân tích Hiệu năng theo Mức độ Thưa (Sparsity Group)}
Bảng \ref{tab:sparsity-metrics} phân rã tập kiểm tra thành hai nhóm sản phẩm dựa trên tần suất bán: nhóm bán thường xuyên ($\text{zero\_fraction} < 0.5$) và nhóm bán rất thưa ($\text{zero\_fraction} \ge 0.5$).

\begin{table}[!htbp]
\centering
\small
\caption{Phân tích hiệu năng theo mức độ thưa của chuỗi bán hàng trên tập kiểm tra.}
\label{tab:sparsity-metrics}
\begin{tabular}{lrrrr}
\toprule
\textbf{Nhóm độ thưa dữ liệu} & \textbf{Số mẫu test} & \textbf{MAE} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule
Mặt hàng bán thường xuyên ($\text{zero\_fraction} < 0.5$) & 53.064 & 1.9126 & 10.5564 & 49.23\% \\
Mặt hàng bán rất thưa ($\text{zero\_fraction} \ge 0.5$) & 122.364 & 0.4996 & 3.5552 & 71.01\% \\
\midrule
\textbf{Toàn bộ tập kiểm tra} & \textbf{175.428} & \textbf{0.9270} & \textbf{6.5740} & \textbf{51.16\%} \\
\bottomrule
\end{tabular}
\end{table}

Kết quả cho thấy số lượng mẫu kiểm tra bị chi phối áp đảo bởi nhóm hàng bán thưa (122.364 mẫu, chiếm gần 70\%). Trên nhóm này, MAE chỉ là 0.4996 đơn vị hàng/tuần. Điều này cho thấy chỉ số MAE tổng hợp nhỏ hơn 1.0 không đồng nghĩa với việc mô hình đã dự báo hoàn hảo cho mọi mặt hàng, mà phần lớn là do lượng lớn các tuần không phát sinh giao dịch đã kéo giá trị trung bình xuống.

\subsection{Lỗ hổng của Mô hình Đa phương thức khi Thiếu Dữ liệu}
Bảng \ref{tab:missing-degradation} và Hình \ref{fig:missing-degradation} trình bày mức suy giảm hiệu năng của mô hình đa phương thức không được điều chuẩn (\texttt{Fusion Full} huấn luyện thông thường) khi gặp phải 5 kịch bản thiếu modality dưới giao thức \texttt{same\_checkpoint}.

\begin{table}[!htbp]
\centering
\small
\caption{Mức suy giảm sai số của mô hình Fusion Full khi thiếu modality dưới giao thức Same-checkpoint.}
\label{tab:missing-degradation}
\begin{tabular}{lcccc}
\toprule
\textbf{Kịch bản thử nghiệm} & \textbf{MAE} & \textbf{$\Delta$ MAE (\%)} & \textbf{RMSE} & \textbf{wMAPE (\%)} \\
\midrule
Đầy đủ dữ liệu (Full input) & 0.9270 & -- & 6.5222 & 55.65\% \\
Thiếu văn bản (\texttt{missing\_text}) & 0.9571 & +3.23\% & 7.0476 & 57.46\% \\
Thiếu ảnh (\texttt{missing\_image}) & 0.9448 & +1.89\% & 7.2477 & 56.71\% \\
\textbf{Thiếu cả ảnh và văn bản (\texttt{missing\_image\_text})} & \textbf{0.9917} & \textbf{+6.96\%} & \textbf{7.8936} & \textbf{59.53\%} \\
\midrule
Lịch sử cắt còn 6 tuần (\texttt{partial\_history}) & 0.9918 & +7.00\% & 6.4114 & 59.54\% \\
\textbf{Lịch sử cắt còn 3 tuần (\texttt{partial\_history\_3})} & \textbf{1.1178} & \textbf{+20.57\%} & \textbf{6.4323} & \textbf{67.10\%} \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_missing_degradation.png}
\caption{Mức tăng MAE (\%) so với đầu vào đầy đủ trong các kịch bản thiếu dữ liệu, trên cùng checkpoint, cho bốn cách huấn luyện: không Dropout, Mask học được ($p=0.2$), Dropout Zero ($p=0.3$) và Dropout Zero ($p=0.2$); trung bình ba seed.}
\label{fig:missing-degradation}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/stage5_missing_both_by_horizon.png}
\caption{Mức độ tổn thương khi mất đồng thời ảnh và text phân rã theo từng horizon.}
\label{fig:missing-both-by-horizon}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_missing_rate_curve.png}
\caption{MAE test khi tỷ lệ sản phẩm bị thiếu dữ liệu tăng từ 0\% đến 100\%, theo từng kịch bản và cách huấn luyện (trung bình ba seed; thanh sai số thể hiện độ biến thiên giữa các seed).}
\label{fig:missing-rate-curve}
\end{figure}

Kết quả thực nghiệm chỉ ra hai điểm yếu rõ rệt:
\begin{enumerate}
  \item \textbf{Sự phụ thuộc vào kênh tĩnh}: Mặc dù khi có đủ dữ liệu, ảnh và text không giúp cải thiện MAE so với Sales-only, MAE của mô hình vẫn tăng $+6.96\%$ khi cả hai kênh bị che đi. Một giải thích khả dĩ (chưa được kiểm chứng riêng) là mô hình đã học dựa vào các kênh này và gặp sự thay đổi phân phối (distributional shift) khi chúng bị thay bằng vector 0. Từ một mô hình học sâu phức tạp, nó trở nên yếu kém hơn cả mô hình MLP đơn phương thức cơ bản.
  \item \textbf{Độ nhạy cực đại đối với độ dài lịch sử bán hàng}: Khi chuỗi lịch sử bị cắt ngắn từ 12 tuần xuống còn 3 tuần, MAE tăng mạnh $+20.57\%$ (từ 0.9270 lên 1.1178), thậm chí tồi tệ hơn cả phương pháp ngây thơ Last Value (1.0163). Điều này phù hợp với nhận định rằng lịch sử bán hàng gần đây là nguồn thông tin quan trọng nhất cho dự báo ngắn hạn trong cấu hình này.
\end{enumerate}

\subsection{Hiệu quả của Modality Dropout ($p=0.2$) khi thiếu Dữ liệu}
Bảng \ref{tab:paired-bootstrap-results} và Hình \ref{fig:paired-bootstrap} trình bày kết quả so sánh ghép cặp Paired Bootstrap với $B=400$ lần lặp, tái chọn mẫu theo sản phẩm và theo khối hai origin liên tiếp, trên toàn bộ 175.428 mẫu test. Khoảng tin cậy được tính riêng cho từng seed (42, 43, 44); đây là phân tích thăm dò trên tập test đã được dùng lại nhiều lần, không phải kiểm định độc lập.

\begin{table}[!htbp]
\centering
\footnotesize
\setlength{\tabcolsep}{3pt}
\caption{Kết quả so sánh ghép cặp Paired Bootstrap trên 175.428 mẫu test (trung bình ba seed 42, 43, 44; $B=400$; CI 95\% tính riêng cho từng seed, theo thứ tự seed 42, 43, 44). Cột cuối: số seed có $\Delta\text{MAE}<0$; số seed có CI nằm hoàn toàn dưới 0; số seed có CI nằm hoàn toàn trên 0. Phân tích thăm dò trên tập test đã được dùng lại.}
\label{tab:paired-bootstrap-results}
\begin{tabular}{p{2.3cm}p{2.0cm}p{1.8cm}cp{2.5cm}p{2.9cm}}
\toprule
\textbf{Mô hình trái} & \textbf{Mô hình phải} & \textbf{Kịch bản thử nghiệm} & \textbf{Hiệu MAE (TB)} & \textbf{CI 95\% từng seed} & \textbf{Số seed} \\
\midrule
Dropout Zero ($p=0.2$) & Không Dropout & Thiếu ảnh và text & -0.0628 & [-0.158, -0.058]\newline [-0.051, +0.048]\newline [-0.134, -0.033] & 3/3; CI$<0$: 2/3; CI$>0$: 0/3 \\
Dropout Zero ($p=0.2$) & Không Dropout & Thiếu ảnh & -0.0180 & [-0.070, -0.014]\newline [-0.005, +0.076]\newline [-0.090, -0.004] & 2/3; CI$<0$: 2/3; CI$>0$: 0/3 \\
Dropout Zero ($p=0.2$) & Không Dropout & Thiếu text & -0.0304 & [-0.090, -0.034]\newline [-0.015, +0.044]\newline [-0.079, -0.015] & 2/3; CI$<0$: 2/3; CI$>0$: 0/3 \\
Dropout Zero ($p=0.2$) & Không Dropout & Lịch sử 6 tuần & -0.0427 & [-0.104, -0.036]\newline [-0.034, -0.011]\newline [-0.061, -0.019] & 3/3; CI$<0$: 3/3; CI$>0$: 0/3 \\
\midrule
Mask học được & Dropout Zero ($p=0.2$) & Thiếu ảnh và text & +0.0218 & [+0.005, +0.038]\newline [-0.013, +0.002]\newline [+0.028, +0.068] & 1/3; CI$<0$: 0/3; CI$>0$: 2/3 \\
Dropout $p=0.3$ & Dropout $p=0.2$ & Thiếu ảnh và text & +0.0059 & [-0.020, +0.021]\newline [-0.018, +0.017]\newline [+0.008, +0.023] & 0/3; CI$<0$: 0/3; CI$>0$: 1/3 \\
\midrule
Fusion Full & Fusion Sales & Đầy đủ dữ liệu (Full) & +0.0025 & [-0.027, +0.017]\newline [-0.020, +0.030]\newline [-0.009, +0.028] & 1/3; CI$<0$: 0/3; CI$>0$: 0/3 \\
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_paired_per_seed.png}
\caption{Hiệu MAE ghép cặp (mô hình trái trừ mô hình phải) và khoảng tin cậy 95\% bootstrap tính riêng cho từng seed 42, 43, 44; giá trị nhỏ hơn 0 nghĩa là mô hình bên trái có MAE thấp hơn. Phân tích thăm dò trên tập test đã được dùng lại.}
\label{fig:paired-bootstrap}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_learning_curves.png}
\caption{Loss huấn luyện (log1p) và MAE validation theo epoch của huấn luyện không Dropout, Dropout Zero ($p=0.2$) và Dropout với Mask học được ($p=0.2$); đường là trung bình ba seed, vùng tô là độ biến thiên giữa các seed.}
\label{fig:stage5-learning-curves}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/stage5_sales_only_comparison.png}
\caption{MAE test khi đủ dữ liệu (cùng cohort 7.974 sản phẩm, trung bình ba seed) của Sales Transformer, Fusion Sales và Fusion Full; thanh sai số thể hiện độ biến thiên giữa các seed.}
\label{fig:sales-only-comparison}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/stage5_validation_ablation.png}
\caption{Ablation Modality Dropout trên tập validation, một seed (42), tối đa 8 epoch; đây không phải kết quả test.}
\label{fig:validation-ablation}
\end{figure}

\subsubsection{Cơ chế triệt tiêu 96.5\% mức suy giảm sai số}
Số liệu thực nghiệm cho thấy đóng góp chính của khóa luận:
\begin{itemize}
  \item Khi bị mất đồng thời cả ảnh và văn bản, mô hình không có Dropout bị tăng MAE từ $0.9270$ lên $0.9917$ (trung bình ba seed), tương đương $+6.96\%$.
  \item Trong khi đó, mô hình huấn luyện với \textbf{Modality Dropout ($p=0.2$)} chỉ bị tăng MAE từ $0.9268$ lên $0.9288$, tương đương $+0.24\%$.
  \item Tính trên mức tăng MAE tương đối trung bình theo seed, mức suy giảm sai số đã được giảm:
    \begin{equation}
      \text{Tỷ lệ giảm} = \frac{6.9598 - 0.2421}{6.9598} \times 100\% = \mathbf{96.5\%}.
    \end{equation}
  \item Hiệu sai số $\Delta\text{MAE}$ giữa mô hình có Dropout và không có Dropout (kịch bản thiếu ảnh và text) có trung bình ba seed là $-0.0628$. Khoảng tin cậy 95\% tính riêng từng seed nằm hoàn toàn dưới 0 ở seed 42 ($[-0.158, -0.058]$) và seed 44 ($[-0.134, -0.033]$), nhưng chứa số 0 ở seed 43 ($[-0.051, +0.048]$). Như vậy, bằng chứng nhất quán về hướng (cả ba seed có $\Delta\text{MAE}<0$) nhưng chỉ có ý nghĩa ở hai trong ba seed; đây là phân tích thăm dò trên test đã dùng lại, chưa phải xác nhận độc lập.
\end{itemize}

\subsection{Learned Mask Token và Ablation Xác suất $p$}
\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/stage5_final_curves.png}
\caption{MAE test theo tỷ lệ sản phẩm bị thiếu ảnh hoặc văn bản (trái) và theo số tuần lịch sử còn lại (phải) cho huấn luyện không Dropout và các biến thể Dropout.}
\label{fig:stage5-final-curves}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/stage5_full_input_test.png}
\caption{Đánh giá khi có đầy đủ dữ liệu: Dropout $p=0.2$ giữ nguyên chất lượng dự báo so với mô hình gốc.}
\label{fig:full-input-test}
\end{figure}

Trong thí nghiệm này, \textbf{Learned Mask Token không cho thấy ưu thế so với phép điền 0}:
\begin{enumerate}
  \item \textbf{Learned Mask Token không cải thiện so với phép điền 0}: Bảng \ref{tab:paired-bootstrap-results} cho thấy khi mất cả ảnh và text, mô hình dùng Mask học được có sai số MAE tệ hơn mô hình điền 0 (\texttt{dropout\_zero\_p02}) là $+0.0218$ đơn vị (trung bình ba seed). Khoảng tin cậy 95\% nằm hoàn toàn bên phía dương ở seed 42 ($[+0.005, +0.038]$) và seed 44 ($[+0.028, +0.068]$), còn ở seed 43 chứa số 0 ($[-0.013, +0.002]$); Mask học được chỉ có $\Delta\text{MAE}<0$ ở 1/3 seed. Ngoại lệ đáng chú ý là kịch bản cắt lịch sử còn 3 tuần, nơi Learned Mask có MAE test thấp hơn rõ so với điền 0 ($0.9886$ so với $1.0914$, trung bình ba seed); kịch bản này chưa có so sánh ghép cặp bootstrap giữa hai biến thể. Một giả thuyết giải thích (chưa được kiểm chứng bằng thí nghiệm riêng) là không gian embedding của CLIP và MiniLM là không gian tiền huấn luyện cố định, nên một vector tham số duy nhất đại diện cho sự thiếu vắng khó học hơn so với vector 0, vốn loại bỏ đóng góp của nhánh tương ứng. Kết quả này chỉ áp dụng cho cấu hình đã thử và mới ở mức thăm dò.
  \item \textbf{Chưa có bằng chứng rằng $p=0.3$ tốt hơn $p=0.2$}: Thử nghiệm tăng xác suất che lên $p=0.3$ cho thấy sai số không cải thiện thêm ($\Delta\text{MAE} = +0.0059$ trung bình ba seed; khoảng tin cậy theo seed chứa số 0 ở seed 42 và 43, và nằm hoàn toàn trên 0 ở seed 44 với $[+0.008, +0.023]$), tức $p=0.3$ không thắng $p=0.2$ ở seed nào. Trong ablation trên tập validation (một seed), $p=0.3$ có MAE validation nhỉnh hơn ($1.3913$ so với $1.3958$ của $p=0.2$), nhưng khác biệt này không được lặp lại ổn định trên test; vì vậy báo cáo không kết luận $p=0.2$ là mức tối ưu mà chỉ ghi nhận $p=0.3$ chưa vượt $p=0.2$.
\end{enumerate}

\subsection{Backtest hồi cứu theo thời gian (Fold 2019-W52): Mới ở mức Pilot}
Để chuẩn bị kiểm tra độ ổn định của các kết luận ngoài cửa sổ kiểm tra chính (2020-W27 đến W38), đề tài đã xây dựng ba fold hồi cứu và mới chạy \textbf{pilot} trên fold \texttt{fold\_2019w52} (train đến 2019-12-29, validation 2020-W01--W12, test 2020-W13--W24). Pilot chỉ huấn luyện \texttt{fusion\_sales} và \texttt{fusion\_full} với một seed (42), tối đa ba epoch, và chỉ đọc tập validation; tập test của fold chưa được đọc, và các cấu hình Modality Dropout, Learned Mask Token chưa được chạy trên fold này.

Kết quả pilot (MAE validation tại epoch tốt nhất, đều là epoch 2): \texttt{fusion\_sales} đạt $1.63307$ và \texttt{fusion\_full} đạt $1.65665$, tức Fusion Full cao hơn khoảng $1.44\%$. Với một seed và chỉ trên validation, kết quả này chỉ dùng để kiểm tra pipeline và thời gian chạy; nó chưa đủ để kết luận về thứ bậc giữa các mô hình hay về hiệu quả của Modality Dropout trên các giai đoạn lịch sử khác. Việc chạy đầy đủ nhiều fold và nhiều seed được nêu trong hướng nghiên cứu tiếp theo.
"""
