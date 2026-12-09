# -*- coding: utf-8 -*-

CH1_INTRO = r"""\section{Giới thiệu đề tài và Định nghĩa bài toán}
\subsection{Bối cảnh thực tiễn và Động lực nghiên cứu}
Trong nền kinh tế số và thương mại điện tử hiện đại, ngành công nghiệp bán lẻ thời trang (fashion retail) đóng vai trò là một trong những trụ cột kinh tế có quy mô hàng nghìn tỷ USD trên toàn cầu. Tuy nhiên, đây cũng là một trong những lĩnh vực vận hành phức tạp và nhiều rủi ro nhất. Quản trị chuỗi cung ứng thời trang đòi hỏi doanh nghiệp phải liên tục đưa ra các quyết định phân bổ nguồn lực quan trọng: đặt hàng trước từ nhà máy sản xuất, luân chuyển tồn kho giữa các tổng kho vùng và cửa hàng bán lẻ, định giá sản phẩm và kích hoạt các chương trình khuyến mãi. Một sai lệch nhỏ trong dự báo nhu cầu có thể dẫn tới hai hệ quả tiêu cực nặng nề:
\begin{itemize}
  \item \textbf{Tình trạng tồn kho dư thừa (overstocking)}: Buộc doanh nghiệp phải chịu chi phí lưu kho cao, rủi ro hàng hóa lỗi mốt, mất giá trị thương hiệu và phải bán cắt lỗ với mức giảm giá sâu.
  \item \textbf{Tình trạng thiếu hàng (stockouts)}: Dẫn đến doanh thu bị tổn thất ngay lập tức, làm suy giảm mức độ hài lòng của khách hàng và đẩy người tiêu dùng sang các thương hiệu đối thủ.
\end{itemize}

Dự báo lượng bán ở cấp độ từng mã sản phẩm (item-level forecasting) là bài toán then chốt để giải quyết bài toán tối ưu tồn kho này. Tuy nhiên, chuỗi bán lẻ thời trang mang những đặc thù thống kê vô cùng khắc nghiệt mà các mô hình dự báo chuỗi thời gian cổ điển thường gặp khó khăn:
\begin{enumerate}
  \item \textbf{Độ thưa dữ liệu cực cao (Extreme Sparsity / Zero-inflation)}: Phần lớn các mặt hàng thời trang chỉ phát sinh giao dịch trong một số tuần nhất định trong năm. Trong bảng dữ liệu tuần cân bằng, phần lớn các quan sát có lượng bán bằng 0: trên cohort của đồ án, tỷ lệ này là 60.18\% tính trên toàn bộ 104 tuần và 82.7\% đối với giá trị thực của tập test.
  \item \textbf{Phân phối lệch phải và có đuôi rất dài (Heavy-tailed Distribution)}: Hầu hết các sản phẩm chỉ bán được 1 hoặc vài đơn vị trong tuần, nhưng một tỷ lệ nhỏ các sản phẩm "hot trend" có thể bùng nổ doanh số gấp hàng chục, hàng trăm lần mức trung bình.
  \item \textbf{Vòng đời sản phẩm ngắn và tính thời vụ nhanh (Short Product Lifecycles)}: Xu hướng thời trang thay đổi liên tục theo mùa (xuân, hạ, thu, đông), theo phong cách và trào lưu mạng xã hội. Lịch sử giao dịch của một sản phẩm thường rất ngắn, khiến các mô hình chuỗi thời gian cổ điển (vốn phụ thuộc vào lịch sử dài hàng năm) bị thiếu hụt dữ liệu huấn luyện nghiêm trọng.
\end{enumerate}

Để bù đắp cho sự thưa thớt và ngắn hạn của chuỗi lịch sử bán hàng, các doanh nghiệp thời trang hiện đại sở hữu nguồn dữ liệu đa phương thức vô cùng phong phú đi kèm với mỗi sản phẩm. Trước khi một sản phẩm được mở bán, hệ thống quản lý danh mục (catalog management) luôn lưu trữ: hình ảnh chụp sản phẩm từ nhiều góc độ, tên thương mại, danh mục phân loại chi tiết (nhóm hàng, kiểu dáng, chất liệu) và các đoạn văn bản mô tả thuộc tính. Những thông tin tĩnh này chứa đựng các tín hiệu ngữ nghĩa sâu sắc về phong cách, thẩm mỹ và phân khúc khách hàng.

Sự bùng nổ của các mô hình nền tảng đa phương thức (Multimodal Foundation Models), tiêu biểu là mạng Contrastive Language-Image Pretraining (CLIP \cite{radford2021learning}) và Sentence-BERT \cite{reimers2019sentence}, cho phép mã hóa các đặc trưng thị giác và ngữ nghĩa phức tạp thành các vector biểu diễn dày đặc (dense embeddings) trong một không gian liên tục. Việc kết hợp chuỗi lịch sử bán hàng với các vector đặc trưng tĩnh này mở ra triển vọng to lớn giúp mô hình hiểu được bản chất sản phẩm ngay cả khi dữ liệu bán hàng còn thưa thớt.

\subsection{Thách thức của hiện tượng thiếu Modality trong sản xuất thực tế}
Mặc dù ý tưởng kết hợp đa phương thức rất hấp dẫn về mặt lý thuyết, nhưng khi triển khai vào môi trường sản xuất thực tế (production deployment), các hệ thống dự báo đối mặt với một trở ngại lớn: \textbf{sự cố khuyết thiếu phương thức dữ liệu (missing modalities)}.

Trong các hệ thống bán lẻ phân tán quy mô lớn với hàng trăm nghìn mã hàng:
\begin{itemize}
  \item \textbf{Thiếu ảnh sản phẩm (Missing Image)}: Các sản phẩm mới nhập kho có thể được đưa lên hệ thống bán hàng trước khi đội ngũ studio kịp chụp ảnh chuẩn hoặc ảnh chưa qua kiểm duyệt chất lượng. Ngoài ra, lỗi máy chủ mạng phân phối nội dung (CDN) có thể khiến vector ảnh không thể tải về tại thời điểm dự báo.
  \item \textbf{Thiếu mô tả văn bản (Missing Text)}: Bản mô tả chi tiết của sản phẩm có thể bị bỏ trống do nhà cung cấp chưa cập nhật dữ liệu, hoặc chỉ có mã số kỹ thuật nội bộ mà không có thông tin ngữ nghĩa.
  \item \textbf{Lịch sử bán hàng bị gián đoạn (Partial/Truncated History)}: Khi hệ thống chuyển đổi cơ sở dữ liệu hoặc sản phẩm mới bắt đầu lưu hành, chuỗi lịch sử quan sát có thể chỉ có 3 hoặc 6 tuần thay vì 12 tuần tiêu chuẩn.
\end{itemize}

Hầu hết các nghiên cứu học đa phương thức truyền thống đều đặt trong giả định lý tưởng rằng toàn bộ các phương thức dữ liệu luôn hiện diện đầy đủ cả trong pha huấn luyện lẫn pha suy luận. Nghiên cứu của Ma et al. \cite{ma2022are} (CVPR 2022) cho thấy các mô hình Multimodal Transformer nhạy cảm với việc thiếu modality: hiệu năng có thể suy giảm mạnh, thậm chí thấp hơn mô hình đơn phương thức khi một kênh bị thiếu nhiều, và chiến lược fusion bền vững nhất phụ thuộc vào bộ dữ liệu. 

Do đó, một câu hỏi khoa học và thực tiễn cấp bách được đặt ra: \emph{Làm thế nào để thiết kế một kiến trúc Transformer đa phương thức có khả năng dung nạp sự thiếu hụt dữ liệu, duy trì độ chính xác ổn định và tự động thích nghi bền vững trước các kịch bản mất mát thông tin trong thực tế?}

\subsection{Mục tiêu và Câu hỏi nghiên cứu}
Đồ án này hướng tới mục tiêu thiết kế, hiện thực hóa và kiểm định thực nghiệm một hệ thống dự báo lượng bán quan sát đa phương thức cho ngành bán lẻ thời trang, đồng thời phân tích cơ chế học và đánh giá định lượng độ bền vững của mô hình khi các nguồn dữ liệu thành phần bị khuyết thiếu. Ba câu hỏi nghiên cứu định hướng xuyên suốt công trình bao gồm:

\begin{enumerate}[label=\textbf{RQ\arabic*.}]
  \item \textbf{Hiệu quả của mô hình học chuỗi thời gian sâu:} Các mô hình học sâu hiện đại (đặc biệt là Transformer) có cải thiện sai số dự báo một cách có ý nghĩa thống kê so với các phương pháp dự báo cơ sở (Last Value, Moving Average, Seasonal Naive) trên chuỗi giao dịch bán lẻ thưa hay không?
  \item \textbf{Đóng góp của thông tin đa phương thức và Hiện tượng Sales Dominance:} Việc tích hợp đặc trưng tĩnh từ ảnh (CLIP) và văn bản (MiniLM) có mang lại lợi thế vượt trội so với mô hình chỉ sử dụng chuỗi bán hàng thuần túy trong điều kiện sản phẩm đang lưu hành (warm-start) hay không? Cơ chế phân bổ trọng số của mô hình biểu hiện như thế nào?
  \item \textbf{Khả năng chống chịu thiếu dữ liệu và Giải pháp điều chuẩn:} Khi một hoặc nhiều kênh dữ liệu (ảnh, mô tả, chuỗi lịch sử) bị khuyết thiếu tại thời điểm suy luận, mô hình đa phương thức bị suy giảm sai số ra sao? Liệu kỹ thuật huấn luyện \textbf{Modality Dropout} ($p=0.2$) có thiết lập được khả năng phòng thủ vượt trội so với cơ chế vector thiếu học được (Learned Mask Token) và phép điền 0 thông thường hay không?
\end{enumerate}

\subsection{Khuôn khổ toán học cho bài toán dự báo}
Để đảm bảo tính chặt chẽ, bài toán được phát biểu hình thức dưới dạng toán học như sau. Gọi $\mathcal{I} = \{1, 2, \ldots, N\}$ là tập hợp gồm $N = 7\,974$ sản phẩm thời trang được đưa vào nghiên cứu, và $\mathcal{W} = \{1, 2, \ldots, T\}$ là trục thời gian gồm $T = 104$ tuần ISO liên tiếp (từ tuần 2018-W39 đến tuần 2020-W38). Với mỗi sản phẩm $i \in \mathcal{I}$ và mỗi tuần $w \in \mathcal{W}$, biến mục tiêu lượng bán quan sát được định nghĩa bởi:
\begin{equation}
 y_{i,w} = \sum_{r \in \mathcal{R}} \mathbf{1}\bigl[\mathrm{article}(r) = i \;\land\; \mathrm{week}(r) = w\bigr],
 \label{eq:weekly-sales-ch1}
\end{equation}
trong đó $\mathcal{R}$ là toàn bộ tập hợp các bản ghi giao dịch mua sắm quan sát được trong cơ sở dữ liệu. Trong bảng dữ liệu cân bằng (balanced panel), nếu một sản phẩm $i$ không phát sinh bất kỳ giao dịch nào trong tuần $w$, quy ước $y_{i,w} = 0$.

Tại mỗi điểm gốc dự báo (forecast origin) $t \in \mathcal{W}$, hệ thống nhận ba nguồn dữ liệu đầu vào:
\begin{enumerate}
  \item \textbf{Chuỗi lịch sử bán hàng động}: $\mathbf{x}_{i,t} = (y_{i,t-L+1}, y_{i,t-L+2}, \ldots, y_{i,t}) \in \mathbb{R}^{L}_{\ge 0}$, với độ dài lịch sử cố định $L = 12$ tuần gần nhất.
  \item \textbf{Vector đặc trưng thị giác tĩnh}: $\mathbf{e}_i^{\mathrm{img}} \in \mathbb{R}^{d_{\mathrm{img}}}$ (với $d_{\mathrm{img}} = 768$, trích xuất từ CLIP ViT-B/32).
  \item \textbf{Vector đặc trưng ngôn ngữ tĩnh}: $\mathbf{e}_i^{\mathrm{txt}} \in \mathbb{R}^{d_{\mathrm{txt}}}$ (với $d_{\mathrm{txt}} = 384$, trích xuất từ all-MiniLM-L6-v2).
\end{enumerate}

Mục tiêu là huấn luyện hàm ánh xạ tham số hóa $f_\theta$ (với tập trọng số $\theta$) để đưa ra dự báo đồng thời cho hai tuần kế tiếp (chân trời dự báo đa bước $H = 2$ tuần):
\begin{equation}
 \hat{\mathbf{y}}_{i,t} = (\hat{y}_{i,t+1}, \hat{y}_{i,t+2}) = f_\theta\bigl(\mathbf{x}_{i,t}, \mathbf{e}_i^{\mathrm{img}}, \mathbf{e}_i^{\mathrm{txt}}\bigr) \in \mathbb{R}^2_{\ge 0}.
\end{equation}

Do phân phối của $y_{i,w}$ có độ lệch phải rất lớn và chứa nhiều giá trị 0, toàn bộ các mô hình học sâu đều áp dụng phép biến đổi logarit thuận nghịch:
\begin{equation}
 z_{i,w} = \log(1 + y_{i,w}),
\end{equation}
và tối ưu hóa hàm mất mát Mean Squared Error (MSE) trên không gian $z$. Dự báo cuối cùng trên thang đo số lượng gốc được khôi phục thông qua hàm nghịch đảo:
\begin{equation}
 \hat{y}_{i,w} = \max\bigl(0, \exp(\hat{z}_{i,w}) - 1\bigr).
\end{equation}

\subsection{Phạm vi và Các giả định nghiên cứu}
Để đảm bảo tính chuẩn xác và trung thực học thuật, các giới hạn và giả định nghiên cứu được thiết lập cụ thể trong Bảng \ref{tab:scope-ch1}.

\begin{table}[!htbp]
\centering
\caption{Phạm vi bài toán và các quy ước thực nghiệm của đồ án.}
\label{tab:scope-ch1}
\begin{tabular}{>{\raggedright\arraybackslash}p{0.25\textwidth}>{\raggedright\arraybackslash}p{0.68\textwidth}}
\toprule
\textbf{Thành phần} & \textbf{Định nghĩa và Quy ước thực nghiệm} \\
\midrule
Đơn vị quan sát & Một cặp sản phẩm -- tuần ISO $(i, w)$ trong bảng dữ liệu cân bằng (balanced panel). \\
Biến mục tiêu ($y_{i,w}$) & \textbf{Lượng bán quan sát} (số lượng giao dịch ghi nhận trong tuần $w$ của mã $i$). \\
Chân trời dự báo & Hai tuần kế tiếp đa bước trực tiếp ($H=2$: tuần $t+1$ và $t+2$). \\
Lịch sử quan sát & 12 tuần giao dịch liên tục gần nhất ($L=12$: từ tuần $t-11$ đến tuần $t$). \\
Dữ liệu đa phương thức & Embedding ảnh (768 chiều, trích xuất bởi CLIP ViT-B/32) và Embedding văn bản (384 chiều, trích xuất bởi all-MiniLM-L6-v2). \\
Tập sản phẩm khảo sát & Cohort 7\,974 sản phẩm có dữ liệu ảnh hợp lệ và giao dịch tích cực trong tập train. \\
\textbf{Không thuộc phạm vi} & Nhu cầu tiềm năng chưa thỏa mãn do hết hàng (unobserved demand / stockout), bài toán sản phẩm hoàn toàn chưa có lịch sử ($L=0$; Chương VI chỉ khảo sát riêng sản phẩm mới ra mắt với lịch sử ngắn), và tác động can thiệp nhân quả từ giá bán hoặc chiến dịch khuyến mãi. \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Những đóng góp chính của Đồ án}
Đồ án mang lại 5 đóng góp khoa học và kỹ thuật cụ thể:
\begin{enumerate}
  \item \textbf{Thiết lập quy trình benchmark phân chia thời gian chuẩn mực}: Xây dựng pipeline dữ liệu panel cân bằng gồm 104 tuần trên 7\,974 sản phẩm, phân tách nghiêm ngặt 80 tuần huấn luyện, 12 tuần kiểm định và 12 tuần kiểm tra (11 rolling origins, 175\,428 mẫu dự báo), không dùng dữ liệu tương lai khi chọn sản phẩm, chuẩn hóa hay chọn checkpoint.
  \item \textbf{Phát hiện và phân tích hiện tượng Sales Dominance trong bán lẻ warm-start}: Thực hiện đối sánh có kiểm soát trên 10 mô hình (4 baseline xác định và 6 mô hình học sâu Stage 4), ghi nhận bằng số liệu thực nghiệm rằng thêm đặc trưng ảnh và văn bản tĩnh chưa cải thiện MAE so với chỉ dùng chuỗi bán hàng ngắn hạn đối với các sản phẩm đang lưu hành.
  \item \textbf{Đánh giá toàn diện 5 kịch bản thiếu modality dưới giao thức Same-checkpoint}: Lượng hóa chính xác mức độ tổn thương của mô hình đa phương thức thông thường khi mất ảnh, văn bản hoặc lịch sử bán hàng, cung cấp bức tranh thực tế về rủi ro suy giảm hiệu năng trong môi trường sản xuất.
  \item \textbf{Đánh giá giải pháp Modality Dropout ($p=0.2$) và xây dựng hệ thống minh họa}: Phân tích thăm dò bằng Paired Bootstrap ($B=400$, CI 95\% theo từng seed) cho thấy Modality Dropout giảm 96.5\% mức tăng MAE tương đối khi thiếu cả ảnh và văn bản, với khoảng tin cậy loại trừ số 0 ở hai trong ba seed; đồng thời ghi nhận rằng Learned Mask Token không cho thấy ưu thế so với phép điền 0 trong thí nghiệm này và xây dựng ứng dụng web cục bộ minh họa trực tiếp các kịch bản thiếu dữ liệu.
  \item \textbf{Khảo sát bổ sung cho sản phẩm mới ra mắt (cold-start)}: Xây dựng cohort theo tuần ra mắt và giao thức đăng ký trước, đo lợi ích của metadata, ảnh và văn bản cùng độ bền khi mất kênh tĩnh (Chương VI); kết quả được báo cáo kể cả khi không thuận lợi.
\end{enumerate}

\subsection{Bố cục của Đồ án}
Báo cáo đồ án được tổ chức thành 8 chương với cấu trúc mạch lạc:
\begin{itemize}
  \item \textbf{Chương I: Giới thiệu đề tài và Định nghĩa bài toán} -- Trình bày bối cảnh thực tiễn, động lực nghiên cứu, mục tiêu, các câu hỏi nghiên cứu, định nghĩa toán học và tóm lược các đóng góp cốt lõi.
  \item \textbf{Chương II: Tổng quan nghiên cứu và Cơ sở lý thuyết} -- Khảo cứu các công trình nghiên cứu về mô hình chuỗi thời gian bán lẻ, Transformer, các mô hình biểu diễn đa phương thức (CLIP, SBERT) và các phương pháp xử lý thiếu dữ liệu.
  \item \textbf{Chương III: Phương pháp và Kiến trúc Đề xuất} -- Trình bày chi tiết pipeline xử lý dữ liệu, kiến trúc Multimodal Transformer đề xuất, cơ chế biểu diễn đa phương thức và chiến lược điều chuẩn Modality Dropout.
  \item \textbf{Chương IV: Thiết kế Thực nghiệm và Giao thức Đánh giá} -- Mô tả tập dữ liệu H\&M, cohort nghiên cứu, giao thức phân chia thời gian (rolling origin), các kịch bản thiếu modality có kiểm soát và phương pháp kiểm định thống kê Paired Bootstrap.
  \item \textbf{Chương V: Kết quả Thực nghiệm và Thảo luận Chuyên sâu} -- Trình bày toàn bộ số liệu thực nghiệm Stage 3, Stage 4 và Stage 5; thảo luận sâu về hiện tượng Sales Dominance, cơ chế phòng thủ của Modality Dropout, và phân tích các trường hợp thất bại của Learned Mask.
  \item \textbf{Chương VI: Mở rộng: Dự báo Cold-start cho Sản phẩm Mới ra mắt} -- Cohort theo tuần ra mắt, mô hình có kênh metadata, Dropout theo nhóm, và đối chiếu năm giả thuyết đã đăng ký trước trên tập test đọc một lần.
  \item \textbf{Chương VII: Hệ thống Minh họa} -- Ứng dụng web cục bộ cho phép giả lập thiếu dữ liệu và xem dự báo của các mô hình đã huấn luyện.
  \item \textbf{Chương VIII: Kết luận, Giới hạn và Hướng Phát triển} -- Tổng kết các phát hiện khoa học, phân tích các giới hạn thực nghiệm khách quan và đề xuất định hướng nghiên cứu tiếp theo.
\end{itemize}
"""
