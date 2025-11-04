# PowerShell script to update OLLAMA_BASE_URL in backend/.env
# This fixes the Docker networking issue by using the actual Windows host IP

$envFile = "backend\.env"
$hostIP = "192.168.0.30"

if (Test-Path $envFile) {
    # Read current file
    $content = Get-Content $envFile
    
    # Update or add OLLAMA_BASE_URL
    $updated = $false
    $newContent = @()
    
    foreach ($line in $content) {
        if ($line -match "^OLLAMA_BASE_URL=") {
            $newContent += "OLLAMA_BASE_URL=http://${hostIP}:11434"
            $updated = $true
            Write-Host "Updated OLLAMA_BASE_URL to http://${hostIP}:11434" -ForegroundColor Green
        } else {
            $newContent += $line
        }
    }
    
    if (-not $updated) {
        $newContent += "OLLAMA_BASE_URL=http://${hostIP}:11434"
        Write-Host "Added OLLAMA_BASE_URL=http://${hostIP}:11434" -ForegroundColor Green
    }
    
    # Write back to file
    $newContent | Set-Content $envFile
    Write-Host "`nUpdated $envFile successfully!" -ForegroundColor Green
    Write-Host "Now restart the backend: docker-compose restart backend" -ForegroundColor Yellow
} else {
    Write-Host "Error: $envFile not found!" -ForegroundColor Red
    Write-Host "Please create it from backend\env.example.txt first" -ForegroundColor Yellow
}




