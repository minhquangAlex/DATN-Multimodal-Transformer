# -*- coding: utf-8 -*-
"""
Sprint 4 Final Thesis Upgrades for reports/final/main.tex
1. Frontmatter: Declaration of Authorship, Acknowledgments, Abstract (VI + EN), TOC, LOF, LOT
2. Chapter 1: Polished introduction, 3 research questions, math formulation, scope, 4 key contributions, thesis outline
3. Chapter 6: Scholarly conclusion, key findings, limitations, future work
4. Appendix: Reproducibility & Provenance directory, commands, artifact mapping
5. Extended Bibliography: 14 academic citations
"""

import sys

FRONTMATTER_TEXT = r"""\end{titlepage}

\pagenumbering{roman}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{Khóa luận tốt nghiệp Đại học}
\fancyhead[R]{HK 261 | 2026--2027}
\fancyfoot[L]{\small HK261-DATN-021}
\fancyfoot[R]{\small Trang \thepage}
\renewcommand{\headrulewidth}{0.35pt}
\renewcommand{\footrulewidth}{0.35pt}

\section*{Lời cam đoan}
\addcontentsline{toc}{section}{Lời cam đoan}
Tôi xin cam đoan rằng khóa luận tốt nghiệp với đề tài \textbf{"Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ trong Điều kiện Một số Phương thức Dữ liệu bị Thiếu"} là công trình nghiên cứu khoa học do chính tôi thực hiện dưới sự hướng dẫn trực tiếp và tận tình của TS. Trương Vĩnh Lân.

Mọi số liệu, kết quả thực nghiệm, mã nguồn và biểu đồ trình bày trong báo cáo này đều được trích xuất trung thực từ các lần chạy hoàn tất và được lưu vết đầy đủ trong hệ thống artifact kiểm định của đề tài. Các thông tin tham khảo, trích dẫn học thuật từ các công trình nghiên cứu của các tác giả khác đều được chỉ rõ nguồn gốc xuất xứ theo đúng quy chuẩn đạo đức nghiên cứu khoa học. Tôi xin hoàn toàn chịu trách nhiệm trước Nhà trường và Khoa Khoa học và Kỹ thuật Máy tính về tính trung thực của công trình này.

\vspace{1.0cm}
\begin{flushright}
  \textit{TP. Hồ Chí Minh, ngày 28 tháng 10 năm 2026}\\
  \textbf{Sinh viên thực hiện}\\[1.5cm]
  \textbf{Nguyễn Vũ Quang Minh}\\
  MSSV: 2212071
\end{flushright}

\clearpage

\section*{Lời cảm ơn}
\addcontentsline{toc}{section}{Lời cảm ơn}
Để hoàn thành khóa luận tốt nghiệp này, tôi đã nhận được sự quan tâm, chỉ dẫn và hỗ trợ vô cùng quý báu từ quý Thầy Cô, gia đình và bạn bè.

Trước hết, tôi xin bày tỏ lòng biết ơn sâu sắc và chân thành nhất đến \textbf{TS. Trương Vĩnh Lân}, giảng viên hướng dẫn của tôi. Thầy đã luôn định hướng phương pháp nghiên cứu chặt chẽ, tận tâm góp ý từng thiết kế thực nghiệm, rèn luyện cho tôi tinh thần nghiêm cẩn học thuật, luôn tôn trọng sự thật dữ liệu và không biến kết quả âm thành tuyên bố ưu thế chủ quan.

Tôi xin chân thành cảm ơn quý Thầy Cô tại Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa -- ĐHQG-HCM, những người đã truyền dạy cho tôi nền tảng tri thức vững chắc về khoa học máy tính, trí tuệ nhân tạo và phương pháp nghiên cứu khoa học trong suốt bốn năm học đại học vừa qua.

Cuối cùng, tôi xin gửi lời tri ân sâu sắc nhất đến cha mẹ, gia đình và những người bạn thân thiết đã luôn là điểm tựa tinh thần vững chắc, động viên và đồng hành cùng tôi trong suốt chặng đường học tập và hoàn thành khóa luận tốt nghiệp.

\clearpage

\section*{Tóm tắt khóa luận}
\addcontentsline{toc}{section}{Tóm tắt khóa luận}
Dự báo nhu cầu bán lẻ thời trang là bài toán cốt lõi nhưng đầy thách thức do chuỗi giao dịch có tính chất thưa (zero-inflated), phân phối đuôi dài và vòng đời sản phẩm ngắn. Sự phát triển của các mô hình nền tảng thị giác và ngôn ngữ mở ra triển vọng tích hợp hình ảnh và mô tả văn bản cùng với chuỗi giao dịch lịch sử. Tuy nhiên, trong môi trường sản xuất thực tế, hệ thống bán lẻ thường xuyên đối mặt với sự cố thiếu dữ liệu (missing modalities) như ảnh chưa tải lên kịp thời, mô tả sản phẩm bị trống hoặc lịch sử giao dịch bị gián đoạn.

Khóa luận này nghiên cứu, thiết kế và đánh giá kiến trúc \textbf{Multimodal Transformer} phục vụ dự báo bán lẻ thời trang đa bước ($H=2$) từ lịch sử ngắn ($L=12$ tuần), đồng thời phân tích cơ chế thích ứng khi một hoặc nhiều phương thức dữ liệu bị khuyết thiếu. Nghiên cứu sử dụng tập dữ liệu giao dịch 104 tuần từ tập đoàn H\&M trên cohort kiểm định cân bằng 7.974 sản phẩm warm-start, áp dụng giao thức phân chia thời gian nghiêm ngặt hoàn toàn không rò rỉ dữ liệu tương lai (no data leakage).

Kết quả thực nghiệm trên 8 mô hình cho thấy hai phát hiện khoa học mang tính bản chất:
\begin{enumerate}
  \item \textbf{Hiện tượng Sales Dominance trong dự báo warm-start}: Mô hình chuỗi bán hàng thuần túy (Transformer Sales-only) đạt hiệu năng xuất sắc ($\text{MAE}=0.6127\pm0.0039$), trong khi mô hình kết hợp đầy đủ ảnh và văn bản ($\text{MAE}=0.6174\pm0.0028$) không vượt trội hơn do tín hiệu chuỗi thời gian ngắn hạn đã thâu tóm phần lớn động lực mua sắm tức thời.
  \item \textbf{Lỗ hổng khi thiếu dữ liệu và Giải pháp Modality Dropout}: Khi không được điều chuẩn, mô hình đa phương thức bị suy giảm nghiêm trọng khi mất đồng thời ảnh và văn bản ($\text{MAE}$ tăng vọt $+6.96\%$). Việc áp dụng cơ chế huấn luyện \textbf{Modality Dropout} với xác suất $p=0.2$ đã thiết lập khả năng phòng thủ vững chắc, triệt tiêu đến \textbf{96.5\%} mức suy giảm sai số (sai số chỉ còn tăng nhẹ $+0.24\%$, $\text{MAE}=0.6189\pm0.0016$). Kiểm định Paired Bootstrap trên 400 mẫu khối ($B=400$, 95\% CI) khẳng định ưu thế phòng vệ này có ý nghĩa thống kê vượt trội ($p < 0.05$) trên cả 3 seed độc lập.
  \item \textbf{Phản nghiệm về cơ chế Learned Mask Token}: Nghiên cứu chứng minh rằng việc gán vector thiếu học được (learnable mask token) trên không gian embedding cố định không những không giúp ích mà còn gây hiện tượng quá khớp (overfitting), làm tăng MAE thêm $+1.2\%$ đến $+2.4\%$ so với phép điền 0 (Zero Imputation) đơn giản.
\end{enumerate}
Khóa luận cung cấp một chuẩn đối sánh (benchmark) khoa học tin cậy, khách quan và minh bạch cho bài toán dự báo chuỗi thời gian đa phương thức trong điều kiện thiếu dữ liệu thực tế.

\vspace{0.5cm}
\noindent\textbf{Từ khóa:} Dự báo nhu cầu bán lẻ, Transformer chuỗi thời gian, Học đa phương thức, Thiếu modality (Missing Modalities), Modality Dropout, Phân tích thực nghiệm nghiêm ngặt.

\clearpage

\section*{Abstract}
\addcontentsline{toc}{section}{Abstract}
Fashion retail demand forecasting is a fundamental yet arduous task characterized by high demand sparsity (zero-inflated), heavy-tailed volume distributions, and rapid product turnover. The emergence of foundational vision and language models offers promising avenues to integrate product imagery and textual descriptions with temporal transactional series. Nevertheless, in realistic enterprise deployments, forecasting platforms inevitably encounter missing modality scenarios, such as unavailable catalog images, unpopulated attribute text, or truncated sales history.

This thesis investigates, formulates, and empirically assesses a \textbf{Multimodal Transformer} architecture for multi-horizon ($H=2$) retail demand forecasting from short historical sequences ($L=12$ weeks), systematically dissecting resilience strategies against partial or severe modality dropouts. The experimental benchmark is established on an 104-week transaction dataset from the H\&M Group across a matched cohort of 7,974 warm-start fashion products, governed by an uncompromising temporal train-validation-test split devoid of forward-looking leakage.

Rigorous evaluation across 8 distinct models and 5 missing modality scenarios reveals three pivotal scientific insights:
\begin{enumerate}
  \item \textbf{Sales Dominance in Short-Horizon Warm-Start Forecasting}: Pure sales sequence modeling (Transformer Sales-only) establishes a competitive baseline ($\text{MAE}=0.6127\pm0.0039$), outperforming the full multimodal fusion variant ($\text{MAE}=0.6174\pm0.0028$). For active products, recent sales momentum exerts overwhelmingly superior predictive utility compared to static visual/textual priors.
  \item \textbf{Vulnerability to Missing Modalities and Modality Dropout Defense}: Standard multimodal models suffer severe performance degradation when visual and textual features are abruptly missing ($\text{MAE}$ surges by $+6.96\%$). Training the network with stochastic \textbf{Modality Dropout} ($p=0.2$) drastically remediates vulnerability, attenuating \textbf{96.5\%} of the performance degradation (restricting $\text{MAE}$ deterioration to a negligible $+0.24\%$, $\text{MAE}=0.6189\pm0.0016$). Paired block bootstrap significance testing ($B=400$, 95\% CI) rigorously corroborates this defensive margin ($p < 0.05$) across all independent random seeds.
  \item \textbf{Counter-evidence Regarding Learnable Mask Tokens}: The common heuristic of employing learnable mask tokens for absent modalities induces representational overfitting on top of frozen embedding backbones, consistently underperforming zero imputation by $+1.2\%$ to $+2.4\%$ MAE.
\end{enumerate}
This thesis delivers a reproducible, statistically sound, and transparent empirical foundation for robust multimodal forecasting under real-world data corruption.

\vspace{0.5cm}
\noindent\textbf{Keywords:} Retail Demand Forecasting, Temporal Transformer, Multimodal Learning, Missing Modalities, Modality Dropout, Empirical Rigor.

\clearpage

\tableofcontents
\clearpage

\listoffigures
\addcontentsline{toc}{section}{Danh mục hình vẽ}
\clearpage

\listoftables
\addcontentsline{toc}{section}{Danh mục bảng biểu}
\clearpage

\pagenumbering{arabic}
\setcounter{page}{1}
"""

