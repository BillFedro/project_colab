# import random

# CLASSES = ["Normal", "Gingivitis", "Caries"]

# def predict_dummy():
#     # generate random confidence (mirip softmax)
#     scores = [random.uniform(0.1, 1.0) for _ in CLASSES]
#     total = sum(scores)
#     probs = [s / total for s in scores]

#     result = CLASSES[probs.index(max(probs))]

#     return {
#         "result": result,
#         "normal": round(probs[0], 4),
#         "gingivitis": round(probs[1], 4),
#         "caries": round(probs[2], 4),
#     }

import os

def predict_dummy(filename: str):
    name = filename.lower()

    if "caries" in name:
        return {
            "Normal": 0.05,
            "Gingivitis": 0.15,
            "Caries": 0.80
        }

    elif "gingivitis" in name:
        return {
            "Normal": 0.10,
            "Gingivitis": 0.75,
            "Caries": 0.15
        }

    else:  # normal
        return {
            "Normal": 0.85,
            "Gingivitis": 0.10,
            "Caries": 0.05
        }


