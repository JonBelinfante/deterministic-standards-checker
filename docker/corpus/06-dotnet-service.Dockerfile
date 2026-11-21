# corpus: .NET service, SDK build stage, ASP.NET runtime; size: medium; origin: authored for this corpus
FROM mcr.microsoft.com/dotnet/sdk:8.0.301-bookworm-slim AS build

WORKDIR /src
COPY Billing.Api/Billing.Api.csproj Billing.Api/
RUN dotnet restore Billing.Api/Billing.Api.csproj

COPY Billing.Api/ Billing.Api/
RUN dotnet publish Billing.Api/Billing.Api.csproj \
      --configuration Release \
      --no-restore \
      --output /app/publish


FROM mcr.microsoft.com/dotnet/aspnet:8.0.6-bookworm-slim AS runtime

ENV ASPNETCORE_URLS=http://+:8080 \
    DOTNET_EnableDiagnostics=0

WORKDIR /app
COPY --from=build /app/publish ./

USER app
EXPOSE 8080
ENTRYPOINT ["dotnet", "Billing.Api.dll"]
