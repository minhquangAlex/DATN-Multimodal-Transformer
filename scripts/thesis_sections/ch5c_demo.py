CH5C_DEMO = r"""
% ==================== CHƯƠNG VII: HỆ THỐNG MINH HỌA ====================
\section{Hệ thống Minh họa}
\label{chap:demo}

\subsection{Mục tiêu và phạm vi}
Để kết quả thực nghiệm có thể được quan sát trực tiếp, đồ án xây dựng một ứng dụng web nhỏ chạy trên máy cục bộ. Ứng dụng cho phép chọn một sản phẩm, giả lập việc thiếu dữ liệu và xem dự báo hai tuần kế tiếp của các mô hình đã huấn luyện thay đổi ra sao. Đây là công cụ \emph{minh họa} trên dữ liệu lịch sử của tập test, không phải hệ thống dự báo vận hành thực tế: ứng dụng không nhận dữ liệu bán hàng mới, không huấn luyện lại mô hình, và không có chức năng quản lý người dùng hay cơ sở dữ liệu.

Các chức năng chính gồm:
\begin{itemize}
  \item Chọn sản phẩm theo nhóm hàng, theo tên hoặc mã, qua dải ảnh các sản phẩm bán chạy, hoặc ngẫu nhiên; chọn một trong 11 mốc dự báo của tập test.
  \item Chọn một trong bảy tình huống đã được đánh giá ở Chương V: đủ dữ liệu; mất ảnh; mất mô tả; mất cả hai; lịch sử còn 9, 6 hoặc 3 tuần. Khi chọn tình huống mất ảnh hoặc mất mô tả, thẻ thông tin sản phẩm làm mờ ảnh hoặc gạch mờ văn bản tương ứng để thể hiện rõ phần thông tin bị ẩn khỏi mô hình.
  \item Ở tab dự báo, so sánh tối đa năm mô hình (mặc định bật bốn mô hình đại diện): Fusion Sales (``Chỉ lịch sử bán''), Fusion Full không Dropout (``Đa phương thức cơ bản''), ``Dropout 0.2'', ``Dropout 0.3'' và ``Mask học được''. Tab kết quả toàn tập test có thêm Sales Transformer làm mốc so sánh.
  \item Ẩn hoặc hiện giá trị thực tế để đối chiếu, và vẽ đường dự báo của một mô hình tự chọn ngay trên biểu đồ lịch sử bán.
  \item Tra cứu kết quả trên toàn tập test theo từng câu hỏi (tóm tắt, xếp hạng, mức suy giảm khi thiếu dữ liệu, độ tin cậy của khác biệt, bảng số).
  \item Chuyển đổi giao diện giữa tiếng Việt và tiếng Anh. Ở chế độ tiếng Việt, nhóm hàng, loại hàng, màu và dòng hàng được dịch cho mọi sản phẩm; mô tả chi tiết mới được dịch cho các sản phẩm có ảnh cục bộ. Bản dịch chỉ dùng để hiển thị, mô hình vẫn dùng embedding của mô tả gốc tiếng Anh.
\end{itemize}

\subsection{Kiến trúc}
Ứng dụng được viết bằng Python với thư viện Streamlit cho giao diện và Plotly cho biểu đồ, chạy suy luận trên CPU (khởi chạy bằng lệnh \texttt{streamlit run demo/app.py} sau khi cài đặt \texttt{requirements-demo.txt}). Luồng xử lý được tóm tắt ở Hình~\ref{fig:demo-arch}.

\begin{figure}[!htbp]
\centering
\resizebox{\textwidth}{!}{%
\begin{tikzpicture}[every node/.style={font=\footnotesize,align=center},
  box/.style={draw=hcmutblue,fill=blue!6,rounded corners,minimum width=3.4cm,minimum height=1.25cm},
  arrow/.style={->,thick}]
  \node[box] (data) at (0,0) {Dữ liệu đã xử lý\\embedding ảnh, văn bản\\15 checkpoint (5 mô hình $\times$ 3 seed)};
  \node[box] (core) at (5.6,0) {\texttt{demo/core.py}\\kiểm hash, nạp mô hình,\\che dữ liệu, suy luận};
  \node[box] (app) at (10.8,0) {\texttt{demo/app.py}\\giao diện Streamlit\\\texttt{overall.py}, \texttt{i18n.py}};
  \node[box] (user) at (15.2,0) {Trình duyệt\\của người dùng};
  \draw[arrow] (data) -- (core);
  \draw[arrow] (core) -- (app);
  \draw[arrow,<->] (app) -- (user);
\end{tikzpicture}}
\caption{Kiến trúc hệ thống minh họa.}
\label{fig:demo-arch}
\end{figure}

Phần suy luận dùng lại chính mã đánh giá của đồ án (lớp nạp dữ liệu, kiến trúc mô hình và bước che dữ liệu theo kịch bản), nên cách xử lý thiếu dữ liệu trong ứng dụng giống hệt cách đã đánh giá ở Chương V. Khi khởi động, ứng dụng kiểm tra sự tồn tại của các tệp dữ liệu và checkpoint cục bộ, đối chiếu mã băm SHA-256 của dữ liệu và embedding với cấu hình của từng lần huấn luyện và báo lỗi rõ ràng nếu thiếu tệp hoặc không khớp mã băm. Dự báo hiển thị là trung bình của ba seed, kèm thanh sai số thể hiện khoảng giữa giá trị nhỏ nhất và lớn nhất của ba seed.

\subsection{Giao diện và luồng sử dụng}
Ở tab dự báo, người dùng thao tác theo ba bước: chọn sản phẩm (Hình~\ref{fig:demo-select}), chọn tình huống thiếu dữ liệu và mô hình, rồi đọc kết quả (Hình~\ref{fig:demo-forecast}). Phần kết quả gồm hai biểu đồ: biểu đồ lịch sử bán đặt đường dự báo của một mô hình cạnh đường thực tế, và biểu đồ cột so sánh mọi mô hình đang chọn ở hai tuần dự báo. Việc tách hai biểu đồ giúp các đường không chồng lên nhau khi so sánh nhiều mô hình.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.72\textwidth]{assets/demo_select.png}
\caption{Bước chọn sản phẩm và mốc dự báo, giao diện tiếng Việt. Ảnh sản phẩm lấy từ bộ dữ liệu H\&M \cite{kaggle2022hm}.}
\label{fig:demo-select}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.82\textwidth]{assets/demo_forecast.png}
\caption{Kết quả khi lịch sử chỉ còn 3 tuần: phần bị che nằm trong vùng đỏ; đường xanh là dự báo của mô hình được chọn (ở đây là Dropout 0.2), đường đỏ chấm là thực tế. Thanh sai số trên biểu đồ cột là khoảng nhỏ nhất--lớn nhất của ba seed; mỗi thẻ ghi tổng dự báo hai tuần, mức thay đổi so với đủ dữ liệu và sai số trung bình mỗi tuần trên mẫu đang xem.}
\label{fig:demo-forecast}
\end{figure}

Ví dụ ở Hình~\ref{fig:demo-forecast} cho thấy vì sao không nên đánh giá mô hình chỉ qua một sản phẩm đơn lẻ: thứ tự sai số trên một mẫu cụ thể có thể khác thứ tự trung bình trên toàn tập test ở kịch bản còn 3 tuần (Bảng~\ref{tab:supp-three-models}). Vì vậy ứng dụng nhắc người dùng chuyển sang tab kết quả toàn tập test trước khi kết luận.

Tab này chỉ đọc kết quả đã lưu, không tính lại. Phần tóm tắt (Hình~\ref{fig:demo-summary}) trả lời ba câu hỏi bằng lời, dựa trên paired block bootstrap của từng seed: một mô hình chỉ được ghi là ``tốt hơn rõ ràng'' hoặc ``kém hơn rõ ràng'' khi khoảng tin cậy 95\% của chênh lệch MAE nằm hẳn về một phía của số 0 ở cả ba seed. Các nhãn này chỉ nói về đúng cặp mô hình và kịch bản được nêu, chưa hiệu chỉnh đa kiểm định và mang tính thăm dò. Mục bảng số (Hình~\ref{fig:demo-overall}) cho xem toàn bộ MAE, kèm lựa chọn RMSE, wMAPE và nhóm sản phẩm còn bán hoặc đã ngừng bán.

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.62\textwidth]{assets/demo_summary.png}
\caption{Phần tóm tắt của tab kết quả toàn tập test. Ưu thế của mask học được ở kịch bản còn 3 tuần là so với Sales Transformer và đi kèm sai số cao hơn khi đủ dữ liệu.}
\label{fig:demo-summary}
\end{figure}

\begin{figure}[!htbp]
\centering
\includegraphics[width=0.95\textwidth]{assets/demo_overall.png}
\caption{Mục bảng số: MAE trung bình ba seed theo từng tình huống; trục tung của biểu đồ bắt đầu từ $0.85$ nên khoảng chênh trông lớn hơn thực tế.}
\label{fig:demo-overall}
\end{figure}

\subsection{Kiểm chứng và hạn chế}
Tính đúng đắn của phần suy luận được kiểm bằng tập lệnh \texttt{python demo/check\_demo.py}: chạy các mô hình của ứng dụng trên toàn bộ 175\,428 dự báo test ở ba kịch bản (đủ dữ liệu, mất ảnh và văn bản, còn 3 tuần) và so với kết quả đã lưu. Với 14 cặp mô hình--kịch bản có số đối chiếu, MAE lệch nhiều nhất $7.1 \times 10^{-8}$.

Hệ thống có các hạn chế sau: (i) chỉ làm việc với 7\,974 sản phẩm của cohort và 11 mốc dự báo của tập test; (ii) chỉ có các tình huống thiếu dữ liệu đã đánh giá, và giả lập bằng cách che đầu vào chứ không phải dữ liệu thiếu phát sinh tự nhiên; (iii) chỉ tải ảnh cục bộ cho một phần sản phẩm bán chạy để hiển thị, ảnh hiển thị không ảnh hưởng đến dự báo vì mô hình dùng embedding đã trích sẵn; (iv) chưa được thử nghiệm với người dùng thực tế; (v) chỉ chạy cục bộ và không được công khai trên Internet, vì điều lệ cuộc thi cung cấp bộ dữ liệu H\&M không cho phép phân phối lại dữ liệu \cite{kaggle2022hm}.
"""
