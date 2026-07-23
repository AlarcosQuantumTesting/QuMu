from pydantic import BaseModel
from typing import Dict, List


class RateStatistic(BaseModel):
    """Estadística basada en ratio"""
    percentage: float
    killed: int
    total: int


class SubsumedMutantDetail(BaseModel):
    """Detalle de un mutante subsumido/redundante"""
    redundant_mutant: str
    subsumed_by: str
    reason: str


class OperatorStatistic(BaseModel):
    """Estadística de muerte de un operador de mutación (zombie cuenta como vivo)."""
    operator: str
    total: int
    killed: int
    kill_rate: float


class ZombieOperatorStatistic(BaseModel):
    """Estadística de inestabilidad (zombies) de un operador de mutación."""
    operator: str
    total: int
    zombie: int
    zombie_rate: float


class ZombieSummary(BaseModel):
    """Resumen global de mutantes zombie (muertes probabilísticas)."""
    total: int
    zombie: int
    percentage: float


class StatisticsResponse(BaseModel):
    """Response del endpoint calculateStatistics"""

    # Mutation Score global
    mutation_score: RateStatistic

    # Kill rate por test (test_id -> estadística)
    kill_rate_per_test: Dict[str, RateStatistic]

    # Kill rate por mutante (mutant_id -> estadística)
    kill_rate_per_mutant: Dict[str, RateStatistic]

    # Mutantes casi nunca muertos
    rarely_killed_mutants: List[str]

    # Mutantes subsumidos
    subsumed_mutants: List[SubsumedMutantDetail]

    # Tests que matan mutantes únicos
    tests_with_unique_kills: Dict[str, List[str]]

    # Ranking de operadores que más matan (kill rate > 0, mayor primero)
    most_lethal_operators: List[OperatorStatistic] = []

    # Ranking de operadores inocuos (kill rate == 0)
    innocuous_operators: List[OperatorStatistic] = []

    # Resumen global de zombies (muertes probabilísticas)
    zombie_summary: ZombieSummary = ZombieSummary(total=0, zombie=0, percentage=0.0)

    # Ranking de operadores inestables (más mutantes zombie primero)
    unstable_operators: List[ZombieOperatorStatistic] = []


class AnalysisResponse(BaseModel):
    """Response del endpoint uploadResults"""
    conversation_id: str
    analysis: str


class ChatRequest(BaseModel):
    """Request para el endpoint chatQuestion"""
    conversation_id: str
    question: str


class ChatResponse(BaseModel):
    """Response del endpoint chatQuestion"""
    response: str


class ErrorResponse(BaseModel):
    """Response de error"""
    error: str
