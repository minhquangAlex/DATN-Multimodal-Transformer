# -*- coding: utf-8 -*-

FRONTMATTER = r"""\documentclass[10pt,a4paper,oneside]{article}

\usepackage{fontspec}
\setmainfont{Latin Modern Roman}
\setmonofont{TeX Gyre Cursor}[Scale=MatchLowercase]
\newfontfamily\headerfont{TeX Gyre Cursor}
\usepackage[vietnamese]{babel}
\usepackage[a4paper,left=2.5cm,right=2.5cm,top=3cm,bottom=2cm,headheight=34pt,headsep=18pt,footskip=40pt]{geometry}
\usepackage{graphicx}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{array}
\usepackage{float}
\usepackage{algorithm}
\floatname{algorithm}{Thuật toán}
\setlength{\emergencystretch}{3em}
\tolerance=2000
\AtBeginDocument{\expandafter\def\expandafter\UrlBreaks\expandafter{\UrlBreaks\do\-}}
\usepackage{caption}
\usepackage{enumitem}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage{tikz}
\usetikzlibrary{calc,positioning,arrows.meta}
\usepackage{lastpage}
\usepackage{hyperref}
\usepackage{tabularx}
\usepackage{etoolbox}

\definecolor{hcmutblue}{HTML}{003DA5}
\definecolor{coverframe}{HTML}{000080}
\newcommand{\maDoAn}{CO4337}
\hypersetup{
  colorlinks=true,
  linkcolor=black,
  urlcolor=hcmutblue,
  pdftitle={Đồ án tốt nghiệp: Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ},
  pdfauthor={Nguyễn Vũ Quang Minh}
}
\addto\captionsvietnamese{%
  \renewcommand{\contentsname}{Mục lục}%
  \renewcommand{\listfigurename}{Danh sách hình vẽ}%
  \renewcommand{\listtablename}{Danh sách bảng}%
}
\linespread{1.5}
\setlength{\parskip}{0pt}
\setlength{\parindent}{1cm}
\setlength{\tabcolsep}{4.5pt}
\renewcommand{\arraystretch}{1.22}
% Bảng và mã nguồn dùng giãn dòng hẹp hơn phần chữ thường.
\AtBeginEnvironment{table}{\linespread{1.1}\selectfont}
\AtBeginEnvironment{verbatim}{\linespread{1}\selectfont}

\setlist[itemize]{leftmargin=2.4em,itemsep=0.5em,topsep=0.5em}
\setlist[enumerate]{leftmargin=2.6em,itemsep=0.5em,topsep=0.5em}
\captionsetup{skip=6pt}
\setlength{\textfloatsep}{12pt plus 2pt minus 2pt}
\setlength{\intextsep}{9pt plus 2pt minus 2pt}

% ---- Đánh số và tiêu đề: chương I, II, ...; mục 1, 2; tiểu mục 2.1 ----
\makeatletter
\renewcommand{\thesection}{\Roman{section}}
\renewcommand{\thesubsection}{\arabic{subsection}}
\renewcommand{\thesubsubsection}{\arabic{subsection}.\arabic{subsubsection}}
\renewcommand{\section}{\clearpage\@startsection{section}{1}{\z@}%
  {0pt}{3ex plus .2ex}{\normalfont\Large\bfseries}}
\renewcommand{\subsection}{\@startsection{subsection}{2}{\z@}%
  {-3.25ex plus -1ex minus -.2ex}{1.5ex plus .2ex}{\normalfont\normalsize\bfseries}}
\renewcommand{\subsubsection}{\@startsection{subsubsection}{3}{\z@}%
  {-3.25ex plus -1ex minus -.2ex}{1.5ex plus .2ex}{\normalfont\normalsize\bfseries}}
\renewcommand*{\l@section}[2]{%
  \addpenalty{\@secpenalty}\addvspace{0.8em}%
  \begingroup\parindent\z@\rightskip\@pnumwidth\parfillskip-\@pnumwidth
  \leavevmode\bfseries\advance\leftskip 3.2em\hskip-\leftskip
  \def\numberline##1{\hb@xt@3.2em{##1\hfil}}#1\nobreak\hfil
  \nobreak\hb@xt@\@pnumwidth{\hss #2}\par\endgroup}
\renewcommand*{\l@subsection}{\@dottedtocline{2}{1.2em}{2.2em}}
\renewcommand*{\l@subsubsection}{\@dottedtocline{3}{3.4em}{2.8em}}
\renewcommand*{\l@figure}{\@dottedtocline{1}{1.2em}{2.2em}}
\let\l@table\l@figure
\renewcommand{\@pnumwidth}{2.2em}
\newcommand{\inmucluc}{\@starttoc{toc}}
\newcommand{\indanhsachhinh}{\@starttoc{lof}}
\newcommand{\indanhsachbang}{\@starttoc{lot}}
\makeatother
% Tiêu đề lớn căn giữa cho các trang mở đầu.
\newcommand{\fronttitle}[1]{\clearpage\phantomsection
  \begin{center}\huge\bfseries #1\end{center}\vspace{0.4cm}}

% ---- Đầu trang và chân trang ----
\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{%
  \hspace*{2mm}\raisebox{-0.55\height}{\includegraphics[height=0.82cm]{assets/hcmut-logo.png}}%
  \hspace{3.5mm}\raisebox{-0.5\height}{\headerfont\bfseries\linespread{1}\fontsize{10}{13}\selectfont
  \begin{tabular}{@{}l@{}}
  TRƯỜNG ĐẠI HỌC BÁCH KHOA - ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH\\
  KHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH
  \end{tabular}}}
\fancyfoot[L]{\headerfont\scriptsize Đồ án tốt nghiệp (\maDoAn)}
\fancyfoot[R]{\headerfont\scriptsize Trang \thepage/\pageref{LastPage}}
\renewcommand{\headrulewidth}{0.35pt}
\renewcommand{\footrulewidth}{0.35pt}

\begin{document}

% ==================== TRANG BÌA ====================
\thispagestyle{empty}
\begin{tikzpicture}[remember picture,overlay,x=1bp,y=-1bp,shift={(current page.north west)},
    every node/.style={inner sep=0pt,anchor=center,align=center}]
  % khung viền
  \draw[coverframe,line width=5pt] (17,17) rectangle (578,825);
  \draw[line width=0.8pt] (12,12) rectangle (583,830);
  \foreach \x/\y in {12/12,571/12,12/818,571/818}{\draw[line width=0.8pt] (\x,\y) rectangle ++(12,12);}
  \foreach \x/\y in {12/12,567/12,12/814,567/814}{\draw[line width=0.5pt] (\x,\y) rectangle ++(16,16);}

  \node at (297.6,138) {\bfseries ĐẠI HỌC QUỐC GIA THÀNH PHỐ HỒ CHÍ MINH\\
    \bfseries TRƯỜNG ĐẠI HỌC BÁCH KHOA\\
    \bfseries KHOA KHOA HỌC VÀ KỸ THUẬT MÁY TÍNH};
  \node at (297.6,283) {\includegraphics[width=128bp]{assets/hcmut-logo.png}};
  \node at (297.6,415) {\large\bfseries ĐỒ ÁN TỐT NGHIỆP (\maDoAn)};
  \draw[line width=0.4pt] (71,434) -- (524,434);
  \node at (297.6,478) {\large\bfseries TRANSFORMER ĐA PHƯƠNG THỨC\\
    \large\bfseries CHO DỰ BÁO NHU CẦU BÁN LẺ TRONG ĐIỀU KIỆN\\
    \large\bfseries MỘT SỐ PHƯƠNG THỨC DỮ LIỆU BỊ THIẾU};
  \draw[line width=0.4pt] (71,522) -- (524,522);
  \node[anchor=north] at (297.6,552) {\begin{tabular}{@{}r@{\hspace{12pt}}l@{}}
    CBHD: & \bfseries TS. Trương Vĩnh Lân\\[6pt]
    SVTH: & \bfseries Nguyễn Vũ Quang Minh - 2212071\\[18pt]
    Hội đồng: & \bfseries 1L Khoa học Máy tính\\
    Chủ tịch: & \bfseries TS. Lê Thành Sách\\
    Thư ký: & \bfseries TS. Trần Tuấn Anh\\
    Ủy viên: & \bfseries TS. Vũ Trung Hiếu\\
    Phản biện: & \bfseries ThS. Nguyễn Tuấn Khôi
  \end{tabular}};
  \node at (297.6,784) {\bfseries Thành phố Hồ Chí Minh - 12/2026};
\end{tikzpicture}
\null
\clearpage

% ==================== PHẦN MỞ ĐẦU ====================
\fronttitle{LỜI CAM ĐOAN}
\addcontentsline{toc}{section}{Lời cam đoan}
Tôi xin cam đoan rằng đồ án tốt nghiệp với đề tài \textbf{"Transformer Đa phương thức cho Dự báo Nhu cầu Bán lẻ trong Điều kiện Một số Phương thức Dữ liệu bị Thiếu"} là công trình nghiên cứu khoa học độc lập, nghiêm túc do chính tôi thực hiện dưới sự hướng dẫn trực tiếp của TS. Trương Vĩnh Lân tại Bộ môn Khoa học Máy tính, Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa -- ĐHQG-HCM.

Mọi số liệu thực nghiệm, kết quả đo đạc độ chính xác, biểu đồ và mã nguồn trong đồ án này đều được trích xuất hoàn toàn trung thực từ các đợt chạy huấn luyện hoàn tất, được lưu vết chặt chẽ trong hệ thống artifact kiểm định của đề tài. Các dữ liệu tham khảo, lý thuyết nền tảng và kết quả đối sánh từ các công trình khoa học của các tác giả khác đều được trích dẫn nguồn gốc xuất xứ một cách minh bạch theo đúng chuẩn mực đạo đức nghiên cứu học thuật. Tôi xin hoàn toàn chịu trách nhiệm trước Nhà trường và Hội đồng đánh giá về tính trung thực của toàn bộ công trình này.

\vspace{1.5cm}
\begin{flushright}
  \textit{TP. Hồ Chí Minh, ngày 08 tháng 12 năm 2026}\\
  \textbf{Sinh viên thực hiện}\\[1.6cm]
  \textbf{Nguyễn Vũ Quang Minh}\\
  MSSV: 2212071
\end{flushright}

\fronttitle{LỜI CẢM ƠN}
\addcontentsline{toc}{section}{Lời cảm ơn}
Để hoàn thành đồ án tốt nghiệp này và khép lại chặng đường học tập đại học tại Trường Đại học Bách Khoa -- ĐHQG-HCM, tôi đã nhận được sự dạy dỗ tận tình, sự chỉ dẫn sâu sát, cùng với sự hỗ trợ và động viên to lớn từ quý Thầy Cô, gia đình và bạn bè.

Trước hết, tôi xin bày tỏ lòng biết ơn sâu sắc và chân thành nhất đến \textbf{TS. Trương Vĩnh Lân}, giảng viên hướng dẫn của tôi. Thầy đã luôn định hướng tư duy nghiên cứu khoa học chuẩn mực, rèn luyện cho tôi phương pháp luận thực nghiệm nghiêm cẩn, tận tâm góp ý từng thiết kế giao thức kiểm định và phân tích thống kê. Thầy đã dạy cho tôi nguyên tắc cốt lõi trong nghiên cứu: luôn tôn trọng sự thật dữ liệu, minh bạch các giới hạn khách quan và không bao giờ biến kết quả âm thành tuyên bố ưu thế chủ quan.

Tôi xin chân thành cảm ơn quý Thầy Cô tại Khoa Khoa học và Kỹ thuật Máy tính, Trường Đại học Bách Khoa -- ĐHQG-HCM, những người đã truyền dạy cho tôi nền tảng tri thức học thuật vững vàng về khoa học máy tính, học máy và phương pháp nghiên cứu trong suốt 4 năm học vừa qua.

Tôi cũng xin gửi lời cảm ơn đến bạn bè tại Bộ môn Khoa học Máy tính đã luôn đồng hành, chia sẻ tài liệu và thảo luận tích cực trong quá trình triển khai thực nghiệm.

Cuối cùng, tôi xin gửi lời tri ân sâu sắc nhất đến cha mẹ và gia đình thân yêu, những người đã luôn là điểm tựa tinh thần vững chắc, hy sinh thầm lặng và tạo mọi điều kiện tốt nhất để tôi hoàn thành trọn vẹn đồ án tốt nghiệp này.

\vspace{1.5cm}
\begin{flushright}
  \textit{Sinh viên: Nguyễn Vũ Quang Minh}
\end{flushright}

\fronttitle{TÓM TẮT ĐỒ ÁN}
\addcontentsline{toc}{section}{Tóm tắt đồ án}
Dự báo nhu cầu bán lẻ thời trang là một bài toán vận hành chiến lược nhưng đầy thách thức do chuỗi giao dịch có tính chất thưa thớt cao (zero-inflated sales), phân phối đuôi dài, vòng đời sản phẩm ngắn và chịu sự chi phối mạnh mẽ của thị hiếu tiêu dùng thay đổi nhanh. Sự phát triển vượt bậc của các mô hình nền tảng thị giác và ngôn ngữ (như CLIP và Sentence-BERT) đã mở ra triển vọng tích hợp hình ảnh kiểu dáng và văn bản mô tả thuộc tính cùng với chuỗi giao dịch lịch sử. Tuy nhiên, trong môi trường sản xuất thực tế, hệ thống bán lẻ thường xuyên đối mặt với sự cố khuyết thiếu phương thức dữ liệu (missing modalities), ví dụ: ảnh sản phẩm chưa kịp tải lên danh mục, bản mô tả chi tiết bị trống hoặc chuỗi lịch sử bán hàng bị ngắt quãng do gián đoạn hệ thống.

Đồ án này nghiên cứu, thiết kế và đánh giá kiến trúc \textbf{Multimodal Transformer} phục vụ dự báo bán lẻ thời trang đa bước trực tiếp ($H=2$ tuần) từ chuỗi lịch sử ngắn ($L=12$ tuần), đồng thời phân tích cơ chế thích ứng khi một hoặc nhiều phương thức dữ liệu bị khuyết thiếu tại thời điểm suy luận. Nghiên cứu sử dụng tập dữ liệu giao dịch thực tế quy mô 104 tuần từ tập đoàn thời trang quốc tế H\&M trên cohort kiểm định cân bằng gồm 7\,974 sản phẩm đã có lịch sử giao dịch trong giai đoạn huấn luyện (warm-start). Nghiên cứu áp dụng quy trình phân chia thời gian nghiêm ngặt (strict temporal split 80 tuần train / 12 tuần validation / 12 tuần test) và giao thức kiểm thử rolling origin 11 mốc liên tiếp (tổng cộng 175\,428 mẫu dự báo), hoàn toàn ngăn ngừa rò rỉ dữ liệu tương lai.

Hệ thống thực nghiệm đối sánh trên 10 mô hình (4 baseline xác định và 6 mô hình học sâu Stage 4) mang lại ba phát hiện khoa học mang tính bản chất ở bài toán warm-start, cùng một khảo sát bổ sung cho sản phẩm mới ra mắt (cold-start):
\begin{enumerate}
  \item \textbf{Hiện tượng Sales Dominance trong dự báo warm-start}: Mô hình chuỗi bán hàng thuần túy (Transformer Sales-only) đạt MAE thấp ($\text{MAE}=0.9249\pm0.0172$), trong khi mô hình kết hợp đầy đủ ảnh và văn bản ($\text{MAE}=0.9270\pm0.0142$) không mang lại lợi thế rõ rệt. Đối với các sản phẩm đang lưu hành, động lực bán hàng 12 tuần gần nhất đã thâu tóm phần lớn tín hiệu dự báo ngắn hạn, lấn át thông tin tĩnh của ảnh và văn bản.
  \item \textbf{Lỗ hổng khi thiếu dữ liệu và Giải pháp Modality Dropout}: Khi không được điều chuẩn, mô hình đa phương thức bị suy giảm nghiêm trọng khi mất đồng thời ảnh và văn bản ($\text{MAE}$ tăng $+6.96\%$). Việc áp dụng kỹ thuật huấn luyện \textbf{Modality Dropout} với xác suất $p=0.2$ giúp giảm \textbf{96.5\%} mức suy giảm sai số tương đối (sai số chỉ còn tăng nhẹ $+0.24\%$, $\text{MAE}=0.9288\pm0.0066$). Phân tích thăm dò bằng Paired Bootstrap ($B=400$, CI 95\% tính riêng từng seed) cho thấy khoảng tin cậy loại trừ số 0 ở hai trong ba seed trong kịch bản thiếu cả ảnh và văn bản.
  \item \textbf{Learned Mask Token không cải thiện so với phép điền 0}: Trái với kỳ vọng rằng vector thiếu học được có thể báo hiệu phương thức vắng mặt, trong thí nghiệm này Learned Mask Token cho MAE cao hơn phép điền 0 (Zero Imputation) khoảng $+1.0\%$ đến $+2.4\%$ ở các kịch bản đủ dữ liệu và thiếu ảnh hoặc văn bản (kịch bản cắt lịch sử 6 tuần: $-0.24\%$); ngoại lệ là kịch bản còn 3 tuần lịch sử, nơi Learned Mask thấp hơn rõ ($0.9886$ so với $1.0914$). Đây là kết quả thăm dò; giả thuyết liên quan đến sự trùng lặp giá trị 0 giữa tuần bị che và tuần không bán chưa được kiểm chứng riêng.
  \item \textbf{Khảo sát bổ sung cho sản phẩm mới ra mắt (cold-start)}: Trên cohort chia theo tuần ra mắt, với tập test được đọc đúng một lần, bổ sung metadata giảm MAE log1p $0.053$ so với mô hình chỉ dùng chuỗi bán hàng (5/5 seed); khi mất metadata, mô hình huấn luyện với Dropout theo nhóm vẫn thấp hơn mô hình chỉ dùng chuỗi bán hàng $0.041$ (5/5 seed). Ảnh và văn bản không thêm lợi ích khi đã có metadata, và mô hình không thắng ổn định GBM dùng lịch sử và metadata.
\end{enumerate}
Đồ án cung cấp một chuẩn đối sánh (benchmark) khoa học tin cậy, minh bạch cùng ứng dụng minh họa trực quan, đóng góp các hướng dẫn thực hành cho việc triển khai mô hình học đa phương thức bền vững trong ngành bán lẻ.

\vspace{0.6cm}
\noindent\textbf{Từ khóa:} Dự báo nhu cầu bán lẻ, Transformer chuỗi thời gian, Học đa phương thức, Thiếu modality (Missing Modalities), Modality Dropout, Zero Imputation, Cold-start.

\fronttitle{MỤC LỤC}
\inmucluc

\fronttitle{DANH SÁCH HÌNH VẼ}
\addcontentsline{toc}{section}{Danh sách hình vẽ}
\indanhsachhinh

\fronttitle{DANH SÁCH BẢNG}
\addcontentsline{toc}{section}{Danh sách bảng}
\indanhsachbang

\fronttitle{DANH SÁCH TỪ VIẾT TẮT}
\addcontentsline{toc}{section}{Danh sách từ viết tắt}
\begin{center}
\begin{tabular}{@{}l@{\hspace{2em}}l@{}}
CI & Confidence Interval (khoảng tin cậy)\\
CLIP & Contrastive Language-Image Pretraining\\
CLS & Classification token\\
FFN & Feed-Forward Network\\
GBM & Gradient Boosting Machine\\
GPU & Graphics Processing Unit\\
LSTM & Long Short-Term Memory\\
MAE & Mean Absolute Error\\
MLP & Multi-Layer Perceptron\\
MSE & Mean Squared Error\\
ReLU & Rectified Linear Unit\\
RMSE & Root Mean Squared Error\\
SBERT & Sentence-BERT\\
sMAPE & Symmetric Mean Absolute Percentage Error\\
TFT & Temporal Fusion Transformer\\
ViT & Vision Transformer\\
wMAPE & Weighted Mean Absolute Percentage Error\\
\end{tabular}
\end{center}

\noindent\textbf{Quy ước trình bày số.} Báo cáo dùng dấu chấm cho phần thập phân của các chỉ số (ví dụ MAE $0.9249$, $p=0.2$) và khoảng trắng mảnh để phân tách hàng nghìn (ví dụ $175\,428$ mẫu, $7\,974$ sản phẩm).

\clearpage

"""