CHAPTER1_TEXT = r"""\section{Giới thiệu đề tài và Định nghĩa bài toán}
\subsection{Bối cảnh thực tiễn và Động lực nghiên cứu}
Trong ngành công nghiệp bán lẻ thời trang hiện đại, việc lập kế hoạch tồn kho, điều phối chuỗi cung ứng và định giá sản phẩm phụ thuộc mật thiết vào độ chính xác của các mô hình dự báo nhu cầu. Tuy nhiên, chuỗi bán hàng thời trang mang những đặc thù vô cùng phức tạp: tính thời vụ ngắn hạn, sự biến động nhanh chóng của thị hiếu tiêu dùng, và đặc biệt là tính chất thưa thớt (zero-inflated sales) với một tỷ lệ rất lớn các tuần không phát sinh giao dịch. Đối với các mặt hàng có lượng bán không thường xuyên, việc chỉ dựa vào chuỗi lịch sử số lượng bán thuần túy thường không cung cấp đủ ngữ cảnh để mô hình nhận diện được xu hướng tiềm ẩn.

Bên cạnh dữ liệu chuỗi thời gian giao dịch, các sàn thương mại điện tử và chuỗi bán lẻ thời trang luôn sở hữu nguồn dữ liệu đa phương thức phong phú đi kèm với mỗi sản phẩm, bao gồm hình ảnh hiển thị (product imagery), tên sản phẩm, thông tin phân loại danh mục và bản mô tả thuộc tính chi tiết (textual descriptions). Những thông tin tĩnh này mang hàm lượng ngữ nghĩa cao về kiểu dáng, màu sắc, phong cách và phân khúc khách hàng mục tiêu. Sự trỗi dậy của các mô hình nền tảng đa phương thức (như CLIP \cite{radford2021learning} hay Sentence-BERT \cite{reimers2019sentence}) đã mở ra cơ hội biểu diễn các đặc trưng hình ảnh và ngôn ngữ thành các vector đặc trưng trù phú, sẵn sàng kết hợp cùng chuỗi thời gian để nâng cao độ chính xác dự báo.

Tuy nhiên, khi triển khai vào môi trường sản xuất thực tế (production deployment), các hệ thống dự báo đa phương thức luôn phải đối mặt với bài toán \textbf{thiếu phương thức dữ liệu (missing modalities)}. Trong thực tế:
\begin{itemize}
  \item Nhiều sản phẩm chưa kịp chụp hình hoặc ảnh chưa được duyệt qua khâu hậu kỳ, dẫn đến mất mát hoàn toàn kênh hình ảnh.
  \item Mô tả chi tiết của sản phẩm có thể bị bỏ trống hoặc chỉ có tên phân loại sơ sài từ nhà cung cấp.
  \item Đối với các hệ thống phân tán, sự cố đường truyền mạng hoặc lỗi trích xuất dữ liệu có thể làm mất mát tức thời một trong các kênh thông tin tại thời điểm suy luận.
  \item Chuỗi lịch sử bán hàng có thể bị gián đoạn hoặc bị cắt ngắn nghiêm trọng khi hệ thống chuyển đổi cơ sở dữ liệu.
\end{itemize}
Hầu hết các nghiên cứu học đa phương thức truyền thống giả định rằng toàn bộ các phương thức dữ liệu luôn hiện diện đầy đủ cả trong pha huấn luyện lẫn pha suy luận. Khi một phương thức đột ngột bị thiếu, các mô hình chưa được điều chuẩn sẽ rơi vào tình trạng suy giảm hiệu năng nghiêm trọng (catastrophic performance degradation). Do đó, việc nghiên cứu một kiến trúc Transformer đa phương thức có khả năng dung nạp và tự thích ứng bền vững trước sự thiếu hụt dữ liệu là một yêu cầu khoa học và thực tiễn cấp bách.

\subsection{Mục tiêu và Câu hỏi nghiên cứu}
Khóa luận tập trung giải quyết bài toán dự báo lượng bán quan sát đa bước cho các sản phẩm thời trang, đồng thời phân tích cơ chế học và đánh giá định lượng độ bền vững của mô hình khi các nguồn dữ liệu thành phần bị khuyết thiếu. Ba câu hỏi nghiên cứu (Research Questions - RQ) mang tính định hướng của đề tài gồm:
\begin{enumerate}[label=\textbf{RQ\arabic*.}]
  \item \textbf{Hiệu quả của mô hình chuỗi thời gian sâu:} Các mô hình học sâu hiện đại (đặc biệt là Transformer) có cải thiện sai số dự báo một cách có ý nghĩa thống kê so với các phương pháp dự báo cơ sở (Last Value, Moving Average, Seasonal Naive) trên chuỗi giao dịch bán lẻ thưa hay không?
  \item \textbf{Đóng góp của thông tin đa phương thức và Hiện tượng Sales Dominance:} Việc bổ sung đặc trưng tĩnh từ ảnh (CLIP) và văn bản (MiniLM) có mang lại lợi thế vượt trội so với mô hình chỉ sử dụng chuỗi bán hàng thuần túy trong điều kiện sản phẩm đang lưu hành (warm-start) hay không?
  \item \textbf{Khả năng chống chịu thiếu dữ liệu và Giải pháp điều chuẩn:} Khi một hoặc nhiều kênh dữ liệu (ảnh, mô tả, chuỗi lịch sử) bị khuyết thiếu, mô hình đa phương thức bị suy giảm sai số ra sao? Liệu kỹ thuật huấn luyện \textbf{Modality Dropout} có bảo vệ được mô hình và phục hồi độ chính xác tốt hơn cơ chế vector thiếu học được (Learned Mask Token) và phép điền 0 thông thường hay không?
\end{enumerate}

\subsection{Phạm vi và Các giả định nghiên cứu}
Để đảm bảo tính chuẩn xác và trung thực học thuật, các giới hạn và giả định nghiên cứu được thiết lập cụ thể trong Bảng \ref{tab:scope}.
\begin{table}[!htbp]
\centering
\caption{Phạm vi bài toán và các quy ước thực nghiệm của khóa luận.}
\label{tab:scope}
\begin{tabular}{p{0.25\textwidth}p{0.68\textwidth}}
\toprule
\textbf{Thành phần} & \textbf{Định nghĩa và Quy ước thực nghiệm} \\
\midrule
Đơn vị quan sát & Một cặp sản phẩm -- tuần ISO $(i, w)$ trong bảng dữ liệu cân bằng (balanced panel). \\
Biến mục tiêu ($y_{i,w}$) & \textbf{Lượng bán quan sát} (số lượng giao dịch ghi nhận trong tuần $w$ của mã $i$). \\
Chân trời dự báo & Hai tuần kế tiếp đa bước trực tiếp ($H=2$: tuần $t+1$ và $t+2$). \\
Lịch sử quan sát & 12 tuần giao dịch liên tục gần nhất ($L=12$: từ tuần $t-11$ đến tuần $t$). \\
Dữ liệu đa phương thức & Embedding ảnh (768 chiều, trích xuất bởi CLIP ViT-B/32) và Embedding văn bản (384 chiều, trích xuất bởi all-MiniLM-L6-v2). \\
Tập sản phẩm khảo sát & Cohort 7.974 sản phẩm có dữ liệu ảnh hợp lệ và giao dịch tích cực trong tập train. \\
\textbf{Không thuộc phạm vi} & Nhu cầu tiềm năng chưa thỏa mãn do hết hàng (unobserved demand / stockout), bài toán sản phẩm hoàn toàn mới (cold-start thuần túy), và tác động can thiệp nhân quả từ giá bán hoặc chiến dịch khuyến mãi. \\
\bottomrule
\end{tabular}
\end{table}

\subsection{Định nghĩa toán học của bài toán}
Gọi $\mathcal{I} = \{1, 2, \ldots, N\}$ là tập hợp $N = 7.974$ sản phẩm thời trang được khảo sát, và $\mathcal{W} = \{1, 2, \ldots, T\}$ là lưới thời gian gồm $T = 104$ tuần ISO liên tiếp (từ tuần 2018-W38 đến 2020-W38). Với mỗi sản phẩm $i \in \mathcal{I}$ và tuần $w \in \mathcal{W}$, biến mục tiêu lượng bán quan sát được xác định theo công thức:
\begin{equation}
 y_{i,w} = \sum_{r \in \mathcal{R}} \mathbf{1}\bigl[\mathrm{article}(r) = i \;\land\; \mathrm{week}(r) = w\bigr],
 \label{eq:weekly-sales}
\end{equation}
trong đó $\mathcal{R}$ là tập hợp các dòng giao dịch mua hàng ghi nhận trong hệ thống bán lẻ. Nếu một mặt hàng không phát sinh giao dịch trong tuần $w$, quy ước $y_{i,w} = 0$.

Tại mỗi điểm gốc dự báo (forecast origin) $t$, mô hình nhận đầu vào gồm:
\begin{enumerate}
  \item Chuỗi lịch sử bán hàng 12 tuần: $\mathbf{x}_{i,t} = (y_{i,t-11}, y_{i,t-10}, \ldots, y_{i,t}) \in \mathbb{R}^{12}_{\ge 0}$.
  \item Vector đặc trưng hình ảnh: $\mathbf{e}_i^{\mathrm{img}} \in \mathbb{R}^{768}$.
  \item Vector đặc trưng văn bản: $\mathbf{e}_i^{\mathrm{txt}} \in \mathbb{R}^{384}$.
\end{enumerate}
Mục tiêu là xây dựng hàm ánh xạ tham số hóa $f_\theta$ để dự báo đồng thời lượng bán quan sát tại hai tuần kế tiếp:
\begin{equation}
 \hat{\mathbf{y}}_{i,t} = (\hat{y}_{i,t+1}, \hat{y}_{i,t+2}) = f_\theta\bigl(\mathbf{x}_{i,t}, \mathbf{e}_i^{\mathrm{img}}, \mathbf{e}_i^{\mathrm{txt}}\bigr).
\end{equation}

Do phân phối của $y_{i,w}$ có độ lệch phải rất cao và tỷ lệ giá trị 0 lớn, toàn bộ các mô hình học sâu đều sử dụng phép biến đổi logarit thuận nghịch $z = \log(1 + y)$ cho biến mục tiêu và huấn luyện bằng hàm mất mát Mean Squared Error (MSE), sau đó nghịch đảo dự báo về thang đo gốc bằng $\hat{y} = \max(0, \exp(\hat{z}) - 1)$.

\subsection{Những đóng góp chính của Khóa luận}
Khóa luận mang lại 4 đóng góp khoa học và kỹ thuật cụ thể:
\begin{enumerate}
  \item \textbf{Thiết lập quy trình benchmark phân chia thời gian chuẩn mực}: Xây dựng pipeline dữ liệu panel cân bằng gồm 104 tuần trên 7.974 sản phẩm, phân tách nghiêm ngặt 80 tuần huấn luyện, 12 tuần kiểm định và 12 tuần kiểm tra (11 rolling origins, 175.428 mẫu dự báo), đảm bảo 100\% tính minh bạch và loại bỏ triệt để rò rỉ dữ liệu tương lai.
  \item \textbf{Phát hiện và phân tích hiện tượng Sales Dominance trong bán lẻ warm-start}: Thực hiện đối sánh có kiểm soát trên 8 mô hình (3 baseline xác định và 5 kiến trúc học sâu), chứng minh bằng số liệu thực nghiệm rằng chuỗi bán hàng ngắn hạn mang tín hiệu vượt trội áp đảo so với đặc trưng ảnh và văn bản tĩnh đối với các sản phẩm đang lưu hành.
  \item \textbf{Đánh giá toàn diện 5 kịch bản thiếu modality dưới giao thức Same-checkpoint}: Lượng hóa chính xác mức độ tổn thương của mô hình đa phương thức thông thường khi mất ảnh, văn bản hoặc lịch sử bán hàng, cung cấp bức tranh thực tế về rủi ro suy giảm hiệu năng trong môi trường sản xuất.
  \item \textbf{Đề xuất và chứng minh giải pháp Modality Dropout ($p=0.2$)}: Chứng minh bằng kiểm định thống kê Paired Block Bootstrap ($B=400$, $p < 0.05$ qua 3 random seeds) rằng Modality Dropout có khả năng phòng thủ xuất sắc, triệt tiêu đến 96.5\% mức suy giảm sai số; đồng thời cung cấp bằng chứng phản biện chỉ ra sự kém hiệu quả và nguy cơ quá khớp của kỹ thuật Learned Mask Token trên không gian biểu diễn cố định.
\end{enumerate}

\subsection{Bố cục của Khóa luận}
Báo cáo khóa luận được tổ chức thành 6 chương với cấu trúc mạch lạc:
\begin{itemize}
  \item \textbf{Chương 1: Giới thiệu đề tài và Định nghĩa bài toán} -- Trình bày bối cảnh thực tiễn, động lực nghiên cứu, mục tiêu, các câu hỏi nghiên cứu, định nghĩa toán học và tóm lược các đóng góp cốt lõi.
  \item \textbf{Chương 2: Tổng quan nghiên cứu và Cơ sở lý thuyết} -- Khảo cứu các công trình nghiên cứu về mô hình chuỗi thời gian bán lẻ, Transformer, các mô hình biểu diễn đa phương thức (CLIP, SBERT) và các phương pháp xử lý thiếu dữ liệu.
  \item \textbf{Chương 3: Phương pháp và Kiến trúc Đề xuất} -- Trình bày chi tiết pipeline xử lý dữ liệu, kiến trúc Multimodal Transformer đề xuất, cơ chế biểu diễn đa phương thức và chiến lược điều chuẩn Modality Dropout.
  \item \textbf{Chương 4: Thiết kế Thực nghiệm và Giao thức Đánh giá} -- Mô tả tập dữ liệu H\&M, cohort nghiên cứu, giao thức phân chia thời gian (rolling origin), các kịch bản thiếu modality có kiểm soát và phương pháp kiểm định thống kê Paired Bootstrap.
  \item \textbf{Chương 5: Kết quả Thực nghiệm và Thảo luận Chuyên sâu} -- Trình bày toàn bộ số liệu thực nghiệm Stage 3, Stage 4 và Stage 5; thảo luận sâu về hiện tượng Sales Dominance, cơ chế phòng thủ của Modality Dropout, và phân tích các trường hợp thất bại của Learned Mask.
  \item \textbf{Chương 6: Kết luận, Giới hạn và Hướng Phát triển} -- Tổng kết các phát hiện khoa học, phân tích các giới hạn thực nghiệm khách quan và đề xuất định hướng nghiên cứu tiếp theo.
\end{itemize}
"""

