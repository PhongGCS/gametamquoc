FROM rust:1-bookworm AS build
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --bin tamquoc-server

FROM debian:bookworm-slim
WORKDIR /app
COPY --from=build /app/target/release/tamquoc-server /usr/local/bin/tamquoc-server
ENV PORT=7777 DATA_DIR=/data
VOLUME /data
EXPOSE 7777
CMD ["tamquoc-server"]
