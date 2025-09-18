#!/usr/bin/env python3
"""
App Launcher - Trading Bot + Dashboard Moderno + Backup Automático
Ejecuta el bot cada 3 horas y mantiene backup completo de logs y datos
"""

import subprocess
import schedule
import time
import logging
import os
import sys
import shutil
import json
from datetime import datetime
from backup_system import TradingBotBackup

# Configurar logging detallado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

# Inicializar sistema de backup
backup_system = TradingBotBackup()

def save_execution_logs(log_content, execution_time):
    """Guarda logs de ejecución en archivo permanente"""
    try:
        # Crear nombre de archivo con timestamp
        log_filename = f"execution_logs_{execution_time.strftime('%Y%m%d_%H%M%S')}.txt"
        log_path = os.path.join(backup_system.backup_dir, log_filename)
        
        # Guardar logs completos
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write(f"=== EJECUCIÓN BOT TRADING ===\n")
            f.write(f"Fecha: {execution_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Timestamp: {execution_time.isoformat()}\n")
            f.write("="*50 + "\n\n")
            f.write(log_content)
            f.write("\n\n" + "="*50)
            f.write(f"\nFin de ejecución: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        logger.info(f"📋 Logs guardados: {log_filename}")
        return log_filename
        
    except Exception as e:
        logger.error(f"❌ Error guardando logs: {e}")
        return None

def ejecutar_bot():
    """Ejecuta el bot de trading con backup completo"""
    execution_time = datetime.now()
    
    try:
        logger.info("🤖 Iniciando ejecución del bot de trading...")
        logger.info(f"⏰ Hora de ejecución: {execution_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # BACKUP ANTES de la ejecución
        logger.info("💾 Creando backup ANTES de ejecutar bot...")
        backup_before = backup_system.backup_before_operation("bot_execution")
        
        # Ejecutar bot con captura completa de output
        logger.info("🚀 Ejecutando trading_bot_international.py...")
        result = subprocess.run(
            ['python', 'trading_bot_international.py'], 
            capture_output=True, 
            text=True, 
            timeout=600  # 10 minutos timeout
        )
        
        # Capturar TODOS los logs del bot
        full_log_content = ""
        if result.stdout:
            full_log_content += "=== STDOUT ===\n"
            full_log_content += result.stdout
            full_log_content += "\n"
        
        if result.stderr:
            full_log_content += "=== STDERR ===\n"  
            full_log_content += result.stderr
            full_log_content += "\n"
        
        # Añadir información de ejecución
        full_log_content += f"\n=== INFO EJECUCIÓN ===\n"
        full_log_content += f"Exit code: {result.returncode}\n"
        full_log_content += f"Duración: {(datetime.now() - execution_time).total_seconds():.2f} segundos\n"
        
        # Guardar logs permanentemente
        log_file = save_execution_logs(full_log_content, execution_time)
        
        # BACKUP DESPUÉS de la ejecución
        logger.info("💾 Creando backup DESPUÉS de ejecutar bot...")
        backup_after = backup_system.backup_after_operation("bot_execution")
        
        # Log de resultados del bot (últimas líneas más importantes)
        if result.stdout:
            stdout_lines = result.stdout.strip().split('\n')
            logger.info("📊 Últimas líneas del bot:")
            for line in stdout_lines[-15:]:  # Últimas 15 líneas
                if line.strip():
                    logger.info(f"  {line}")
        
        # Log del exit code
        logger.info(f"🔍 Exit code: {result.returncode}")
        
        if result.returncode == 0:
            logger.info("✅ Bot ejecutado correctamente")
            
            # Backup adicional con logs incluidos
            backup_with_logs = backup_system.backup_with_logs(full_log_content)
            logger.info(f"📋 Backup completo creado: {len(backup_with_logs)} archivos")
            
        else:
            logger.error(f"❌ Bot falló con código: {result.returncode}")
            if result.stderr:
                logger.error(f"Error details: {result.stderr[:500]}...")
            
            # Backup de emergencia en caso de error
            emergency_backup = backup_system.backup_with_logs(
                f"ERROR EXECUTION:\n{full_log_content}"
            )
            logger.error(f"🚨 Backup de emergencia creado: {len(emergency_backup)} archivos")
            
    except subprocess.TimeoutExpired:
        logger.error("❌ Bot timeout después de 10 minutos")
        timeout_log = f"TIMEOUT ERROR: Bot execution exceeded 10 minutes at {execution_time}"
        backup_system.backup_with_logs(timeout_log)
        
    except Exception as e:
        logger.error(f"❌ Error ejecutando bot: {str(e)}")
        logger.exception("Detalles del error:")
        
        error_log = f"EXECUTION ERROR: {str(e)}\nTime: {execution_time}\nException details: {str(e)}"
        backup_system.backup_with_logs(error_log)

def iniciar_dashboard():
    """Inicia el dashboard moderno usando Popen para no bloquear"""
    try:
        logger.info("🌐 Iniciando dashboard moderno...")
        
        # Usar Popen para no bloquear el hilo principal
        dashboard_process = subprocess.Popen([
            'streamlit', 'run', 'dashboard_modern.py',
            '--server.port=' + str(os.environ.get('PORT', 8080)),
            '--server.address=0.0.0.0',
            '--server.enableCORS=false',
            '--server.enableXsrfProtection=false'
        ])
        
        logger.info("🌐 Dashboard moderno iniciado en background")
        return dashboard_process
        
    except Exception as e:
        logger.error(f"❌ Error iniciando dashboard moderno: {e}")
        return None

def cleanup_old_backups():
    """Limpia backups antiguos para no llenar el disco"""
    try:
        backup_system.cleanup_old_backups(keep_last_n=50)  # Mantener últimos 50 backups
        summary = backup_system.get_backup_summary()
        logger.info(f"🧹 Backup cleanup: {summary['total_backups']} archivos, {summary['backup_size_mb']} MB")
    except Exception as e:
        logger.error(f"❌ Error en cleanup de backups: {e}")

def main():
    """Función principal del app launcher"""
    logger.info("🚀 Iniciando App Launcher: Dashboard Moderno + Bot automático + Backup completo")
    
    # Backup inicial del sistema
    logger.info("💾 Creando backup inicial del sistema...")
    initial_backup = backup_system.backup_json_files("system_startup")
    logger.info(f"📋 Backup inicial: {len(initial_backup)} archivos")
    
    # Ejecutar bot inicial
    logger.info("🔥 Ejecutando bot inicial...")
    ejecutar_bot()
    
    # Iniciar dashboard en background
    logger.info("🌐 Iniciando dashboard moderno...")
    dashboard_process = iniciar_dashboard()
    
    # Programar bot cada 3 horas
    schedule.every(3).hours.do(ejecutar_bot)
    logger.info("⏰ Bot programado cada 3 horas con backup automático")
    
    # Programar cleanup diario
    schedule.every().day.at("02:00").do(cleanup_old_backups)
    logger.info("🧹 Cleanup de backups programado diariamente a las 02:00")
    
    # Loop principal
    logger.info("🔄 Iniciando loop principal...")
    
    try:
        while True:
            # Ejecutar tareas programadas
            schedule.run_pending()
            
            # Verificar que el dashboard sigue funcionando
            if dashboard_process and dashboard_process.poll() is not None:
                logger.warning("⚠️ Dashboard se detuvo, reiniciando...")
                dashboard_process = iniciar_dashboard()
            
            # Verificar estado de backups cada hora
            current_time = datetime.now()
            if current_time.minute == 0:  # Cada hora en punto
                try:
                    summary = backup_system.get_backup_summary()
                    logger.info(f"📊 Estado backups: {summary['total_backups']} archivos, {summary['backup_size_mb']} MB")
                except:
                    pass
            
            # Esperar 60 segundos antes del próximo check
            time.sleep(60)
            
    except KeyboardInterrupt:
        logger.info("🛑 Deteniendo app launcher...")
        if dashboard_process:
            dashboard_process.terminate()
            
        # Backup final al cerrar
        final_backup = backup_system.backup_json_files("system_shutdown")
        logger.info(f"💾 Backup final creado: {len(final_backup)} archivos")
        
    except Exception as e:
        logger.error(f"❌ Error en loop principal: {str(e)}")
        logger.exception("Detalles del error:")
        
        # Backup de emergencia
        emergency_log = f"SYSTEM ERROR: {str(e)}\nTime: {datetime.now()}"
        backup_system.backup_with_logs(emergency_log)
        
        # Reintentar después de 5 minutos
        logger.info("🔄 Reintentando en 5 minutos...")
        time.sleep(300)

if __name__ == "__main__":
    main()