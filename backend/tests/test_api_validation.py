"""Regressoes de validacao das rotas do MVP e da autenticacao.

Estes testes nao dependem de banco: as entradas invalidas sao rejeitadas
antes de qualquer consulta, e a checagem de caso inexistente usa uma sessao
falsa injetada via dependency override.
"""

from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.core.database import get_session
from app.core.security import hash_senha, verificar_senha
from app.main import app
from app.schemas.usuario import UsuarioCreate

RECURSOS = ["evidence", "materials", "hypotheses", "protocols", "lineage"]


class _ResultadoVazio:
    def scalar_one_or_none(self):
        return None


class _SessaoSemCasos:
    """Sessao falsa: nenhum caso existe e nada pode ser gravado."""

    async def execute(self, *_args, **_kwargs):
        return _ResultadoVazio()

    def add(self, _obj):
        raise AssertionError("nao deveria gravar sem caso existente")


@pytest.fixture
def sessao_sem_casos():
    async def _override():
        yield _SessaoSemCasos()

    app.dependency_overrides[get_session] = _override
    yield
    app.dependency_overrides.pop(get_session, None)


@pytest.mark.parametrize("recurso", RECURSOS + ["cases"])
async def test_id_invalido_retorna_422_e_nao_500(client, recurso):
    response = await client.get(f"/api/v1/{recurso}/nao-e-uuid")
    assert response.status_code == 422


@pytest.mark.parametrize("recurso", ["evidence", "materials", "hypotheses", "lineage"])
async def test_paginacao_rejeita_limite_excessivo(client, recurso):
    response = await client.get(f"/api/v1/{recurso}/case/{uuid4()}?limit=100000")
    assert response.status_code == 422


async def test_status_de_caso_fora_do_enum_e_rejeitado(client):
    response = await client.post(
        "/api/v1/cases",
        json={
            "title": "T",
            "location": "MG",
            "problem_type": "agua",
            "summary": "s",
            "status": "qualquer-coisa",
        },
    )
    assert response.status_code == 422


async def test_status_de_hipotese_fora_do_enum_e_rejeitado(client):
    response = await client.post(
        "/api/v1/hypotheses",
        json={
            "case_id": str(uuid4()),
            "title": "x",
            "description": "y",
            "status": "comprovada",
        },
    )
    assert response.status_code == 422


@pytest.mark.parametrize(
    ("recurso", "corpo"),
    [
        ("evidence", {"source_type": "article", "title": "x"}),
        ("materials", {"name": "casca", "category": "biomass"}),
        ("hypotheses", {"title": "x", "description": "y"}),
        ("protocols", {}),
    ],
)
async def test_criar_para_caso_inexistente_retorna_404(
    client, sessao_sem_casos, recurso, corpo
):
    response = await client.post(
        f"/api/v1/{recurso}", json={"case_id": str(uuid4()), **corpo}
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Case not found"


async def test_rotas_de_autenticacao_estao_montadas(client):
    response = await client.post("/api/v1/auth/login", json={})
    assert response.status_code == 422  # existe e valida o corpo (nao 404)


def test_hash_de_senha_confere_e_rejeita_senha_errada():
    h = hash_senha("senha-correta-123")
    assert h != "senha-correta-123"
    assert verificar_senha("senha-correta-123", h)
    assert not verificar_senha("senha-errada-123", h)


def test_senha_acima_de_72_bytes_e_rejeitada_no_cadastro():
    with pytest.raises(ValidationError):
        UsuarioCreate(nome="Teste", email="t@example.com", senha="a" * 73)
    # 36 caracteres acentuados = 72 bytes em UTF-8: ainda aceito
    UsuarioCreate(nome="Teste", email="t@example.com", senha="ç" * 36)


@pytest.mark.parametrize(
    "chave",
    ["", "troque", "troque-por-uma-chave-forte-minimo-32-chars", "curta-demais"],
)
def test_secret_key_fraca_ou_placeholder_e_rejeitada(chave):
    with pytest.raises(ValidationError):
        Settings(secret_key=chave, _env_file=None)
