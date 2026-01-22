def structural_hamming_distance(G_true, G_pred):
    edges_true = set(G_true.edges())
    edges_pred = set(G_pred.edges())
    return len(edges_true.symmetric_difference(edges_pred))

def edge_scores(G_true, G_pred):
    E_true = set(G_true.edges())
    E_pred = set(G_pred.edges())

    TP = len(E_true & E_pred)
    FP = len(E_pred - E_true)
    FN = len(E_true - E_pred)

    precision = TP / (TP + FP) if TP + FP else 0.0
    recall = TP / (TP + FN) if TP + FN else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    return precision, recall, f1
