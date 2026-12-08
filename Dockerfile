FROM node:22-slim AS frontend
WORKDIR /build
COPY admin-source/package*.json admin-source/
RUN cd admin-source && npm install
COPY admin-source admin-source
RUN cd admin-source && npm run build-only
COPY campus-source/package*.json campus-source/
RUN cd campus-source && npm install
COPY campus-source campus-source
RUN cd campus-source && npm run build-only
COPY student-source/package*.json student-source/
RUN cd student-source && npm install
COPY student-source student-source
RUN cd student-source && npm run build-only
COPY expertise-source/package*.json expertise-source/
RUN cd expertise-source && npm install
COPY expertise-source expertise-source
RUN cd expertise-source && npm run build-only

FROM python:3.11-slim-bookworm

# Install ODBC driver for SQL Server (Debian 12 / Bookworm) using modern GPG keyring method
RUN apt-get update && apt-get install -y curl gnupg2 apt-transport-https \
    && curl -sSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg \
    && curl -sSL https://packages.microsoft.com/config/debian/12/prod.list | sed 's/\[arch=amd64\]/[arch=amd64 signed-by=\/usr\/share\/keyrings\/microsoft-prod.gpg]/' > /etc/apt/sources.list.d/mssql-release.list \
    && apt-get update \
    && ACCEPT_EULA=Y apt-get install -y msodbcsql17 unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . .
COPY --from=frontend /build/static/admin static/admin
COPY --from=frontend /build/static/campus static/campus
COPY --from=frontend /build/static/student static/student
COPY --from=frontend /build/static/expertise static/expertise
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 10000
CMD gunicorn -b 0.0.0.0:${PORT:-10000} --timeout 120 app:app