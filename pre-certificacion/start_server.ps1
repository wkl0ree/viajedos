<#
Start_server.ps1
Activa el .venv local y ejecuta server.py (modo desarrollo).
Usar desde la carpeta del proyecto: .\start_server.ps1
#>
try {
    $venvActivate = Join-Path $PSScriptRoot '.venv\Scripts\Activate.ps1'
    if (Test-Path $venvActivate) {
        . $venvActivate
        Write-Host "Entorno virtual activado: $env:VIRTUAL_ENV"
    } else {
        Write-Error "No se encontró el script de activación en $venvActivate. Asegúrate de crear el venv (.venv)."
        exit 1
    }

    Write-Host "Iniciando server.py (puerto 5041) ... Ctrl+C para detener"
    # Ejecutar Python en primer plano para ver cualquier excepción
    python server.py
}
catch {
    Write-Error "Error al ejecutar start_server.ps1: $_"
    exit 1
}
