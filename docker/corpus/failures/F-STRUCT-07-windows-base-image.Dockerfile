# escape=`
# corpus: FAIL (STRUCT) Windows container: version 1 judges Linux images only, so this file is reported as unsupported, not as wrong (a Windows profile is planned); origin: authored for this corpus (moved from the good set, decision D7)
FROM mcr.microsoft.com/windows/servercore:ltsc2022

SHELL ["powershell", "-Command", "$ErrorActionPreference = 'Stop'; $ProgressPreference = 'SilentlyContinue';"]

ENV APP_HOME C:\app

RUN New-Item -ItemType Directory -Path $env:APP_HOME | Out-Null; `
    Invoke-WebRequest -UseBasicParsing -Uri https://example.com/tools/agent.zip -OutFile C:\agent.zip; `
    Expand-Archive -Path C:\agent.zip -DestinationPath $env:APP_HOME; `
    Remove-Item C:\agent.zip

WORKDIR C:\app
ENTRYPOINT ["C:\\app\\agent.exe"]
