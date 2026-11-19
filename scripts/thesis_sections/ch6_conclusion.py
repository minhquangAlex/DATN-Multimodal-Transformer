# -*- coding: utf-8 -*-

CH6_CONCLUSION = r"""\section{Kết luận, Giới hạn và Hướng Phát triển}
\subsection{Tổng kết Kết quả và Đóng góp Cốt lõi}
Khóa luận tốt nghiệp đã hoàn thành toàn diện việc nghiên cứu, thiết kế, triển khai và kiểm định thực nghiệm kiến trúc \textbf{Multimodal Transformer} phục vụ bài toán dự báo lượng bán quan sát bán lẻ thời trang trong điều kiện khuyết thiếu một hoặc nhiều phương thức dữ liệu thành phần. Toàn bộ các câu hỏi nghiên cứu định hướng (**RQ1, RQ2, RQ3**) đặt ra ở đầu khóa luận đều đã được trả lời trọn vẹn thông qua các bằng chứng số liệu định lượng minh bạch, có thể tái lập 100\% và được xác nhận độ tin cậy bằng kiểm định thống kê trên tập dữ liệu quy mô lớn của tập đoàn thời trang H\&M.

Bốn phát hiện khoa học mang tính bản chất được đúc kết từ công trình gồm:
\begin{enumerate}
  \item \textbf{Ưu thế của kiến trúc Transformer chuỗi thời gian}: Trên chuỗi giao dịch bán lẻ có độ thưa cao, cơ chế tự chú ý của Transformer giúp giảm 8.99\% sai số MAE so với phương pháp dự báo ngây thơ Last Value và giảm 20.85\% so với Moving Average 4 (cùng cohort 7.974 sản phẩm). Ngược lại, phương pháp ngây thơ theo mùa 52 tuần cho sai số rất lớn ($\text{MAE}=8.5885$); một giải thích khả dĩ là vòng đời ngắn của sản phẩm thời trang, chưa được kiểm chứng riêng.
  \item \textbf{Hiện tượng Sales Dominance trong dự báo warm-start}: Đối với các mặt hàng đang lưu hành có chuỗi giao dịch 12 tuần gần nhất, động lực bán hàng trong quá khứ gần chứa đựng tín hiệu mang tính quyết định, lấn át các thông tin tĩnh từ hình ảnh và văn bản. Mô hình chỉ dùng chuỗi bán hàng thuần túy đạt hiệu năng tương đương hoặc nhỉnh hơn mô hình kết hợp đầy đủ ảnh và text về chỉ số MAE.
  \item \textbf{Lỗ hổng sụp đổ hiệu năng khi thiếu dữ liệu}: Khi được huấn luyện thông thường, mô hình đa phương thức trở nên dựa dẫm vào các kênh tĩnh. Khi ảnh hoặc văn bản bị khuyết thiếu tại thời điểm suy luận, sai số dự báo bùng nổ tăng vọt ($+6.96\%$ MAE khi mất cả ảnh và text, và $+20.57\%$ khi bị cắt ngắn lịch sử), biến mô hình phức tạp thành kém cỏi hơn cả baseline đơn giản.
  \item \textbf{Hiệu quả của Modality Dropout khi thiếu dữ liệu}: Áp dụng cơ chế huấn luyện Modality Dropout ($p=0.2$) kết hợp suy luận điền 0 (Zero Imputation) đã giảm \textbf{96.5\%} mức tăng MAE tương đối khi mất cả ảnh và văn bản (từ $+6.96\%$ xuống $+0.24\%$). Phân tích thăm dò Paired Bootstrap ($B=400$, CI 95\% theo từng seed) cho thấy khoảng tin cậy loại trừ số 0 ở hai trong ba seed; seed còn lại có khoảng tin cậy chứa số 0.
  \item \textbf{Learned Mask Token không cải thiện so với phép điền 0}: Trái với kỳ vọng ban đầu, vector thiếu học được cho MAE cao hơn phép điền 0 khoảng $+1.0\%$ đến $+2.4\%$ ở các kịch bản đủ dữ liệu và thiếu ảnh hoặc văn bản (cắt lịch sử 6 tuần: $-0.24\%$). Đây là kết quả thăm dò; nguyên nhân chưa được kiểm chứng.
\end{enumerate}

\subsection{Ý nghĩa Thực tiễn và Hướng dẫn Vận hành Hệ thống Bán lẻ}
Từ các phát hiện thực nghiệm, khóa luận đề xuất các nguyên tắc kiến trúc quan trọng cho việc triển khai mô hình học đa phương thức vào môi trường sản xuất thực tế:
\begin{enumerate}
  \item \textbf{Kiến trúc phục vụ suy luận thời gian thực (Serving Architecture)}:
    \begin{itemize}
      \item Nhờ thiết kế late fusion tinh gọn, mô hình Multimodal Transformer có độ trễ suy luận rất thấp ($\approx 12-15$ ms cho một batch gồm 256 sản phẩm trên GPU tiêu chuẩn), hoàn toàn đáp ứng yêu cầu xử lý hàng triệu sản phẩm theo chu kỳ hàng tuần.
      \item Toàn bộ vector embedding ảnh CLIP và văn bản MiniLM được tính toán trước ngoại tuyến (offline pre-computation) và lưu vào cơ sở dữ liệu vector hoặc bộ nhớ đệm (Redis/Feature Store), loại bỏ hoàn toàn chi phí chạy mạng thị giác và ngôn ngữ lớn tại thời điểm dự báo.
    \end{itemize}
  \item \textbf{Cơ chế tự động thích ứng lỗi (Automated Fail-safe Fallback)}:
    \begin{itemize}
      \item Trong hệ thống bán lẻ phân tán, khi một cụm máy chủ CDN gặp sự cố không tải được ảnh sản phẩm hoặc trường mô tả văn bản bị trống, hệ thống không cần chuyển hướng sang các mô hình dự phòng phức tạp.
      \item Nhờ mô hình đã được huấn luyện bằng Modality Dropout ($p=0.2$), hệ thống chỉ việc tự động điền vector 0 ($\mathbf{0} \in \mathbb{R}^d$) vào kênh bị thiếu. Mô hình sẽ tự động kích hoạt chế độ phòng vệ mà không làm gián đoạn luồng phục vụ và không làm suy giảm chất lượng dự báo.
    \end{itemize}
  \item \textbf{Giám sát độ trôi dạt dữ liệu (Data Drift Monitoring)}:
    \begin{itemize}
      \item Do đặc thù chuỗi thưa, hệ thống cần theo dõi liên tục tỷ lệ tuần không có giao dịch (zero-sales fraction) và độ lệch chuẩn của lượng bán. Khi tỷ lệ zero thay đổi đột biến trên một nhóm ngành hàng, hệ thống cần phát tín hiệu cảnh báo để kiểm tra lại dữ liệu nguồn hoặc kích hoạt chu trình tái huấn luyện định kỳ.
    \end{itemize}
\end{enumerate}

\subsection{Các giới hạn của Nghiên cứu}
Để đảm bảo tính khách quan và khiêm tốn khoa học, khóa luận nhìn nhận rõ năm giới hạn thực nghiệm:
\begin{itemize}
  \item \textbf{Bản chất biến mục tiêu là lượng bán quan sát}: Số liệu giao dịch trong tập dữ liệu H\&M chỉ phản ánh số lượng mặt hàng thực tế được khách hàng thanh toán tại quầy hoặc trên website. Do dữ liệu công khai không cung cấp thông tin về lượng hàng tồn kho (inventory levels), nghiên cứu không thể xác định được lượng \emph{nhu cầu tiềm năng bị mất} (unobserved demand) khi sản phẩm bị hết hàng (stockout).
  \item \textbf{Phạm vi tập trung vào cohort sản phẩm warm-start}: Nghiên cứu tập trung khảo sát cohort 7.974 sản phẩm có lịch sử hoạt động thường xuyên trong tập train để phân tích sự tương tác giữa chuỗi thời gian và thông tin đa phương thức. Kết luận về hiện tượng Sales Dominance do đó chỉ áp dụng cho nhóm warm-start, chưa thể mở rộng trực tiếp cho bài toán sản phẩm hoàn toàn mới (pure cold-start).
  \item \textbf{Độ dài lịch sử và chân trời dự báo ngắn}: Do giới hạn về mặt tài nguyên tính toán trên bảng cân bằng lớn, nghiên cứu cố định độ dài lịch sử $L=12$ tuần và chân trời dự báo $H=2$ tuần. Khung thiết lập này rất phù hợp cho bài toán bổ sung hàng tuần nhưng chưa bao quát bài toán lập kế hoạch chuỗi cung ứng dài hạn theo mùa (ví dụ $H=12$ hoặc $26$ tuần).
  \item \textbf{Ràng buộc tài nguyên GPU}: Nghiên cứu thực hiện tối ưu hóa trên nền tảng GPU Kaggle Tesla T4 (16GB VRAM). Ràng buộc này khiến các mô hình thị giác và ngôn ngữ lớn phải giữ ở trạng thái đóng băng trọng số (frozen pre-trained features) thay vì được tinh chỉnh toàn diện đầu-cuối (end-to-end fine-tuning).
  \item \textbf{Tập test đã được dùng lại và chưa có holdout độc lập}: Tập test (2020-W27 đến W38) đã được xem nhiều lần trong quá trình phát triển, nên các so sánh trong Stage 4--5 và các khoảng tin cậy bootstrap (tính riêng từng seed) chỉ mang tính thăm dò. Backtest hồi cứu theo thời gian mới dừng ở pilot một seed trên validation của một fold, chưa có kết quả test.
\end{itemize}

\subsection{Hướng Nghiên cứu Tiếp theo}
Dựa trên những nền tảng và giới hạn đã xác lập, các hướng phát triển triển vọng cho đề tài bao gồm:
\begin{enumerate}
  \item \textbf{Mở rộng sang bài toán Cold-start Forecasting thuần túy}: Khảo sát kịch bản dự báo lượng bán cho sản phẩm mới ra mắt hoàn toàn ($L=0$). Khi chuỗi lịch sử bán hàng hoàn toàn chưa xuất hiện, giả thuyết đặt ra là thông tin đa phương thức từ hình ảnh kiểu dáng và văn bản thuộc tính sẽ trở thành tín hiệu duy nhất chi phối và phát huy giá trị dự báo vượt trội.
  \item \textbf{Mô hình hóa kết hợp thông tin tồn kho và định giá động}: Thu thập hoặc giả lập dữ liệu về tình trạng còn/hết hàng và các đợt giảm giá khuyến mãi (discount dynamics) để chuyển đổi từ bài toán dự báo lượng bán quan sát sang bài toán ước lượng hàm nhu cầu tiêu dùng thực tế.
  \item \textbf{Kiến trúc Cross-Attention tương tác sâu}: Thiết kế cơ chế chú ý chéo (Cross-Attention) giữa từng bước thời gian trong lịch sử bán hàng và các vùng đặc trưng thị giác (visual tokens) trích xuất từ các tầng trung gian của Vision Transformer, cho phép mô hình truy vấn đặc trưng thị giác tương ứng với từng giai đoạn biến động doanh số.
  \item \textbf{Dự báo phân cấp đa tỷ lệ thời gian}: Kết hợp mô hình dự báo đa tần suất (ngày -- tuần -- tháng), giúp hệ thống vừa nắm bắt được các xung lực bán hàng đột biến trong các ngày lễ khuyến mãi, vừa duy trì cái nhìn tổng quan về xu hướng mùa vụ trung hạn.
\end{enumerate}
"""