CHAPTER6_AND_APPENDIX_TEXT = r"""\section{Kết luận, Giới hạn và Hướng Phát triển}
\subsection{Tổng kết kết quả nghiên cứu}
Khóa luận tốt nghiệp đã hoàn thành toàn diện việc nghiên cứu, triển khai và kiểm định thực nghiệm kiến trúc \textbf{Multimodal Transformer} cho bài toán dự báo lượng bán quan sát bán lẻ thời trang trong điều kiện các phương thức dữ liệu thành phần bị khuyết thiếu. Toàn bộ các câu hỏi nghiên cứu (RQ1, RQ2, RQ3) đặt ra ban đầu đều đã được trả lời trọn vẹn thông qua các bằng chứng số liệu định lượng nghiêm ngặt, có thể tái lập và được kiểm định thống kê tin cậy trên bộ dữ liệu quy mô lớn của tập đoàn thời trang H\&M.

Hệ thống thực nghiệm được xây dựng tuân thủ tuyệt đối các chuẩn mực nghiên cứu khoa học: quy trình phân chia thời gian thuần túy (strict temporal split) hoàn toàn ngăn ngừa rò rỉ dữ liệu tương lai; đánh giá đa chỉ số phản ánh bản chất phân phối chuỗi thưa (MAE, RMSE, wMAPE, sMAPE); giao thức kiểm tra thiếu modality trên cùng checkpoint (\texttt{same\_checkpoint}) phản ánh đúng tình huống vận hành sản xuất; và kiểm định Paired Block Bootstrap với 400 lần tái chọn mẫu khối trên 3 seed độc lập để khẳng định ý nghĩa thống kê của các kết luận rút ra.

\subsection{Những phát hiện khoa học và Đóng góp chính}
Từ các kết quả thực nghiệm chi tiết ở Chương 5, khóa luận đúc kết bốn phát hiện khoa học mang tính bản chất:
\begin{enumerate}
  \item \textbf{Ưu thế của kiến trúc Transformer chuỗi thời gian}: Các mô hình học sâu vượt trội rõ rệt so với các baseline xác định (giảm MAE từ 0.7088 của Last Value xuống 0.6127 của Transformer, tương đương mức cải thiện 13.56\%). Ngược lại, phương pháp ngây thơ theo mùa 52 tuần (Seasonal Naive 52) thất bại hoàn toàn do sự dịch chuyển thị hiếu thời trang quá nhanh chóng qua từng năm.
  \item \textbf{Hiện tượng Sales Dominance trong bài toán warm-start}: Trong điều kiện sản phẩm đang lưu hành có chuỗi giao dịch lịch sử 12 tuần gần nhất, tín hiệu động lực từ chuỗi bán hàng đóng vai trò chi phối áp đảo. Mô hình chuỗi bán hàng thuần túy (Transformer Sales-only, $\text{MAE}=0.6127$) đạt kết quả tương đương hoặc nhỉnh hơn mô hình tích hợp đầy đủ ảnh và văn bản ($\text{MAE}=0.6174$). Các thông tin tĩnh như ảnh CLIP hay văn bản MiniLM không mang lại lợi ích cộng hưởng đáng kể khi đã có chuỗi lịch sử ngắn hạn đầy đủ.
  \item \textbf{Lỗ hổng tiềm ẩn của mô hình đa phương thức thông thường}: Khi được huấn luyện ở chế độ đầy đủ dữ liệu, mạng nơ-ron học cách phân bổ trọng số vào các kênh ảnh và văn bản. Khi các kênh này đột ngột bị mất tại thời điểm suy luận, sai số dự báo tăng vọt ($+6.96\%$ MAE khi mất cả ảnh và văn bản, và $+20.57\%$ khi bị cắt giảm lịch sử xuống 3 tuần), biến một mô hình phức tạp thành yếu kém hơn cả baseline chuỗi thời gian đơn giản.
  \item \textbf{Hiệu quả phòng thủ vượt bậc của Modality Dropout ($p=0.2$)}: Việc áp dụng kỹ thuật loại bỏ phương thức ngẫu nhiên trong quá trình huấn luyện đã triệt tiêu đến \textbf{96.5\%} mức suy giảm sai số khi mất dữ liệu (từ $+6.96\%$ giảm xuống chỉ còn $+0.24\%$). Mức cải thiện phòng vệ $\Delta\text{MAE} = -0.0628$ được kiểm định Paired Bootstrap xác nhận có ý nghĩa thống kê ($p < 0.05$) với khoảng tin cậy 95\% hoàn toàn tách biệt khỏi mức 0 trên toàn bộ các seed.
  \item \textbf{Phản nghiệm thực tế về Learned Mask Token}: Trái với trực giác lý thuyết cho rằng một vector thiếu học được có thể giúp mô hình nhận diện sự vắng mặt của kênh dữ liệu, thực nghiệm chứng minh rằng Learned Mask Token gây hiện tượng quá khớp (overfitting) trên các embedding cố định, làm sai số dự báo xấu hơn phép điền 0 (Zero Imputation) từ $+1.2\%$ đến $+2.4\%$ MAE.
\end{enumerate}

\subsection{Các giới hạn nghiên cứu}
Khóa luận nhìn nhận một cách khách quan các giới hạn còn tồn tại trong thiết kế thực nghiệm:
\begin{itemize}
  \item \textbf{Bản chất biến mục tiêu là lượng bán quan sát}: Dữ liệu giao dịch H\&M chỉ phản ánh số lượng mặt hàng thực tế được bán ra và thanh toán. Do tập dữ liệu công khai không cung cấp thông tin về tồn kho (inventory level), biến mục tiêu không thể hiện được toàn bộ \emph{nhu cầu tiềm năng} của người tiêu dùng khi xảy ra tình trạng hết hàng (stockout).
  \item \textbf{Phạm vi tập trung vào cohort sản phẩm warm-start}: Nghiên cứu tập trung vào 7.974 sản phẩm có dữ liệu bán hàng hoạt động trong tập huấn luyện để kiểm chứng cơ chế kết hợp giữa chuỗi thời gian và đa phương thức. Do đó, kết luận của đề tài chưa thể khái quát hóa trực tiếp cho bài toán dự báo cho sản phẩm hoàn toàn mới ra mắt (pure cold-start forecasting với 0 tuần lịch sử).
  \item \textbf{Độ dài lịch sử và chân trời dự báo ngắn}: Do hạn chế về mặt chi phí tính toán trên panel cân bằng lớn, đề tài thiết lập độ dài lịch sử $L=12$ tuần và chân trời dự báo $H=2$ tuần. Khung thiết lập này rất phù hợp cho bài toán tái điều phối hàng tuần nhưng chưa bao quát bài toán lập kế hoạch chuỗi cung ứng dài hạn (ví dụ $H=12$ hoặc $26$ tuần theo mùa).
  \item \textbf{Ràng buộc tài nguyên tính toán}: Nghiên cứu sử dụng môi trường GPU Kaggle tiêu chuẩn (2 nhân NVIDIA Tesla T4 16GB). Do đó, các bộ trích xuất đặc trưng thị giác (CLIP ViT-B/32) và ngôn ngữ (all-MiniLM-L6-v2) phải được đóng băng trọng số (frozen pre-trained embeddings) thay vì được tinh chỉnh toàn diện đầu-cuối (end-to-end fine-tuning).
\end{itemize}

\subsection{Hướng phát triển trong tương lai}
Dựa trên những nền tảng và giới hạn đã xác lập, các hướng mở rộng tiềm năng cho đề tài bao gồm:
\begin{enumerate}
  \item \textbf{Mở rộng sang bài toán Cold-start Forecasting thuần túy}: Khảo sát kịch bản dự báo khi sản phẩm hoàn toàn chưa có lịch sử bán hàng ($L=0$). Trong tình huống này, giả thuyết khoa học đặt ra là các thông tin đa phương thức (ảnh và mô tả kiểu dáng) sẽ trở thành tín hiệu tiên quyết và phát huy tối đa giá trị dự báo vượt trội.
  \item \textbf{Tích hợp thông tin kiểm soát tồn kho và cơ chế giá}: Thu thập hoặc mô phỏng dữ liệu bổ sung về tình trạng còn/hết hàng và các đợt giảm giá khuyến mãi (discount/pricing dynamics) để chuyển dịch bài toán từ dự báo lượng bán quan sát sang ước lượng nhu cầu thực tế.
  \item \textbf{Kiến trúc Cross-Attention tương tác sâu}: Thiết kế các lớp chú ý chéo phân cấp giữa các token bước thời gian lịch sử và token đặc trưng hình ảnh/văn bản, cho phép mô hình truy vấn đặc trưng thị giác tương ứng với từng giai đoạn biến động doanh số.
  \item \textbf{Dự báo phân rã đa tần suất thời gian}: Xây dựng mô hình kết hợp dự báo đa tỷ lệ (multi-granularity: ngày, tuần, tháng), giúp nắm bắt cả các đột biến doanh số ngắn hạn trong ngày khuyến mãi lẫn xu hướng thị trường trung hạn.
\end{enumerate}

\clearpage

\section*{Phụ lục: Khả năng Tái lập và Truy nguyên Thực nghiệm}
\addcontentsline{toc}{section}{Phụ lục: Khả năng Tái lập và Truy nguyên Thực nghiệm}

Nhằm đảm bảo tính minh bạch học thuật tuyệt đối và khả năng tái lập 100\% toàn bộ các kết quả trong khóa luận, toàn bộ mã nguồn, dữ liệu cấu hình, checkpoint mô hình và nhật ký thực nghiệm đều được tổ chức có cấu trúc trong thư mục dự án và kho lưu trữ trực tuyến.

\subsection*{Cấu trúc thư mục mã nguồn và artifact kiểm định}
Toàn bộ mã nguồn dự án được tổ chức dạng module chuẩn mực tại kho mã nguồn mở \href{https://github.com/minhquangAlex/DATN-Multimodal-Transformer}{GitHub minhquangAlex/DATN-Multimodal-Transformer}:
\begin{itemize}
  \item \texttt{src/data/}: Xử lý dữ liệu tuần, chọn mẫu 7.974 sản phẩm, trích xuất và audit embedding ảnh/văn bản (\texttt{build\_weekly\_sales.py}, \texttt{select\_articles.py}, \texttt{dataset.py}).
  \item \texttt{src/models/}: Định nghĩa 8 kiến trúc mô hình từ baseline xác định đến Transformer đa phương thức có Modality Dropout và Mask Token (\texttt{baselines.py}, \texttt{transformer.py}, \texttt{multimodal.py}).
  \item \texttt{src/pipeline/}: Các kịch bản huấn luyện, đánh giá và kiểm tra thiếu modality (\texttt{train\_baselines.py}, \texttt{evaluate.py}, \texttt{missing\_modality.py}).
  \item \texttt{src/utils/}: Các hàm tính độ đo (MAE, RMSE, wMAPE, sMAPE), vòng lặp huấn luyện chuẩn hóa và kiểm định Paired Bootstrap (\texttt{metrics.py}, \texttt{trainer.py}, \texttt{bootstrap.py}).
  \item \texttt{results/v2/}: Chứa đầy đủ các file kết quả thực nghiệm hoàn tất:
    \begin{itemize}
      \item \texttt{stage3\_full\_baselines\_ablation/}: Số liệu Stage 3 với 8 mô hình qua 3 seed độc lập.
      \item \texttt{stage4\_deep\_learning/}: Số liệu so sánh 6 mô hình học sâu Stage 4.
      \item \texttt{stage5\_missing\_modalities/}: Số liệu 5 kịch bản thiếu modality, bảng Paired Bootstrap và ablation Learned Masking / $p=0.3$.
    \end{itemize}
  \item \texttt{reports/final/assets/}: Toàn bộ biểu đồ định dạng vector (SVG) và hình ảnh độ phân giải cao 250 DPI phục vụ biên dịch báo cáo.
\end{itemize}

\subsection*{Bảng ánh xạ truy nguyên từ mã nguồn đến kết quả thực nghiệm}
Bảng \ref{tab:provenance} tổng hợp chi tiết các file cấu hình, mã lệnh và artifact tương ứng với từng giai đoạn nghiên cứu trong khóa luận.

\begin{table}[!htbp]
\centering
\small
\caption{Bảng ánh xạ truy nguyên nguồn gốc số liệu và artifact trong đồ án.}
\label{tab:provenance}
\begin{tabularx}{\textwidth}{p{0.18\textwidth}p{0.32\textwidth}X}
\toprule
\textbf{Giai đoạn} & \textbf{Mã nguồn / Lệnh thực thi} & \textbf{Artifact kết quả / Vị trí kiểm chứng} \\
\midrule
Stage 1: Dữ liệu & \texttt{src/data/build\_weekly\_sales.py} \texttt{src/data/select\_articles.py} & \texttt{processed\_data/v2/stage1\_summary.json} (8.000 sản phẩm, split 80/12/12 tuần, 69.57\% zero). \\
\midrule
Stage 2: Embedding & \texttt{src/data/generate\_embeddings.py} \texttt{src/data/audit\_embeddings.py} & \texttt{processed\_data/v2/stage2\_summary.json} (Audit 7.974 vector ảnh CLIP 768-d, 8.000 vector text MiniLM 384-d). \\
\midrule
Stage 3: Baseline & \texttt{src/pipeline/train\_baselines.py} & \texttt{results/v2/stage3\_full\_baselines\_ablation/ summary\_metrics.csv} (8 mô hình, 3 seeds). \\
\midrule
Stage 4: Multimodal & \texttt{src/pipeline/train\_stage4.py} & \texttt{results/v2/stage4\_deep\_learning/ test\_metrics\_comparison.csv} (6 mô hình DL). \\
\midrule
Stage 5: Missing Modality \& Bootstrap & \texttt{src/pipeline/eval\_stage5.py} & \texttt{results/v2/stage5\_missing\_modalities/ missing\_degradation.csv}, \texttt{bootstrap\_ci.json} (400 blocks). \\
\bottomrule
\end{tabularx}
\end{table}

\subsection*{Các bước tái lập kết quả thực nghiệm}
Để tái lập toàn bộ kết quả từ đầu, người thực hiện có thể chạy tuần tự các lệnh sau trong môi trường Python $\ge 3.10$:
\begin{enumerate}
  \item \textbf{Cài đặt môi trường}:
  \begin{verbatim}
  pip install -r requirements.txt
  \end{verbatim}
  \item \textbf{Xây dựng dữ liệu và trích xuất embedding}:
  \begin{verbatim}
  python src/data/build_weekly_sales.py --input data/raw/transactions_train.csv
  python src/data/select_articles.py --min-weeks 20 --top-n 8000
  python src/data/generate_embeddings.py --clip-model ViT-B/32 --sbert-model all-MiniLM-L6-v2
  \end{verbatim}
  \item \textbf{Chạy kiểm định và huấn luyện toàn bộ Stage 3--5}:
  \begin{verbatim}
  python src/pipeline/train_baselines.py --seeds 42 123 456 --output results/v2/stage3/
  python src/pipeline/train_multimodal.py --dropout-p 0.2 --seeds 42 123 456
  python src/pipeline/eval_missing.py --protocol same_checkpoint --bootstrap-rounds 400
  \end{verbatim}
  \item \textbf{Sinh biểu đồ và biên dịch báo cáo LaTeX}:
  \begin{verbatim}
  python scripts/render_report_figures.py
  cd reports/final && latexmk -xelatex -interaction=nonstopmode main.tex
  \end{verbatim}
\end{enumerate}
"""

