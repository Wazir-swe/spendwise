# Multi-stage build:
#   stage 1 ("build") has the full .NET SDK and compiles the code,
#   stage 2 only has the small ASP.NET runtime and the compiled output.
# The final image is much smaller because the SDK is thrown away.

FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src

# Copy the project file first and restore packages. Docker caches this layer,
# so packages are only re-downloaded when the .csproj changes.
COPY SpendWise.Api.csproj .
RUN dotnet restore

COPY . .
RUN dotnet publish -c Release -o /app --no-restore

FROM mcr.microsoft.com/dotnet/aspnet:10.0
WORKDIR /app
COPY --from=build /app .

# .NET 8+ images listen on port 8080 by default.
EXPOSE 8080
ENTRYPOINT ["dotnet", "SpendWise.Api.dll"]
