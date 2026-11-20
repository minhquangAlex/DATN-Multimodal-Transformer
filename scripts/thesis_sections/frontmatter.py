# -*- coding: utf-8 -*-

FRONTMATTER = r"""\documentclass[12pt,a4paper,oneside]{article}

\usepackage{fontspec}
\setmainfont{Times New Roman}
\usepackage[vietnamese]{babel}
\usepackage[a4paper,left=2.7cm,right=2.2cm,top=2.1cm,bottom=2.0cm,headheight=16pt]{geometry}
\usepackage{graphicx}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{array}
\usepackage{float}
\usepackage{caption}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{calc,positioning,arrows.meta}
\usepackage{lastpage}
\usepackage{hyperref}
\usepackage{tabularx}

\definecolor{hcmutblue}{HTML}{003DA5}
\hypersetup{
  colorlinks=true,
  linkcolor=black,
  urlcolor=hcmutblue,
  pdftitle={Khóa luận tốt nghiệp: Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ},
  pdfauthor={Nguyễn Vũ Quang Minh}
}
\renewcommand{\contentsname}{Mục lục}
\setlength{\parskip}{0.38em}
\setlength{\parindent}{1.3em}
\setlength{\tabcolsep}{4.5pt}
\emergencystretch=2.5em
\renewcommand{\arraystretch}{1.22}

\setlist[itemize]{leftmargin=1.6em,itemsep=0.2em,topsep=0.25em}
\setlist[enumerate]{leftmargin=1.8em,itemsep=0.2em,topsep=0.25em}
\captionsetup{font=small,labelfont=bf,skip=4pt}
\setlength{\textfloatsep}{12pt plus 2pt minus 2pt}
\setlength{\intextsep}{9pt plus 2pt minus 2pt}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{Khóa luận tốt nghiệp Đại học}
\fancyhead[R]{HK 261 | 2026--2027}
\fancyfoot[L]{\small HK261-DATN-021}
\fancyfoot[R]{\small Trang \thepage/\pageref{LastPage}}
\renewcommand{\headrulewidth}{0.35pt}
\renewcommand{\footrulewidth}{0.35pt}

\begin{document}

% ==================== TRANG BÌA CHÍNH THỨC ====================
\begin{titlepage}
\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay]
  \draw[line width=3.2pt]
    ($(current page.north west)+(0.40in,-0.42in)$)
    rectangle
    ($(current page.south east)+(-0.40in,0.42in)$);
  \draw[line width=1.1pt]
    ($(current page.north west)+(0.46in,-0.48in)$)
    rectangle
    ($(current page.south east)+(-0.46in,0.48in)$);
\end{tikzpicture}

\centering
\vspace*{0.72cm}
{\large\bfseries ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH\par}
\vspace{0.12cm}
{\large\bfseries TRƯỜNG ĐẠI HỌC BÁCH KHOA\par}
\vspace{0.12cm}
{\large\bfseries KHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH\par}
\vspace{0.28cm}
{\normalsize HK261-DATN-021\par}
\vspace{0.30cm}
\includegraphics[width=2.55cm]{assets/hcmut-logo.png}\par
\vspace{0.22cm}
{\Large\bfseries KHÓA LUẬN TỐT NGHIỆP \par}
\vspace{0.08cm}
{\LARGE\bfseries ĐỒ ÁN TỐT NGHIỆP\par}
\vspace{0.08cm}
{\large\bfseries HỌC KỲ 261 -- NĂM HỌC 2026--2027\par}
\vspace{0.30cm}
\rule{0.83\textwidth}{0.45pt}\par
\vspace{0.24cm}
{\Large\bfseries\color{hcmutblue}
Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ\\
trong Điều kiện Một số Phương thức Dữ liệu bị Thiếu\par}
\vspace{0.20cm}
{\normalsize\bfseries\color{black}
(Multimodal Transformer for Retail Demand Forecasting under Missing Modalities)\par}
\vspace{0.24cm}
\rule{0.83\textwidth}{0.45pt}\par
\vspace{0.40cm}
{\large\bfseries NGÀNH: KHOA HỌC MÁY TÍNH\par}
\vspace{0.42cm}
\begin{tabular}{>{\centering\arraybackslash}p{0.82\textwidth}}
  \textbf{GIẢNG VIÊN HƯỚNG DẪN}\\[0.10cm]
  TS. TRƯƠNG VĨNH LÂN (004343)\\[0.40cm]
  \textbf{SINH VIÊN THỰC HIỆN}\\[0.10cm]
  NGUYỄN VŨ QUANG MINH (2212071)
\end{tabular}

\vfill
{\large TP. HỒ CHÍ MINH, THÁNG 10 NĂM 2026\par}
\vspace{0.65cm}
\end{titlepage}

% ==================== PHẦN MỞ ĐẦU (ROMAN) ====================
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
Tôi xin cam đoan rằng khóa luận tốt nghiệp với đề tài \textbf{"Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ trong Điều kiện Một số Phương thức Dữ liệu bị Thiếu"} là công trình nghiên cứu khoa học độc lập, nghiêm túc do chính tôi thực hiện dưới sự hướng dẫn trực tiếp của TS. Trương Vĩnh Lân tại Bộ môn Khoa học Máy tính, Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa -- ĐHQG-HCM.

Mọi số liệu thực nghiệm, kết quả đo đạc độ chính xác, biểu đồ và mã nguồn trong khóa luận này đều được trích xuất hoàn toàn trung thực từ các đợt chạy huấn luyện hoàn tất, được lưu vết chặt chẽ trong hệ thống artifact kiểm định của đề tài và có khả năng tái lập 100\%. Các dữ liệu tham khảo, lý thuyết nền tảng và kết quả đối sánh từ các công trình khoa học của các tác giả khác đều được trích dẫn nguồn gốc xuất xứ một cách minh bạch theo đúng chuẩn mực đạo đức nghiên cứu học thuật. Tôi xin hoàn toàn chịu trách nhiệm trước Nhà trường và Hội đồng đánh giá về tính trung thực của toàn bộ công trình này.

\vspace{1.5cm}
\begin{flushright}
  \textit{TP. Hồ Chí Minh, ngày 28 tháng 10 năm 2026}\\
  \textbf{Sinh viên thực hiện}\\[1.6cm]
  \textbf{Nguyễn Vũ Quang Minh}\\
  MSSV: 2212071
\end{flushright}

\clearpage

\section*{Lời cảm ơn}
\addcontentsline{toc}{section}{Lời cảm ơn}
Để hoàn thành khóa luận tốt nghiệp này và khép lại chặng đường học tập đại học tại Trường Đại học Bách Khoa -- ĐHQG-HCM, tôi đã nhận được sự dạy dỗ tận tình, sự chỉ dẫn sâu sát, cùng với sự hỗ trợ và động viên to lớn từ quý Thầy Cô, gia đình và bạn bè.

Trước hết, tôi xin bày tỏ lòng biết ơn sâu sắc và chân thành nhất đến \textbf{TS. Trương Vĩnh Lân}, giảng viên hướng dẫn của tôi. Thầy đã luôn định hướng tư duy nghiên cứu khoa học chuẩn mực, rèn luyện cho tôi phương pháp luận thực nghiệm nghiêm cẩn, tận tâm góp ý từng thiết kế giao thức kiểm định và phân tích thống kê. Thầy đã dạy cho tôi nguyên tắc cốt lõi trong nghiên cứu: luôn tôn trọng sự thật dữ liệu, minh bạch các giới hạn khách quan và không bao giờ biến kết quả âm thành tuyên bố ưu thế chủ quan.

Tôi xin chân thành cảm ơn quý Thầy Cô tại Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa -- ĐHQG-HCM, những người đã truyền dạy cho tôi nền tảng tri thức học thuật vững vàng về khoa học máy tính, học máy và phương pháp nghiên cứu trong suốt 4 năm học vừa qua.

Tôi cũng xin gửi lời cảm ơn đến bạn bè tại Bộ môn Khoa học Máy tính đã luôn đồng hành, chia sẻ tài liệu và thảo luận tích cực trong quá trình triển khai thực nghiệm.

Cuối cùng, tôi xin gửi lời tri ân sâu sắc nhất đến cha mẹ và gia đình thân yêu, những người đã luôn là điểm tựa tinh thần vững chắc, hy sinh thầm lặng và tạo mọi điều kiện tốt nhất để tôi hoàn thành trọn vẹn khóa luận tốt nghiệp này.

\vspace{1.5cm}
\begin{flushright}
  \textit{Sinh viên: Nguyễn Vũ Quang Minh}
\end{flushright}

\clearpage

\section*{Tóm tắt khóa luận}
\addcontentsline{toc}{section}{Tóm tắt khóa luận}
Dự báo nhu cầu bán lẻ thời trang là một bài toán vận hành chiến lược nhưng đầy thách thức do chuỗi giao dịch có tính chất thưa thớt cao (zero-inflated sales), phân phối đuôi dài, vòng đời sản phẩm ngắn và chịu sự chi phối mạnh mẽ của thị hiếu tiêu dùng thay đổi nhanh. Sự phát triển vượt bậc của các mô hình nền tảng thị giác và ngôn ngữ (như CLIP và Sentence-BERT) đã mở ra triển vọng tích hợp hình ảnh kiểu dáng và văn bản mô tả thuộc tính cùng với chuỗi giao dịch lịch sử. Tuy nhiên, trong môi trường sản xuất thực tế, hệ thống bán lẻ thường xuyên đối mặt với sự cố khuyết thiếu phương thức dữ liệu (missing modalities), ví dụ: ảnh sản phẩm chưa kịp tải lên danh mục, bản mô tả chi tiết bị trống hoặc chuỗi lịch sử bán hàng bị ngắt quãng do gián đoạn hệ thống.

Khóa luận này nghiên cứu, thiết kế và đánh giá kiến trúc \textbf{Multimodal Transformer} phục vụ dự báo bán lẻ thời trang đa bước trực tiếp ($H=2$ tuần) từ chuỗi lịch sử ngắn ($L=12$ tuần), đồng thời phân tích cơ chế thích ứng khi một hoặc nhiều phương thức dữ liệu bị khuyết thiếu tại thời điểm suy luận. Nghiên cứu sử dụng tập dữ liệu giao dịch thực tế quy mô 104 tuần từ tập đoàn thời trang quốc tế H\&M trên cohort kiểm định cân bằng gồm 7.974 sản phẩm có giao dịch thường xuyên (warm-start). Nghiên cứu áp dụng quy trình phân chia thời gian nghiêm ngặt (strict temporal split 80 tuần train / 12 tuần validation / 12 tuần test) và giao thức kiểm thử rolling origin 11 mốc liên tiếp (tổng cộng 175.428 mẫu dự báo), hoàn toàn ngăn ngừa rò rỉ dữ liệu tương lai.

Hệ thống thực nghiệm đối sánh trên 10 mô hình (4 baseline xác định và 6 mô hình học sâu Stage 4) mang lại ba phát hiện khoa học mang tính bản chất ở bài toán warm-start, cùng một khảo sát bổ sung cho sản phẩm mới ra mắt (cold-start):
\begin{enumerate}
  \item \textbf{Hiện tượng Sales Dominance trong dự báo warm-start}: Mô hình chuỗi bán hàng thuần túy (Transformer Sales-only) đạt hiệu năng xuất sắc ($\text{MAE}=0.9249\pm0.0172$), trong khi mô hình kết hợp đầy đủ ảnh và văn bản ($\text{MAE}=0.9270\pm0.0142$) không mang lại lợi thế vượt trội. Đối với các sản phẩm đang lưu hành, động lực bán hàng 12 tuần gần nhất đã thâu tóm phần lớn tín hiệu dự báo ngắn hạn, lấn át thông tin tĩnh của ảnh và văn bản.
  \item \textbf{Lỗ hổng khi thiếu dữ liệu và Giải pháp Modality Dropout}: Khi không được điều chuẩn, mô hình đa phương thức bị suy giảm nghiêm trọng khi mất đồng thời ảnh và văn bản ($\text{MAE}$ tăng vọt $+6.96\%$). Việc áp dụng kỹ thuật huấn luyện \textbf{Modality Dropout} với xác suất $p=0.2$ giúp giảm \textbf{96.5\%} mức suy giảm sai số tương đối (sai số chỉ còn tăng nhẹ $+0.24\%$, $\text{MAE}=0.9288\pm0.0066$). Phân tích thăm dò bằng Paired Bootstrap ($B=400$, CI 95\% tính riêng từng seed) cho thấy khoảng tin cậy loại trừ số 0 ở hai trong ba seed trong kịch bản thiếu cả ảnh và văn bản.
  \item \textbf{Learned Mask Token không cải thiện so với phép điền 0}: Trái với kỳ vọng rằng vector thiếu học được có thể báo hiệu phương thức vắng mặt, trong thí nghiệm này Learned Mask Token cho MAE cao hơn phép điền 0 (Zero Imputation) khoảng $+1.0\%$ đến $+2.4\%$ ở các kịch bản đủ dữ liệu và thiếu ảnh hoặc văn bản (kịch bản cắt lịch sử 6 tuần: $-0.24\%$); ngoại lệ là kịch bản còn 3 tuần lịch sử, nơi Learned Mask thấp hơn rõ ($0.9886$ so với $1.0914$). Đây là kết quả thăm dò, chưa kiểm chứng nguyên nhân.
  \item \textbf{Khảo sát bổ sung cho sản phẩm mới ra mắt (cold-start)}: Trên cohort chia theo tuần ra mắt, với tập test được đọc đúng một lần, bổ sung metadata giảm MAE log1p $0.053$ so với mô hình chỉ dùng chuỗi bán hàng (5/5 seed); khi mất metadata, mô hình huấn luyện với Dropout theo nhóm vẫn thấp hơn mô hình chỉ dùng chuỗi bán hàng $0.041$ (5/5 seed). Ảnh và văn bản không thêm lợi ích khi đã có metadata, và mô hình không thắng ổn định GBM dùng lịch sử và metadata.
\end{enumerate}
Khóa luận cung cấp một chuẩn đối sánh (benchmark) khoa học tin cậy, minh bạch và đóng góp các hướng dẫn thực hành quan trọng cho việc triển khai mô hình học đa phương thức bền vững trong ngành bán lẻ.

\vspace{0.6cm}
\noindent\textbf{Từ khóa:} Dự báo nhu cầu bán lẻ, Transformer chuỗi thời gian, Học đa phương thức, Thiếu modality (Missing Modalities), Modality Dropout, Zero Imputation, Cold-start.

\clearpage

\section*{Abstract}
\addcontentsline{toc}{section}{Abstract}
Fashion retail demand forecasting is a fundamental yet arduous operational task characterized by high demand sparsity (zero-inflated), heavy-tailed volume distributions, short product lifecycles, and rapid fashion turnover. The recent breakthroughs in foundational vision and language models (e.g., CLIP, Sentence-BERT) present compelling opportunities to fuse rich static modalities (product imagery and textual descriptions) with dynamic historical transactional series. Nevertheless, in production environments, forecasting systems frequently confront the challenge of missing modalities, such as unavailable catalog images, unpopulated attribute text, or truncated sales records.

This thesis formulates, implements, and empirically validates a \textbf{Multimodal Transformer} architecture for multi-horizon ($H=2$ weeks) retail demand forecasting from short historical sales sequences ($L=12$ weeks), systematically dissecting resilience strategies against partial or severe modality dropouts at inference time. The experimental benchmark is constructed upon a real-world 104-week transaction dataset from the H\&M Group over a matched cohort of 7,974 active fashion articles (warm-start). The benchmark adheres strictly to a leakage-free temporal split (80 weeks train / 12 weeks validation / 12 weeks test) evaluated across 11 rolling origins, amounting to 175,428 out-of-sample forecast instances.

Extensive empirical evaluations across 8 distinct models and 5 missing modality scenarios yield three pivotal scientific insights:
\begin{enumerate}
  \item \textbf{Sales Dominance in Short-Horizon Warm-Start Forecasting}: Pure sales sequence modeling (Transformer Sales-only) establishes a highly competitive baseline ($\text{MAE}=0.9249\pm0.0172$), outperforming the full multimodal fusion variant ($\text{MAE}=0.9270\pm0.0142$). For active products, recent sales momentum exerts overwhelmingly dominant predictive utility, rendering static visual and textual priors largely redundant for short-term prediction.
  \item \textbf{Vulnerability to Missing Modalities and Modality Dropout Defense}: Standard multimodal models suffer severe performance degradation when visual and textual features are abruptly absent ($\text{MAE}$ surges by $+6.96\%$). Regularizing the network with stochastic \textbf{Modality Dropout} ($p=0.2$) during training reduces the vulnerability, attenuating \textbf{96.5\%} of the relative performance degradation (restricting $\text{MAE}$ deterioration to $+0.24\%$, $\text{MAE}=0.9288\pm0.0066$). An exploratory paired bootstrap ($B=400$, 95\% CI computed per seed) shows confidence intervals excluding zero in two of the three seeds for the missing image-and-text scenario.
  \item \textbf{Learnable Mask Tokens Do Not Improve on Zero Imputation}: Contrary to the expectation that learnable mask tokens help networks flag absent modalities, in our experiments learnable tokens yield about $+1.0\%$ to $+2.4\%$ higher MAE than zero imputation in the full-input and missing image or text scenarios ($-0.24\%$ when history is truncated to six weeks); the exception is the three-week history scenario, where the learnable token is clearly lower ($0.9886$ versus $1.0914$). This is exploratory evidence and the cause was not tested.
\end{enumerate}
This thesis provides an empirically sound, reproducible, and transparent benchmark, offering practical architectural guidelines for robust multimodal learning in commercial forecasting systems.

\vspace{0.6cm}
\noindent\textbf{Keywords:} Retail Demand Forecasting, Temporal Transformer, Multimodal Learning, Missing Modalities, Modality Dropout, Zero Imputation, Empirical Rigor.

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