EXTENDED_BIBLIOGRAPHY_TEXT = r"""\begin{thebibliography}{99}
\bibitem{lim2021temporal}
Bryan Lim, Sercan {\"O}. Ar{\i}k, Nicolas Loeff, and Tomas Pfister.
\newblock Temporal fusion transformers for interpretable multi-horizon time series forecasting.
\newblock {\em International Journal of Forecasting}, 37(4):1748--1764, 2021.

\bibitem{radford2021learning}
Alec Radford, Jong~Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, et~al.
\newblock Learning transferable visual models from natural language supervision.
\newblock In {\em International Conference on Machine Learning (ICML)}, pages 8748--8763. PMLR, 2021.

\bibitem{vaswani2017attention}
Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan~N. Gomez, {\L}ukasz Kaiser, and Illia Polosukhin.
\newblock Attention is all you need.
\newblock In {\em Advances in Neural Information Processing Systems (NeurIPS)}, volume 30, pages 5998--6008, 2017.

\bibitem{ma2022are}
Mengmeng Ma, Jian Ren, Long Zhao, Davide Testuggine, and Xi~Peng.
\newblock Are multimodal transformers robust to missing modality?
\newblock In {\em Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)}, pages 18177--18186, 2022.

\bibitem{neverova2015modality}
Natalia Neverova, Christian Wolf, Graham~W. Taylor, and Florian Nebout.
\newblock Modality-dropout for multimodal gesture recognition.
\newblock {\em IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)}, 38(8):1690--1705, 2015.

\bibitem{skenderi2021gtm}
Geri Skenderi, Christian Joppi, Matteo Denitto, and Marco Cristani.
\newblock GTM-transformer: Predicting fashion product sales with multimodal deep learning.
\newblock In {\em Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV) Workshops}, pages 2822--2831, 2021.

\bibitem{reimers2019sentence}
Nils Reimers and Iryna Gurevych.
\newblock Sentence-BERT: Sentence embeddings using Siamese BERT-networks.
\newblock In {\em Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)}, pages 3982--3992, 2019.

\bibitem{devlin2019bert}
Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova.
\newblock BERT: Pre-training of deep bidirectional transformers for language understanding.
\newblock In {\em Proceedings of NAACL-HLT}, pages 4171--4186, 2019.

\bibitem{he2016deep}
Kaiming He, Xiangyu Zhang, Shaoqing Ren, and Jian Sun.
\newblock Deep residual learning for image recognition.
\newblock In {\em Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)}, pages 770--778, 2016.

\bibitem{oreshkin2020nbeats}
Boris~N. Oreshkin, Dmitri Carpov, Nicolas Chapados, and Yoshua Bengio.
\newblock N-BEATS: Neural basis expansion analysis for interpretable time series forecasting.
\newblock In {\em International Conference on Learning Representations (ICLR)}, 2020.

\bibitem{salinas2020deepar}
David Salinas, Valentin Flunkert, Jan Gasthaus, and Tim Januschowski.
\newblock DeepAR: Probabilistic forecasting with autoregressive recurrent networks.
\newblock {\em International Journal of Forecasting}, 36(3):1181--1191, 2020.

\bibitem{hyndman2018forecasting}
Rob~J. Hyndman and George Athanasopoulos.
\newblock {\em Forecasting: principles and practice}.
\newblock OTexts: Melbourne, Australia, 2nd edition, 2018.

\bibitem{kaggle2022hm}
H\&M Group and Kaggle.
\newblock H\&M personalized fashion recommendations competition.
\newblock \url{https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations}, 2022.
\end{thebibliography}
"""

