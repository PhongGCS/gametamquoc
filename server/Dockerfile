FROM rust:1-bookworm AS build
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY build.rs ./
COPY src ./src
COPY assets ./assets
# Không có .git trong image → truyền commit qua build arg (docker compose: GIT_REV=$(git rev-parse --short HEAD))
ARG GIT_REV=dev
ENV GIT_REV=$GIT_REV
RUN cargo build --release --bin tamquoc-server

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=build /app/target/release/tamquoc-server /usr/local/bin/tamquoc-server
# Sử Ký: nhiệm vụ / reg / codex đọc lúc khởi động (su_ky.rs tìm ./content/su_ky, WORKDIR /app)
COPY content ./content
ENV PORT=7777 DATA_DIR=/data
VOLUME /data
EXPOSE 7777
CMD ["tamquoc-server"]
