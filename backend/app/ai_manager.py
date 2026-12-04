import json
from dataclasses import dataclass
from decimal import Decimal
from typing import Any
import httpx
from prometheus_client import Counter
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from app.budget import (
    BudgetReservationAlreadyExists,
    reserve_budget,
    release_budget_reservation,
    settle_budget_reservation,
)
from app.core import settings
from app.db import SessionLocal
from app.audit import record_audit_event

class AIConfigurationError(Exception):
    pass

class NoEligibleModel(Exception):
    pass

class AIProviderError(Exception):
    pass

class AIRequestAlreadyProcessed(Exception):
    pass

class AIModelProfile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    alias: str = Field(min_length=1, max_length=100)
    provider: str = Field(min_length=1, max_length=100)
    tasks: list[str] = Field(min_length=1)
    capabilities: list[str] = Field(min_length=1)
    quality_score: int = Field(ge=1, le=5)
    input_cost_eur_per_million: Decimal = Field(ge=0)
    output_cost_eur_per_million: Decimal = Field(ge=0)
    max_input_tokens: int = Field(gt=0)
    max_output_tokens: int = Field(gt=0)
    data_region: str
    enabled: bool = False

@dataclass(frozen=True, slots=True)
class AICompletion:
    content: Any
    model_alias: str
    provider: str
    prompt_tokens: int
    completion_tokens: int
    actual_cost_eur: Decimal
    budget_overrun: bool

def load_model_profiles(raw: str | None = None) -> list[AIModelProfile]:
    try:
        values = json.loads(settings.ai_model_routes_json if raw is None else raw)
    except json.JSONDecodeError as exc:
        raise AIConfigurationError("AI_MODEL_ROUTES_JSON non contiene JSON valido.") from exc
    if not isinstance(values, list):
        raise AIConfigurationError("AI_MODEL_ROUTES_JSON deve essere una lista.")
    try:
        return [AIModelProfile.model_validate(value) for value in values]
    except ValidationError as exc:
        raise AIConfigurationError("Catalogo modelli AI non valido.") from exc

def estimate_max_cost_eur(
    profile: AIModelProfile,
    *,
    estimated_input_tokens: int,
    max_output_tokens: int,
) -> Decimal:
    if estimated_input_tokens <= 0 or estimated_input_tokens > profile.max_input_tokens:
        raise ValueError("Stima token di input fuori dai limiti del modello.")
    if max_output_tokens <= 0 or max_output_tokens > profile.max_output_tokens:
        raise ValueError("Token di output fuori dai limiti del modello.")
    million = Decimal("1000000")
    return (
        Decimal(estimated_input_tokens) * profile.input_cost_eur_per_million
        + Decimal(max_output_tokens) * profile.output_cost_eur_per_million
    ) / million

def select_model(
    profiles: list[AIModelProfile],
    *,
    task: str,
    required_capabilities: set[str],
    min_quality: int,
    estimated_input_tokens: int,
    max_output_tokens: int,
) -> AIModelProfile:
    candidates: list[tuple[Decimal, int, str, AIModelProfile]] = []
    for profile in profiles:
        if not profile.enabled or profile.data_region.lower() != "eu":
            continue
        if task not in profile.tasks or not required_capabilities.issubset(set(profile.capabilities)):
            continue
        if profile.quality_score < min_quality:
            continue
        if estimated_input_tokens > profile.max_input_tokens:
            continue
        if max_output_tokens > profile.max_output_tokens:
            continue
        cost = estimate_max_cost_eur(
            profile,
            estimated_input_tokens=estimated_input_tokens,
            max_output_tokens=max_output_tokens,
        )
        candidates.append((cost, -profile.quality_score, profile.alias, profile))
    if not candidates:
        raise NoEligibleModel("Nessun modello UE abilitato soddisfa i requisiti del task.")
    candidates.sort(key=lambda item: (item[0], item[1], item[2]))
    return candidates[0][3]

async def _audit_uncertain_ai_call(
    *,
    bot_code: str,
    idempotency_key: str,
    profile: AIModelProfile,
    reason: str,
) -> None:
    async with SessionLocal() as session:
        await record_audit_event(
            session,
            actor_type="bot",
            actor_id=bot_code,
            action="ai.call.outcome_uncertain",
            resource_type="ai_request",
            resource_id=idempotency_key,
            outcome="reconciliation_required",
            details={"model_alias": profile.alias, "provider": profile.provider, "reason": reason},
            correlation_id=idempotency_key,
        )
        await session.commit()

AI_CALLS_TOTAL = Counter(
    "ressai_ai_calls",
    "AI calls through the LiteLLM gateway",
    ["bot_code", "provider", "model_alias", "outcome"],
)
AI_COST_EUR_TOTAL = Counter(
    "ressai_ai_cost_eur",
    "Actual AI cost recorded in EUR",
    ["bot_code", "provider"],
)

