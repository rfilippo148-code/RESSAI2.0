from decimal import Decimal
import pytest
from app.ai_manager import (
    AIModelProfile,
    NoEligibleModel,
    estimate_max_cost_eur,
    select_model,
)

def profile(**overrides):
    values = {
        "alias": "eu-general",
        "provider": "provider-a",
        "tasks": ["analysis"],
        "capabilities": ["text", "reasoning"],
        "quality_score": 4,
        "input_cost_eur_per_million": "1.00",
        "output_cost_eur_per_million": "3.00",
        "max_input_tokens": 20000,
        "max_output_tokens": 4000,
        "data_region": "eu",
        "enabled": True,
    }
    values.update(overrides)
    return AIModelProfile.model_validate(values)

def test_ai_router_selects_cheapest_eu_model_that_meets_quality_and_capabilities():
    cheap = profile(alias="cheap", quality_score=3, input_cost_eur_per_million="0.10")
    strong = profile(alias="strong", quality_score=5, input_cost_eur_per_million="1.00")
    non_eu = profile(alias="non-eu", data_region="us", input_cost_eur_per_million="0.01")
    selected = select_model(
        [strong, non_eu, cheap],
        task="analysis",
        required_capabilities={"text", "reasoning"},
        min_quality=3,
        estimated_input_tokens=1000,
        max_output_tokens=1000,
    )
    assert selected.alias == "cheap"

def test_ai_router_rejects_non_eu_or_insufficient_quality_models():
    non_eu = profile(alias="non-eu", data_region="us")
    with pytest.raises(NoEligibleModel):
        select_model(
            [non_eu],
            task="analysis",
            required_capabilities={"text"},
            min_quality=4,
            estimated_input_tokens=1000,
            max_output_tokens=1000,
        )

def test_ai_router_reserves_conservative_maximum_token_cost():
    route = profile(
        input_cost_eur_per_million="2.00",
        output_cost_eur_per_million="4.00",
    )
    assert estimate_max_cost_eur(
        route, estimated_input_tokens=1000, max_output_tokens=500
    ) == Decimal("0.004")