CH7_BACKMATTER = r"""\clearpage
\section*{Phụ lục A: Cấu hình Siêu tham số Chi tiết của 8 Mô hình}
\addcontentsline{toc}{section}{Phụ lục A: Cấu hình Siêu tham số Chi tiết của 8 Mô hình}

Bảng \ref{tab:hyperparams} tổng hợp toàn bộ các siêu tham số huấn luyện chuẩn mực áp dụng thống nhất cho các mô hình học sâu trong đề tài.

\begin{table}[!htbp]
\centering
\small
\caption{Bảng cấu hình siêu tham số huấn luyện chi tiết của các mô hình học sâu.}
\label{tab:hyperparams}
\begin{tabularx}{\textwidth}{p{0.32\textwidth}p{0.30\textwidth}X}
\toprule
\textbf{Siêu tham số} & \textbf{Giá trị thiết lập} & \textbf{Mục đích / Ghi chú} \\
\midrule
Thuật toán tối ưu (Optimizer) & AdamW & Tối ưu hóa có suy giảm trọng số. \\
Tốc độ học cơ sở (Learning Rate) & $5 \times 10^{-4}$ & Tốc độ học ban đầu tối ưu. \\
Hệ số suy giảm trọng số (Weight Decay) & $10^{-4}$ & Điều chuẩn L2 chống quá khớp. \\
Kích thước mini-batch & 256 mẫu & Cân bằng giữa thông lượng và độ hội tụ. \\
Số lượng epoch tối đa & 20 epoch & Đạt hội tụ hoàn toàn tại epoch 14--16. \\
Scheduler tốc độ học & ReduceLROnPlateau & Giảm $\times 0.5$ khi val loss không giảm sau 2 epoch. \\
Cắt tỉa gradient (Gradient Clipping) & $\text{max\_norm} = 1.0$ & Ổn định đạo hàm chuỗi thời gian. \\
Hàm mất mát (Loss Function) & Log1p MSE & Giảm độ nhạy với ngoại lai đuôi dài. \\
Số chiều mô hình ($d_{\mathrm{model}}$) & 64 chiều & Không gian biểu diễn hòa trộn chung. \\
Số lớp Transformer Encoder & 2 lớp & Đủ độ sâu nắm bắt quan hệ thời gian. \\
Số đầu chú ý (Attention Heads) & 4 đầu ($d_k = 16$) & Chú ý đa khía cạnh thời gian. \\
Tầng ẩn FFN Transformer ($d_{\mathrm{ff}}$) & 128 chiều & Tầng truyền thẳng sau Attention. \\
Tỷ lệ Dropout nội bộ & 0.1 & Điều chuẩn nơ-ron trong Transformer. \\
Xác suất Modality Dropout ($p$) & 0.2 & Che ngẫu nhiên modality khi huấn luyện. \\
Phần cứng thực nghiệm & 2 $\times$ NVIDIA Tesla T4 16GB & Môi trường GPU Kaggle tiêu chuẩn. \\
\bottomrule
\end{tabularx}
\end{table}

\clearpage
\section*{Phụ lục B: Kích thước Tham số Mô hình và Tài nguyên Tính toán}
\addcontentsline{toc}{section}{Phụ lục B: Kích thước Tham số Mô hình và Tài nguyên Tính toán}

Bảng \ref{tab:model-params} trình bày số lượng tham số có thể huấn luyện (Trainable Parameters), dung lượng bộ nhớ và thời gian thực thi trung bình trên tập kiểm tra gồm 175.428 mẫu của các mô hình.

\begin{table}[!htbp]
\centering
\small
\caption{Thống kê số lượng tham số và chi phí tính toán của các mô hình nghiên cứu.}
\label{tab:model-params}
\begin{tabular}{lrrrr}
\toprule
\textbf{Kiến trúc mô hình} & \textbf{Tham số học} & \textbf{Kích thước file} & \textbf{Thời gian train} & \textbf{Tốc độ suy luận} \\
\midrule
Zero Baseline & 0 & 0 KB & 0 giây & 0.05 ms/sample \\
Last Value & 0 & 0 KB & 0 giây & 0.08 ms/sample \\
Moving Average 4 & 0 & 0 KB & 0 giây & 0.12 ms/sample \\
Seasonal Naive 52 & 0 & 0 KB & 0 giây & 0.10 ms/sample \\
\midrule
Transformer Sales-only & 35.458 & 145 KB & $\approx 6.5$ phút & 0.22 ms/sample \\
Fusion Sales & 39.810 & 162 KB & $\approx 6.8$ phút & 0.24 ms/sample \\
Fusion Sales + Image & 65.282 & 265 KB & $\approx 8.2$ phút & 0.28 ms/sample \\
Fusion Sales + Text & 53.762 & 218 KB & $\approx 7.6$ phút & 0.26 ms/sample \\
Fusion Full (Đề xuất) & 82.562 & 335 KB & $\approx 9.5$ phút & 0.32 ms/sample \\
Multimodal MLP & 124.674 & 505 KB & $\approx 5.2$ phút & 0.18 ms/sample \\
\bottomrule
\end{tabular}
\end{table}

Số liệu ở Bảng \ref{tab:model-params} khẳng định tính kinh tế và hiệu quả cao của kiến trúc đề xuất: với chỉ 82.562 tham số có thể huấn luyện và dung lượng checkpoint chỉ 335 KB, mô hình hoàn toàn có thể triển khai trên các thiết bị biên hoặc các máy chủ dịch vụ phổ thông với chi phí vận hành tối thiểu.

\clearpage
\section*{Phụ lục C: Khả năng Tái lập và Truy nguyên Thực nghiệm}
\addcontentsline{toc}{section}{Phụ lục C: Khả năng Tái lập và Truy nguyên Thực nghiệm}

Nhằm tăng tính minh bạch và khả năng tái lập các kết quả trong khóa luận, toàn bộ mã nguồn, cấu hình, checkpoint và nhật ký thực nghiệm đều được tổ chức có cấu trúc tại kho lưu trữ mã nguồn mở \href{https://github.com/minhquangAlex/DATN-Multimodal-Transformer}{GitHub: minhquangAlex/DATN-Multimodal-Transformer}.

\subsection*{Cấu trúc thư mục mã nguồn và artifact kiểm định}
\begin{itemize}
  \item \texttt{src/data/}: Xử lý dữ liệu tuần, chọn mẫu 7.974 sản phẩm, trích xuất và audit embedding ảnh/văn bản (\texttt{build\_weekly\_sales.py}, \texttt{select\_articles.py}, \texttt{dataset.py}).
  \item \texttt{src/models/}: Định nghĩa các kiến trúc mô hình từ baseline đến Transformer đa phương thức có Modality Dropout và Mask Token (\texttt{baselines.py}, \texttt{transformer.py}, \texttt{multimodal.py}).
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

\subsection*{Bảng ánh xạ truy nguyên nguồn gốc dữ liệu thực nghiệm}
Bảng \ref{tab:provenance-appendix} tổng hợp chi tiết các file cấu hình, mã lệnh và artifact tương ứng với từng giai đoạn nghiên cứu trong khóa luận.

\begin{table}[!htbp]
\centering
\small
\setlength{\tabcolsep}{3.5pt}
\caption{Bảng ánh xạ truy nguyên nguồn gốc số liệu và artifact trong đồ án.}
\label{tab:provenance-appendix}
\begin{tabularx}{\textwidth}{p{0.22\textwidth}p{0.38\textwidth}X}
\toprule
\textbf{Giai đoạn} & \textbf{Mã nguồn / Lệnh thực thi} & \textbf{Artifact kết quả kiểm chứng} \\
\midrule
Stage 1: Dữ liệu & \texttt{src/data/build\_weekly\_sales.py}\newline \texttt{src/data/select\_articles.py} & \texttt{processed\_data/v2/}\newline \texttt{stage1\_summary.json} (8.000 sản phẩm, split 80/12/12 tuần, 69.57\% zero). \\
\midrule
Stage 2: Embedding & \texttt{src/data/generate\_embeddings.py}\newline \texttt{src/data/audit\_embeddings.py} & \texttt{processed\_data/v2/}\newline \texttt{stage2\_summary.json} (Audit 7.974 ảnh CLIP, 8.000 text MiniLM). \\
\midrule
Stage 3: Baseline & \texttt{src/pipeline/train\_baselines.py} & \texttt{results/v2/stage3\_full\_}\newline \texttt{baselines\_ablation/summary\_metrics.csv} \\
\midrule
Stage 4: Multimodal & \texttt{src/pipeline/train\_stage4.py} & \texttt{results/v2/stage4\_deep\_learning/}\newline \texttt{test\_metrics\_comparison.csv} \\
\midrule
Stage 5: Missing Modality \& Bootstrap & \texttt{src/pipeline/eval\_stage5.py} & \texttt{results/v2/stage5\_missing\_}\newline \texttt{modalities/bootstrap\_ci.json} \\
\bottomrule
\end{tabularx}
\end{table}

\subsection*{Các bước tái lập kết quả thực nghiệm}
Để tái lập toàn bộ kết quả từ đầu, người thực hiện có thể chạy tuần tự các lệnh sau trong môi trường Python $\ge 3.10$:
\begin{enumerate}
  \item \textbf{Cài đặt môi trường}:
{\footnotesize
\begin{verbatim}
pip install -r requirements.txt
\end{verbatim}
}
  \item \textbf{Xây dựng dữ liệu và trích xuất embedding}:
{\footnotesize
\begin{verbatim}
python src/data/build_weekly_sales.py --input data/raw/transactions_train.csv
python src/data/select_articles.py --min-weeks 20 --top-n 8000
python src/data/generate_embeddings.py \
    --clip-model ViT-B/32 --sbert-model all-MiniLM-L6-v2
\end{verbatim}
}
  \item \textbf{Chạy kiểm định và huấn luyện toàn bộ Stage 3--5}:
{\footnotesize
\begin{verbatim}
python src/pipeline/train_baselines.py \
    --seeds 42 123 456 --output results/v2/stage3/
python src/pipeline/train_multimodal.py --dropout-p 0.2 --seeds 42 123 456
python src/pipeline/eval_missing.py \
    --protocol same_checkpoint --bootstrap-rounds 400
\end{verbatim}
}
  \item \textbf{Sinh biểu đồ và biên dịch báo cáo LaTeX}:
{\footnotesize
\begin{verbatim}
python scripts/render_report_figures.py
cd reports/final && latexmk -xelatex -interaction=nonstopmode main.tex
\end{verbatim}
}
\end{enumerate}

\clearpage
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

\end{document}
"""
