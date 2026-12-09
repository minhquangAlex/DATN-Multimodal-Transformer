# -*- coding: utf-8 -*-

CH6_CONCLUSION = r"""\section{Kết luận, Giới hạn và Hướng Phát triển}
\subsection{Tổng kết Kết quả và Đóng góp Cốt lõi}
Đồ án tốt nghiệp đã hoàn thành việc nghiên cứu, thiết kế, triển khai và kiểm định thực nghiệm kiến trúc \textbf{Multimodal Transformer} phục vụ bài toán dự báo lượng bán quan sát bán lẻ thời trang trong điều kiện khuyết thiếu một hoặc nhiều phương thức dữ liệu thành phần. Toàn bộ các câu hỏi nghiên cứu định hướng (RQ1, RQ2, RQ3) đặt ra ở đầu đồ án đều đã được trả lời bằng số liệu thực nghiệm có thể truy vết tới các lần chạy hoàn tất, ở các mức chắc chắn khác nhau: RQ1 đúng về hướng, nhưng so với Last Value chỉ có ý nghĩa ở một trong ba seed trên toàn test (ba trong ba seed trên nhóm sản phẩm còn bán, phân tích thăm dò); RQ2 cho kết quả âm trên cohort warm-start (ảnh và văn bản không cải thiện MAE); RQ3 được ủng hộ bởi phân tích thăm dò (ý nghĩa ở hai trong ba seed, trên tập test đã dùng lại), và được củng cố ở khảo sát cold-start (Chương VI), nơi tập test được đọc đúng một lần.

Sáu phát hiện khoa học mang tính bản chất được đúc kết từ công trình gồm:
\begin{enumerate}
  \item \textbf{Ưu thế của kiến trúc Transformer chuỗi thời gian}: Trên chuỗi giao dịch bán lẻ có độ thưa cao, mô hình Transformer chuỗi bán hàng có MAE thấp hơn 8.99\% so với phương pháp dự báo ngây thơ Last Value và thấp hơn 20.85\% so với Moving Average 4 (cùng cohort 7\,974 sản phẩm); đồ án chưa có thí nghiệm tách riêng vai trò của cơ chế tự chú ý. Ngược lại, phương pháp ngây thơ theo mùa 52 tuần cho sai số rất lớn ($\text{MAE}=8.5885$); một giải thích khả dĩ là vòng đời ngắn của sản phẩm thời trang, chưa được kiểm chứng riêng.
  \item \textbf{Hiện tượng Sales Dominance trong dự báo warm-start}: Đối với các mặt hàng đang lưu hành có chuỗi giao dịch 12 tuần gần nhất, động lực bán hàng trong quá khứ gần chứa đựng tín hiệu mang tính quyết định, lấn át các thông tin tĩnh từ hình ảnh và văn bản. Mô hình chỉ dùng chuỗi bán hàng thuần túy đạt hiệu năng tương đương hoặc nhỉnh hơn mô hình kết hợp đầy đủ ảnh và text về chỉ số MAE.
  \item \textbf{Lỗ hổng sụp đổ hiệu năng khi thiếu dữ liệu}: Khi được huấn luyện thông thường, mô hình đa phương thức trở nên dựa dẫm vào các kênh tĩnh. Khi ảnh hoặc văn bản bị khuyết thiếu tại thời điểm suy luận, sai số dự báo tăng ($+6.96\%$ MAE khi mất cả ảnh và text, và $+20.57\%$ khi bị cắt ngắn lịch sử). Khi mất cả ảnh và văn bản, MAE ($0.9917$) vẫn thấp hơn Last Value ($1.0163$) nhưng cao hơn mô hình chỉ dùng chuỗi bán hàng ($0.9249$); khi chỉ còn 3 tuần lịch sử, MAE ($1.1178$) kém hơn cả Last Value.
  \item \textbf{Hiệu quả của Modality Dropout khi thiếu dữ liệu}: Áp dụng cơ chế huấn luyện Modality Dropout ($p=0.2$) kết hợp suy luận điền 0 (Zero Imputation) đã giảm \textbf{96.5\%} mức tăng MAE tương đối khi mất cả ảnh và văn bản (từ $+6.96\%$ xuống $+0.24\%$). Phân tích thăm dò Paired Bootstrap ($B=400$, CI 95\% theo từng seed) cho thấy khoảng tin cậy loại trừ số 0 ở hai trong ba seed; seed còn lại có khoảng tin cậy chứa số 0.
  \item \textbf{Learned Mask Token không cải thiện so với phép điền 0}: Trái với kỳ vọng ban đầu, vector thiếu học được cho MAE cao hơn phép điền 0 khoảng $+1.0\%$ đến $+2.4\%$ ở các kịch bản đủ dữ liệu và thiếu ảnh hoặc văn bản (cắt lịch sử 6 tuần: $-0.24\%$); ngoại lệ là kịch bản còn 3 tuần lịch sử, nơi Learned Mask thấp hơn rõ ($0.9886$ so với $1.0914$). Đây là kết quả thăm dò; giả thuyết liên quan đến sự trùng lặp giá trị 0 giữa tuần bị che và tuần không bán chưa được kiểm chứng riêng.
  \item \textbf{Khảo sát cold-start (Chương VI)}: Với sản phẩm mới ra mắt, thông tin tĩnh có ích rõ rệt: bổ sung metadata giảm MAE log1p $0.053$ trên tập test đọc một lần ($0.138$ ở tuần tuổi đầu tiên), nhất quán ở 5/5 seed. Khi mất metadata, mô hình huấn luyện với Dropout theo nhóm vẫn thấp hơn mô hình chỉ dùng chuỗi bán hàng $0.041$ (5/5 seed), tức ảnh và văn bản bù được một phần thông tin bị mất. Tuy nhiên ảnh và văn bản không thêm lợi ích khi đã có metadata, Transformer tốt nhất không thắng ổn định GBM dùng lịch sử và metadata (hiệu $-0.0012$, khoảng tin cậy chứa số 0), và các hiệu dưới $0.005$ ở H2, H4, H5 không được diễn giải là cải thiện.
\end{enumerate}

\textbf{Trả lời câu hỏi trung tâm của đề tài} --- mô hình duy trì hiệu quả dự báo đến đâu khi thiếu dữ liệu: trên cohort warm-start, mô hình huấn luyện với Modality Dropout ($p=0.2$) giữ MAE gần như không đổi khi thiếu ảnh hoặc văn bản ($0.9267$--$0.9288$ so với $0.9268$ khi đủ dữ liệu), tương đương mô hình chỉ dùng chuỗi bán hàng chứ không vượt. Khi lịch sử bán hàng bị cắt ngắn, mọi mô hình đều kém đi và không cấu hình nào tốt nhất ở cả ba mức cắt. Phân tích trọng số chú ý không cho thấy mô hình chuyển chú ý rõ rệt sang nguồn còn lại khi một nguồn bị thiếu (Mục~\ref{sec:supplement} của Chương V, phân tích thăm dò).

\subsection{Ý nghĩa Thực tiễn và Hướng dẫn Vận hành Hệ thống Bán lẻ}
Từ các phát hiện thực nghiệm, đồ án đề xuất các nguyên tắc kiến trúc quan trọng cho việc triển khai mô hình học đa phương thức vào môi trường sản xuất thực tế:
\begin{enumerate}
  \item \textbf{Kiến trúc phục vụ suy luận thời gian thực (Serving Architecture)}:
    \begin{itemize}
      \item Mô hình Multimodal Transformer nhỏ gọn (khoảng 143 nghìn tham số, Phụ lục B) và các embedding được tính trước nên chi phí suy luận dự kiến thấp; tuy nhiên độ trễ suy luận chưa được đo trong đồ án này.
      \item Toàn bộ vector embedding ảnh CLIP và văn bản MiniLM được tính toán trước ngoại tuyến (offline pre-computation) và lưu vào cơ sở dữ liệu vector hoặc bộ nhớ đệm (Redis/Feature Store), loại bỏ hoàn toàn chi phí chạy mạng thị giác và ngôn ngữ lớn tại thời điểm dự báo.
    \end{itemize}
  \item \textbf{Cơ chế tự động thích ứng lỗi (Automated Fail-safe Fallback)}:
    \begin{itemize}
      \item Trong hệ thống bán lẻ phân tán, khi một cụm máy chủ CDN gặp sự cố không tải được ảnh sản phẩm hoặc trường mô tả văn bản bị trống, hệ thống không cần chuyển hướng sang các mô hình dự phòng phức tạp.
      \item Nhờ mô hình đã được huấn luyện bằng Modality Dropout ($p=0.2$), hệ thống chỉ việc tự động điền vector 0 ($\mathbf{0} \in \mathbb{R}^d$) vào kênh bị thiếu. Mô hình sẽ tự động kích hoạt chế độ phòng vệ mà không làm gián đoạn luồng phục vụ và, trong thí nghiệm warm-start, mức tăng MAE khi mất cả ảnh và văn bản chỉ còn $+0.24\%$. Cơ chế này không bảo vệ trước việc lịch sử bán hàng bị cắt ngắn (vẫn tăng $+20.57\%$ khi chỉ còn 3 tuần).
    \end{itemize}
  \item \textbf{Giám sát độ trôi dạt dữ liệu (Data Drift Monitoring)}:
    \begin{itemize}
      \item Do đặc thù chuỗi thưa, hệ thống cần theo dõi liên tục tỷ lệ tuần không có giao dịch (zero-sales fraction) và độ lệch chuẩn của lượng bán. Khi tỷ lệ zero thay đổi đột biến trên một nhóm ngành hàng, hệ thống cần phát tín hiệu cảnh báo để kiểm tra lại dữ liệu nguồn hoặc kích hoạt chu trình tái huấn luyện định kỳ.
    \end{itemize}
\end{enumerate}

\subsection{Các giới hạn của Nghiên cứu}
Để đảm bảo tính khách quan và khiêm tốn khoa học, đồ án nhìn nhận rõ các giới hạn thực nghiệm sau:
\begin{itemize}
  \item \textbf{Bản chất biến mục tiêu là lượng bán quan sát}: Số liệu giao dịch trong tập dữ liệu H\&M chỉ phản ánh số lượng mặt hàng thực tế được khách hàng thanh toán tại quầy hoặc trên website. Do dữ liệu công khai không cung cấp thông tin về lượng hàng tồn kho (inventory levels), nghiên cứu không thể xác định được lượng \emph{nhu cầu tiềm năng bị mất} (unobserved demand) khi sản phẩm bị hết hàng (stockout).
  \item \textbf{Phạm vi tập trung vào cohort sản phẩm warm-start}: Nghiên cứu tập trung khảo sát cohort 7\,974 sản phẩm có lịch sử hoạt động thường xuyên trong tập train để phân tích sự tương tác giữa chuỗi thời gian và thông tin đa phương thức. Kết luận về hiện tượng Sales Dominance do đó chỉ áp dụng cho nhóm warm-start, chưa thể mở rộng trực tiếp cho bài toán sản phẩm hoàn toàn mới (pure cold-start). Một khảo sát bổ sung riêng cho sản phẩm mới ra mắt được trình bày ở phần ``Mở rộng: Dự báo Cold-start''.
  \item \textbf{Độ dài lịch sử và chân trời dự báo ngắn}: Do giới hạn về mặt tài nguyên tính toán trên bảng cân bằng lớn, nghiên cứu cố định độ dài lịch sử $L=12$ tuần và chân trời dự báo $H=2$ tuần. Khung thiết lập này rất phù hợp cho bài toán bổ sung hàng tuần nhưng chưa bao quát bài toán lập kế hoạch chuỗi cung ứng dài hạn theo mùa (ví dụ $H=12$ hoặc $26$ tuần).
  \item \textbf{Ràng buộc tài nguyên GPU}: Nghiên cứu thực hiện tối ưu hóa trên nền tảng GPU Kaggle Tesla T4 (16GB VRAM). Ràng buộc này khiến các mô hình thị giác và ngôn ngữ lớn phải giữ ở trạng thái đóng băng trọng số (frozen pre-trained features) thay vì được tinh chỉnh đầu-cuối (end-to-end fine-tuning).
  \item \textbf{Tập test đã được dùng lại và chưa có holdout độc lập}: Tập test (2020-W27 đến W38) đã được xem nhiều lần trong quá trình phát triển, nên các so sánh trong Stage 4--5 và các khoảng tin cậy bootstrap (tính riêng từng seed) chỉ mang tính thăm dò. Backtest hồi cứu theo thời gian mới dừng ở pilot một seed trên validation của một fold, chưa có kết quả test.
  \item \textbf{Phạm vi baseline}: Stage 3 gồm baseline xác định, hồi quy tuyến tính, MLP, LSTM và Transformer; chưa có baseline gradient boosting (ví dụ LightGBM) cho cohort warm-start, nên chưa thể kết luận Transformer tốt hơn các mô hình cây phổ biến trong dự báo bán lẻ. Với cold-start, các số trên thang lượng bán gốc chỉ có trên validation; kết quả test được báo cáo trên thang $\log(1+y)$.
  \item \textbf{Các giải thích cơ chế chưa được kiểm chứng}: Một số cách giải thích kết quả là giả thuyết, chưa có thí nghiệm riêng: (i) do không có mặt nạ chú ý, token của kênh bị che vẫn tham gia chú ý như một vector cố định (bias cộng type embedding) và có thể làm nhiễu biểu diễn CLS; (ii) với điền 0, giá trị $\log(1+0)=0$ trùng với tuần không bán được hàng, nên mô hình không phân biệt được tuần bị che với tuần bán 0 khi chỉ nhìn giá trị; với Mask học được, vector thay thế không mang mã hóa vị trí; (iii) huấn luyện bằng MSE trên thang $\log(1+y)$ nhưng chọn checkpoint và báo cáo bằng MAE trên thang gốc có thể làm lệch mục tiêu tối ưu, nhất là với chuỗi có nhiều số 0. Kiểm chứng các giả thuyết này (thêm mặt nạ chú ý, cờ quan sát theo tuần, hàm mất mát khác) là hướng tiếp theo.
\end{itemize}

\subsection{Hướng Nghiên cứu Tiếp theo}
Dựa trên những nền tảng và giới hạn đã xác lập, các hướng phát triển đầy triển vọng cho đề tài bao gồm:
\begin{enumerate}
  \item \textbf{Mở rộng sang bài toán Cold-start Forecasting thuần túy}: Chương VI mới khảo sát sản phẩm mới ra mắt với lịch sử ngắn (tuổi từ 1 tuần); trường hợp không có lịch sử nào ($L=0$) và holdout độc lập theo thời gian cho cold-start chưa được thực hiện. Khi chuỗi lịch sử bán hàng hoàn toàn chưa xuất hiện, giả thuyết đặt ra là thông tin đa phương thức từ hình ảnh kiểu dáng và văn bản thuộc tính sẽ trở thành tín hiệu duy nhất chi phối và phát huy giá trị dự báo.
  \item \textbf{Mô hình hóa kết hợp thông tin tồn kho và định giá động}: Thu thập hoặc giả lập dữ liệu về tình trạng còn/hết hàng và các đợt giảm giá khuyến mãi (discount dynamics) để chuyển đổi từ bài toán dự báo lượng bán quan sát sang bài toán ước lượng hàm nhu cầu tiêu dùng thực tế.
  \item \textbf{Kiến trúc Cross-Attention tương tác sâu}: Thiết kế cơ chế chú ý chéo (Cross-Attention) giữa từng bước thời gian trong lịch sử bán hàng và các vùng đặc trưng thị giác (visual tokens) trích xuất từ các tầng trung gian của Vision Transformer, cho phép mô hình truy vấn đặc trưng thị giác tương ứng với từng giai đoạn biến động doanh số.
  \item \textbf{Dự báo phân cấp đa tỷ lệ thời gian}: Kết hợp mô hình dự báo đa tần suất (ngày -- tuần -- tháng), giúp hệ thống vừa nắm bắt được các xung lực bán hàng đột biến trong các ngày lễ khuyến mãi, vừa duy trì cái nhìn tổng quan về xu hướng mùa vụ trung hạn.
\end{enumerate}
"""

