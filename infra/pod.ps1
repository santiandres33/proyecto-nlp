<#
.SYNOPSIS
    Control del pod de RunPod del proyecto NLP (MASTER_PLAN, D09 rev. 2026-12-01).

.DESCRIPTION
    pod start    Crea el pod (Secure Cloud + volumen del proyecto), espera a que arranque,
                 apunta el alias SSH "runpod" a su IP y puerto, y lo prepara.
    pod start -GpuFija
                 Igual, pero solo con la GPU fijada para B, C y test (D21: RTX PRO 4000 Blackwell). Usarlo desde
                 E07; si no hay capacidad, espera hasta -WaitMin sin probar otras GPUs.
    pod stop     Termina el pod. El volumen (/workspace) no se toca.
    pod status   Muestra los pods de la cuenta (si aparece alguno, está cobrando).
    pod migrate  Solo una vez: sube el proyecto local (sin data/ ni artifacts/) a /workspace/proyecto.
                 Se ejecuta desde la carpeta raíz del proyecto, con un pod encendido.

    Requisitos en el PC: variable de entorno de usuario RUNPOD_API_KEY y la clave SSH dedicada
    ~/.ssh/runpod_ed25519 (sin contraseña; si se le pone una, debe estar cargada en el ssh-agent).
    pod start registra la clave pública en RunPod si falta. La clave de la API nunca se escribe en archivos.
    El token de Hugging Face vive como secret de RunPod (hf_token) y llega al pod como HF_TOKEN;
    nunca se escribe en archivos del proyecto.
    Compatible con PowerShell 7 y Windows PowerShell 5.1.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet("start", "stop", "status", "migrate")]
    [string]$Action = "status",
    [int]$WaitMin = 15,  # start: minutos máximos reintentando mientras no haya capacidad (no se cobra mientras espera)
    [switch]$GpuFija     # start: solo la GPU de D21 (B, C y test), sin alternativas
)
$RetryEverySec = 15

