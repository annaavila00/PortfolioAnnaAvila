#!/usr/bin/env python3
"""
Script para restaurar las ventas perdidas en los archivos JSON
"""

import json
import os
from datetime import datetime

def restore_lost_trades():
    """Restaura las ventas perdidas de REP.MC y JNJ"""
    
    # Cargar archivos actuales
    print("📂 Cargando archivos JSON actuales...")
    
    # Cargar trades
    with open('bot_trades.json', 'r') as f:
        trades = json.load(f)
    
    # Cargar positions
    with open('bot_positions.json', 'r') as f:
        positions = json.load(f)
    
    # Cargar state
    with open('bot_state.json', 'r') as f:
        state = json.load(f)
    
    print(f"Estado actual: {len(trades)} operaciones, {len(positions)} posiciones")
    print(f"Efectivo actual: €{state['efectivo_actual']:.2f}")
    
    # Backup de archivos originales
    print("💾 Creando backup de archivos originales...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    with open(f'backup_trades_{timestamp}.json', 'w') as f:
        json.dump(trades, f, indent=2)
    
    with open(f'backup_positions_{timestamp}.json', 'w') as f:
        json.dump(positions, f, indent=2)
    
    with open(f'backup_state_{timestamp}.json', 'w') as f:
        json.dump(state, f, indent=2)
    
    # Añadir venta 1: REP.MC
    print("🔄 Añadiendo venta 1: REP.MC...")
    
    venta_rep = {
        "timestamp": "2025-07-16T10:19:07.088000",
        "symbol": "REP.MC",
        "action": "SELL",
        "quantity": 48,
        "price": 12.98,
        "total_value": 623.28,
        "market": "Spain_IBEX35",
        "reason": "Sobrecompra (RSI: 81.5)",
        "gain_loss": 8.16,
        "gain_loss_pct": 1.3
    }
    
    trades.append(venta_rep)
    
    # Eliminar REP.MC de posiciones (vendida completamente)
    if "REP.MC" in positions:
        print("  ✅ Eliminando REP.MC de posiciones (vendida)")
        del positions["REP.MC"]
    
    # Actualizar efectivo con venta REP.MC
    state["efectivo_actual"] += 623.28
    
    # Añadir venta 2: JNJ
    print("🔄 Añadiendo venta 2: JNJ...")
    
    venta_jnj = {
        "timestamp": "2025-07-16T16:19:37.393000",
        "symbol": "JNJ",
        "action": "SELL", 
        "quantity": 1,
        "price": 165.00,
        "total_value": 165.00,
        "market": "USA_SP500",
        "reason": "Sobrecompra (RSI: 81.0)",
        "gain_loss": 9.68,
        "gain_loss_pct": 6.2
    }
    
    trades.append(venta_jnj)
    
    # Eliminar JNJ de posiciones (vendida completamente)
    if "JNJ" in positions:
        print("  ✅ Eliminando JNJ de posiciones (vendida)")
        del positions["JNJ"]
    
    # Actualizar efectivo con venta JNJ
    state["efectivo_actual"] += 165.00
    
    # Actualizar contadores
    state["total_operaciones"] = len(trades)
    
    # Guardar archivos actualizados
    print("💾 Guardando archivos actualizados...")
    
    with open('bot_trades.json', 'w') as f:
        json.dump(trades, f, indent=2)
    
    with open('bot_positions.json', 'w') as f:
        json.dump(positions, f, indent=2)
    
    with open('bot_state.json', 'w') as f:
        json.dump(state, f, indent=2)
    
    print("✅ Restauración completada!")
    print(f"📊 Nuevo estado:")
    print(f"   • Operaciones: {len(trades)}")
    print(f"   • Posiciones: {len(positions)}")
    print(f"   • Efectivo: €{state['efectivo_actual']:.2f}")
    print(f"   • Total ventas añadidas: €788.28 (REP.MC + JNJ)")
    print(f"   • Ganancia total de ventas: €17.84")

if __name__ == "__main__":
    restore_lost_trades()