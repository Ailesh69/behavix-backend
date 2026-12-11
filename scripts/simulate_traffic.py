"""Send synthetic visitors to the Behavix demo workspace.

Each visitor walks a realistic path through the demo shop (home -> products ->
pricing -> signup) and drops off along the way, so the dashboard shows a
believable funnel. All of this traffic is synthetic and is labelled as such
in the demo shop.

Usage: python scripts/simulate_traffic.py [visitors]   (default 30)
Env:   BEHAVIX_API (default https://behavix-backend.onrender.com)
"""
import json, os, random, sys, time, urllib.error, urllib.request

API = os.getenv("BEHAVIX_API", "https://behavix-backend.onrender.com").rstrip("/")
PRODUCTS = ["linen-shirt", "canvas-tote", "wool-beanie", "desk-lamp", "ceramic-mug", "notebook-set"]
PLANS = ["starter", "plus", "pro"]
# A couple of shared IPs make repeated sign-ups, which the "Suspicious IPs" panel flags.
SHARED_IPS = ["203.0.113.7", "198.51.100.23"]
PAUSE = float(os.getenv("SIM_PAUSE", "0.6"))  # stays under the API's 120 events/minute per-IP limit


def call(path, body=None, key=None):
    req = urllib.request.Request(API + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json", **({"X-API-Key": key} if key else {})})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:  # first call may wake a sleeping free instance
            return json.load(r)
    except urllib.error.HTTPError as e:
        if e.code != 429:
            raise
        time.sleep(61)  # rate limited: wait out the one-minute window, then retry once
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.load(r)


def visitor_events():
    uid = f"sim_{random.randrange(16**6):06x}"
    ip = random.choice(SHARED_IPS) if random.random() < 0.08 else f"192.0.2.{random.randint(1, 254)}"
    base = {"user_id": uid, "ip_address": ip, "metadata": {"source": "simulator"}}
    ev = [{"event_type": "page_visit", "page_url": "/demo", **base}]
    if random.random() < 0.7:
        ev.append({"event_type": "page_visit", "page_url": "/demo/products", **base})
        for p in random.sample(PRODUCTS, random.randint(0, 2)):
            ev.append({"event_type": "button_click", "button_id": f"add-to-cart:{p}", **base})
        if random.random() < 0.3:
            ev.append({"event_type": "feature_usage", "feature_name": random.choice(["search", "wishlist", "size-guide"]), **base})
    if random.random() < 0.45:
        ev.append({"event_type": "page_visit", "page_url": "/demo/pricing", **base})
        if random.random() < 0.5:
            ev.append({"event_type": "button_click", "button_id": f"start-trial:{random.choice(PLANS)}", **base})
            ev.append({"event_type": "page_visit", "page_url": "/demo/signup", **base})
            if random.random() < 0.55:
                ev.append({"event_type": "signup", **base})
    return ev


def main():
    visitors = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    key = call("/demo/key")["api_key"]
    sent = 0
    for _ in range(visitors):
        for e in visitor_events():
            call("/events", e, key)
            sent += 1
            time.sleep(PAUSE)
    if random.random() < 0.5:  # a sign-up bot: 3 accounts from one IP
        ip = random.choice(SHARED_IPS)
        for _ in range(3):
            call("/events", {"event_type": "signup", "user_id": f"sim_{random.randrange(16**6):06x}",
                             "ip_address": ip, "metadata": {"source": "simulator"}}, key)
            sent += 1
            time.sleep(PAUSE)
    print(f"{visitors} visitors, {sent} events sent to {API}")


if __name__ == "__main__":
    main()
