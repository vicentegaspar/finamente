"""
Serviço de exportação de dados financeiros.

Responsável pela geração de arquivos PDF, XLSX, CSV e Google Sheets
com dados financeiros formatados como extratos bancários.
"""
from sqlalchemy.orm import Session
from typing import Dict, List, Optional, Set
from datetime import date, datetime
from decimal import Decimal
import uuid
import io
import tempfile
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.pdfgen import canvas
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import pandas as pd
import xlsxwriter

from app.services.report_service import ReportService
from app.services.transaction_service import TransactionService
from app.services.wallet_service import WalletService
from app.services.debt_service import DebtService
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.user import User


class ExportService:
    """
    Serviço para exportação de dados financeiros.
    
    Responsabilidades:
    - Gerar PDFs com extratos bancários estilizados
    - Gerar arquivos XLSX com múltiplas planilhas
    - Gerar arquivos CSV
    - Incluir gráficos e tabelas personalizadas
    """
    
    def __init__(self, db: Session):
        """
        Inicializa o serviço com uma sessão do banco de dados.
        
        Args:
            db: Sessão do SQLAlchemy
        """
        self.db = db
        self.report_service = ReportService(db)
        self.transaction_service = TransactionService(db)
        self.wallet_service = WalletService(db)
        self.debt_service = DebtService(db)
    
    def prepare_export_data(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> Dict:
        """
        Prepara dados para exportação baseado nos filtros fornecidos.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Conjunto de gráficos a incluir (opcional)
        
        Returns:
            Dicionário com dados agregados para exportação
        """
        chart_selections = chart_selections or set()
        
        # Obter resumo
        summary = self.report_service.get_summary(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date
        )
        
        # Obter transações
        from app.schemas.transaction import TransactionFilter, TransactionTypeEnum
        filters = TransactionFilter(
            wallet_id=wallet_id,
            type=TransactionTypeEnum(transaction_type.value) if transaction_type else None,
            start_date=start_date,
            end_date=end_date
        )
        transaction_objects, _ = self.transaction_service.get_user_transactions(
            user_id,
            filters=filters,
            skip=0,
            limit=10000  # Limite alto para exportação completa
        )
        
        # Converter para dicionários com informações completas
        transactions = []
        for trans in transaction_objects:
            trans_dict = {
                "id": str(trans.id),
                "wallet_id": str(trans.wallet_id),
                "type": trans.type.value,
                "value": trans.value,
                "due_date": trans.due_date.isoformat() if trans.due_date else None,
                "paid_date": trans.paid_date.isoformat() if trans.paid_date else None,
                "description": trans.description,
                "status": trans.status.value if trans.status else None,
                "category_name": trans.category.name if trans.category else "",
            }
            transactions.append(trans_dict)
        
        # Obter dados para gráficos
        charts_data = {}
        
        if "top_income_categories" in chart_selections:
            income_dist = self.report_service.get_category_distribution(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date,
                transaction_type=TransactionType.INCOME
            )
            charts_data["top_income_categories"] = sorted(
                income_dist,
                key=lambda x: x["total"],
                reverse=True
            )[:10]
        
        if "top_expense_categories" in chart_selections:
            expense_dist = self.report_service.get_category_distribution(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date,
                transaction_type=TransactionType.EXPENSE
            )
            charts_data["top_expense_categories"] = sorted(
                expense_dist,
                key=lambda x: x["total"],
                reverse=True
            )[:10]
        
        if "top_debt_categories" in chart_selections:
            debts = self.debt_service.get_user_debts(user_id)
            # Agrupar dívidas por tipo
            debt_by_type = {}
            for debt in debts:
                debt_type = debt.debt_type.value if hasattr(debt, 'debt_type') and debt.debt_type else 'other'
                if debt_type not in debt_by_type:
                    debt_by_type[debt_type] = Decimal("0.00")
                total_amount = debt.total_amount if hasattr(debt, 'total_amount') else debt.current_balance
                debt_by_type[debt_type] += total_amount
            charts_data["top_debt_categories"] = [
                {"category_name": k, "total": v}
                for k, v in sorted(debt_by_type.items(), key=lambda x: x[1], reverse=True)[:10]
            ]
        
        if "transaction_evolution" in chart_selections:
            evolution = self.report_service.get_evolution(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date,
                group_by="month"
            )
            charts_data["transaction_evolution"] = evolution
        
        if "category_distribution_pie" in chart_selections:
            distribution = self.report_service.get_category_distribution(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date,
                transaction_type=transaction_type
            )
            charts_data["category_distribution_pie"] = distribution
        
        if "balance_evolution" in chart_selections:
            evolution = self.report_service.get_evolution(
                user_id,
                wallet_id=wallet_id,
                start_date=start_date,
                end_date=end_date,
                group_by="month"
            )
            # Calcular saldo acumulado
            balance_data = []
            running_balance = Decimal("0.00")
            for period in evolution:
                running_balance += period.get("income", Decimal("0.00")) - period.get("expense", Decimal("0.00"))
                balance_data.append({
                    "period": period["period"],
                    "balance": running_balance
                })
            charts_data["balance_evolution"] = balance_data
        
        # Obter informações do usuário
        user = self.db.query(User).filter(User.id == user_id).first()
        
        # Obter informações das carteiras
        if wallet_id:
            wallet = self.wallet_service.get_wallet_by_id(wallet_id, user_id)
            wallets_info = [{"name": wallet.name, "balance": self.wallet_service.calculate_balance(wallet_id)}] if wallet else []
        else:
            wallets = self.wallet_service.get_user_wallets(user_id)
            wallets_info = [
                {"name": w.name, "balance": self.wallet_service.calculate_balance(w.id)}
                for w in wallets
            ]
        
        return {
            "user": {
                "username": user.username if user else "",
                "email": user.email if user else ""
            },
            "summary": summary,
            "transactions": transactions,
            "wallets": wallets_info,
            "charts_data": charts_data,
            "filters": {
                "wallet_id": str(wallet_id) if wallet_id else None,
                "start_date": start_date.isoformat() if start_date else None,
                "end_date": end_date.isoformat() if end_date else None,
                "transaction_type": transaction_type.value if transaction_type else None
            }
        }
    
    def generate_pdf(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> io.BytesIO:
        """
        Gera um PDF com extrato bancário estilizado.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
        
        Returns:
            BytesIO com o conteúdo do PDF
        """
        # Preparar dados
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections
        )
        
        # Criar buffer para o PDF
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        story = []
        
        # Estilos
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=1  # Center
        )
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=20
        )
        normal_style = styles['Normal']
        
        # Cabeçalho
        story.append(Paragraph("Extrato Financeiro", title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Informações do usuário e período
        info_data = [
            ["Usuário:", data["user"]["username"]],
            ["Email:", data["user"]["email"]],
            ["Período:", f"{data['filters']['start_date'] or 'Início'} a {data['filters']['end_date'] or 'Hoje'}"],
        ]
        if data["filters"]["wallet_id"]:
            wallet_name = next((w["name"] for w in data["wallets"] if w), "Todas as carteiras")
            info_data.append(["Carteira:", wallet_name])
        
        info_table = Table(info_data, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f8f9fa')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2c3e50')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Resumo
        story.append(Paragraph("Resumo Financeiro", heading_style))
        summary_data = [
            ["Receitas", f"R$ {float(data['summary']['total_income']):,.2f}"],
            ["Despesas", f"R$ {float(data['summary']['total_expense']):,.2f}"],
            ["Saldo", f"R$ {float(data['summary']['balance']):,.2f}"],
        ]
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, 0), colors.HexColor('#28a745')),
            ('BACKGROUND', (0, 1), (0, 1), colors.HexColor('#dc3545')),
            ('BACKGROUND', (0, 2), (0, 2), colors.HexColor('#007bff')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.white),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Gráficos
        if data["charts_data"]:
            story.append(PageBreak())
            story.append(Paragraph("Gráficos e Análises", heading_style))
            
            for chart_name, chart_data in data["charts_data"].items():
                if not chart_data:
                    continue
                
                chart_path = self._generate_chart(chart_name, chart_data)
                if chart_path and os.path.exists(chart_path):
                    img = Image(chart_path, width=5*inch, height=3.5*inch)
                    story.append(img)
                    story.append(Spacer(1, 0.2*inch))
                    os.remove(chart_path)  # Limpar arquivo temporário
        
        # Transações
        if data["transactions"]:
            story.append(PageBreak())
            story.append(Paragraph("Transações", heading_style))
            
            # Cabeçalho da tabela
            trans_headers = ["Data", "Descrição", "Categoria", "Tipo", "Valor", "Status"]
            trans_data = [trans_headers]
            
            for trans in data["transactions"][:500]:  # Limitar a 500 para evitar PDFs muito grandes
                trans_data.append([
                    trans.get("due_date", "")[:10] if trans.get("due_date") else "",
                    trans.get("description", "")[:30],
                    trans.get("category_name", "")[:20] if trans.get("category_name") else "",
                    "Receita" if trans.get("type") == "income" else "Despesa",
                    f"R$ {float(trans.get('value', 0)):,.2f}",
                    trans.get("status", "").capitalize() if trans.get("status") else ""
                ])
            
            trans_table = Table(trans_data, colWidths=[1*inch, 2.5*inch, 1.5*inch, 1*inch, 1*inch, 1*inch])
            trans_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dee2e6')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
            ]))
            story.append(trans_table)
        
        # Rodapé
        story.append(Spacer(1, 0.3*inch))
        story.append(Paragraph(
            f"Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            ParagraphStyle('Footer', parent=normal_style, fontSize=8, textColor=colors.grey, alignment=1)
        ))
        
        # Construir PDF
        doc.build(story)
        buffer.seek(0)
        return buffer
    
    def _generate_chart(self, chart_name: str, chart_data: List[Dict]) -> Optional[str]:
        """
        Gera um gráfico matplotlib e retorna o caminho do arquivo temporário.
        
        Args:
            chart_name: Nome/tipo do gráfico
            chart_data: Dados para o gráfico
        
        Returns:
            Caminho do arquivo temporário ou None
        """
        try:
            fig, ax = plt.subplots(figsize=(8, 6))
            
            if "top_income_categories" in chart_name or "top_expense_categories" in chart_name:
                categories = [item["category_name"][:20] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                colors_list = ['#28a745'] * len(categories) if "income" in chart_name else ['#dc3545'] * len(categories)
                
                ax.barh(categories, totals, color=colors_list)
                ax.set_xlabel('Valor (R$)', fontsize=12)
                ax.set_title('Top 10 Categorias', fontsize=14, fontweight='bold')
                ax.ticklabel_format(style='plain', axis='x')
                plt.tight_layout()
            
            elif "top_debt_categories" in chart_name:
                categories = [item["category_name"][:20] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                
                ax.barh(categories, totals, color='#ffc107')
                ax.set_xlabel('Valor Total (R$)', fontsize=12)
                ax.set_title('Top 10 Tipos de Dívidas', fontsize=14, fontweight='bold')
                ax.ticklabel_format(style='plain', axis='x')
                plt.tight_layout()
            
            elif "transaction_evolution" in chart_name:
                periods = [item["period"][:7] for item in chart_data]  # YYYY-MM format
                incomes = [float(item.get("income", 0)) for item in chart_data]
                expenses = [float(item.get("expense", 0)) for item in chart_data]
                
                x = range(len(periods))
                ax.plot(x, incomes, marker='o', label='Receitas', color='#28a745', linewidth=2)
                ax.plot(x, expenses, marker='s', label='Despesas', color='#dc3545', linewidth=2)
                ax.set_xticks(x)
                ax.set_xticklabels(periods, rotation=45, ha='right')
                ax.set_ylabel('Valor (R$)', fontsize=12)
                ax.set_title('Evolução de Transações', fontsize=14, fontweight='bold')
                ax.legend()
                ax.grid(True, alpha=0.3)
                plt.tight_layout()
            
            elif "category_distribution_pie" in chart_name:
                categories = [item["category_name"][:15] for item in chart_data]
                totals = [float(item["total"]) for item in chart_data]
                
                # Usar cores diferentes
                colors_list = plt.cm.Set3(range(len(categories)))
                ax.pie(totals, labels=categories, autopct='%1.1f%%', colors=colors_list, startangle=90)
                ax.set_title('Distribuição por Categoria', fontsize=14, fontweight='bold')
                plt.tight_layout()
            
            elif "balance_evolution" in chart_name:
                periods = [item["period"][:7] for item in chart_data]
                balances = [float(item["balance"]) for item in chart_data]
                
                x = range(len(periods))
                color = '#007bff'
                if balances[-1] < 0:
                    color = '#dc3545'
                ax.plot(x, balances, marker='o', color=color, linewidth=2)
                ax.fill_between(x, balances, alpha=0.3, color=color)
                ax.set_xticks(x)
                ax.set_xticklabels(periods, rotation=45, ha='right')
                ax.set_ylabel('Saldo (R$)', fontsize=12)
                ax.set_title('Evolução do Saldo', fontsize=14, fontweight='bold')
                ax.grid(True, alpha=0.3)
                ax.axhline(y=0, color='black', linestyle='--', linewidth=1)
                plt.tight_layout()
            
            # Salvar em arquivo temporário
            temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.png')
            temp_path = temp_file.name
            plt.savefig(temp_path, dpi=150, bbox_inches='tight')
            plt.close(fig)
            
            return temp_path
        
        except Exception as e:
            print(f"Erro ao gerar gráfico {chart_name}: {str(e)}")
            plt.close('all')
            return None
    
    def generate_xlsx(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> io.BytesIO:
        """
        Gera um arquivo XLSX com múltiplas planilhas.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
        
        Returns:
            BytesIO com o conteúdo do XLSX
        """
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections
        )
        
        buffer = io.BytesIO()
        workbook = xlsxwriter.Workbook(buffer, {'in_memory': True})
        
        # Formatação
        header_format = workbook.add_format({
            'bold': True,
            'bg_color': '#2c3e50',
            'font_color': 'white',
            'border': 1,
            'align': 'center',
            'valign': 'vcenter'
        })
        
        money_format = workbook.add_format({'num_format': 'R$ #,##0.00'})
        date_format = workbook.add_format({'num_format': 'dd/mm/yyyy'})
        
        # Planilha de Resumo
        summary_sheet = workbook.add_worksheet('Resumo')
        summary_sheet.write(0, 0, 'Resumo Financeiro', workbook.add_format({'bold': True, 'font_size': 14}))
        summary_sheet.write(2, 0, 'Usuário:', workbook.add_format({'bold': True}))
        summary_sheet.write(2, 1, data["user"]["username"])
        summary_sheet.write(3, 0, 'Período:', workbook.add_format({'bold': True}))
        summary_sheet.write(3, 1, f"{data['filters']['start_date'] or 'Início'} a {data['filters']['end_date'] or 'Hoje'}")
        
        summary_sheet.write(5, 0, 'Item', header_format)
        summary_sheet.write(5, 1, 'Valor', header_format)
        
        summary_sheet.write(6, 0, 'Receitas', money_format)
        summary_sheet.write(6, 1, float(data['summary']['total_income']), money_format)
        summary_sheet.write(7, 0, 'Despesas', money_format)
        summary_sheet.write(7, 1, float(data['summary']['total_expense']), money_format)
        summary_sheet.write(8, 0, 'Saldo', money_format)
        summary_sheet.write(8, 1, float(data['summary']['balance']), money_format)
        
        summary_sheet.set_column(0, 0, 20)
        summary_sheet.set_column(1, 1, 15)
        
        # Planilha de Transações
        if data["transactions"]:
            trans_sheet = workbook.add_worksheet('Transações')
            headers = ['Data', 'Descrição', 'Categoria', 'Tipo', 'Valor', 'Status']
            
            for col, header in enumerate(headers):
                trans_sheet.write(0, col, header, header_format)
            
            for row, trans in enumerate(data["transactions"], start=1):
                trans_sheet.write(row, 0, trans.get("due_date", "")[:10] if trans.get("due_date") else "", date_format)
                trans_sheet.write(row, 1, trans.get("description", ""))
                trans_sheet.write(row, 2, trans.get("category_name", "") if trans.get("category_name") else "")
                trans_sheet.write(row, 3, "Receita" if trans.get("type") == "income" else "Despesa")
                trans_sheet.write(row, 4, float(trans.get("value", 0)), money_format)
                trans_sheet.write(row, 5, trans.get("status", "").capitalize() if trans.get("status") else "")
            
            trans_sheet.set_column(0, 0, 12)
            trans_sheet.set_column(1, 1, 30)
            trans_sheet.set_column(2, 2, 20)
            trans_sheet.set_column(3, 3, 12)
            trans_sheet.set_column(4, 4, 15)
            trans_sheet.set_column(5, 5, 12)
        
        # Planilhas de Gráficos (dados)
        for chart_name, chart_data in data["charts_data"].items():
            if not chart_data:
                continue
            
            sheet_name = chart_name.replace("_", " ").title()[:31]  # Limite de caracteres do Excel
            chart_sheet = workbook.add_worksheet(sheet_name)
            
            if "categories" in chart_name:
                chart_sheet.write(0, 0, 'Categoria', header_format)
                chart_sheet.write(0, 1, 'Valor', header_format)
                for row, item in enumerate(chart_data, start=1):
                    chart_sheet.write(row, 0, item.get("category_name", ""))
                    chart_sheet.write(row, 1, float(item.get("total", 0)), money_format)
                chart_sheet.set_column(0, 0, 30)
                chart_sheet.set_column(1, 1, 15)
            
            elif "evolution" in chart_name:
                chart_sheet.write(0, 0, 'Período', header_format)
                if "balance" in chart_name:
                    chart_sheet.write(0, 1, 'Saldo', header_format)
                    for row, item in enumerate(chart_data, start=1):
                        chart_sheet.write(row, 0, item.get("period", ""))
                        chart_sheet.write(row, 1, float(item.get("balance", 0)), money_format)
                else:
                    chart_sheet.write(0, 1, 'Receitas', header_format)
                    chart_sheet.write(0, 2, 'Despesas', header_format)
                    for row, item in enumerate(chart_data, start=1):
                        chart_sheet.write(row, 0, item.get("period", ""))
                        chart_sheet.write(row, 1, float(item.get("income", 0)), money_format)
                        chart_sheet.write(row, 2, float(item.get("expense", 0)), money_format)
                chart_sheet.set_column(0, 0, 15)
                chart_sheet.set_column(1, 2, 15)
            
            elif "pie" in chart_name:
                chart_sheet.write(0, 0, 'Categoria', header_format)
                chart_sheet.write(0, 1, 'Valor', header_format)
                chart_sheet.write(0, 2, 'Percentual', header_format)
                total = sum(float(item.get("total", 0)) for item in chart_data)
                for row, item in enumerate(chart_data, start=1):
                    chart_sheet.write(row, 0, item.get("category_name", ""))
                    chart_sheet.write(row, 1, float(item.get("total", 0)), money_format)
                    if total > 0:
                        percent = (float(item.get("total", 0)) / total) * 100
                        chart_sheet.write(row, 2, percent, workbook.add_format({'num_format': '0.00%'}))
                chart_sheet.set_column(0, 0, 30)
                chart_sheet.set_column(1, 2, 15)
        
        workbook.close()
        buffer.seek(0)
        return buffer
    
    def generate_csv(
        self,
        user_id: uuid.UUID,
        wallet_id: Optional[uuid.UUID] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        transaction_type: Optional[TransactionType] = None,
        chart_selections: Optional[Set[str]] = None
    ) -> Dict[str, io.BytesIO]:
        """
        Gera arquivos CSV para diferentes tipos de dados.
        
        Args:
            user_id: ID do usuário
            wallet_id: ID da carteira (opcional)
            start_date: Data inicial (opcional)
            end_date: Data final (opcional)
            transaction_type: Tipo de transação (opcional)
            chart_selections: Gráficos a incluir (opcional)
        
        Returns:
            Dicionário com nome do arquivo como chave e BytesIO como valor
        """
        data = self.prepare_export_data(
            user_id,
            wallet_id=wallet_id,
            start_date=start_date,
            end_date=end_date,
            transaction_type=transaction_type,
            chart_selections=chart_selections
        )
        
        csv_files = {}
        
        # CSV de Transações
        if data["transactions"]:
            trans_df = pd.DataFrame(data["transactions"])
            trans_buffer = io.BytesIO()
            trans_df.to_csv(trans_buffer, index=False, encoding='utf-8-sig')
            trans_buffer.seek(0)
            csv_files["transactions.csv"] = trans_buffer
        
        # CSV de Resumo
        summary_data = {
            'Item': ['Receitas', 'Despesas', 'Saldo'],
            'Valor': [
                float(data['summary']['total_income']),
                float(data['summary']['total_expense']),
                float(data['summary']['balance'])
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_buffer = io.BytesIO()
        summary_df.to_csv(summary_buffer, index=False, encoding='utf-8-sig')
        summary_buffer.seek(0)
        csv_files["summary.csv"] = summary_buffer
        
        # CSVs para cada gráfico
        for chart_name, chart_data in data["charts_data"].items():
            if not chart_data:
                continue
            
            chart_df = pd.DataFrame(chart_data)
            chart_buffer = io.BytesIO()
            chart_df.to_csv(chart_buffer, index=False, encoding='utf-8-sig')
            chart_buffer.seek(0)
            csv_files[f"{chart_name}.csv"] = chart_buffer
        
        return csv_files

