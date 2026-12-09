import re
from pathlib import Path

ROOT = Path(r'd:\DATN')
MAIN_TEX_PATH = ROOT / 'reports/final/main.tex'

with open(MAIN_TEX_PATH, 'r', encoding='utf-8') as f:
    orig_content = f.read()

# 1. Update preamble: ensure amsmath, amssymb, multirow
preamble_updates = """\\usepackage{amsmath,amssymb}
\\usepackage{multirow}
\\usepackage{booktabs}"""
orig_content = orig_content.replace("\\usepackage{booktabs}", preamble_updates, 1)

# Ensure titlepage says KHÓA LUẬN TỐT NGHIỆP
orig_content = orig_content.replace("BÁO CÁO TIẾN ĐỘ GIỮA KỲ", "KHÓA LUẬN TỐT NGHIỆP")
orig_content = orig_content.replace("BÁO CÁO GIỮA KỲ", "KHÓA LUẬN TỐT NGHIỆP")
orig_content = orig_content.replace("Báo cáo tiến độ đồ án tốt nghiệp", "Khóa luận tốt nghiệp Đại học")

# Split sections:
idx_sec1 = orig_content.find(r'\section{Giới thiệu đề tài')
idx_sec2 = orig_content.find(r'\section{Nguồn dữ liệu và quy trình xây dựng')
idx_sec5 = orig_content.find(r'\section{Kết quả đã chạy')

header_and_sec1 = orig_content[:idx_sec2]

# Rename Section 1 title if needed
header_and_sec1 = header_and_sec1.replace(r'\section{Giới thiệu đề tài}', r'\section{Giới thiệu đề tài và Định nghĩa bài toán}')

# CHAPTER 2 (Tổng quan lý thuyết ngắn gọn dẫn vào Phương pháp)
chap2_text = r"""
\section{Tổng quan nghiên cứu và Cơ sở lý thuyết}
\subsection{Mô hình chuỗi thời gian và Transformer trong bán lẻ}
Dự báo nhu cầu bán lẻ đa mặt hàng là bài toán then chốt trong quản trị chuỗi cung ứng. Các mô hình thống kê truyền thống như Moving Average hay Seasonal Naive thường giả định chuỗi dừng hoặc chu kỳ ổn định. Tuy nhiên, ngành thời trang nhanh (Fast Fashion) đặc trưng bởi tốc độ đổi mẫu liên tục và tỷ lệ không có giao dịch (zero-sales) rất cao.

Kiến trúc Temporal Fusion Transformer (TFT) của Lim và cộng sự \cite{lim2021temporal} đã đặt nền móng cho việc kết hợp chuỗi thời gian lịch sử với các thuộc tính tĩnh (static covariates) thông qua cơ chế Self-Attention và Gated Residual Networks. Tuy nhiên, các kiến trúc này chủ yếu xử lý các thuộc tính phân loại (categorical metadata) dạng bảng, chưa khai thác trực tiếp dữ liệu thị giác từ ảnh sản phẩm thật và văn bản mô tả ngữ nghĩa phi cấu trúc.

\subsection{Biểu diễn đa phương thức thị giác và ngôn ngữ}
Sự phát triển của học biểu diễn sâu (deep representation learning) đã mở ra khả năng mã hóa các tín hiệu phi cấu trúc vào không gian vector dày đặc:
\begin{itemize}
  \item \textbf{Mô hình ngôn ngữ MiniLM-L6-v2}: Mô hình Sentence-Transformers nén từ BERT, tối ưu hóa cho tác vụ so khớp ngữ nghĩa câu với kích thước 384 chiều, giúp tóm lược tên sản phẩm, bộ phận và mô tả chi tiết.
  \item \textbf{Mô hình thị giác CLIP ViT-B/32}: Radford và cộng sự \cite{radford2021learning} tiền huấn luyện bộ mã hóa Vision Transformer trên 400 triệu cặp (ảnh, văn bản) theo mục tiêu Contrastive Loss. Không gian embedding 768 chiều của CLIP sở hữu tính chất căn chỉnh ngữ nghĩa cao giữa hình ảnh sản phẩm và ngôn ngữ tự nhiên.
\end{itemize}

\subsection{Thách thức thiếu vắng Modality (Missing Modalities)}
Một giả định phổ biến nhưng thiếu thực tế trong nhiều mô hình đa phương thức là mọi modality luôn sẵn sàng đầy đủ tại thời điểm suy luận. Ma và cộng sự \cite{ma2022are} đã chỉ ra rằng các kiến trúc Multimodal Transformer tiêu chuẩn rất nhạy cảm và dễ sụp đổ biểu diễn (representation collapse) khi một modality bị khuyết thiếu, do các lớp self-attention bị lệ thuộc chéo (co-adaptation). Kỹ thuật Modality Dropout (Neverova và cộng sự \cite{neverova2015modality}) được đề xuất như một giải pháp điều hòa ngẫu nhiên trong huấn luyện, buộc mô hình học cách khai thác độc lập từng luồng thông tin và duy trì độ bền vững khi triển khai thực tế.
"""

