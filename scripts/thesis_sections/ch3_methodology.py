# -*- coding: utf-8 -*-

CH3_METHODOLOGY = r"""\section{Phương pháp và Kiến trúc Đề xuất}
\subsection{Quy trình xử lý dữ liệu và Phân chia thời gian nghiêm ngặt}
Một trong những lỗi phổ biến nhất trong các nghiên cứu học máy ứng dụng cho chuỗi thời gian là hiện tượng rò rỉ dữ liệu (data leakage) -- khi thông tin từ tương lai vô tình được sử dụng trong quá trình chọn mẫu, chuẩn hóa đặc trưng hoặc huấn luyện mô hình. Đồ án này thiết lập một quy trình xử lý dữ liệu chuẩn mực, đảm bảo phân tách chặt chẽ về mặt thời gian xuyên suốt từ Stage 1 đến Stage 5.

\subsubsection{Xây dựng bảng dữ liệu tuần cân bằng (Balanced Panel Data)}
Dữ liệu gốc là nhật ký giao dịch mua bán từ cuộc thi H\&M, bao gồm các trường: thời gian mua (\texttt{t\_dat}), mã định danh khách hàng (\texttt{customer\_id}), mã định danh sản phẩm (\texttt{article\_id}) và giá giao dịch (\texttt{price}). Quy trình tổng hợp tuần được thực hiện theo các bước:
\begin{enumerate}
  \item \textbf{Chuẩn hóa lịch tuần ISO}: Chuyển đổi toàn bộ mốc thời gian giao dịch thành tuần ISO 8601 (từ năm 2018 tuần 39 đến năm 2020 tuần 38, tổng cộng $T = 104$ tuần liên tục).
  \item \textbf{Tổng hợp số lượng giao dịch}: Đếm tổng số lượt giao dịch ghi nhận của từng sản phẩm trong mỗi tuần theo công thức (\ref{eq:weekly-sales-ch1}).
  \item \textbf{Cân bằng bảng quan sát (Zero-filling)}: Đối với một mã sản phẩm đã chọn, nếu trong một tuần nhất định không phát sinh giao dịch, hệ thống tự động điền giá trị 0. Quy trình này tạo ra một bảng dữ liệu panel cân bằng hoàn chỉnh có kích thước $N \times 104$, đảm bảo chuỗi thời gian có bước nhảy đều đặn 1 tuần một lần.
\end{enumerate}

\subsubsection{Nguyên tắc chọn mẫu chống rò rỉ thông tin}
Tập dữ liệu gốc của H\&M chứa hơn 105\,000 sản phẩm khác nhau. Để xây dựng một bài toán dự báo có ý nghĩa thống kê và kiểm soát được chi phí tính toán, nghiên cứu chọn ra cohort gồm 8\,000 sản phẩm theo quy tắc nghiêm ngặt:
\begin{itemize}
  \item \textbf{Chỉ sử dụng dữ liệu trong giai đoạn huấn luyện (Train-only Selection)}: Toàn bộ tiêu chí chọn mẫu (số tuần có bán hàng $\ge 20$ và tổng số giao dịch $\ge 50$) chỉ được tính toán trên 80 tuần đầu tiên. Có 33\,514 sản phẩm đạt ngưỡng; từ tập này, 8\,000 sản phẩm được lấy mẫu ngẫu nhiên phân tầng theo nhóm hàng (seed 42), không xếp hạng theo lượng bán.
  \item \textbf{Tuyệt đối không dùng thông tin Validation và Test}: Không có bất kỳ thống kê nào từ 24 tuần tương lai tham gia vào quá trình lọc sản phẩm, ngăn chặn hoàn toàn hiện tượng "chọn trước người chiến thắng" (look-ahead selection bias).
\end{itemize}

Ngưỡng trên chỉ áp dụng cho giai đoạn huấn luyện, nên ``warm-start'' không có nghĩa là sản phẩm còn đang bán ở giai đoạn kiểm tra: $51.24\%$ mẫu test thuộc sản phẩm không bán được đơn vị nào trong 12 tuần trước mốc dự báo (Mục~\ref{sec:supplement} của Chương V).

\subsubsection{Phân tách thời gian nghiêm ngặt (Strict Temporal Split)}
Toàn bộ lưới thời gian 104 tuần được phân chia tuần tự thành ba tập dữ liệu tách biệt không giao nhau (Hình \ref{fig:time-split}):
\begin{itemize}
  \item \textbf{Tập Huấn luyện (Train Split)}: Gồm 80 tuần đầu tiên (từ tuần 2018-W39 đến 2020-W14, chiếm 76.9\% tổng thời gian).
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
Từ tập 8\,000 sản phẩm được chọn ở Stage 1, Stage 2 tiến hành xây dựng hai nguồn đặc trưng tĩnh:
\begin{itemize}
  \item \textbf{Đặc trưng văn bản}: Tạo chuỗi văn bản mô tả bằng cách kết hợp có cấu trúc các trường metadata: Tên sản phẩm (\texttt{prod\_name}), Nhóm sản phẩm (\texttt{product\_group\_name}), Loại sản phẩm (\texttt{product\_type\_name}) và Bản mô tả chi tiết (\texttt{detail\_desc}). Chuỗi văn bản sau đó được đưa qua mô hình \texttt{sentence-transformers/all-MiniLM-L6-v2} để thu được vector đặc trưng $\mathbf{e}_i^{\mathrm{txt}} \in \mathbb{R}^{384}$. Toàn bộ 8\,000 sản phẩm (100\%) đều trích xuất thành công vector văn bản.
  \item \textbf{Đặc trưng hình ảnh}: Đọc các file ảnh sản phẩm độ phân giải chuẩn từ thư mục ảnh H\&M, tiền xử lý qua phép biến đổi chuẩn hóa CLIP (resize 224x224, chuẩn hóa theo mean/std của CLIP) và đưa qua bộ mã hóa thị giác của mô hình \texttt{openai/clip-vit-base-patch32} để lấy \texttt{pooler\_output} (trước phép chiếu 512 chiều của CLIP) rồi chuẩn hóa $L_2$, thu được vector đặc trưng $\mathbf{e}_i^{\mathrm{img}} \in \mathbb{R}^{768}$. Với 26 trong số 8\,000 sản phẩm ban đầu không có file ảnh gốc, embedding ảnh được đặt bằng vector 0 và cờ khả dụng của ảnh bằng 0.
\end{itemize}

\subsubsection{Kiểm định độ phủ và xác lập Cohort \texorpdfstring{7\,974}{7 974} sản phẩm}
Quá trình kiểm định dữ liệu thực tế phát hiện có chính xác 26 mã sản phẩm trong số 8\,000 sản phẩm không tồn tại file ảnh thật trên đĩa (missing natural images). Thay vì tự ý bịa ra dữ liệu hoặc nội suy giả tạo, nghiên cứu đã thực hiện các bước chuẩn hóa:
\begin{enumerate}
  \item Tách riêng tập đối chứng chuẩn gồm \textbf{7\,974 sản phẩm có đầy đủ ảnh thật} và văn bản để làm cohort đánh giá thống nhất cho toàn bộ các mô hình từ Stage 3 đến Stage 5.
  \item 26 sản phẩm thiếu ảnh tự nhiên được giữ riêng, ngoài cohort 7\,974, và được đánh giá bổ sung ở Stage 5 (Bảng~\ref{tab:natural-missing}).
\end{enumerate}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/product_groups_v2.png}
\caption{Phân bố các nhóm danh mục sản phẩm chính trên tập 8\,000 mã hàng H\&M, trong đó nhóm trang phục chiếm tỷ trọng chi phối lớn nhất.}
\label{fig:product-groups}
\end{figure}

Hình \ref{fig:product-groups} thể hiện cơ cấu 14 nhóm danh mục hàng hóa trong tập dữ liệu nghiên cứu, trong đó nhóm \texttt{Garment Upper body} (Áo, sơ mi, áo khoác) và \texttt{Garment Lower body} (Quần, váy) chiếm hơn 60\% tổng số lượng sản phẩm.

\subsection{Kiến trúc Multimodal Transformer Đề xuất}
Kiến trúc mô hình được thiết kế theo nguyên lý hòa trộn ở mức token (token-level fusion): chuỗi bán hàng, vector ảnh và vector văn bản đều được chiếu về cùng không gian $d_{\mathrm{model}}=64$ thành các token, cộng với type embedding để phân biệt loại token, rồi đưa chung vào một Transformer Encoder, trong đó mọi token có thể chú ý tới nhau. Một token CLS học được đóng vai trò đầu ra, từ đó đầu giải mã dự báo trực tiếp cả hai tuần kế tiếp (Hình \ref{fig:arch-proposed}). Mô tả dưới đây bám theo cài đặt trong \texttt{src/models/multimodal\_transformer.py}.

\begin{figure}[!htbp]
\centering
\resizebox{\textwidth}{!}{
\begin{tikzpicture}[
  box/.style={draw=hcmutblue,rounded corners=3pt,fill=blue!4,align=center,
              text width=2.9cm,minimum height=1.0cm,font=\footnotesize,inner sep=4pt},
  fusion/.style={draw=hcmutblue,rounded corners=3pt,fill=blue!12,align=center,
              text width=3.2cm,minimum height=1.1cm,font=\footnotesize\bfseries,inner sep=4pt},
  arrow/.style={-{Stealth[length=2.5mm]},thick,hcmutblue},
  drop/.style={draw=orange!80!black,rounded corners=3pt,fill=orange!8,align=center,
              text width=2.9cm,minimum height=0.9cm,font=\footnotesize,dashed}]

  % Input nodes
  \node[box] (hist) at (0, 2.5) {Chuỗi bán hàng 12 tuần (log1p)\\$\mathbf{x} \in \mathbb{R}^{B \times 12 \times 1}$};
  \node[box] (image) at (0, 0.0) {Vector ảnh CLIP\\$\mathbf{e}^{\mathrm{img}} \in \mathbb{R}^{B \times 768}$};
  \node[box] (text) at (0, -2.5) {Vector văn bản MiniLM\\$\mathbf{e}^{\mathrm{txt}} \in \mathbb{R}^{B \times 384}$};

  % Token projections (modality dropout acts on these channels)
  \node[drop] (proj_h) at (4.4, 2.5) {Linear $1 \to 64$\\+ PE + type embedding\\(Modality Dropout)};
  \node[drop] (proj_i) at (4.4, 0.0) {Linear $768 \to 64$\\+ type embedding\\(Modality Dropout)};
  \node[drop] (proj_t) at (4.4, -2.5) {Linear $384 \to 64$\\+ type embedding\\(Modality Dropout)};
  \node[box] (cls) at (4.4, 5.0) {Token CLS\\(tham số học được)};

  % Token sequence and encoder
  \node[fusion] (seq) at (9.0, 1.25) {Chuỗi 15 token\\$\in \mathbb{R}^{B \times 15 \times 64}$\\ {[CLS, 12 sales, ảnh, text]}};
  \node[fusion] (enc) at (13.4, 1.25) {Transformer Encoder\\2 lớp, 4 đầu chú ý\\$d_{\mathrm{ff}}=128$};

  % Head & Output
  \node[box] (head) at (17.7, 1.25) {Đầu ra tại token CLS\\MLP $64 \to 32 \to 2$};
  \node[box,fill=green!8,draw=green!60!black] (out) at (21.6, 1.25) {Dự báo (thang log1p)\\$\hat{\mathbf{z}} \in \mathbb{R}^{B \times 2}$};

  % Connections
  \draw[arrow] (hist) -- (proj_h);
  \draw[arrow] (image) -- (proj_i);
  \draw[arrow] (text) -- (proj_t);

  \draw[arrow] (proj_h.east) -- ++(0.8,0) |- (seq.west);
  \draw[arrow] (proj_i.east) -- (seq.west);
  \draw[arrow] (proj_t.east) -- ++(0.8,0) |- (seq.west);
  \draw[arrow] (cls.east) -| (seq.north);

  \draw[arrow] (seq) -- (enc);
  \draw[arrow] (enc) -- (head);
  \draw[arrow] (head) -- (out);

\end{tikzpicture}
}
\caption{Kiến trúc Multimodal Transformer: các kênh sales, ảnh và văn bản được chiếu thành token, ghép với token CLS và đưa vào một Transformer Encoder chung; Modality Dropout tác động lên ba kênh đầu vào (nét đứt).}
\label{fig:arch-proposed}
\end{figure}

\subsubsection{Kích thước tensor chi tiết qua từng khối kiến trúc}
Quy trình biến đổi dữ liệu qua các khối mạng diễn ra với các kích thước tensor cụ thể như sau (với $B$ là kích thước mini-batch):
\begin{enumerate}
  \item \textbf{Đầu vào}: chuỗi bán hàng đã biến đổi $\mathbf{x} = \log(1+\text{sales}) \in \mathbb{R}^{B \times 12 \times 1}$ ($L=12$ tuần lịch sử); vector ảnh $\mathbf{e}^{\mathrm{img}} \in \mathbb{R}^{B \times 768}$; vector văn bản $\mathbf{e}^{\mathrm{txt}} \in \mathbb{R}^{B \times 384}$; cùng các cờ khả dụng của ảnh, văn bản và mặt nạ lịch sử.
  \item \textbf{Chiếu thành token}: mỗi kênh đi qua một lớp tuyến tính riêng và được cộng một type embedding $\mathbf{t}_k \in \mathbb{R}^{64}$ ($k=0,1,2,3$ lần lượt cho CLS, sales, ảnh, văn bản):
    \begin{align}
      \mathbf{H}_{\mathrm{sales}} &= \mathbf{x} W_{s} + \mathbf{b}_{s} + \mathbf{PE} + \mathbf{t}_1 \in \mathbb{R}^{B \times 12 \times 64}, \\
      \mathbf{h}_{\mathrm{img}} &= \mathbf{e}^{\mathrm{img}} W_{i} + \mathbf{b}_{i} + \mathbf{t}_2 \in \mathbb{R}^{B \times 1 \times 64}, \\
      \mathbf{h}_{\mathrm{txt}} &= \mathbf{e}^{\mathrm{txt}} W_{t} + \mathbf{b}_{t} + \mathbf{t}_3 \in \mathbb{R}^{B \times 1 \times 64},
    \end{align}
    trong đó $\mathbf{PE}$ là mã hóa vị trí hình sin theo (\ref{eq:pe-sin})--(\ref{eq:pe-cos}) chỉ áp dụng cho các token sales, và $W_s \in \mathbb{R}^{1 \times 64}$, $W_i \in \mathbb{R}^{768 \times 64}$, $W_t \in \mathbb{R}^{384 \times 64}$. Token CLS là một vector tham số học được cộng $\mathbf{t}_0$: $\mathbf{c} \in \mathbb{R}^{B \times 1 \times 64}$.
  \item \textbf{Chuỗi token}: các token được nối thành
    \begin{equation}
      \mathbf{Z}_0 = [\mathbf{c} \,;\, \mathbf{H}_{\mathrm{sales}} \,;\, \mathbf{h}_{\mathrm{img}} \,;\, \mathbf{h}_{\mathrm{txt}}] \in \mathbb{R}^{B \times 15 \times 64}.
    \end{equation}
    Các biến thể ở Stage 4 bỏ token tương ứng: Fusion Sales còn 13 token, Fusion Sales + Image và Fusion Sales + Text còn 14 token, Fusion Full có 15 token.
  \item \textbf{Transformer Encoder}: gồm 2 lớp tuần tự, mỗi lớp có 4 đầu chú ý ($h=4$, $d_k = 16$), tầng truyền thẳng $d_{\mathrm{ff}} = 128$ với hàm kích hoạt ReLU, Dropout 0.1 và chuẩn hóa LayerNorm đặt sau mỗi khối con (post-LN). Với $l \in \{1, 2\}$:
    \begin{align}
      \mathbf{Z}'_l &= \mathrm{LayerNorm}\bigl(\mathbf{Z}_{l-1} + \mathrm{MHA}(\mathbf{Z}_{l-1})\bigr), \\
      \mathbf{Z}_l &= \mathrm{LayerNorm}\bigl(\mathbf{Z}'_l + \mathrm{FFN}(\mathbf{Z}'_l)\bigr), \qquad \mathbf{Z}_l \in \mathbb{R}^{B \times 15 \times 64}.
    \end{align}
    Không có mặt nạ chú ý: mọi token đều có thể chú ý tới mọi token khác, kể cả khi một kênh đã bị che (khi đó token của kênh đó mang giá trị điền 0 hoặc vector học được, xem mục sau). Lựa chọn này giữ độ dài chuỗi cố định và cho phép so sánh trực tiếp điền 0 với vector học được trên cùng kiến trúc; đổi lại, token của kênh bị che vẫn tham gia chú ý. Mô hình cold-start ở Chương VI thì loại kênh vắng mặt khỏi chú ý bằng mặt nạ.
  \item \textbf{Đầu giải mã đa bước trực tiếp (Direct Multi-horizon Head)}: lấy biểu diễn tại vị trí token CLS $\mathbf{h}_{\mathrm{cls}} = \mathbf{Z}_2[:, 0, :] \in \mathbb{R}^{B \times 64}$ rồi dự báo cùng lúc cả hai tuần kế tiếp:
    \begin{equation}
      \hat{\mathbf{z}} = (\hat{z}_{t+1}, \hat{z}_{t+2}) = \mathrm{Linear}(32 \to 2)\Bigl(\mathrm{Dropout}\bigl(\mathrm{ReLU}(\mathrm{Linear}(64 \to 32)(\mathbf{h}_{\mathrm{cls}}))\bigr)\Bigr) \in \mathbb{R}^{B \times 2}.
    \end{equation}
    Dự báo trên thang lượng bán được suy ra bằng $\hat{\mathbf{y}} = \max(0, \exp(\hat{\mathbf{z}}) - 1)$.
\end{enumerate}

Số tham số học của Fusion Full là $143\,394$, phân bổ như sau: lớp chiếu sales $128$, lớp chiếu ảnh $49\,216$, lớp chiếu văn bản $24\,640$, type embedding $256$, token CLS $64$, Transformer Encoder $66\,944$ (hai lớp, mỗi lớp $33\,472$) và đầu giải mã $2\,146$; tổng này khớp với giá trị ghi trong \texttt{run\_config.json}. Biến thể Mask học được thêm $3 \times 64 = 192$ tham số.

\subsection{Cơ chế Điều chuẩn Modality Dropout trong Huấn luyện}
Để trang bị cho mô hình khả năng chịu được tình trạng mất mát thông tin, đề tài áp dụng cơ chế huấn luyện với \textbf{Modality Dropout}.

\subsubsection{Cơ chế mặt nạ ngẫu nhiên Bernoulli}
Trong mỗi bước lặp huấn luyện (training iteration), với mỗi mẫu dữ liệu $b \in \{1, \ldots, B\}$, hệ thống sinh ba biến ngẫu nhiên độc lập tuân theo phân phối Bernoulli:
\begin{align}
 m_{\mathrm{img}}^{(b)} &\sim \mathrm{Bernoulli}(1 - p), \\
 m_{\mathrm{txt}}^{(b)} &\sim \mathrm{Bernoulli}(1 - p), \\
 m_{\mathrm{hist}}^{(b)} &\sim \mathrm{Bernoulli}(1 - p),
\end{align}
trong đó $p \in [0, 1]$ là xác suất che một kênh ($p = 0.2$ trong thí nghiệm chính, $p = 0.3$ trong ablation; cùng một $p$ cho cả ba kênh). Khi $m^{(b)} = 0$, kênh tương ứng bị che: với ảnh và văn bản, toàn bộ vector bị che; với lịch sử bán hàng, 6 tuần đầu của chuỗi 12 tuần bị che và được đánh dấu bằng mặt nạ lịch sử. Cài đặt cũng cho phép chỉ che một kênh (các ablation validation \texttt{image\_p02}, \texttt{text\_p02}, \texttt{history\_p02}).

Với phép điền 0, đầu vào của các lớp chiếu được biến đổi theo quy tắc:
\begin{align}
 \tilde{\mathbf{e}}_{\mathrm{img}}^{(b)} &= m_{\mathrm{img}}^{(b)} \cdot \mathbf{e}_{\mathrm{img}}^{(b)}, \qquad
 \tilde{\mathbf{e}}_{\mathrm{txt}}^{(b)} = m_{\mathrm{txt}}^{(b)} \cdot \mathbf{e}_{\mathrm{txt}}^{(b)}, \\
 \tilde{x}_{w}^{(b)} &= \begin{cases} m_{\mathrm{hist}}^{(b)} \cdot x_{w}^{(b)}, & w \le 6, \\ x_{w}^{(b)}, & w > 6. \end{cases}
\end{align}

\subsubsection{Chiến lược điền 0 (Zero Imputation) và Vector học được (Learned Mask)}
Đồ án khảo sát hai biến thể cho cách biểu diễn kênh bị che:
\begin{enumerate}
  \item \textbf{Mô hình Zero Imputation (\texttt{dropout\_zero})}: vector đưa vào lớp chiếu được đặt bằng $\mathbf{0}$ (với lịch sử, giá trị $\log(1+0)=0$). Khi đó token tương ứng chỉ còn là vector bias của lớp chiếu cộng type embedding, nên phép điền 0 không tạo thêm tham số. Tại thời điểm suy luận, bất cứ khi nào một kênh bị thiếu, hệ thống chỉ việc truyền vector 0 vào mô hình.
  \item \textbf{Mô hình Mask học được (\texttt{dropout\_learned})}: khởi tạo các vector tham số học được $\mathbf{u}_{\mathrm{img}}, \mathbf{u}_{\mathrm{txt}}, \mathbf{u}_{\mathrm{hist}} \in \mathbb{R}^{64}$ (cùng chiều với token) và thay thế token sau phép chiếu khi kênh bị che: $\tilde{\mathbf{h}}_{\mathrm{img}} = m_{\mathrm{img}} \cdot \mathbf{h}_{\mathrm{img}} + (1 - m_{\mathrm{img}}) \cdot (\mathbf{u}_{\mathrm{img}} + \mathbf{t}_2)$, tương tự cho văn bản; với lịch sử, mỗi token sales ở tuần bị che được thay bằng $\mathbf{u}_{\mathrm{hist}} + \mathbf{t}_1$. Các vector này được tối ưu cùng các trọng số khác của mạng.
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

\begin{algorithm}[!htbp]
\centering
\caption{Quy trình Huấn luyện Multimodal Transformer với Modality Dropout.}
\label{alg:train}
\begin{tabularx}{\textwidth}{X}
\toprule
\textbf{Đầu vào}: Tập dữ liệu train $\mathcal{D}_{\mathrm{train}}$, hệ số dropout $p = 0.2$ (áp dụng cho ảnh, văn bản và lịch sử), tốc độ học $\eta = 10^{-3}$, số epoch tối đa $E = 30$, patience $= 5$.\\
\textbf{Đầu ra}: Bộ trọng số tối ưu $\theta^*$.\\
\midrule
1: Khởi tạo trọng số mô hình $\theta$ ngẫu nhiên theo khởi tạo mặc định của PyTorch.\\
2: \textbf{for} epoch = 1 \textbf{to} $E$ \textbf{do}\\
3: \quad Xáo trộn tập huấn luyện $\mathcal{D}_{\mathrm{train}}$ và chia thành các mini-batch $\mathcal{B}$.\\
4: \quad \textbf{for} mỗi batch $(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}}, \mathbf{y}) \in \mathcal{B}$ \textbf{do}\\
5: \qquad Biến đổi log1p cho cả đầu vào và mục tiêu: $\mathbf{x} \leftarrow \log(1 + \mathbf{x})$, $\mathbf{z} \leftarrow \log(1 + \mathbf{y})$.\\
6: \qquad Sinh mặt nạ nhị phân: $m_{\mathrm{img}}, m_{\mathrm{txt}}, m_{\mathrm{hist}} \sim \mathrm{Bernoulli}(1 - p)$; khởi tạo mặt nạ bước thời gian $\mathbf{m}_{\mathrm{hist}} \leftarrow \mathbf{1}_{12}$.\\
7: \qquad Áp dụng mặt nạ: $\tilde{\mathbf{e}}^{\mathrm{img}} \leftarrow m_{\mathrm{img}} \cdot \mathbf{e}^{\mathrm{img}}$, $\tilde{\mathbf{e}}^{\mathrm{txt}} \leftarrow m_{\mathrm{txt}} \cdot \mathbf{e}^{\mathrm{txt}}$; $\tilde{\mathbf{x}} \leftarrow \mathbf{x}$ và nếu $m_{\mathrm{hist}} = 0$ thì đặt $\tilde{x}_w \leftarrow 0$, $(\mathbf{m}_{\mathrm{hist}})_w \leftarrow 0$ với $w \le 6$ (6 tuần đầu; với Mask học được, các token này được thay bằng vector học được). Ghép bộ cờ $\mathbf{a} = (m_{\mathrm{img}}, m_{\mathrm{txt}}, \mathbf{m}_{\mathrm{hist}})$.\\
8: \qquad Lan truyền tiến (Forward pass): $\hat{\mathbf{z}} \leftarrow f_\theta(\tilde{\mathbf{x}}, \tilde{\mathbf{e}}^{\mathrm{img}}, \tilde{\mathbf{e}}^{\mathrm{txt}}, \mathbf{a})$.\\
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
\end{algorithm}

\begin{algorithm}[!htbp]
\centering
\caption{Quy trình Đánh giá Suy luận trong Điều kiện Thiếu Modality.}
\label{alg:eval}
\begin{tabularx}{\textwidth}{X}
\toprule
\textbf{Đầu vào}: Mô hình đã huấn luyện $f_{\theta^*}$, tập kiểm tra $\mathcal{D}_{\mathrm{test}}$, kịch bản thiếu dữ liệu $S$.\\
\textbf{Đầu ra}: Các chỉ số định lượng đánh giá sai số (MAE, RMSE, wMAPE, sMAPE).\\
\midrule
1: Thiết lập mô hình ở chế độ suy luận: $f_{\theta^*}.\mathrm{eval}()$, tắt hoàn toàn dropout nội bộ.\\
2: \textbf{for} mỗi mẫu kiểm tra $(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}}, \mathbf{y}) \in \mathcal{D}_{\mathrm{test}}$ \textbf{do}\\
3: \quad Biến đổi $\mathbf{x} \leftarrow \log(1+\mathbf{x})$, khởi tạo cờ $a_{\mathrm{img}} \leftarrow 1$, $a_{\mathrm{txt}} \leftarrow 1$, mặt nạ tuần $\mathbf{m}_{\mathrm{hist}} \leftarrow \mathbf{1}_{12}$ rồi áp dụng kịch bản thiếu dữ liệu $S$ theo nguyên tắc \texttt{same\_checkpoint} (với mô hình Mask học được, token tại kênh hoặc tuần có cờ bằng 0 được thay bằng vector học được):\\
4: \quad \textbf{if} $S = \text{'missing\_image'}$ \textbf{then} $\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}$, $a_{\mathrm{img}} \leftarrow 0$;\\
5: \quad \textbf{else if} $S = \text{'missing\_text'}$ \textbf{then} $\mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$, $a_{\mathrm{txt}} \leftarrow 0$;\\
6: \quad \textbf{else if} $S = \text{'missing\_image\_text'}$ \textbf{then} $\mathbf{e}^{\mathrm{img}} \leftarrow \mathbf{0}, \mathbf{e}^{\mathrm{txt}} \leftarrow \mathbf{0}$, $a_{\mathrm{img}} \leftarrow 0$, $a_{\mathrm{txt}} \leftarrow 0$;\\
7: \quad \textbf{else if} $S = \text{'partial\_history\_9'}$ \textbf{then} đặt $x_w \leftarrow 0$, $(\mathbf{m}_{\mathrm{hist}})_w \leftarrow 0$ với $w \le 3$ \textit{(mốc trung gian mở rộng)};\\
8: \quad \textbf{else if} $S = \text{'partial\_history'}$ \textbf{then} đặt $x_w \leftarrow 0$, $(\mathbf{m}_{\mathrm{hist}})_w \leftarrow 0$ với $w \le 6$;\\
9: \quad \textbf{else if} $S = \text{'partial\_history\_3'}$ \textbf{then} đặt $x_w \leftarrow 0$, $(\mathbf{m}_{\mathrm{hist}})_w \leftarrow 0$ với $w \le 9$;\\
10: \quad Đặt $\mathbf{a} = (a_{\mathrm{img}}, a_{\mathrm{txt}}, \mathbf{m}_{\mathrm{hist}})$ và lan truyền tiến: $\hat{\mathbf{z}} \leftarrow f_{\theta^*}(\mathbf{x}, \mathbf{e}^{\mathrm{img}}, \mathbf{e}^{\mathrm{txt}}, \mathbf{a})$.\\
11: \quad Nghịch đảo dự báo về thang đo gốc: $\hat{\mathbf{y}} \leftarrow \max(0, \exp(\hat{\mathbf{z}}) - 1)$.\\
12: \quad Lưu cặp giá trị thực tế và dự báo $(\mathbf{y}, \hat{\mathbf{y}})$.\\
13: \textbf{end for}\\
14: Tính toán các chỉ số MAE, RMSE, wMAPE, sMAPE trên toàn bộ các cặp dự báo tích lũy.\\
15: \textbf{return} Bảng tổng hợp chỉ số thực nghiệm.\\
\bottomrule
\end{tabularx}
\end{algorithm}
"""
