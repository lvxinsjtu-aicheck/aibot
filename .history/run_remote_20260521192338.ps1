param(
    [string]$Remote = $(Read-Host 'Enter remote target (user@host or host) e.g. user@host'),
    [string]$ImageName = 'aibot:latest',
    [string]$ContextName = 'remote'
)

if (-not $Remote) {
    Write-Error 'Remote host not provided. Exiting.'
    exit 1
}

# Create or update docker context using SSH
$exists = docker context ls --format "{{.Name}}" 2>$null | Where-Object { $_ -eq $ContextName }
if (-not $exists) {
    docker context create $ContextName --docker "host=ssh://$Remote"
} else {
    Write-Host "Docker context '$ContextName' already exists — using it."
}

Write-Host "Building image '$ImageName' on context '$ContextName'..."
docker --context $ContextName build -t $ImageName .

Write-Host "Running container from '$ImageName' on '$Remote'..."
docker --context $ContextName run --rm $ImageName
