"""Exercise the FLARE 2.9.1 controller without starting a simulator."""
from math import isclose
from unittest.mock import Mock

from flare_client import FixedReply
from nvflare.apis.dxo import from_shareable
from nvflare.app_common.abstract.fl_model import FLModel
from nvflare.app_common.aggregators.weighted_aggregation_helper import (
    WeightedAggregationHelper,
)
from nvflare.app_common.workflows.fedavg import FedAvg


def trial(skew):
    counts = {"site-1": 400, "site-2": 600, "site-3": 1000}
    controller = FedAvg(num_clients=3, num_rounds=1, persistor_id="",
                        model={"w": .4}, aggregation_weights=counts)
    # Initialize the streaming accumulator normally installed by run().
    controller._aggr_helper = WeightedAggregationHelper()
    controller._expected_count = len(counts)
    executor = FixedReply(skew)
    for name in counts:
        context = Mock()
        context.get_identity_name.return_value = name
        reply = from_shareable(executor.execute("train", None, context, None))
        model = FLModel(params=reply.data, meta={**reply.meta, "client_name": name})
        if not controller._aggregate_one_result(model):
            raise RuntimeError("Controller rejected a synthetic reply")
    return float(controller._get_aggregated_result().params["w"][0])


if __name__ == "__main__":
    for changed, expected in [(False, .425), (True, 20650 / 41600)]:
        actual = trial(changed)
        print(f"Skewed steps={changed}, coefficient={actual:.8f}")
        if not isclose(actual, expected, abs_tol=1e-7):
            raise SystemExit("Weighting behavior changed, review the integration")
