FROM rust:1-slim-trixie AS build
WORKDIR /app
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --locked

FROM debian:trixie-slim
COPY --from=build /app/target/release/backend /usr/local/bin/backend
USER nobody
EXPOSE 8080
CMD ["backend"]