[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12  # Windows PowerShell 5.1

# ------------------------------------------------------------------ Configuración (D09 rev.)
$Config = @{
    PodName         = "proyecto-nlp"
    VolumeId        = "ajy8bmcxxk"          # network volume "proyecto-nlp" (EU-RO-1, 50 GB, STANDARD)
    DataCenter      = "EU-RO-1"             # el de más variedad de GPUs bajo 2 USD/h (muestreo 2026-12-01)
    Image           = "runpod/pytorch:2.2.0-cu1281-torch2130-ubuntu2404"
    MinCuda         = "12.8"                # el driver del servidor debe soportar la CUDA de la imagen
    # En orden de precio, todas con >= 20 GB y bf16 nativo. B, C y test usan solo FixedGpu (D21, con -GpuFija).
    FixedGpu        = "NVIDIA RTX PRO 4000 Blackwell"  # D21 (2026-12-02): GPU de B, C y test; medida en E04
    GpuCandidates   = @("NVIDIA RTX A4500", "NVIDIA RTX 4000 Ada Generation", "NVIDIA RTX PRO 4000 Blackwell",
                        "NVIDIA L4", "NVIDIA RTX PRO 4500 Blackwell", "NVIDIA GeForce RTX 4090")
    ContainerDiskGb = 30
    GitRemote       = "git@github.com:santiandres33/proyecto-nlp.git"
    RemoteProject   = "/workspace/proyecto"
    SshAlias        = "runpod"
    SshKeyName      = "runpod_ed25519"      # clave dedicada en ~/.ssh (2026-12-01)
}
$ApiBase    = "https://api.runpod.io/v2"
$SshDir     = Join-Path $HOME ".ssh"
$SshConfig  = Join-Path $SshDir "config"
$KnownHosts = Join-Path $SshDir "known_hosts_runpod"
$BlockStart = "# >>> runpod (gestionado por pod.ps1; no editar a mano)"
$BlockEnd   = "# <<< runpod"

# Script que prepara cada pod nuevo. Los marcadores __X__ se reemplazan antes de enviarlo.
$BootstrapTemplate = @'
set -euo pipefail
H=/workspace/.home
mkdir -p "$H/.ssh" "$H/.claude" "$H/.vscode-server" /workspace/.cache/huggingface /workspace/.cache/pip /root/.ssh
chmod 700 "$H/.ssh" /root/.ssh

# 1) Variables de entorno del proyecto para terminales, VS Code y kernels
cat > "$H/env.sh" <<'EOF'
export HF_HOME=/workspace/.cache/huggingface
export PIP_CACHE_DIR=/workspace/.cache/pip
export PIP_BREAK_SYSTEM_PACKAGES=1
export CLAUDE_CONFIG_DIR=/workspace/.home/.claude
EOF
if ! grep -q '/workspace/.home/env.sh' /root/.bashrc 2>/dev/null; then
  { echo '[ -f /workspace/.home/env.sh ] && . /workspace/.home/env.sh'; cat /root/.bashrc 2>/dev/null || true; } > /tmp/bashrc.new
  mv /tmp/bashrc.new /root/.bashrc
fi
ln -sf "$H/env.sh" /etc/profile.d/proyecto-nlp.sh

# 2) VS Code Server y Claude Code viven en el volumen: no se reinstalan ni piden login en cada pod
for d in .vscode-server .claude; do
  if [ -d "/root/$d" ] && [ ! -L "/root/$d" ]; then cp -a "/root/$d/." "$H/$d/" && rm -rf "/root/$d"; fi
  ln -sfn "$H/$d" "/root/$d"
done

# 3) GitHub: deploy key (acceso solo a este repo). La copia durable vive en el volumen, pero el volumen
#    de red no respeta chmod (los archivos quedan 0666) y ssh rechaza claves privadas así; se usa una
#    copia 600 en el disco del contenedor, que se rehace en cada pod.
KEY="$H/.ssh/github_proyecto"
[ -f "$KEY" ] || ssh-keygen -t ed25519 -N "" -C "runpod-proyecto-nlp" -f "$KEY" -q
install -m 600 "$KEY" /root/.ssh/github_proyecto
cat > /root/.ssh/config <<EOF
Host github.com
    IdentityFile /root/.ssh/github_proyecto
    IdentitiesOnly yes
    UserKnownHostsFile $H/.ssh/known_hosts_github
    StrictHostKeyChecking accept-new
EOF
chmod 600 /root/.ssh/config
command -v git >/dev/null 2>&1 || { apt-get update -qq && apt-get install -y -qq git >/dev/null; }
git config --global safe.directory __REMOTE_PROJECT__
# </dev/null: este script llega a bash por stdin; sin esto, ssh se come el resto del script al
# autenticar (pasó en el pod 2 de E01: no se escribió la ficha del paso 4 ni el resumen).
GH_OUT=$(ssh -T -o BatchMode=yes -o ConnectTimeout=10 git@github.com </dev/null 2>&1 || true)

# 4) Ficha del pod para la tabla de entorno del notebook (celda 0.3)
cat > "$H/pod.json" <<EOF
{"pod_id": "__POD_ID__", "image": "__IMAGE__", "gpu_type": "__GPU__", "data_center": "__DC__", "cost_usd_h": "__COST__", "hostname": "$(hostname)", "written_utc": "$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
EOF

# 5) Resumen
echo "----- pod preparado -----"
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader || echo "nvidia-smi no disponible"
for py in python python3; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c "import torch" >/dev/null 2>&1; then
    echo "Kernel del notebook: $(command -v "$py") ($("$py" -c 'import sys, torch; print(f"Python {sys.version.split()[0]}, torch {torch.__version__}")'))"
    break
  fi
done
if [ -d __REMOTE_PROJECT__/.git ]; then
  echo "Proyecto: __REMOTE_PROJECT__ presente"
else
  echo "Proyecto: aún no migrado (en el PC, desde la carpeta del proyecto: pod migrate)"
fi
if printf '%s' "$GH_OUT" | grep -q "successfully authenticated"; then
  echo "GitHub: acceso OK con la deploy key"
else
  echo "GitHub: SIN acceso todavía. Agrega esta deploy key en GitHub -> repo -> Settings -> Deploy keys -> Add deploy key (marca 'Allow write access'):"
  cat "$KEY.pub"
fi
'@

# Script de la migración inicial (se ejecuta en el pod después de subir el paquete).
$MigrationTemplate = @'
set -euo pipefail
mkdir __REMOTE_PROJECT__
tar --no-same-owner -xzf /workspace/proyecto_migracion.tgz -C __REMOTE_PROJECT__
rm /workspace/proyecto_migracion.tgz
cd __REMOTE_PROJECT__
git config user.name "__GIT_NAME__"
git config user.email "__GIT_EMAIL__"
git remote add origin __GIT_REMOTE__
mkdir -p data/raw data/processed artifacts/models artifacts/predictions artifacts/metrics
echo "--- git status en el pod:"
git status --short
'@

# ------------------------------------------------------------------ API de RunPod (v2)
function Get-ApiKey {
    $key = $env:RUNPOD_API_KEY
    if (-not $key) { $key = [Environment]::GetEnvironmentVariable("RUNPOD_API_KEY", "User") }
    if (-not $key) { throw "Falta la variable de entorno de usuario RUNPOD_API_KEY (ver README)." }
    return $key
}

function Invoke-RunPod {
    <# Llama a la API y devuelve @{ Status; Data; Error } sin lanzar excepciones por códigos HTTP. #>
    param([string]$Method, [string]$Path, $Body = $null)
    $request = @{
        Uri             = "$ApiBase$Path"
        Method          = $Method
        Headers         = @{ Authorization = "Bearer $(Get-ApiKey)" }
        UseBasicParsing = $true
        ErrorAction     = "Stop"
    }
    if ($null -ne $Body) {
        $request.Body = ($Body | ConvertTo-Json -Depth 10)
        $request.ContentType = "application/json"
    }
    try {
        $response = Invoke-WebRequest @request
        $data = $null
        if ($response.Content) { $data = $response.Content | ConvertFrom-Json }
        return @{ Status = [int]$response.StatusCode; Data = $data; Error = $null }
    } catch {
        $status = 0
        if ($_.Exception.Response) { $status = [int]$_.Exception.Response.StatusCode }
        return @{ Status = $status; Data = $null; Error = ("$($_.ErrorDetails.Message) $($_.Exception.Message)").Trim() }
    }
}

function Get-AccountPods {
    $r = Invoke-RunPod GET "/pods"
    if ($r.Status -ne 200) { throw "No se pudo listar los pods (HTTP $($r.Status)): $($r.Error)" }
    if ($null -eq $r.Data.pods) { return @() }
    return @($r.Data.pods)
}

function Get-ProjectPods {
    return @(Get-AccountPods | Where-Object { $_.name -eq $Config.PodName -and $_.status -ne "TERMINATED" })
}

function Get-Pod([string]$Id) {
    $r = Invoke-RunPod GET "/pods/$Id"
    if ($r.Status -ne 200) { throw "No se pudo consultar el pod $Id (HTTP $($r.Status)): $($r.Error)" }
    return $r.Data
}

function Get-GpuPrices {
    $prices = @{}
    $r = Invoke-RunPod GET "/catalog/gpus"
    if ($r.Status -eq 200) { foreach ($g in $r.Data.gpus) { $prices[$g.id] = $g.price.secure } }
    return $prices
}

function Get-ApiDetail([string]$ErrorText) {
    <# Extrae el campo "detail" del error JSON de la API; si no hay JSON, devuelve el texto tal cual. #>
    $match = [regex]::Match($ErrorText, '"detail"\s*:\s*"([^"]*)"')
    if ($match.Success) { return $match.Groups[1].Value }
    return $ErrorText
}

function Get-GpuCandidates {
    <# GPUs a pedir, en orden: con -GpuFija, solo la de D21. #>
    if ($GpuFija) { return @($Config.FixedGpu) }
    return $Config.GpuCandidates
}

function New-ProjectPod([int]$MaxWaitMin = $WaitMin) {
    <# Pide las GPUs candidatas en orden; si ninguna tiene capacidad, reintenta cada $RetryEverySec s hasta $MaxWaitMin min. #>
    $deadline = (Get-Date).AddMinutes($MaxWaitMin)
    $round = 0
    while ($true) {
        $round++
        $notes = @()
        foreach ($gpu in (Get-GpuCandidates)) {
            $r = Request-ProjectPod $gpu
            if ($r.Status -in 200, 201) { return @{ Pod = $r.Data; Gpu = $gpu } }
            if ($r.Status -eq 402) { throw "Saldo insuficiente en RunPod: recarga crédito en Billing." }
            $detail = Get-ApiDetail $r.Error
            if ($r.Status -eq 400 -and $detail -match "instances available|capacity") {
                $notes += "$($gpu -replace '^NVIDIA (GeForce )?', ''): sin capacidad"
                continue
            }
            throw "RunPod rechazó la solicitud para $gpu (HTTP $($r.Status)): $detail"
        }
        Write-Host ("  Intento {0} ({1:HH:mm:ss}): {2}" -f $round, (Get-Date), ($notes -join "; "))
        if ((Get-Date).AddSeconds($RetryEverySec) -gt $deadline) {
            throw "Sin capacidad en $($Config.DataCenter) durante $MaxWaitMin min. No se creó ningún pod (sin costo). Reintenta más tarde."
        }
        if ($round -eq 1) {
            Write-Host "  Reintentando cada $RetryEverySec s hasta $MaxWaitMin min. Mientras no se cree el pod no se cobra nada (Ctrl+C para cancelar)."
        }
        Start-Sleep -Seconds $RetryEverySec
    }
}

function Request-ProjectPod([string]$gpu) {
    <# Una solicitud de creación de pod (Secure Cloud, volumen del proyecto, SSH). #>
    $body = @{
        name          = $Config.PodName
        image         = $Config.Image
        gpu           = @{ id = $gpu; count = 1; minCudaVersion = $Config.MinCuda }
        cloud         = "SECURE"
        dataCenterIds = @($Config.DataCenter)
        mounts        = @{ network = @(@{ volumeId = $Config.VolumeId; path = "/workspace" }) }
        disk          = $Config.ContainerDiskGb
        ports         = @("22/tcp")
        startSsh      = $true
        startJupyter  = $false
        # El valor real lo pone RunPod al arrancar, a partir del secret de la cuenta; aquí solo va la referencia.
        env           = @{ HF_TOKEN = '{{ RUNPOD_SECRET_hf_token }}' }
    }
    return Invoke-RunPod POST "/pods" $body
}

function Wait-PodReady([string]$Id, [int]$TimeoutMin = 20) {
    $deadline = (Get-Date).AddMinutes($TimeoutMin)
    $last = ""
    while ((Get-Date) -lt $deadline) {
        $pod = Get-Pod $Id
        if ($pod.status -ne $last) { Write-Host "  Estado: $($pod.status)"; $last = $pod.status }
        if ($pod.status -eq "RUNNING" -and $pod.ssh -and $pod.ssh.direct) { return $pod }
        if ($pod.status -in "ERROR", "TERMINATED", "EXITED") {
            throw "El pod $Id quedó en estado $($pod.status). Ejecuta 'pod stop' y revisa la consola de RunPod."
        }
        Start-Sleep -Seconds 5
    }
    throw "El pod $Id no estuvo listo en $TimeoutMin min y sigue cobrando: ejecuta 'pod stop' o revisa la consola."
}

# ------------------------------------------------------------------ SSH
function Get-UpdatedSshConfig([string]$Text, [string]$HostName, [int]$Port) {
    <# Devuelve el texto de ~/.ssh/config con el bloque del alias reemplazado, o añadido al inicio para que tenga prioridad. #>
    $block = @(
        $BlockStart,
        "Host $($Config.SshAlias)",
        "    HostName $HostName",
        "    Port $Port",
        "    User root",
        "    IdentityFile ~/.ssh/$($Config.SshKeyName)",
        "    IdentitiesOnly yes",
        "    UserKnownHostsFile ~/.ssh/known_hosts_runpod",
        "    StrictHostKeyChecking accept-new",
        "    ServerAliveInterval 30",
        "    ServerAliveCountMax 6",
        $BlockEnd
    ) -join "`n"
    $pattern = "(?s)" + [regex]::Escape($BlockStart) + ".*?" + [regex]::Escape($BlockEnd)
    if ($Text -and [regex]::IsMatch($Text, $pattern)) {
        return [regex]::Replace($Text, $pattern, { param($m) $block })
    }
    if ($Text) { return $block + "`n`n" + $Text.TrimStart() }
    return $block + "`n"
}

function Set-SshAlias([string]$HostName, [int]$Port) {
    if (-not (Test-Path $SshDir)) { New-Item -ItemType Directory -Path $SshDir | Out-Null }
    $text = ""
    if (Test-Path $SshConfig) { $text = [IO.File]::ReadAllText($SshConfig) }
    $updated = Get-UpdatedSshConfig $text $HostName $Port
    [IO.File]::WriteAllText($SshConfig, $updated, (New-Object Text.UTF8Encoding $false))
    if (Test-Path $KnownHosts) { Remove-Item $KnownHosts -ErrorAction Stop }  # pod nuevo = huella nueva
    Write-Host "Alias SSH '$($Config.SshAlias)' -> $($HostName):$Port"
}

function Test-KeyEncrypted([string]$KeyPath) {
    <# Lee el cifrado declarado en la clave privada (formato OpenSSH). Evita pasar contraseñas vacías por la línea de comandos. #>
    $lines = Get-Content $KeyPath | Where-Object { $_ -notmatch '^-----' }
    $bytes = [Convert]::FromBase64String(($lines -join ""))
    $magic = [Text.Encoding]::ASCII.GetString($bytes, 0, 15)
    if ($magic -ne "openssh-key-v1`0") { return $true }  # formato desconocido: se trata como protegida
    $length = ([int]$bytes[15] -shl 24) -bor ([int]$bytes[16] -shl 16) -bor ([int]$bytes[17] -shl 8) -bor [int]$bytes[18]
    return ([Text.Encoding]::ASCII.GetString($bytes, 19, $length) -ne "none")
}

function Assert-SshKey {
    <# La clave del proyecto existe, se usa sin preguntar contraseña y está registrada en RunPod (si falta, la añade). #>
    $keyPath = Join-Path $SshDir $Config.SshKeyName
    if (-not (Test-Path $keyPath) -or -not (Test-Path "$keyPath.pub")) {
        throw ("No existe la clave $keyPath. Créala desde Git Bash: " +
               "ssh-keygen -t ed25519 -f ~/.ssh/$($Config.SshKeyName) -N `"`" -C runpod-proyecto-nlp")
    }
    if (Test-KeyEncrypted $keyPath) {
        $fingerprint = ((& ssh-keygen -lf "$keyPath.pub") -split '\s+')[1]
        $loaded = (& ssh-add -l 2>$null) -join "`n"
        if (-not $loaded.Contains($fingerprint)) {
            throw "La clave $keyPath tiene contraseña y no está en el ssh-agent. Cárgala con: ssh-add `"$keyPath`""
        }
    }
    $publicKey = (Get-Content "$keyPath.pub" -Raw).Trim()
    $r = Invoke-RunPod GET "/account/ssh-keys"
    if ($r.Status -ne 200) { throw "No se pudo leer las claves SSH de la cuenta (HTTP $($r.Status)): $($r.Error)" }
    $registered = @($r.Data.keys | Where-Object { $_ })
    $keyBody = ($publicKey -split '\s+')[1]
    if (-not ($registered | Where-Object { ($_ -split '\s+')[1] -eq $keyBody })) {
        $put = Invoke-RunPod PUT "/account/ssh-keys" @{ keys = @($registered + $publicKey) }  # PUT reemplaza: se conservan las demás
        if ($put.Status -ne 200) { throw "No se pudo registrar la clave SSH en RunPod (HTTP $($put.Status)): $($put.Error)" }
        Write-Host "Clave SSH $($Config.SshKeyName).pub registrada en RunPod."
    }
}

function Wait-Ssh([int]$TimeoutSec = 240) {
    $deadline = (Get-Date).AddSeconds($TimeoutSec)
    while ((Get-Date) -lt $deadline) {
        & ssh -o BatchMode=yes -o ConnectTimeout=10 $Config.SshAlias "true" *> $null
        if ($LASTEXITCODE -eq 0) { return }
        Start-Sleep -Seconds 5
    }
    throw "No hay conexión SSH con el pod. Revisa 'ssh-add -l' y la consola de RunPod."
}

function Invoke-RemoteScript([string]$Script) {
    <# Envía un script bash al pod en base64 (evita problemas de comillas y de saltos de línea de Windows). #>
    $bytes = [Text.Encoding]::UTF8.GetBytes(($Script -replace "`r`n", "`n"))
    $encoded = [Convert]::ToBase64String($bytes)
    $previous = [Console]::OutputEncoding
    [Console]::OutputEncoding = [Text.Encoding]::UTF8  # la salida del pod es UTF-8 (acentos)
    try {
        & ssh -o BatchMode=yes $Config.SshAlias "echo $encoded | base64 -d | bash" | Out-Host
        return $LASTEXITCODE
    } finally {
        [Console]::OutputEncoding = $previous
    }
}

# ------------------------------------------------------------------ Acciones
function Show-Status {
    $pods = @(Get-AccountPods | Where-Object { $_.status -ne "TERMINATED" })
    if ($pods.Count -eq 0) {
        Write-Host "No hay pods en tu cuenta: no se está cobrando GPU (solo el volumen)."
        return
    }
    Write-Host "Pods en tu cuenta (cobran mientras existan):"
    $pods | ForEach-Object {
        [pscustomobject]@{ id = $_.id; nombre = $_.name; estado = $_.status; costo = ($_.cost | ConvertTo-Json -Compress) }
    } | Format-Table -AutoSize | Out-Host
}

function Start-ProjectPod {
    Assert-SshKey
    $active = @(Get-ProjectPods | Where-Object { $_.status -in "PROVISIONING", "STARTING", "RUNNING" })
    $gpu = ""
    if ($active.Count -gt 0) {
        $podId = $active[0].id
        Write-Host "Ya hay un pod del proyecto activo ($podId): se reutiliza."
        if ($GpuFija) { Write-Warning "Con -GpuFija, comprueba que su GPU sea $($Config.FixedGpu) ('pod status'); si no, 'pod stop' y vuelve a crearlo." }
    } else {
        $stopped = @(Get-ProjectPods)
        if ($stopped.Count -gt 0) { Write-Warning "Hay pods del proyecto detenidos ($($stopped.id -join ', ')); 'pod stop' los termina." }
        Write-Host "Pidiendo un pod en $($Config.DataCenter) (en orden: $(((Get-GpuCandidates) -replace '^NVIDIA (GeForce )?', '') -join ', '))..."
        $created = New-ProjectPod
        $podId = $created.Pod.id
        $gpu = $created.Gpu
        Write-Host "Pod creado: $podId ($gpu). Esperando a que arranque; la primera vez en un servidor puede tardar varios minutos."
        Write-Host "Si cancelas con Ctrl+C, el pod sigue cobrando: ejecuta 'pod stop'."
    }
    $pod = Wait-PodReady $podId
    if (-not $gpu) { $gpu = "$($pod.gpu.id)" }
    Set-SshAlias $pod.ssh.direct.host ([int]$pod.ssh.direct.port)
    Wait-Ssh
    $prices = Get-GpuPrices
    $cost = "n/d"
    if ($gpu -and $prices.ContainsKey($gpu)) { $cost = "$($prices[$gpu])" }
    $bootstrap = $BootstrapTemplate.Replace("__POD_ID__", $podId).Replace("__IMAGE__", $Config.Image)
    $bootstrap = $bootstrap.Replace("__GPU__", $gpu).Replace("__DC__", $Config.DataCenter).Replace("__COST__", $cost)
    $bootstrap = $bootstrap.Replace("__REMOTE_PROJECT__", $Config.RemoteProject)
    $code = Invoke-RemoteScript $bootstrap
    if ($code -ne 0) { throw "La preparación del pod falló (código $code). El pod sigue encendido: revisa el mensaje o ejecuta 'pod stop'." }
    Write-Host ""
    Write-Host "Listo. En VS Code: Ctrl+Shift+P -> 'Remote-SSH: Connect to Host' -> $($Config.SshAlias) -> abrir $($Config.RemoteProject)"
    Write-Host "Costo GPU: $cost USD/h (más el volumen). Al terminar: pod stop"
}

function Stop-ProjectPod {
    $pods = @(Get-ProjectPods)
    if ($pods.Count -eq 0) { Write-Host "No hay pods del proyecto para terminar." }
    foreach ($p in $pods) {
        $r = Invoke-RunPod DELETE "/pods/$($p.id)"
        if ($r.Status -notin 200, 204) { throw "No se pudo terminar $($p.id) (HTTP $($r.Status)): $($r.Error). Termínalo en la consola." }
        Write-Host "Terminado: $($p.id) (el volumen /workspace se conserva)"
    }
    if ($pods.Count -gt 0) { Start-Sleep -Seconds 3 }
    Show-Status
}

function Invoke-Migration {
    $local = (Get-Location).Path
    if (-not (Test-Path (Join-Path $local "MASTER_PLAN.md"))) {
        throw "Ejecuta 'pod migrate' desde la carpeta raíz del proyecto (donde está MASTER_PLAN.md)."
    }
    Assert-SshKey
    Wait-Ssh 30
    & ssh -o BatchMode=yes $Config.SshAlias "test ! -e $($Config.RemoteProject)"
    if ($LASTEXITCODE -ne 0) { throw "$($Config.RemoteProject) ya existe en el volumen: no se sobrescribe." }
    $package = Join-Path ([IO.Path]::GetTempPath()) "proyecto_migracion.tgz"
    if (Test-Path $package) { Remove-Item $package -ErrorAction Stop }
    & tar -czf $package -C $local --exclude=./data --exclude=./artifacts --exclude=./.cache .
    if ($LASTEXITCODE -ne 0) { throw "No se pudo empaquetar el proyecto." }
    Write-Host "Subiendo el proyecto ($([int]((Get-Item $package).Length / 1KB)) KB, sin data/ ni artifacts/)..."
    & scp -o BatchMode=yes $package "$($Config.SshAlias):/workspace/proyecto_migracion.tgz"
    if ($LASTEXITCODE -ne 0) { throw "Falló la subida con scp." }
    Remove-Item $package
    $gitName = (& git -C $local config user.name)
    $gitEmail = (& git -C $local config user.email)
    $migration = $MigrationTemplate.Replace("__REMOTE_PROJECT__", $Config.RemoteProject).Replace("__GIT_NAME__", $gitName)
    $migration = $migration.Replace("__GIT_EMAIL__", $gitEmail).Replace("__GIT_REMOTE__", $Config.GitRemote)
    $code = Invoke-RemoteScript $migration
    if ($code -ne 0) { throw "La migración falló en el pod (código $code)." }
    Write-Host "--- git status en el PC (debe coincidir con el del pod):"
    & git -C $local status --short | Out-Host
    Write-Host "Si coinciden: renombra la carpeta local a proyecto_respaldo_<fecha> y trabaja solo en el pod."
}

# ------------------------------------------------------------------ Entrada
if ($MyInvocation.InvocationName -ne ".") {  # al importarlo con ". pod.ps1" (pruebas) no ejecuta nada
    try {
        switch ($Action) {
            "start"   { Start-ProjectPod }
            "stop"    { Stop-ProjectPod }
            "status"  { Show-Status }
            "migrate" { Invoke-Migration }
        }
    } catch {
        Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
        exit 1
    }
}
