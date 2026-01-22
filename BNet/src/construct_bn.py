import random
import numpy as np
import os

from sympy.logic import simplify_logic

def truth_table_to_logic(parents, truth_table):
    n = len(parents)
    terms = []

    for i, val in enumerate(truth_table):
        if val == 1:
            bits = [(i >> (n-1-j)) & 1 for j in range(n)]
            term_parts = []
            for bit, p in zip(bits, parents):
                term_parts.append(f"X{p}" if bit == 1 else f"~X{p}")
            terms.append("(" + "&".join(term_parts) + ")")

    if not terms:
        return "0"
    
    expression = "|".join(terms)
    simplified = simplify_logic(expression)
    
    if simplified == True:
        return "1"
    elif simplified == False:
        return "0"
    
    return str(simplified).replace("~", "!")


def generate_boolean_network(n_nodes, max_parents=3):
    network = {}

    for i in range(n_nodes):
        num_parents = random.randint(1, min(n_nodes, max_parents))
        parents = random.sample(range(n_nodes), num_parents)
        parents.sort()
        truth_table = np.random.randint(2, size=2**num_parents)
        logic = truth_table_to_logic(parents, truth_table)

        network[i] = {
            "parents": parents,
            "truth_table": truth_table,
            "logic": logic
        }

    return network