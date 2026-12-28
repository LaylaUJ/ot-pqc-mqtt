# Run from a fresh copy of the replication package with Python, pip and Node installed.
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
function Get-CheckedLabFile([string]$url,[string]$name,[string]$digest){
 if(!(Test-Path -LiteralPath $name)){Invoke-WebRequest -Uri $url -OutFile $name}
 if((Get-FileHash -LiteralPath $name -Algorithm SHA256).Hash -ne $digest){throw "Hash mismatch for $name"}
}
Get-CheckedLabFile 'https://mosquitto.org/files/binary/win64/mosquitto-2.1.4-install-windows-x64.exe' 'broker.exe' '034017C8F8E3B5B86BDBD971F6C5184370311058E4DE7B96A0F10204BBB9E7C8'
Get-CheckedLabFile 'https://github.com/ip7z/7zip/releases/download/26.06/7zr.exe' '7zr.exe' 'E80DB2DAD715A6C5ADABE292D31ED54E11F4E9B99CA349827B50573B175891BC'
Get-CheckedLabFile 'https://github.com/ip7z/7zip/releases/download/26.06/7z2606-x64.exe' 'seven.exe' '9B697F65ECC2D9B0152F5EE96D72DDE522A7827690349D9307935DACF40F42EC'
if(!(Test-Path 'extract/7z.exe')){.\7zr.exe x seven.exe -oextract 7z.exe 7z.dll; if($LASTEXITCODE){throw '7-Zip extraction failed'}}
if(!(Test-Path 'bin/mosquitto.exe')){.\extract\7z.exe x broker.exe -obin; if($LASTEXITCODE){throw 'Broker extraction failed'}}
if(!(Test-Path 'compiler/ziglang/zig.exe')){python -m pip install --only-binary=:all: --target compiler ziglang==0.14.1 --no-deps; if($LASTEXITCODE){throw 'Compiler setup failed'}}
$env:ZIG_GLOBAL_CACHE_DIR="$PSScriptRoot\zigcache"
.\compiler\ziglang\zig.exe cc -O2 -shared -Ibin/devel probe.c bin/devel/mosquitto_broker.lib -o probe.dll
if($LASTEXITCODE){throw 'Plugin build failed'}
.\bin\mosquitto.exe -h
