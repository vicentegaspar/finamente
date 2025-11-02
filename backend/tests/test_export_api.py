"""
Testes para as rotas de API de exportação.
"""
import pytest
from datetime import datetime
from pathlib import Path

# Get the tests directory path
TESTS_DIR = Path(__file__).parent


def test_export_pdf(client, auth_headers, test_user):
    """Testa exportação de PDF e salva o arquivo no diretório de testes."""
    # Fazer requisição para exportar PDF
    response = client.post(
        "/api/v1/exports/pdf",
        headers=auth_headers
    )
    
    # Verificar que a resposta foi bem-sucedida
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    
    # Verificar que o conteúdo não está vazio
    assert len(response.content) > 0
    
    # Verificar que é um PDF válido (começa com %PDF)
    assert response.content.startswith(b'%PDF')
    
    # Salvar o PDF no diretório de testes
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    pdf_filename = f"test_extrato_{timestamp}.pdf"
    pdf_path = TESTS_DIR / pdf_filename
    
    # Escrever o conteúdo do PDF no arquivo
    with open(pdf_path, 'wb') as f:
        f.write(response.content)
    
    # Verificar que o arquivo foi criado
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0
    
    print(f"\nPDF exportado com sucesso: {pdf_path}")


def test_export_pdf_with_filters(client, auth_headers, test_user):
    """Testa exportação de PDF com filtros e salva o arquivo."""
    from datetime import date, timedelta
    
    # Calcular datas (últimos 30 dias)
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    # Fazer requisição para exportar PDF com filtros
    response = client.post(
        "/api/v1/exports/pdf",
        params={
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "transaction_type": "expense"
        },
        headers=auth_headers
    )
    
    # Verificar que a resposta foi bem-sucedida
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert len(response.content) > 0
    assert response.content.startswith(b'%PDF')
    
    # Salvar o PDF no diretório de testes
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    pdf_filename = f"test_extrato_filtered_{timestamp}.pdf"
    pdf_path = TESTS_DIR / pdf_filename
    
    # Escrever o conteúdo do PDF no arquivo
    with open(pdf_path, 'wb') as f:
        f.write(response.content)
    
    # Verificar que o arquivo foi criado
    assert pdf_path.exists()
    assert pdf_path.stat().st_size > 0
    
    print(f"\nPDF exportado com filtros: {pdf_path}")


def test_export_pdf_unauthorized(client):
    """Testa que exportação de PDF requer autenticação."""
    response = client.post("/api/v1/exports/pdf")
    
    assert response.status_code == 403

