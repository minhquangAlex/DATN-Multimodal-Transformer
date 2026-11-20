# -*- coding: utf-8 -*-

CH2_LITERATURE = r"""\section{Tổng quan nghiên cứu và Cơ sở lý thuyết}
\subsection{Mô hình chuỗi thời gian và Transformer trong bán lẻ}
\subsubsection{Từ mô hình thống kê cổ điển đến học sâu chuỗi thời gian}
Bài toán dự báo chuỗi thời gian (time-series forecasting) trong ngành bán lẻ từ lâu đã được tiếp cận bằng các phương pháp thống kê cổ điển như Trung bình trượt (Moving Average - MA), Tự hồi quy tích hợp trung bình trượt (ARIMA) hay Làm mịn hàm mũ (Exponential Smoothing / ETS) \cite{hyndman2018forecasting}. Các phương pháp này xây dựng giả định chuỗi thời gian có tính dừng (stationary), phân phối chuẩn hoặc có chu kỳ mùa vụ cố định. Tuy nhiên, trên chuỗi giao dịch bán lẻ thời trang ở cấp độ từng mã sản phẩm, các giả định này thường bị vi phạm nghiêm trọng do tính chất thưa (zero-inflated), sự bùng nổ đột biến của các chương trình khuyến mãi và sự dịch chuyển nhanh của thị hiếu khách hàng.

Khi mạng nơ-ron hồi quy (Recurrent Neural Networks - RNN) và Long Short-Term Memory (LSTM) ra đời, các mô hình học sâu cho chuỗi thời gian bắt đầu chiếm ưu thế nhờ khả năng mô hình hóa các mối quan hệ phi tuyến phức tạp. Tiêu biểu là mô hình DeepAR \cite{salinas2020deepar} của Amazon, áp dụng kiến trúc autoregressive LSTM để ước lượng tham số phân phối xác suất cho hàng nghìn chuỗi thời gian đồng thời. Tiếp đó, kiến trúc N-BEATS \cite{oreshkin2020nbeats} chứng minh rằng các khối mạng truyền thẳng sâu (deep feedforward stacks) kết hợp cơ chế mở rộng cơ sở (basis expansion) có thể đạt độ chính xác dự báo vượt trội mà không cần dùng đến tế bào hồi quy.

\subsubsection{Cơ chế Tự chú ý và Kiến trúc Transformer}
Bước ngoặt mang tính cách mạng trong học sâu xuất hiện khi Vaswani et al. \cite{vaswani2017attention} công bố kiến trúc Transformer dựa hoàn toàn trên cơ chế Tự chú ý (Self-Attention). Trong bài toán chuỗi thời gian, cơ chế này cho phép mỗi bước thời gian trong lịch sử có thể tương tác trực tiếp với tất cả các bước thời gian khác mà không bị suy giảm thông tin qua các bước trung gian như trong RNN.

Cơ chế Chú ý tích vô hướng có tỷ lệ (Scaled Dot-Product Attention) nhận ba ma trận đầu vào gồm Truy vấn ($Q \in \mathbb{R}^{L \times d_k}$), Khóa ($K \in \mathbb{R}^{L \times d_k}$) và Giá trị ($V \in \mathbb{R}^{L \times d_v}$), được định nghĩa bởi:
\begin{equation}
 \mathrm{Attention}(Q, K, V) = \mathrm{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V,
 \label{eq:scaled-dot-product}
\end{equation}
trong đó hệ số $\sqrt{d_k}$ đóng vai trò quan trọng trong việc giữ cho phương sai của tích vô hướng ở mức ổn định, ngăn chặn hàm softmax rơi vào vùng có đạo hàm cực nhỏ (vanishing gradient) khi số chiều $d_k$ lớn.

Để cho phép mô hình đồng thời chú ý đến thông tin từ các không gian biểu diễn khác nhau tại các vị trí khác nhau, cơ chế Chú ý Đa đầu (Multi-Head Attention - MHA) mở rộng công thức (\ref{eq:scaled-dot-product}) bằng cách chiếu ma trận đầu vào qua $h$ đầu chú ý độc lập:
\begin{align}
 \mathrm{MHA}(Q, K, V) &= \mathrm{Concat}(\mathrm{head}_1, \ldots, \mathrm{head}_h)W^O, \\
 \text{với } \mathrm{head}_j &= \mathrm{Attention}(QW_j^Q, KW_j^K, VW_j^V),
\end{align}
trong đó các ma trận chiếu có kích thước $W_j^Q \in \mathbb{R}^{d_{\mathrm{model}} \times d_k}$, $W_j^K \in \mathbb{R}^{d_{\mathrm{model}} \times d_k}$, $W_j^V \in \mathbb{R}^{d_{\mathrm{model}} \times d_v}$ và ma trận đầu ra $W^O \in \mathbb{R}^{h d_v \times d_{\mathrm{model}}}$.

Do cơ chế tự chú ý là một toán tử bất biến hoán vị (permutation-equivariant), mô hình cần được bổ sung thông tin về thứ tự tuần tự của chuỗi thời gian. Khóa luận sử dụng cơ chế Mã hóa vị trí hình sin (Sinusoidal Positional Encoding):
\begin{align}
 PE_{(pos, 2i)} &= \sin\left(\frac{pos}{10000^{2i/d_{\mathrm{model}}}}\right), \label{eq:pe-sin} \\
 PE_{(pos, 2i+1)} &= \cos\left(\frac{pos}{10000^{2i/d_{\mathrm{model}}}}\right), \label{eq:pe-cos}
\end{align}
trong đó $pos \in \{0, 1, \ldots, L-1\}$ là chỉ số bước thời gian và $i \in \{0, 1, \ldots, d_{\mathrm{model}}/2 - 1\}$ là chỉ số chiều vector. Vector mã hóa vị trí được cộng trực tiếp vào vector biểu diễn lịch sử bán hàng trước khi đưa vào các lớp Transformer Encoder.

\subsubsection{Mô hình Temporal Fusion Transformers (TFT)}
Trong lĩnh vực dự báo chuỗi thời gian đa biến phức tạp, mô hình Temporal Fusion Transformers (TFT) do Lim et al. \cite{lim2021temporal} đề xuất được xem là một trong những chuẩn mực hàng đầu. TFT thiết kế chuyên biệt cho các bài toán đa chân trời (multi-horizon) có sự kết hợp giữa: chuỗi thời gian quá khứ, chuỗi thời gian đã biết trước trong tương lai (ví dụ ngày lễ, khuyến mãi) và các đặc trưng tĩnh (static metadata).

TFT sở hữu hai thành phần kiến trúc cốt lõi:
\begin{itemize}
  \item \textbf{Mạng Gated Residual Networks (GRN)}: Cung cấp cơ chế điều khiển phi tuyến linh hoạt, cho phép mô hình bỏ qua (skip) các lớp phi tuyến phức tạp khi dữ liệu yêu cầu mô hình hóa tuyến tính đơn giản.
  \item \textbf{Mạng Chọn lọc Biến số (Variable Selection Networks - VSN)}: Tự động phân bổ trọng số chú ý để lọc ra các biến đầu vào quan trọng nhất tại từng bước thời gian, loại bỏ các đặc trưng gây nhiễu.
\end{itemize}
Mặc dù TFT rất mạnh mẽ, việc huấn luyện một mô hình TFT hoàn chỉnh với hàng triệu tham số đòi hỏi chi phí tính toán rất lớn và dễ bị quá khớp trên các bộ dữ liệu bán lẻ có độ thưa giao dịch cao. Kiến trúc Transformer đề xuất trong khóa luận này kế thừa tư tưởng tách biệt nhánh thời gian và nhánh tĩnh của TFT, nhưng tinh gọn hóa thành một cấu trúc kết nối trực tiếp, giúp mô hình tập trung tối ưu hóa trên phần cứng phổ thông và thuận tiện kiểm định cơ chế thiếu modality.

Gần với bài toán sản phẩm mới ra mắt nhất, Skenderi et al. \cite{skenderi2021gtm} đề xuất GTM-Transformer, kết hợp ảnh sản phẩm, văn bản và chuỗi tín hiệu Google Trends để dự báo lượng bán thời trang cho sản phẩm mới. Khóa luận này không có tín hiệu bên ngoài như Google Trends, nên chương cold-start chỉ so sánh với các baseline xây dựng trên chính dữ liệu H\&M.

\subsection{Các mô hình biểu diễn đa phương thức (Multimodal Foundation Models)}
\subsubsection{Mô hình thị giác CLIP (Contrastive Language-Image Pretraining)}
Để khai thác triệt để hình ảnh sản phẩm thời trang, đề tài sử dụng mô hình nền tảng CLIP ViT-B/32 \cite{radford2021learning} do OpenAI phát triển. Khác với các mạng nơ-ron tích chập (CNN) truyền thống chỉ được huấn luyện phân loại trên tập nhãn đóng hẹp (như ImageNet), CLIP được huấn luyện theo phương pháp học đối sánh tự giám sát (self-supervised contrastive learning) trên 400 triệu cặp ảnh-văn bản từ Internet.

Hàm mất mát của CLIP dựa trên chuẩn InfoNCE đối xứng. Trong một batch gồm $B$ cặp ảnh--văn bản $(I_k, T_k)$, mô hình tối ưu hóa đồng thời độ tương đồng cosine giữa ảnh và văn bản đúng cặp, đồng thời đẩy xa các cặp sai:
\begin{equation}
 \mathcal{L}_{\mathrm{CLIP}} = \frac{1}{2B} \sum_{k=1}^B \left[ -\log \frac{\exp(\langle \mathbf{v}_k, \mathbf{t}_k \rangle / \tau)}{\sum_{j=1}^B \exp(\langle \mathbf{v}_k, \mathbf{t}_j \rangle / \tau)} -\log \frac{\exp(\langle \mathbf{v}_k, \mathbf{t}_k \rangle / \tau)}{\sum_{j=1}^B \exp(\langle \mathbf{v}_j, \mathbf{t}_k \rangle / \tau)} \right],
 \label{eq:clip-loss}
\end{equation}
trong đó $\mathbf{v}_k$ và $\mathbf{t}_k$ lần lượt là vector đặc trưng chuẩn hóa $L_2$ của ảnh và văn bản, và $\tau$ là tham số nhiệt độ (temperature parameter). Nhờ không gian đối sánh liên kết này, vector đặc trưng thị giác 768 chiều của CLIP mã hóa chính xác các khái niệm trừu tượng như kiểu dáng áo, chất liệu vải, màu sắc và phong cách thời trang, cung cấp một nguồn tín hiệu tĩnh giàu giá trị cho mô hình dự báo.

\subsubsection{Mô hình ngôn ngữ Sentence-BERT (all-MiniLM-L6-v2)}
Đối với thông tin văn bản (tên sản phẩm, phân loại danh mục, mô tả chi tiết), khóa luận sử dụng mô hình Sentence-BERT biến thể \texttt{all-MiniLM-L6-v2} \cite{reimers2019sentence}. Đây là một mô hình ngôn ngữ dựa trên Transformer thu nhỏ gồm 6 lớp (kế thừa kiến trúc BERT \cite{devlin2019bert}), được chắt lọc tri thức (knowledge distillation) từ các mô hình ngôn ngữ lớn trên hơn 1 tỷ cặp câu đối sánh.

MiniLM ánh xạ trực tiếp một chuỗi văn bản có độ dài tùy ý thành một vector cố định 384 chiều thông qua cơ chế gom trung bình (mean pooling) trên các token đầu ra. Không gian biểu diễn của MiniLM được huấn luyện chuyên biệt để bảo toàn khoảng cách ngữ nghĩa theo độ tương đồng cosine: các sản phẩm cùng nhóm công năng hoặc cùng phân khúc phong cách sẽ nằm gần nhau trong không gian vector.

\subsubsection{Đặc trưng đóng băng (Frozen Embeddings) so với Tinh chỉnh Đầu-cuối}
Trong khóa luận này, toàn bộ các vector embedding từ CLIP và MiniLM đều được trích xuất ngoại tuyến và đóng băng hoàn toàn (frozen pre-trained embeddings) trong suốt quá trình huấn luyện các mô hình dự báo. Lựa chọn này xuất phát từ ba lý do khoa học và kỹ thuật:
\begin{enumerate}
  \item \textbf{Ngăn ngừa hiện tượng quên thảm khốc (Catastrophic Forgetting)}: Các bộ mã hóa thị giác và ngôn ngữ lớn rất dễ bị suy thoái không gian ngữ nghĩa tổng quát nếu bị tinh chỉnh trực tiếp trên hàm mất mát dự báo bán lẻ vốn có độ nhiễu cao.
  \item \textbf{Tối ưu hóa tài nguyên tính toán}: Việc đóng băng các backbone cho phép toàn bộ quá trình huấn luyện tập trung vào mạng kết hợp (Fusion Network), giúp các thử nghiệm có thể thực hiện nhanh chóng trên môi trường GPU Kaggle Tesla T4.
  \item \textbf{Đảm bảo tính nhất quán thực nghiệm}: Đóng băng vector giúp cố định không gian biểu diễn đầu vào, loại bỏ các yếu tố gây nhiễu do cập nhật backbone, giúp việc đo lường tác động của cơ chế thiếu modality phản ánh chính xác bản chất của kiến trúc fusion.
\end{enumerate}

\subsection{Thách thức Thiếu Modality và Cơ chế Modality Dropout}
\subsubsection{Hiện tượng Sụp đổ Biểu diễn (Representation Collapse)}
Trong bài báo mang tính bước ngoặt tại CVPR 2022, Ma et al. \cite{ma2022are} đã tiến hành một khảo sát quy mô lớn trên các kiến trúc Transformer đa phương thức hàng đầu và rút ra kết luận đáng kinh ngạc: \emph{Các mô hình Multimodal Transformer cực kỳ dễ bị tổn thương khi gặp phải hiện tượng thiếu modality trong pha suy luận.}

Nguyên nhân gốc rễ được chỉ ra là hiện tượng \textbf{cạnh tranh phương thức (modality competition)}. Trong quá trình huấn luyện với đầy đủ dữ liệu, mạng nơ-ron có xu hướng chọn con đường tối ưu hóa dễ nhất bằng cách dựa dẫm vào phương thức có tín hiệu mạnh nhất hoặc dễ giải mã nhất. Hậu quả là các lớp tự chú ý phân bổ trọng số áp đảo vào một kênh, trong khi khả năng biểu diễn độc lập của các kênh khác bị suy thoái. Khi kênh chi phối này đột ngột bị thiếu tại thời điểm kiểm tra, mô hình hoàn toàn mất phương hướng và sai số dự báo bùng nổ vượt ngoài tầm kiểm soát.

\subsubsection{Cơ chế Modality Dropout và Chiến lược Xử lý Vector Thiếu}
Để giải quyết tận gốc hiện tượng dựa dẫm này, kỹ thuật Modality Dropout được đề xuất ban đầu bởi Neverova et al. \cite{neverova2015modality} cho bài toán nhận dạng cử chỉ đa phương thức. Ý tưởng cốt lõi là áp dụng nguyên lý triệt tiêu ngẫu nhiên (stochastic dropout) ở cấp độ toàn bộ một phương thức dữ liệu thay vì từng nơ-ron riêng lẻ.

Trong quá trình huấn luyện, với mỗi mẫu dữ liệu trong batch, mỗi phương thức thành phần (ví dụ ảnh hoặc văn bản) sẽ bị che khuất (masking) với một xác suất $p \in [0, 1]$. Khi một phương thức bị che, toàn bộ vector đặc trưng của phương thức đó được thay thế bằng một biểu diễn vắng mặt. Cơ chế này buộc mạng nơ-ron không được phép ỷ lại vào bất kỳ phương thức đơn lẻ nào, hình thành khả năng khai thác linh hoạt mọi nguồn thông tin khả dụng.

Khi một phương thức bị che khuất, có hai chiến lược xử lý vector thiếu phổ biến:
\begin{itemize}
  \item \textbf{Điền giá trị không (Zero Imputation)}: Toàn bộ các phần tử của vector bị thiếu được gán bằng giá trị 0 ($\mathbf{e}_{\mathrm{missing}} = \mathbf{0}$). Phép điền 0 có ưu điểm là đơn giản, trực quan và không làm phát sinh thêm tham số học.
  \item \textbf{Vector thiếu học được (Learned Mask Token)}: Khởi tạo một vector tham số hóa $\mathbf{u}_{\mathrm{mask}} \in \mathbb{R}^d$ và cập nhật vector này đồng thời qua lan truyền ngược trong quá trình huấn luyện. Trực giác lý thuyết kỳ vọng rằng vector học được này sẽ giúp mô hình nhận biết trạng thái vắng mặt tốt hơn vector 0 thuần túy.
\end{itemize}
Khóa luận này sẽ kiểm chứng thực nghiệm độc lập và đối sánh định lượng hiệu quả thực tế của hai chiến lược này ở Chương 5.

\subsection{Bài học từ Cuộc thi Kaggle H\&M Personalized Fashion Recommendations}
Cuộc thi Kaggle H\&M Personalized Fashion Recommendations (2022) \cite{kaggle2022hm} là một trong những sân chơi lớn nhất về ứng dụng học máy trong bán lẻ thời trang với hơn 2.900 đội tham dự từ khắp nơi trên thế giới. Bài toán đặt ra là dự báo 12 sản phẩm mà mỗi khách hàng có khả năng mua nhiều nhất trong tuần tiếp theo, dựa trên lịch sử giao dịch 104 tuần cùng hình ảnh và metadata sản phẩm.

Một trong những bài học đắt giá nhất được đúc kết từ giải pháp của đội Quán quân (1st place solution) và các đội nhóm đầu là: \textbf{Tín hiệu giao dịch gần nhất (Recency Signal) áp đảo tuyệt đối các đặc trưng nội dung tĩnh}. Trong khi rất nhiều đội dự thi đầu tư phức tạp vào việc huấn luyện các mô hình thị giác và đồ thị đa phương thức khổng lồ, các mô hình tập trung khai thác cấu trúc giao dịch trong 2--4 tuần gần nhất lại liên tục chiếm giữ các vị trí dẫn đầu bảng xếp hạng. 

Đặc trưng hình ảnh và văn bản chỉ thực sự phát huy tác dụng rõ nét đối với các sản phẩm mới ra mắt (cold-start) khi lịch sử bán hàng hoàn toàn chưa xuất hiện. Đối với các sản phẩm đang có giao dịch ổn định (warm-start), hành vi mua sắm thực tế của khách hàng trong quá khứ gần chứa đựng thông tin động lực mạnh mẽ hơn nhiều so với hình dáng bên ngoài của sản phẩm. Bài học thực tiễn này cung cấp một nền tảng cơ sở quan trọng để lý giải hiện tượng \emph{Sales Dominance} mà chúng tôi ghi nhận trong các thực nghiệm ở đồ án này.
"""