# CHAPTER 3 (Phương pháp & Kiến trúc Đề xuất)
chap3_text = r"""
\section{Phương pháp và Kiến trúc Đề xuất}

\subsection{Quy trình tiền xử lý và kiểm soát rò rỉ thông tin theo thời gian}
Để đảm bảo tính trung thực học thuật, quy trình xử lý dữ liệu được thiết kế nhằm loại bỏ hoàn toàn nguy cơ rò rỉ dữ liệu tương lai (look-ahead leakage):
\begin{enumerate}
  \item \textbf{Phân tách thời gian nghiêm ngặt (Strict Temporal Split)}: Toàn bộ 104 tuần quan sát đầy đủ (từ 2018-W39 đến 2020-W38) được chia thành 80 tuần huấn luyện (Train: 2018-W39 $\rightarrow$ 2020-W14), 12 tuần thẩm định (Validation: 2020-W15 $\rightarrow$ 2020-W26) và 12 tuần kiểm thử (Test: 2020-W27 $\rightarrow$ 2020-W38). Hai tuần biên không đủ 7 ngày bị loại bỏ.
  \item \textbf{Chọn mẫu chỉ dựa trên quá khứ}: Danh sách 8.000 sản phẩm được chọn từ 33.514 ứng viên dựa trên ngưỡng tối thiểu 20 tuần hoạt động và 50 giao dịch \emph{chỉ tính trong giai đoạn Train}. Quá trình lấy mẫu phân tầng theo 14 nhóm hàng hóa của H\&M.
  \item \textbf{Panel cân bằng và Zero-filling}: Xây dựng ma trận $8.000 \times 104$ tuần; các tuần không phát sinh giao dịch được điền số 0 (chiếm 60,16\% tổng số ô). Giá trị 0 mang ý nghĩa quan sát ``không ghi nhận giao dịch''.
\end{enumerate}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.92\textwidth]{assets/time_split_v2.png}
\caption{Quy trình phân chia dữ liệu theo thời gian (Strict Temporal Split) và cơ chế Rolling Forecast Origin ($L=12, H=2$).}
\label{fig:time-split}
\end{figure}

\subsection{Không gian đặc trưng đa phương thức}
Mỗi sản phẩm $i$ được đại diện bởi ba luồng thông tin:
\begin{itemize}
  \item \textbf{Chuỗi bán hàng thời gian}: Vector $\mathbf{x}^{sales}_i = [y_{i, t-L+1}, y_{i, t-L+2}, \dots, y_{i, t}]^T \in \mathbb{R}^{L}$ với độ dài lịch sử $L=12$ tuần.
  \item \textbf{Vector văn bản}: Chuỗi văn bản ghép từ tên sản phẩm, phân nhóm và mô tả chi tiết được mã hóa qua mô hình \texttt{all-MiniLM-L6-v2}, tạo ra vector $\mathbf{e}^{text}_i \in \mathbb{R}^{384}$.
  \item \textbf{Vector hình ảnh}: Ảnh sản phẩm danh mục được mã hóa qua bộ mã hóa CLIP ViT-B/32, tạo ra vector thị giác $\mathbf{e}^{img}_i \in \mathbb{R}^{768}$.
\end{itemize}

Cả hai vector embedding được chuẩn hóa L2 độc lập trước khi đưa vào mạng:
\begin{equation}
\tilde{\mathbf{e}}_i = \frac{\mathbf{e}_i}{\max(\|\mathbf{e}_i\|_2, \epsilon)}, \quad \epsilon = 10^{-12}.
\end{equation}
Quá trình kiểm định dữ liệu phát hiện 26 sản phẩm tự nhiên không có ảnh trong kho dữ liệu H\&M. Do đó, tập đối chứng chung có đầy đủ cả ảnh và văn bản gồm đúng \textbf{7.974 sản phẩm}.

\subsection{Kiến trúc Multimodal Transformer cho Dự báo Nhu cầu}
Kiến trúc đề xuất kết hợp nhánh mã hóa thời gian sâu với nhánh dung hợp ngữ cảnh tĩnh đa phương thức:

\begin{figure}[!htbp]
\centering
\begin{tikzpicture}[
  box/.style={draw=hcmutblue,rounded corners=3pt,fill=blue!5,align=center,
              minimum height=1.1cm,font=\small,inner sep=6pt},
  arrow/.style={-{Stealth[length=2.5mm]},thick,hcmutblue}]
  
  \node[box,text width=2.8cm] (sales) {Chuỗi doanh số\\$\mathbf{x}^{sales} \in \mathbb{R}^{12}$};
  \node[box,text width=2.6cm,below=0.6cm of sales] (img) {Ảnh CLIP\\$\tilde{\mathbf{e}}^{img} \in \mathbb{R}^{768}$};
  \node[box,text width=2.6cm,below=0.6cm of img] (txt) {Text MiniLM\\$\tilde{\mathbf{e}}^{text} \in \mathbb{R}^{384}$};
  
  \node[box,text width=3.2cm,right=1.0cm of sales] (tenc) {Temporal Transformer\\Encoder ($d_{model}=64$)};
  \node[box,text width=3.2cm,right=1.0cm of img] (proj_img) {Linear Projection\\$768 \rightarrow 64$ + LayerNorm};
  \node[box,text width=3.2cm,right=1.0cm of txt] (proj_txt) {Linear Projection\\$384 \rightarrow 64$ + LayerNorm};
  
  \node[box,text width=3.2cm,right=1.0cm of proj_img,minimum height=3.2cm] (fuse) {Multimodal\\Fusion Block\\(Context Injection)};
  \node[box,text width=2.6cm,right=1.0cm of fuse] (head) {Direct Multi-horizon\\Decoder ($H=2$)};
  
  \draw[arrow] (sales) -- (tenc);
  \draw[arrow] (img) -- (proj_img);
  \draw[arrow] (txt) -- (proj_txt);
  
  \draw[arrow] (tenc) -| (fuse);
  \draw[arrow] (proj_img) -- (fuse);
  \draw[arrow] (proj_txt) -| (fuse);
  
  \draw[arrow] (fuse) -- (head);
\end{tikzpicture}
\caption{Sơ đồ khối kiến trúc Multimodal Transformer cho dự báo nhu cầu bán lẻ đa phương thức.}
\label{fig:arch}
\end{figure}

\subsubsection{1. Nhánh mã hóa chuỗi thời gian (Temporal Encoder)}
Mỗi phần tử $y_{i, \tau}$ trong chuỗi lịch sử được chiếu tuyến tính lên không gian ẩn $d_{model}=64$ và cộng với mã hóa vị trí có thể học (Learnable Positional Encoding):
\begin{equation}
\mathbf{u}_{i, \tau} = W_{in} y_{i, \tau} + \mathbf{p}_\tau, \quad \tau \in \{1, \dots, L\}.
\end{equation}
Chuỗi biểu diễn $\mathbf{U}_i \in \mathbb{R}^{L \times d_{model}}$ được đưa qua 2 lớp Transformer Encoder. Mỗi lớp gồm khối Multi-Head Self-Attention ($N_{head}=4$) và Feed-Forward Network ($d_{ff}=128$) kèm kết nối phần dư và chuẩn hóa lớp (LayerNorm):
\begin{equation}
\mathbf{H}_i = \text{TransformerEncoder}(\mathbf{U}_i) \in \mathbb{R}^{L \times d_{model}}.
\end{equation}
Vector trạng thái tại bước thời gian cuối cùng $\mathbf{h}^{temp}_i = \mathbf{H}_{i, L} \in \mathbb{R}^{d_{model}}$ được trích xuất làm biểu diễn cô đọng của chuỗi lịch sử bán hàng.

\subsubsection{2. Nhánh chiếu đặc trưng tĩnh (Static Modality Projection)}
Các vector embedding ảnh và văn bản được chiếu về cùng số chiều $d_{model}=64$ qua các phép biến đổi affine và chuẩn hóa:
\begin{align}
\mathbf{z}^{img}_i &= \text{LayerNorm}\left(W_{img} \tilde{\mathbf{e}}^{img}_i + \mathbf{b}_{img}\right) \in \mathbb{R}^{d_{model}}, \\
\mathbf{z}^{text}_i &= \text{LayerNorm}\left(W_{text} \tilde{\mathbf{e}}^{text}_i + \mathbf{b}_{text}\right) \in \mathbb{R}^{d_{model}}.
\end{align}

\subsubsection{3. Cơ chế hòa trộn đặc trưng (Multimodal Fusion)}
Biểu diễn thời gian $\mathbf{h}^{temp}_i$ được dung hợp với các vector ngữ cảnh tĩnh thị giác $\mathbf{z}^{img}_i$ và ngữ nghĩa $\mathbf{z}^{text}_i$ qua khối mạng nơ-ron truyền thẳng tích hợp ngữ cảnh:
\begin{equation}
\mathbf{h}^{fuse}_i = \text{Dropout}\left(\text{ReLU}\left(W_{fuse} \left[\mathbf{h}^{temp}_i \,\|\, \mathbf{z}^{img}_i \,\|\, \mathbf{z}^{text}_i\right] + \mathbf{b}_{fuse}\right)\right).
\end{equation}

\subsubsection{4. Khối giải mã trực tiếp (Direct Multi-horizon Decoder)}
Thay vì sử dụng bộ giải mã tự hồi quy (autoregressive) dễ gây tích lũy sai số, mô hình sử dụng đầu dự báo trực tiếp phát ra đồng thời các giá trị cho toàn bộ chân trời dự báo $H=2$ tuần:
\begin{equation}
\hat{\mathbf{z}}_i = W_{out} \mathbf{h}^{fuse}_i + \mathbf{b}_{out} \in \mathbb{R}^{H}.
\end{equation}

\subsection{Cơ chế Huấn luyện Chịu lỗi với Modality Dropout}
Nhằm ngăn chặn hiện tượng mô hình phụ thuộc quá mức vào sự hiện diện đồng thời của mọi modality, kỹ thuật \textbf{Modality Dropout} được tích hợp trong quá trình huấn luyện:

\subsubsection{1. Làm rớt modality ngẫu nhiên (Stochastic Masking)}
Trong mỗi lượt huấn luyện (training forward pass), trạng thái khả dụng của ảnh và văn bản được điều khiển bởi hai biến ngẫu nhiên Bernoulli độc lập:
\begin{equation}
m^{img}_i \sim \text{Bernoulli}(1 - p), \quad m^{text}_i \sim \text{Bernoulli}(1 - p),
\end{equation}
với xác suất làm rớt $p \in [0, 1]$. Trong nghiên cứu này, giá trị chuẩn được chọn là $p=0,2$. Khi một modality bị loại bỏ, vector biểu diễn tương ứng được gán về vector $\mathbf{0}$ (\emph{Zero Imputation}):
\begin{equation}
\tilde{\mathbf{z}}^{img}_i = m^{img}_i \cdot \mathbf{z}^{img}_i, \quad \tilde{\mathbf{z}}^{text}_i = m^{text}_i \cdot \mathbf{z}^{text}_i.
\end{equation}

\subsubsection{2. So sánh với phương pháp Token học được (Learned Mask Token)}
Một hướng tiếp cận thay thế là khởi tạo các vector tham số học được $\mathbf{q}_{miss}^{img}, \mathbf{q}_{miss}^{text} \in \mathbb{R}^{d_{model}}$ để thay thế cho modality bị mất:
\begin{equation}
\tilde{\mathbf{z}}^{img}_i = m^{img}_i \mathbf{z}^{img}_i + (1 - m^{img}_i) \mathbf{q}_{miss}^{img}.
\end{equation}
Thực nghiệm ở Giai đoạn 5 sẽ kiểm chứng trực tiếp xem việc tối ưu hóa thêm vector $\mathbf{q}_{miss}$ có vượt trội hơn phương pháp gán vector $\mathbf{0}$ đơn giản hay không.

\subsubsection{3. Hàm mất mát và nghịch biến đổi mục tiêu}
Để ổn định thang đo giữa các sản phẩm bán chạy và bán chậm, hàm mục tiêu tối ưu hóa sai số toàn phương trung bình (MSE) trên miền biến đổi logarit:
\begin{equation}
\mathcal{L}(\theta) = \frac{1}{B \cdot H} \sum_{i=1}^B \sum_{h=1}^H \left(\hat{z}_{i, t+h} - \log(1 + y_{i, t+h})\right)^2.
\end{equation}
Tại thời điểm suy luận và đánh giá metric, dự báo được chuyển ngược về đơn vị lượng bán tự nhiên thông qua phép biến đổi:
\begin{equation}
\hat{y}_{i, t+h} = \max\left(0, \exp(\hat{z}_{i, t+h}) - 1\right).
\end{equation}
"""

