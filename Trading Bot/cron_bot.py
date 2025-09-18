#!/usr/bin/env python3
"""
Bot automático para Railway - Se ejecuta cada 3 horas
"""

import schedule
import time
import logging
from datetime import datetime
import subprocess
import sys
import os

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cron_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def ejecutar_bot():
    """Ejecuta el bot de trading"""
    try:
        logger.info("🤖 Iniciando ejecución automática del bot...")
        
        # Importar y ejecutar el bot
        from trading_bot_international import main
        
        # Ejecutar el bot
        resultado = main()
        
        logger.info(f"✅ Bot ejecutado correctamente: {resultado}")
        
    except Exception as e:
        logger.error(f"❌ Error ejecutando bot: {str(e)}")
        logger.exception("Detalles del error:")

def main_cron():
    """Función principal del cron"""
    logger.info("🚀 Iniciando sistema de cron para bot de trading...")
    logger.info("⏰ Programado para ejecutar cada 3 horas")
    
    # Programar el bot cada 3 horas
    schedule.every(3).hours.do(ejecutar_bot)
    
    # También ejecutar inmediatamente al inicio
    logger.info("🔥 Ejecutando bot inicial...")
    ejecutar_bot()
    
    # Loop principal
    while True:
        try:
            schedule.run_pending()
            time.sleep(60)  # Revisar cada minuto
            
        except KeyboardInterrupt:
            logger.info("🛑 Deteniendo cron bot...")
            break
        except Exception as e:
            logger.error(f"❌ Error en loop principal: {str(e)}")
            time.sleep(300)  # Esperar 5 minutos antes de reintentar

if __name__ == "__main__":
    main_cron()