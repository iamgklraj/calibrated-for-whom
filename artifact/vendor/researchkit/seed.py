import os
import random

import numpy as np


def set_seed(seed: int) -> None:
    """Seed Python, NumPy, and (if installed) PyTorch."""
    random.seed(seed)
    np.random.seed(seed)
    os.environ["PYTHONHASHSEED"] = str(seed)
    try:
        import torch
    except ImportError:
        return
    torch.manual_seed(seed)
