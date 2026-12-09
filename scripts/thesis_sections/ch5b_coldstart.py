# -*- coding: utf-8 -*-

CH5B_COLDSTART = r"""\section{Mở rộng: Dự báo Cold-start cho Sản phẩm Mới ra mắt}
Chương bổ sung này kiểm tra riêng nhóm sản phẩm mới ra mắt, nơi thông tin tĩnh (metadata, ảnh, văn bản) có nhiều khả năng hữu ích nhất. Các thực nghiệm ở chương này dùng một cohort, một cách chia tập và một giao thức đánh giá \emph{khác} với các Stage 3--5 ở trên, nên \textbf{không so sánh trực tiếp số liệu} của hai phần. Toàn bộ số liệu lấy từ các lần chạy hoàn tất trên Kaggle notebook (phiên bản 55 và 56); giao thức, các giả thuyết và tiêu chí được đăng ký trước khi có kết quả (tệp \texttt{docs/cold\_start\_protocol.md}).

\subsection{Cohort và giao thức}
Tuần ra mắt của một sản phẩm là tuần đầu tiên có giao dịch. Các tập được chia theo tuần ra mắt (train đến 2020-04-05, validation đến 2020-06-28, test sau đó) và không có sản phẩm nào xuất hiện ở hai tập. Mỗi sản phẩm sinh mẫu ở các độ tuổi $\{1,2,3,4,6,8,12\}$ tuần kể từ lúc ra mắt; đầu vào là lịch sử tối đa $L=12$ tuần (đệm và kèm cờ quan sát), mục tiêu là $H=2$ tuần kế tiếp. Tuần ra mắt chỉ nằm trong lịch sử, không bao giờ nằm trong mục tiêu, và bộ mã hóa metadata chỉ được khớp trên tập train. Số lượng: train 47\,398 sản phẩm (300\,049 mẫu), validation 6\,788 sản phẩm (25\,876 mẫu), test 8\,687 sản phẩm. Test được đánh giá trên mẫu embedding phân tầng gồm 7\,999 sản phẩm (24\,532 mẫu); các baseline được chấm trên đúng các dòng này. Chỉ số chính là MAE trên thang $\log(1+y)$ (MAE log1p), vì lượng bán có đuôi nặng.

Mô hình \texttt{ColdStartTransformer} có các token CLS, chuỗi bán hàng (giá trị và cờ quan sát), ngữ cảnh (độ tuổi, tuần trong năm), và tùy chọn token metadata, ảnh (CLIP, 768 chiều) và văn bản (MiniLM, 384 chiều); kênh vắng mặt bị loại khỏi chú ý bằng mặt nạ. Kích thước mô hình và siêu tham số giữ cố định ($d=64$, 2 lớp, 4 đầu, dropout $0.1$, 40 epoch, dừng sớm theo validation). Ngoài Modality Dropout độc lập ($p=0.2$), biến thể \emph{Dropout theo nhóm} bỏ đồng thời cả ba kênh tĩnh với xác suất $q$. Giá trị $q=0.3$ được chọn theo quy tắc đăng ký trước trên validation (lần chạy A, tập train nhỏ). Lần chạy cuối huấn luyện 6 biến thể $\times$ 5 seed trên toàn bộ train, chọn checkpoint theo validation, rồi đọc tập test \textbf{đúng một lần}.

\subsection{Kết quả trên tập test}
Bảng~\ref{tab:coldstart-test} báo cáo MAE log1p trên tập test cold-start cho sáu biến thể và các kịch bản mất kênh tĩnh.

\begin{table}[!htbp]
\centering
\small
\setlength{\tabcolsep}{4pt}
\caption{MAE log1p trên tập test cold-start (24\,532 mẫu), trung bình 5 seed. Kịch bản \texttt{no\_meta}: mất metadata; \texttt{no\_static}: mất cả metadata, ảnh và văn bản.}
\label{tab:coldstart-test}
\begin{tabular}{lccc}
\toprule
\textbf{Mô hình} & \textbf{Đủ dữ liệu} & \textbf{no\_meta} & \textbf{no\_static} \\
\midrule
Last Value & 0.6304 & -- & -- \\
GBM (lịch sử + metadata) & 0.5621 & -- & -- \\
\midrule
Transformer chỉ chuỗi bán hàng & 0.6170 & -- & -- \\
+ metadata & 0.5639 & 0.6522 & 0.6522 \\
+ metadata, Dropout độc lập & 0.5669 & 0.6166 & 0.6166 \\
+ ảnh và văn bản, Dropout độc lập & 0.5726 & -- & 0.6168 \\
+ metadata, ảnh, văn bản (không Dropout) & 0.5641 & 0.6114 & 0.6371 \\
+ metadata, ảnh, văn bản, Dropout theo nhóm $q=0.3$ & \textbf{0.5609} & \textbf{0.5756} & \textbf{0.6083} \\
\bottomrule
\end{tabular}
\end{table}

Bảng \ref{tab:coldstart-hypotheses} đối chiếu năm giả thuyết đã đăng ký trước với kết quả. Hiệu số là A $-$ B trên MAE log1p (âm nghĩa là A tốt hơn), kèm số seed trong 5 seed mà A tốt hơn.

\begin{table}[!htbp]
\centering
\small
\setlength{\tabcolsep}{3pt}
\renewcommand{\arraystretch}{1.3}
\caption{Giả thuyết đăng ký trước và kết quả (hiệu A $-$ B, số seed A tốt hơn). FINAL là biến thể Dropout theo nhóm $q=0.3$.}
\label{tab:coldstart-hypotheses}
\begin{tabular}{>{\raggedright\arraybackslash}p{4.8cm}p{2.6cm}p{2.6cm}>{\raggedright\arraybackslash}p{2.6cm}}
\toprule
\textbf{Giả thuyết (so sánh)} & \textbf{Validation} & \textbf{Test} & \textbf{Kết luận} \\
\midrule
H1: metadata có ích (+metadata $-$ chỉ bán hàng) & $-0.0569$ (5/5) & $-0.0531$ (5/5) & Đạt \\
H1 ở tuổi 1 tuần & $-0.1607$ (5/5) & $-0.1380$ (5/5) & Đạt \\
H2: FINAL không kém +metadata ($\le +0.003$) & $-0.0042$ (4/5) & $-0.0029$ (3/5) & Đạt theo ngưỡng \\
H3: thiếu metadata, FINAL $-$ chỉ bán hàng & $-0.0432$ (5/5) & $-0.0414$ (5/5) & Đạt \\
H4: thiếu cả ba kênh, FINAL $-$ chỉ bán hàng ($\le +0.005$) & $-0.0086$ (4/5) & $-0.0087$ (5/5) & Đạt; hiệu nhỏ \\
H5: Dropout theo nhóm không có chi phí ($\le +0.003$) & $-0.0042$ (3/5) & $-0.0032$ (4/5) & Đạt theo ngưỡng \\
\bottomrule
\end{tabular}
\end{table}

Hình~\ref{fig:coldstart-age} cho thấy lợi ích của metadata so với chỉ dùng chuỗi bán lớn nhất ở tuần tuổi đầu và thu hẹp dần khi lịch sử dài thêm; ở tuần tuổi 8 biến thể có metadata vẫn có MAE thấp hơn một chút.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.85\textwidth]{assets/coldstart_age.png}
\caption{MAE log1p trên tập test cold-start theo tuổi sản phẩm (1, 2, 3, 4, 6, 8 tuần). Đường ``Thêm ảnh và văn bản'' là biến thể có đủ metadata, ảnh và văn bản không Dropout (trung bình 5 seed).}
\label{fig:coldstart-age}
\end{figure}

\subsection{Thảo luận}
Thông tin tĩnh có ích rõ rệt ở giai đoạn cold-start: thêm metadata giảm MAE log1p khoảng $0.053$ trên test, và khoảng $0.138$ ở tuần tuổi đầu tiên, nhất quán ở 5/5 seed trên cả validation và test (H1). Khi metadata bị mất lúc suy luận, mô hình huấn luyện với Dropout theo nhóm vẫn thấp hơn mô hình chỉ dùng chuỗi bán hàng $0.041$ (5/5 seed, H3), tức ảnh và văn bản bù được một phần thông tin bị mất. Ở kịch bản mất cả ba kênh, hiệu số với mô hình chỉ dùng chuỗi bán hàng chỉ là $-0.009$ (H4), đạt tiêu chí nhưng chênh lệch nhỏ. Với H2 và H5, kết quả đạt vì ngưỡng cho phép sai khác nhỏ; các hiệu dưới $0.005$ không được diễn giải là cải thiện, vì độ lệch chuẩn giữa các seed ($0.007$--$0.014$) lớn hơn chúng.

Có ba điều không được kết luận từ kết quả này. Thứ nhất, ảnh và văn bản \emph{không} thêm lợi ích khi đã có metadata (mô hình đủ ba kênh $-$ mô hình +metadata $\approx 0.0000$ trên validation). Thứ hai, Transformer tốt nhất không thắng ổn định GBM dùng lịch sử và metadata trên cùng các dòng test (hiệu $-0.0012$, khoảng tin cậy bootstrap $[-0.0035;\,+0.0013]$ chứa số 0, 3/5 seed). Thứ ba, ở lần chạy phát triển trên tập train nhỏ, Dropout theo nhóm chưa đưa mô hình thiếu cả ba kênh về mức của mô hình chỉ dùng chuỗi bán hàng; kết quả đạt ở lần chạy cuối dùng tập train lớn gấp khoảng 6 lần, nên chưa tách được đóng góp của lượng dữ liệu và của Dropout theo nhóm.

\subsection{Liên hệ với các câu hỏi nghiên cứu}
Về RQ2, kết quả cold-start bổ sung một điều kiện cho kết luận Sales Dominance: khi lịch sử bán hàng còn rất ngắn, thông tin tĩnh có ích, nhưng lợi ích đến từ \emph{metadata} (các trường danh mục của sản phẩm), không phải từ ảnh và văn bản; hai kênh này không thêm lợi ích khi đã có metadata. Về RQ3, trên tập test đọc một lần, khi mất cả ba kênh tĩnh, Dropout theo nhóm thấp hơn mô hình chỉ dùng chuỗi bán hàng ($0.6083$ so với $0.6170$; H4, hiệu nhỏ), còn các biến thể khác ngang hoặc cao hơn mức này ($0.6166$--$0.6522$). Khi chỉ mất metadata, Dropout theo nhóm có lợi thế lớn nhất (H3), dù biến thể đủ ba kênh không Dropout cũng thấp hơn mô hình chỉ dùng chuỗi bán hàng ($0.6114$); tuy vậy chưa tách được đóng góp của cơ chế này khỏi đóng góp của lượng dữ liệu huấn luyện lớn hơn.

\subsection{Hạn chế}
Dữ liệu vẫn là lượng bán quan sát, không có tồn kho; sản phẩm chưa từng bán không xuất hiện trong cohort. Tập test là phần dữ liệu lịch sử đã được đọc một lần, không phải holdout độc lập theo thời gian; mẫu test là mẫu phân tầng. Khoảng tin cậy bootstrap theo sản phẩm bỏ qua biến thiên do huấn luyện, nên độ không chắc chắn được đánh giá thêm qua độ lệch chuẩn giữa các seed. Các kết luận ở chương này không làm thay đổi kết luận của các Stage 4--5: các giai đoạn đó vẫn chưa chứng minh mô hình đủ ảnh và văn bản tốt hơn mô hình chỉ dùng chuỗi bán hàng trên cohort warm-start.
"""
