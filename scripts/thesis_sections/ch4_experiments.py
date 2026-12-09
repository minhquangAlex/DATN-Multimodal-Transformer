# -*- coding: utf-8 -*-

CH4_EXPERIMENTS = r"""\section{Thiết kế Thực nghiệm và Giao thức Đánh giá}
\subsection{Bộ dữ liệu H\&M và Đặc trưng Thống kê của Cohort Nghiên cứu}
Nghiên cứu sử dụng tập dữ liệu giao dịch thương mại điện tử thực tế từ cuộc thi \emph{H\&M Personalized Fashion Recommendations} do tập đoàn H\&M Group phối hợp cùng Kaggle phát hành \cite{kaggle2022hm}. Dữ liệu bao gồm lịch sử mua sắm kéo dài 104 tuần (từ tuần ISO 2018-W39 đến 2020-W38, sau khi loại các tuần đầu và cuối chưa đầy đủ), liên kết với bảng metadata chi tiết và kho ảnh sản phẩm thực thông qua mã định danh \texttt{article\_id}.

Để đánh giá một cách khách quan trên một tập sản phẩm có tính đại diện cao cho hoạt động kinh doanh thường nhật, nghiên cứu xác lập cohort gồm \textbf{7\,974 sản phẩm có đầy đủ ảnh thật và văn bản hợp lệ}. Bảng \ref{tab:categories-stat} thống kê chi tiết phân bố sản phẩm, tổng số lượt giao dịch và tỷ lệ tuần không bán (zero-sales percentage) trên 14 nhóm ngành hàng chính.

\begin{table}[!htbp]
\centering
\small
\caption{Đặc trưng thống kê theo nhóm danh mục sản phẩm trên cohort 7\,974 sản phẩm H\&M.}
\label{tab:categories-stat}
\begin{tabular}{lrrrr}
\toprule
\textbf{Nhóm danh mục sản phẩm} & \textbf{Số sản phẩm} & \textbf{Tỷ lệ (\%)} & \textbf{Tổng giao dịch} & \textbf{Tỷ lệ Zero (\%)} \\
\midrule
Garment Upper body (Áo, khoác) & 3\,341 & 41.90\% & 2\,066\,613 & 62.08\% \\
Garment Lower body (Quần, váy) & 1\,557 & 19.53\% & 1\,246\,136 & 57.26\% \\
Garment Full body (Đầm, bộ) & 955 & 11.98\% & 511\,996 & 61.70\% \\
Accessories (Phụ kiện) & 705 & 8.84\% & 288\,235 & 61.88\% \\
Underwear (Đồ lót) & 553 & 6.94\% & 436\,326 & 57.64\% \\
Shoes (Giày dép) & 298 & 3.74\% & 108\,876 & 63.23\% \\
Swimwear (Đồ bơi) & 297 & 3.72\% & 429\,812 & 49.11\% \\
Socks \& Tights (Tất, vớ) & 156 & 1.96\% & 146\,432 & 54.52\% \\
Nightwear (Đồ ngủ) & 97 & 1.22\% & 60\,900 & 66.10\% \\
Bags (Túi xách) & 3 & 0.04\% & 2\,016 & 46.79\% \\
Cosmetic (Mỹ phẩm) & 2 & 0.03\% & 169 & 72.12\% \\
Garment and Shoe care & 1 & 0.01\% & 105 & 69.23\% \\
Items (Vật phẩm khác) & 2 & 0.03\% & 2\,880 & 7.69\% \\
Unknown (Khác) & 7 & 0.09\% & 11\,585 & 24.18\% \\
\midrule
\textbf{Tổng cộng toàn bộ cohort} & \textbf{7\,974} & \textbf{100.00\%} & \textbf{5\,312\,081} & \textbf{60.18\%} \\
\bottomrule
\end{tabular}
\end{table}

Số liệu thống kê trong Bảng \ref{tab:categories-stat} phản ánh ba đặc trưng bản chất của ngành bán lẻ thời trang:
\begin{enumerate}
  \item \textbf{Sự thống trị của nhóm trang phục}: Riêng hai nhóm \texttt{Garment Upper body} và \texttt{Garment Lower body} chiếm 61.43\% số mặt hàng và 62.4\% tổng lượng bán của cohort.
  \item \textbf{Độ thưa dữ liệu phổ biến}: Tỷ lệ zero-sales của toàn bộ cohort là 60.18\% (tính trên $7\,974 \times 104$ cặp sản phẩm--tuần). Trong các nhóm có từ 50 sản phẩm trở lên, \texttt{Nightwear} (66.10\%) và \texttt{Shoes} (63.23\%) có tỷ lệ zero cao nhất.
  \item \textbf{Sự khác biệt giữa các nhóm}: Trong các nhóm có từ 50 sản phẩm trở lên, \texttt{Swimwear} có tỷ lệ zero thấp nhất (49.11\%), tiếp theo là \texttt{Socks \& Tights} (54.52\%). Các nhóm chỉ có vài sản phẩm (\texttt{Items}, \texttt{Unknown}, \texttt{Bags}, \texttt{Cosmetic}, \texttt{Garment and Shoe care}) có tỷ lệ dao động mạnh do cỡ mẫu nhỏ.
\end{enumerate}

\subsection{Giao thức Phân rã Thời gian Cửa sổ Trượt (Rolling Origin)}
Để đánh giá năng lực dự báo đầy đủ hơn và mô phỏng chu trình vận hành tuần thực tế của doanh nghiệp, nghiên cứu thiết kế giao thức đánh giá cửa sổ trượt (rolling origin evaluation) trên tập Test 12 tuần (từ tuần 93 đến tuần 104).

Tại mỗi mốc thời gian gốc $t \in \{92, 93, \ldots, 102\}$, mô hình chỉ được phép quan sát lịch sử 12 tuần gần nhất $(t-11, \ldots, t)$ để dự báo cho 2 tuần kế tiếp $(t+1, t+2)$. Khi chuyển sang tuần tiếp theo, điểm gốc $t$ dịch chuyển thêm 1 tuần về phía trước (Hình \ref{fig:rolling-origin-diagram}).

\begin{figure}[!htbp]
\centering
\resizebox{\textwidth}{!}{
\begin{tikzpicture}[
  scale=0.92,
  every node/.style={font=\footnotesize},
  win/.style={draw=hcmutblue,fill=blue!6,minimum height=0.55cm,inner sep=2pt},
  fore/.style={draw=orange!90!black,fill=orange!15,minimum height=0.55cm,inner sep=2pt}]

  % Axis: tỷ lệ tuyến tính, 0.6 cm mỗi tuần (x = (tuần - 80) * 0.6)
  \draw[->,thick] (0,0) -- (15.4,0) node[right] {Tuần};
  \foreach \w in {80,84,...,104}
    \draw ({(\w-80)*0.6},0.1) -- ({(\w-80)*0.6},-0.1) node[below] {\w};

  % Origin t=92: lịch sử 81--92, dự báo 93--94 (mỗi tuần w ứng với đoạn [w-1, w])
  \draw[draw=hcmutblue,fill=blue!6] (0.0,2.75) rectangle (7.2,3.3) node[midway,font=\footnotesize] {12 tuần lịch sử (Origin $t=92$)};
  \draw[draw=orange!90!black,fill=orange!15] (7.2,2.75) rectangle (8.4,3.3) node[midway,font=\footnotesize] {$H=2$};
  \draw[dashed,gray] (7.2,2.75) -- (7.2,0);

  % Origin t=93: lịch sử 82--93, dự báo 94--95
  \draw[draw=hcmutblue,fill=blue!6] (0.6,2.05) rectangle (7.8,2.6) node[midway,font=\footnotesize] {12 tuần lịch sử (Origin $t=93$)};
  \draw[draw=orange!90!black,fill=orange!15] (7.8,2.05) rectangle (9.0,2.6) node[midway,font=\footnotesize] {$H=2$};

  % Chú thích đặt trong khoảng trống giữa các cửa sổ, không đè lên khối hay đường gióng
  \node at (11.1,1.45) {$\cdots$ tịnh tiến 11 origin liên tiếp $\cdots$};

  % Origin t=102: lịch sử 91--102, dự báo 103--104
  \draw[draw=hcmutblue,fill=blue!6] (6.0,0.3) rectangle (13.2,0.85) node[midway,font=\footnotesize] {12 tuần lịch sử (Origin $t=102$)};
  \draw[draw=orange!90!black,fill=orange!15] (13.2,0.3) rectangle (14.4,0.85) node[midway,font=\footnotesize] {$H=2$};
  \draw[dashed,gray] (13.2,0.3) -- (13.2,0);
\end{tikzpicture}
}
\caption{Giao thức đánh giá Rolling Origin đa bước ($H=2$) tịnh tiến qua 11 mốc thời gian trên tập kiểm tra (trục thời gian tuyến tính, đánh số tuần theo lưới 104 tuần).}
\label{fig:rolling-origin-diagram}
\end{figure}

Với $N = 7\,974$ sản phẩm, 11 mốc dự báo rolling origin và chân trời $H = 2$ tuần, tổng số lượng mẫu dự báo kiểm thử ngoại suy (out-of-sample predictions) được đánh giá độc lập là:
\begin{equation}
 N_{\mathrm{predictions}} = 7\,974 \times 11 \times 2 = 175\,428 \text{ điểm dự báo}.
\end{equation}
Quy mô mẫu này giúp giảm ảnh hưởng của biến động ngẫu nhiên khi so sánh các kiến trúc; các điểm dự báo của cùng một sản phẩm vẫn phụ thuộc nhau.

\subsection{Danh mục Mô hình Đối chứng}
Nghiên cứu tiến hành so sánh đối chuẩn trên 10 kiến trúc mô hình (4 baseline xác định và 6 mô hình học sâu của Stage 4) đại diện cho các trường phái khác nhau; Stage 3 còn huấn luyện thêm hồi quy tuyến tính, MLP đơn phương thức và LSTM trên cohort 8\,000 sản phẩm:
\begin{enumerate}
  \item \textbf{Mô hình Baseline xác định (Heuristic Baselines)}:
    \begin{itemize}
      \item \textbf{Zero Baseline}: Luôn dự báo bằng 0 cho mọi bước ($\hat{y}_{t+h} = 0$). Đây là ngưỡng sàn quan trọng để kiểm tra xem mô hình có bị sa vào bẫy dự báo 0 trên chuỗi thưa hay không.
      \item \textbf{Last Value (Dự báo ngây thơ)}: Lấy giá trị lượng bán tại tuần gần nhất $t$ làm dự báo cho cả hai tuần tiếp theo ($\hat{y}_{t+1} = \hat{y}_{t+2} = y_t$).
      \item \textbf{Moving Average 4 (MA4)}: Lấy trung bình cộng lượng bán của 4 tuần gần nhất: $\hat{y}_{t+h} = \frac{1}{4} \sum_{k=0}^3 y_{t-k}$.
      \item \textbf{Seasonal Naive 52 (SNaive52)}: Lấy giá trị lượng bán cùng kỳ năm ngoái (52 tuần trước): $\hat{y}_{t+h} = y_{t+h-52}$.
    \end{itemize}
  \item \textbf{Mô hình Học sâu Đơn phương thức và Đa phương thức}:
    \begin{itemize}
      \item \textbf{Multimodal MLP}: Mạng truyền thẳng sâu nhận đầu vào gồm chuỗi 12 tuần, vector ảnh 768 chiều và vector text 384 chiều ghép nối trực tiếp qua một tầng ẩn 64 chiều (ReLU) rồi tầng tuyến tính đầu ra 2 chiều.
      \item \textbf{Transformer Sales-only}: Mô hình chỉ sử dụng chuỗi thời gian bán hàng 12 tuần qua Transformer Encoder 2 tầng ($d_{\mathrm{model}}=64, h=4$) và đầu dự báo trực tiếp. Chuỗi gồm 12 token, không có token CLS hay type embedding; đầu dự báo đọc biểu diễn tại bước thời gian cuối.
      \item \textbf{Fusion Sales}: Biến thể của kiến trúc đề xuất nhưng chỉ sử dụng nhánh chuỗi thời gian (nhánh ảnh và text bị vô hiệu hóa hoàn toàn). Khác Sales-only, chuỗi gồm 13 token (thêm CLS), có type embedding và đầu dự báo đọc tại CLS; nhiều hơn 320 tham số (token CLS 64, type embedding 256). Đây là đối chứng cùng kiến trúc cho Fusion Full.
      \item \textbf{Fusion Sales+Image}: Kết hợp chuỗi thời gian bán hàng và vector ảnh CLIP bằng cách thêm token ảnh vào chuỗi token của Transformer Encoder.
      \item \textbf{Fusion Sales+Text}: Kết hợp chuỗi thời gian bán hàng và vector văn bản MiniLM bằng cách thêm token văn bản vào chuỗi token của Transformer Encoder.
      \item \textbf{Fusion Full}: Mô hình đề xuất hoàn chỉnh kết hợp đồng thời chuỗi bán hàng, ảnh CLIP và văn bản MiniLM.
    \end{itemize}
\end{enumerate}

Toàn bộ các mô hình học sâu đều được huấn luyện qua 3 random seed độc lập ($\text{seed} \in \{42, 43, 44\}$) để kiểm soát ảnh hưởng của việc khởi tạo trọng số ngẫu nhiên.

\subsection{Thiết kế 5 Kịch bản Thiếu Modality dưới Giao thức Same-checkpoint}
Để đo lường chính xác mức độ dễ tổn thương của mô hình khi gặp sự cố dữ liệu thực tế, nghiên cứu thiết lập giao thức \textbf{Same-checkpoint}: \emph{Toàn bộ các kịch bản thử nghiệm đều dùng chung một bộ trọng số mô hình đã được huấn luyện hoàn chỉnh ở chế độ chuẩn, chỉ can thiệp làm khuyết thiếu dữ liệu tại thời điểm đưa mẫu vào suy luận.}

Giao thức Same-checkpoint mô phỏng chính xác kịch bản vận hành thực tiễn: một hệ thống đã được triển khai lên máy chủ sản xuất và đột ngột gặp sự cố mất kết nối hoặc thiếu dữ liệu đầu vào. Năm kịch bản thiếu modality được thiết kế có kiểm soát gồm:
\begin{enumerate}
  \item \textbf{Kịch bản 1: Mất ảnh (\texttt{missing\_image})}: Vector ảnh CLIP bị thay thế bằng vector 0 ($\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}$).
  \item \textbf{Kịch bản 2: Mất văn bản (\texttt{missing\_text})}: Vector văn bản MiniLM bị thay thế bằng vector 0 ($\mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$).
  \item \textbf{Kịch bản 3: Mất cả ảnh và văn bản (\texttt{missing\_image\_text})}: Cả hai kênh tĩnh đều bị thay thế bằng vector 0 ($\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}, \mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$).
  \item \textbf{Kịch bản 4: Cắt ngắn lịch sử còn 6 tuần (\texttt{partial\_history})}: 6 tuần đầu của chuỗi lịch sử bị che bằng 0, mô hình chỉ còn quan sát được 6 tuần gần nhất.
  \item \textbf{Kịch bản 5: Cắt ngắn lịch sử còn 3 tuần (\texttt{partial\_history\_3})}: 9 tuần đầu bị che bằng 0, mô hình chỉ còn quan sát được 3 tuần gần nhất.
\end{enumerate}

Trong các đường cong suy giảm theo độ dài lịch sử, phân tích đối chiếu mở rộng ở cuối Chương V và hệ thống minh họa ở Chương VII, nghiên cứu đánh giá thêm một mốc trung gian là \textbf{cắt ngắn lịch sử còn 9 tuần (\texttt{partial\_history\_9}}, che 3 tuần đầu), tạo thành lưới 7 tình huống hoàn chỉnh khi tính cả trường hợp đủ dữ liệu (\texttt{full}).

\subsection{Độ đo Đánh giá}
\label{sec:metrics}
Gọi $y_n$ là lượng bán thực, $\hat y_n$ là dự báo (đơn vị lượng bán gốc) và $N$ là số điểm dự báo (gộp mọi sản phẩm, mốc và chân trời):
\begin{align}
\text{MAE} &= \frac{1}{N}\sum_{n=1}^{N} |y_n-\hat y_n|, &
\text{RMSE} &= \sqrt{\frac{1}{N}\sum_{n=1}^{N} (y_n-\hat y_n)^2},\\
\text{wMAPE} &= 100\cdot\frac{\sum_n |y_n-\hat y_n|}{\sum_n y_n}, &
\text{sMAPE} &= \frac{100}{N}\sum_{n=1}^{N} \frac{2|y_n-\hat y_n|}{|y_n|+|\hat y_n|}.
\end{align}
Trong sMAPE, số hạng có $y_n=\hat y_n=0$ được tính bằng 0; wMAPE không xác định khi tổng lượng bán thực bằng 0. MAE là độ đo chính (cũng là tiêu chí chọn checkpoint); RMSE nhạy hơn với sai số lớn. Riêng Chương VI dùng MAE trên thang $\log(1+y)$.

\textbf{Vì sao không dùng MAPE.} $\text{MAPE}=\frac{100}{N}\sum_n |y_n-\hat y_n|/y_n$ chia cho giá trị thực nên không xác định khi $y_n=0$. Trên tập test của đồ án, $82.7\%$ giá trị thực bằng 0, nên MAPE không tính được trên toàn tập; nếu chỉ tính trên các điểm khác 0 thì đánh giá bỏ qua phần lớn dữ liệu. Đồ án thay bằng wMAPE, chia tổng sai số cho tổng lượng bán. sMAPE được báo cáo để tham khảo: khi $y_n=0$ và $\hat y_n>0$, số hạng nhận giá trị tối đa $200\%$, nên sMAPE trên dữ liệu thưa rất lớn và kém ổn định.

\subsection{Phương pháp Kiểm định Thống kê Paired Block Bootstrap}
Khi so sánh hai mô hình dự báo $A$ và $B$, việc chỉ so sánh giá trị MAE trung bình đơn thuần là chưa đủ để khẳng định mô hình nào thực sự tốt hơn, vì sự chênh lệch có thể do nhiễu ngẫu nhiên. Để đưa ra kết luận có ý nghĩa thống kê nghiêm ngặt, nghiên cứu áp dụng phương pháp \textbf{Paired Block Bootstrap} (Kiểm định Bootstrap ghép cặp theo khối).

Do dữ liệu đánh giá gồm 11 mốc thời gian liên tiếp của cùng một sản phẩm, các mẫu dự báo của cùng một sản phẩm có tính tương quan nội tại (autocorrelation). Nếu tái chọn mẫu ngẫu nhiên độc lập từng điểm dự báo đơn lẻ, cấu trúc phụ thuộc thời gian sẽ bị phá vỡ. Do đó, quy trình tái chọn mẫu khối được thực hiện như sau:
\begin{enumerate}
  \item \textbf{Đơn vị tái chọn mẫu (Resampling Unit)}: Với mỗi cặp (sản phẩm, origin), sai số tuyệt đối của hai mô hình được tính trung bình trên hai horizon, tạo thành bảng hiệu sai số $7\,974 \times 11$. Hai nguồn phụ thuộc được tái chọn mẫu một cách độc lập: (i) theo sản phẩm, và (ii) theo các khối vòng gồm hai origin liên tiếp (circular block, độ dài 2) \cite{politis1992circular}.
  \item \textbf{Quy trình lặp Bootstrap}: Lặp lại $B = 400$ lần. Trong mỗi lần lặp $b \in \{1, \ldots, 400\}$, chọn ngẫu nhiên có hoàn lại 7\,974 sản phẩm và các khối hai origin để đủ 11 origin, rồi tính hiệu MAE trên mẫu tái chọn. Mỗi seed huấn luyện được phân tích riêng.
  \item \textbf{Tính toán hiệu sai số ghép cặp}: Với mỗi lần lặp $b$, tính hiệu MAE giữa hai mô hình trên cùng tập mẫu tái chọn:
    \begin{equation}
      \Delta \mathrm{MAE}^{(b)} = \mathrm{MAE}_A^{(b)} - \mathrm{MAE}_B^{(b)}.
    \end{equation}
  \item \textbf{Khoảng tin cậy 95\% (95\% Confidence Interval)}: Sắp xếp 400 giá trị $\Delta \mathrm{MAE}^{(b)}$ theo thứ tự tăng dần. Khoảng tin cậy 95\% được xác định bằng phân vị thứ 2.5\% và 97.5\%:
    \begin{equation}
      \mathrm{CI}_{95\%} = \Bigl[\Delta \mathrm{MAE}_{(0.025 \times B)}, \, \Delta \mathrm{MAE}_{(0.975 \times B)}\Bigr].
    \end{equation}
\end{enumerate}
Nếu khoảng tin cậy $\mathrm{CI}_{95\%}$ hoàn toàn nằm về phía âm (tức là cận trên $< 0$), ta xem sai số của mô hình $A$ thấp hơn mô hình $B$ ở seed tương ứng với khoảng tin cậy 95\% loại trừ số 0. Đây là phân tích thăm dò trên tập test đã được dùng lại, không phải kiểm định giả thuyết độc lập; kết quả được báo cáo riêng theo từng seed và không gộp thành một giá trị $p$.
"""
