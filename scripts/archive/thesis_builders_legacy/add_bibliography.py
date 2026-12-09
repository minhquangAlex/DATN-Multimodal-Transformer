from pathlib import Path

MAIN_TEX_PATH = Path(r'd:\DATN\reports\final\main.tex')
with open(MAIN_TEX_PATH, 'r', encoding='utf-8') as f:
    text = f.read()

bib_text = r"""
\begin{thebibliography}{99}
\bibitem{lim2021temporal}
Bryan Lim, Sercan {\"O}. Ar{\i}k, Nicolas Loeff, and Tomas Pfister.
\newblock Temporal fusion transformers for interpretable multi-horizon time series forecasting.
\newblock {\em International Journal of Forecasting}, 37(4):1748--1764, 2021.

\bibitem{radford2021learning}
Alec Radford, Jong~Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, et~al.
\newblock Learning transferable visual models from natural language supervision.
\newblock In {\em International Conference on Machine Learning (ICML)}, pages 8748--8763. PMLR, 2021.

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

\bibitem{kaggle2022hm}
H\&M Group and Kaggle.
\newblock H\&M personalized fashion recommendations competition.
\newblock \url{https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations}, 2022.
\end{thebibliography}

\end{document}
"""

if r'\begin{thebibliography}' not in text:
    text = text.replace(r'\end{document}', bib_text)
    with open(MAIN_TEX_PATH, 'w', encoding='utf-8') as f:
        f.write(text)
    print("Added bibliography successfully!")
else:
    print("Bibliography already exists.")