CH7_BACKMATTER = r"""\clearpage
\section*{Phụ lục A: Cấu hình Siêu tham số Huấn luyện}
\addcontentsline{toc}{section}{Phụ lục A: Cấu hình Siêu tham số Huấn luyện}

Bảng \ref{tab:hyperparams} tổng hợp các siêu tham số áp dụng cho các mô hình học sâu Stage 4--5; các giá trị được lấy từ \texttt{run\_config.json} của các lượt chạy hoàn tất (Stage 4: run \texttt{20261023T021716Z\_fe0e889f}; Stage 5: các run trong \texttt{reference/verified/}) và từ mã nguồn.

\begin{table}[!htbp]
\centering
\small
\caption{Cấu hình siêu tham số huấn luyện của các mô hình học sâu Stage 4--5; dòng \emph{Cấu hình cold-start} áp dụng riêng cho Chương VI.}
\label{tab:hyperparams}
\begin{tabularx}{\textwidth}{>{\raggedright\arraybackslash}p{0.32\textwidth}>{\raggedright\arraybackslash}p{0.30\textwidth}>{\raggedright\arraybackslash}X}
\toprule
\textbf{Siêu tham số} & \textbf{Giá trị thiết lập} & \textbf{Ghi chú} \\
\midrule
Thuật toán tối ưu (Optimizer) & Adam & \texttt{torch.optim.Adam}; không dùng weight decay. \\
Tốc độ học (Learning Rate) & $10^{-3}$ & Cố định, không dùng scheduler. \\
Kích thước mini-batch & 256 mẫu & \\
Số epoch tối đa / patience & 30 / 5 & Dừng sớm theo validation MAE. \\
Chọn checkpoint & Validation MAE & Tính theo đơn vị lượng bán gốc. \\
Cắt tỉa gradient (Gradient Clipping) & Chuẩn $\ell_2$ tối đa 1.0 & \\
Hàm mất mát (Loss Function) & MSE trên $\log(1+y)$ & Dự báo được đưa về thang gốc bằng $\exp(\cdot)-1$ rồi chặn dưới 0. \\
Độ dài lịch sử $L$ / chân trời $H$ & 12 / 2 tuần & \\
Số chiều mô hình ($d_{\mathrm{model}}$) & 64 & \\
Số lớp Transformer Encoder / số đầu chú ý & 2 / 4 ($d_k = 16$) & \\
Tầng ẩn FFN ($d_{\mathrm{ff}}$) & 128 & \\
Tỷ lệ Dropout nội bộ & 0.1 & \\
Xác suất Modality Dropout ($p$) & 0.2 (v33), 0.3 (v35) & Áp dụng độc lập, cùng xác suất $p$, cho ảnh, văn bản và lịch sử (che 6 tuần đầu của chuỗi 12 tuần). \\
Cấu hình cold-start (Chương VI) & $d=64$, 2 lớp, 4 đầu, $d_{\mathrm{ff}}=128$, dropout 0.1; 40 epoch, patience 6 & Adam $10^{-3}$, batch 256, clip 1.0; chọn checkpoint theo MAE log1p validation; seed 42--46; Dropout độc lập $p=0.2$, Dropout theo nhóm $q=0.3$ (chọn trên validation, lần chạy A). \\
Random seed (Stage 4--5) & 42, 43, 44 & \\
Phần cứng & GPU NVIDIA Tesla T4 (Kaggle) & Python 3.12.13 trong các run Stage 4--5. \\
\bottomrule
\end{tabularx}
\end{table}

\clearpage
\section*{Phụ lục B: Kích thước Tham số Mô hình và Tài nguyên Tính toán}
\addcontentsline{toc}{section}{Phụ lục B: Kích thước Tham số Mô hình và Tài nguyên Tính toán}

Bảng \ref{tab:model-params} trình bày số tham số có thể huấn luyện (từ \texttt{run\_config.json}), kích thước file checkpoint (seed 42, gồm cả trạng thái optimizer) và thời gian huấn luyện cộng validation trung bình mỗi seed trên GPU T4 (từ lịch sử huấn luyện của run Stage 4).

\begin{table}[!htbp]
\centering
\small
\caption{Số tham số và chi phí huấn luyện của các mô hình Stage 4.}
\label{tab:model-params}
\begin{tabular}{lrrr}
\toprule
\textbf{Kiến trúc mô hình} & \textbf{Tham số học} & \textbf{Kích thước checkpoint} & \textbf{Thời gian huấn luyện} \\
\midrule
Transformer Sales-only & 69\,218 & 874 KB & $\approx 6.3$ phút \\
Fusion Sales & 69\,538 & 857 KB & $\approx 9.1$ phút \\
Fusion Sales + Image & 118\,754 & 1\,437 KB & $\approx 7.9$ phút \\
Fusion Sales + Text & 94\,178 & 1\,149 KB & $\approx 8.7$ phút \\
Fusion Full (Đề xuất) & 143\,394 & 1\,727 KB & $\approx 9.0$ phút \\
Multimodal MLP & 74\,690 & 881 KB & $\approx 2.4$ phút \\
\bottomrule
\end{tabular}
\end{table}

Thời gian phụ thuộc số epoch thực tế trước khi dừng sớm (từ 6 đến 22 epoch tùy mô hình và seed) nên chỉ mang tính tham khảo. Các baseline xác định (Zero, Last Value, Moving Average 4, Seasonal Naive 52) không có tham số học. Tốc độ suy luận chưa được đo và khả năng triển khai trên thiết bị biên chưa được thử nghiệm trong đồ án này.

\clearpage
\section*{Phụ lục C: Khả năng Tái lập và Truy nguyên Thực nghiệm}
\addcontentsline{toc}{section}{Phụ lục C: Khả năng Tái lập và Truy nguyên Thực nghiệm}

Nhằm tăng tính minh bạch và khả năng tái lập các kết quả trong đồ án, mã nguồn, cấu hình và artifact được tổ chức như dưới đây; mã nguồn công bố tại kho \href{https://github.com/minhquangAlex/DATN-Multimodal-Transformer}{GitHub: minhquangAlex/DATN-Multimodal-Transformer}. Các thư mục artifact \texttt{reference/} và \texttt{results/} được lưu cục bộ, không đưa lên GitHub. Số liệu xuất phát từ các lần chạy trên Kaggle notebook \texttt{DATN\_Notebook} (version 50 cho Stage 1--5, version 55--56 cho Chương VI, version 57 cho Mục~\ref{sec:supplement} của Chương V); version 60 là bản tổng hợp, tính lại Bảng 3--16 từ artifact và đối chiếu tự động với báo cáo (mã dựng: \texttt{scripts/build\_report\_notebook.py}).

\subsection*{Cấu trúc thư mục mã nguồn và artifact kiểm định}
\begin{itemize}
  \item \texttt{src/data/}: Xử lý dữ liệu tuần, chọn mẫu và chia thời gian (\texttt{build\_weekly\_sales.py}, \texttt{select\_articles.py}, \texttt{splits.py}, \texttt{dataset.py}).
  \item \texttt{src/features/}: Trích xuất và kiểm định embedding ảnh/văn bản (\texttt{extract\_embeddings.py}, \texttt{verify\_embeddings.py}, \texttt{subset\_embeddings.py}).
  \item \texttt{src/models/}: Các kiến trúc từ baseline đến Transformer đa phương thức (\texttt{baselines.py}, \texttt{rnn\_sales.py}, \texttt{sales\_transformer.py}, \texttt{multimodal\_transformer.py}).
  \item \texttt{src/pipeline/}: Các kịch bản huấn luyện và đánh giá (\texttt{run\_stage1\_stage2.py}, \texttt{train\_baselines.py}, \texttt{train\_stage4.py}, \texttt{train\_stage5.py}, \texttt{evaluate\_stage5.py}, \texttt{evaluate\_paired\_evidence.py}).
  \item \texttt{src/utils/}: Độ đo (MAE, RMSE, wMAPE, sMAPE), vòng lặp huấn luyện, giải quyết đường dẫn và cố định seed (\texttt{metrics.py}, \texttt{trainer.py}, \texttt{paths.py}, \texttt{reproducibility.py}).
  \item \texttt{demo/}: Hệ thống minh họa ở Chương VII (\texttt{app.py}, \texttt{core.py}, \texttt{overall.py}, \texttt{i18n.py}, \texttt{check\_demo.py}).
  \item \texttt{reference/verified/}: Các artifact kết quả đã xác minh kèm hash SHA-256 trong \texttt{manifest.json} (Stage 3--5 và phân tích ghép cặp); lưu cục bộ.
  \item \texttt{results/}: Kết quả từng run chạy cục bộ hoặc tải từ Kaggle (không đưa lên git).
  \item \texttt{reports/final/assets/}: Hình dùng trong báo cáo (PNG; một số có bản SVG).
\end{itemize}

\subsection*{Bảng ánh xạ truy nguyên nguồn gốc dữ liệu thực nghiệm}
Bảng \ref{tab:provenance-appendix} liên kết từng giai đoạn với mã nguồn và artifact kết quả tương ứng.

\begin{table}[!htbp]
\centering
\footnotesize
\setlength{\tabcolsep}{3.5pt}
\caption{Bảng ánh xạ truy nguyên nguồn gốc số liệu và artifact trong đồ án.}
\label{tab:provenance-appendix}
\begin{tabularx}{\textwidth}{>{\raggedright\arraybackslash}p{0.18\textwidth}>{\raggedright\arraybackslash}p{0.34\textwidth}>{\raggedright\arraybackslash}X}
\toprule
\textbf{Giai đoạn} & \textbf{Mã nguồn} & \textbf{Artifact kết quả kiểm chứng} \\
\midrule
Stage 1: Dữ liệu & \texttt{src/\allowbreak{}pipeline/\allowbreak{}run\_\allowbreak{}stage1\_\allowbreak{}stage2.py} & \texttt{processed\_\allowbreak{}data/\allowbreak{}v2/\allowbreak{}stage1\_\allowbreak{}summary.json} (8\,000 sản phẩm, 104 tuần, split 80/\allowbreak{}12/\allowbreak{}12 tuần). \\
\midrule
Stage 2: Embedding & \texttt{src/\allowbreak{}features/\allowbreak{}extract\_\allowbreak{}embeddings.py}, \texttt{src/\allowbreak{}features/\allowbreak{}verify\_\allowbreak{}embeddings.py} & \texttt{embeddings/\allowbreak{}v2/\allowbreak{}metadata.json}, \texttt{validation\_\allowbreak{}report.json} (7\,974 vector ảnh đọc được, 8\,000 vector text). \\
\midrule
Stage 3: Baseline & \texttt{src/\allowbreak{}pipeline/\allowbreak{}train\_\allowbreak{}baselines.py}, \texttt{src/\allowbreak{}pipeline/\allowbreak{}evaluate\_\allowbreak{}matched\_\allowbreak{}baselines.py} & \texttt{reference/\allowbreak{}verified/\allowbreak{}stage3\_\allowbreak{}8000/\allowbreak{}}, \texttt{stage3\_\allowbreak{}matched\_\allowbreak{}7974/\allowbreak{}} (run \texttt{20260920T085601Z\_\allowbreak{}2c55ebb8}). \\
\midrule
Stage 4: Multimodal & \texttt{src/\allowbreak{}pipeline/\allowbreak{}train\_\allowbreak{}stage4.py} & \texttt{reference/\allowbreak{}verified/\allowbreak{}stage4\_\allowbreak{}main\_\allowbreak{}v21/\allowbreak{}} (run \texttt{20261023T021716Z\_\allowbreak{}fe0e889f}). \\
\midrule
Stage 5: Missing Modality & \texttt{src/\allowbreak{}pipeline/\allowbreak{}train\_\allowbreak{}stage5.py} (hàm \texttt{run\_\allowbreak{}stage5}), \texttt{src/\allowbreak{}pipeline/\allowbreak{}evaluate\_\allowbreak{}stage5.py} & \texttt{reference/\allowbreak{}verified/\allowbreak{}stage5\_\allowbreak{}training\_\allowbreak{}v35/\allowbreak{}}, \texttt{stage5\_\allowbreak{}reanalysis\_\allowbreak{}v35/\allowbreak{}}. \\
\midrule
So sánh ghép cặp & \texttt{src/\allowbreak{}pipeline/\allowbreak{}evaluate\_\allowbreak{}paired\_\allowbreak{}evidence.py} & \texttt{reference/\allowbreak{}verified/\allowbreak{}paired\_\allowbreak{}evidence\_\allowbreak{}v1/\allowbreak{}} ($B=400$, CI theo từng seed). \\
\midrule
Phân tích bổ sung & \texttt{src/\allowbreak{}pipeline/\allowbreak{}evaluate\_\allowbreak{}missing\_\allowbreak{}gaps.py} & Kaggle version 57, thư mục \texttt{missing\_\allowbreak{}gaps/\allowbreak{}} (chỉ suy luận từ checkpoint đã lưu). \\
\midrule
Hệ thống minh họa & \texttt{demo/\allowbreak{}core.py}, \texttt{demo/\allowbreak{}app.py}, \texttt{demo/\allowbreak{}overall.py}, \texttt{demo/\allowbreak{}i18n.py}, \texttt{demo/\allowbreak{}check\_\allowbreak{}demo.py} & Đối chiếu 14 cặp mô hình--kịch bản trên 175\,428 dự báo test với \texttt{results/\allowbreak{}missing\_\allowbreak{}gaps\_\allowbreak{}v1/\allowbreak{}} (lệch tối đa $7.1 \times 10^{-8}$). \\
\bottomrule
\end{tabularx}
\end{table}

\subsection*{Các bước tái lập kết quả thực nghiệm}
Các bước dưới đây tái tạo dữ liệu và kết quả từ đầu. Stage 4--5 được chạy trên GPU Kaggle; chi tiết tham số chạy nằm trong notebook Kaggle và \texttt{docs/stage5\_final\_protocol.md}.
\begin{enumerate}
  \item \textbf{Cài đặt môi trường}:
{\footnotesize
\begin{verbatim}
pip install -r requirements.txt
\end{verbatim}
}
  \item \textbf{Xây dựng dữ liệu tuần và trích xuất embedding}:
{\footnotesize
\begin{verbatim}
python -m src.pipeline.run_stage1_stage2 --raw-data-dir raw_data
\end{verbatim}
}
  \item \textbf{Huấn luyện Stage 3 và Stage 4} (seed mặc định 42, 43, 44):
{\footnotesize
\begin{verbatim}
python -m src.pipeline.train_baselines
python -m src.pipeline.train_stage4 --output-dir results/stage4
\end{verbatim}
}
  \item \textbf{Huấn luyện Stage 5 và phân tích ghép cặp}:
{\footnotesize
\begin{verbatim}
python -c "from src.pipeline.train_stage5 import run_stage5; \
    run_stage5(processed_data_dir='processed_data/v2', \
               embeddings_dir='embeddings/v2')"
python -m src.pipeline.evaluate_paired_evidence \
    --stage4-dir <thư mục Stage 4> \
    --stage5-reanalysis-dir <thư mục reanalysis> \
    --output-dir <thư mục đầu ra>
\end{verbatim}
}
  \item \textbf{Kiểm chứng và khởi chạy Hệ thống minh họa (Chương VII)}:
{\footnotesize
\begin{verbatim}
pip install -r requirements-demo.txt
python demo/check_demo.py
streamlit run demo/app.py
\end{verbatim}
}
  \item \textbf{Sinh biểu đồ và biên dịch báo cáo LaTeX}:
{\footnotesize
\begin{verbatim}
python scripts/render_report_figures.py
python scripts/build_expanded_40page_thesis.py
cd reports/final && latexmk -xelatex -interaction=nonstopmode main.tex
\end{verbatim}
}
\end{enumerate}

\clearpage
\phantomsection
\addcontentsline{toc}{section}{Danh mục tài liệu tham khảo}
\renewcommand{\refname}{Tài liệu tham khảo}
\begin{thebibliography}{99}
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
\newblock In {\em Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)}, pages 18156--18165, 2022.

\bibitem{neverova2015modality}
Natalia Neverova, Christian Wolf, Graham~W. Taylor, and Florian Nebout.
\newblock {ModDrop}: Adaptive multi-modal gesture recognition.
\newblock {\em IEEE Transactions on Pattern Analysis and Machine Intelligence (TPAMI)}, 38(8):1692--1706, 2016.

\bibitem{skenderi2021gtm}
Geri Skenderi, Christian Joppi, Matteo Denitto, and Marco Cristani.
\newblock Well googled is half done: Multimodal forecasting of new fashion product sales with image-based {Google} trends.
\newblock {\em Journal of Forecasting}, 43(6):1982--1997, 2024.

\bibitem{reimers2019sentence}
Nils Reimers and Iryna Gurevych.
\newblock Sentence-BERT: Sentence embeddings using Siamese BERT-networks.
\newblock In {\em Proceedings of the 2019 Conference on Empirical Methods in Natural Language Processing (EMNLP)}, pages 3980--3990, 2019.

\bibitem{devlin2019bert}
Jacob Devlin, Ming-Wei Chang, Kenton Lee, and Kristina Toutanova.
\newblock BERT: Pre-training of deep bidirectional transformers for language understanding.
\newblock In {\em Proceedings of NAACL-HLT}, pages 4171--4186, 2019.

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

\bibitem{abnar2020quantifying}
Samira Abnar and Willem Zuidema.
\newblock Quantifying attention flow in transformers.
\newblock In {\em Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics (ACL)}, pages 4190--4197, 2020.

\bibitem{wang2020minilm}
Wenhui Wang, Furu Wei, Li Dong, Hangbo Bao, Nan Yang, and Ming Zhou.
\newblock MiniLM: Deep self-attention distillation for task-agnostic compression of pre-trained transformers.
\newblock In {\em Advances in Neural Information Processing Systems (NeurIPS)}, 2020.

\bibitem{politis1992circular}
Dimitris N. Politis and Joseph P. Romano.
\newblock A circular block-resampling procedure for stationary data.
\newblock In R. LePage and L. Billard, editors, {\em Exploring the Limits of Bootstrap}, pages 263--270. Wiley, 1992.

\bibitem{makridakis2022m5}
Spyros Makridakis, Evangelos Spiliotis, and Vassilios Assimakopoulos.
\newblock M5 accuracy competition: Results, findings, and conclusions.
\newblock {\em International Journal of Forecasting}, 38(4):1346--1364, 2022.

\bibitem{zeng2023dlinear}
Ailing Zeng, Muxi Chen, Lei Zhang, and Qiang Xu.
\newblock Are transformers effective for time series forecasting?
\newblock In {\em Proceedings of the AAAI Conference on Artificial Intelligence}, 2023.

\bibitem{nie2023patchtst}
Yuqi Nie, Nam H. Nguyen, Phanwadee Sinthong, and Jayant Kalagnanam.
\newblock A time series is worth 64 words: Long-term forecasting with transformers.
\newblock In {\em International Conference on Learning Representations (ICLR)}, 2023.

\bibitem{lee2023missing}
Yi-Lun Lee, Yi-Hsuan Tsai, Wei-Chen Chiu, and Chen-Yu Lee.
\newblock Multimodal prompting with missing modality for visual recognition.
\newblock In {\em Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)}, 2023.

\end{thebibliography}

\end{document}
"""