# CHAPTER 4 (Thiết kế Thực nghiệm & Giao thức Đánh giá)
chap4_text = r"""
\section{Thiết kế Thực nghiệm và Giao thức Đánh giá}

\subsection{Tập dữ liệu và cấu hình cửa sổ trượt}
Thực nghiệm sử dụng bộ dữ liệu bán lẻ H\&M với tập đối chứng cố định gồm \textbf{7.974 sản phẩm} (đã loại trừ 26 sản phẩm thiếu ảnh tự nhiên). Phân bố nhóm hàng được minh họa trong Hình \ref{fig:product-groups-report}.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.88\textwidth]{assets/product_groups_v2.png}
\caption{Phân bố 8.000 sản phẩm sau lấy mẫu phân tầng theo nhóm hàng hóa H\&M.}
\label{fig:product-groups-report}
\end{figure}

Giai đoạn kiểm thử (Test) bao gồm 12 tuần (2020-W27 đến 2020-W38). Để mô phỏng bài toán lập kế hoạch chuỗi cung ứng thực tế, giao thức đánh giá áp dụng cơ chế \textbf{Rolling Forecast Origin}:
\begin{itemize}
  \item Có đúng \textbf{11 mốc dự báo trượt liên tiếp} (origins $t \in \{2020\text{-W}26, \dots, 2020\text{-W}36\}$).
  \item Tại mỗi origin, mô hình nhận $L=12$ tuần quan sát quá khứ để phát ra dự báo cho $H=2$ tuần tiếp theo.
  \item Tổng số điểm dữ liệu đánh giá trên tập test là $7.974 \text{ sản phẩm} \times 11 \text{ mốc} \times 2 \text{ bước} = \mathbf{175.428 \text{ điểm dự báo}}$.
\end{itemize}

\subsection{Danh mục các mô hình đối chứng}
Nghiên cứu thiết lập hệ thống đối chứng gồm 8 mô hình thuộc hai nhóm chính:
\begin{enumerate}
  \item \textbf{Nhóm Baseline Thống kê (Giai đoạn 3)}:
    \begin{itemize}
      \item \emph{Zero Baseline}: Dự báo $\hat{y} = 0$, đo mức độ tối thiểu của sai số trong tập dữ liệu thưa.
      \item \emph{Last Value (Naive)}: Lấy giá trị bán của tuần gần nhất làm dự báo cho cả hai tuần tiếp theo ($\hat{y}_{t+1} = \hat{y}_{t+2} = y_t$).
      \item \emph{Moving Average (4 tuần)}: Lấy trung bình cộng của 4 tuần lịch sử gần nhất.
      \item \emph{Seasonal Naive (52 tuần)}: Dự báo bằng lượng bán của cùng tuần đó ở năm trước ($y_{t+h-52}$), đòi hỏi lịch sử 52 tuần.
    \end{itemize}
  \item \textbf{Nhóm Mô hình Học sâu và Transformer (Giai đoạn 4)}:
    \begin{itemize}
      \item \emph{Multimodal MLP}: Mạng MLP nối trực tiếp chuỗi bán hàng với vector ảnh và text đã làm phẳng.
      \item \emph{Sales Transformer}: Transformer đơn phương thức chỉ nhận 12 tuần chuỗi bán hàng.
      \item \emph{Fusion Sales}: Mô hình đề xuất nhưng chỉ kích hoạt nhánh thời gian, che hoàn toàn ảnh và text.
      \item \emph{Fusion Sales + Image}: Kết hợp chuỗi bán hàng và vector ảnh CLIP ViT-B/32.
      \item \emph{Fusion Sales + Text}: Kết hợp chuỗi bán hàng và vector văn bản MiniLM-L6-v2.
      \item \emph{Fusion Full}: Mô hình đề xuất đầy đủ kết hợp cả ba modalities.
    \end{itemize}
\end{enumerate}

Mọi mô hình học sâu được tối ưu bằng thuật toán Adam ($lr = 10^{-3}$), kích thước batch 256, huấn luyện tối đa 30 epoch kèm cơ chế dừng sớm (Early Stopping patience 5) dựa trên MAE validation. Mỗi mô hình được huấn luyện độc lập với \textbf{3 hạt ngẫu nhiên (seeds 42, 43, 44)} để đánh giá độ biến thiên do khởi tạo trọng số.

\subsection{Thiết kế 5 Kịch bản Thử nghiệm Thiếu Modality}
Để kiểm định khả năng chống chịu sự cố dữ liệu ở Giai đoạn 5, nghiên cứu xây dựng 5 kịch bản thử nghiệm:
\begin{enumerate}
  \item \textbf{Thiếu ảnh (\texttt{missing\_image})}: Che toàn bộ vector ảnh về $\mathbf{0}$ tại thời điểm suy luận.
  \item \textbf{Thiếu văn bản (\texttt{missing\_text})}: Che toàn bộ vector văn bản về $\mathbf{0}$.
  \item \textbf{Thiếu cả ảnh và văn bản (\texttt{missing\_image\_text})}: Chỉ còn chuỗi bán hàng lịch sử.
  \item \textbf{Cắt ngắn lịch sử 6 tuần (\texttt{partial\_history})}: Chỉ giữ 6 tuần gần nhất, che 6 tuần đầu về 0 (mất 50\% lịch sử).
  \item \textbf{Cắt ngắn lịch sử 3 tuần (\texttt{partial\_history\_3})}: Chỉ giữ 3 tuần gần nhất (mất 75\% lịch sử).
\end{enumerate}

\noindent\textbf{Giao thức Same-checkpoint}: Nhằm cô lập yếu tố phản ứng của mạng trước sự cố mất dữ liệu đột ngột, toàn bộ 5 kịch bản được đánh giá trên \emph{cùng một checkpoint tối ưu} $\theta^*$ đã được lựa chọn từ tập validation khi có đầy đủ dữ liệu; không huấn luyện lại mô hình cho từng kịch bản.

\subsection{Chỉ số Đánh giá và Phương pháp Kiểm định Paired Bootstrap}
Sai số được đo lường qua bốn chỉ số tiêu chuẩn trong chuỗi cung ứng:
\begin{align}
\text{MAE} &= \frac{1}{N} \sum_{i=1}^N |y_i - \hat{y}_i|, \quad
\text{RMSE} = \sqrt{\frac{1}{N} \sum_{i=1}^N (y_i - \hat{y}_i)^2}, \\
\text{wMAPE} &= \frac{\sum_{i=1}^N |y_i - \hat{y}_i|}{\sum_{i=1}^N y_i} \times 100\%, \quad
\text{sMAPE} = \frac{1}{N} \sum_{i=1}^N \frac{2|y_i - \hat{y}_i|}{|y_i| + |\hat{y}_i|} \times 100\%.
\end{align}

Để kiểm định xem chênh lệch sai số giữa hai mô hình có ý nghĩa thống kê hay không, nghiên cứu áp dụng phương pháp \textbf{Kiểm định ghép cặp Paired Bootstrap}:
\begin{itemize}
  \item So sánh trực tiếp trên từng cặp dự báo có cùng khóa định danh: $(\text{sản phẩm } i, \text{mốc } t, \text{bước } h)$.
  \item Thực hiện \textbf{400 lần lặp tái lấy mẫu có hoàn lại} (resampling with replacement) ở cấp độ sản phẩm, kết hợp lấy mẫu theo khối hai bước liên tiếp $(h=1,2)$ để bảo toàn cấu trúc tự tương quan chuỗi thời gian.
  \item Xác định hiệu sai số $\Delta \text{MAE} = \text{MAE}_{left} - \text{MAE}_{right}$ và khoảng tin cậy 95\% Percentile Bootstrap Confidence Interval $[\text{CI}_{low}, \text{CI}_{high}]$.
  \item Mô hình bên trái được kết luận vượt trội có ý nghĩa thống kê khi $\text{CI}_{high} < 0$ trên toàn bộ các seeds thử nghiệm.
\end{itemize}

\subsection{Thiết kế Kiểm tra Tính Ổn định Hồi cứu (Temporal Backtest)}
Để kiểm tra độ nhạy của mô hình trước các mốc lịch sử khác nhau, nghiên cứu thiết lập 3 fold thời gian độc lập:
\begin{itemize}
  \item \textbf{Fold 2019-W52}: Huấn luyện đến hết năm 2019, kiểm thử 12 tuần đầu năm 2020.
  \item \textbf{Fold 2020-W06}: Huấn luyện đến tuần 6 năm 2020.
  \item \textbf{Fold 2020-W14}: Huấn luyện đến tuần 14 năm 2020.
\end{itemize}
Mỗi fold được tái tạo danh sách sản phẩm và ma trận bán hàng độc lập chỉ từ giao dịch trong khoảng thời gian train tương ứng, loại bỏ hoàn toàn việc dùng lại danh sách sản phẩm của thí nghiệm chính.
"""

# Assemble new content: header + sec1 + chap2 + chap3 + chap4 + rest (sec5 and onward)
rest_of_content = orig_content[idx_sec5:]

# Update section 5 title
rest_of_content = rest_of_content.replace(r'\section{Kết quả đã chạy}', r'\section{Kết quả Thực nghiệm và Thảo luận Chuyên sâu}')
rest_of_content = rest_of_content.replace(r'\section{Thảo luận và giới hạn}', r'\section{Kết luận, Giới hạn và Hướng Phát triển}')

new_full_content = header_and_sec1 + chap2_text + chap3_text + chap4_text + '\n' + rest_of_content

with open(MAIN_TEX_PATH, 'w', encoding='utf-8') as f:
    f.write(new_full_content)

print(f"Updated {MAIN_TEX_PATH} successfully! Total length: {len(new_full_content)} chars.")
