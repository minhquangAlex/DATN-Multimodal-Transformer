# -*- coding: utf-8 -*-

CH3_METHODOLOGY = r"""\section{Phương pháp và Kiến trúc Đề xuất}
\subsection{Quy trình xử lý dữ liệu và Phân chia thời gian nghiêm ngặt}
Một trong những lỗi phổ biến nhất trong các nghiên cứu học máy ứng dụng cho chuỗi thời gian là hiện tượng rò rỉ dữ liệu (data leakage) -- khi thông tin từ tương lai vô tình được sử dụng trong quá trình chọn mẫu, chuẩn hóa đặc trưng hoặc huấn luyện mô hình. Khóa luận này thiết lập một quy trình xử lý dữ liệu chuẩn mực, đảm bảo tính phân tách tuyệt đối về mặt thời gian xuyên suốt từ Stage 1 đến Stage 5.

\subsubsection{Xây dựng bảng dữ liệu tuần cân bằng (Balanced Panel Data)}
Dữ liệu gốc là nhật ký giao dịch giao dịch mua bán từ cuộc thi H\&M, bao gồm các trường: thời gian mua (\texttt{t\_dat}), mã định danh khách hàng (\texttt{customer\_id}), mã định danh sản phẩm (\texttt{article\_id}) và giá giao dịch (\texttt{price}). Quy trình tổng hợp tuần được thực hiện theo các bước:
\begin{enumerate}
  \item \textbf{Chuẩn hóa lịch tuần ISO}: Chuyển đổi toàn bộ mốc thời gian giao dịch thành tuần ISO 8601 (từ năm 2018 tuần 38 đến năm 2020 tuần 38, tổng cộng $T = 104$ tuần liên tục).
  \item \textbf{Tổng hợp số lượng giao dịch}: Đếm tổng số lượt giao dịch ghi nhận của từng sản phẩm trong mỗi tuần theo công thức (\ref{eq:weekly-sales-ch1}).
  \item \textbf{Cân bằng bảng quan sát (Zero-filling)}: Đối với một mã sản phẩm đã chọn, nếu trong một tuần nhất định không phát sinh giao dịch, hệ thống tự động điền giá trị 0. Quy trình này tạo ra một bảng dữ liệu panel cân bằng hoàn chỉnh có kích thước $N \times 104$, đảm bảo chuỗi thời gian có bước nhảy đều đặn 1 tuần một lần.
\end{enumerate}

\subsubsection{Nguyên tắc chọn mẫu chống rò rỉ thông tin}
Tập dữ liệu gốc của H\&M chứa hơn 105.000 sản phẩm khác nhau. Để xây dựng một bài toán dự báo có ý nghĩa thống kê và kiểm soát được chi phí tính toán, nghiên cứu chọn ra cohort gồm 8.000 sản phẩm theo quy tắc nghiêm ngặt:
\begin{itemize}
  \item \textbf{Chỉ sử dụng dữ liệu trong giai đoạn huấn luyện (Train-only Selection)}: Toàn bộ tiêu chí chọn mẫu (tổng số tuần có bán hàng $\ge 20$ tuần và xếp hạng tổng lượng bán trong top đầu) chỉ được tính toán trên 80 tuần đầu tiên.
  \item \textbf{Tuyệt đối không dùng thông tin Validation và Test}: Không có bất kỳ thống kê nào từ 24 tuần tương lai tham gia vào quá trình lọc sản phẩm, ngăn chặn hoàn toàn hiện tượng "chọn trước người chiến thắng" (look-ahead selection bias).
\end{itemize}

\subsubsection{Phân tách thời gian nghiêm ngặt (Strict Temporal Split)}
Toàn bộ lưới thời gian 104 tuần được phân chia tuần tự thành ba tập dữ liệu tách biệt không giao nhau (Hình \ref{fig:time-split}):
\begin{itemize}
  \item \textbf{Tập Huấn luyện (Train Split)}: Gồm 80 tuần đầu tiên (từ tuần 2018-W38 đến 2020-W14, chiếm 76.9\% tổng thời gian).
  \item \textbf{Tập Kiểm định (Validation Split)}: Gồm 12 tuần tiếp theo (từ tuần 2020-W15 đến 2020-W26, chiếm 11.5\% thời gian), sử dụng để theo dõi loss, điều chỉnh siêu tham số và lưu checkpoint tốt nhất (Early Stopping).
  \item \textbf{Tập Kiểm tra (Test Split)}: Gồm 12 tuần cuối cùng (từ tuần 2020-W27 đến 2020-W38, chiếm 11.5\% thời gian), hoàn toàn bị cô lập và chỉ được dùng để đo lường chất lượng dự báo cuối cùng.
\end{itemize}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/time_split_v2.png}
\caption{Quy trình phân chia thời gian nghiêm ngặt 104 tuần của đồ án (80 tuần Train / 12 tuần Validation / 12 tuần Test) hoàn toàn ngăn ngừa rò rỉ thông tin tương lai.}
\label{fig:time-split}
\end{figure}

\subsection{Trích xuất và Kiểm định Embedding Đa phương thức}
\subsubsection{Quy trình trích xuất vector đặc trưng}
Từ tập 8.000 sản phẩm được chọn ở Stage 1, Stage 2 tiến hành xây dựng hai nguồn đặc trưng tĩnh:
\begin{itemize}
  \item \textbf{Đặc trưng văn bản}: Tạo chuỗi văn bản mô tả bằng cách kết hợp có cấu trúc các trường metadata: Tên sản phẩm (\texttt{prod\_name}), Nhóm sản phẩm (\texttt{product\_group\_name}), Loại sản phẩm (\texttt{product\_type\_name}) và Bản mô tả chi tiết (\texttt{detail\_desc}). Chuỗi văn bản sau đó được đưa qua mô hình \texttt{sentence-transformers/all-MiniLM-L6-v2} để thu được vector đặc trưng $\mathbf{e}_i^{\mathrm{txt}} \in \mathbb{R}^{384}$. Toàn bộ 8.000 sản phẩm (100\%) đều trích xuất thành công vector văn bản.
  \item \textbf{Đặc trưng hình ảnh}: Đọc các file ảnh sản phẩm độ phân giải chuẩn từ thư mục ảnh H\&M, tiền xử lý qua phép biến đổi chuẩn hóa CLIP (resize 224x224, chuẩn hóa mean/std ImageNet) và đưa qua bộ mã hóa thị giác của mô hình \texttt{openai/clip-vit-base-patch32} để thu được vector đặc trưng $\mathbf{e}_i^{\mathrm{img}} \in \mathbb{R}^{768}$.
\end{itemize}

\subsubsection{Kiểm định độ phủ và xác lập Cohort 7.974 sản phẩm}
Quá trình kiểm định dữ liệu thực tế phát hiện có chính xác 26 mã sản phẩm trong số 8.000 sản phẩm không tồn tại file ảnh thật trên đĩa (missing natural images). Thay vì tự ý bịa ra dữ liệu hoặc nội suy giả tạo, nghiên cứu đã thực hiện các bước chuẩn hóa:
\begin{enumerate}
  \item Tách riêng tập đối chứng chuẩn gồm \textbf{7.974 sản phẩm có đầy đủ ảnh thật} và văn bản để làm cohort đánh giá thống nhất cho toàn bộ các mô hình từ Stage 3 đến Stage 5.
  \item 26 sản phẩm thiếu ảnh tự nhiên được lưu giữ riêng để làm tập thử nghiệm độc lập cho kịch bản thiếu ảnh thực tế ở Stage 5.
\end{enumerate}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/product_groups_v2.png}
\caption{Phân bố các nhóm danh mục sản phẩm chính trên tập 8.000 mã hàng H\&M, trong đó nhóm trang phục chiếm tỷ trọng chi phối lớn nhất.}
\label{fig:product-groups}
\end{figure}

Hình \ref{fig:product-groups} thể hiện cơ cấu 14 nhóm danh mục hàng hóa trong tập dữ liệu nghiên cứu, trong đó nhóm \texttt{Garment Upper body} (Áo, sơ mi, áo khoác) và \texttt{Garment Lower body} (Quần, váy) chiếm hơn 60\% tổng số lượng sản phẩm.

\subsection{Kiến trúc Multimodal Transformer Đề xuất}
Kiến trúc mô hình được thiết kế theo nguyên lý hòa trộn muộn (late fusion) có cấu trúc, tách bạch rõ ràng giữa nhánh xử lý chuỗi thời gian động và các nhánh chiếu đặc trưng tĩnh (Hình \ref{fig:arch-proposed}).

\begin{figure}[!htbp]
\centering
\resizebox{\textwidth}{!}{
\begin{tikzpicture}[
  box/.style={draw=hcmutblue,rounded corners=3pt,fill=blue!4,align=center,
              text width=2.5cm,minimum height=1.0cm,font=\footnotesize,inner sep=4pt},
  fusion/.style={draw=hcmutblue,rounded corners=3pt,fill=blue!12,align=center,
              text width=2.8cm,minimum height=1.1cm,font=\small\bfseries,inner sep=4pt},
  arrow/.style={-{Stealth[length=2.5mm]},thick,hcmutblue},
  drop/.style={draw=orange!80!black,rounded corners=3pt,fill=orange!8,align=center,
              text width=2.5cm,minimum height=0.9cm,font=\footnotesize,dashed}]

  % Input nodes
  \node[box] (hist) at (0, 2.5) {Chuỗi bán hàng 12 tuần\\$\mathbf{x} \in \mathbb{R}^{B \times 12 \times 1}$};
  \node[box] (image) at (0, 0.0) {Vector ảnh CLIP\\$\mathbf{e}^{\mathrm{img}} \in \mathbb{R}^{B \times 768}$};
  \node[box] (text) at (0, -2.5) {Vector văn bản MiniLM\\$\mathbf{e}^{\mathrm{txt}} \in \mathbb{R}^{B \times 384}$};

  % Projections
  \node[box] (proj_h) at (3.8, 2.5) {Temporal Encoder\\Transformer ($d=64$)};
  \node[drop] (proj_i) at (3.8, 0.0) {Visual Projection\\MLP $768 \to 64$\\(Modality Dropout)};
  \node[drop] (proj_t) at (3.8, -2.5) {Textual Projection\\MLP $384 \to 64$\\(Modality Dropout)};

  % Fusion
  \node[fusion] (fuse) at (8.0, 0.0) {Fusion Block\\Ghép Concatenation\\$\mathbb{R}^{B \times 192} \to \mathbb{R}^{B \times 64}$};

  % Head & Output
  \node[box] (head) at (11.8, 0.0) {Decoder Head\\MLP $64 \to 32 \to 2$\\Direct Multi-horizon};
  \node[box,fill=green!8,draw=green!60!black] (out) at (15.0, 0.0) {Dự báo lượng bán\\$\hat{y}_{t+1}, \hat{y}_{t+2} \in \mathbb{R}^2$};

  % Connections
  \draw[arrow] (hist) -- (proj_h);
  \draw[arrow] (image) -- (proj_i);
  \draw[arrow] (text) -- (proj_t);

  \draw[arrow] (proj_h.east) -- ++(0.8,0) |- (fuse.west);
  \draw[arrow] (proj_i.east) -- (fuse.west);
  \draw[arrow] (proj_t.east) -- ++(0.8,0) |- (fuse.west);

  \draw[arrow] (fuse) -- (head);
  \draw[arrow] (head) -- (out);

\end{tikzpicture}
}
\caption{Kiến trúc Multimodal Transformer đề xuất với các nhánh chiếu riêng biệt, cơ chế Modality Dropout và đầu giải mã đa bước trực tiếp.}
\label{fig:arch-proposed}
\end{figure}

\subsubsection{Kích thước tensor chi tiết qua từng khối kiến trúc}
Quy trình biến đổi dữ liệu qua các khối mạng diễn ra với các kích thước tensor cụ thể như sau:
\begin{enumerate}
  \item \textbf{Nhánh mã hóa chuỗi thời gian (Temporal Encoder Branch)}:
    \begin{itemize}
      \item Tensor đầu vào: $\mathbf{x} \in \mathbb{R}^{B \times 12 \times 1}$ (với $B$ là kích thước mini-batch, $L=12$ tuần lịch sử).
      \item Chiếu tuyến tính sơ bộ: Ánh xạ từ 1 chiều lên không gian mô hình: $\mathbf{H}_0 = \mathbf{x} W_{\mathrm{in}} + \mathbf{b}_{\mathrm{in}} \in \mathbb{R}^{B \times 12 \times 64}$.
      \item Cộng mã hóa vị trí hình sin: $\mathbf{H}_0 \leftarrow \mathbf{H}_0 + \mathbf{PE}$, với $\mathbf{PE}$ định nghĩa theo (\ref{eq:pe-sin})--(\ref{eq:pe-cos}).
      \item Khối Transformer Encoder: Gồm 2 lớp Transformer Encoder tuần tự, mỗi lớp có 4 đầu chú ý ($h=4$, $d_k = 16$), số chiều tầng ẩn truyền thẳng $d_{\mathrm{ff}} = 128$, hàm kích hoạt GELU và Dropout tỷ lệ 0.1:
        \begin{equation}
          \mathbf{H}_l = \mathrm{LayerNorm}\bigl(\mathbf{H}_{l-1} + \mathrm{MHA}(\mathbf{H}_{l-1})\bigr), \quad l \in \{1, 2\}.
        \end{equation}
      \item Gom đặc trưng thời gian (Temporal Pooling): Trích xuất vector biểu diễn tại bước thời gian cuối cùng $t$ kết hợp gom trung bình để thu được vector ngữ cảnh động: $\mathbf{h}_{\mathrm{temporal}} \in \mathbb{R}^{B \times 64}$.
    \end{itemize}
  \item \textbf{Nhánh chiếu đặc trưng thị giác (Visual Projection Branch)}:
    \begin{itemize}
      \item Tensor đầu vào: $\mathbf{e}^{\mathrm{img}} \in \mathbb{R}^{B \times 768}$.
      \item Chiếu phi tuyến qua mạng MLP 2 tầng kèm LayerNorm và GELU:
        \begin{equation}
          \mathbf{h}_{\mathrm{img}} = \mathrm{MLP}_{\mathrm{img}}(\mathbf{e}^{\mathrm{img}}) = \mathrm{GELU}(\mathrm{LayerNorm}(\mathbf{e}^{\mathrm{img}} W_{i1})) W_{i2} \in \mathbb{R}^{B \times 64}.
        \end{equation}
    \end{itemize}
  \item \textbf{Nhánh chiếu đặc trưng ngôn ngữ (Textual Projection Branch)}:
    \begin{itemize}
      \item Tensor đầu vào: $\mathbf{e}^{\mathrm{txt}} \in \mathbb{R}^{B \times 384}$.
      \item Chiếu phi tuyến qua mạng MLP 2 tầng tương tự:
        \begin{equation}
          \mathbf{h}_{\mathrm{txt}} = \mathrm{MLP}_{\mathrm{txt}}(\mathbf{e}^{\mathrm{txt}}) = \mathrm{GELU}(\mathrm{LayerNorm}(\mathbf{e}^{\mathrm{txt}} W_{t1})) W_{t2} \in \mathbb{R}^{B \times 64}.
        \end{equation}
    \end{itemize}
  \item \textbf{Khối hòa trộn đa phương thức (Multimodal Fusion Block)}:
    \begin{itemize}
      \item Ghép nối ba vector đặc trưng cùng kích thước 64 chiều:
        \begin{equation}
          \mathbf{h}_{\mathrm{fused\_in}} = \bigl[ \mathbf{h}_{\mathrm{temporal}} \,\|\, \mathbf{h}_{\mathrm{img}} \,\|\, \mathbf{h}_{\mathrm{txt}} \bigr] \in \mathbb{R}^{B \times 192}.
        \end{equation}
      \item Hòa trộn qua lớp tuyến tính kết hợp chuẩn hóa:
        \begin{equation}
          \mathbf{h}_{\mathrm{fused}} = \mathrm{LayerNorm}\bigl(\mathrm{GELU}(\mathbf{h}_{\mathrm{fused\_in}} W_{\mathrm{fuse}} + \mathbf{b}_{\mathrm{fuse}})\bigr) \in \mathbb{R}^{B \times 64}.
        \end{equation}
    \end{itemize}
  \item \textbf{Đầu giải mã đa bước trực tiếp (Direct Multi-horizon Decoder Head)}:
    \begin{itemize}
      \item Mạng MLP giải mã từ không gian hòa trộn sang dự báo cho cả hai tuần kế tiếp:
        \begin{equation}
          \hat{\mathbf{z}} = (\hat{z}_{t+1}, \hat{z}_{t+2}) = \mathrm{Linear}(32 \to 2)\Bigl(\mathrm{GELU}\bigl(\mathrm{Linear}(64 \to 32)(\mathbf{h}_{\mathrm{fused}})\bigr)\Bigr) \in \mathbb{R}^{B \times 2}.
        \end{equation}
    \end{itemize}
\end{enumerate}

\subsection{Cơ chế Điều chuẩn Modality Dropout trong Huấn luyện}
Để trang bị cho mô hình khả năng miễn nhiễm trước tình trạng mất mát thông tin, đề tài đề xuất cơ chế huấn luyện với \textbf{Modality Dropout}.

\subsubsection{Cơ chế mặt nạ ngẫu nhiên Bernoulli}
Trong mỗi bước lặp huấn luyện (training iteration), với mỗi mẫu dữ liệu $b \in \{1, \ldots, B\}$, hệ thống sinh hai biến ngẫu nhiên độc lập tuân theo phân phối Bernoulli:
\begin{align}
 m_{\mathrm{img}}^{(b)} &\sim \mathrm{Bernoulli}(1 - p), \\
 m_{\mathrm{txt}}^{(b)} &\sim \mathrm{Bernoulli}(1 - p),
\end{align}
trong đó $p \in [0, 1]$ là xác suất che modality (nghiên cứu chọn mức chuẩn $p = 0.2$). Khi $m^{(b)} = 0$, phương thức tương ứng bị che khuất. Trong cài đặt thực tế, cơ chế này cũng được áp dụng độc lập, với cùng xác suất $p$, cho chuỗi lịch sử bán hàng: khi bị che, 6 tuần đầu của chuỗi 12 tuần được đặt bằng 0 và đánh dấu bằng mặt nạ lịch sử.

Vector đưa vào các nhánh chiếu tương ứng được biến đổi theo quy tắc:
\begin{align}
 \tilde{\mathbf{e}}_{\mathrm{img}}^{(b)} &= m_{\mathrm{img}}^{(b)} \cdot \mathbf{e}_{\mathrm{img}}^{(b)} + (1 - m_{\mathrm{img}}^{(b)}) \cdot \mathbf{v}_{\mathrm{mask}}^{\mathrm{img}}, \\
 \tilde{\mathbf{e}}_{\mathrm{txt}}^{(b)} &= m_{\mathrm{txt}}^{(b)} \cdot \mathbf{e}_{\mathrm{txt}}^{(b)} + (1 - m_{\mathrm{txt}}^{(b)}) \cdot \mathbf{v}_{\mathrm{mask}}^{\mathrm{txt}}.
\end{align}

\subsubsection{Chiến lược điền 0 (Zero Imputation) và Vector học được (Learned Mask)}
Khóa luận khảo sát hai biến thể cụ thể cho vector mặt nạ $\mathbf{v}_{\mathrm{mask}}$:
\begin{enumerate}
  \item \textbf{Mô hình Zero Imputation (\texttt{dropout\_zero\_p02})}: Thiết lập cố định $\mathbf{v}_{\mathrm{mask}}^{\mathrm{img}} = \mathbf{0} \in \mathbb{R}^{768}$ và $\mathbf{v}_{\mathrm{mask}}^{\mathrm{txt}} = \mathbf{0} \in \mathbb{R}^{384}$. Phép điền 0 không tạo ra bất kỳ trọng số mới nào, đồng thời tại thời điểm suy luận (inference), bất cứ khi nào một modality bị thiếu, hệ thống chỉ việc truyền vector 0 vào mô hình.
  \item \textbf{Mô hình Mask học được (\texttt{learned\_mask})}: Khởi tạo các vector tham số học được $\mathbf{u}_{\mathrm{img}}, \mathbf{u}_{\mathrm{txt}}, \mathbf{u}_{\mathrm{hist}} \in \mathbb{R}^{64}$ (cùng chiều với token của mô hình), thay thế token ảnh, văn bản hoặc chuỗi lịch sử tương ứng khi modality bị thiếu và được tối ưu hóa đồng thời cùng các trọng số khác của mạng.
\end{enumerate}

\subsection{Hàm mất mát và Thuật toán Tối ưu hóa}
\subsubsection{Phân tích toán học của hàm mất mát Log1p MSE}
Chuỗi thời gian bán lẻ có đặc trưng phân phối lệch phải với phương sai tăng theo giá trị trung bình (heteroscedasticity). Nếu huấn luyện trực tiếp bằng hàm mất mát MSE trên thang đo số lượng gốc:
\begin{equation}
 \mathcal{L}_{\mathrm{raw}} = \frac{1}{B \cdot H} \sum_{b=1}^B \sum_{h=1}^H (y_{b,h} - \hat{y}_{b,h})^2,
\end{equation}
gradient của hàm mất mát sẽ bị chi phối hoàn toàn bởi một vài mặt hàng có doanh số bán đột biến hàng trăm sản phẩm, khiến mô hình bỏ qua 99\% các mặt hàng còn lại.

Để giải quyết vấn đề này, mô hình áp dụng hàm mất mát Log1p MSE:
\begin{equation}
 \mathcal{L}_{\mathrm{log1p}}(y, \hat{y}) = \frac{1}{B \cdot H} \sum_{b=1}^B \sum_{h=1}^H \Bigl[\log(1 + y_{b,h}) - \log(1 + \hat{y}_{b,h})\Bigr]^2 = \frac{1}{B \cdot H} \sum_{b=1}^B \sum_{h=1}^H (z_{b,h} - \hat{z}_{b,h})^2.
 \label{eq:log1p-mse}
\end{equation}

Đạo hàm riêng của $\mathcal{L}_{\mathrm{log1p}}$ đối với dự báo thang đo gốc $\hat{y}$ có dạng:
\begin{equation}
 \frac{\partial \mathcal{L}_{\mathrm{log1p}}}{\partial \hat{y}_{b,h}} = -\frac{2}{B \cdot H} \cdot \frac{\log(1 + y_{b,h}) - \log(1 + \hat{y}_{b,h})}{1 + \hat{y}_{b,h}}.
\end{equation}
Hệ số co giãn $1 / (1 + \hat{y}_{b,h})$ đóng vai trò tự động làm mịn (damping factor): khi giá trị lượng bán lớn, độ nhạy của gradient giảm dần theo hàm nghịch đảo, ngăn ngừa hiện tượng bùng nổ gradient (gradient explosion) và buộc mạng nơ-ron phải học cách dự báo chính xác trên toàn bộ dải phân phối từ sản phẩm thưa đến sản phẩm bán chạy.

\subsubsection{Thuật toán Huấn luyện và Suy luận}
Quy trình huấn luyện hoàn chỉnh với Modality Dropout và quy trình suy luận kiểm thử được mô tả chi tiết trong Thuật toán \ref{alg:train} và Thuật toán \ref{alg:eval}.

\begin{table}[!htbp]
\centering
\caption{Thuật toán 1: Quy trình Huấn luyện Multimodal Transformer với Modality Dropout.}
\label{alg:train}
\begin{tabularx}{\textwidth}{X}
\toprule
\textbf{Đầu vào}: Tập dữ liệu train $\mathcal{D}_{\mathrm{train}}$, hệ số dropout $p = 0.2$, tốc độ học $\eta = 10^{-3}$, số epoch tối đa $E = 30$, patience $= 5$.\\
\textbf{Đầu ra}: Bộ trọng số tối ưu $\theta^*$.\\
\midrule
1: Khởi tạo trọng số mô hình $\theta$ ngẫu nhiên theo khởi tạo mặc định của PyTorch.\\
2: \textbf{for} epoch = 1 \textbf{to} $E$ \textbf{do}\\
3: \quad Xáo trộn tập huấn luyện $\mathcal{D}_{\mathrm{train}}$ và chia thành các mini-batch $\mathcal{B}$.\\
4: \quad \textbf{for} mỗi batch $(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}}, \mathbf{y}) \in \mathcal{B}$ \textbf{do}\\
5: \qquad Biến đổi logarit biến mục tiêu: $\mathbf{z} \leftarrow \log(1 + \mathbf{y})$.\\
6: \qquad Sinh mặt nạ nhị phân: $m_{\mathrm{img}} \sim \mathrm{Bernoulli}(1 - p)$, $m_{\mathrm{txt}} \sim \mathrm{Bernoulli}(1 - p)$.\\
7: \qquad Áp dụng mặt nạ: $\tilde{\mathbf{e}}^{\mathrm{img}} \leftarrow m_{\mathrm{img}} \cdot \mathbf{e}^{\mathrm{img}}$, $\tilde{\mathbf{e}}^{\mathrm{txt}} \leftarrow m_{\mathrm{txt}} \cdot \mathbf{e}^{\mathrm{txt}}$.\\
8: \qquad Lan truyền tiến (Forward pass): $\hat{\mathbf{z}} \leftarrow f_\theta(\mathbf{x}, \tilde{\mathbf{e}}^{\mathrm{img}}, \tilde{\mathbf{e}}^{\mathrm{txt}})$.\\
9: \qquad Tính hàm mất mát MSE: $\mathcal{L} \leftarrow \frac{1}{B \cdot H} \|\mathbf{z} - \hat{\mathbf{z}}\|_2^2$.\\
10: \qquad Lan truyền ngược (Backward pass): $\mathbf{g} \leftarrow \nabla_\theta \mathcal{L}$.\\
11: \qquad Cắt chuẩn gradient (Gradient clipping): $\mathbf{g} \leftarrow \mathbf{g} \cdot \min(1, 1.0 / \|\mathbf{g}\|_2)$.\\
12: \qquad Cập nhật trọng số bằng thuật toán Adam: $\theta \leftarrow \mathrm{Adam}(\theta, \mathbf{g}, \eta)$.\\
13: \quad \textbf{end for}\\
14: \quad Đánh giá MAE (theo đơn vị lượng bán gốc) trên tập Validation; lưu checkpoint $\theta^*$ nếu validation MAE cải thiện, dừng sớm nếu không cải thiện sau 5 epoch liên tiếp.\\
15: \textbf{end for}\\
16: \textbf{return} Checkpoint tối ưu $\theta^*$.\\
\bottomrule
\end{tabularx}
\end{table}

\begin{table}[!htbp]
\centering
\caption{Thuật toán 2: Quy trình Đánh giá Suy luận trong Điều kiện Thiếu Modality.}
\label{alg:eval}
\begin{tabularx}{\textwidth}{X}
\toprule
\textbf{Đầu vào}: Mô hình đã huấn luyện $f_{\theta^*}$, tập kiểm tra $\mathcal{D}_{\mathrm{test}}$, kịch bản thiếu dữ liệu $S$.\\
\textbf{Đầu ra}: Các chỉ số định lượng đánh giá sai số (MAE, RMSE, wMAPE, sMAPE).\\
\midrule
1: Thiết lập mô hình ở chế độ suy luận: $f_{\theta^*}.\mathrm{eval}()$, tắt hoàn toàn dropout nội bộ.\\
2: \textbf{for} mỗi mẫu kiểm tra $(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}}, \mathbf{y}) \in \mathcal{D}_{\mathrm{test}}$ \textbf{do}\\
3: \quad Áp dụng kịch bản thiếu dữ liệu $S$ theo nguyên tắc \texttt{same\_checkpoint}:\\
4: \quad \textbf{if} $S = \text{'missing\_image'}$ \textbf{then} $\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}$;\\
5: \quad \textbf{else if} $S = \text{'missing\_text'}$ \textbf{then} $\mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$;\\
6: \quad \textbf{else if} $S = \text{'missing\_image\_text'}$ \textbf{then} $\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}, \mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$;\\
7: \quad \textbf{else if} $S = \text{'partial\_history\_6'}$ \textbf{then} che 6 tuần đầu của $\mathbf{x}$ bằng 0;\\
8: \quad \textbf{else if} $S = \text{'partial\_history\_3'}$ \textbf{then} che 9 tuần đầu của $\mathbf{x}$ bằng 0;\\
9: \quad Lan truyền tiến: $\hat{\mathbf{z}} \leftarrow f_{\theta^*}(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}})$.\\
10: \quad Nghịch đảo dự báo về thang đo gốc: $\hat{\mathbf{y}} \leftarrow \max(0, \exp(\hat{\mathbf{z}}) - 1)$.\\
11: \quad Lưu cặp giá trị thực tế và dự báo $(\mathbf{y}, \hat{\mathbf{y}})$.\\
12: \textbf{end for}\\
13: Tính toán các chỉ số MAE, RMSE, wMAPE, sMAPE trên toàn bộ các cặp dự báo tích lũy.\\
14: \textbf{return} Bảng tổng hợp chỉ số thực nghiệm.\\
\bottomrule
\end{tabularx}
\end{table}
"""
