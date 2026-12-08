# src

`glnn.py` is a plain PyTorch reimplementation of the GLNN Cora transductive pipeline: data cleaning to the largest connected component, the 20 and 30 labels per class split, the SAGE teacher (GCN aggregator, full neighborhoods instead of 5,5 sampling), the MLP and the distilled student, plus the half split used by the extension. Hyperparameters follow the upstream train.conf.yaml. Sealed in results/freeze.json.
