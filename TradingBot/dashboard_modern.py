#!/usr/bin/env python3
"""
Dashboard Moderno - Trading Bot Internacional
Diseño profesional con 4 tarjetas claras y funcionalidades avanzadas
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import plotly.graph_objects as go
import plotly.express as px
import numpy as np

# Configuración de página mejorada
st.set_page_config(
    page_title="🚀 Trading Bot Pro",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado para diseño moderno
st.markdown("""
<style>
    /* Fondo principal - más claro */
    .stApp {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Tarjetas principales */
    .metric-card {
        background: linear-gradient(145deg, #ffffff 0%, #f8f9fa 100%);
        padding: 1.5rem;
        border-radius: 15px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(102, 126, 234, 0.2);
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }
    
    /* Título principal - con contraste */
    .main-title {
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        margin-bottom: 2rem;
        /* Fallback para navegadores que no soportan background-clip */
        color: #667eea;
    }
    
    /* Subtítulos con mejor contraste */
    .section-title {
        background: linear-gradient(90deg, #667eea, #764ba2);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 1.8rem;
        font-weight: 600;
        margin: 1.5rem 0 1rem 0;
        border-bottom: 2px solid #667eea;
        padding-bottom: 0.5rem;
        /* Fallback */
        color: #667eea;
    }
    
    /* Métricas mejoradas */
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: #667eea;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6c757d;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Botones modernos */
    .stButton > button {
        background: linear-gradient(90deg, #667eea, #764ba2);
        border: none;
        border-radius: 25px;
        color: white;
        font-weight: 600;
        letter-spacing: 0.5px;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
    }
    
    /* Tablas mejoradas */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
    }
</style>
""", unsafe_allow_html=True)

class ModernTradingDashboard:
    def __init__(self):
        self.archivos = {
            'positions': 'bot_positions.json',
            'trades': 'bot_trades.json', 
            'state': 'bot_state.json',
            'log': 'international_trading_bot.log'
        }
        
        # Paleta de colores para países
        self.country_colors = {
            'Spain_IBEX35': '#FF6B6B',
            'Germany_DAX': '#4ECDC4', 
            'France_CAC40': '#45B7D1',
            'UK_FTSE100': '#96CEB4',
            'USA_SP500': '#FECA57'
        }
        
    def load_json_safe(self, filename):
        """Carga JSON de forma segura"""
        try:
            if not os.path.exists(filename):
                return None
                
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Error cargando {filename}: {e}")
            return None
    
    def load_data(self):
        """Carga todos los datos del bot"""
        data = {}
        
        positions = self.load_json_safe(self.archivos['positions'])
        data['positions'] = positions if positions else {}
        
        trades = self.load_json_safe(self.archivos['trades'])
        data['trades'] = trades if trades else []
        
        state = self.load_json_safe(self.archivos['state'])
        data['state'] = state if state else {
            'capital_inicial': 10000,
            'efectivo_actual': 10000,
            'total_operaciones': 0
        }
        
        return data
    
    def calculate_metrics(self, data):
        """Calcula métricas del portfolio"""
        state = data['state']
        positions = data['positions']
        trades = data['trades']
        
        capital_inicial = 10000
        efectivo_actual = state.get('efectivo_actual', capital_inicial)
        
        valor_posiciones = 0
        for symbol, pos in positions.items():
            cantidad = pos.get('quantity', 0)
            precio_promedio = pos.get('avg_price', 0)
            valor_posiciones += cantidad * precio_promedio
        
        valor_portfolio = efectivo_actual + valor_posiciones
        
        # CORRECCIÓN: Retorno solo basado en ganancias/pérdidas de ventas realizadas
        retorno_ventas_realizadas = 0
        for trade in trades:
            if trade.get('action') == 'SELL':
                ganancia = trade.get('gain_loss', 0)
                if ganancia:
                    retorno_ventas_realizadas += ganancia
        
        # Porcentaje de retorno basado solo en ventas
        retorno_pct = (retorno_ventas_realizadas / capital_inicial) * 100 if capital_inicial > 0 else 0
        
        total_trades = len(trades)
        compras = sum(1 for t in trades if t.get('action') == 'BUY')
        ventas = sum(1 for t in trades if t.get('action') == 'SELL')
        
        efectivo_pct = (efectivo_actual / capital_inicial) * 100
        
        return {
            'capital_inicial': capital_inicial,
            'efectivo_actual': efectivo_actual,
            'efectivo_pct': efectivo_pct,
            'valor_posiciones': valor_posiciones,
            'valor_portfolio': valor_portfolio,
            'retorno_total': retorno_ventas_realizadas,  # Solo ganancias de ventas
            'retorno_pct': retorno_pct,  # Solo porcentaje de ventas
            'num_posiciones': len(positions),
            'total_trades': total_trades,
            'compras': compras,
            'ventas': ventas
        }
    
    def render_header(self):
        """Header moderno y elegante"""
        st.markdown('<h1 class="main-title">🚀 Trading Bot Pro</h1>', unsafe_allow_html=True)
        
        # Información del sistema
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.markdown("**🌍 Mercados Globales**")
            st.caption("5 países • 50 empresas")
            
        with col2:
            now = datetime.now()
            st.markdown(f"**🕐 {now.strftime('%H:%M:%S')}**")
            st.caption("Madrid, España")
            
        with col3:
            st.markdown("**☁️ Railway Cloud**")
            st.caption("24/7 Operativo")
            
        with col4:
            st.markdown("**🔄 Auto-Trading**")
            st.caption("Cada 3 horas")
            
        with col5:
            if st.button("🔄 Actualizar", use_container_width=True):
                st.rerun()
    
    def render_metrics_cards(self, metrics):
        """Tarjetas de métricas principales con diseño moderno"""
        st.markdown('<h2 class="section-title">💼 Resumen del Portfolio</h2>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        # Efectivo Disponible
        with col1:
            efectivo_pct = (metrics['efectivo_actual'] / metrics['capital_inicial']) * 100
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💵 Efectivo Disponible</div>
                <div class="metric-value">€{metrics['efectivo_actual']:,.2f}</div>
                <div style="color: #667eea;">
                    {efectivo_pct:.1f}% del capital
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Total Invertido
        with col2:
            invertido_pct = (metrics['valor_posiciones'] / metrics['capital_inicial']) * 100
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">💰 Total Invertido</div>
                <div class="metric-value">€{metrics['valor_posiciones']:,.2f}</div>
                <div style="color: #667eea;">
                    {invertido_pct:.1f}% del capital
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Retorno (Solo Ventas)
        with col3:
            retorno_color = '#2ca02c' if metrics['retorno_pct'] >= 0 else '#d62728'
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">📈 Retorno Realizado</div>
                <div class="metric-value" style="color: {retorno_color};">
                    {metrics['retorno_pct']:+.2f}%
                </div>
                <div style="color: {retorno_color};">
                    {metrics['retorno_total']:+.2f} € (solo ventas)
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Empresas en Cartera
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🏢 Empresas en Cartera</div>
                <div class="metric-value">{metrics['num_posiciones']}</div>
                <div style="color: #667eea;">
                    empresas diferentes
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def render_country_analysis(self, data):
        """Análisis por país con gráficos modernos"""
        st.markdown('<h2 class="section-title">🌍 Análisis Geográfico</h2>', unsafe_allow_html=True)
        
        positions = data['positions']
        
        if not positions:
            st.info("📊 Análisis disponible cuando haya posiciones activas")
            return
        
        # Agrupar por país
        country_data = {}
        for symbol, pos in positions.items():
            market = pos.get('market', 'Unknown')
            cantidad = pos.get('quantity', 0)
            precio = pos.get('avg_price', 0)
            valor = cantidad * precio
            
            if market not in country_data:
                country_data[market] = {'valor': 0, 'posiciones': 0}
            
            country_data[market]['valor'] += valor
            country_data[market]['posiciones'] += 1
        
        # Preparar datos para gráficos
        paises = list(country_data.keys())
        valores = [country_data[p]['valor'] for p in paises]
        posiciones_count = [country_data[p]['posiciones'] for p in paises]
        
        # Mapeo de nombres más amigables
        country_names = {
            'Spain_IBEX35': '🇪🇸 España',
            'Germany_DAX': '🇩🇪 Alemania', 
            'France_CAC40': '🇫🇷 Francia',
            'UK_FTSE100': '🇬🇧 Reino Unido',
            'USA_SP500': '🇺🇸 Estados Unidos'
        }
        
        paises_friendly = [country_names.get(p, p) for p in paises]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Gráfico de distribución por valor
            fig_valor = go.Figure(data=[
                go.Pie(
                    labels=paises_friendly,
                    values=valores,
                    hole=0.4,
                    marker_colors=[self.country_colors.get(p, '#cccccc') for p in paises],
                    textinfo='label+percent',
                    textfont_size=12,
                    hovertemplate='<b>%{label}</b><br>Valor: €%{value:,.0f}<br>Porcentaje: %{percent}<extra></extra>'
                )
            ])
            
            fig_valor.update_layout(
                title={
                    'text': "💰 Distribución por Valor",
                    'x': 0.5,
                    'font': {'size': 16, 'family': 'Arial, sans-serif'}
                },
                showlegend=True,
                height=400,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)'
            )
            
            st.plotly_chart(fig_valor, use_container_width=True)
        
        with col2:
            # Gráfico de barras por número de posiciones
            fig_pos = go.Figure(data=[
                go.Bar(
                    x=paises_friendly,
                    y=posiciones_count,
                    marker_color=[self.country_colors.get(p, '#cccccc') for p in paises],
                    text=posiciones_count,
                    textposition='auto',
                    hovertemplate='<b>%{x}</b><br>Posiciones: %{y}<extra></extra>'
                )
            ])
            
            fig_pos.update_layout(
                title={
                    'text': "🏢 Número de Posiciones",
                    'x': 0.5,
                    'font': {'size': 16, 'family': 'Arial, sans-serif'}
                },
                xaxis_title="",
                yaxis_title="Posiciones",
                height=400,
                margin=dict(t=50, b=20, l=20, r=20),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                showlegend=False
            )
            
            fig_pos.update_xaxes(tickangle=45)
            
            st.plotly_chart(fig_pos, use_container_width=True)
    
    def render_positions_table(self, data):
        """Tabla de posiciones mejorada"""
        st.markdown('<h2 class="section-title">🏢 Posiciones Actuales</h2>', unsafe_allow_html=True)
        
        positions = data['positions']
        
        if not positions:
            st.info("📝 No hay posiciones abiertas actualmente")
            return
        
        # Preparar datos
        pos_data = []
        for symbol, pos in positions.items():
            cantidad = pos.get('quantity', 0)
            precio_promedio = pos.get('avg_price', 0)
            valor_total = cantidad * precio_promedio
            market = pos.get('market', 'N/A')
            
            # Mapear país a emoji
            country_emoji = {
                'Spain_IBEX35': '🇪🇸',
                'Germany_DAX': '🇩🇪',
                'France_CAC40': '🇫🇷',
                'UK_FTSE100': '🇬🇧',
                'USA_SP500': '🇺🇸'
            }.get(market, '🌍')
            
            pos_data.append({
                'País': country_emoji,
                'Símbolo': symbol,
                'Cantidad': cantidad,
                'Precio Promedio': f"€{precio_promedio:.2f}",
                'Valor Total': f"€{valor_total:.2f}",
                'Mercado': market.replace('_', ' '),
                'Valor_Num': valor_total  # Para ordenamiento
            })
        
        df_positions = pd.DataFrame(pos_data)
        df_positions = df_positions.sort_values('Valor_Num', ascending=False)
        df_positions = df_positions.drop('Valor_Num', axis=1)
        
        # Mostrar tabla con estilo
        st.dataframe(
            df_positions,
            use_container_width=True,
            hide_index=True
        )
    
    def render_trades_timeline(self, data):
        """Timeline de operaciones mejorado"""
        st.markdown('<h2 class="section-title">📊 Historial de Operaciones</h2>', unsafe_allow_html=True)
        
        trades = data['trades']
        
        if not trades:
            st.info("📝 No hay operaciones registradas")
            return
        
        # Preparar datos
        df_trades = pd.DataFrame(trades)
        
        if not df_trades.empty and 'timestamp' in df_trades.columns:
            df_trades['timestamp'] = pd.to_datetime(df_trades['timestamp'])
            df_trades = df_trades.sort_values('timestamp', ascending=False)
            
            # Filtros
            col1, col2, col3 = st.columns(3)
            
            with col1:
                action_filter = st.selectbox(
                    "🔄 Filtrar por Acción:",
                    ["Todas", "BUY", "SELL"],
                    key="action_filter"
                )
            
            with col2:
                if 'market' in df_trades.columns:
                    market_filter = st.selectbox(
                        "🌍 Filtrar por Mercado:",
                        ["Todos"] + sorted(df_trades['market'].unique().tolist()),
                        key="market_filter"
                    )
                else:
                    market_filter = "Todos"
            
            with col3:
                show_recent = st.checkbox("📅 Solo últimas 10 operaciones", value=True)
            
            # Aplicar filtros
            df_filtered = df_trades.copy()
            
            if action_filter != "Todas":
                df_filtered = df_filtered[df_filtered['action'] == action_filter]
            
            if market_filter != "Todos" and 'market' in df_filtered.columns:
                df_filtered = df_filtered[df_filtered['market'] == market_filter]
            
            if show_recent:
                df_filtered = df_filtered.head(10)
            
            # Preparar tabla para mostrar
            if not df_filtered.empty:
                display_data = []
                
                for _, row in df_filtered.iterrows():
                    # Emoji para acción
                    action_emoji = "🟢" if row.get('action') == 'BUY' else "🔴" if row.get('action') == 'SELL' else "⚪"
                    
                    # Emoji para país
                    market = row.get('market', '')
                    country_emoji = {
                        'Spain_IBEX35': '🇪🇸',
                        'Germany_DAX': '🇩🇪', 
                        'France_CAC40': '🇫🇷',
                        'UK_FTSE100': '🇬🇧',
                        'USA_SP500': '🇺🇸'
                    }.get(market, '🌍')
                    
                    display_data.append({
                        'Fecha': row['timestamp'].strftime('%Y-%m-%d'),
                        'Hora': row['timestamp'].strftime('%H:%M:%S'),
                        'País': country_emoji,
                        'Símbolo': row.get('symbol', 'N/A'),
                        'Acción': f"{action_emoji} {row.get('action', 'N/A')}",
                        'Cantidad': row.get('quantity', 0),
                        'Precio': f"€{row.get('price', 0):.2f}",
                        'Valor Total': f"€{row.get('total_value', 0):.2f}"
                    })
                
                df_display = pd.DataFrame(display_data)
                
                st.dataframe(
                    df_display,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Estadísticas rápidas
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    total_ops = len(df_filtered)
                    st.metric("📊 Operaciones Mostradas", total_ops)
                
                with col2:
                    compras = len(df_filtered[df_filtered['action'] == 'BUY'])
                    st.metric("🟢 Compras", compras)
                
                with col3:
                    ventas = len(df_filtered[df_filtered['action'] == 'SELL'])
                    st.metric("🔴 Ventas", ventas)
                
                with col4:
                    if 'total_value' in df_filtered.columns:
                        volumen_total = df_filtered['total_value'].sum()
                        st.metric("💰 Volumen Total", f"€{volumen_total:,.2f}")
    
    def render_bot_status(self):
        """Estado del bot con diseño moderno"""
        st.markdown('<h2 class="section-title">🤖 Estado del Sistema</h2>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Próxima ejecución
            now = datetime.now()
            next_run = now.replace(minute=17, second=0, microsecond=0)
            
            # Encontrar la próxima hora de ejecución (cada 3 horas desde las 01:17)
            while next_run <= now:
                next_run += timedelta(hours=3)
            
            tiempo_restante = next_run - now
            horas = int(tiempo_restante.total_seconds() // 3600)
            minutos = int((tiempo_restante.total_seconds() % 3600) // 60)
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">⏰ Próxima Ejecución</div>
                <div class="metric-value">{horas}h {minutos}m</div>
                <div style="color: #667eea;">
                    {next_run.strftime('%H:%M:%S')} CEST
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">🔄 Frecuencia</div>
                <div class="metric-value">Cada 3h</div>
                <div style="color: #667eea;">
                    Automático 24/7
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            # Estado de archivos
            archivos_ok = 0
            for archivo in self.archivos.values():
                if os.path.exists(archivo):
                    archivos_ok += 1
            
            total_archivos = len(self.archivos)
            estado_color = '#2ca02c' if archivos_ok == total_archivos else '#ff7f0e'
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">📁 Estado Archivos</div>
                <div class="metric-value" style="color: {estado_color};">
                    {archivos_ok}/{total_archivos}
                </div>
                <div style="color: {estado_color};">
                    {'Todos OK' if archivos_ok == total_archivos else 'Verificar archivos'}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">☁️ Plataforma</div>
                <div class="metric-value">Railway</div>
                <div style="color: #667eea;">
                    Cloud Hosting
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    def run(self):
        """Ejecuta el dashboard moderno"""
        # Header principal
        self.render_header()
        
        st.markdown("---")
        
        # Cargar datos
        data = self.load_data()
        metrics = self.calculate_metrics(data)
        
        # Métricas principales - 4 tarjetas claras
        self.render_metrics_cards(metrics)
        
        st.markdown("---")
        
        # Análisis geográfico
        self.render_country_analysis(data)
        
        st.markdown("---")
        
        # Dos columnas para contenido principal
        col1, col2 = st.columns([1, 1])
        
        with col1:
            self.render_positions_table(data)
        
        with col2:
            self.render_bot_status()
        
        st.markdown("---")
        
        # Timeline de operaciones
        self.render_trades_timeline(data)
        
        # Footer moderno
        st.markdown("---")
        st.markdown(f"""
        <div style="text-align: center; padding: 20px; background: linear-gradient(90deg, #667eea, #764ba2); color: white; border-radius: 10px; margin-top: 2rem;">
            <h4>🚀 Trading Bot Pro - Sistema Automatizado de Inversión</h4>
            <p style="margin: 0.5rem 0;">
                ⚡ Powered by Railway Cloud • 🤖 Análisis cada 3 horas • 🌍 5 mercados globales
            </p>
            <p style="margin: 0; font-size: 0.9rem; opacity: 0.8;">
                Última actualización: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} CEST
            </p>
        </div>
        """, unsafe_allow_html=True)

# Ejecutar el dashboard
if __name__ == "__main__":
    dashboard = ModernTradingDashboard()
    dashboard.run()