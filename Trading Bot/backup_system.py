#!/usr/bin/env python3
"""
Sistema de backup automático para preservar datos del bot
"""

import json
import os
import shutil
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class TradingBotBackup:
    """Sistema de backup para datos del bot de trading"""
    
    def __init__(self):
        self.backup_dir = "backups"
        self.ensure_backup_directory()
        
    def ensure_backup_directory(self):
        """Crea directorio de backup si no existe"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
            logger.info(f"📁 Directorio de backup creado: {self.backup_dir}")
    
    def create_timestamp(self):
        """Genera timestamp para archivos de backup"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def backup_json_files(self, operation_type="manual"):
        """Crea backup de todos los archivos JSON"""
        timestamp = self.create_timestamp()
        files_backed_up = []
        
        json_files = [
            'bot_trades.json',
            'bot_positions.json', 
            'bot_state.json'
        ]
        
        for filename in json_files:
            if os.path.exists(filename):
                # Nombre del backup
                backup_name = f"{operation_type}_{filename.replace('.json', '')}_{timestamp}.json"
                backup_path = os.path.join(self.backup_dir, backup_name)
                
                # Copiar archivo
                shutil.copy2(filename, backup_path)
                files_backed_up.append(backup_name)
                logger.info(f"💾 Backup creado: {backup_name}")
        
        return files_backed_up
    
    def backup_before_operation(self, operation_type):
        """Backup antes de una operación específica"""
        logger.info(f"💾 Creando backup antes de: {operation_type}")
        return self.backup_json_files(f"before_{operation_type}")
    
    def backup_after_operation(self, operation_type):
        """Backup después de una operación específica"""
        logger.info(f"💾 Creando backup después de: {operation_type}")
        return self.backup_json_files(f"after_{operation_type}")
    
    def backup_daily(self):
        """Backup diario automático"""
        return self.backup_json_files("daily")
    
    def backup_with_logs(self, log_content):
        """Backup que incluye logs específicos"""
        timestamp = self.create_timestamp()
        
        # Backup normal de JSONs
        json_backups = self.backup_json_files("with_logs")
        
        # Guardar logs
        log_filename = f"operation_logs_{timestamp}.txt"
        log_path = os.path.join(self.backup_dir, log_filename)
        
        with open(log_path, 'w', encoding='utf-8') as f:
            f.write(f"Backup creado: {datetime.now()}\n")
            f.write("="*50 + "\n")
            f.write(log_content)
        
        logger.info(f"📋 Logs guardados: {log_filename}")
        
        return json_backups + [log_filename]
    
    def restore_from_backup(self, backup_timestamp):
        """Restaura archivos desde un backup específico"""
        restored_files = []
        
        json_files = ['trades', 'positions', 'state']
        
        for file_type in json_files:
            # Buscar archivo de backup
            backup_pattern = f"*_{file_type}_{backup_timestamp}.json"
            backup_files = [f for f in os.listdir(self.backup_dir) if f.endswith(f"_{file_type}_{backup_timestamp}.json")]
            
            if backup_files:
                backup_file = backup_files[0]
                backup_path = os.path.join(self.backup_dir, backup_file)
                target_path = f"bot_{file_type}.json"
                
                shutil.copy2(backup_path, target_path)
                restored_files.append(target_path)
                logger.info(f"🔄 Restaurado: {target_path} desde {backup_file}")
        
        return restored_files
    
    def list_backups(self):
        """Lista todos los backups disponibles"""
        if not os.path.exists(self.backup_dir):
            return []
        
        backup_files = os.listdir(self.backup_dir)
        backup_files.sort(reverse=True)  # Más recientes primero
        
        return backup_files
    
    def cleanup_old_backups(self, keep_last_n=20):
        """Limpia backups antiguos, manteniendo los últimos N"""
        backups = self.list_backups()
        
        if len(backups) > keep_last_n:
            to_delete = backups[keep_last_n:]
            
            for backup_file in to_delete:
                backup_path = os.path.join(self.backup_dir, backup_file)
                os.remove(backup_path)
                logger.info(f"🗑️ Backup antiguo eliminado: {backup_file}")
    
    def get_backup_summary(self):
        """Resumen del estado de backups"""
        backups = self.list_backups()
        
        summary = {
            'total_backups': len(backups),
            'backup_directory': self.backup_dir,
            'latest_backup': backups[0] if backups else None,
            'backup_size_mb': self._calculate_backup_size()
        }
        
        return summary
    
    def _calculate_backup_size(self):
        """Calcula el tamaño total de backups"""
        total_size = 0
        
        if os.path.exists(self.backup_dir):
            for filename in os.listdir(self.backup_dir):
                filepath = os.path.join(self.backup_dir, filename)
                if os.path.isfile(filepath):
                    total_size += os.path.getsize(filepath)
        
        return round(total_size / (1024 * 1024), 2)  # MB


# Funciones de utilidad para integrar en el bot
def backup_before_bot_execution():
    """Backup antes de ejecutar el bot"""
    backup_system = TradingBotBackup()
    return backup_system.backup_before_operation("bot_execution")

def backup_after_bot_execution():
    """Backup después de ejecutar el bot"""
    backup_system = TradingBotBackup()
    return backup_system.backup_after_operation("bot_execution")

def backup_before_trade(symbol, action):
    """Backup antes de una operación específica"""
    backup_system = TradingBotBackup()
    return backup_system.backup_before_operation(f"trade_{action}_{symbol}")

def backup_after_trade(symbol, action):
    """Backup después de una operación específica"""
    backup_system = TradingBotBackup()
    return backup_system.backup_after_operation(f"trade_{action}_{symbol}")

def daily_backup():
    """Backup diario"""
    backup_system = TradingBotBackup()
    return backup_system.backup_daily()

def emergency_backup_with_logs(logs):
    """Backup de emergencia con logs"""
    backup_system = TradingBotBackup()
    return backup_system.backup_with_logs(logs)

# Ejemplo de uso
if __name__ == "__main__":
    # Crear sistema de backup
    backup_system = TradingBotBackup()
    
    # Crear backup
    files = backup_system.backup_json_files("test")
    print(f"Archivos respaldados: {files}")
    
    # Mostrar resumen
    summary = backup_system.get_backup_summary()
    print(f"Resumen de backups: {summary}")