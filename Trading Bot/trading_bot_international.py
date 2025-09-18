#!/usr/bin/env python3
"""
Bot de Trading Internacional con Memoria Persistente
Versión corregida que no duplica operaciones
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
import time
import logging
import json
import os
import re

class InternationalTradingBotWithMemory:
    def __init__(self, capital_inicial=10000):
        self.capital_inicial = capital_inicial
        
        # Archivos de persistencia
        self.positions_file = "bot_positions.json"
        self.trades_file = "bot_trades.json" 
        self.state_file = "bot_state.json"
        
        # Cargar estado persistente
        self.load_persistent_state()
        
        # Configuración super agresiva
        self.max_position_size = 0.08  # 8% por posición
        self.stop_loss_pct = 0.07      # 7% stop loss
        self.take_profit_pct = 0.15    # 15% take profit
        self.rsi_buy_threshold = 70    # Comprar si RSI < 70
        self.rsi_sell_threshold = 80   # Vender si RSI > 80
        
        # Configurar logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('international_trading_bot.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # Mercados y empresas
        self.markets = {
            'Spain_IBEX35': {
                'symbols': ['SAN.MC', 'BBVA.MC', 'IBE.MC', 'TEF.MC', 'REP.MC', 
                           'ITX.MC', 'ACS.MC', 'AENA.MC', 'BKT.MC', 'ELE.MC'],
                'currency': 'EUR',
                'timezone': 'Europe/Madrid'
            },
            'Germany_DAX': {
                'symbols': ['SAP.DE', 'ASML.AS', 'BAS.DE', 'SIE.DE', 'ALV.DE',
                           'DTE.DE', 'VNA.DE', 'BMW.DE'],
                'currency': 'EUR', 
                'timezone': 'Europe/Berlin'
            },
            'France_CAC40': {
                'symbols': ['MC.PA', 'OR.PA', 'TTE.PA', 'BNP.PA', 'SAF.PA',
                           'AIR.PA', 'SU.PA', 'BN.PA'],
                'currency': 'EUR',
                'timezone': 'Europe/Paris'
            },
            'UK_FTSE100': {
                'symbols': ['SHEL.L', 'AZN.L', 'BP.L', 'HSBA.L', 'VOD.L'],
                'currency': 'GBP',
                'timezone': 'Europe/London'
            },
            'USA_SP500': {
                'symbols': ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA',
                           'TSLA', 'META', 'BRK-B', 'V', 'JNJ'],
                'currency': 'USD',
                'timezone': 'America/New_York'
            }
        }
    
    def load_persistent_state(self):
        """Cargar estado persistente desde archivos"""
        try:
            # Cargar posiciones actuales
            if os.path.exists(self.positions_file):
                with open(self.positions_file, 'r') as f:
                    self.positions = json.load(f)
            else:
                self.positions = {}
            
            # Cargar historial de trades
            if os.path.exists(self.trades_file):
                with open(self.trades_file, 'r') as f:
                    self.trade_history = json.load(f)
            else:
                self.trade_history = []
            
            # Cargar estado general
            if os.path.exists(self.state_file):
                with open(self.state_file, 'r') as f:
                    state = json.load(f)
                    self.efectivo_actual = state.get('efectivo_actual', self.capital_inicial)
                    self.total_operaciones = state.get('total_operaciones', 0)
            else:
                self.efectivo_actual = self.capital_inicial
                self.total_operaciones = 0
                
        except Exception as e:
            print(f"Error cargando estado: {e}")
            # Estado por defecto si hay error
            self.positions = {}
            self.trade_history = []
            self.efectivo_actual = self.capital_inicial
            self.total_operaciones = 0
    
    def save_persistent_state(self):
        """Guardar estado persistente en archivos"""
        try:
            # Guardar posiciones
            with open(self.positions_file, 'w') as f:
                json.dump(self.positions, f, indent=2, default=str)
            
            # Guardar trades
            with open(self.trades_file, 'w') as f:
                json.dump(self.trade_history, f, indent=2, default=str)
            
            # Guardar estado general
            state = {
                'efectivo_actual': self.efectivo_actual,
                'total_operaciones': self.total_operaciones,
                'ultima_actualizacion': datetime.now().isoformat()
            }
            with open(self.state_file, 'w') as f:
                json.dump(state, f, indent=2, default=str)
                
        except Exception as e:
            self.logger.error(f"Error guardando estado: {e}")
    
    def get_stock_data(self, symbol, period='3mo'):
        """Obtener datos de una acción"""
        try:
            stock = yf.Ticker(symbol)
            data = stock.history(period=period)
            
            if data.empty:
                return None
            
            # Calcular indicadores técnicos
            data['SMA_20'] = data['Close'].rolling(window=20).mean()
            data['SMA_50'] = data['Close'].rolling(window=50).mean()
            
            # RSI
            delta = data['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            data['RSI'] = 100 - (100 / (1 + rs))
            
            return data
            
        except Exception as e:
            self.logger.error(f"Error obteniendo datos para {symbol}: {e}")
            return None
    
    def calculate_position_size(self, price):
        """Calcular tamaño de posición basado en efectivo disponible"""
        max_investment = self.efectivo_actual * self.max_position_size
        quantity = int(max_investment / price)
        return quantity, max_investment
    
    def should_buy(self, data, symbol):
        """Decidir si comprar una acción"""
        if data is None or len(data) < 50:
            return False, "Datos insuficientes"
        
        # Verificar si ya tenemos esta posición
        if symbol in self.positions and self.positions[symbol]['quantity'] > 0:
            return False, f"Ya tenemos posición en {symbol}"
        
        current_price = data['Close'].iloc[-1]
        current_rsi = data['RSI'].iloc[-1]
        sma_20 = data['SMA_20'].iloc[-1]
        sma_50 = data['SMA_50'].iloc[-1]
        
        # Verificar datos válidos
        if pd.isna(current_rsi) or pd.isna(sma_20) or pd.isna(sma_50):
            return False, "Indicadores no disponibles"
        
        # Calcular cantidad posible
        quantity, max_investment = self.calculate_position_size(current_price)
        
        if quantity == 0:
            return False, f"Efectivo insuficiente (€{self.efectivo_actual:.2f})"
        
        # Estrategia de compra
        buy_signals = []
        
        # 1. Cruce de medias móviles + RSI favorable
        if sma_20 > sma_50 and current_rsi < self.rsi_buy_threshold:
            buy_signals.append("Tendencia alcista + RSI favorable")
        
        # 2. Sobreventa extrema recuperándose
        if current_rsi < 40 and sma_20 > sma_50:
            buy_signals.append("Sobreventa recuperándose")
        
        # 3. Momentum positivo
        price_change_5d = ((current_price / data['Close'].iloc[-6]) - 1) * 100
        if price_change_5d > 1.5 and current_rsi < 75 and sma_20 > sma_50:
            buy_signals.append("Momentum positivo")
        
        if buy_signals:
            return True, f"Señales: {'; '.join(buy_signals)}"
        
        return False, f"Sin señales (RSI: {current_rsi:.1f})"
    
    def should_sell(self, data, symbol):
        """Decidir si vender una acción"""
        if symbol not in self.positions or self.positions[symbol]['quantity'] == 0:
            return False, "No hay posición"
        
        if data is None:
            return False, "Sin datos"
        
        current_price = data['Close'].iloc[-1]
        current_rsi = data['RSI'].iloc[-1]
        sma_20 = data['SMA_20'].iloc[-1]
        sma_50 = data['SMA_50'].iloc[-1]
        
        position = self.positions[symbol]
        buy_price = position['avg_price']
        
        # Calcular ganancia/pérdida
        price_change = (current_price - buy_price) / buy_price
        
        # Stop loss
        if price_change <= -self.stop_loss_pct:
            return True, f"Stop loss ({price_change*100:.1f}%)"
        
        # Take profit
        if price_change >= self.take_profit_pct:
            return True, f"Take profit ({price_change*100:.1f}%)"
        
        # Señal técnica de venta
        if current_rsi > self.rsi_sell_threshold:
            return True, f"Sobrecompra (RSI: {current_rsi:.1f})"
        
        # Tendencia bajista
        if sma_20 < sma_50 and current_rsi > 60:
            return True, "Tendencia bajista"
        
        return False, f"Mantener (RSI: {current_rsi:.1f}, Cambio: {price_change*100:.1f}%)"
    
    def execute_buy(self, symbol, data, market_name):
        """Ejecutar compra de una acción"""
        current_price = data['Close'].iloc[-1]
        quantity, max_investment = self.calculate_position_size(current_price)
        
        if quantity == 0:
            return False
        
        total_cost = quantity * current_price
        
        # Verificar efectivo suficiente
        if total_cost > self.efectivo_actual:
            return False
        
        # Ejecutar compra
        self.efectivo_actual -= total_cost
        
        # Actualizar posiciones
        if symbol in self.positions:
            # Actualizar posición existente (promedio ponderado)
            old_qty = self.positions[symbol]['quantity']
            old_price = self.positions[symbol]['avg_price']
            old_value = old_qty * old_price
            
            new_qty = old_qty + quantity
            new_avg_price = (old_value + total_cost) / new_qty
            
            self.positions[symbol] = {
                'quantity': new_qty,
                'avg_price': new_avg_price,
                'market': market_name,
                'last_update': datetime.now().isoformat()
            }
        else:
            # Nueva posición
            self.positions[symbol] = {
                'quantity': quantity,
                'avg_price': current_price,
                'market': market_name,
                'last_update': datetime.now().isoformat()
            }
        
        # Registrar trade
        trade = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'action': 'BUY',
            'quantity': quantity,
            'price': current_price,
            'total_value': total_cost,
            'market': market_name
        }
        
        self.trade_history.append(trade)
        self.total_operaciones += 1
        
        # Log
        self.logger.info(f"COMPRA: {quantity} x {symbol} a {current_price:.2f} EUR (€{current_price:.2f}) = €{total_cost:.2f} total")
        self.logger.info(f"Mercado: {market_name}")
        
        return True
    
    def execute_sell(self, symbol, data, reason):
        """Ejecutar venta de una acción"""
        if symbol not in self.positions or self.positions[symbol]['quantity'] == 0:
            return False
        
        current_price = data['Close'].iloc[-1]
        position = self.positions[symbol]
        quantity = position['quantity']
        total_value = quantity * current_price
        
        # Ejecutar venta
        self.efectivo_actual += total_value
        
        # Registrar trade
        trade = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'action': 'SELL',
            'quantity': quantity,
            'price': current_price,
            'total_value': total_value,
            'market': position['market'],
            'reason': reason
        }
        
        self.trade_history.append(trade)
        self.total_operaciones += 1
        
        # Calcular ganancia/pérdida
        buy_price = position['avg_price']
        profit_loss = (current_price - buy_price) * quantity
        profit_pct = ((current_price - buy_price) / buy_price) * 100
        
        # Eliminar posición
        self.positions[symbol] = {
            'quantity': 0,
            'avg_price': 0,
            'market': position['market'],
            'last_update': datetime.now().isoformat()
        }
        
        # Log
        self.logger.info(f"VENTA: {quantity} x {symbol} a {current_price:.2f} EUR = €{total_value:.2f} total")
        self.logger.info(f"Razón: {reason}")
        self.logger.info(f"Ganancia/Pérdida: €{profit_loss:.2f} ({profit_pct:+.1f}%)")
        
        return True
    
    def analyze_symbol(self, symbol, market_name):
        """Analizar una acción específica"""
        data = self.get_stock_data(symbol)
        
        if data is None:
            return "SKIP", "Sin datos"
        
        # Verificar si ya tenemos posición
        if symbol in self.positions and self.positions[symbol]['quantity'] > 0:
            # Evaluar venta
            should_sell, sell_reason = self.should_sell(data, symbol)
            if should_sell:
                if self.execute_sell(symbol, data, sell_reason):
                    return "SELL", sell_reason
                else:
                    return "HOLD", f"Error vendiendo: {sell_reason}"
            else:
                return "HOLD", sell_reason
        else:
            # Evaluar compra
            should_buy, buy_reason = self.should_buy(data, symbol)
            if should_buy:
                if self.execute_buy(symbol, data, market_name):
                    return "BUY", buy_reason
                else:
                    return "HOLD", f"Error comprando: {buy_reason}"
            else:
                return "HOLD", buy_reason
    
    def get_portfolio_summary(self):
        """Obtener resumen del portfolio"""
        valor_posiciones = 0
        posiciones_activas = 0
        
        for symbol, position in self.positions.items():
            if position['quantity'] > 0:
                posiciones_activas += 1
                # Obtener precio actual para valoración
                try:
                    data = self.get_stock_data(symbol, period='5d')
                    if data is not None:
                        current_price = data['Close'].iloc[-1]
                        valor_posiciones += position['quantity'] * current_price
                    else:
                        # Usar precio promedio si no hay datos actuales
                        valor_posiciones += position['quantity'] * position['avg_price']
                except:
                    valor_posiciones += position['quantity'] * position['avg_price']
        
        valor_total = self.efectivo_actual + valor_posiciones
        retorno_total = valor_total - self.capital_inicial
        retorno_pct = (retorno_total / self.capital_inicial) * 100
        
        return {
            'capital_inicial': self.capital_inicial,
            'efectivo_actual': self.efectivo_actual,
            'valor_posiciones': valor_posiciones,
            'valor_total': valor_total,
            'retorno_total': retorno_total,
            'retorno_pct': retorno_pct,
            'posiciones_activas': posiciones_activas,
            'total_operaciones': self.total_operaciones
        }
    
    def run_analysis(self):
        """Ejecutar análisis completo"""
        self.logger.info("Bot internacional inicializado - PARÁMETROS SUPER AGRESIVOS:")
        self.logger.info(f"   Capital inicial: €{self.capital_inicial:,}")
        self.logger.info(f"   Efectivo actual: €{self.efectivo_actual:,.2f}")
        self.logger.info(f"   Mercados: {len(self.markets)}")
        
        total_symbols = sum(len(market['symbols']) for market in self.markets.values())
        self.logger.info(f"   Empresas totales: {total_symbols}")
        
        for market_name, market_info in self.markets.items():
            self.logger.info(f"   {market_name}: {len(market_info['symbols'])} empresas ({market_info['currency']})")
        
        self.logger.info("=== ANÁLISIS GLOBAL DE MERCADOS ===")
        
        # Contadores
        signals = {'buy': 0, 'sell': 0, 'hold': 0, 'skip': 0}
        
        symbol_count = 0
        for market_name, market_info in self.markets.items():
            for symbol in market_info['symbols']:
                symbol_count += 1
                self.logger.info(f"[{symbol_count}/{total_symbols}] {symbol} ({market_name})")
                
                try:
                    action, reason = self.analyze_symbol(symbol, market_name)
                    signals[action.lower()] += 1
                    
                except Exception as e:
                    self.logger.error(f"Error analizando {symbol}: {e}")
                    signals['skip'] += 1
                
                # Pequeña pausa para no saturar APIs
                time.sleep(0.1)
        
        # Guardar estado después del análisis
        self.save_persistent_state()
        
        # Resumen final
        self.logger.info("Análisis completado, generando resumen...")
        
        portfolio = self.get_portfolio_summary()
        
        self.logger.info("💰 RESUMEN PORTFOLIO GLOBAL:")
        self.logger.info(f"   Capital inicial:     €{portfolio['capital_inicial']:10,.2f}")
        self.logger.info(f"   Efectivo actual:     €{portfolio['efectivo_actual']:10,.2f}")
        self.logger.info(f"   Valor posiciones:    €{portfolio['valor_posiciones']:10,.2f}")
        self.logger.info(f"   Valor portfolio:     €{portfolio['valor_total']:10,.2f}")
        self.logger.info(f"   Retorno total:       €{portfolio['retorno_total']:10,.2f} ({portfolio['retorno_pct']:+.2f}%)")
        self.logger.info(f"   Posiciones activas:  {portfolio['posiciones_activas']:10}")
        self.logger.info(f"   Operaciones totales: {portfolio['total_operaciones']:10}")
        
        self.logger.info(f"Señales generadas: {signals['buy']} compras, {signals['sell']} ventas, {signals['hold']} holds, {signals['skip']} skips")
        
        return portfolio

def main():
    """Función principal"""
    bot = InternationalTradingBotWithMemory()
    
    try:
        portfolio = bot.run_analysis()
        print(f"\n🎯 Análisis completado.")
        print(f"💰 Portfolio: €{portfolio['valor_total']:,.2f} (Retorno: {portfolio['retorno_pct']:+.2f}%)")
        print(f"📊 Posiciones: {portfolio['posiciones_activas']} activas")
        print(f"💵 Efectivo: €{portfolio['efectivo_actual']:,.2f}")
        
    except KeyboardInterrupt:
        print("\n⏹️ Análisis interrumpido por el usuario")
    except Exception as e:
        print(f"\n❌ Error en el análisis: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()