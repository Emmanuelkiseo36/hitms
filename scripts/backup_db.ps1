# HITMS PostgreSQL backup (Windows PowerShell)
param(
    [string]$BackupDir = ".\backups"
)

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$outDir = Join-Path $PSScriptRoot "..\$BackupDir"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$file = Join-Path $outDir "hitms_backup_$timestamp.sql"

$env:PGPASSWORD = $env:POSTGRES_PASSWORD
pg_dump -U $env:POSTGRES_USER -h $env:POSTGRES_HOST $env:POSTGRES_DB | Out-File -Encoding utf8 $file
Write-Host "Backup saved to $file"
