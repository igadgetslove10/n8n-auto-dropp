"""Finish the Shopify setup once the app has the extra scopes.

Publishes the products on the Online Store, creates the 5 legal pages from
docs/legal/shopify_pages.md, and sets the main and footer menus.

Needs these scopes on the N8N-INTEGRATION app token (n8n credential VEFwfxVaUk4jqARk):
  write_publications (+read), write_content (+read), write_online_store_navigation (+read)

Usage (from the repo root):
  python scripts/shopify/finish_setup.py --dry-run           # check scopes, change nothing
  python scripts/shopify/finish_setup.py [--email you@x.com] # do it

The token is read from the n8n container and never printed.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.error, urllib.request

SHOP = 'fm4utx-r2.myshopify.com'
API = f'https://{SHOP}/admin/api/2026-10'
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRODUCTS = ['gid://shopify/Product/15668262043884', 'gid://shopify/Product/15668262076652']
NEEDED = ['write_publications', 'write_content', 'write_online_store_navigation']
PAGES = [  # (title, handle, template suffix)
    ('Privacy Policy', 'privacy-policy', None),
    ('Terms of Service', 'terms-of-service', None),
    ('Refund Policy', 'refund-policy', None),
    ('Shipping Policy', 'shipping-policy', None),
    ('Contact Us', 'contact-us', 'contact'),
]


def token():
    env = dict(os.environ, MSYS_NO_PATHCONV='1')
    out = subprocess.run(['docker', 'exec', 'n8n', 'n8n', 'export:credentials', '--id=VEFwfxVaUk4jqARk', '--decrypted'],
                         capture_output=True, text=True, env=env, check=True).stdout
    return json.loads(out[out.index('['):])[0]['data']['accessToken']


TOKEN = None


def call(method, path, body=None):
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body else None,
                                 headers={'X-Shopify-Access-Token': TOKEN, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        return {'errors': f'HTTP {e.code}: {e.read().decode("utf-8", "replace")[:300]}'}


def gql(query, variables=None):
    for _ in range(3):
        d = call('POST', '/graphql.json', {'query': query, 'variables': variables or {}})
        if 'THROTTLED' not in json.dumps(d.get('errors', '')):
            return d
        time.sleep(2)
    return d


def load_pages(email, address, law):
    md = open(os.path.join(REPO, 'docs', 'legal', 'shopify_pages.md'), encoding='utf-8').read()
    blocks = re.findall(r'^## \d\. .*? — handle `([a-z-]+)`.*?```html\n(.*?)```', md, re.S | re.M)
    html = {h: b.strip() for h, b in blocks}
    store = 'DROPP'
    for h in html:
        b = html[h].replace('[STATE], United States', law).replace('[STATE]', law)
        b = b.replace('[STORE NAME]', store).replace('[SUPPORT EMAIL]', f'<a href="mailto:{email}">{email}</a>')
        b = b.replace('[BUSINESS ADDRESS]', address).replace('[RETURN ADDRESS]', address)
        left = re.findall(r'\[[A-Z ]+\]', b)
        if left:
            sys.exit(f'Unfilled placeholders in {h}: {left}')
        html[h] = b
    missing = [h for _, h, _ in PAGES if h not in html]
    if missing:
        sys.exit(f'Pages missing from shopify_pages.md: {missing}')
    return html


def main():
    global TOKEN
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--email', help='support email shown on the pages (default: the store customer email)')
    ap.add_argument('--address', default='Available upon request')
    ap.add_argument('--law', default='Argentina')
    a = ap.parse_args()
    TOKEN = token()

    scopes = [s['handle'] for s in call('GET', '/../../oauth/access_scopes.json').get('access_scopes', [])]
    miss = [s for s in NEEDED if s not in scopes]
    print('scopes:', scopes)
    email = a.email or call('GET', '/shop.json')['shop']['customer_email']
    html = load_pages(email, a.address, a.law)
    print(f'pages ready: {list(html)} | support email set | law: {a.law}')
    if miss:
        print('MISSING SCOPES:', miss)
        sys.exit(1 if not a.dry_run else 0)
    if a.dry_run:
        print('dry run: all scopes present, nothing changed'); return

    # 1. Publish products on the Online Store
    pubs = gql('{ publications(first: 20) { nodes { id name } } }')['data']['publications']['nodes']
    online = next((p['id'] for p in pubs if p['name'].lower() == 'online store'), None)
    if not online:
        sys.exit(f'Online Store publication not found: {[p["name"] for p in pubs]}')
    for pid in PRODUCTS:
        d = gql('mutation($id: ID!, $p: ID!) { publishablePublish(id: $id, input: [{publicationId: $p}]) { userErrors { message } } }',
                {'id': pid, 'p': online})
        print('publish', pid, d.get('data', d))

    # 2. Pages (create, or update if the handle already exists)
    page_ids = {}
    for title, handle, suffix in PAGES:
        found = gql('query($q: String!) { pages(first: 1, query: $q) { nodes { id handle } } }', {'q': f'handle:{handle}'})
        nodes = found.get('data', {}).get('pages', {}).get('nodes', [])
        page = {'title': title, 'handle': handle, 'body': html[handle], 'isPublished': True}
        if suffix:
            page['templateSuffix'] = suffix
        if nodes and nodes[0]['handle'] == handle:
            d = gql('mutation($id: ID!, $p: PageUpdateInput!) { pageUpdate(id: $id, page: $p) { page { id handle } userErrors { message } } }',
                    {'id': nodes[0]['id'], 'p': page}); key = 'pageUpdate'
        else:
            d = gql('mutation($p: PageCreateInput!) { pageCreate(page: $p) { page { id handle } userErrors { message } } }',
                    {'p': page}); key = 'pageCreate'
        r = (d.get('data') or {}).get(key) or d
        print(key, handle, r)
        if r.get('page'):
            page_ids[handle] = r['page']['id']
        time.sleep(0.5)

    # 3. Menus
    def page_item(title, handle):
        return {'title': title, 'type': 'PAGE', 'resourceId': page_ids[handle], 'url': f'/pages/{handle}', 'items': []}
    menus = {
        'main-menu': ('Main menu', [
            {'title': 'Home', 'type': 'FRONTPAGE', 'url': '/', 'items': []},
            {'title': 'Shop', 'type': 'CATALOG', 'url': '/collections/all', 'items': []},
            page_item('Contact', 'contact-us')]),
        'footer': ('Footer menu', [page_item(t, h) for t, h, _ in PAGES]),
    }
    existing = {m['handle']: m['id'] for m in gql('{ menus(first: 25) { nodes { id handle } } }')['data']['menus']['nodes']}
    for handle, (title, items) in menus.items():
        if handle in existing:
            d = gql('mutation($id: ID!, $t: String!, $h: String!, $i: [MenuItemUpdateInput!]!) { menuUpdate(id: $id, title: $t, handle: $h, items: $i) { menu { handle } userErrors { message } } }',
                    {'id': existing[handle], 't': title, 'h': handle, 'i': items})
        else:
            d = gql('mutation($t: String!, $h: String!, $i: [MenuItemCreateInput!]!) { menuCreate(title: $t, handle: $h, items: $i) { menu { handle } userErrors { message } } }',
                    {'t': title, 'h': handle, 'i': items})
        print('menu', handle, d.get('data', d))


if __name__ == '__main__':
    main()
