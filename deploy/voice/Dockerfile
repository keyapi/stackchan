# Build only AFTER explicit approval; no build is run during local preparation.
FROM ghcr.io/xinnan-tech/xiaozhi-esp32-server@sha256:c94ab84085f843a2c329019ff77cffca7bc3832e4cf55878ef8cb613985d4f37
WORKDIR /opt/xiaozhi-esp32-server
COPY data/p1/build/app/ ./
COPY data/p1/build/source.json /opt/p1-source.json
COPY tools/p1_prepare.py /opt/p1_prepare.py
COPY deploy/voice/container_entry.py /opt/p1_entry.py
RUN python -m pip check && mkdir -p data/bin tmp && touch data/.config.yaml
CMD ["python", "/opt/p1_entry.py"]
