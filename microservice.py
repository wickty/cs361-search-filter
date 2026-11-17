"""Search/Filter microservice. ZeroMQ REQ/REP, JSON, TCP port 5553."""
import json
import zmq

PORT = 5553


def handle_request(request):
    if not isinstance(request, dict) or request.get("action") != "filter":
        return {"status": "error", "message": "action must be 'filter'"}
    items = request.get("items")
    field = request.get("field")
    query = request.get("query")
    if not isinstance(items, list) or any(not isinstance(x, dict) for x in items):
        return {"status": "error", "message": "items must be an array of objects"}
    if not isinstance(field, str) or not field:
        return {"status": "error", "message": "field must be a nonempty string"}
    if not isinstance(query, str):
        return {"status": "error", "message": "query must be a string"}
    if any(field not in item or not isinstance(item[field], str) for item in items):
        return {"status": "error", "message": f"field '{field}' must exist and contain text in every item"}
    matches = [item for item in items if query.casefold() in item[field].casefold()]
    return {"status": "ok", "results": matches}


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.setsockopt(zmq.LINGER, 0)
    socket.bind(f"tcp://127.0.0.1:{PORT}")
    print(f"Search/Filter ready on tcp://127.0.0.1:{PORT}", flush=True)
    try:
        while True:
            try:
                request = socket.recv_json()
                print(f"REQUEST: {json.dumps(request, ensure_ascii=False)}", flush=True)
                response = handle_request(request)
            except Exception as exc:
                response = {"status": "error", "message": f"invalid request: {exc}"}
            print(f"RESPONSE: {json.dumps(response, ensure_ascii=False)}", flush=True)
            socket.send_json(response)
    except KeyboardInterrupt:
        print("Service stopped.")
    finally:
        socket.close()
        context.term()


if __name__ == "__main__":
    main()