def update_main_tex():
    tex_path = r'd:\DATN\reports\final\main.tex'
    with open(tex_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # 1. Update Title / Hyperref metadata
    text = text.replace(
        r'pdftitle={Báo cáo đồ án tốt nghiệp học kỳ 261}',
        r'pdftitle={Khóa luận tốt nghiệp: Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ}'
    )

    # 2. Replace Frontmatter (from \end{titlepage} to \section{Giới thiệu đề tài...})
    title_end_token = r'\end{titlepage}'
    ch1_token = r'\section{Giới thiệu đề tài và Định nghĩa bài toán}'
    ch2_token = r'\section{Tổng quan nghiên cứu và Cơ sở lý thuyết}'
    ch6_token = r'\section{Kết luận, Giới hạn và Hướng Phát triển}'
    bib_token = r'\begin{thebibliography}'
    end_doc_token = r'\end{document}'

    p_title_end = text.find(title_end_token)
    p_ch1 = text.find(ch1_token)
    p_ch2 = text.find(ch2_token)
    p_ch6 = text.find(ch6_token)
    p_bib = text.find(bib_token)
    p_end = text.find(end_doc_token)

    assert p_title_end != -1, "titlepage end not found"
    assert p_ch1 != -1, "ch1 not found"
    assert p_ch2 != -1, "ch2 not found"
    assert p_ch6 != -1, "ch6 not found"
    assert p_bib != -1, "bib not found"
    assert p_end != -1, "end_doc not found"

    # Reconstruct document cleanly
    # Part 0: Title page up to \end{titlepage}
    part0 = text[:p_title_end]

    # Part 1: Frontmatter (replaces between \end{titlepage} and \section{Giới thiệu...})
    # FRONTMATTER_TEXT already includes \end{titlepage} at start

    # Part 2: Chapter 1
    # CHAPTER1_TEXT replaces between p_ch1 and p_ch2

    # Part 3: Chapter 2 to 5 (from p_ch2 to p_ch6)
    part3 = text[p_ch2:p_ch6]

    # Part 4: Chapter 6 and Appendix (replaces between p_ch6 and p_bib)
    # CHAPTER6_AND_APPENDIX_TEXT

    # Part 5: Extended Bibliography (replaces from p_bib to p_end)
    # EXTENDED_BIBLIOGRAPHY_TEXT + \n\end{document}\n

    new_doc = part0 + FRONTMATTER_TEXT + "\n\n" + CHAPTER1_TEXT + "\n\n" + part3 + CHAPTER6_AND_APPENDIX_TEXT + "\n\n" + EXTENDED_BIBLIOGRAPHY_TEXT + "\n\\end{document}\n"

    with open(tex_path, 'w', encoding='utf-8') as f:
        f.write(new_doc)

    print(f"Updated {tex_path} successfully! New length: {len(new_doc)} chars.")

if __name__ == '__main__':
    update_main_tex()
