"""Optional FLARE simulator executor. Fixed synthetic coefficient only."""
import numpy as np
from nvflare.apis.dxo import DXO, DataKind, MetaKey
from nvflare.apis.executor import Executor


class FixedReply(Executor):
    def __init__(self, skew=False):
        super().__init__()
        self.skew = skew

    def execute(self, task_name, shareable, fl_ctx, abort_signal):
        name = fl_ctx.get_identity_name()
        value = {"site-1": .50, "site-2": .45, "site-3": .38}[name]
        steps = 100 if self.skew and name == "site-1" else 1
        return DXO(DataKind.WEIGHTS, {"w": np.array([value])},
                   {MetaKey.NUM_STEPS_CURRENT_ROUND: steps}).to_shareable()
