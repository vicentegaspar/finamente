"""
Rotas de exportação de dados financeiros.
"""
from fastapi import APIRouter, Depends, Query, HTTPException, status
from fastapi.responses import StreamingResponse, Response
from sqlalchemy.orm import Session
from typing import Optional, List, Set
from datetime import date
from datetime import datetime
import uuid
import io
import json

from app.database import get_db
from app.services.export_service import ExportService
from app.middleware.auth import get_current_user
from app.models.user import User
from app.models.transaction import TransactionType

router = APIRouter()


@router.post("/pdf")
async def export_pdf(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    transaction_type: Optional[str] = Query(None, regex="^(income|expense)$"),
    chart_selections: Optional[str] = Query(None, description="Comma-separated chart selections"),
    section_selections: Optional[str] = Query(None, description="Comma-separated section selections"),
    section_filters: Optional[str] = Query(None, description="JSON string with section filters"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera um PDF com extrato bancário estilizado.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        transaction_type: Tipo de transação (income/expense, opcional)
        chart_selections: Gráficos a incluir separados por vírgula (opcional)
        section_selections: Seções a incluir separadas por vírgula (opcional)
        section_filters: JSON string com filtros por seção (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Arquivo PDF
    """
    export_service = ExportService(db)
    
    # Converter transaction_type string para enum
    trans_type = None
    if transaction_type:
        trans_type = TransactionType.INCOME if transaction_type == "income" else TransactionType.EXPENSE
    
    # Converter chart_selections string para set
    charts = set()
    if chart_selections:
        charts = set(chart_selections.split(","))
    
    # Converter section_selections string para set
    sections = None
    if section_selections:
        sections = set(section_selections.split(","))
    
    # Converter section_filters JSON string para dict
    filters = None
    if section_filters:
        try:
            filters = json.loads(section_filters)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON format for section_filters"
            )
    
    try:
        pdf_buffer = export_service.generate_pdf(
            user_id=current_user.id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=trans_type,
            chart_selections=charts,
            section_selections=sections,
            section_filters=filters
        )
        
        filename = f"extrato_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        
        return StreamingResponse(
            io.BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar PDF: {str(e)}"
        )


@router.get("/xlsx")
async def export_xlsx(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    transaction_type: Optional[str] = Query(None, regex="^(income|expense)$"),
    chart_selections: Optional[str] = Query(None, description="Comma-separated chart selections"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera um arquivo XLSX com múltiplas planilhas.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        transaction_type: Tipo de transação (income/expense, opcional)
        chart_selections: Gráficos a incluir separados por vírgula (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Arquivo XLSX
    """
    export_service = ExportService(db)
    
    # Converter transaction_type string para enum
    trans_type = None
    if transaction_type:
        trans_type = TransactionType.INCOME if transaction_type == "income" else TransactionType.EXPENSE
    
    # Converter chart_selections string para set
    charts = set()
    if chart_selections:
        charts = set(chart_selections.split(","))
    
    try:
        xlsx_buffer = export_service.generate_xlsx(
            user_id=current_user.id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=trans_type,
            chart_selections=charts
        )
        
        filename = f"extrato_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            io.BytesIO(xlsx_buffer.read()),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar XLSX: {str(e)}"
        )


@router.get("/csv")
async def export_csv(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    transaction_type: Optional[str] = Query(None, regex="^(income|expense)$"),
    chart_selections: Optional[str] = Query(None, description="Comma-separated chart selections"),
    file_type: Optional[str] = Query("transactions", regex="^(transactions|summary|all)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera arquivo(s) CSV.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        transaction_type: Tipo de transação (income/expense, opcional)
        chart_selections: Gráficos a incluir separados por vírgula (opcional)
        file_type: Tipo de arquivo (transactions, summary, all)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Arquivo CSV ou ZIP com múltiplos CSVs se file_type=all
    """
    export_service = ExportService(db)
    
    # Converter transaction_type string para enum
    trans_type = None
    if transaction_type:
        trans_type = TransactionType.INCOME if transaction_type == "income" else TransactionType.EXPENSE
    
    # Converter chart_selections string para set
    charts = set()
    if chart_selections:
        charts = set(chart_selections.split(","))
    
    try:
        csv_files = export_service.generate_csv(
            user_id=current_user.id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=trans_type,
            chart_selections=charts
        )
        
        if file_type == "all" and len(csv_files) > 1:
            # Retornar múltiplos arquivos como ZIP (implementação futura)
            # Por enquanto, retornar o primeiro arquivo
            filename, csv_buffer = next(iter(csv_files.items()))
            filename = f"extrato_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        elif file_type == "summary" and "summary.csv" in csv_files:
            filename = f"resumo_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            csv_buffer = csv_files["summary.csv"]
        elif "transactions.csv" in csv_files:
            filename = f"transacoes_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            csv_buffer = csv_files["transactions.csv"]
        else:
            filename, csv_buffer = next(iter(csv_files.items()))
            filename = f"extrato_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        return StreamingResponse(
            io.BytesIO(csv_buffer.read()),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
                "Content-Type": "text/csv; charset=utf-8-sig"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar CSV: {str(e)}"
        )


@router.get("/google-sheets")
async def export_google_sheets(
    wallet_id: Optional[uuid.UUID] = Query(None),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    transaction_type: Optional[str] = Query(None, regex="^(income|expense)$"),
    chart_selections: Optional[str] = Query(None, description="Comma-separated chart selections"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Gera um arquivo XLSX compatível com Google Sheets.
    
    Por enquanto, retorna um XLSX que pode ser importado no Google Sheets.
    Em uma versão futura, pode integrar com a API do Google Sheets para upload direto.
    
    Args:
        wallet_id: Filtrar por carteira (opcional)
        start_date: Data inicial (opcional)
        end_date: Data final (opcional)
        transaction_type: Tipo de transação (income/expense, opcional)
        chart_selections: Gráficos a incluir separados por vírgula (opcional)
        current_user: Usuário autenticado
        db: Sessão do banco de dados
    
    Returns:
        Arquivo XLSX compatível com Google Sheets
    """
    # Por enquanto, retornar XLSX (compatível com Google Sheets)
    export_service = ExportService(db)
    
    # Converter transaction_type string para enum
    trans_type = None
    if transaction_type:
        trans_type = TransactionType.INCOME if transaction_type == "income" else TransactionType.EXPENSE
    
    # Converter chart_selections string para set
    charts = set()
    if chart_selections:
        charts = set(chart_selections.split(","))
    
    try:
        xlsx_buffer = export_service.generate_xlsx(
            user_id=current_user.id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=trans_type,
            chart_selections=charts
        )
        
        filename = f"extrato_google_sheets_{current_user.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        
        return StreamingResponse(
            io.BytesIO(xlsx_buffer.read()),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={
                "Content-Disposition": f"attachment; filename={filename}"
            }
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao gerar arquivo para Google Sheets: {str(e)}"
        )

