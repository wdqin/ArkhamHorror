#!/usr/bin/env python3
"""Forward the Arkham preview relay's streams to the local Vite preview."""
import asyncio
import base64
import logging
import os
import uuid
from collections import OrderedDict

import aiohttp

POLL_URL = "https://codex-play.arkhorali.xyz/codex-relay/poll"
CHUNK_SIZE = 16 * 1024
# Two 16 KiB chunks keep a base64-encoded poll below 44 KiB.
MAX_BATCH_EVENTS = 2


class SessionReset(Exception):
    """An established epoch has been rejected and its streams must be closed."""


class Relay:
    def __init__(self):
        self.queues = OrderedDict()
        self.writers = {}
        self.readers = set()

    async def read_local(self, stream, reader, writer, queue):
        try:
            while data := await reader.read(CHUNK_SIZE):
                encoded = base64.b64encode(data).decode("ascii")
                await queue.put(["data", stream, encoded])
        except asyncio.CancelledError:
            self.writers.pop(stream, None)
            raise
        except OSError:
            pass
        finally:
            writer.close()
            if self.writers.get(stream) is writer:
                del self.writers[stream]
                await queue.put(["eof", stream])

    async def dispatch(self, event):
        kind, stream, *args = event
        writer = self.writers.get(stream)
        if kind == "open":
            if stream not in self.queues:
                queue = asyncio.Queue(maxsize=8)
                self.queues[stream] = queue
                try:
                    reader, writer = await asyncio.open_connection("127.0.0.1", 3000)
                except OSError:
                    await queue.put(["eof", stream])
                    return
                self.writers[stream] = writer
                task = asyncio.create_task(self.read_local(stream, reader, writer, queue))
                self.readers.add(task)
                task.add_done_callback(self.readers.discard)
        elif writer is not None and not writer.is_closing():
            try:
                if kind == "data":
                    writer.write(base64.b64decode(args[0], validate=True))
                    await writer.drain()
                elif kind == "eof" and writer.can_write_eof():
                    writer.write_eof()
            except (OSError, RuntimeError):
                writer.close()

    def take_batch(self):
        batch = []
        # Rotate streams so a large script does not delay game and health responses.
        while len(batch) < MAX_BATCH_EVENTS:
            for stream, queue in self.queues.items():
                if not queue.empty():
                    break
            else:
                break
            event = queue.get_nowait()
            batch.append(event)
            if event[0] == "eof":
                del self.queues[stream]
            else:
                self.queues.move_to_end(stream)
        return batch

    async def run(self):
        epoch = uuid.uuid4().hex
        seq = 1
        headers = {"Authorization": "Bearer " + os.environ["ARKHAM_RELAY_TOKEN"]}
        timeout = aiohttp.ClientTimeout(total=45, connect=10)
        async with aiohttp.ClientSession(trust_env=True, headers=headers, timeout=timeout) as session:
            while True:
                payload = {"epoch": epoch, "seq": seq, "events": self.take_batch()}
                delay = 1
                rejection_count = 0
                while True:
                    try:
                        async with session.post(POLL_URL, json=payload, ssl=True, allow_redirects=False) as resp:
                            if resp.status == 400 and rejection_count < 1:
                                rejection_count += 1
                                body = await resp.read()
                                ids = [event[1] for event in payload["events"]]
                                logging.warning("Poll %d rejected, server=%s, bytes=%d, empty object=%s, streams=%s",
                                                seq, resp.headers.get("Server", "?"), len(body), body.strip() == b"{}", ids)
                                continue
                            if resp.status not in (408, 429) and resp.status < 500 and resp.status != 200:
                                sizes = [len(ev[2]) if ev[0] == "data" else ev[0] for ev in payload["events"]]
                                logging.error("HTTP %d at poll %d, event sizes %s", resp.status,seq,sizes)
                                if resp.status == 400 and seq > 1:
                                    raise SessionReset()
                                raise RuntimeError("Rejected relay packet")
                            if resp.status != 200:
                                raise ConnectionError(f"HTTP {resp.status}")
                            events = await resp.json()
                            if not isinstance(events, list):
                                raise RuntimeError("Unexpected relay response")
                        break
                    except (aiohttp.ClientError, OSError, asyncio.TimeoutError) as error:
                        logging.warning("Retrying sequence %d (%s)", seq, type(error).__name__)
                        await asyncio.sleep(delay)
                        delay = min(15, 2 * delay)
                if seq == 1:
                    logging.info("First poll accepted")
                if seq % 10 == 0:
                    logging.info("Poll %d, active streams %d, outbound bytes (base64) %d, inbound events %d",
                                 seq, len(self.queues), sum(len(e[2]) for e in payload["events"] if e[0]=="data"), len(events))
                try:
                    for event in events:
                        await self.dispatch(event)
                except Exception as error:
                    logging.error("Stream processing failed at poll %d (%s)",seq,type(error).__name__)
                    raise
                seq += 1
                if not any(not q.empty() for q in self.queues.values()):
                    await asyncio.sleep(0.015 if events else 0.1)


async def serve():
    while True:
        relay = Relay()
        try:
            await relay.run()
        except SessionReset:
            logging.warning("Reconnecting the preview relay")
        finally:
            tasks = list(relay.readers)
            for writer in relay.writers.values():
                writer.close()
            relay.writers.clear()
            for task in tasks:
                task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
        await asyncio.sleep(2)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    asyncio.run(serve())
