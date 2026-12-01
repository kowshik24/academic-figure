# Venue sizes

Prefer `figtool.py measure main.tex`: it reads the user's actual template. Templates change yearly; this table is the fallback.

| Venue | Full width | One column | Maths option | Source |
|---|---|---|---|---|
| NeurIPS, ICLR | 5.50in / 13.97cm | same | times | measured, 2025 / 2026 template |
| COLM | 5.50in / 13.97cm | same | times (Palatino body) | measured, 2025 |
| ICML | 6.75in / 17.14cm | 3.25in / 8.25cm | times | measured, 2026 |
| CVPR, ICCV, WACV | 6.875in / 17.46cm | 3.28in / 8.33cm | times | measured, CVPR author kit; ICCV and WACV follow it |
| ECCV, MICCAI, LNCS | 4.80in / 12.20cm | same | cm (times if the draft loads Times) | measured, ECCV 2026 and llncs |
| AAAI | 7.00in / 17.78cm | 3.31in / 8.41cm | times | measured, 2026 |
| ACL, EMNLP, NAACL, EACL | 6.30in / 16.00cm | 3.03in / 7.70cm | times | measured, acl-style-files |
| IEEE conf. / journal (ICRA, IROS, TPAMI) | 7.14in / 18.14cm | 3.49in / 8.86cm | times | measured, IEEEtran |
| IJCAI | 7.00in / 17.78cm | 3.375in / 8.57cm | times | measured, IJCAI 2027 kit |
| ACM sigconf (KDD, WWW, MM, SIGIR) | 7.00in / 17.79cm | 3.34in / 8.48cm | times | measured, acmart |
| AISTATS | 6.75in / 17.14cm | 3.25in / 8.25cm | cm | measured, 2026 |
| UAI | 6.75in / 17.14cm | 3.25in / 8.25cm | times | measured, 2026 |
| JMLR | 6.00in / 15.24cm | same | cm | measured, jmlr2e |
| TMLR | 6.50in / 16.51cm | same | cm | measured, tmlr.sty |

Set the bounding box to the cm value. In two-column venues use `figure*` for full width and `figure` for one column; a conceptual teaser at the top right of page 1 is usually one column. Double-blind: no names, logos or identifying images. arXiv accepts the PDF directly.