class AIManager:
    async def complete(
        self,
        *,
        task: str,
        bot_code: str,
        messages: list[dict[str, Any]],
        required_capabilities: set[str],
        estimated_input_tokens: int,
        max_output_tokens: int,
        min_quality: int,
        idempotency_key: str,
    ) -> AICompletion:
        if not settings.litellm_api_key.get_secret_value():
            raise AIConfigurationError("Virtual key LiteLLM non configurata.")
        profiles = load_model_profiles()
        profile = select_model(
            profiles,
            task=task,
            required_capabilities=required_capabilities,
            min_quality=min_quality,
            estimated_input_tokens=estimated_input_tokens,
            max_output_tokens=max_output_tokens,
        )
        estimate = estimate_max_cost_eur(
            profile,
            estimated_input_tokens=estimated_input_tokens,
            max_output_tokens=max_output_tokens,
        )
        async with SessionLocal() as session:
            try:
                reservation = await reserve_budget(
                    session,
                    category="ai_monthly",
                    estimated_amount_eur=estimate,
                    provider=f"litellm:{profile.provider}",
                    bot_code=bot_code,
                    idempotency_key=idempotency_key,
                    reject_existing=True,
                )
            except BudgetReservationAlreadyExists as exc:
                raise AIRequestAlreadyProcessed(
                    "Richiesta già prenotata o elaborata; non viene inviata una seconda volta."
                ) from exc
            await record_audit_event(
                session,
                actor_type="bot",
                actor_id=bot_code,
                action="ai.budget_reserved",
                resource_type="ai_request",
                resource_id=idempotency_key,
                outcome="reserved",
                details={"model_alias": profile.alias, "provider": profile.provider,
                         "estimated_cost_eur": str(estimate), "task": task},
                correlation_id=idempotency_key,
            )
            await session.commit()

        url = settings.litellm_base_url.rstrip("/") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.litellm_api_key.get_secret_value()}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": profile.alias,
            "messages": messages,
            "max_tokens": max_output_tokens,
            "stream": False,
            "metadata": {"request_id": idempotency_key, "bot_code": bot_code, "task": task},
        }
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            try:
                response = await client.post(url, headers=headers, json=payload)
            except httpx.HTTPError as exc:
                # The gateway may have forwarded the request before the connection failed.
                # Keep the reservation until a reconciliation process determines the charge.
                AI_CALLS_TOTAL.labels(bot_code, profile.provider, profile.alias, "uncertain").inc()
                await _audit_uncertain_ai_call(
                    bot_code=bot_code, idempotency_key=idempotency_key, profile=profile,
                    reason="network_error",
                )
                raise AIProviderError("Esito LiteLLM incerto; prenotazione mantenuta per riconciliazione.") from exc

        if response.status_code in {400, 401, 403, 404, 422}:
            async with SessionLocal() as session:
                await release_budget_reservation(session, reservation_id=reservation.id)
                await record_audit_event(
                    session,
                    actor_type="bot",
                    actor_id=bot_code,
                    action="ai.call.rejected",
                    resource_type="ai_request",
                    resource_id=idempotency_key,
                    outcome=f"http_{response.status_code}",
                    details={"model_alias": profile.alias, "provider": profile.provider,
                             "reservation_id": reservation.id},
                    correlation_id=idempotency_key,
                )
                await session.commit()
            AI_CALLS_TOTAL.labels(bot_code, profile.provider, profile.alias, "rejected").inc()
            raise AIProviderError(f"LiteLLM ha rifiutato la richiesta ({response.status_code}).")
        if response.status_code < 200 or response.status_code >= 300:
            AI_CALLS_TOTAL.labels(bot_code, profile.provider, profile.alias, "uncertain").inc()
            await _audit_uncertain_ai_call(
                bot_code=bot_code, idempotency_key=idempotency_key, profile=profile,
                reason=f"http_{response.status_code}",
            )
            raise AIProviderError(
                f"LiteLLM non ha completato la richiesta ({response.status_code}); "
                "prenotazione mantenuta per riconciliazione."
            )

        try:
            result = response.json()
            usage = result["usage"]
            prompt_tokens = int(usage["prompt_tokens"])
            completion_tokens = int(usage["completion_tokens"])
            choices = result["choices"]
            content = choices[0]["message"]["content"]
        except (ValueError, KeyError, TypeError, IndexError) as exc:
            AI_CALLS_TOTAL.labels(bot_code, profile.provider, profile.alias, "uncertain").inc()
            await _audit_uncertain_ai_call(
                bot_code=bot_code, idempotency_key=idempotency_key, profile=profile,
                reason="invalid_response_or_missing_usage",
            )
            raise AIProviderError(
                "Risposta LiteLLM incompleta; prenotazione mantenuta per riconciliazione."
            ) from exc

        million = Decimal("1000000")
        actual_cost = (
            Decimal(prompt_tokens) * profile.input_cost_eur_per_million
            + Decimal(completion_tokens) * profile.output_cost_eur_per_million
        ) / million
        async with SessionLocal() as session:
            settled = await settle_budget_reservation(
                session,
                reservation_id=reservation.id,
                actual_amount_eur=actual_cost,
                usage_units=Decimal(prompt_tokens + completion_tokens),
            )
            await record_audit_event(
                session,
                actor_type="bot",
                actor_id=bot_code,
                action="ai.call.completed",
                resource_type="ai_request",
                resource_id=idempotency_key,
                outcome=settled.status,
                details={
                    "model_alias": profile.alias,
                    "provider": profile.provider,
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "actual_cost_eur": str(actual_cost),
                    "budget_overrun": settled.status == "overrun",
                },
                correlation_id=idempotency_key,
            )
            await session.commit()

        outcome = "overrun" if settled.status == "overrun" else "success"
        AI_CALLS_TOTAL.labels(bot_code, profile.provider, profile.alias, outcome).inc()
        AI_COST_EUR_TOTAL.labels(bot_code, profile.provider).inc(float(actual_cost))
        return AICompletion(
            content=content,
            model_alias=profile.alias,
            provider=profile.provider,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            actual_cost_eur=actual_cost,
            budget_overrun=settled.status == "overrun",
        )
